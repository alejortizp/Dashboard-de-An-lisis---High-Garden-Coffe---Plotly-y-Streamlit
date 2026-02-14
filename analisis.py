import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df_coffe = pd.read_parquet('coffee_db.parquet', engine='pyarrow')
# Shape
print('Dimension del dataset')
print(df_coffe.shape)
# Info
print('informacion del dataset')
print(df_coffe.info())
# Columns
print('Columnas')
print(df_coffe.columns)
# Top 5 datos
print('Muestra 5 filas')
print(df_coffe.head())
# Numero de paises unicos
print('Numero de paises unicos')
print(df_coffe['Country'].nunique())
# Numero de tipos de cafe
print('Numero de cafes unicos')
df_coffe['Coffee type'].nunique()