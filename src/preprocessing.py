import pandas as pd

def load_session(file_path):
    return pd.read_csv(file_path)

def timestamps(df):
    df["Timestamp"] = pd.to_datetime(df["Timestamp"], utc =True)
    return df

def calculate_session_duration(df):
    start_time = df["Timestamp"].iloc[0]
    end_time = df["Timestamp"].iloc[-1]

    return (end_time - start_time).total_seconds() / 60