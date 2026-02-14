"""
Dashboard Interactivo - Consumo Doméstico de Café
Proyecto: High Garden Coffee - Dashboard de Análisis
Ejecutar: uv run streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# =============================================================================
# CONFIGURACIÓN DE PÁGINA
# =============================================================================
st.set_page_config(
    page_title="Dashboard Café - High Garden Coffee",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =============================================================================
# CARGA Y TRANSFORMACIÓN DE DATOS
# =============================================================================
@st.cache_data
def cargar_datos():
    df_coffe = pd.read_parquet('coffee_db.parquet', engine='pyarrow')
    var_anios = [c for c in df_coffe.columns if '/' in c and c != 'Coffee type']

    df_coffe.set_index('Country', inplace=True)
    df_t_coffe = df_coffe[var_anios].T
    df_t_coffe['Fecha'] = pd.to_datetime(df_t_coffe.index, format='%Y/%y')

    cols = df_t_coffe.columns
    df_melted = df_t_coffe.melt(
        id_vars=['Fecha'], value_vars=cols.drop('Fecha'),
        var_name='Country', value_name='Ventas'
    )

    df_coffe.reset_index(inplace=True)
    df_final = pd.merge(
        df_melted,
        df_coffe[['Country', 'Coffee type']].drop_duplicates(),
        on='Country', how='left'
    )

    # Normalizar tipos de café
    df_final['Coffee type'] = df_final['Coffee type'].replace({
        'Robusta/Arabica': 'Mezcla (Arabica/Robusta)',
        'Arabica/Robusta': 'Mezcla (Arabica/Robusta)',
    })

    df_final['Año'] = df_final['Fecha'].dt.year
    return df_final


df = cargar_datos()

# =============================================================================
# PALETA DE COLORES
# =============================================================================
COLOR_TIPO = {
    'Arabica': '#2ecc71',
    'Robusta': '#e74c3c',
    'Mezcla (Arabica/Robusta)': '#3498db',
}
COLOR_PRIMARIO = '#8B4513'
COLOR_FONDO = '#FAFAFA'

# =============================================================================
# SIDEBAR - FILTROS
# =============================================================================
st.sidebar.image("https://img.icons8.com/emoji/96/hot-beverage.png", width=80)
st.sidebar.title("Filtros")

# Filtro de rango de años
anio_min, anio_max = int(df['Año'].min()), int(df['Año'].max())
rango_anios = st.sidebar.slider(
    "Rango de años",
    min_value=anio_min,
    max_value=anio_max,
    value=(anio_min, anio_max),
)

# Filtro de tipo de café
tipos_disponibles = sorted(df['Coffee type'].unique())
tipos_seleccionados = st.sidebar.multiselect(
    "Tipo de café",
    options=tipos_disponibles,
    default=tipos_disponibles,
)

# Filtro de países
paises_ordenados = (
    df.groupby('Country')['Ventas'].sum()
    .sort_values(ascending=False)
    .index.tolist()
)
paises_seleccionados = st.sidebar.multiselect(
    "Países",
    options=paises_ordenados,
    default=paises_ordenados,
    help="Dejar vacío = todos los países"
)

# Aplicar filtros
mask = (
    (df['Año'] >= rango_anios[0])
    & (df['Año'] <= rango_anios[1])
    & (df['Coffee type'].isin(tipos_seleccionados))
)
if paises_seleccionados:
    mask &= df['Country'].isin(paises_seleccionados)

df_filtrado = df[mask].copy()

st.sidebar.markdown("---")
st.sidebar.caption(f"Registros filtrados: **{len(df_filtrado):,}** / {len(df):,}")

# =============================================================================
# HEADER
# =============================================================================
st.title("☕ Dashboard de Consumo Doméstico de Café")
st.caption("Fuente: coffee_db.parquet")

# =============================================================================
# KPIs
# =============================================================================
total_ventas = df_filtrado['Ventas'].sum()
n_paises = df_filtrado['Country'].nunique()
promedio_ventas = df_filtrado['Ventas'].mean()

# Cálculo de crecimiento
ventas_anual = df_filtrado.groupby('Año')['Ventas'].sum()
if len(ventas_anual) >= 2:
    primer_anio = ventas_anual.iloc[0]
    ultimo_anio = ventas_anual.iloc[-1]
    crecimiento = ((ultimo_anio / primer_anio) - 1) * 100 if primer_anio > 0 else 0
    n_years = len(ventas_anual) - 1
    cagr = ((ultimo_anio / primer_anio) ** (1 / n_years) - 1) * 100 if primer_anio > 0 and n_years > 0 else 0
else:
    crecimiento = 0
    cagr = 0

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("Consumo Total", f"{total_ventas / 1e9:.1f}B", help="En unidades absolutas")
kpi2.metric("Países", f"{n_paises}")
kpi3.metric("Crecimiento Total", f"{crecimiento:+.1f}%")
kpi4.metric("CAGR", f"{cagr:+.2f}%", help="Tasa de crecimiento anual compuesta")

st.markdown("---")

# =============================================================================
# FILA 1: TENDENCIA TEMPORAL + TOP PAÍSES
# =============================================================================
col_trend, col_top = st.columns([3, 2])

with col_trend:
    st.subheader("Evolución del Consumo Global")

    vista_temporal = st.radio(
        "Agrupar por", ["Total", "Por tipo de café"], horizontal=True, key="vista_temp"
    )

    if vista_temporal == "Total":
        trend_data = df_filtrado.groupby('Año')['Ventas'].sum().reset_index()
        fig_trend = px.area(
            trend_data, x='Año', y='Ventas',
            color_discrete_sequence=[COLOR_PRIMARIO],
        )
    else:
        trend_data = df_filtrado.groupby(['Año', 'Coffee type'])['Ventas'].sum().reset_index()
        fig_trend = px.area(
            trend_data, x='Año', y='Ventas', color='Coffee type',
            color_discrete_map=COLOR_TIPO,
        )

    fig_trend.update_layout(
        yaxis_title="Consumo",
        xaxis_title="Año",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=20, r=20, t=30, b=20),
        height=400,
    )
    fig_trend.update_yaxes(tickformat=".2s")
    st.plotly_chart(fig_trend, use_container_width=True)

with col_top:
    st.subheader("Top 10 Países")

    top_n = 10
    top_paises = (
        df_filtrado.groupby('Country')['Ventas'].sum()
        .sort_values(ascending=True)
        .tail(top_n)
        .reset_index()
    )

    fig_top = px.bar(
        top_paises, x='Ventas', y='Country', orientation='h',
        color='Ventas',
        color_continuous_scale='YlOrBr',
    )
    fig_top.update_layout(
        showlegend=False,
        coloraxis_showscale=False,
        yaxis_title="",
        xaxis_title="Consumo Total",
        margin=dict(l=20, r=20, t=30, b=20),
        height=400,
    )
    fig_top.update_xaxes(tickformat=".2s")
    st.plotly_chart(fig_top, use_container_width=True)

# =============================================================================
# FILA 2: DISTRIBUCIÓN POR TIPO + PARTICIPACIÓN DE MERCADO
# =============================================================================
st.markdown("---")
col_tipo, col_pie, col_box = st.columns([2, 2, 2])

with col_tipo:
    st.subheader("Consumo por Tipo de Café")
    tipo_data = (
        df_filtrado.groupby('Coffee type')['Ventas'].sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    fig_tipo = px.bar(
        tipo_data, x='Coffee type', y='Ventas',
        color='Coffee type',
        color_discrete_map=COLOR_TIPO,
    )
    fig_tipo.update_layout(
        showlegend=False,
        xaxis_title="",
        yaxis_title="Consumo Total",
        margin=dict(l=20, r=20, t=30, b=20),
        height=350,
    )
    fig_tipo.update_yaxes(tickformat=".2s")
    st.plotly_chart(fig_tipo, use_container_width=True)

with col_pie:
    st.subheader("Participación de Mercado")
    top5_data = (
        df_filtrado.groupby('Country')['Ventas'].sum()
        .sort_values(ascending=False)
    )
    top5 = top5_data.head(5)
    resto = top5_data.iloc[5:].sum()
    pie_df = pd.DataFrame({
        'País': list(top5.index) + ['Resto'],
        'Ventas': list(top5.values) + [resto],
    })
    fig_pie = px.pie(
        pie_df, names='País', values='Ventas',
        color_discrete_sequence=px.colors.qualitative.Set2,
        hole=0.4,
    )
    fig_pie.update_layout(
        margin=dict(l=20, r=20, t=30, b=20),
        height=350,
        legend=dict(font=dict(size=11)),
    )
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig_pie, use_container_width=True)

with col_box:
    st.subheader("Distribución de Ventas por Tipo")
    df_box = df_filtrado[df_filtrado['Ventas'] > 0]
    fig_box = px.box(
        df_box, x='Coffee type', y='Ventas',
        color='Coffee type',
        color_discrete_map=COLOR_TIPO,
        log_y=True,
    )
    fig_box.update_layout(
        showlegend=False,
        xaxis_title="",
        yaxis_title="Ventas (escala log)",
        margin=dict(l=20, r=20, t=30, b=20),
        height=350,
    )
    st.plotly_chart(fig_box, use_container_width=True)

# =============================================================================
# FILA 3: EVOLUCIÓN POR PAÍS + HEATMAP
# =============================================================================
st.markdown("---")
col_evol, col_heat = st.columns(2)

with col_evol:
    st.subheader("Evolución por País")
    top5_nombres = (
        df_filtrado.groupby('Country')['Ventas'].sum()
        .sort_values(ascending=False)
        .head(5)
        .index.tolist()
    )
    paises_evol = st.multiselect(
        "Selecciona países para comparar",
        options=paises_ordenados,
        default=top5_nombres,
        key="paises_evol",
    )

    if paises_evol:
        evol_data = (
            df_filtrado[df_filtrado['Country'].isin(paises_evol)]
            .groupby(['Año', 'Country'])['Ventas'].sum()
            .reset_index()
        )
        fig_evol = px.line(
            evol_data, x='Año', y='Ventas', color='Country',
            markers=True,
        )
        fig_evol.update_layout(
            hovermode="x unified",
            yaxis_title="Consumo",
            xaxis_title="Año",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(l=20, r=20, t=30, b=20),
            height=420,
        )
        fig_evol.update_yaxes(tickformat=".2s")
        st.plotly_chart(fig_evol, use_container_width=True)
    else:
        st.info("Selecciona al menos un país para ver la evolución.")

with col_heat:
    st.subheader("Mapa de Calor - Top 10 Países por Año")
    top10_heat = (
        df_filtrado.groupby('Country')['Ventas'].sum()
        .sort_values(ascending=False)
        .head(10)
        .index.tolist()
    )
    heat_data = (
        df_filtrado[df_filtrado['Country'].isin(top10_heat)]
        .groupby(['Country', 'Año'])['Ventas'].sum()
        .reset_index()
        .pivot(index='Country', columns='Año', values='Ventas')
    )
    # Ordenar por total descendente
    heat_data = heat_data.loc[heat_data.sum(axis=1).sort_values(ascending=False).index]

    fig_heat = px.imshow(
        heat_data,
        color_continuous_scale='YlOrRd',
        aspect='auto',
        labels=dict(x="Año", y="País", color="Consumo"),
    )
    fig_heat.update_layout(
        margin=dict(l=20, r=20, t=30, b=20),
        height=420,
    )
    st.plotly_chart(fig_heat, use_container_width=True)

# =============================================================================
# FILA 4: TABLA DE CRECIMIENTO (CAGR) + CORRELACIÓN
# =============================================================================
st.markdown("---")
col_cagr, col_corr = st.columns(2)

with col_cagr:
    st.subheader("Crecimiento por País (CAGR)")
    cagr_data = []
    for pais in df_filtrado['Country'].unique():
        data_pais = df_filtrado[df_filtrado['Country'] == pais].groupby('Año')['Ventas'].sum().sort_index()
        if len(data_pais) >= 2:
            inicio = data_pais.iloc[0]
            fin = data_pais.iloc[-1]
            n = len(data_pais) - 1
            if inicio > 0 and fin > 0 and n > 0:
                cagr_val = ((fin / inicio) ** (1 / n) - 1) * 100
                cagr_data.append({
                    'País': pais,
                    'Consumo Inicio': inicio,
                    'Consumo Final': fin,
                    'CAGR (%)': round(cagr_val, 2),
                })

    if cagr_data:
        df_cagr = pd.DataFrame(cagr_data).sort_values('CAGR (%)', ascending=False)
        fig_cagr = px.bar(
            df_cagr.head(15), x='CAGR (%)', y='País', orientation='h',
            color='CAGR (%)',
            color_continuous_scale='RdYlGn',
            color_continuous_midpoint=0,
        )
        fig_cagr.update_layout(
            yaxis=dict(autorange='reversed'),
            coloraxis_showscale=False,
            margin=dict(l=20, r=20, t=30, b=20),
            height=420,
        )
        st.plotly_chart(fig_cagr, use_container_width=True)

with col_corr:
    st.subheader("Correlación entre Top 10 Países")
    corr_paises = (
        df_filtrado.groupby('Country')['Ventas'].sum()
        .sort_values(ascending=False)
        .head(10)
        .index.tolist()
    )
    corr_pivot = (
        df_filtrado[df_filtrado['Country'].isin(corr_paises)]
        .pivot_table(index='Año', columns='Country', values='Ventas', aggfunc='sum')
    )
    corr_matrix = corr_pivot.corr()

    fig_corr = px.imshow(
        corr_matrix,
        color_continuous_scale='RdYlGn',
        zmin=-1, zmax=1,
        text_auto='.2f',
        aspect='equal',
    )
    fig_corr.update_layout(
        margin=dict(l=20, r=20, t=30, b=20),
        height=420,
    )
    st.plotly_chart(fig_corr, use_container_width=True)

# =============================================================================
# DATOS CRUDOS
# =============================================================================
st.markdown("---")
with st.expander("Ver datos filtrados"):
    st.dataframe(
        df_filtrado[['Fecha', 'Country', 'Coffee type', 'Ventas']]
        .sort_values(['Fecha', 'Country']),
        use_container_width=True,
        height=400,
    )

    st.download_button(
        label="Descargar CSV",
        data=df_filtrado.to_csv(index=False).encode('utf-8'),
        file_name="coffee_data_filtrado.csv",
        mime="text/csv",
    )

# =============================================================================
# FOOTER
# =============================================================================
st.markdown("---")
st.caption("Dashboard construido con Streamlit & Plotly")
