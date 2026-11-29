"""Métricas de una corrida (S07): el tablero de alertas tempranas del pipeline, calculado desde el libro de actas.

DuckDB lee ``registro.jsonl`` tal como está (una línea JSON por evento, con claves distintas según el evento) y calcula,
para la última corrida: documentos por minuto, % de errores por tipo, confianza media, % de revisión, caracteres por página
de los PDF digitales y % de campos nulos por tipo. Las alertas comparan esas cifras con los umbrales del YAML.
Lo que no lanza error lo delatan las métricas: un PDF cortado o un formato nuevo no se caen, pero mueven estas cifras.
"""
from __future__ import annotations

import json
import math
import statistics
from datetime import datetime
from pathlib import Path
from typing import Any

UMBRALES_POR_DEFECTO = {"umbral_errores": 0.05, "revision_linea_base": 0.20, "factor_revision": 2.0,
                        "umbral_confianza": 0.85, "minimo_caracteres_pagina": 200}
COLUMNAS = {"evento": "VARCHAR", "corrida_id": "VARCHAR", "ts": "VARCHAR", "tipo": "VARCHAR", "error": "VARCHAR", "ruta": "VARCHAR",
            "archivo": "VARCHAR", "confianza": "DOUBLE", "caracteres": "BIGINT", "paginas": "BIGINT", "paginas_ocr": "BIGINT",
            "campos": "BIGINT", "campos_nulos": "BIGINT", "segundos": "DOUBLE"}


def _por_ciento(valor: float) -> str:
    return f"{valor * 100:.1f} %".replace(".", ",")


def _dos(valor: float) -> str:
    return f"{valor:.2f}".replace(".", ",")


def calcular_metricas(ruta_registro: str | Path, corrida_id: str | None = None) -> dict[str, Any]:
    """Lee el JSONL y devuelve las cifras de una corrida (por omisión, la última).

    Args:
        ruta_registro: archivo ``registro.jsonl``.
        corrida_id: corrida que se mide; ``None`` toma la del último evento ``corrida_inicio``.

    Returns:
        ``corrida_id``, ``version``, ``documentos``, ``procesados``, ``fallidos``, ``duplicados``, ``pct_errores``,
        ``errores_por_tipo``, ``documentos_por_minuto``, ``confianza_media``, ``confianza_p10``, ``pct_revision``,
        ``causas_revision``, ``caracteres_por_pagina`` (mediana y mínimo de los PDF digitales), ``pct_campos_nulos``
        y ``nulos_por_tipo``.
    """
    eventos = []
    with Path(ruta_registro).open(encoding="utf-8") as archivo:
        for numero, linea in enumerate(archivo, 1):
            if not linea.strip():
                continue
            try:
                eventos.append(json.loads(linea))
            except json.JSONDecodeError as error:
                raise ValueError(f"{Path(ruta_registro).name}, línea {numero}: JSON no válido") from error
    inicios = [e for e in eventos if e.get("evento") == "corrida_inicio"]
    if corrida_id is None:
        if not inicios:
            raise ValueError(f"El registro {Path(ruta_registro).name} no tiene ningún evento corrida_inicio.")
        corrida_id = max(inicios, key=lambda e: str(e.get("ts", ""))).get("corrida_id")
    corrida = [e for e in eventos if e.get("corrida_id") == corrida_id]
    documentos = [e for e in corrida if str(e.get("evento", "")).startswith("documento_")]
    procesados_eventos = [e for e in documentos if e.get("evento") == "documento_procesado"]
    fallidos_eventos = [e for e in documentos if e.get("evento") == "documento_fallido"]
    duplicados = sum(e.get("evento") == "documento_duplicado" for e in documentos)
    total, procesados, fallidos = len(documentos), len(procesados_eventos), len(fallidos_eventos)

    marcas = []
    for e in corrida:
        if e.get("evento") in ("corrida_inicio", "corrida_fin") and e.get("ts"):
            try:
                marcas.append(datetime.fromisoformat(str(e["ts"]).replace("Z", "+00:00")))
            except ValueError:
                pass
    segundos = (max(marcas) - min(marcas)).total_seconds() if len(marcas) >= 2 else 0.0
    errores: dict[str, int] = {}
    for e in fallidos_eventos:
        clave = str(e.get("error") or "desconocido")
        errores[clave] = errores.get(clave, 0) + 1
    errores = dict(sorted(errores.items(), key=lambda par: (-par[1], par[0])))

    confianzas = [float(e["confianza"]) for e in procesados_eventos if e.get("confianza") is not None]
    confianza_media = statistics.fmean(confianzas) if confianzas else None
    if confianzas:
        ordenadas = sorted(confianzas)
        posicion = 0.1 * (len(ordenadas) - 1)
        inferior, superior = math.floor(posicion), math.ceil(posicion)
        confianza_p10 = ordenadas[inferior] + (ordenadas[superior] - ordenadas[inferior]) * (posicion - inferior)
    else:
        confianza_p10 = None
    revisar = sum(e.get("ruta") == "revisar" for e in procesados_eventos)

    densidades = [float(e.get("caracteres", 0)) / max(float(e.get("paginas") or 1), 1.0)
                  for e in procesados_eventos
                  if str(e.get("archivo", "")).lower().endswith(".pdf") and int(e.get("paginas_ocr") or 0) == 0]
    mediana = statistics.median(densidades) if densidades else None
    minimo = min(densidades) if densidades else None
    campos = sum(int(e.get("campos") or 0) for e in procesados_eventos)
    nulos = sum(int(e.get("campos_nulos") or 0) for e in procesados_eventos)
    acumulado: dict[str, list[int]] = {}
    for e in procesados_eventos:
        if int(e.get("campos") or 0) <= 0:
            continue
        par = acumulado.setdefault(str(e.get("tipo", "")), [0, 0])
        par[0] += int(e.get("campos") or 0)
        par[1] += int(e.get("campos_nulos") or 0)
    por_tipo = {tipo: round(n / c, 3) for tipo, (c, n) in sorted(acumulado.items())}
    inicio = next((e for e in inicios if e.get("corrida_id") == corrida_id), {})
    version = inicio.get("version")
    causas: dict[str, int] = {}
    for e in procesados_eventos:
        for causa in e.get("causas_revision") or []:
            causas[str(causa)] = causas.get(str(causa), 0) + 1
    return {
        "corrida_id": corrida_id, "version": version,
        "documentos": total, "procesados": procesados, "fallidos": fallidos, "duplicados": duplicados,
        "pct_errores": round(fallidos / total, 3) if total else 0.0, "errores_por_tipo": errores,
        "documentos_por_minuto": round(total / segundos * 60, 1) if segundos else None,
        "confianza_media": round(confianza_media, 3) if confianza_media is not None else None,
        "confianza_p10": round(confianza_p10, 3) if confianza_p10 is not None else None,
        "pct_revision": round(revisar / procesados, 3) if procesados else 0.0, "causas_revision": causas,
        "caracteres_por_pagina": {"mediana": round(mediana) if mediana is not None else None, "minimo": round(minimo) if minimo is not None else None},
        "pct_campos_nulos": round(nulos / campos, 3) if campos else 0.0, "nulos_por_tipo": por_tipo,
    }


