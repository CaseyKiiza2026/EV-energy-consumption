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

def extract_journey(df):
    movement = df.loc[df["DI_uiSpeed"] > 0]

    if movement.empty:
        raise ValueError("No observed vehicle movement")

    journey_start = movement["Timestamp"].iloc[0]
    journey_end = movement["Timestamp"].iloc[-1]

    journey = df.loc[
        (df["Timestamp"] >= journey_start) &
        (df["Timestamp"] <= journey_end)
    ].copy()

    return journey

def calculate_energy(df):
    discharge = df["TotalDischargeKWh3D2"].dropna()
    regen = df["BMS_kwhRegenChargeTotal"].dropna()

    discharge_kwh = discharge.iloc[-1] - discharge.iloc[0]
    regen_kwh = regen.iloc[-1] - regen.iloc[0]

    net_energy_kwh = discharge_kwh - regen_kwh

    return {
        "discharge_kwh": discharge_kwh,
        "regen_kwh": regen_kwh,
        "net_energy_kwh": net_energy_kwh
    }

def preprocess_gps(df):
    df = df.copy()

    gps_columns = [
        "GPSLatitude04F",
        "GPSLongitude04F"
    ]

    for col in gps_columns:
        values = df[col]

        isolated_missing = (
            values.isna() &
            values.shift(1).notna() &
            values.shift(-1).notna()
        )

        interpolated = values.interpolate(method="linear")

        df.loc[isolated_missing, col] = interpolated

    return df

def extract_locations(journey):
    return {
        "start_lat": journey["GPSLatitude04F"].iloc[0],
        "start_lon": journey["GPSLongitude04F"].iloc[0],
        "end_lat": journey["GPSLatitude04F"].iloc[-1],
        "end_lon": journey["GPSLongitude04F"].iloc[-1]
    }