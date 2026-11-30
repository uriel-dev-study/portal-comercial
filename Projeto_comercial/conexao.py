
import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def conectar():
    usuario = os.getenv("DB_USER")
    senha = os.getenv("DB_PASSWORD", "")

    if not usuario:
        raise RuntimeError(
            "DB_USER não foi configurado no arquivo .env"
        )

    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "banco_v3"),
        user=usuario,
        password=senha,
        autocommit=False,
    )


def consultar(sql, parametros=()):
    with conectar() as con:
        with con.cursor(dictionary=True) as cursor:
            cursor.execute(sql, parametros)
            return cursor.fetchall()


def consultar_um(sql, parametros=()):
    linhas = consultar(sql, parametros)

    return linhas[0] if linhas else None
