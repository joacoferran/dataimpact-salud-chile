# DataImpact: Observatorio de establecimientos de salud en Chile

Proyecto para la Solemne 3 de Taller de Programación II, Universidad San Sebastián.
**Estudiantes:** Joaquín Ferran.

## Pregunta ciudadana

¿Cómo se distribuyen los establecimientos de salud del registro DEIS/MINSAL entre regiones, comunas y tipos, y qué proporción declara servicios de urgencia?

La app ayuda a observar diferencias **del registro de establecimientos**. No mide población cubierta, tiempos de espera, disponibilidad actual ni garantiza atención.

## Fuente oficial

- Portal: https://datos.gob.cl/dataset/establecimientos-de-salud-vigentes/resource/2c44d782-3365-44e3-aefb-2c8b8363a1bc
- API CKAN: https://datos.gob.cl/api/3/action/datastore_search
- Resource ID: `2c44d782-3365-44e3-aefb-2c8b8363a1bc`
- Organismo: Departamento de Estadísticas e Información de Salud, Ministerio de Salud de Chile.
- Metadatos consultados: publicación del 25-11-2026; DataStore marcado como activo. **La respuesta JSON completa no pudo ejecutarse en el entorno de elaboración**. La conectividad y los nombres de los campos deben validarse en un equipo con acceso a Internet antes de entregar.

## Estructura

```text
data_impact/
├── app.py                  # Streamlit y filtros
├── requirements.txt        # Dependencias
├── README.md               # Este documento
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── api_client.py        # requests.get / CKAN
│   ├── data_processor.py    # json_normalize, limpieza e indicadores
│   └── visualizations.py    # Plotly y Seaborn
└── tests/
    └── test_processor.py   # Pruebas unitarias con datos simulados
```

## Ejecución local (Windows / VS Code)

```bash
cd data_impact
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

La app lee la API **al abrirse**, con caché de una hora. No se incluyen datos ficticios en producción. Si falla la fuente, se informa claramente al usuario.

Para ejecutar las pruebas de los módulos sin conectar con la API, instalar también `pytest` y ejecutar `python -m pytest -q`. Los casos en `tests/` son datos de laboratorio; **no son registros del DEIS y no se deben citar como hallazgos**.

## Métricas

- `total_establecimientos`: centros válidos según los filtros.
- `con_urgencia`: centros con respuesta SI.
- `porcentaje_urgencia`: centros SI / (SI + NO) × 100.
- `diferencia_pp`: porcentaje filtrado menos porcentaje nacional, en puntos porcentuales.
- `sin_clasificar`: casos que informan No aplica o no traen dato, excluidos de la tasa.

**Nota metodológica:** el porcentaje NO es una tasa de cobertura poblacional. Los establecimientos pueden ser de tipologías muy distintas y algunas unidades quedan en la categoría No Aplica.

## Despliegue en GitHub y Streamlit

1. Crear un repositorio GitHub público llamado `dataimpact-salud-chile`.
2. Subir todos los archivos de esta carpeta, conservando el directorio `/src`.
3. Revisar que el repositorio muestre `app.py` y `requirements.txt` en la raíz.
4. Entrar en https://share.streamlit.io/ con GitHub, pulsar **Create app**, elegir el repositorio, rama `main` y archivo `app.py`.
5. Esperar a que finalice el despliegue, comprobar las tres pestañas y filtros, y probar el botón CSV.
6. Copiar la URL pública efectiva y la URL real del repositorio en la entrega al profesor.

**Pendiente:** no se generaron URLs de GitHub ni de Streamlit porque no se publicó en una cuenta.

## Limitaciones y mantenimiento

- Depende de la disponibilidad del DataStore CKAN y de la estructura de columnas del DEIS.
- Si la API cambia, revisar el error mostrado en pantalla y actualizar equivalencias en `data_processor.py`.
- Los datos provienen de un registro administrativo y no sustituyen información clínica o avisos oficiales de urgencia.
- El portal podría aplicar paginación o límites distintos; el cliente valida que se haya recibido el total reportado, antes de analizar.

## Cambios respecto a la guía de Superstore

Se reemplazó el archivo local de ventas por una API pública de Chile, se separaron los módulos y se agregaron `st.tabs`, metodología desplegable, gráficos Plotly + Seaborn, indicadores relativos y descarga CSV.
