import pandas as pd
import numpy as np
from pathlib import Path
from . import validation as v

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


def process_session(file_path):

    report = {
        "session_id": Path(file_path).stem,
        "status": "pending"
    }

    #Load and validate structure
    session = load_session(file_path)

    structure = v.validate_structure(session)
    report["structure"] = structure

    if structure["empty_file"] or structure["missing_columns"]:
        report["status"] = "invalid_structure"
        return None, report

    # Convert and validate timestamps
    session = timestamps(session)

    timestamp_checks = v.validate_timestamps(session)
    report["timestamps"] = timestamp_checks

    if (
        timestamp_checks["missing_timestamps"] > 0
        or timestamp_checks["duplicate_timestamps"] > 0
        or not timestamp_checks["chronological_timestamps"]
    ):
        report["status"] = "invalid_timestamps"
        return None, report

    #  Validate speed
    speed_checks = v.validate_speed(session)
    report["speed"] = speed_checks

    if speed_checks["positive_speed"] == 0:
        report["status"] = "no_movement"
        return None, report

    #  External charging
    report["charging"] = v.validate_charging(session)

    #  GPS preprocessing
    report["gps_before"] = v.validate_gps(session)

    raw_session = session.copy()
    session = preprocess_gps(session)

    report["gps_after"] = v.validate_gps(session)

    #  Odometer preprocessing
    session = preprocess_odometer(session)

    odometer_checks = v.validate_odometer(session)
    report["odometer"] = odometer_checks

    if (
        odometer_checks["insufficient_readings"]
        or odometer_checks["negative_increments"] > 0
    ):
        report["status"] = "invalid_odometer"
        return None, report

    #  Extract journey
    journey = extract_journey(session)
    report["intermediate_charging"] = (
        v.validate_intermediate_charging(journey)
    )

    if report["intermediate_charging"]["intermediate_charging_detected"]:
        report["status"] = "intermediate_charging"
        return None, report
    
    raw_journey = extract_journey(raw_session)

    locations, report["gps_boundary_recovery"] = (
       recover_gps_boundaries(journey, raw_journey)
    )
    # Recover missing initial vehicle conditions
    conditions, report["condition_recovery"] = (
        recover_initial_conditions(session, journey)
    )
    #  Validate energy counters
    for column in [
        "TotalDischargeKWh3D2",
        "BMS_kwhRegenChargeTotal"
    ]:
        full_checks = v.validate_energy_counter(session, column)
        journey_checks = v.validate_energy_counter(journey, column)

        report[column] = {
            "session": full_checks,
            "journey": journey_checks
        }

        if (
            full_checks["counter_decreases"] > 0
            or journey_checks["insufficient_readings"]
        ):
            report["status"] = "invalid_energy_counter"
            return None, report

        report[column]["boundaries"] = (
            v.validate_energy_boundaries(
                session, journey, column
            )
        )

    #  Calculate distances
    distance_km = calculate_odometer_distance(journey)
    gps_distance_km = calculate_gps_distance(journey)

    distance_checks = v.validate_distance(
        distance_km, gps_distance_km
    )

    report["distance"] = distance_checks

    #  Validate initial and final conditions
    report["conditions"] = v.validate_conditions(journey)

    #  Aggregate session
    summary = build_session_summary(
        file_path,
        session,
        journey,
        distance_km,
        gps_distance_km,
        distance_checks["distance_difference_pct"]
    )
    summary.update(locations)
    summary.update(conditions)
    summary["soc_drop"] = (
    summary["initial_soc"] - summary["final_soc"]
    )   
    # Flag negative net energy without modifying the target

    report["negative_net_energy"] = bool(
        summary["net_energy_kwh"] < 0
    )
    report["status"] = "provisional"

    return summary, report


def recover_gps_boundaries(journey, raw_journey):

    gps_columns = ["GPSLatitude04F", "GPSLongitude04F"]

    valid = raw_journey.dropna(subset=gps_columns)

    locations = {}
    report = {}

    for boundary, index in [("start", 0), ("end", -1)]:

        edge = journey.iloc[index]
        coordinates = edge[gps_columns].copy()

        recovered = False
        seconds = None

        if coordinates.isna().any() and not valid.empty:

            nearest = valid.iloc[index]

            seconds = abs(
                (nearest["Timestamp"] -
                 edge["Timestamp"]).total_seconds()
            )

            if seconds <= 3:
                coordinates = nearest[gps_columns]
                recovered = True

        locations[f"{boundary}_lat"] = coordinates.iloc[0]
        locations[f"{boundary}_lon"] = coordinates.iloc[1]

        report[f"{boundary}_gps_recovered"] = recovered
        report[f"{boundary}_gps_seconds_away"] = seconds

    return locations, report

# Recover missing initial conditions using nearby measurements

def recover_initial_conditions(session, journey):

    signals = {
        "initial_soc": "SOCave292",
        "initial_battery_temp": "BMSmaxPackTemperature",
        "initial_ambient_temp": "VCFRONT_tempAmbient"
    }

    start = journey["Timestamp"].iloc[0]

    conditions = {}
    report = {}

    for feature, column in signals.items():

        value = journey[column].iloc[0]
        recovered = False
        seconds = None

        if pd.isna(value):

            valid = session[["Timestamp", column]].dropna()

            before = valid.loc[
                valid["Timestamp"].between(
                    start - pd.Timedelta(seconds=3), start
                )
            ].tail(1)

            after = valid.loc[
                valid["Timestamp"].between(
                    start, start + pd.Timedelta(seconds=3)
                )
            ].head(1)

            nearest = before if not before.empty else after

            if not nearest.empty:

                value = nearest[column].iloc[0]

                seconds = (
                    nearest["Timestamp"].iloc[0] - start
                ).total_seconds()

                recovered = True

        conditions[feature] = value
        report[f"{feature}_recovered"] = recovered
        report[f"{feature}_recovery_seconds"] = seconds

    return conditions, report