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

#File and required-column validation
def validate_structure(df):
    required_columns = [
        "Timestamp",
        "DI_uiSpeed",
        "TotalDischargeKWh3D2",
        "BMS_kwhRegenChargeTotal",
        "TotalChargeKWh3D2",
        "GPSLatitude04F",
        "GPSLongitude04F",
        "Odometer3B6",
        "SOCave292",
        "BMSmaxPackTemperature",
        "VCFRONT_tempAmbient"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    return {
        "empty_file": df.empty,
        "missing_columns": missing_columns
    }
#Validate speed readings
def validate_speed(df):
    speed = df["DI_uiSpeed"]

    return {
        "missing_speed": speed.isna().sum(),
        "negative_speed": (speed < 0).sum(),
        "positive_speed": (speed > 0).sum()
    }
