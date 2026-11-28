# Título: Capa de persistencia con SQLite
# Nombre: Elias Israel Sierra Rangel
# Fecha: 28 de noviembre de 2026
# Descripción: Maneja la base de datos nodos.db con sqlite3.

import sqlite3
from contextlib import closing
from pathlib import Path

RUTA_BD = Path(__file__).parent / "nodos.db"

ESQUEMA = """
CREATE TABLE IF NOT EXISTS nodos (
    id_nodo INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE CHECK(length(trim(nombre)) > 0)
);

CREATE TABLE IF NOT EXISTS conexiones (
    id_conexion INTEGER PRIMARY KEY AUTOINCREMENT,
    id_origen INTEGER NOT NULL,
    id_destino INTEGER NOT NULL,
    peso REAL NOT NULL CHECK(peso > 0),
    FOREIGN KEY (id_origen) REFERENCES nodos (id_nodo),
    FOREIGN KEY (id_destino) REFERENCES nodos (id_nodo),
    CHECK(id_origen <> id_destino),
    UNIQUE(id_origen, id_destino)
);
"""


class ErrorBaseDatos(Exception):
    """Error al abrir, crear o consultar la base de datos."""


def conectar(ruta: Path = RUTA_BD) -> sqlite3.Connection:
    """Abre una conexión a la base de datos con las llaves foráneas activas.

    SQLite no hace cumplir las llaves foráneas por defecto: hay que
    activarlas en cada conexión nueva.

    Args:
        ruta: Ruta del archivo de la base de datos.

    Returns:
        Conexión abierta a la base de datos.
    """
    conexion = sqlite3.connect(ruta)
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def inicializa_bd(ruta: Path = RUTA_BD) -> None:
    """Crea el archivo de la base de datos y sus tablas si no existen.

    Args:
        ruta: Ruta del archivo de la base de datos.

    Raises:
        ErrorBaseDatos: Si no se puede abrir o crear la base de datos, o
            si el archivo existe pero no es una base de datos SQLite.
    """
    try:
        with closing(conectar(ruta)) as conexion:
            conexion.executescript(ESQUEMA)
    except sqlite3.OperationalError as error:
        raise ErrorBaseDatos(
            f"No se pudo abrir o crear la base de datos: {error}"
        ) from error
    except sqlite3.DatabaseError as error:
        raise ErrorBaseDatos(
            f"El archivo '{ruta.name}' no es una base de datos "
            f"válida: {error}"
        ) from error
