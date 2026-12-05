
# Global Power Plant Dashboard

## Descripción del proyecto

Dashboard interactivo desarrollado con Python y Streamlit para
comunicar los resultados del análisis exploratorio de datos de
Global Power Plant Database.

El proyecto corresponde a la Tarea 4 del curso Programación para
el Análisis de Datos de la Universidad Nacional Abierta y a
Distancia (UNAD).

## Información académica

- Universidad: UNAD.
- Curso: Programación para el Análisis de Datos.
- Código del curso: 203008069.
- Estudiante: Alveiro Pedrozo Pedrozo.
- Grupo: 06.
- Año: 2026.

## Objetivo

Facilitar la exploración y comprensión de la información sobre
centrales eléctricas mediante indicadores, filtros interactivos,
visualizaciones y una narrativa orientada a usuarios sin
conocimientos especializados en análisis de datos.

## Conjunto de datos

Se utiliza Global Power Plant Database, con 28.664 registros
y 22 variables en el archivo seleccionado para la actividad.

Las principales variables analizadas son:

- fuel1: fuente de energía.
- capacity_mw: capacidad instalada en MW.
- estimated_generation_gwh: generación estimada en GWh.
- country: país.
- commissioning_year: año de puesta en servicio.

## Funcionalidades

- Filtros por fuente de energía y capacidad instalada.
- Indicadores dinámicos.
- Exploración y exportación de datos en formato CSV.
- Estadísticas descriptivas.
- Visualizaciones interactivas.
- Comparación estadística mediante la prueba t de Welch.
- Interpretación dinámica de los resultados.
- Narrativa analítica general para audiencia no técnica.
- Restablecimiento de filtros.

## Tecnologías utilizadas

- Python.
- Streamlit.
- Pandas.
- Plotly.
- SciPy.
- GitHub.
- Streamlit Community Cloud.

## Estructura del repositorio

- app.py: código principal del dashboard.
- requirements.txt: dependencias del proyecto.
- global_power_plant_database.csv: conjunto de datos.
- .streamlit/config.toml: configuración del tema visual.
- README.md: documentación del proyecto.
- .gitignore: exclusión de archivos innecesarios.

## Instalación y ejecución local

1. Descargar o clonar el repositorio.
2. Abrir una terminal en la carpeta del proyecto.
3. Crear un entorno virtual de Python.
4. Activar el entorno virtual.
5. Instalar las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

6. Ejecutar la aplicación:

   ```bash
   python -m streamlit run app.py
   ```

7. Acceder desde el navegador a:

   http://localhost:8501

## Principales hallazgos

- Las centrales hidroeléctricas, solares y eólicas son las
  más numerosas dentro del conjunto de datos analizado.
- Existe una relación positiva fuerte entre la capacidad
  instalada y la generación estimada de energía.
- La correlación general obtenida es de 0,909.
- Las centrales hidroeléctricas presentan una capacidad
  instalada promedio superior a las centrales solares.

Los resultados no demuestran causalidad ni permiten determinar
por sí solos la eficiencia o rentabilidad de las centrales.


## Publicación del dashboard

La aplicación se encuentra publicada en Streamlit Community Cloud
y está disponible para consulta pública.

**Enlace al dashboard:**

[Acceder al Global Power Plant Dashboard](https://global-power-plant-dashboard.streamlit.app)

El funcionamiento de la aplicación fue validado mediante pruebas
de los filtros interactivos, indicadores, visualizaciones,
descarga de datos en formato CSV, prueba estadística y narrativa
analítica.

También se verificó el acceso público desde una ventana de
navegación de incógnito, sin necesidad de iniciar sesión.


## Vista del dashboard publicado

La siguiente imagen presenta la interfaz principal del dashboard
publicado en Streamlit Community Cloud.

![Vista general del dashboard publicado](dashboard_publicado.png)


## Fuente de datos y licencia

Global Power Plant Database.

Proyecto desarrollado por Global Energy Observatory, Google,
KTH Royal Institute of Technology, Enipedia y World Resources
Institute (WRI).

- Fuente: https://datasets.wri.org/datasets/global-power-plant-database
- Repositorio original: https://github.com/wri/global-power-plant-database
- Licencia de los datos: Creative Commons Attribution 4.0
  International (CC BY 4.0).
- https://creativecommons.org/licenses/by/4.0/

Se conserva el archivo CSV seleccionado para la actividad.
Los filtros, cálculos y visualizaciones se realizan dentro
de la aplicación.

El dashboard fue desarrollado con fines académicos.

## Autor

Alveiro Pedrozo Pedrozo

Universidad Nacional Abierta y a Distancia (UNAD) - 2026.

