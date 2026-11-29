"""Compatibilidad mínima para ejecutar el curso cuando DuckDB no está instalado.

La instalación normal usa el paquete ``duckdb`` declarado en ``pyproject.toml``. Este módulo solo
permite diagnósticos y pruebas en un entorno restringido: usa SQLite para las tablas y pickle para
los artefactos tabulares temporales. No sustituye a DuckDB en una entrega productiva.
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

DuckDBPyConnection = Any


class Resultado:
    def __init__(self, cursor: sqlite3.Cursor | None = None, filas: list[tuple[Any, ...]] | None = None,
                 dataframe: pd.DataFrame | None = None) -> None:
        self._cursor = cursor
        self._filas = filas
        self._df = dataframe

    def fetchall(self) -> list[tuple[Any, ...]]:
        if self._filas is not None:
            return self._filas
        return self._cursor.fetchall() if self._cursor is not None else []

    def fetchone(self) -> tuple[Any, ...] | None:
        if self._filas is not None:
            return self._filas[0] if self._filas else None
        return self._cursor.fetchone() if self._cursor is not None else None

    def df(self) -> pd.DataFrame:
        if self._df is not None:
            return self._df.copy()
        if self._cursor is None:
            return pd.DataFrame()
        columnas = [c[0] for c in self._cursor.description or []]
        return pd.DataFrame(self._cursor.fetchall(), columns=columnas)


class Conexion:
    def __init__(self, ruta: str | None = None, read_only: bool = False) -> None:
        destino = ruta or ":memory:"
        if read_only and destino != ":memory:" and not Path(destino).is_file():
            raise FileNotFoundError(destino)
        self._con = sqlite3.connect(destino, check_same_thread=False)

    def execute(self, consulta: str, parametros: list[Any] | tuple[Any, ...] | None = None) -> Resultado:
        sql = consulta.strip()
        if sql.upper() == "SHOW TABLES":
            cur = self._con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
            return Resultado(cur)
        copia = re.fullmatch(
            r"COPY\s*\(SELECT \* FROM ([A-Za-z_][A-Za-z0-9_]*) ORDER BY ([^)]+)\)\s*TO\s*'([^']+)'\s*\(FORMAT parquet\)",
            sql, flags=re.IGNORECASE,
        )
        if copia:
            tabla, orden, destino = copia.groups()
            df = pd.read_sql_query(f"SELECT * FROM {tabla} ORDER BY {orden}", self._con)
            Path(destino).parent.mkdir(parents=True, exist_ok=True)
            df.to_pickle(destino)
            return Resultado(filas=[])
        cuenta = re.fullmatch(r"SELECT count\(\*\) FROM read_parquet\('([^']+)'\)", sql, flags=re.IGNORECASE)
        if cuenta:
            return Resultado(filas=[(len(pd.read_pickle(cuenta.group(1))),)])
        cur = self._con.execute(sql, parametros or [])
        self._con.commit()
        return Resultado(cur)

    def register(self, nombre: str, dataframe: pd.DataFrame) -> None:
        dataframe.to_sql(nombre, self._con, if_exists="replace", index=False)

    def unregister(self, nombre: str) -> None:
        self._con.execute(f'DROP TABLE IF EXISTS "{nombre}"')
        self._con.commit()

    def close(self) -> None:
        self._con.close()


def connect(database: str | None = None, read_only: bool = False) -> Conexion:
    return Conexion(database, read_only=read_only)


def sql(consulta: str) -> Resultado:
    lectura = re.fullmatch(r"SELECT \* FROM read_parquet\('([^']+)'\)", consulta.strip(), flags=re.IGNORECASE)
    if not lectura:
        raise NotImplementedError("La compatibilidad mínima solo admite SELECT * FROM read_parquet(...)")
    return Resultado(dataframe=pd.read_pickle(lectura.group(1)))
