from pathlib import Path
import math
import pandas as pd
import streamlit as st
import plotly.express as px
from scipy.stats import ttest_ind

st.set_page_config(page_title='Panorama mundial de centrales eléctricas', page_icon='⚡', layout='wide')
ARCHIVO = Path(__file__).parent / 'global_power_plant_database.csv'
ETIQUETAS = {'name':'Central eléctrica','country_long':'País','fuel1':'Fuente de energía','capacity_mw':'Capacidad instalada (MW)','estimated_generation_gwh':'Generación estimada (GWh)','commissioning_year':'Año de puesta en servicio'}
TRADUCCION = {'Hydro':'Hidroeléctrica','Solar':'Solar','Wind':'Eólica','Gas':'Gas','Oil':'Petróleo','Coal':'Carbón','Biomass':'Biomasa','Waste':'Residuos','Nuclear':'Nuclear','Geothermal':'Geotérmica','Cogeneration':'Cogeneración','Storage':'Almacenamiento','Other':'Otras','Wave and Tidal':'Olas y mareas','Petcoke':'Coque de petróleo'}
NUMERICAS = ['capacity_mw','estimated_generation_gwh','commissioning_year']

# Carga selectiva y validación. La fecha de modificación invalida la caché.
@st.cache_data
def cargar_datos(ruta, modificacion):
    faltantes = set(ETIQUETAS) - set(pd.read_csv(ruta, nrows=0).columns)
    if faltantes:
        raise ValueError('Columnas faltantes: ' + ', '.join(sorted(faltantes)))
    df = pd.read_csv(ruta, usecols=list(ETIQUETAS))
    for col in NUMERICAS:
        df[col] = pd.to_numeric(df[col], errors='coerce').replace([float('inf'), -float('inf')], float('nan'))
    return df

def formato(valor, unidad=''):
    return f'{valor:,.2f} {unidad}'.strip() if pd.notna(valor) else 'Sin datos'

def nombre_fuente(valor):
    return TRADUCCION.get(valor, valor) if pd.notna(valor) else 'Sin información'

# Sincronización de controles mediante callbacks, antes de volver a ejecutar.
def aplicar_filtros(df):
    minimo, maximo = map(float, (df.capacity_mw.min(), df.capacity_mw.max()))
    estado = st.session_state
    def restablecer():
        estado.fuente = 'Todas'
        estado.rango = (minimo, maximo)
        estado.desde, estado.hasta = minimo, maximo
    def desde_slider():
        estado.desde, estado.hasta = estado.rango
    def desde_campos():
        if estado.desde <= estado.hasta:
            estado.rango = (estado.desde, estado.hasta)
    if 'rango' not in estado:
        restablecer()
    with st.sidebar:
        st.header('Filtros de exploración')
        st.button('Restablecer filtros', on_click=restablecer)
        fuente = st.selectbox('Fuente de energía', ['Todas'] + sorted(df.fuel1.dropna().unique(), key=nombre_fuente), key='fuente', format_func=nombre_fuente, help='Seleccione una tecnología o todas las fuentes.')
        if minimo < maximo:
            st.slider('Capacidad instalada (MW)', minimo, maximo, key='rango', on_change=desde_slider, help='Delimite el rango de capacidad de las centrales.')
            st.number_input('Desde (MW)', minimo, maximo, key='desde', on_change=desde_campos, format='%.2f')
            st.number_input('Hasta (MW)', minimo, maximo, key='hasta', on_change=desde_campos, format='%.2f')
            if estado.desde > estado.hasta:
                st.warning('El mínimo debe ser menor o igual al máximo. Se mantiene el último rango válido.')
        else:
            st.caption(f'Capacidad única: {minimo} MW')
        mascara = df.capacity_mw.between(*estado.rango)
        if fuente != 'Todas':
            mascara &= df.fuel1.eq(fuente)
        datos = df.loc[mascara].copy()
        st.caption(f'Registros seleccionados: {len(datos):,} de {len(df):,}')
        st.caption('Welch utiliza los datos originales, sin filtros.')
    return datos

def calcular_resumen(datos):
    return datos[NUMERICAS[:2]].agg(['mean','std','count','median','sum'])

def mostrar_indicadores(df, datos):
    st.header('1. Indicadores principales')
    for col, titulo, valor, total, unidad in zip(st.columns(3), ['Centrales eléctricas','Capacidad instalada total','Generación estimada total'], [len(datos),datos.capacity_mw.sum(min_count=1),datos.estimated_generation_gwh.sum(min_count=1)], [len(df),df.capacity_mw.sum(min_count=1),df.estimated_generation_gwh.sum(min_count=1)], ['', 'MW','GWh']):
        col.metric(titulo, f'{valor:,}' if not unidad else formato(valor, unidad))
        col.caption(f'{valor/total:.1%} del total registrado' if pd.notna(valor) and pd.notna(total) and total != 0 else 'Participación no disponible')
    st.caption('Los totales utilizan los valores disponibles, sin sustituir faltantes por cero.')

