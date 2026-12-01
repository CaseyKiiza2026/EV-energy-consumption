# EV Energy Consumption Modelling

A machine learning research project focused on predicting the net battery energy consumption of electric vehicles before a journey begins, using high-resolution, real-world vehicle telemetry from KU Leuven.

The project encompasses an end-to-end machine learning workflow, from raw telemetry processing, data validation, geospatial analysis and feature engineering to automated data pipelines, predictive modelling and model evaluation.

Using 1,396 recorded driving sessions alongside parking and charging data, the project aims to develop reliable energy consumption predictions that support energy-aware vehicle routing, charging decisions and electric vehicle fleet optimization.

Development is structured across five incremental versions, progressing from methodology development and dataset construction to predictive modelling and routing integration.

## Project Overview

This research project aims to develop an energy prediction
system for electric vehicles across three operating conditions:

- **Driving:** Predict net energy consumption before a
  planned journey begins.
- **Parking:** Predict energy consumption during stationary
  periods.
- **Charging:** Predict energy replenishment and charging
  duration.

These components will eventually support an integrated
EV routing and optimization system through chronological
reconstruction of vehicle activities.

## Dataset

The project uses the KU Leuven BEV Energy Dynamics Dataset
(Version 2), containing high-resolution telemetry collected
from two electric vehicles operating in Belgium.

| Recording Type | Number of Sessions |
|---|---:|
| Driving | 1,396 |
| Parking | 780 |
| Slow charging | 109 |
| Fast charging | 25 |
| **Total** | **2,310** |

