import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df_coffe = pd.read_parquet('coffee_db.parquet', engine='pyarrow')
print(df_coffe.shape)
print(df_coffe.info())
print(df_coffe.columns)
print(df_coffe.head())
