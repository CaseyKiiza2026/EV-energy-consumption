import pandas as pd
import numpy as np
from pathlib import Path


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

def preprocess_odometer(df):
    df = df.copy()

    df["Odometer3B6"] = df["Odometer3B6"].replace(
        4294967.295, float("nan")
    )

    return df

def calculate_odometer_distance(df):
    odometer = df["Odometer3B6"].dropna()

    return odometer.iloc[-1] - odometer.iloc[0]

def calculate_gps_distance(df):
    lat = np.radians(df["GPSLatitude04F"].to_numpy())
    lon = np.radians(df["GPSLongitude04F"].to_numpy())

    dlat = np.diff(lat)
    dlon = np.diff(lon)

    a = (
        np.sin(dlat / 2)**2
        + np.cos(lat[:-1])
        * np.cos(lat[1:])
        * np.sin(dlon / 2)**2
    )

    segment_distances = (
        2 * 6371 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))
    )

    return np.sum(segment_distances)
def extract_conditions(journey):
    initial_soc = journey["SOCave292"].iloc[0]
    final_soc = journey["SOCave292"].iloc[-1]

    return {
        "initial_soc": initial_soc,
        "final_soc": final_soc,
        "soc_drop": initial_soc - final_soc,
        "initial_battery_temp": journey[
            "BMSmaxPackTemperature"
        ].iloc[0],
        "initial_ambient_temp": journey[
            "VCFRONT_tempAmbient"
        ].iloc[0]
    }

def extract_temporal_features(journey):
    departure = journey["Timestamp"].iloc[0]

    local_departure = departure.tz_convert("Europe/Brussels")

    return {
        "month": local_departure.month,
        "day_of_week": local_departure.dayofweek,
        "hour": local_departure.hour
    }

def build_session_summary(
    file_path,
    session,
    journey,
    distance_km,
    gps_distance_km,
    distance_difference_pct
):
    session_id = Path(file_path).stem
    vehicle_id = session_id.split("_")[0]

    energy = calculate_energy(journey)
    conditions = extract_conditions(journey)
    temporal = extract_temporal_features(journey)
    locations = extract_locations(journey)

    return {
        "session_id": session_id,
        "vehicle_id": vehicle_id,
        "journey_start": journey["Timestamp"].iloc[0],
        "journey_end": journey["Timestamp"].iloc[-1],

        **temporal,
        **locations,

        "distance_km": distance_km,
        "initial_soc": conditions["initial_soc"],
        "initial_battery_temp": conditions["initial_battery_temp"],
        "initial_ambient_temp": conditions["initial_ambient_temp"],

        "session_duration_min": calculate_session_duration(session),
        "journey_duration_min": calculate_session_duration(journey),

        "journey_discharge_kwh": energy["discharge_kwh"],
        "journey_regen_kwh": energy["regen_kwh"],
        "net_energy_kwh": energy["net_energy_kwh"],

        "energy_per_km": (
            energy["net_energy_kwh"] * 1000 / distance_km
            if distance_km > 0 else float("nan")
        ),

        "final_soc": conditions["final_soc"],
        "soc_drop": conditions["soc_drop"],
        "gps_distance_km": gps_distance_km,
        "distance_difference_pct": distance_difference_pct
    }