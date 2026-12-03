import pandas as pd

def load_session(file_path):
    return pd.read_csv(file_path)

def timestamps(df):
    df["Timestamp"] = pd.to_datetime(df["Timestamp"], utc =True)
    return df