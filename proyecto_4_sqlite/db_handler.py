# Título: Capa de persistencia con SQLite
# Nombre: Elias Israel Sierra Rangel
# Fecha: 28 de noviembre de 2026
# Descripción: Maneja la base de datos nodos.db con sqlite3.

import math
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


def obtiene_id_nodo(conexion: sqlite3.Connection, nombre: str) -> int:
    """Devuelve el id de un nodo, creándolo si todavía no existe.

    Args:
        conexion: Conexión abierta a la base de datos.
        nombre: Nombre del nodo, ya limpio y no vacío.

    Returns:
        Valor de id_nodo del nodo en la tabla nodos.
    """
    fila = conexion.execute(
        "SELECT id_nodo FROM nodos WHERE nombre = ?", (nombre,)).fetchone()
    if fila is not None:
        return fila[0]
    cursor = conexion.execute(
        "INSERT INTO nodos (nombre) VALUES (?)", (nombre,))
    return cursor.lastrowid


def guarda_conexion(origen: str, destino: str, peso: float,
                    ruta: Path = RUTA_BD) -> None:
    """Valida y guarda una conexión; si ya existía, actualiza su peso.

    La red no es dirigida, así que el tramo A-B y el B-A son el mismo. Se
    guarda siempre con los nombres en orden alfabético para no duplicarlo.

    Args:
        origen: Nombre del nodo de origen.
        destino: Nombre del nodo de destino.
        peso: Peso de la conexión, mayor que 0.
        ruta: Ruta del archivo de la base de datos.

    Raises:
        ValueError: Si los datos no son válidos o la base los rechaza.
        ErrorBaseDatos: Si no se puede escribir en la base de datos.
    """
    origen = origen.strip()
    destino = destino.strip()
    if not origen or not destino:
        raise ValueError("Escribe el nodo de origen y el de destino.")
    if origen == destino:
        raise ValueError("El origen y el destino deben ser distintos.")
    if not math.isfinite(peso) or peso <= 0:
        raise ValueError("El peso debe ser un número mayor que 0.")
    origen, destino = sorted((origen, destino))

    try:
        # El segundo "conexion" confirma los cambios o los deshace si falla
        with closing(conectar(ruta)) as conexion, conexion:
            id_origen = obtiene_id_nodo(conexion, origen)
            id_destino = obtiene_id_nodo(conexion, destino)
            conexion.execute(
                "INSERT INTO conexiones (id_origen, id_destino, peso) "
                "VALUES (?, ?, ?) "
                "ON CONFLICT(id_origen, id_destino) "
                "DO UPDATE SET peso = excluded.peso",
                (id_origen, id_destino, peso))
    except sqlite3.IntegrityError as error:
        raise ValueError(
            f"La base de datos rechazó la conexión: {error}") from error
    except sqlite3.OperationalError as error:
        raise ErrorBaseDatos(
            f"No se pudo guardar en la base de datos: {error}") from error
    except sqlite3.DatabaseError as error:
        raise ErrorBaseDatos(
            f"La base de datos no es válida: {error}") from error
