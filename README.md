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
- **Periodo:** Años fiscales desde 1994/95 hasta 2019/20
- **Columnas principales:** Country, Coffee type, y columnas de años fiscales (valores de consumo en tazas)

## Stack Tecnológico

- **Python** 3.14
- **Gestor de paquetes:** [UV](https://docs.astral.sh/uv/)
- **Análisis de datos:** pandas, numpy
- **Visualización:** matplotlib, seaborn
- **I/O de datos:** pyarrow (lectura Parquet)

## Instalación y Ejecución

```bash
# Instalar dependencias
uv sync

# Ejecutar el análisis
uv run python analisis.py
```

## Estructura del Proyecto

```
├── analisis.py          # Pipeline de análisis y transformación de datos
├── coffee_db.parquet    # Dataset fuente (formato Parquet)
├── main.py              # Punto de entrada principal
├── pyproject.toml       # Configuración del proyecto y dependencias
└── uv.lock              # Lock file de dependencias
```