**Dataset:** [KU Leuven BEV Energy Dynamics Dataset](https://doi.org/10.48804/8KPDTW)

**Research Paper:** [Unveiling Energy Dynamics of Battery Electric Vehicle Using High-Resolution Data](https://doi.org/10.1038/s41597-025-06148-5)

Raw data is stored locally and is not included in this
repository.

## Development Roadmap

| Version | Scope | Status |
|---|---|---|
| V1 — Methodology Development | Develop and validate net energy consumption, distance calculations and feature extraction using one driving session.
| V2 — Dataset Construction | Automate the methodology across all 1,396 driving sessions, producing one row per session with data-quality flags. 
| V3 — Session Reconstruction | Connect and validate driving, parking, slow charging and fast charging sessions chronologically.
| V4 — Predictive Modelling | Train, evaluate and compare machine learning models for pre-trip energy consumption prediction. 
| V5 — Routing Integration | Integrate energy predictions into EV routing and optimization. 

## Workflow

1. Inspect and prepare one driving session.
   - Check missing values, invalid measurements and timestamp gaps.
   - Calculate and validate net energy consumption.
   - Extract geographical information and calculate driving distance.
   - Extract and calculate relevant session-level features.
   - Summarize the session into one row with data-quality flags.
2. Automate the processing and validation across all driving files.
3. Reconstruct and validate chronological vehicle activities.
4. Establish prediction features and train, evaluate and compare machine learning models.
5. Integrate energy predictions into EV routing and optimization.

## Current Scope — V1

The current stage focuses on developing a data processing
methodology using a single driving session. This involves
calculating and validating net energy consumption, determining
driving distance, and extracting relevant session-level features.

Once the methodology has been validated, it will be automated
across all 1,396 driving sessions in V2.

## Modelling Considerations

- Each individual driving session remains a separate example.
- Session numbers such as drive1 and drive2 are not route labels.
- Energy consumption is the prediction target, measured in kWh.
- Features must be distinguished by whether they are available
  before departure or only after completing a drive.
- Evaluation must account for related sessions and avoid data leakage.
- Connections between files require timestamp and location checks.

## Exploratory Data Analysis (EDA)

### Objective

Transform the raw second-by-second vehicle telemetry into a
session-level dataset, where each row represents one driving
session and contains relevant features for energy consumption
analysis and prediction.

### Driving Session 1 — Initial Findings

**Source:** BEV1_2024-07-24_drive1.csv

| Feature | Finding | Decision |
|---|---|---|
| Vehicle | BEV1 | Retain |
| Drive ID | 1 | Retain |
| Date | 2024-07-24 | Retain |
| Start time (UTC) | 06:12:26 | Retain |
| End time (UTC) | 06:54:03 | Retain |
| Duration | 41 min 37 sec | Convert to 41.62 minutes |
| Total observations | 2,498 | Use for validation |
| Sampling interval | 1 second | Use for energy calculations |
| Missing timestamps | 0 | No cleaning required |
| Duplicate timestamps | 0 | No cleaning required |
| Chronological order | Valid | No sorting required |

### Key Findings

- All 2,498 observations are recorded at consistent
  one-second intervals.
- No missing or duplicate timestamps were identified.
- The total recorded session duration is 41.62 minutes.
- No timestamp-related cleaning is required for this session.
- Sampling intervals must be validated for the remaining
  driving sessions before calculating energy consumption.

### Session-Level Dataset

The validated features will be aggregated into a single row
representing the entire driving session.

| Drive ID | Vehicle | Date | Start (UTC) | End (UTC) | Duration (min) |
|---|---|---|---|---|---:|
| 1 | BEV1 | 2024-07-24 | 06:12:26 | 06:54:03 | 41.62 |

Additional features will be added following further EDA
and data validation.

### Discharge Energy Analysis

**Column:** BMS_kwhDriveDischargeTotal

This feature represents the cumulative energy discharged
by the battery during driving, measured in kWh.

| Metric | Finding |
|---|---|
| Total observations | 2,498 |
| Valid readings | 208 |
| Missing readings (NaN) | 2,290 |
| Recording interval | 12 seconds |
| Number of valid intervals | 207 |
| Initial discharge counter | 9,055.328 kWh |
| Final discharge counter | 9,059.982 kWh |
| Minimum energy increment | 0 kWh |
| Maximum energy increment | 0.320 kWh |
| Counter decreases | None observed |
| Measured discharge energy | 4.654 kWh |

#### Key Findings

- Discharge energy is recorded every 12 seconds rather
  than every second.
- The missing values are consistent with the lower
  recording frequency of this feature.
- The cumulative discharge counter never decreases
  between valid readings.
- The measured discharge energy between the first and
  last valid readings is 4.654 kWh.

#### Decisions

- Retain the discharge energy feature.
- Do not impute missing discharge readings when calculating
  the cumulative counter difference.
- Calculate discharge energy by subtracting the first
  valid reading from the last valid reading.
- Validate the same recording behaviour across the
  remaining driving sessions.

  ### Net Energy Consumption

Upon further investigation, driving discharge was found to
exclude energy consumed by auxiliary systems, such as air
conditioning and other electrical components.

Total discharge was therefore selected instead of driving
discharge to calculate net battery energy consumption.

#### Selected Columns

| Column | Description | Unit |
|---|---|---|
| TotalDischargeKWh3D2 | Total battery discharge | kWh |
| BMS_kwhRegenChargeTotal | Regenerative energy recovered | kWh |

#### Validation Findings

| Metric | Total Discharge | Regenerative Energy |
|---|---|---|
| Total observations | 2,498 | 2,498 |
| Valid readings | 2,498 | 208 |
| Missing readings | 0 | 2,290 |
| Recording interval | 1 second | 12 seconds |
| Start time (UTC) | 06:12:26 | 06:12:27 |
| End time (UTC) | 06:54:03 | 06:53:51 |
| Uncovered duration | 0 seconds | 13 seconds |
| Counter decreases | None observed | None observed |

Both counters increase consistently without observed resets.
Missing regenerative readings are consistent with the
12-second recording frequency.

#### Energy Calculation

Net energy = Total discharge - Regenerative energy

Since both columns are cumulative counters, the energy
accumulated during the session is calculated using the
difference between the maximum and minimum validated readings.

| Measurement | Initial (kWh) | Final (kWh) | Difference (kWh) |
|---|---:|---:|---:|
| Total discharge | 10518.248 | 10522.972 | 4.724 |
| Regenerative energy | 2349.556 | 2351.172 | 1.616 |

#### Results

| Measurement | Result |
|---|---:|
| Total discharge | 4.724 kWh |
| Regenerative energy | 1.616 kWh |
| Net energy consumption | 3.108 kWh |

The results were calculated using NumPy and verified manually.

#### Decisions

- Use total discharge instead of driving discharge.
- Retain regenerative energy for net energy calculation.
- Validate cumulative counters before applying np.ptp().
- Do not impute regularly spaced missing counter readings.
- Flag counter resets and insufficient timestamp coverage
  during automated processing.
- Use net energy consumption as the model's target variable.

#### Outstanding Validation

The regenerative energy counter does not cover the first
second and final 12 seconds of the driving session.

The calculated net energy of 3.108 kWh remains preliminary
until these boundary intervals are validated.

### GPS Data Analysis and Preprocessing

The GPS coordinates are used to establish the vehicle's starting location, destination, trajectory and distance travelled.

#### Summary Statistics

| Metric | Latitude | Longitude |
|---|---:|---:|
| Column | GPSLatitude04F | GPSLongitude04F |
| Total observations | 2,498 | 2,498 |
| Valid readings | 2,496 | 2,496 |
| Missing values | 2 | 2 |
| Minimum | 50.814333 | 5.207078 |
| Maximum | 50.929584 | 5.326057 |

#### Missing Value Analysis

Missing GPS coordinates were identified at the following timestamps:

| Row index | Timestamp (UTC) |
|---|---|
| 1155 | 06:31:41 |
| 1157 | 06:31:43 |

Both missing readings were isolated and surrounded by valid coordinates. Visualization of the surrounding trajectory showed a gradual and approximately linear change in position.

#### Data Preprocessing

Linear interpolation was applied to estimate the missing latitude and longitude values using their surrounding valid readings.

The trajectory was visualized before and after interpolation to assess the estimated coordinates. The resulting trajectory showed no visible discontinuities in the affected section.

#### Decisions

- Retain both GPS columns for location and distance calculations.
- Apply linear interpolation to short, isolated GPS gaps.
- Flag extended GPS gaps for further investigation.
- Preserve the original raw dataset.
- Retain the GPS trajectory for future routing and optimization analysis.

The maximum acceptable interpolation gap will be established before automated processing.

## Distance Calculation and Validation

### 1. Odometer Data Cleaning

An abnormal reading of `4294967.295 km` was identified in the `Odometer3B6` signal. Inspection of the CAN DBC file revealed that the signal uses a 32-bit unsigned integer with a scaling factor of 0.001.

The maximum representable value is:

$$
(2^{32}-1)\times 0.001 = 4294967.295
$$

This reading was treated as invalid and replaced with `NaN` without removing the remaining measurements in the corresponding row.

### 2. Odometer Coverage and Consistency

Following data cleaning, the odometer was checked for negative increments and recording gaps.

- Valid observations: 1,123
- Sampling interval: 1 second
- Negative increments: 0
- Recording start: 06:27:39 UTC
- Recording end: 06:46:21 UTC

Comparison with vehicle speed confirmed that all recorded vehicle movement occurred within the valid odometer recording period. Therefore, interpolation of missing odometer values was not required for this session.

### 3. Driving Distance Calculation

As the cleaned odometer is monotonically non-decreasing, the total driving distance is calculated as:

$$
D_{\text{odo}} = O_{\text{final}}-O_{\text{initial}}
$$

Where:

- $D_{\text{odo}}$ = total driving distance (km)
- $O_{\text{final}}$ = final valid odometer reading
- $O_{\text{initial}}$ = initial valid odometer reading

**Calculated distance: 18.031 km.**

### 4. GPS-Based Distance Validation

The Haversine formula was used to independently estimate the driving distance from consecutive GPS coordinates, accounting for Earth's curvature.

Latitude and longitude coordinates were converted from degrees to radians:

$$
\theta_{\text{rad}}=\theta_{\text{deg}}\frac{\pi}{180}
$$

For each consecutive pair of GPS observations:

$$
a_i=\sin^2\left(\frac{\Delta\phi_i}{2}\right)
+\cos(\phi_i)\cos(\phi_{i+1})
\sin^2\left(\frac{\Delta\lambda_i}{2}\right)
$$

$$
d_i=2R\arcsin(\sqrt{a_i})
$$

Where:

- $\phi$ = latitude in radians
- $\lambda$ = longitude in radians
- $R$ = approximate Earth radius (6,371 km)
- $d_i$ = distance between consecutive GPS observations

The total GPS distance is calculated by summing all consecutive segment distances:

$$
D_{\text{GPS}}=\sum_{i=1}^{n-1}d_i
$$

**Calculated GPS distance: 18.026 km.**

### 5. Distance Discrepancy

The absolute discrepancy between both distance measurements is calculated as:

$$
\Delta D=|D_{\text{odo}}-D_{\text{GPS}}|
$$

The relative percentage discrepancy is calculated as:

$$
\delta_D=\frac{|D_{\text{odo}}-D_{\text{GPS}}|}{D_{\text{odo}}}\times100
$$

### 6. Validation Results

| Metric | Result |
|---|---:|
| Odometer distance | 18.031 km |
| GPS distance | 18.026 km |
| Absolute discrepancy | 4.88 m |
| Percentage discrepancy | 0.027% |

The close agreement between the two measurements supports retaining the odometer distance as the primary historical distance measurement.

GPS distance and percentage discrepancy will be retained as data quality metrics rather than model inputs. An appropriate discrepancy threshold will be established during automated processing across all 1,396 driving sessions, with zero-distance sessions handled separately to avoid division by zero.

## Session-Level Feature Extraction

The objective is to extract relevant features available before
departure to predict the net energy consumption of a planned
journey while preventing data leakage.

### 1. State of Charge (SOC)

The `SOCave292` signal represents the battery's state of charge
as a percentage.

#### Data Validation

- Total observations: 2,498
- Missing values: 0
- Minimum SOC: 85.0%
- Maximum SOC: 90.5%
- Mean SOC: 88.22%
- Standard deviation: 2.38 percentage points
- Maximum consecutive change: ±0.1 percentage points

Visualization revealed an overall decline in SOC during the
journey, with occasional increases consistent with regenerative
braking or battery management system estimation adjustments.

The change in SOC between consecutive observations is:

$$
\Delta SOC_t = SOC_t - SOC_{t-1}
$$

The total reduction in SOC is:

$$
SOC_{drop} = SOC_{initial} - SOC_{final}
$$

The recorded session shows an approximate reduction of
5.5 percentage points.

Initial SOC is retained as a candidate model feature, while
final SOC and SOC reduction are retained for validation only.
Using final SOC during training would introduce data leakage,
as it is unavailable before departure.

### 2. Initial Battery Temperature

The `BMSmaxPackTemperature` signal represents the maximum
temperature within the battery pack.

#### Data Validation

| Metric | Result |
|---|---:|
| Total observations | 2,498 |
| Missing values | 0 |
| Minimum temperature | 26.25°C |
| Maximum temperature | 29.75°C |
| Mean temperature | 27.58°C |
| Standard deviation | 1.42°C |
| Maximum consecutive change | ±0.25°C |

The measurements were physically plausible, with no obvious
abnormal changes or missing values. Therefore, no interpolation
or additional cleaning was required.

Initial battery temperature is retained as a candidate model
feature because battery temperature influences battery efficiency
and thermal management energy requirements.

### 3. Initial Ambient Temperature

The `VCFRONT_tempAmbient` signal represents the ambient
temperature outside the vehicle.

#### Data Validation

| Metric | Result |
|---|---:|
| Valid observations | 2,497 |
| Missing values | 1 |
| Minimum temperature | 17.0°C |
| Maximum temperature | 24.5°C |
| Mean temperature | 19.59°C |
| Standard deviation | 1.76°C |
| Maximum consecutive change | ±0.5°C |

A missing temperature reading was identified at row 2133,
corresponding to 06:47:59 UTC.

Since this missing observation occurred after the last recorded
vehicle movement and does not affect the initial temperature
measurement, interpolation was not required.

Initial ambient temperature is retained as a candidate model
feature because external temperature influences battery
performance and cabin thermal management requirements.

### 4. Data Leakage Prevention

Only information available at prediction time will be considered
for model training.

| Variable | Purpose |
|---|---|
| Initial SOC | Candidate model feature |
| Initial battery temperature | Candidate model feature |
| Initial ambient temperature | Candidate model feature |
| Final SOC | Validation |
| SOC reduction | Validation |
| GPS distance discrepancy | Data quality metric |
| Net energy consumption | Target variable |

Initial measurements are currently extracted at the beginning
of the recorded session. Their alignment with actual departure
time will be reviewed during final session validation.