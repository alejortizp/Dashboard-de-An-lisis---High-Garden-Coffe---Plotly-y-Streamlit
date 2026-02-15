"""
Análisis Exploratorio de Datos (EDA) - Dataset de Consumo Doméstico de Café
Proyecto: High Garden Coffee - Dashboard de Análisis
"""

import matplotlib
matplotlib.use('Agg')
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Configuración visual
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 11
plt.rcParams['figure.dpi'] = 100

OUTPUT_DIR = 'graficos'
os.makedirs(OUTPUT_DIR, exist_ok=True)


# =============================================================================
# 1. CARGA Y TRANSFORMACIÓN (reproducción de analisis.py)
# =============================================================================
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

# Normalizar tipos de café: unificar mezclas en una sola categoría
df_final['Coffee type'] = df_final['Coffee type'].replace({
    'Robusta/Arabica': 'Mezcla (Arabica/Robusta)',
    'Arabica/Robusta': 'Mezcla (Arabica/Robusta)',
})

print("=" * 70)
print("ANÁLISIS EXPLORATORIO DE DATOS - CONSUMO DOMÉSTICO DE CAFÉ")
print("=" * 70)

# =============================================================================
# 2. ESTADÍSTICAS DESCRIPTIVAS GENERALES
# =============================================================================
print("\n" + "=" * 70)
print("2. ESTADÍSTICAS DESCRIPTIVAS GENERALES")
print("=" * 70)

print(f"\nDimensiones del dataset final: {df_final.shape}")
print(f"Registros totales: {df_final.shape[0]:,}")
print(f"Período: {df_final['Fecha'].min().year} - {df_final['Fecha'].max().year}")
print(f"Países únicos: {df_final['Country'].nunique()}")
print(f"Tipos de café: {df_final['Coffee type'].nunique()}")

print("\n--- Tipos de datos ---")
print(df_final.dtypes)

print("\n--- Valores nulos ---")
print(df_final.isnull().sum())

print("\n--- Estadísticas de Ventas ---")
print(df_final['Ventas'].describe().apply(lambda x: f"{x:,.2f}"))

print("\n--- Distribución por tipo de café ---")
tipo_counts = df_final.groupby('Coffee type')['Country'].nunique()
print(tipo_counts.sort_values(ascending=False))

# Valores cero y su impacto
ceros = (df_final['Ventas'] == 0).sum()
pct_ceros = ceros / len(df_final) * 100
print(f"\nRegistros con ventas = 0: {ceros:,} ({pct_ceros:.1f}%)")

# =============================================================================
# 2b. ANÁLISIS DE PAÍSES SIN CONSUMO REGISTRADO
# =============================================================================
print("\n" + "=" * 70)
print("2b. ANÁLISIS DE PAÍSES SIN CONSUMO REGISTRADO (Ventas = 0)")
print("=" * 70)

df_ceros = df_final[df_final['Ventas'] == 0]

# Países con más registros en cero
ceros_por_pais = df_ceros.groupby('Country').size().sort_values(ascending=False)
print("\n--- Países con más años sin consumo ---")
for pais, n in ceros_por_pais.items():
    total_anios = df_final[df_final['Country'] == pais].shape[0]
    print(f"  {pais:<40s} {n:>2} años sin consumo de {total_anios} ({n/total_anios*100:.0f}%)")

# Años con más países sin consumo
ceros_por_anio = df_ceros.groupby('Fecha').size().sort_values(ascending=False)
print("\n--- Años con más países sin consumo ---")
for fecha, n in ceros_por_anio.items():
    print(f"  {fecha.year}: {n} países con ventas = 0")

# --- Gráfico: Países sin consumo ---
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Barras horizontales: países con más ceros
bars = axes[0].barh(range(len(ceros_por_pais)), ceros_por_pais.values,
                     color='#e74c3c', edgecolor='white')
axes[0].set_yticks(range(len(ceros_por_pais)))
axes[0].set_yticklabels(ceros_por_pais.index)
axes[0].invert_yaxis()
axes[0].set_xlabel('Años sin consumo registrado')
axes[0].set_title('Países con Años sin Consumo (Ventas = 0)',
                   fontsize=13, fontweight='bold')
for bar, val in zip(bars, ceros_por_pais.values):
    axes[0].text(bar.get_width() + 0.2, bar.get_y() + bar.get_height()/2,
                 str(val), va='center', fontsize=9)

