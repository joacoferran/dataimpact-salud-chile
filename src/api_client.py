"""Conexión con el DataStore de datos.gob.cl (CKAN)."""

import requests

API_URL = "https://datos.gob.cl/api/3/action/datastore_search"
RESOURCE_ID = "2c44d782-3365-44e3-aefb-2c8b8363a1bc"
CATALOGO_URL = (
    "https://datos.gob.cl/dataset/establecimientos-de-salud-vigentes/"
    "resource/2c44d782-3365-44e3-aefb-2c8b8363a1bc"
)


class ErrorDatos(RuntimeError):
    """Error controlado de lectura desde la fuente oficial."""


def obtener_datos(resource_id=RESOURCE_ID, limite_pagina=1000, max_registros=30000):
    """Descarga todas las páginas CKAN disponibles, hasta el máximo de seguridad.

    No utiliza datos de demostración cuando la API falla. La app debe mostrar
    el error para evitar que un dato ficticio parezca información del MINSAL.
    """
    if limite_pagina <= 0 or max_registros <= 0:
        raise ValueError("Los límites de consulta deben ser mayores a cero.")

    registros = []
    total_reportado = None
    offset = 0

    with requests.Session() as sesion:
        while offset < max_registros:
            lote = min(limite_pagina, max_registros - offset)
            try:
                respuesta = sesion.get(
                    API_URL,
                    params={"resource_id": resource_id, "limit": lote, "offset": offset},
                    timeout=30,
                    headers={"Accept": "application/json", "User-Agent": "DataImpact-Uss/1.0"},
                )
                respuesta.raise_for_status()
                contenido = respuesta.json()
            except (requests.RequestException, ValueError) as error:
                raise ErrorDatos(f"No se pudieron consultar los datos del portal: {error}") from error

            if not isinstance(contenido, dict) or contenido.get("success") is not True:
                raise ErrorDatos("La API respondió sin confirmar el éxito de la consulta.")

            resultado = contenido.get("result", {})
            pagina = resultado.get("records", [])
            if not isinstance(pagina, list):
                raise ErrorDatos("La respuesta no contiene una lista de registros.")
            try:
                total_reportado = int(resultado.get("total", 0)) or total_reportado
            except (TypeError, ValueError):
                pass

            if not pagina:
                break
            registros.extend(pagina)
            offset += len(pagina)
            if len(pagina) < lote or (total_reportado is not None and offset >= total_reportado):
                break

    if not registros:
        raise ErrorDatos("La API no devolvió registros para este recurso.")
    if total_reportado is not None and total_reportado > len(registros):
        raise ErrorDatos(
            f"La API informa {total_reportado} registros, pero solo se recuperaron "
            f"{len(registros)}. Revise el límite y la conectividad antes de analizar."
        )
    return {"result": {"records": registros, "total": total_reportado or len(registros)}}
