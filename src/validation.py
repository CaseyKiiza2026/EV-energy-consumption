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
        "VCFRONT_tempAmbient",
        "ChargeLineCurrent264",
        "ChargeLinePower264"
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
#Validate external charging(not needed in our model)
def validate_charging(df):
    current = df["ChargeLineCurrent264"]
    power = df["ChargeLinePower264"]

    charging = (current > 0) | (power > 0)

    return {
        "external_charging_detected": bool(charging.any()),
        "charging_observations": charging.sum(),
        "missing_charging_readings": (
            current.isna() & power.isna()
        ).sum()
    }
# Energy calculations and counter validation
def validate_energy_counter(df, column):
    valid = df[column].dropna()
    increments = valid.diff()

    return {
        "valid_readings": len(valid),
        "missing_readings": df[column].isna().sum(),
        "counter_decreases": (increments < 0).sum(),
        "maximum_increment": increments.max(),
        "insufficient_readings": len(valid) < 2
    }

# Energy boundary validation
def validate_energy_boundaries(df, journey, column):
    start = journey["Timestamp"].iloc[0]
    end = journey["Timestamp"].iloc[-1]

    before = df.loc[df["Timestamp"] <= start, column].dropna()
    after = df.loc[df["Timestamp"] >= end, column].dropna()
    inside = journey[column].dropna()

    if before.empty or after.empty or inside.empty:
        return {"insufficient_boundary_readings": True}

    start_difference = inside.iloc[0] - before.iloc[-1]
    end_difference = after.iloc[0] - inside.iloc[-1]

    return {
        "insufficient_boundary_readings": False,
        "start_difference": start_difference,
        "end_difference": end_difference,
        "boundary_uncertainty": bool(
            start_difference != 0 or end_difference != 0
        )
    }
# Validating GPS
def validate_gps(df):
    lat = df["GPSLatitude04F"]
    lon = df["GPSLongitude04F"]

    return {
        "missing_gps_pairs": (
            lat.isna() | lon.isna()
        ).sum(),
        "invalid_latitude": (
            (lat < -90) | (lat > 90)
        ).sum(),
        "invalid_longitude": (
            (lon < -180) | (lon > 180)
        ).sum()
    }
# Validate the odometer
def validate_odometer(df):
    odometer = df["Odometer3B6"].dropna()
    increments = odometer.diff()

    return {
        "valid_readings": len(odometer),
        "missing_readings": df["Odometer3B6"].isna().sum(),
        "negative_increments": (increments < 0).sum(),
        "maximum_increment": increments.max(),
        "insufficient_readings": len(odometer) < 2
    }
#Compare both distances
def validate_distance(odometer_km, gps_km):
    absolute_difference = abs(odometer_km - gps_km)

    percentage_difference = (
        absolute_difference / odometer_km * 100
        if odometer_km > 0 else float("nan")
    )

    return {
        "absolute_difference_km": absolute_difference,
        "distance_difference_pct": percentage_difference
    }
# Validate SOC and temperatures
def validate_conditions(journey):
    soc = journey["SOCave292"]
    battery_temp = journey["BMSmaxPackTemperature"]
    ambient_temp = journey["VCFRONT_tempAmbient"]

    return {
        "invalid_soc": ((soc < 0) | (soc > 100)).sum(),
        "missing_initial_soc": bool(pd.isna(soc.iloc[0])),
        "missing_final_soc": bool(pd.isna(soc.iloc[-1])),
        "missing_initial_battery_temp": bool(
            pd.isna(battery_temp.iloc[0])
        ),
        "missing_initial_ambient_temp": bool(
            pd.isna(ambient_temp.iloc[0])
        )
    }

## VALIDATION CHECKS FINAL
### 1. Intermediate charging detection
def validate_intermediate_charging(journey):

    columns = [
        "TotalChargeKWh3D2",
        "BMS_kwhRegenChargeTotal",
        "SOCave292",
        "Odometer3B6"
    ]

    readings = journey[columns]

    gaps = journey["Timestamp"].diff().dt.total_seconds() > 1

    before = readings.ffill().shift(1)
    after = readings.bfill()

    changes = after - before

    charging = (
        gaps &
        (changes["TotalChargeKWh3D2"] > 0) &
        (changes["BMS_kwhRegenChargeTotal"] == 0) &
        (changes["SOCave292"] > 0) &
        (changes["Odometer3B6"] == 0)
    )

    return {
        "intermediate_charging_detected": bool(charging.any()),
        "intermediate_charging_gaps": int(charging.sum())
    }