# Barras verticales: evolución temporal de ceros
anios_todos = df_final.groupby('Fecha').size().reset_index(name='total')
anios_ceros = df_ceros.groupby('Fecha').size().reset_index(name='ceros')
anios_merge = pd.merge(anios_todos, anios_ceros, on='Fecha', how='left').fillna(0)
anios_merge['ceros'] = anios_merge['ceros'].astype(int)

axes[1].bar(anios_merge['Fecha'], anios_merge['ceros'],
            width=300, color='#e74c3c', edgecolor='white', alpha=0.8)
axes[1].set_title('Países sin Consumo por Año', fontsize=13, fontweight='bold')
axes[1].set_xlabel('Año')
axes[1].set_ylabel('Cantidad de países con ventas = 0')
axes[1].tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/01b_paises_sin_consumo.png', bbox_inches='tight')
plt.close()
print(f"\n[Gráfico guardado: {OUTPUT_DIR}/01b_paises_sin_consumo.png]")

# =============================================================================
# 3. ANÁLISIS DE TENDENCIAS TEMPORALES
# =============================================================================
print("\n" + "=" * 70)
print("3. ANÁLISIS DE TENDENCIAS TEMPORALES")
print("=" * 70)

ventas_por_anio = df_final.groupby('Fecha')['Ventas'].agg(['sum', 'mean', 'median'])
ventas_por_anio.columns = ['Total', 'Promedio', 'Mediana']

print("\n--- Ventas totales por año ---")
for fecha, row in ventas_por_anio.iterrows():
    print(f"  {fecha.year}: Total={row['Total']:>15,.0f}  |  Promedio={row['Promedio']:>12,.0f}")

# Tasa de crecimiento anual
ventas_por_anio['Crecimiento_%'] = ventas_por_anio['Total'].pct_change() * 100
print(f"\nCrecimiento promedio anual: {ventas_por_anio['Crecimiento_%'].mean():.2f}%")
print(f"Año de mayor crecimiento: {ventas_por_anio['Crecimiento_%'].idxmax().year} "
      f"({ventas_por_anio['Crecimiento_%'].max():.1f}%)")
print(f"Año de mayor caída: {ventas_por_anio['Crecimiento_%'].idxmin().year} "
      f"({ventas_por_anio['Crecimiento_%'].min():.1f}%)")

# --- Gráfico: Tendencia temporal de ventas globales ---
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

axes[0].plot(ventas_por_anio.index, ventas_por_anio['Total'] / 1e9,
             marker='o', color='#8B4513', linewidth=2, markersize=5)
axes[0].set_title('Consumo Doméstico Total de Café por Año', fontsize=13, fontweight='bold')
axes[0].set_xlabel('Año')
axes[0].set_ylabel('Ventas Totales (miles de millones)')
axes[0].tick_params(axis='x', rotation=45)

# Crecimiento anual
colors = ['#2ecc71' if x >= 0 else '#e74c3c' for x in ventas_por_anio['Crecimiento_%'].dropna()]
axes[1].bar(ventas_por_anio.index[1:], ventas_por_anio['Crecimiento_%'].dropna(),
            width=300, color=colors, edgecolor='white')
axes[1].axhline(y=0, color='black', linewidth=0.8)
axes[1].set_title('Tasa de Crecimiento Anual (%)', fontsize=13, fontweight='bold')
axes[1].set_xlabel('Año')
axes[1].set_ylabel('Crecimiento (%)')
axes[1].tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/01_tendencia_temporal.png', bbox_inches='tight')
plt.close()
print(f"\n[Gráfico guardado: {OUTPUT_DIR}/01_tendencia_temporal.png]")

# =============================================================================
# 4. TOP PAÍSES PRODUCTORES / CONSUMIDORES
# =============================================================================
print("\n" + "=" * 70)
print("4. TOP PAÍSES POR CONSUMO DOMÉSTICO")
print("=" * 70)

ventas_por_pais = df_final.groupby('Country')['Ventas'].sum().sort_values(ascending=False)

print("\n--- Top 10 países por consumo total ---")
for i, (pais, ventas) in enumerate(ventas_por_pais.head(10).items(), 1):
    pct = ventas / ventas_por_pais.sum() * 100
    print(f"  {i:2d}. {pais:<40s} {ventas:>15,.0f}  ({pct:.1f}%)")