def umbrales_de(cfg: Any) -> dict[str, float]:
    """Umbrales de la sección ``monitoreo`` del YAML. La confianza mínima es ``calidad.umbral_score``, salvo que el flujo fije la suya
    en ``monitoreo.umbral_confianza`` (calibrada con su línea base)."""
    monitoreo = dict(getattr(cfg, "monitoreo", None) or {})
    calidad = getattr(cfg, "calidad", None) or {}
    umbrales = {"umbral_confianza": float(calidad["umbral_score"])} if "umbral_score" in calidad else {}
    umbrales.update({clave: float(monitoreo[clave]) for clave in UMBRALES_POR_DEFECTO if clave in monitoreo})
    return {**UMBRALES_POR_DEFECTO, **umbrales}


def alertas(metricas: dict[str, Any], umbrales: dict[str, float]) -> list[str]:
    """Las cifras que cruzaron su umbral, una frase por alerta. Lista vacía: el tablero está en verde."""
    u = {**UMBRALES_POR_DEFECTO, **umbrales}
    salida = []
    if metricas["pct_errores"] > u["umbral_errores"]:
        salida.append(f"Errores: {_por_ciento(metricas['pct_errores'])} de los documentos falló (umbral {_por_ciento(u['umbral_errores'])}).")
    tope = u["factor_revision"] * u["revision_linea_base"]
    if metricas["pct_revision"] > tope:
        salida.append(f"Revisión: {_por_ciento(metricas['pct_revision'])} va a revisión humana (más de {u['factor_revision']:g} veces la línea base de "
                      f"{_por_ciento(u['revision_linea_base'])}).")
    if metricas["confianza_media"] is not None and metricas["confianza_media"] < u["umbral_confianza"]:
        salida.append(f"Confianza: la media es {_dos(metricas['confianza_media'])} (umbral {_dos(u['umbral_confianza'])}).")
    minimo = metricas["caracteres_por_pagina"]["minimo"]
    if minimo is not None and minimo < u["minimo_caracteres_pagina"]:
        salida.append(f"Texto: un PDF digital tiene {minimo} caracteres por página (mínimo {u['minimo_caracteres_pagina']:g}): puede estar truncado.")
    return salida


def tablero(metricas: dict[str, Any], avisos: list[str]) -> str:
    """El tablero en texto: las cuatro cifras principales y, debajo, las alertas (o «sin alertas»)."""
    caracteres = metricas["caracteres_por_pagina"]
    confianza = "sin dato" if metricas["confianza_media"] is None else _dos(metricas["confianza_media"])
    lineas = [
        f"Tablero de la corrida {metricas['corrida_id']} (versión {metricas['version']})",
        f"  Documentos: {metricas['documentos']} | procesados {metricas['procesados']} | fallidos {metricas['fallidos']} | "
        f"duplicados {metricas['duplicados']} | {str(metricas['documentos_por_minuto']).replace('.', ',')} por minuto",
        f"  % de errores: {_por_ciento(metricas['pct_errores'])} {metricas['errores_por_tipo'] or ''}".rstrip(),
        f"  Confianza media: {confianza} | % de revisión: {_por_ciento(metricas['pct_revision'])} {metricas['causas_revision'] or ''}".rstrip(),
        f"  Caracteres por página (PDF digitales): mediana {caracteres['mediana']}, mínimo {caracteres['minimo']} | "
        f"% de campos nulos: {_por_ciento(metricas['pct_campos_nulos'])}",
    ]
    lineas += [f"  ALERTA {aviso}" for aviso in avisos] or ["  Sin alertas: todas las cifras dentro de sus umbrales."]
    return "\n".join(lineas)
