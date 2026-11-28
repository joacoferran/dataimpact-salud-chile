"""Pruebas de lógica usando filas de ejemplo SINTÉTICAS, no cifras reales DEIS."""
import math
import pytest

from src.data_processor import limpiar_datos, indicadores
from src.visualizations import grafico_seaborn_comunas, grafico_plotly_urgencias


@pytest.fixture
def muestra():
    return {"result": {"records": [
        {"EstablecimientoCodigoVigente": "101", "EstablecimientoGlosa": "Centro prueba A", "RegionGlosa": "R1", "ComunaGlosa": "C1", "TipoEstablecimientoGlosa": "T1", "TieneServicioUrgencia": "SI", "FechainicioFuncionamientoEstab": "02-03-2021"},
        {"EstablecimientoCodigoVigente": "102", "EstablecimientoGlosa": "Centro prueba B", "RegionGlosa": "R1", "ComunaGlosa": "C2", "TipoEstablecimientoGlosa": "T1", "TieneServicioUrgencia": "NO", "FechainicioFuncionamientoEstab": "05-04-2020"},
        {"EstablecimientoCodigoVigente": "103", "EstablecimientoGlosa": "Centro prueba C", "RegionGlosa": "R2", "ComunaGlosa": "C3", "TipoEstablecimientoGlosa": "T2", "TieneServicioUrgencia": "No Aplica", "FechainicioFuncionamientoEstab": ""},
        {"EstablecimientoCodigoVigente": "104", "EstablecimientoGlosa": "Centro prueba D", "RegionGlosa": "R2", "ComunaGlosa": "C4", "TipoEstablecimientoGlosa": "T2", "TieneServicioUrgencia": "SI", "FechainicioFuncionamientoEstab": "01-01-2019"},
        {"EstablecimientoCodigoVigente": "104", "EstablecimientoGlosa": "Centro duplicado", "RegionGlosa": "R2", "ComunaGlosa": "C4", "TipoEstablecimientoGlosa": "T2", "TieneServicioUrgencia": "SI"},
        {"EstablecimientoCodigoVigente": None, "EstablecimientoGlosa": "Sin código", "RegionGlosa": "R1", "ComunaGlosa": "C1", "TipoEstablecimientoGlosa": "T1", "TieneServicioUrgencia": "SI"},
    ]}}


def test_limpiar_y_convertir(muestra):
    df = limpiar_datos(muestra)
    assert len(df) == 4
    assert df["codigo"].dtype.kind in "iu"
    assert df.loc[df.codigo == 101, "anio_inicio"].iloc[0] == 2021
    assert df.loc[df.codigo == 103, "indicador_urgencia"].isna().iloc[0]


def test_indicadores_denominador(muestra):
    df = limpiar_datos(muestra)
    datos = indicadores(df)
    assert datos["con_urgencia"] == 2
    assert datos["evaluados"] == 3
    assert datos["sin_clasificar"] == 1
    assert math.isclose(datos["porcentaje_urgencia"], 200 / 3)


def test_graficos_sinteticos(muestra):
    df = limpiar_datos(muestra)
    assert len(grafico_plotly_urgencias(df).data) > 0
    fig = grafico_seaborn_comunas(df)
    assert len(fig.axes) == 1
    import matplotlib.pyplot as plt
    plt.close(fig)


def test_falta_columna(muestra):
    del muestra["result"]["records"][0]["ComunaGlosa"]
    # Los otros registros todavía mantienen la columna, pero este se descarta al limpiar.
    assert len(limpiar_datos(muestra)) == 3
