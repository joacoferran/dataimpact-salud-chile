"""Interfaz Streamlit: DataImpact - Observatorio de establecimientos de salud."""

import math
import streamlit as st

from src.api_client import CATALOGO_URL, RESOURCE_ID, ErrorDatos, obtener_datos
from src.data_processor import indicadores, limpiar_datos
from src.visualizations import (
    grafico_plotly_urgencias,
    grafico_plotly_tipos,
    grafico_seaborn_comunas,
)

st.set_page_config(page_title="DataImpact | Salud en Chile", page_icon="🏥", layout="wide")
st.title("🏥 DataImpact: Observatorio de Establecimientos de Salud")
st.caption("Datos oficiales DEIS / Ministerio de Salud • Consulta vía datos.gob.cl")
st.info(
    "Esta plataforma analiza establecimientos registrados y la clasificación de sus "
    "servicios de urgencia. No mide tiempos de espera ni garantiza atención inmediata."
)


@st.cache_data(ttl=3600, show_spinner="Consultando el registro oficial de salud...")
def cargar_datos():
    respuesta = obtener_datos()
    return limpiar_datos(respuesta)


try:
    df = cargar_datos()
except (ErrorDatos, ValueError, KeyError) as error:
    st.error(f"No fue posible cargar datos oficiales: {error}")
    st.markdown(f"[Consultar la fuente en datos.gob.cl]({CATALOGO_URL})")
    st.stop()

st.sidebar.header("Filtros")
regiones = sorted(df["region"].dropna().unique().tolist())
region_sel = st.sidebar.multiselect("Región", regiones, default=regiones)
comunas_disponibles = sorted(df.loc[df["region"].isin(region_sel), "comuna"].unique().tolist())
comuna_sel = st.sidebar.multiselect("Comuna", comunas_disponibles, default=comunas_disponibles)
tipos_disponibles = sorted(df["tipo"].dropna().unique().tolist())
tipo_sel = st.sidebar.multiselect("Tipo de establecimiento", tipos_disponibles, default=tipos_disponibles)

filtrados = df.loc[
    df["region"].isin(region_sel)
    & df["comuna"].isin(comuna_sel)
    & df["tipo"].isin(tipo_sel)
].copy()

with st.expander("Metodología y fuente", expanded=False):
    st.markdown(
        f"""**Fuente:** Registro de Establecimientos de Salud, DEIS/MINSAL,
        publicado en [datos.gob.cl]({CATALOGO_URL}). ID del recurso: `{RESOURCE_ID}`.

        **Proceso:** Se consulta la API CKAN usando paginación, se aplana la respuesta JSON,
        se convierten códigos a números y las fechas a formato fecha cuando están
        disponibles, se eliminan registros sin identificación o ubicación válida,
        y se quitan duplicados por código. Se crea `indicador_urgencia`, que toma
        valor 1 si el establecimiento declara 'Sí' y 0 si declara 'No'.

        **Importante:** Los registros con 'No aplica' o sin clasificación no
        participan en el denominador de los porcentajes. Por lo tanto, este
        porcentaje describe el grupo con clasificación conocida, no la cobertura
        real ni el acceso clínico de la población. Los resultados cambian cuando
        se actualiza el registro oficial. La tasa se calcula sin ajustar por población.
        """
    )

p1, p2, p3 = st.tabs(["Resumen Ejecutivo", "Análisis Detallado", "Datos Crudos"])

with p1:
    st.subheader("Panorama del registro")
    if filtrados.empty:
        st.warning("No hay establecimientos con la combinación de filtros elegida.")
    else:
        datos = indicadores(filtrados, referencia=df)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Establecimientos", f"{datos['total_establecimientos']:,}".replace(",", "."))
        c2.metric("Con urgencia declarada", f"{datos['con_urgencia']:,}".replace(",", "."))
        c3.metric("Con urgencia entre evaluados", f"{datos['porcentaje_urgencia']:.1f}%" if math.isfinite(datos["porcentaje_urgencia"]) else "Sin dato")
        c4.metric("Vs. porcentaje nacional", f"{datos['diferencia_pp']:+.1f} pp" if math.isfinite(datos["diferencia_pp"]) else "Sin dato")
        st.caption(
            f"Base de la proporción: {datos['evaluados']} establecimientos con respuesta Sí/No. "
            f"Excluidos por No aplica o sin información: {datos['sin_clasificar']}. "
            f"Referencia nacional del registro: {datos['promedio_nacional']:.1f}% "
            "si existen clasificaciones disponibles."
        )
        if datos["evaluados"]:
            st.plotly_chart(grafico_plotly_urgencias(filtrados), use_container_width=True)
        else:
            st.warning("No hay respuestas Sí/No para construir el gráfico de urgencias.")
        st.write("**Lectura del gráfico:** permite contrastar la proporción de establecimientos con urgencia declarada entre regiones; no demuestra suficiencia de oferta.")

with p2:
    st.subheader("Análisis por región, comuna y tipo")
    if filtrados.empty:
        st.warning("Ajusta los filtros para ver los gráficos.")
    else:
        st.markdown("**Distribución por comuna (Seaborn)**")
        fig = grafico_seaborn_comunas(filtrados)
        st.pyplot(fig, use_container_width=True)
        import matplotlib.pyplot as plt
        plt.close(fig)
        st.caption("Cada caja resume cuántos establecimientos tiene cada comuna de una región. Un valor alto no implica buena cobertura: no se ajusta por habitantes.")
        st.markdown("**Composición por tipo de establecimiento (Plotly)**")
        st.plotly_chart(grafico_plotly_tipos(filtrados), use_container_width=True)

with p3:
    st.subheader("Datos procesados")
    st.caption(f"Se visualizan {len(filtrados)} registros; los filtros también se aplican a la descarga.")
    st.dataframe(filtrados, use_container_width=True, hide_index=True)
    csv = filtrados.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Descargar datos filtrados (CSV)", data=csv,
        file_name="dataimpact_establecimientos_filtrados.csv",
        mime="text/csv",
    )

st.caption("Proyecto académico • Taller de Programación II • Joaquín Ferran")
