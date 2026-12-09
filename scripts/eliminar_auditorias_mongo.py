#!/usr/bin/env python3
"""Elimina auditorías y sus dependencias por vigencia; simula por defecto.

Dependencia para MongoDB 4.0: python -m pip install 'pymongo[srv]==4.10.1'
Ejemplo: mongo_uri='mongodb://host:27017' python scripts/eliminar_auditorias_mongo.py \
    --base-datos sisifo --vigencias 2024 2025 --ejecutar
"""

import argparse
import os
import sys

from bson import ObjectId
from pymongo import MongoClient
from pymongo.errors import PyMongoError


def lotes(valores, tamano=1000):
    for inicio in range(0, len(valores), tamano):
        yield valores[inicio:inicio + tamano]


def seleccionar_ids(coleccion, campo, valores):
    ids = set()
    for lote in lotes(valores):
        for documento in coleccion.find({campo: {"$in": lote}}, {"_id": 1}):
            identificador = documento["_id"]
            if not isinstance(identificador, ObjectId):
                raise ValueError(
                    f"{coleccion.name} contiene un _id que no es ObjectId; se cancela."
                )
            ids.add(identificador)
    return sorted(ids, key=str)


def procesar(db, vigencias, ejecutar=False):
    padres = seleccionar_ids(db["auditoria_padre"], "vigencia_id", vigencias)
    auditorias = seleccionar_ids(db["auditoria"], "auditoria_padre_id", padres)
    todos = sorted(set(padres + auditorias), key=str)
    operaciones = [
        ("auditoria_estado", "auditoria_id", todos),
        ("informe", "auditoria_id", todos),
        ("plan_mejoramiento", "auditoria_id", todos),
        ("documento", "referencia_id", [str(identificador) for identificador in todos]),
        ("auditoria", "_id", auditorias),
        ("auditoria_padre", "_id", padres),
    ]

    print(f"Base de datos: {db.name}", flush=True)
    print(f"Vigencias: {', '.join(map(str, vigencias))}", flush=True)
    print(f"Auditorías padre seleccionadas: {len(padres)}", flush=True)
    print(f"Auditorías seleccionadas: {len(auditorias)}", flush=True)
    print("Modo: " + ("ELIMINACIÓN" if ejecutar else "SIMULACIÓN"), flush=True)

    # Cuenta todas las colecciones antes de comenzar las escrituras.
    cantidades = []
    for nombre, campo, valores in operaciones:
        cantidad = sum(
            db[nombre].count_documents({campo: {"$in": lote}})
            for lote in lotes(valores)
        )
        cantidades.append(cantidad)
        print(f"{nombre}: {cantidad} registros encontrados", flush=True)

    if not ejecutar:
        print(f"Total a eliminar: {sum(cantidades)}. No se modificaron datos.", flush=True)
        return

    total = 0
    for nombre, campo, valores in operaciones:
        eliminados = 0
        try:
            for lote in lotes(valores):
                resultado = db[nombre].delete_many({campo: {"$in": lote}})
                eliminados += resultado.deleted_count
        except PyMongoError:
            print(
                f"{nombre}: {eliminados} eliminaciones confirmadas antes del error. "
                "Se detiene el proceso; las colecciones anteriores ya fueron procesadas.",
                file=sys.stderr, flush=True,
            )
            raise
        total += eliminados
        print(f"{nombre}: {eliminados} registros eliminados", flush=True)
    print(f"Total eliminado: {total}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-datos", required=True, help="Nombre exacto de la base de datos")
    parser.add_argument("--vigencias", nargs="+", type=int, required=True,
                        help="Uno o más valores enteros de vigencia_id separados por espacios")
    parser.add_argument("--ejecutar", action="store_true",
                        help="Elimina los registros; sin esta opción solo muestra cantidades")
    args = parser.parse_args()
    uri = os.environ.get("mongo_uri", "").strip()
    if not uri:
        parser.error("Debes definir la variable de entorno mongo_uri.")
    try:
        with MongoClient(uri, serverSelectionTimeoutMS=15000, w=1) as cliente:
            cliente.admin.command("ping")
            procesar(cliente[args.base_datos], sorted(set(args.vigencias)), args.ejecutar)
    except (PyMongoError, ValueError) as verr:
        # No imprime excepciones del driver: podrían contener la URI o credenciales.
        print("ERROR: no se pudo completar la operación. Revisa conexión, permisos, "
              "compatibilidad y tipos de _id. Puede haber eliminaciones parciales "
              "si se utilizó --ejecutar.", file=sys.stderr)
        print(verr)
        return 1
    except Exception as ex:
        print(f"General error: {ex}")
    return 0


if __name__ == "__main__":
    # vigencias 2008 a 2016
    # 6617 6618 6619 6620 6621 6622 6623 6624 6625
    # base de datos auditoria
    sys.exit(main())
