"""Arranque de la prueba con un único proceso detrás de Caddy."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from waitress import serve

from servidor import ROOT, create_app


def main():
    domain = os.environ.get("APP_DOMAIN", "").strip()
    if not re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9.-]*[a-zA-Z0-9])?", domain) or "." not in domain:
        raise RuntimeError("APP_DOMAIN debe ser un dominio público, sin protocolo ni puerto.")
    if not os.environ.get("ADMIN_PASSWORD"):
        raise RuntimeError("Configurá ADMIN_PASSWORD antes de iniciar.")

    data = Path("/data")
    data.mkdir(parents=True, exist_ok=True)
    csv_path = data / "adjudicacion.csv"
    page_path = data / "consulta.html"
    if not csv_path.exists() and not page_path.exists():
        shutil.copyfile(ROOT / "datos_prueba.csv", csv_path)
    if not page_path.exists():
        if not csv_path.exists():
            raise RuntimeError("Falta adjudicacion.csv en el volumen persistente.")
        subprocess.run([sys.executable, str(ROOT / "login.py")], cwd=data, check=True)
    if not csv_path.exists():
        raise RuntimeError("Falta adjudicacion.csv en el volumen persistente.")

    app = create_app(
        page_path=page_path,
        database_path=data / "revisiones.sqlite3",
        trusted_hosts=[domain],
        behind_proxy=True,
    )
    serve(
        app, host="0.0.0.0", port=8000, threads=4,
        max_request_body_size=30 * 1024 * 1024,
        trusted_proxy="*",
        trusted_proxy_headers={"x-forwarded-for", "x-forwarded-proto", "x-forwarded-host"},
    )


if __name__ == "__main__":
    main()
