"""Preparación de pruebas en entornos restringidos sin el wheel de DuckDB."""
import sys

try:
    import duckdb  # noqa: F401
except ImportError:
    from mi_pipeline import _duckdb_fallback as duckdb

    sys.modules["duckdb"] = duckdb