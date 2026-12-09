#!/usr/bin/env python3
"""Lanza eliminar_auditorias_mongo.py con la conexión tomada del .env de un CRUD (Mongo).

Uso (simulación por defecto; no modifica datos):
    python3 limpiar_vigencia_e2e.py --vigencias 6619
Eliminar de verdad (solo con confirmación del usuario y sin escenarios corriendo en esa vigencia):
    python3 limpiar_vigencia_e2e.py --vigencias 6619 --ejecutar

Variables que lee del .env del CRUD (nunca se imprimen): PLAN_ANUAL_AUDITORIA_USER, _PASS, _HOST, _PORT, _DB, _AUTH_DB.
--crud-dir cambia la carpeta del CRUD (por defecto el plan_anual_auditoria_crud de SISIFO).
Requiere pymongo (python -m venv <dir> && <dir>/bin/pip install 'pymongo==4.10.1').
"""
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote_plus

CRUD_POR_DEFECTO = Path.home() / "go/src/github.com/udistrital/SISIFO/Backend/plan_anual_auditoria_crud"


def leer_env(ruta):
    env = {}
    for linea in ruta.read_text().splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#") and "=" in linea:
            clave, valor = linea.split("=", 1)
            env[clave] = valor.strip().strip("\"'")
    return env


def main():
    args = sys.argv[1:]
    crud = CRUD_POR_DEFECTO
    if "--crud-dir" in args:
        i = args.index("--crud-dir")
        crud = Path(args[i + 1]).expanduser()
        del args[i:i + 2]
    if not (crud / ".env").is_file():
        sys.exit(f"No existe {crud / '.env'} (use --crud-dir con la carpeta del CRUD)")
    env = leer_env(crud / ".env")
    try:
        uri = "mongodb://%s:%s@%s:%s/?authSource=%s" % (
            quote_plus(env["PLAN_ANUAL_AUDITORIA_USER"]), quote_plus(env["PLAN_ANUAL_AUDITORIA_PASS"]),
            env["PLAN_ANUAL_AUDITORIA_HOST"], env["PLAN_ANUAL_AUDITORIA_PORT"],
            env.get("PLAN_ANUAL_AUDITORIA_AUTH_DB", "admin"))
    except KeyError as falta:
        sys.exit(f"Falta {falta} en {crud / '.env'}")
    script = Path(__file__).with_name("eliminar_auditorias_mongo.py")
    entorno = dict(os.environ, mongo_uri=uri)
    return subprocess.call([sys.executable, str(script), "--base-datos", env["PLAN_ANUAL_AUDITORIA_DB"], *args], env=entorno)


if __name__ == "__main__":
    sys.exit(main())
