"""Servidor de prueba local para consultas y revisión de códigos."""

import hmac
import filecmp
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import closing
from datetime import timedelta
from urllib.parse import urlsplit

from flask import Flask, abort, jsonify, request, send_file, session
from werkzeug.middleware.proxy_fix import ProxyFix


ROOT = Path(__file__).resolve().parent


def create_app(page_path=None, database_path=None, password=None, trusted_hosts=None, behind_proxy=False):
    page_path = Path(page_path or ROOT / "consulta.html")
    database_path = Path(database_path or ROOT / "revisiones.sqlite3")
    password = password if password is not None else os.environ.get("ADMIN_PASSWORD")
    if not password:
        raise RuntimeError("Configurá la variable de entorno ADMIN_PASSWORD antes de iniciar.")

    def load_snapshot(source):
        page = source.read_text(encoding="utf-8")

        def read_data(name):
            match = re.search(r"^const " + re.escape(name) + r" = (.*);$", page, re.MULTILINE)
            if not match:
                raise ValueError(f"No se encontró {name} en {source.name}; regenerá la página.")
            return json.loads(match.group(1))

        return page, read_data("inscripcionesPorAlumno"), read_data("ultimosAdjudicados")

    snapshot = load_snapshot(page_path)
    upload_lock = threading.Lock()

    app = Flask(__name__, static_folder=None)
    app.secret_key = secrets.token_bytes(32)
    app.config.update(
        TRUSTED_HOSTS=trusted_hosts or ["localhost", "127.0.0.1"],
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
        SESSION_COOKIE_SECURE=behind_proxy,
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
        MAX_CONTENT_LENGTH=30 * 1024 * 1024,
    )
    if behind_proxy:
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    attempts = {}

    with closing(sqlite3.connect(database_path)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS revisiones (
            codigo TEXT PRIMARY KEY,
            fecha TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
            datos TEXT NOT NULL
        )""")
        db.execute("CREATE TABLE IF NOT EXISTS ajustes (clave TEXT PRIMARY KEY, valor TEXT NOT NULL)")

    def consultas_abiertas():
        with closing(sqlite3.connect(database_path)) as db:
            row = db.execute("SELECT valor FROM ajustes WHERE clave = 'consultas_abiertas'").fetchone()
        return row is None or row[0] == "1"

    closed_page = """<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Consultas cerradas</title>
<style>body{font-family:Arial,sans-serif;background:#f4f6f8;display:flex;min-height:100vh;align-items:center;justify-content:center;margin:0}
main{background:#fff;padding:40px;border-radius:10px;max-width:480px;text-align:center;box-shadow:0 2px 10px rgba(0,0,0,.1)}</style></head>
<body><main><h1>Consultas cerradas</h1><p>El período de consultas sobre adjudicación no está habilitado en este momento.</p></main></body></html>"""

    @app.after_request
    def no_cache(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    @app.before_request
    def check_origin():
        if request.method == "POST":
            origin = request.headers.get("Origin", "")
            parsed = urlsplit(origin)
            if (parsed.scheme, parsed.netloc) != (request.scheme, request.host):
                abort(403, description="Origen no permitido.")
            if request.path != "/api/admin/cargar" and not request.is_json:
                abort(415, description="Se requiere JSON.")

    @app.get("/")
    def student_page():
        if not consultas_abiertas():
            return app.response_class(closed_page, mimetype="text/html")
        return app.response_class(snapshot[0], mimetype="text/html")

    @app.get("/logo_unne.png")
    def logo():
        return send_file(ROOT / "logo_unne.png")

    @app.get("/admin")
    def admin_page():
        return send_file(ROOT / "admin.html")

    @app.post("/api/revisiones")
    def register_review():
        if not consultas_abiertas():
            return jsonify(error="Las consultas están cerradas."), 403
        payload = request.get_json()
        if not isinstance(payload, dict) or any(
            not isinstance(payload.get(key), str) or not payload[key]
            for key in ("legajo", "materia", "comision")
        ):
            return jsonify(error="Datos de consulta inválidos."), 400
        legajo, materia, comision = (payload[key] for key in ("legajo", "materia", "comision"))
        _, registrations, cutoffs = snapshot
        records = registrations.get(f"{legajo}|{materia}", [])
        registration = next((r for r in records if r["comision"] == comision), None)
        cutoff = cutoffs.get(f"{materia}|{comision}")
        if (
            not registration or registration["estado"] == "Aceptada" or not cutoff
            or registration["cant_aprobadas"] != cutoff["cant_aprobadas"]
            or registration["promedio"] != cutoff["promedio"]
        ):
            return jsonify(error="La consulta no corresponde a un caso de igual mérito."), 400
        data = {
            "legajo": legajo,
            "alumno": registration["apellido_nombre"],
            "materia": materia,
            "comision": comision,
            "estado": registration["estado"],
            "motivo": registration["descripcion_rechazo"],
            "materias_aprobadas": registration["cant_aprobadas"],
            "promedio": registration["promedio"],
            "anio_ingreso": registration["anio_ingreso"],
            "ultimo_adjudicado": cutoff,
        }
        code = "REV-" + secrets.token_hex(16).upper()
        with closing(sqlite3.connect(database_path)) as db, db:
            db.execute("INSERT INTO revisiones (codigo, datos) VALUES (?, ?)",
                       (code, json.dumps(data, ensure_ascii=False)))
        return jsonify(codigo=code), 201

    @app.post("/api/admin/login")
    def admin_login():
        now = time.monotonic()
        recent = [t for t in attempts.get(request.remote_addr, []) if now - t < 60]
        if len(recent) >= 5:
            return jsonify(error="Demasiados intentos. Esperá un minuto."), 429
        payload = request.get_json()
        user = payload.get("usuario") if isinstance(payload, dict) else None
        candidate = payload.get("password") if isinstance(payload, dict) else None
        if not isinstance(user, str) or not isinstance(candidate, str) or not (
            hmac.compare_digest(user.encode("utf-8"), b"admin")
            and hmac.compare_digest(candidate.encode("utf-8"), password.encode("utf-8"))
        ):
            recent.append(now)
            attempts[request.remote_addr] = recent
            return jsonify(error="Usuario o contraseña incorrectos."), 401
        attempts.pop(request.remote_addr, None)
        session.clear()
        session.permanent = True
        session["admin"] = True
        return jsonify(ok=True, abiertas=consultas_abiertas())

    @app.post("/api/admin/estado")
    def admin_status():
        if session.get("admin") is not True:
            return jsonify(error="Iniciá sesión como administrador."), 401
        payload = request.get_json()
        open_ = payload.get("abiertas") if isinstance(payload, dict) else None
        if not isinstance(open_, bool):
            return jsonify(error="Valor inválido."), 400
        with closing(sqlite3.connect(database_path)) as db, db:
            db.execute("INSERT OR REPLACE INTO ajustes (clave, valor) VALUES ('consultas_abiertas', ?)",
                       ("1" if open_ else "0",))
        return jsonify(abiertas=open_)

    @app.post("/api/admin/logout")
    def admin_logout():
        session.clear()
        return jsonify(ok=True)

    @app.post("/api/admin/buscar")
    def admin_search():
        if session.get("admin") is not True:
            return jsonify(error="Iniciá sesión como administrador."), 401
        payload = request.get_json()
        code = payload.get("codigo") if isinstance(payload, dict) else None
        if not isinstance(code, str) or not re.fullmatch(r"REV-[0-9A-F]{32}", code):
            return jsonify(error="Ingresá un código válido."), 400
        with closing(sqlite3.connect(database_path)) as db:
            row = db.execute("SELECT fecha, datos FROM revisiones WHERE codigo = ?", (code,)).fetchone()
        if not row:
            return jsonify(error="Código no encontrado."), 404
        return jsonify(codigo=code, fecha=row[0], datos=json.loads(row[1]))

    @app.post("/api/admin/cargar")
    def admin_upload():
        nonlocal snapshot
        if session.get("admin") is not True:
            return jsonify(error="Iniciá sesión como administrador."), 401
        upload = request.files.get("archivo")
        if not upload or not upload.filename or not upload.filename.lower().endswith(".csv"):
            return jsonify(error="Seleccioná un archivo CSV."), 400
        if not upload_lock.acquire(blocking=False):
            return jsonify(error="Ya hay una carga en curso. Esperá a que termine."), 409
        staging = None
        preserve = False
        try:
            staging = Path(tempfile.mkdtemp(prefix=".carga-", dir=page_path.parent))
            upload.save(staging / "adjudicacion.csv")
            if (staging / "adjudicacion.csv").stat().st_size == 0:
                return jsonify(error="El archivo está vacío."), 400
            result = subprocess.run(
                [sys.executable, str(ROOT / "login.py")], cwd=staging,
                capture_output=True, text=True, encoding="utf-8", errors="replace",
                env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                timeout=180,
            )
            if result.returncode:
                app.logger.warning("CSV rechazado: %s", result.stderr)
                detail = result.stderr.strip().splitlines()[-1] if result.stderr.strip() else "Error desconocido."
                return jsonify(error="No se pudo procesar el CSV: " + detail), 400
            new_snapshot = load_snapshot(staging / "consulta.html")
            if not new_snapshot[1]:
                return jsonify(error="El CSV no contiene inscripciones."), 400
            csv_target = page_path.parent / "adjudicacion.csv"
            csv_unchanged = csv_target.exists() and filecmp.cmp(
                staging / "adjudicacion.csv", csv_target, shallow=False
            )
            files = ("consulta.html", "index.html") if csv_unchanged else (
                "adjudicacion.csv", "consulta.html", "index.html"
            )
            backups = staging / "respaldo"
            backups.mkdir()
            existing = []
            for name in files:
                target = page_path.parent / name
                if target.exists():
                    shutil.copy2(target, backups / name)
                    existing.append(name)
            replaced = []
            try:
                for name in files:
                    os.replace(staging / name, page_path.parent / name)
                    replaced.append(name)
            except OSError:
                try:
                    for name in reversed(replaced):
                        target = page_path.parent / name
                        if name in existing:
                            os.replace(backups / name, target)
                        else:
                            target.unlink()
                except OSError:
                    preserve = True
                    app.logger.exception("No se pudo restaurar; respaldo conservado en %s", backups)
                raise
            snapshot = new_snapshot
            return jsonify(ok=True, mensaje="Archivo actualizado y consultas regeneradas.")
        except PermissionError:
            app.logger.exception("No se pudo acceder a los archivos de adjudicación")
            return jsonify(error="No se pudo reemplazar el archivo. Cerrá el CSV y las páginas generadas si están abiertas en otro programa y volvé a intentar. Si el problema continúa, verificá los permisos de la carpeta."), 500
        except (OSError, ValueError, subprocess.TimeoutExpired):
            app.logger.exception("No se pudo actualizar el archivo de adjudicación")
            return jsonify(error="No se pudo actualizar el archivo. Revisá la consola del servidor."), 500
        finally:
            try:
                if staging and not preserve:
                    shutil.rmtree(staging)
            finally:
                upload_lock.release()

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