top5_paises = ventas_por_pais.head(5)
pct_top5 = top5_paises.sum() / ventas_por_pais.sum() * 100
print(f"\nLos top 5 países representan el {pct_top5:.1f}% del consumo total")

# --- Gráfico: Top 15 países ---
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

top15 = ventas_por_pais.head(15)
colors_bar = sns.color_palette('YlOrBr_r', n_colors=15)
bars = axes[0].barh(range(len(top15)), top15.values / 1e9, color=colors_bar)
axes[0].set_yticks(range(len(top15)))
axes[0].set_yticklabels(top15.index)
axes[0].invert_yaxis()
axes[0].set_xlabel('Consumo Total (miles de millones)')
axes[0].set_title('Top 15 Países por Consumo Doméstico de Café', fontsize=13, fontweight='bold')

for bar, val in zip(bars, top15.values):
    axes[0].text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
                 f'{val/1e9:.1f}B', va='center', fontsize=9)

# Participación de mercado (pie)
top5_labels = list(top5_paises.index) + ['Resto']
top5_vals = list(top5_paises.values) + [ventas_por_pais.sum() - top5_paises.sum()]
explode = [0.05] * 5 + [0.1]
axes[1].pie(top5_vals, labels=top5_labels, autopct='%1.1f%%',
            colors=sns.color_palette('Set2', 6), explode=explode, startangle=140)
axes[1].set_title('Participación en Consumo - Top 5 + Resto', fontsize=13, fontweight='bold')

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/02_top_paises.png', bbox_inches='tight')
plt.close()
print(f"[Gráfico guardado: {OUTPUT_DIR}/02_top_paises.png]")

# Evolución temporal de top 5
fig, ax = plt.subplots(figsize=(14, 7))
top5_nombres = ventas_por_pais.head(5).index.tolist()
for pais in top5_nombres:
    data_pais = df_final[df_final['Country'] == pais].groupby('Fecha')['Ventas'].sum()
    ax.plot(data_pais.index, data_pais.values / 1e9, marker='o', linewidth=2, markersize=4, label=pais)

ax.set_title('Evolución del Consumo - Top 5 Países', fontsize=14, fontweight='bold')
ax.set_xlabel('Año')
ax.set_ylabel('Consumo (miles de millones)')
ax.legend(fontsize=10, loc='upper left')
ax.tick_params(axis='x', rotation=45)
plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/03_evolucion_top5.png', bbox_inches='tight')
plt.close()
print(f"[Gráfico guardado: {OUTPUT_DIR}/03_evolucion_top5.png]")

# =============================================================================
# 5. DISTRIBUCIÓN POR TIPO DE CAFÉ
# =============================================================================
print("\n" + "=" * 70)
print("5. DISTRIBUCIÓN POR TIPO DE CAFÉ")
print("=" * 70)

ventas_por_tipo = df_final.groupby('Coffee type')['Ventas'].agg(['sum', 'mean', 'count'])
ventas_por_tipo.columns = ['Total', 'Promedio', 'Registros']
ventas_por_tipo['%_Total'] = ventas_por_tipo['Total'] / ventas_por_tipo['Total'].sum() * 100
ventas_por_tipo = ventas_por_tipo.sort_values('Total', ascending=False)

print("\n--- Ventas por tipo de café ---")
for tipo, row in ventas_por_tipo.iterrows():
    print(f"  {tipo:<20s}  Total: {row['Total']:>15,.0f}  "
          f"Promedio: {row['Promedio']:>12,.0f}  ({row['%_Total']:.1f}%)")

# Países por tipo de café
print("\n--- Países por tipo de café ---")
paises_tipo = df_final.groupby('Coffee type')['Country'].nunique()
for tipo, n in paises_tipo.items():
    print(f"  {tipo:<20s}: {n} países")

# --- Gráfico: Distribución por tipo de café ---
fig, axes = plt.subplots(1, 3, figsize=(18, 6))

# Barras por tipo
colors_tipo = {'Arabica': '#2ecc71', 'Robusta': '#e74c3c',
               'Mezcla (Arabica/Robusta)': '#3498db'}
tipo_order = ventas_por_tipo.index.tolist()
tipo_colors = [colors_tipo.get(t, '#95a5a6') for t in tipo_order]

