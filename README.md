# Dashboard de Análisis - High Garden Coffee

Análisis exploratorio y dashboard interactivo del consumo doméstico de café por país (1990–2020).

## Contexto

High Garden Coffee es una empresa exportadora de café a nivel internacional. Cuenta con una base de datos de consumo doméstico de café (en tazas) que abarca datos desde 1990 hasta 2020, incluyendo diferentes países y tipos de café.

El área de innovación busca aprovechar estos datos para obtener una ventaja competitiva en el mercado mediante la identificación de tendencias, rangos de precios futuros e información clave de valor para el negocio.

## Objetivo

Crear una solución basada en analítica de datos que aproveche técnicas de Machine Learning, IA generativa, LLMs u otras tecnologías relevantes para resolver problemáticas de negocio a partir del dataset de consumo de café.

## Requisitos de la Solución

- Análisis de la información
- Solución a las problemáticas de negocio usando técnicas de analítica
- Implementación y evaluación de la solución
- Presentación de los resultados

**Bonus:** Propuesta (o implementación) de integración de IA generativa, LLMs o chatbot para potenciar la solución.

## Dataset

- **Archivo:** `coffee_db.parquet` (formato Apache Parquet)
- **Contenido:** Consumo doméstico de café por país y tipo de café
- **Periodo:** Años fiscales desde 1990/91 hasta 2019/20 (30 años)
- **Dimensiones:** 55 países, 3 tipos de café (Arabica, Robusta, Mezcla)
- **Registros transformados:** 1,650 filas en formato long

## Hallazgos Principales

| Indicador | Valor |
|---|---|
| Consumo total acumulado | ~61.2 mil millones |
| País líder | Brazil (45.5% del total) |
| Tipo dominante | Mezcla Arabica/Robusta (76.2%) |
| Crecimiento total (1991-2020) | +156.2% |
| CAGR global | +3.31% |
| Concentración Top 5 | 70.7% del consumo |
| Mayor crecimiento emergente | Viet Nam (CAGR +10.41%) |

## Stack Tecnológico

- **Python** 3.14
- **Gestor de paquetes:** [UV](https://docs.astral.sh/uv/)
- **Análisis de datos:** pandas, numpy
- **Visualización estática:** matplotlib, seaborn
- **Visualización interactiva:** plotly
- **Dashboard:** streamlit
- **I/O de datos:** pyarrow (lectura Parquet)

## Instalación y Ejecución

```bash
# Instalar dependencias
uv sync

# Ejecutar el análisis exploratorio (genera gráficos en graficos/)
uv run python eda_completo.py

# Lanzar el dashboard interactivo
uv run streamlit run dashboard.py
```

El dashboard estará disponible en `http://localhost:8501`.

## Estructura del Proyecto

```
├── coffee_db.parquet       # Dataset fuente (formato Parquet)
├── analisis.py             # Pipeline inicial de transformación de datos
├── eda_completo.py         # Análisis exploratorio completo con visualizaciones
├── dashboard.py            # Dashboard interactivo con Streamlit
├── graficos/               # Gráficos estáticos generados por el EDA
│   ├── 01_tendencia_temporal.png
│   ├── 02_top_paises.png
│   ├── 03_evolucion_top5.png
│   ├── 04_tipos_cafe.png
│   ├── 05_correlaciones_patrones.png
│   └── 06_distribucion_outliers.png
├── main.py                 # Punto de entrada principal
├── pyproject.toml          # Configuración del proyecto y dependencias
└── uv.lock                 # Lock file de dependencias
```

## Pipeline de Datos

1. **Carga:** Lectura del archivo Parquet con pyarrow
2. **Transformación:** Conversión de formato wide (países x años) a formato long (Fecha, Country, Ventas)
3. **Normalización:** Unificación de tipos de café (`Arabica/Robusta` y `Robusta/Arabica` se consolidan en `Mezcla (Arabica/Robusta)`)
4. **Análisis:** EDA con estadísticas descriptivas, tendencias, correlaciones y detección de outliers
5. **Visualización:** Dashboard interactivo con filtros por año, tipo de café y país

## Dashboard

El dashboard interactivo incluye:

- **KPIs:** Consumo total, cantidad de países, crecimiento y CAGR
- **Filtros:** Rango de años, tipo de café y países
- **Tendencia temporal:** Gráfico de área (total o por tipo de café)
- **Rankings:** Top 10 países y participación de mercado (donut chart)
- **Distribución:** Boxplot por tipo de café en escala logarítmica
- **Comparativas:** Evolución por países seleccionables y heatmap año/país
- **Crecimiento:** CAGR por país y matriz de correlación
- **Exportación:** Descarga de datos filtrados en CSV