def mostrar_exploracion(datos, resumen):
    st.header('2. Exploración de datos')
    tabla = datos[list(ETIQUETAS)].rename(columns=ETIQUETAS)
    tabla['Fuente de energía'] = tabla['Fuente de energía'].map(nombre_fuente)
    st.dataframe(tabla, hide_index=True, column_config={ETIQUETAS[c]:st.column_config.NumberColumn(ETIQUETAS[c], format='%.2f') for c in NUMERICAS[:2]})
    st.download_button('Descargar selección CSV', tabla.to_csv(index=False).encode('utf-8-sig'), 'centrales_filtradas.csv', 'text/csv')
    st.subheader('Estadísticas descriptivas')
    for variable, unidad in zip(NUMERICAS[:2], ['MW','GWh']):
        st.write(f'**{ETIQUETAS[variable]}**')
        a,b,c = st.columns(3)
        a.metric('Media', formato(resumen.loc['mean',variable], unidad))
        b.metric('Desviación estándar', formato(resumen.loc['std',variable], unidad))
        c.metric('Registros válidos', f"{int(resumen.loc['count',variable]):,}")
    st.caption('La media es el promedio; la desviación estándar indica cuánto varían los valores.')
    faltantes = datos[['fuel1']+NUMERICAS].isna().sum().rename(index=ETIQUETAS)
    st.dataframe(pd.DataFrame({'Faltantes':faltantes,'Porcentaje (%)':(100*faltantes/len(datos)).round(2)}))

def mostrar_visualizaciones(datos, frecuencia, pares, colores):
    st.header('3. Visualizaciones interactivas')
    t1,t2,t3,t4 = st.tabs(['Fuentes de energía','Capacidad instalada','Capacidad y generación','Tendencia temporal'])
    with t1:
        tabla = frecuencia.rename_axis('Fuente').reset_index(name='Cantidad')
        fig = px.bar(tabla, x='Cantidad', y='Fuente', color='Fuente', orientation='h', color_discrete_map=colores, title='Cantidad de centrales por fuente de energía')
        fig.update_yaxes(categoryorder='total ascending')
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig)
        st.caption('Más centrales no significa necesariamente mayor capacidad total.')
    with t2:
        ampliar = st.checkbox('Ampliar el 90 % de centrales de menor capacidad')
        limite = datos.capacity_mw.quantile(.9)
        vista = datos.loc[datos.capacity_mw.le(limite)] if ampliar else datos
        st.plotly_chart(px.histogram(vista,x='capacity_mw',nbins=50,labels=ETIQUETAS,title='Distribución de capacidad instalada').update_yaxes(title='Cantidad de centrales'))
        st.caption(f'Vista: {len(vista):,} de {len(datos):,} centrales. No modifica los demás resultados.')
    with t3:
        log = st.checkbox('Escala logarítmica en ambos ejes')
        vista = pares.loc[pares.capacity_mw.gt(0) & pares.estimated_generation_gwh.gt(0)] if log else pares
        if vista.empty:
            st.info('No hay pares válidos para esta vista.')
        else:
            st.plotly_chart(px.scatter(vista,x='capacity_mw',y='estimated_generation_gwh',color='fuente_es',color_discrete_map=colores,hover_name='name',hover_data=['country_long'],opacity=.6,log_x=log,log_y=log,labels={**ETIQUETAS,'fuente_es':'Fuente de energía'},title='Capacidad instalada y generación estimada'))
        st.caption(f'{len(vista):,} pares visibles de {len(pares):,} válidos. La escala logarítmica excluye valores no positivos solo de esta vista.')
    with t4:
        anio = datos.commissioning_year
        temporal = datos.loc[anio.between(1900,2020) & anio.mod(1).eq(0)]
        if temporal.empty:
            st.info('No hay años válidos para esta selección.')
        else:
            tendencia = temporal.groupby('commissioning_year',as_index=False).capacity_mw.sum()
            st.plotly_chart(px.line(tendencia,x='commissioning_year',y='capacity_mw',markers=True,labels=ETIQUETAS,title='Capacidad de centrales por año de puesta en servicio'))
        st.caption(f'{len(temporal):,} centrales con año válido (1900–2020). No representa capacidad acumulada ni generación histórica.')