axes[0].bar(tipo_order, ventas_por_tipo['Total'] / 1e9, color=tipo_colors, edgecolor='white')
axes[0].set_title('Consumo Total por Tipo de Café', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Consumo (miles de millones)')
axes[0].tick_params(axis='x', rotation=15)

# Boxplot de ventas por tipo
df_no_zero = df_final[df_final['Ventas'] > 0]
sns.boxplot(data=df_no_zero, x='Coffee type', y='Ventas', order=tipo_order,
            palette=colors_tipo, ax=axes[1])
axes[1].set_title('Distribución de Ventas por Tipo (sin ceros)', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Ventas')
axes[1].tick_params(axis='x', rotation=15)
axes[1].set_yscale('log')

# Evolución temporal por tipo
for tipo in tipo_order:
    data_tipo = df_final[df_final['Coffee type'] == tipo].groupby('Fecha')['Ventas'].sum()
    axes[2].plot(data_tipo.index, data_tipo.values / 1e9, marker='o', markersize=3,
                 linewidth=2, label=tipo, color=colors_tipo.get(tipo))
axes[2].set_title('Evolución Temporal por Tipo de Café', fontsize=12, fontweight='bold')
axes[2].set_ylabel('Consumo (miles de millones)')
axes[2].legend(fontsize=9)
axes[2].tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/04_tipos_cafe.png', bbox_inches='tight')
plt.close()
print(f"\n[Gráfico guardado: {OUTPUT_DIR}/04_tipos_cafe.png]")

# =============================================================================
# 6. ANÁLISIS DE PATRONES Y CORRELACIONES
# =============================================================================
print("\n" + "=" * 70)
print("6. ANÁLISIS DE PATRONES Y CORRELACIONES")
print("=" * 70)

# Matriz de correlación entre países (top 10)
top10_paises = ventas_por_pais.head(10).index.tolist()
df_pivot = df_final[df_final['Country'].isin(top10_paises)].pivot_table(
    index='Fecha', columns='Country', values='Ventas', aggfunc='sum'
)
corr_matrix = df_pivot.corr()

print("\n--- Correlaciones más fuertes entre top 10 países ---")
corr_pairs = []
for i in range(len(corr_matrix)):
    for j in range(i+1, len(corr_matrix)):
        corr_pairs.append((
            corr_matrix.index[i], corr_matrix.columns[j],
            corr_matrix.iloc[i, j]
        ))
corr_pairs.sort(key=lambda x: abs(x[2]), reverse=True)
for p1, p2, corr in corr_pairs[:5]:
    print(f"  {p1} <-> {p2}: {corr:.3f}")

# Volatilidad por país (coeficiente de variación)
print("\n--- Países con mayor volatilidad (CV) en consumo ---")
cv_por_pais = df_final.groupby('Country')['Ventas'].agg(
    lambda x: x.std() / x.mean() if x.mean() > 0 else 0
).sort_values(ascending=False)
for pais, cv in cv_por_pais.head(10).items():
    print(f"  {pais:<40s} CV: {cv:.3f}")

# CAGR (Tasa de crecimiento anual compuesta) por país
print("\n--- CAGR por país (Top 10 consumidores) ---")
for pais in top10_paises:
    data = df_final[df_final['Country'] == pais].groupby('Fecha')['Ventas'].sum().sort_index()
    inicio = data.iloc[0]
    fin = data.iloc[-1]
    n_years = len(data) - 1
    if inicio > 0 and fin > 0:
        cagr = (fin / inicio) ** (1 / n_years) - 1
        print(f"  {pais:<40s} CAGR: {cagr*100:>+.2f}%")

# --- Gráfico: Heatmap de correlación ---
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(corr_matrix, mask=mask, annot=True, fmt='.2f', cmap='RdYlGn',
            center=0, ax=axes[0], square=True, linewidths=0.5,
            cbar_kws={'shrink': 0.8})
axes[0].set_title('Correlación entre Top 10 Países', fontsize=12, fontweight='bold')
axes[0].tick_params(axis='x', rotation=45)
axes[0].tick_params(axis='y', rotation=0)

# Heatmap de consumo por país y año (top 10)
df_heatmap = df_pivot.T
df_heatmap.columns = [c.year for c in df_heatmap.columns]
sns.heatmap(df_heatmap / 1e9, cmap='YlOrRd', annot=False, ax=axes[1],
            cbar_kws={'label': 'Consumo (miles de millones)', 'shrink': 0.8})
axes[1].set_title('Mapa de Calor - Consumo por País y Año (Top 10)', fontsize=12, fontweight='bold')
axes[1].set_xlabel('Año')
axes[1].tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/05_correlaciones_patrones.png', bbox_inches='tight')
plt.close()
print(f"\n[Gráfico guardado: {OUTPUT_DIR}/05_correlaciones_patrones.png]")

# =============================================================================
# 7. DETECCIÓN DE OUTLIERS
# =============================================================================
print("\n" + "=" * 70)
print("7. DETECCIÓN DE OUTLIERS")
print("=" * 70)

Q1 = df_final['Ventas'].quantile(0.25)
Q3 = df_final['Ventas'].quantile(0.75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

outliers = df_final[df_final['Ventas'] > upper_bound]
print(f"\nLímite superior (IQR): {upper_bound:,.0f}")
print(f"Registros outliers: {len(outliers)} ({len(outliers)/len(df_final)*100:.1f}%)")

print("\n--- Top 10 registros con mayor consumo (outliers extremos) ---")
top_outliers = df_final.nlargest(10, 'Ventas')[['Fecha', 'Country', 'Coffee type', 'Ventas']]
for _, row in top_outliers.iterrows():
    print(f"  {row['Fecha'].year}  {row['Country']:<30s} {row['Coffee type']:<20s} {row['Ventas']:>15,.0f}")

# --- Gráfico: Distribución y outliers ---
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

df_final['Ventas'].hist(bins=50, ax=axes[0], color='#8B4513', edgecolor='white', alpha=0.8)
axes[0].axvline(x=upper_bound, color='red', linestyle='--', label=f'Límite outlier: {upper_bound:,.0f}')
axes[0].set_title('Distribución de Ventas', fontsize=13, fontweight='bold')
axes[0].set_xlabel('Ventas')
axes[0].set_ylabel('Frecuencia')
axes[0].legend()

# Log-scale para mejor visualización
df_positive = df_final[df_final['Ventas'] > 0]['Ventas']
axes[1].hist(np.log10(df_positive), bins=50, color='#D2691E', edgecolor='white', alpha=0.8)
axes[1].set_title('Distribución de Ventas (escala log10)', fontsize=13, fontweight='bold')
axes[1].set_xlabel('log10(Ventas)')
axes[1].set_ylabel('Frecuencia')

plt.tight_layout()
plt.savefig(f'{OUTPUT_DIR}/06_distribucion_outliers.png', bbox_inches='tight')
plt.close()
print(f"\n[Gráfico guardado: {OUTPUT_DIR}/06_distribucion_outliers.png]")

# =============================================================================
# 8. RESUMEN EJECUTIVO
# =============================================================================
print("\n" + "=" * 70)
print("8. RESUMEN EJECUTIVO")
print("=" * 70)

total_global = df_final['Ventas'].sum()
pais_lider = ventas_por_pais.index[0]
tipo_lider = ventas_por_tipo.index[0]
crecimiento_total = ((ventas_por_anio['Total'].iloc[-1] / ventas_por_anio['Total'].iloc[0]) - 1) * 100

print(f"""
HALLAZGOS PRINCIPALES:

1. ESCALA: El dataset contiene {df_final.shape[0]:,} registros de {df_final['Country'].nunique()}
   países durante {len(var_anios)} años fiscales.

2. LÍDER: {pais_lider} domina el consumo doméstico de café, representando
   {ventas_por_pais.iloc[0]/total_global*100:.1f}% del consumo total global.

3. TIPO DOMINANTE: El café tipo '{tipo_lider}' lidera con
   {ventas_por_tipo.loc[tipo_lider, '%_Total']:.1f}% del consumo total.

4. TENDENCIA: El consumo global creció un {crecimiento_total:.1f}% entre
   {df_final['Fecha'].min().year} y {df_final['Fecha'].max().year}.

5. CONCENTRACIÓN: Los top 5 países acumulan el {pct_top5:.1f}% del consumo
   total, mostrando alta concentración del mercado.

6. DISTRIBUCIÓN: Los datos presentan fuerte asimetría positiva con
   {pct_ceros:.1f}% de registros en cero y outliers significativos
   en los grandes consumidores.
""")

print(f"\nTodos los gráficos guardados en: ./{OUTPUT_DIR}/")
print("=" * 70)
