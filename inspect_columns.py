import pandas as pd

try:
    df = pd.read_csv('data/data.txt', sep=';', nrows=5)
    print(list(df.columns))
except Exception as e:
    print('ERROR', e)
