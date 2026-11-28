"""Prueba del cliente HTTP: respuestas simuladas, sin atribuirlas al DEIS."""
from unittest.mock import patch
import pytest
from src.api_client import obtener_datos, ErrorDatos


class Respuesta:
    def __init__(self, registros, total, status_error=False):
        self.registros = registros
        self.total = total
        self.status_error = status_error

    def raise_for_status(self):
        if self.status_error:
            import requests
            raise requests.HTTPError("Respuesta 500")

    def json(self):
        return {"success": True, "result": {"records": self.registros, "total": self.total}}


class SesionSimulada:
    def __enter__(self):
        return self

    def __exit__(self, *_):
        return None

    def get(self, _url, params, **_kwargs):
        if params["offset"] == 0:
            return Respuesta([{"id": "1"}, {"id": "2"}], 3)
        return Respuesta([{"id": "3"}], 3)


class SesionFallida(SesionSimulada):
    def get(self, _url, params, **kwargs):
        return Respuesta([], 0, status_error=True)


def test_paginacion():
    with patch("src.api_client.requests.Session", return_value=SesionSimulada()):
        data = obtener_datos(limite_pagina=2)
    assert len(data["result"]["records"]) == 3


def test_error_de_red():
    with patch("src.api_client.requests.Session", return_value=SesionFallida()):
        with pytest.raises(ErrorDatos):
            obtener_datos()
