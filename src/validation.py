import pandas as pd

def validate_timestamps(df):
    missing_timestamps = df["Timestamp"].isna().sum()
    duplicate_timestamps = df["Timestamp"].duplicated().sum()
    chronological_timestamps = df["Timestamp"].is_monotonic_increasing
    time_gaps = df["Timestamp"].diff().dt.total_seconds()
    unexpected_gaps = (time_gaps > 1).sum()
    missing_observations = (time_gaps[time_gaps > 1] - 1).sum()
    return {
    "missing_timestamps": missing_timestamps,
    "duplicate_timestamps": duplicate_timestamps,
    "chronological_timestamps": chronological_timestamps,
    "unexpected_gaps": unexpected_gaps,
    "missing_observations": missing_observations
}



