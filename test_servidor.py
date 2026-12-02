import csv
import http.client
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

from waitress import create_server

from servidor import create_app


ROOT = Path(__file__).resolve().parent
ORIGIN = {"Origin": "http://localhost"}


class ServidorTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        path = Path(self.temp.name)
        with (path / "adjudicacion.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["legajo", "actividades", "comision", "estado", "apellido_y_nombre",
                             "cant_aprobadas", "promedio", "anio_ingreso", "descripcion_rechazo"])
            writer.writerows([
                ["0001", "Materia", "A1", "Aceptado", "Alumno Uno", 5, 8, 2020, ""],
                ["0002", "Materia", "A1", "Rechazado", "Alumno Dos", 5, 8, 2021, "Sin cupo"],
                ["0003", "Materia", "A1", "Rechazado", "Alumno Tres", 5, 7, 2021, ""],
            ])
        result = subprocess.run([sys.executable, str(ROOT / "login.py")], cwd=path,
                                capture_output=True, env={"PYTHONIOENCODING": "utf-8"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.page = path / "consulta.html"
        self.db = path / "test.sqlite3"
        self.app = create_app(self.page, self.db, password="test-password")
        self.client = self.app.test_client()

    def post(self, url, data):
        return self.client.post(url, json=data, headers=ORIGIN)

    def login(self):
        return self.post("/api/admin/login", {"usuario": "admin", "password": "test-password"})

    def test_create_lookup_and_persistence(self):
        case = {"legajo": "0002", "materia": "Materia", "comision": "A1"}
        response = self.post("/api/revisiones", case)
        self.assertEqual(response.status_code, 201)
        code = response.json["codigo"]
        self.assertRegex(code, r"^REV-[0-9A-F]{32}$")
        self.assertEqual(self.post("/api/admin/buscar", {"codigo": code}).status_code, 401)
        self.assertEqual(self.login().status_code, 200)
        response = self.post("/api/admin/buscar", {"codigo": code})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["datos"]["legajo"], "0002")
        self.assertEqual(response.json["datos"]["ultimo_adjudicado"]["apellido_nombre"], "Alumno Uno")
        self.assertEqual(response.json["datos"]["motivo"], "Sin cupo")
        self.assertEqual(self.post("/api/admin/logout", {}).status_code, 200)
        self.assertEqual(self.post("/api/admin/buscar", {"codigo": code}).status_code, 401)
        other = create_app(self.page, self.db, password="test-password").test_client()
        other.post("/api/admin/login", json={"usuario": "admin", "password": "test-password"}, headers=ORIGIN)
        self.assertEqual(other.post("/api/admin/buscar", json={"codigo": code}, headers=ORIGIN).status_code, 200)

    def test_invalid_cases_and_security(self):
        for legajo in ("0001", "0003", "missing"):
            self.assertEqual(self.post("/api/revisiones", {
                "legajo": legajo, "materia": "Materia", "comision": "A1"
            }).status_code, 400)
        self.assertEqual(self.client.post("/api/revisiones", json={}).status_code, 403)
        self.assertEqual(self.post("/api/admin/login", {"usuario": "admin", "password": "wrong"}).status_code, 401)
        self.assertEqual(self.login().status_code, 200)
        self.assertEqual(self.post("/api/admin/buscar", {"codigo": "REV-OLD"}).status_code, 400)
        self.assertEqual(self.post("/api/admin/buscar", {"codigo": "REV-" + "0" * 32}).status_code, 404)
        self.assertEqual(self.client.get("/adjudicacion.csv").status_code, 404)
        self.assertEqual(self.client.get("/", headers={"Host": "malicious.example"}).status_code, 400)

    def test_https_reverse_proxy_origin_host_and_secure_cookie(self):
        app = create_app(self.page, self.db, password="test-password",
                         trusted_hosts=["demo.example.org"], behind_proxy=True)
        client = app.test_client()
        proxy_headers = {
            "Host": "app:8000",
            "X-Forwarded-Host": "demo.example.org",
            "X-Forwarded-Proto": "https",
            "X-Forwarded-For": "192.0.2.1",
            "Origin": "https://demo.example.org",
        }
        response = client.post("/api/admin/login",
                               json={"usuario": "admin", "password": "test-password"},
                               headers=proxy_headers)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Secure", response.headers["Set-Cookie"])
        self.assertIn("HttpOnly", response.headers["Set-Cookie"])
        self.assertEqual(client.post("/api/revisiones", json={
            "legajo": "0002", "materia": "Materia", "comision": "A1"
        }, headers=proxy_headers).status_code, 201)
        bad_origin = {**proxy_headers, "Origin": "https://otro.example.org"}
        self.assertEqual(client.post("/api/admin/logout", json={}, headers=bad_origin).status_code, 403)
        bad_host = {**proxy_headers, "X-Forwarded-Host": "otro.example.org"}
        self.assertEqual(client.post("/api/admin/logout", json={}, headers=bad_host).status_code, 400)

    def test_waitress_preserves_forwarded_headers(self):
        app = create_app(self.page, self.db, password="test-password",
                         trusted_hosts=["demo.example.org"], behind_proxy=True)
        server = create_server(app, host="127.0.0.1", port=0, trusted_proxy="*",
                               trusted_proxy_headers={"x-forwarded-for", "x-forwarded-host",
                                                      "x-forwarded-proto"})
        port = int(server.effective_port)
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()
        try:
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            body = json.dumps({"usuario": "admin", "password": "test-password"})
            conn.request("POST", "/api/admin/login", body, {
                "Content-Type": "application/json",
                "Host": "app:8000",
                "X-Forwarded-Host": "demo.example.org",
                "X-Forwarded-Proto": "https",
                "X-Forwarded-For": "192.0.2.1",
                "Origin": "https://demo.example.org",
            })
            response = conn.getresponse()
            self.assertEqual(response.status, 200)
            self.assertIn("Secure", response.getheader("Set-Cookie"))
            response.read()
            conn.close()
        finally:
            server.close()
            thread.join(timeout=5)

    def test_upload_replaces_only_after_validation_and_keeps_codes(self):
        case = {"legajo": "0002", "materia": "Materia", "comision": "A1"}
        code = self.post("/api/revisiones", case).json["codigo"]
        data_dir = self.page.parent
        old_csv = (data_dir / "adjudicacion.csv").read_bytes()
        old_page = self.client.get("/").data

        def upload(content):
            return self.client.post("/api/admin/cargar",
                                    data={"archivo": (io.BytesIO(content), "nuevo.csv")},
                                    headers=ORIGIN)

        self.assertEqual(upload(b"legajo\n123\n").status_code, 401)
        self.assertEqual(self.login().status_code, 200)
        self.assertEqual(upload(b"legajo\n123\n").status_code, 400)
        self.assertEqual((data_dir / "adjudicacion.csv").read_bytes(), old_csv)
        self.assertEqual(self.client.get("/").data, old_page)

        new_csv = (
            "legajo,actividades,comision,estado,apellido_y_nombre,cant_aprobadas,promedio,anio_ingreso\n"
            "0100,Materia Nueva,B1,Aceptado,Alumno Nuevo,4,9,2020\n"
            "0101,Materia Nueva,B1,Rechazado,Alumno Otro,4,9,2021\n"
        ).encode("utf-8")
        self.assertEqual(upload(new_csv).status_code, 200)
        self.assertEqual((data_dir / "adjudicacion.csv").read_bytes(), new_csv)
        self.assertIn("Materia Nueva".encode(), self.client.get("/").data)
        self.assertEqual(self.page.read_bytes(), (data_dir / "index.html").read_bytes())
        self.assertEqual(self.post("/api/revisiones", case).status_code, 400)
        self.assertEqual(self.post("/api/revisiones", {
            "legajo": "0101", "materia": "Materia Nueva", "comision": "B1"
        }).status_code, 201)
        self.assertEqual(self.post("/api/admin/buscar", {"codigo": code}).json["datos"]["legajo"], "0002")

    def test_upload_rolls_back_if_replacement_fails(self):
        self.login()
        old_csv = (self.page.parent / "adjudicacion.csv").read_bytes()
        old_page = self.page.read_bytes()
        old_response = self.client.get("/").data
        new_csv = (
            "legajo,actividades,comision,estado,apellido_y_nombre,cant_aprobadas,promedio,anio_ingreso\n"
            "123,Otra,B1,Aceptado,Alumno,4,9,2020\n"
        ).encode("utf-8")
        real_replace = os.replace
        calls = 0

        def fail_second(source, target):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("Falla simulada")
            return real_replace(source, target)

        with patch("servidor.os.replace", side_effect=fail_second):
            response = self.client.post(
                "/api/admin/cargar", data={"archivo": (io.BytesIO(new_csv), "nuevo.csv")},
                headers=ORIGIN,
            )
        self.assertEqual(response.status_code, 500)
        self.assertEqual((self.page.parent / "adjudicacion.csv").read_bytes(), old_csv)
        self.assertEqual(self.page.read_bytes(), old_page)
        self.assertEqual(self.client.get("/").data, old_response)

    def test_locked_file_reports_actionable_error(self):
        self.login()
        old_csv = (self.page.parent / "adjudicacion.csv").read_bytes()
        new_csv = old_csv.replace(b"Alumno Uno", b"Alumno Nuevo")
        with patch("servidor.os.replace", side_effect=PermissionError("Archivo bloqueado")):
            with self.assertLogs("servidor", level="ERROR"):
                response = self.client.post(
                    "/api/admin/cargar",
                    data={"archivo": (io.BytesIO(new_csv), "nuevo.csv")},
                    headers=ORIGIN,
                )
        self.assertEqual(response.status_code, 500)
        self.assertIn("Cerrá el CSV", response.json["error"])
        self.assertEqual((self.page.parent / "adjudicacion.csv").read_bytes(), old_csv)

    def test_upload_same_csv_does_not_replace_open_original(self):
        self.login()
        csv_path = self.page.parent / "adjudicacion.csv"
        original = csv_path.read_bytes()
        real_replace = os.replace
        replaced = []

        def track_replace(source, target):
            replaced.append(Path(target).name)
            return real_replace(source, target)

        with csv_path.open("rb") as selected_file, patch("servidor.os.replace", side_effect=track_replace):
            response = self.client.post(
                "/api/admin/cargar",
                data={"archivo": (selected_file, "adjudicacion.csv")},
                headers=ORIGIN,
            )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("adjudicacion.csv", replaced)
        self.assertEqual(csv_path.read_bytes(), original)
        self.assertEqual(self.page.read_bytes(), (self.page.parent / "index.html").read_bytes())


if __name__ == "__main__":
    unittest.main()