# Welch se calcula sobre los datos originales y se almacena en caché.
@st.cache_data
def realizar_prueba_welch(df):
    grupos = [df.loc[df.fuel1.eq(f), 'capacity_mw'].dropna() for f in ['Hydro','Solar']]
    tabla = pd.DataFrame({'Fuente':['Hidroeléctrica','Solar'],'Registros':[len(g) for g in grupos],'Media (MW)':[g.mean() for g in grupos],'Desviación estándar (MW)':[g.std() for g in grupos]})
    t,p = ttest_ind(*grupos,equal_var=False) if all(len(g)>=2 for g in grupos) else (float('nan'),float('nan'))
    return tabla,t,p

def mostrar_welch(df):
    st.header('4. Validación estadística')
    st.write('Comparación de capacidad promedio entre centrales hidroeléctricas y solares, sin aplicar los filtros.')
    tabla,t,p = realizar_prueba_welch(df)
    st.dataframe(tabla.round(2),hide_index=True)
    a,b,c = st.columns(3)
    a.metric('Estadístico t',f'{t:.4f}' if pd.notna(t) else 'Sin datos')
    b.metric('Valor p',f'{p:.4e}' if pd.notna(p) else 'Sin datos')
    c.metric('Nivel de significancia','5 %')
    st.write('Hipótesis nula: los promedios son iguales. Hipótesis alternativa: son diferentes.')
    if pd.isna(p):
        st.warning('No se obtuvo una comparación válida.')
    elif p < .05:
        mayor = tabla.loc[tabla['Media (MW)'].idxmax(),'Fuente']
        st.success(f'Existe evidencia de una diferencia entre los promedios. El grupo {mayor.lower()} presenta la mayor capacidad promedio registrada.')
    else:
        st.info('No se encontró evidencia suficiente de una diferencia entre los promedios.')
    st.caption('La prueba no demuestra mayor eficiencia ni rentabilidad. Los valores extremos y la asimetría afectan la interpretación.')

def mostrar_hallazgos(datos,resumen,frecuencia,pares):
    st.header('5. Principales hallazgos de la selección actual')
    conocidas = frecuencia.drop('Sin información',errors='ignore')
    if not conocidas.empty:
        st.write(f'La fuente más frecuente en la selección es **{conocidas.idxmax()}**, con {conocidas.max():,} centrales.')
    media, mediana = resumen.loc['mean','capacity_mw'], resumen.loc['median','capacity_mw']
    st.write(f'Capacidad promedio: {formato(media,"MW")}; mediana: {formato(mediana,"MW")}. La mediana divide los registros ordenados en dos mitades.')
    if media > mediana:
        st.write('El promedio supera la mediana; las centrales de mayor capacidad pueden elevarlo.')
    if len(pares)>=3 and pares[NUMERICAS[:2]].nunique().gt(1).all():
        r = pares.capacity_mw.corr(pares.estimated_generation_gwh)
        intensidad = 'fuerte' if abs(r)>=.7 else 'moderada' if abs(r)>=.4 else 'débil'
        direccion = 'positiva' if r>0 else 'negativa' if r<0 else 'nula'
        st.metric('Correlación de Pearson',f'{r:.3f}')
        st.write(f'Asociación lineal {direccion} ({intensidad}, según una escala descriptiva orientativa), basada en {len(pares):,} pares válidos. No demuestra causalidad.')
    else:
        st.info('No hay variación o pares suficientes para calcular la correlación.')
    st.write('Estos resultados ayudan a comparar tamaños y fuentes de energía. No permiten evaluar por sí solos eficiencia o rentabilidad; la generación es estimada y existen datos faltantes.')

