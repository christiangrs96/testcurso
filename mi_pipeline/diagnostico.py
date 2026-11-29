"""Diagnóstico autosuficiente para una instalación local de ``mi_pipeline``.

No modifica documentos ni resultados. Comprueba Python, paquetes, Tesseract, configuración,
insumos y escritura temporal, y devuelve código 0 solo cuando el flujo base puede arrancar.
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass
from importlib import metadata
from pathlib import Path
from typing import Any

import yaml

PYTHON_MIN = (3, 10)
PYTHON_MAX_EXCLUSIVE = (3, 14)
PAQUETES = {
    "yaml": "PyYAML",
    "pydantic": "pydantic",
    "duckdb": "duckdb",
    "pandas": "pandas",
    "numpy": "numpy",
    "pymupdf": "PyMuPDF",
    "pypdf": "pypdf",
    "pdfplumber": "pdfplumber",
    "docx": "python-docx",
    "bs4": "beautifulsoup4",
    "lxml": "lxml",
    "cv2": "opencv-python-headless",
    "pytesseract": "pytesseract",
    "PIL": "Pillow",
    "rapidfuzz": "RapidFuzz",
    "spacy": "spacy",
    "sklearn": "scikit-learn",
}


@dataclass(frozen=True)
class Comprobacion:
    nombre: str
    estado: str
    detalle: str
    solucion: str = ""


def _ok(nombre: str, detalle: str) -> Comprobacion:
    return Comprobacion(nombre, "OK", detalle)


def _aviso(nombre: str, detalle: str, solucion: str = "") -> Comprobacion:
    return Comprobacion(nombre, "AVISO", detalle, solucion)


def _error(nombre: str, detalle: str, solucion: str = "") -> Comprobacion:
    return Comprobacion(nombre, "ERROR", detalle, solucion)


def _version(distribucion: str) -> str:
    try:
        return metadata.version(distribucion)
    except metadata.PackageNotFoundError:
        return "desconocida"


def _rutas_absolutas(valor: Any, lugar: str = "") -> list[str]:
    halladas: list[str] = []
    if isinstance(valor, dict):
        for clave, contenido in valor.items():
            ruta = f"{lugar}.{clave}" if lugar else str(clave)
            halladas.extend(_rutas_absolutas(contenido, ruta))
    elif isinstance(valor, list):
        for indice, contenido in enumerate(valor):
            halladas.extend(_rutas_absolutas(contenido, f"{lugar}[{indice}]"))
    elif isinstance(valor, str):
        texto = valor.strip()
        if (len(texto) >= 3 and texto[1:3] in (":\\", ":/")) or texto.startswith(("/home/", "/Users/")):
            halladas.append(f"{lugar}={texto}")
    return halladas


def encontrar_tesseract() -> str | None:
    """Busca Tesseract en variable, PATH y ubicaciones habituales de Windows."""
    candidatos = [os.environ.get("TESSERACT_CMD"), shutil.which("tesseract"), shutil.which("tesseract.exe")]
    if os.name == "nt":
        for variable, relativo in (
            ("ProgramFiles", "Tesseract-OCR/tesseract.exe"),
            ("ProgramFiles(x86)", "Tesseract-OCR/tesseract.exe"),
            ("LOCALAPPDATA", "Programs/Tesseract-OCR/tesseract.exe"),
            ("ChocolateyToolsLocation", "tesseract/tesseract.exe"),
        ):
            base = os.environ.get(variable)
            if base:
                candidatos.append(str(Path(base) / relativo))
        perfil = os.environ.get("USERPROFILE")
        if perfil:
            candidatos.append(str(Path(perfil) / "scoop/apps/tesseract/current/tesseract.exe"))
    for candidato in candidatos:
        if not candidato:
            continue
        encontrado = shutil.which(candidato)
        if encontrado:
            return encontrado
        if Path(candidato).is_file():
            return str(Path(candidato).resolve())
    return None


def diagnosticar(raiz: str | Path | None = None) -> list[Comprobacion]:
    """Ejecuta comprobaciones sin modificar el proyecto."""
    raiz = Path(raiz).resolve() if raiz else Path(__file__).resolve().parents[1]
    comprobaciones: list[Comprobacion] = []

    actual = sys.version_info[:2]
    if PYTHON_MIN <= actual < PYTHON_MAX_EXCLUSIVE:
        comprobaciones.append(_ok("Python", f"{platform.python_version()} en {sys.executable}"))
    else:
        comprobaciones.append(_error(
            "Python", f"{platform.python_version()} no está en el rango soportado 3.10-3.13.",
            "Instale Python 3.12 de 64 bits y vuelva a crear .venv.",
        ))

    faltantes: list[str] = []
    versiones: list[str] = []
    for modulo, distribucion in PAQUETES.items():
        try:
            importlib.import_module(modulo)
            versiones.append(f"{distribucion}={_version(distribucion)}")
        except Exception as error:  # cada dependencia debe reportarse, no detener el diagnóstico
            faltantes.append(f"{distribucion} ({type(error).__name__}: {error})")
    if faltantes:
        comprobaciones.append(_error(
            "Dependencias", "; ".join(faltantes),
            f'Use "{sys.executable}" -m pip install -e ".[test]" desde la raíz.',
        ))
    else:
        comprobaciones.append(_ok("Dependencias", ", ".join(versiones)))

    pip = subprocess.run(
        [sys.executable, "-m", "pip", "check"], capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    salida_pip = (pip.stdout or pip.stderr).strip()
    if pip.returncode:
        comprobaciones.append(_error("pip check", salida_pip, "Recree .venv con scripts/configurar_windows.ps1 -Recrear."))
    else:
        comprobaciones.append(_ok("pip check", salida_pip or "Dependencias coherentes."))

    configurado = os.environ.get("TESSERACT_CMD")
    if configurado and not (Path(configurado).is_file() or shutil.which(configurado)):
        tesseract = None
        comprobaciones.append(_error(
            "TESSERACT_CMD", f"La variable apunta a una ruta inexistente: {configurado}",
            "Corrija o elimine TESSERACT_CMD y vuelva a ejecutar configurar_windows.ps1.",
        ))
    else:
        tesseract = encontrar_tesseract()
    if not tesseract:
        comprobaciones.append(_error(
            "Tesseract", "No se encontró tesseract.exe.",
            "Instale Tesseract 5 y ejecute de nuevo configurar_windows.ps1.",
        ))
    else:
        version = subprocess.run([tesseract, "--version"], capture_output=True, text=True, timeout=30)
        primera = (version.stdout or version.stderr).splitlines()[0] if (version.stdout or version.stderr) else "sin versión"
        if version.returncode:
            comprobaciones.append(_error("Tesseract", f"{tesseract}: no responde correctamente."))
        else:
            comprobaciones.append(_ok("Tesseract", f"{primera} | {tesseract}"))
        lenguas = subprocess.run([tesseract, "--list-langs"], capture_output=True, text=True, timeout=30)
        disponibles = {linea.strip() for linea in lenguas.stdout.splitlines()[1:] if linea.strip()}
        if "spa" in disponibles:
            comprobaciones.append(_ok("Idioma OCR", "spa está instalado."))
        else:
            comprobaciones.append(_aviso(
                "Idioma OCR", f"spa no está instalado; disponibles: {', '.join(sorted(disponibles)) or 'ninguno'}.",
                "Instale spa.traineddata para mejorar textos en español; el pipeline conserva un respaldo.",
            ))

    config = raiz / "mi_pipeline/config/pipeline.yaml"
    try:
        datos = yaml.safe_load(config.read_text(encoding="utf-8"))
        absolutas = _rutas_absolutas(datos)
        if absolutas:
            comprobaciones.append(_error("Configuración", "Rutas absolutas: " + ", ".join(absolutas)))
        else:
            comprobaciones.append(_ok("Configuración", f"YAML válido y portable: {config}"))
    except Exception as error:
        comprobaciones.append(_error("Configuración", f"{type(error).__name__}: {error}"))

    documentos = raiz / "insumos/documentos"
    respuestas = raiz / "insumos/respuestas"
    n_documentos = len([p for p in documentos.glob("*") if p.is_file()]) if documentos.is_dir() else 0
    n_respuestas = len(list(respuestas.glob("*.json"))) if respuestas.is_dir() else 0
    if (n_documentos, n_respuestas) == (20, 20):
        comprobaciones.append(_ok("Insumos", "20 documentos y 20 respuestas."))
    else:
        comprobaciones.append(_error(
            "Insumos", f"Se encontraron {n_documentos} documentos y {n_respuestas} respuestas.",
            "Restaure las carpetas insumos/documentos e insumos/respuestas de la entrega.",
        ))

    try:
        with tempfile.TemporaryDirectory(dir=raiz) as temporal:
            prueba = Path(temporal) / "escritura.txt"
            prueba.write_text("ok", encoding="ascii")
        comprobaciones.append(_ok("Escritura", f"La raíz es escribible: {raiz}"))
    except OSError as error:
        comprobaciones.append(_error(
            "Escritura", f"No se puede escribir en {raiz}: {error}",
            "Mueva el repositorio a una carpeta personal local y cierre archivos abiertos o sincronizadores.",
        ))

    if (raiz / ".venv").is_dir() and Path(sys.prefix).resolve() == (raiz / ".venv").resolve():
        comprobaciones.append(_ok("Entorno virtual", f"Activo: {sys.prefix}"))
    elif (raiz / ".venv").is_dir():
        comprobaciones.append(_aviso(
            "Entorno virtual", ".venv existe, pero este Python no pertenece a él.",
            r"Active con .\.venv\Scripts\Activate.ps1 o use .\.venv\Scripts\python.exe.",
        ))
    else:
        comprobaciones.append(_error("Entorno virtual", ".venv no existe.", "Ejecute scripts/configurar_windows.ps1."))

    return comprobaciones


def main(argumentos: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description="Diagnostica la instalación local sin procesar documentos.")
    analizador.add_argument("--raiz", default=None, help="raíz del repositorio; por defecto se detecta desde el paquete")
    analizador.add_argument("--json", action="store_true", help="salida JSON para soporte técnico")
    opciones = analizador.parse_args(argumentos)
    resultado = diagnosticar(opciones.raiz)
    if opciones.json:
        print(json.dumps([asdict(c) for c in resultado], ensure_ascii=False, indent=2))
    else:
        for comprobacion in resultado:
            print(f"[{comprobacion.estado}] {comprobacion.nombre}: {comprobacion.detalle}")
            if comprobacion.solucion:
                print(f"       Solución: {comprobacion.solucion}")
    return 1 if any(c.estado == "ERROR" for c in resultado) else 0


if __name__ == "__main__":
    raise SystemExit(main())
