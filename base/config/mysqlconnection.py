import os
from typing import Any, Dict, List, Optional, Tuple

import pymysql.cursors


DEFAULT_DB_CONFIG = {
    "HOST": "localhost",
    "PORT": 3306,
    "USER": "JD",
    "PASSWORD": "admin",
    "NAME": "trip_buddy",
}


class MySQLConnection:
    """
    Pequeño wrapper para ejecutar consultas MySQL con diccionarios.

    Variables de entorno esperadas (con valores por defecto razonables):
      - DB_HOST (default: localhost)
      - DB_PORT (default: 3306)
      - DB_USER (default: root)
      - DB_PASSWORD (default: "")
      - DB_NAME (sin default; pásese al constructor o use env)
    """

    def __init__(self, db: Optional[str] = None) -> None:
        # Si USE_ENV_DB=1, lee de variables de entorno; si no, usa defaults codificados
        use_env: bool = os.getenv("USE_ENV_DB", "0") == "1"

        if use_env:
            name = db or os.getenv("DB_NAME", DEFAULT_DB_CONFIG["NAME"])
            host = os.getenv("DB_HOST", DEFAULT_DB_CONFIG["HOST"])
            port = int(os.getenv("DB_PORT", str(DEFAULT_DB_CONFIG["PORT"])))
            user = os.getenv("DB_USER", DEFAULT_DB_CONFIG["USER"])
            password = os.getenv("DB_PASSWORD", DEFAULT_DB_CONFIG["PASSWORD"])
        else:
            name = db or DEFAULT_DB_CONFIG["NAME"]
            host = DEFAULT_DB_CONFIG["HOST"]
            port = DEFAULT_DB_CONFIG["PORT"]
            user = DEFAULT_DB_CONFIG["USER"]
            password = DEFAULT_DB_CONFIG["PASSWORD"]

        self.database_name: str = name
        self.connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=self.database_name,
            autocommit=True,
            cursorclass=pymysql.cursors.DictCursor,
        )

    def query(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        with self.connection.cursor() as cursor:
            cursor.execute(query, params or {})
            if query.strip().lower().startswith("select"):
                return list(cursor.fetchall())
            # Para INSERT, devolver lastrowid; para UPDATE/DELETE, filas afectadas
            if query.strip().lower().startswith("insert"):
                return [{"last_insert_id": cursor.lastrowid}]
            return [{"rowcount": cursor.rowcount}]

    def close(self) -> None:
        try:
            self.connection.close()
        except Exception:
            pass


def connectToMySQL(db: Optional[str] = None) -> MySQLConnection:
    return MySQLConnection(db=db)


