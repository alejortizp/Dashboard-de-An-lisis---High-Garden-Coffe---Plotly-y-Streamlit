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

var_anios = ['1994/95', '1995/96', '1996/97', '1997/98', '1998/99', '1999/00',
       '2000/01', '2001/02', '2002/03', '2003/04', '2004/05', '2005/06',
       '2006/07', '2007/08', '2008/09', '2009/10', '2010/11', '2011/12',
       '2012/13', '2013/14', '2014/15', '2015/16', '2016/17', '2017/18',
       '2018/19', '2019/20']

df_coffe.set_index(['Country'], inplace=True) #'Coffee type'

df_t_coffe = df_coffe[var_anios].T
# Shape
print('Dimension del dataset transformado')
print(df_t_coffe.shape)

# Visualizacion dataset final
print('Visualizacion dataset transpuesto')
print(df_t_coffe.head())

# Construccion de datetime
df_t_coffe['Fecha'] = pd.to_datetime(df_t_coffe.index, format='%Y/%y') #format='%Y/%y'

# 
cols = (df_t_coffe.columns)
print(cols)

# Usar melt para transformar el DataFrame
df_melted = df_t_coffe.melt(id_vars=["Fecha"], value_vars=cols, var_name="Country", value_name="Ventas")
# Dimension
print('Dimension dataset melt')
print(df_melted.shape)
# Reset index
df_coffe.reset_index(inplace=True)

# Dataset final transformado
df_final = pd.merge(df_melted, df_coffe[['Country', 'Coffee type']], on='Country', how='left')
# Dimension
print('Dimension dataset final')
print(df_final.shape)

# Visualizacion dataset final
print('Visualizacion dataset para analisis')
print(df_final.head())

# Visualizacion dataset final
print('Visualizacion dataset Angola')
print(df_t_coffe['Angola'].head())

print('Visualizacion dataset Equatorial Guinea')
print(df_t_coffe['Equatorial Guinea'].head())
