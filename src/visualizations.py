"""Gráficos del observatorio. Reciben solamente los datos filtrados."""

import matplotlib.pyplot as plt
import plotly.express as px
import seaborn as sns
import pandas as pd


def grafico_plotly_urgencias(df):
    resumen = (
        df.groupby("region", as_index=False)
        .agg(con_urgencia=("indicador_urgencia", "sum"), evaluados=("indicador_urgencia", "count"))
    )
    resumen = resumen[resumen["evaluados"] > 0].copy()
    resumen["porcentaje"] = resumen["con_urgencia"] / resumen["evaluados"] * 100
    fig = px.bar(
        resumen.sort_values("porcentaje", ascending=True),
        x="porcentaje", y="region", orientation="h",
        color="porcentaje", color_continuous_scale="Blues",
        labels={"porcentaje": "Establecimientos con urgencia (%)", "region": "Región"},
        title="Proporción de establecimientos con servicio de urgencia",
        hover_data={"evaluados": True, "con_urgencia": True},
    )
    fig.update_layout(showlegend=False, coloraxis_showscale=False, height=max(430, 42 * len(resumen) + 100))
    return fig


def grafico_plotly_tipos(df):
    tabla = df.groupby("tipo", dropna=False).size().reset_index(name="establecimientos")
    tabla = tabla.sort_values("establecimientos", ascending=False).head(12)
    fig = px.bar(
        tabla, x="establecimientos", y="tipo", orientation="h",
        title="Tipos de establecimientos más frecuentes (hasta 12)",
        labels={"establecimientos": "Cantidad", "tipo": "Tipo de establecimiento"},
        color="establecimientos", color_continuous_scale="Teal",
    )
    fig.update_layout(coloraxis_showscale=False, height=max(420, 38 * len(tabla) + 100))
    fig.update_yaxes(categoryorder="total ascending")
    return fig


def grafico_seaborn_comunas(df):
    """Distribución (boxplot) de establecimientos por comuna, según región."""
    por_comuna = df.groupby(["region", "comuna"], as_index=False).size()
    por_comuna = por_comuna.rename(columns={"size": "establecimientos"})
    regiones = por_comuna.groupby("region")["establecimientos"].median().sort_values().index
    alto = min(max(4.5, 0.38 * len(regiones) + 1.7), 12)
    fig, ax = plt.subplots(figsize=(10, alto))
    sns.boxplot(
        data=por_comuna, x="establecimientos", y="region", order=regiones,
        ax=ax, color="#76a6be", fliersize=3,
    )
    ax.set_title("Distribución de establecimientos por comuna")
    ax.set_xlabel("Número de establecimientos por comuna")
    ax.set_ylabel("")
    ax.grid(axis="x", linestyle="--", alpha=0.2)
    fig.tight_layout()
    return fig
