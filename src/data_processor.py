"""Transformación y validación de establecimientos de salud."""

import re
import unicodedata
import numpy as np
import pandas as pd
from pandas import json_normalize


def _normalizar(texto):
    texto = unicodedata.normalize("NFKD", str(texto))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", texto.lower())


def _buscar_columna(columnas, *alternativas):
    indice = {_normalizar(c): c for c in columnas}
    for nombre in alternativas:
        clave = _normalizar(nombre)
        if clave in indice:
            return indice[clave]
    raise ValueError(
        "No se encontró ninguna columna requerida de: "
        + ", ".join(alternativas)
        + ". Columnas disponibles: "
        + ", ".join(str(c) for c in columnas[:24])
    )


def limpiar_datos(datos_json):
    """Devuelve un DataFrame homogéneo sin alterar el archivo fuente.

    Se conservan solo registros con identificación, región y comuna válidas.
    Urgencia se interpreta SI=1, NO=0 y NO APLICA / vacío=desconocido.
    """
    if isinstance(datos_json, dict):
        crudos = datos_json.get("result", {}).get("records", datos_json.get("records", []))
    elif isinstance(datos_json, list):
        crudos = datos_json
    else:
        raise ValueError("Formato de respuesta no admitido para el procesamiento.")
    if not isinstance(crudos, list) or not crudos:
        raise ValueError("No se encontraron registros válidos en la respuesta.")

    plano = json_normalize(crudos)
    if plano.empty:
        raise ValueError("El DataFrame de entrada está vacío.")

    campos = {
        "codigo": ("EstablecimientoCodigoVigente", "EstablecimientoCodigo", "Codigo Vigente", "codigo_establecimiento"),
        "nombre": ("EstablecimientoGlosa", "Nombre Oficial", "nombre_establecimiento"),
        "region": ("RegionGlosa", "Nombre Región", "region"),
        "comuna": ("ComunaGlosa", "Nombre Comuna", "comuna"),
        "tipo": ("TipoEstablecimientoGlosa", "Tipo Establecimiento", "tipo_establecimiento"),
        "urgencia_texto": ("TieneServicioUrgencia", "Tiene Servicio de Urgencia", "urgencia"),
    }
    renombres = {}
    for clave, opciones in campos.items():
        columna = _buscar_columna(list(plano.columns), *opciones)
        renombres[columna] = clave
    resultado = plano.rename(columns=renombres).copy()

    # Los códigos no son cantidades; se convierten a numéricos para validar y deduplicar.
    resultado["codigo"] = pd.to_numeric(resultado["codigo"], errors="coerce")
    resultado["codigo"] = resultado["codigo"].replace([np.inf, -np.inf], np.nan)
    for campo in ("region", "comuna", "nombre", "tipo", "urgencia_texto"):
        resultado[campo] = resultado[campo].astype("string").str.strip()
        resultado[campo] = resultado[campo].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})
    resultado = resultado.dropna(subset=["codigo", "region", "comuna", "nombre"])
    resultado = resultado.drop_duplicates(subset=["codigo"], keep="first")
    resultado["codigo"] = resultado["codigo"].astype("int64")
    resultado["tipo"] = resultado["tipo"].fillna("No informado")

    # No Aplica se mantiene como desconocido; no es lo mismo que un NO.
    urg = resultado["urgencia_texto"].fillna("").map(_normalizar)
    resultado["tiene_urgencia"] = pd.to_numeric(
        urg.map({"si": 1, "s": 1, "no": 0, "n": 0}), errors="coerce"
    )
    resultado["urgencia_estado"] = np.select(
        [resultado["tiene_urgencia"].eq(1), resultado["tiene_urgencia"].eq(0)],
        ["Sí", "No"],
        default="No informado / no aplica",
    )

    # Columna calculada obligatoria: indicador binario para análisis de cobertura.
    resultado["indicador_urgencia"] = resultado["tiene_urgencia"]

    # Conversión de fecha cuando la columna existe en la fuente.
    columnas = list(resultado.columns)
    try:
        fecha_col = _buscar_columna(
            columnas, "FechainicioFuncionamientoEstab", "Fecha Inicio Funcionamiento"
        )
        # dayfirst permite fechas de tipo dd-mm-aaaa de la documentación DEIS.
        resultado["fecha_inicio"] = pd.to_datetime(
            resultado[fecha_col], errors="coerce", dayfirst=True
        )
    except ValueError:
        resultado["fecha_inicio"] = pd.NaT

    resultado["anio_inicio"] = resultado["fecha_inicio"].dt.year.astype("Int64")
    columnas_salida = [
        "codigo", "nombre", "region", "comuna", "tipo", "urgencia_estado",
        "tiene_urgencia", "indicador_urgencia", "fecha_inicio", "anio_inicio"
    ]
    return resultado[columnas_salida].sort_values(["region", "comuna", "nombre"]).reset_index(drop=True)


def indicadores(df, referencia=None):
    """Resumen sin confundir no aplica con ausencia de urgencias."""
    evaluados = df["indicador_urgencia"].dropna()
    n = int(len(df))
    con_urgencia = int(evaluados.sum()) if not evaluados.empty else 0
    porcentaje = float(evaluados.mean() * 100) if not evaluados.empty else np.nan
    if referencia is None:
        referencia = df
    ref = referencia["indicador_urgencia"].dropna()
    pct_ref = float(ref.mean() * 100) if not ref.empty else np.nan
    diferencia_pp = porcentaje - pct_ref if np.isfinite(porcentaje) and np.isfinite(pct_ref) else np.nan
    return {
        "total_establecimientos": n,
        "con_urgencia": con_urgencia,
        "evaluados": int(len(evaluados)),
        "sin_clasificar": n - int(len(evaluados)),
        "porcentaje_urgencia": porcentaje,
        "promedio_nacional": pct_ref,
        "diferencia_pp": diferencia_pp,
        "total_comunas": int(df["comuna"].nunique()),
    }