def mostrar_narrativa_general(df):
    """Comunica los hallazgos del conjunto completo, sin aplicar filtros."""
    st.header('6. Narrativa analítica general')
    st.info('Esta sección utiliza el conjunto completo de datos, independientemente de los filtros seleccionados.')
    st.markdown("""
### ¿Qué analicé?

Se analizó Global Power Plant Database, que contiene información de 28.664 centrales eléctricas distribuidas en 164 países. El análisis se concentró en las fuentes de energía, la capacidad instalada y la generación estimada de energía, con el propósito de comprender las características de la infraestructura energética registrada.

### ¿Qué encontré?

Las centrales hidroeléctricas, solares y eólicas son las más numerosas dentro del conjunto de datos. Sin embargo, una mayor cantidad de centrales no significa necesariamente una mayor capacidad instalada.

Las centrales con mayor capacidad instalada generalmente presentan una mayor generación estimada. La relación es muy fuerte: su valor de 0,909 se aproxima a 1, que representa una relación lineal positiva perfecta. Las centrales hidroeléctricas presentan, en promedio, una capacidad instalada considerablemente mayor que las solares.
""")
    # Visualizaciones generales con los registros reales del dataset.
    frecuencia_general = (df['fuel1'].map(nombre_fuente).value_counts()
                          .rename_axis('Fuente de energía')
                          .reset_index(name='Cantidad de centrales'))
    fuentes = sorted(df.fuel1.dropna().unique())
    paleta = px.colors.qualitative.Dark24
    colores = {nombre_fuente(f): paleta[i % len(paleta)]
               for i, f in enumerate(fuentes + [None])}
    fig_fuentes = px.bar(frecuencia_general, x='Fuente de energía',
                         y='Cantidad de centrales', color='Fuente de energía',
                         color_discrete_map=colores,
                         title='Cantidad de centrales por fuente de energía')
    fig_fuentes.update_layout(showlegend=False)
    st.plotly_chart(fig_fuentes, use_container_width=True, key='narrativa_fuentes')
    st.caption('La cantidad de centrales permite identificar las tecnologías más frecuentes en los registros analizados.')

    pares_generales = df.dropna(subset=NUMERICAS[:2]).copy()
    pares_generales['Fuente de energía'] = pares_generales.fuel1.map(nombre_fuente)
    fig_relacion = px.scatter(pares_generales, x='capacity_mw',
                              y='estimated_generation_gwh', color='Fuente de energía',
                              color_discrete_map=colores, opacity=0.6,
                              title='Capacidad instalada y generación estimada',
                              labels=ETIQUETAS)
    st.plotly_chart(fig_relacion, use_container_width=True, key='narrativa_relacion')
    st.caption(f'La gráfica incluye {len(pares_generales):,} centrales con información disponible en ambas variables.')
    st.markdown("""
### ¿Qué significa?

Las tecnologías presentan características y dimensiones distintas. Por ello, no es suficiente considerar únicamente la cantidad de centrales para evaluar su potencial energético. La capacidad instalada es una referencia importante, pero la relación observada no demuestra causalidad ni garantiza un incremento proporcional en la producción real.

Los valores de generación son estimados y existen registros con información faltante. El método de estimación también podría influir en la relación observada.

### ¿Qué se recomendaría?

Se recomienda utilizar el dashboard como herramienta de consulta y comparación inicial de las tecnologías de generación eléctrica. Para evaluar proyectos energéticos, se sugiere complementar los resultados con datos de generación real, disponibilidad de los equipos, condiciones de operación y costos de inversión y mantenimiento.

Los resultados no deben utilizarse de manera aislada para determinar la eficiencia o rentabilidad de las centrales.
""")


def main():
    try:
        df = cargar_datos(str(ARCHIVO), ARCHIVO.stat().st_mtime_ns)
    except (OSError,ValueError,KeyError) as error:
        st.error(f'No fue posible cargar el dataset: {error}')
        st.stop()
    if df.empty or not df.capacity_mw.notna().any():
        st.error('El dataset está vacío o no contiene capacidades válidas.')
        st.stop()
    st.title('⚡ Panorama mundial de centrales eléctricas')
    st.write('Explore las fuentes de energía, la capacidad instalada y la generación estimada de las centrales registradas en Global Power Plant Database.')
    st.caption('MW expresa potencia instalada; GWh expresa energía generada durante un período.')
    datos = aplicar_filtros(df)
    mostrar_indicadores(df,datos)
    if not datos.empty:
        datos['fuente_es'] = datos.fuel1.map(nombre_fuente)
        frecuencia = datos.fuente_es.value_counts()
        pares = datos.dropna(subset=NUMERICAS[:2])
        resumen = calcular_resumen(datos)
        fuentes = sorted(df.fuel1.dropna().unique())
        paleta = px.colors.qualitative.Dark24
        colores = {nombre_fuente(f):paleta[i%len(paleta)] for i,f in enumerate(fuentes+[None])}
        mostrar_exploracion(datos,resumen)
        mostrar_visualizaciones(datos,frecuencia,pares,colores)
    else:
        st.warning('No existen registros para los filtros seleccionados.')
    mostrar_welch(df)
    if not datos.empty:
        mostrar_hallazgos(datos,resumen,frecuencia,pares)
    else:
        st.header('5. Principales hallazgos de la selección actual')
        st.info('Modifique los filtros para consultar los hallazgos.')
    mostrar_narrativa_general(df)
    st.divider()
    st.caption('Fuente: World Resources Institute — Global Power Plant Database | UNAD — Programación para el Análisis de Datos')
    st.markdown('[Consultar el proyecto original](https://github.com/wri/global-power-plant-database)')

if __name__ == '__main__':
    main()
