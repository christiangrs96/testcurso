"""Pruebas del diagnóstico portable (sin exigir una instalación concreta de Tesseract)."""
from mi_pipeline.diagnostico import _rutas_absolutas, diagnosticar, encontrar_tesseract


def test_detecta_rutas_windows_y_unix_pero_no_rutas_relativas():
    datos = {"a": "salidas/reporte.html", "b": "C:\\curso\\datos", "c": "/home/alguien/datos"}
    assert _rutas_absolutas(datos) == ["b=C:\\curso\\datos", "c=/home/alguien/datos"]


def test_el_diagnostico_devuelve_comprobaciones_con_estado():
    resultado = diagnosticar()
    assert resultado and all(c.estado in {"OK", "AVISO", "ERROR"} for c in resultado)
    assert {c.nombre for c in resultado} >= {"Python", "Dependencias", "Tesseract", "Configuración", "Insumos"}


def test_la_busqueda_de_tesseract_devuelve_ruta_o_none():
    assert encontrar_tesseract() is None or isinstance(encontrar_tesseract(), str)
