# EV Energy Consumption — Research Presentation

## 1. Dataset

### Dataset Overview

- Source: KU Leuven BEV Energy Dynamics Dataset (V2)
- Location: Belgium
- Collection period: May 2024 – May 2025
- Timestamp resolution: 1 second
- Total recordings: 2,310

| Recording Type | Sessions |
|---|---:|
| Driving | 1,396 |
| Parking | 780 |
| Slow charging | 109 |
| Fast charging | 25 |

### Vehicle Specifications

| Specification | BEV1 | BEV2 |
|---|---|---|
| Vehicle | Tesla Model Y | Tesla Model Y |
| Configuration | Standard Range | Long Range |
| Battery capacity | 60.5 kWh | 78.8 kWh |
| Battery chemistry | LFP | NCA |

### Raw Telemetry Columns

| Column | Description | Unit |
|---|---|---|
| Timestamp | Observation timestamp | UTC |
| DI_uiSpeed | Vehicle speed | km/h |
| Odometer3B6 | Cumulative distance traveled | km |
| TotalDischargeKWh3D2 | Total battery discharge | kWh |
| BMS_kwhDriveDischargeTotal | Driving-only energy discharge | kWh |
| BMS_kwhRegenChargeTotal | Regenerative energy recovered | kWh |
| SOCave292 | Battery state of charge | % |
| BMSmaxPackTemperature | Maximum battery pack temperature | °C |
| VCFRONT_tempAmbient | Ambient temperature | °C |
| GPSLatitude04F | Vehicle latitude | Degrees |
| GPSLongitude04F | Vehicle longitude | Degrees |
| RawBattCurrent132 | Battery current | A |
| BattVoltage132 | Battery voltage | V |
| ChargeLineCurrent264 | External charging current | A |
| ChargeLinePower264 | External charging power | kW |

### Initial Research Decision

Focus exclusively on the 1,396 driving recordings
to develop and compare machine learning models
for predicting net journey energy consumption
before departure.

Parking and charging analysis are reserved for
the subsequent research phase.

## 2. Initial Methodological Decision

The original dataset consisted of time-series vehicle
telemetry, with measurements recorded throughout
individual driving sessions.

Since the objective was to predict total journey energy
consumption rather than energy consumption at each
timestamp, we adopted a session-level aggregation approach.

### Approach

1. Select one driving session as a reference.
2. Investigate each relevant telemetry column.
3. Establish appropriate cleaning and validation methods.
4. Calculate and extract journey-level features.
5. Aggregate the entire driving session into one row.
6. Verify the extracted values manually.
7. Automate the methodology across all 1,396 driving sessions.

### Reference Session

BEV1_2024-07-24_drive1.csv

| Property | Value |
|---|---:|
| Original observations | 2,498 |
| Recorded duration | 41.62 minutes |
| Timestamp resolution | 1 second |
| Final aggregated rows | 1 |
| Extracted columns | 25 |

## 3. Manual Preprocessing and Methodology Development

### 3.1 Timestamp Validation

Column: `Timestamp`

#### Investigation
- Missing timestamps.
- Duplicate timestamps.
- Chronological order.
- Recording frequency.
- Total session duration.

#### Findings

| Measurement | Result |
|---|---:|
| Observations | 2,498 |
| Missing timestamps | 0 |
| Duplicate timestamps | 0 |
| Recording interval | 1 second |
| Chronological order | Valid |
| Recorded duration | 41.62 minutes |

#### Decision
Retain all observations without timestamp correction.

#### Reason
The timestamps were consistent and chronological.

#### Calculation
Session duration = Final timestamp - Initial timestamp

#### Extracted Features
- Session start timestamp.
- Session end timestamp.
- Recorded session duration.

### 3.2 Energy Consumption and Target Variable

#### Columns Investigated

| Column | Description |
|---|---|
| BMS_kwhDriveDischargeTotal | Energy discharged during driving |
| TotalDischargeKWh3D2 | Total battery energy discharged |
| BMS_kwhRegenChargeTotal | Energy recovered through regenerative braking |

#### Investigation

- Missing measurements.
- Sensor recording frequencies.
- Cumulative counter consistency.
- Counter decreases and resets.

#### Findings

- Driving-only discharge excludes auxiliary energy consumption.
- Total discharge includes propulsion and auxiliary systems
  such as air conditioning.
- Total discharge is recorded every second.
- Regenerative energy is recorded every 12 seconds.
- Both selected counters were monotonically non-decreasing.

#### Decision

Use total battery discharge rather than driving-only discharge.
Do not impute regularly spaced missing regenerative readings.

#### Calculations

Total discharge = Final discharge - Initial discharge

Regenerated energy = Final regeneration - Initial regeneration

Net energy = Total discharge - Regenerated energy

#### Initial Results

| Measurement | Energy (kWh) |
|---|---:|
| Total discharge | 4.724 |
| Regenerated energy | 1.616 |
| Net energy consumption | 3.108 |

#### Target Variable

net_energy_kwh

These calculations cover the entire recorded
session. The energy target will  be recalculated
within the actual estimated journey boundaries.

### 3.3 Journey Boundary Identification

#### Columns Investigated

- Timestamp
- DI_uiSpeed (vehicle speed)

#### Investigation

The recorded session included periods before the vehicle
started moving and after it stopped moving.

Therefore, recorded session duration did not accurately
represent actual driving journey duration.

#### Decision

- Departure: First positive vehicle speed reading.
- Arrival: Last positive vehicle speed reading.
- Retain stationary observations between these boundaries
  to account for traffic lights, congestion and auxiliary
  energy consumption.

#### Results

| Measurement | Recorded Session | Estimated Journey |
|---|---:|---:|
| Start time | 06:12:26 | 06:27:43 |
| End time | 06:54:03 | 06:46:08 |
| Duration (min) | 41.62 | 18.42 |
| Observations | 2,498 | 1,106 |
| Total discharge (kWh) | 4.724 | 4.652 |
| Regenerated energy (kWh) | 1.616 | 1.616 |
| Net energy (kWh) | 3.108 | 3.036 |

#### Final Decision

Align energy consumption, distance, geographical coordinates
and initial vehicle conditions with the estimated journey
boundaries rather than the entire recorded session.

#### Extracted Variables

- journey_start
- journey_end
- journey_duration_min
- session_duration_min
- journey_discharge_kwh
- journey_regen_kwh
- net_energy_kwh 

![Journey duration](model_figures/journey_duration.png)

### 3.4 GPS and Distance Calculation

#### GPS Coordinates

Columns:
- GPSLatitude04F
- GPSLongitude04F

Investigated missing coordinates and geographical
continuity.

Decision:
- Interpolate isolated missing GPS observations.
- Extract departure and arrival coordinates.
- Preserve unresolved extended GPS gaps.

#### Odometer Distance

Column: Odometer3B6

Identified an invalid sensor reading of 4294967.295 km
and replaced it with NaN.

Distance = Final valid odometer - Initial valid odometer

GPS distance was independently calculated using
the Haversine formula for comparison.

| Measurement | Reference Session |
|---|---:|
| Odometer distance | 18.031 km |
| GPS distance | 18.026 km |
| Difference | 4.88 m |
| Percentage discrepancy | 0.027% |

Decision:
Use odometer distance as the primary distance feature
and GPS distance as a supporting validation measurement.

### 3.5 Battery and Environmental Conditions

| Raw Column | Extracted Feature |
|---|---|
| SOCave292 | Initial SOC |
| BMSmaxPackTemperature | Initial battery temperature |
| VCFRONT_tempAmbient | Initial ambient temperature |

Investigated missing values, measurement distributions
and physical plausibility.

Initial conditions were extracted at the estimated
journey departure.

Final SOC and SOC reduction were retained for validation
but excluded from prediction features because they are
unavailable before departure.

### 3.6 Temporal and Vehicle Features

Converted UTC departure timestamps into Belgian local
time using the Europe/Brussels timezone.

Extracted:
- Month
- Day of week
- Departure hour
- Vehicle identifier

Temporal features may capture seasonal conditions
and traffic patterns.

Vehicle identification captures differences between
the two represented vehicles.

Battery capacity and chemistry were not introduced
as separate predictors because they are fixed for
each vehicle in this dataset.

### 3.7 Final Session Aggregation

All calculated and extracted measurements were
consolidated into one structured observation.

| Property | Result |
|---|---:|
| Original telemetry rows | 2,498 |
| Journey-window observations | 1,106 |
| Final aggregated rows | 1 |
| Candidate predictors | 13 |
| Target variables | 1 |
| Supporting variables | 11 |
| Total columns | 25 |

The reference session was manually verified before
automating the methodology across the complete dataset.

## 4. Automated Preprocessing

The manual methodology was converted into reusable
Python functions using Pandas and NumPy.

| Module | Responsibility |
|---|---|
| preprocessing.py | Cleaning, calculations and feature extraction |
| validation.py | Data quality checks and anomaly detection |
| pipeline.py | Batch processing and exception handling |

### Initial Pipeline Results

| Measurement | Result |
|---|---:|
| Original driving recordings | 1,396 |
| Successfully aggregated | 1,380 |
| No observed movement | 10 |
| Insufficient energy counter readings | 6 |
| Unexpected processing errors | 0 |

## 5. Dataset Validation and Methodological Decisions

Objective: Ensure that the dataset used for model training
contains reliable journey characteristics and energy targets.

| Problem Identified | Decision | Justification |
|---|---|---|
| No observed vehicle movement | Exclude 10 sessions | Reliable driving boundaries could not be established. |
| Insufficient regenerative energy readings | Exclude 6 sessions | Reliable energy targets could not be calculated. |
| Intermediate external charging | Exclude 9 sessions | Combined driving and charging activities do not represent the intended prediction problem. |
| Energy counter boundary uncertainty | Retain 370 affected sessions | Measurable boundary discrepancies were small, although some uncertainty remains. |
| Missing GPS boundary coordinates | Recover 81 locations within 3 seconds | Nearby recorded coordinates provide reasonable approximations of journey endpoints. |
| Missing initial vehicle conditions | Recover 146 measurements within 3 seconds | Empirical stability analysis supported using nearby measurements rather than statistical imputation. |
| Incomplete GPS trajectories | Retain affected sessions | Odometer distance remained available as the primary distance measurement. |
| Extremely high energy per kilometer | Retain 9 sessions | Extreme ratios resulted from very short driving distances. |
| Negative net energy | Retain and flag 1 session | Insufficient evidence to justify altering the original target. |
| Elevated battery temperature | Retain observation | Elevated temperatures persisted throughout the journey rather than appearing as an isolated spike. |
| Potential journey fragmentation | Preserve original session classification | Insufficient evidence to justify merging or splitting journeys. |
| Inconsistent measurement boundaries | Align distance, duration and energy calculations | Ensures measurements represent the same intended journey interval. |

### Key Evidence Supporting Decisions

| Validation Investigation | Supporting Evidence |
|---|---|
| Intermediate charging | SOC and charged energy increased without movement or regeneration. |
| Initial condition recovery | Median change in SOC and temperature within three seconds was zero. |
| Distance alignment | Maximum observed distance difference was 2 meters. |
| Duplicate journeys | None identified. |
| Overlapping journeys | None identified. |

### Final Dataset Acceptance

| Metric | Result |
|---|---:|
| Original sessions | 1,396 |
| Excluded sessions | 25 |
| Validated sessions | 1,371 |
| Dataset retention | 98.21% |
| Recovery events | 227 |
| Missing candidate predictors | 0 |
| Missing energy targets | 0 |
| Verification checks passed | 24/24 |

### Governing Validation Principle

Exclude observations when reliable journey characteristics
or energy targets cannot be established.

Do not remove observations simply because they are
statistically unusual.

Preserve measurement uncertainty and document all
recovery and exclusion decisions.

### Measurement Recovery

Missing GPS boundaries and initial vehicle conditions
were recovered using nearby valid observations within
a maximum three-second window.

SOC and temperature stability were investigated
empirically to justify this recovery threshold.

### Final Dataset

| Measurement | Result |
|---|---:|
| Original sessions | 1,396 |
| Validated journeys | 1,371 |
| Excluded sessions | 25 |
| Dataset retention | 98.21% |
| Recovered measurements | 227 |
| Missing candidate predictors | 0 |
| Missing targets | 0 |
| Final verification checks | 24/24 |

Final output:
data/processed/driving_sessions_validated.csv

## 6. Exploratory Data Analysis and Feature Engineering

### 6.1 Dataset Distribution

| Property | Result |
|---|---:|
| Validated journeys | 1,371 |
| Original features and supporting columns | 25 |
| BEV1 journeys | 379 (27.64%) |
| BEV2 journeys | 992 (72.36%) |
| Median journey distance | 5.37 km |
| Maximum journey distance | 279.67 km |

### 6.2 Exploratory Investigations and Decisions

| Investigation | Finding | Decision and Justification |
|---|---|---|
| Vehicle distribution | BEV2 has approximately 2.6 times more observations | Stratify by vehicle to preserve representation |
| Temporal distribution | Unequal vehicle representation across months and hours | Retain temporal features to capture potential seasonal and traffic patterns |
| Geographical distribution | Journeys concentrated around several locations | Retain coordinates as potential location-related predictors |
| Repeated origin-destination pairs | 52.37% of journeys belonged to repeated groups at three-decimal precision | Avoid geographical grouping because similar endpoints do not necessarily represent identical routes |
| Journey distribution | Short journeys dominate the dataset | Preserve the original distribution and evaluate performance by distance |

### 6.3 Feature Engineering

Average journey speed was introduced as an additional
predictor because speed influences vehicle energy demand.

Average speed (km/h) = Distance (km) / Duration (min) × 60

This increased the candidate predictor count from 13 to 14.

Average speed does not provide independent information
beyond distance and duration, but explicitly represents
their relationship.

### 6.4 Train-Test Split

Three splitting methodologies were considered.

| Method | Decision | Justification |
|---|---|---|
| Chronological split | Not selected | Unequal temporal and vehicle coverage could produce substantially different partitions |
| Geographical group split | Not selected | Coordinate rounding introduces arbitrary boundaries and does not establish identical routes |
| Stratified random split | Selected | Preserves vehicle representation and evaluates held-out journeys from the observed population |

#### Final Split

| Vehicle | Training | Testing | Total |
|---|---:|---:|---:|
| BEV1 | 265 | 114 | 379 |
| BEV2 | 694 | 298 | 992 |
| Total | 959 | 412 | 1,371 |

- Training: 70%
- Testing: 30%
- Stratification: Vehicle ID
- Random seed: 42
- Shared session identifiers: 0

Limitation:
This split does not independently establish generalization
to unfamiliar routes, vehicles or future periods.

### 6.5 Training-Set Correlation Analysis

Feature-target correlation analysis was performed
using only the 959 training observations.

| Feature | Pearson Correlation with Energy |
|---|---:|
| Distance | 0.9899 |
| Journey duration | 0.9000 |
| Average speed | 0.7849 |
| Initial battery temperature | 0.1275 |
| Initial SOC | 0.0746 |
| Month | 0.0637 |
| Initial ambient temperature | 0.0401 |

#### Decisions and Justification

- Retain distance as the strongest observed linear predictor.
- Retain duration and average speed because they represent
  physically relevant journey characteristics.
- Retain weakly correlated features because Pearson
  correlation does not capture nonlinear relationships
  or feature interactions.
- Retain correlated predictors while acknowledging
  potential multicollinearity in linear regression.
- Include multiple linear regression as a benchmark
  because distance has a strong linear relationship
  with energy consumption.

## 7. Final Feature Selection

### 7.1 Selected Predictors

| Category | Feature | Reason for Selection |
|---|---|---|
| Vehicle | vehicle_id | Vehicle-specific characteristics |
| Temporal | month | Seasonal patterns |
| Temporal | day_of_week | Weekly traffic and usage patterns |
| Temporal | hour | Time-dependent driving conditions |
| Geographical | start_lat | Departure location |
| Geographical | start_lon | Departure location |
| Geographical | end_lat | Destination location |
| Geographical | end_lon | Destination location |
| Journey | distance_km | Distance-dependent energy demand |
| Journey | journey_duration_min | Time-dependent energy demand |
| Journey | average_speed_kmh | Speed-related energy demand |
| Battery | initial_soc | Initial battery charge and regenerative constraints |
| Battery | initial_battery_temp | Battery operating conditions |
| Environmental | initial_ambient_temp | Thermal management requirements |

Total predictors: 14

Target variable: net_energy_kwh

### 7.2 Excluded Features

| Excluded Feature | Reason |
|---|---|
| session_id | Unique identifier |
| journey_start | Relevant temporal components already extracted |
| journey_end | Unavailable before arrival |
| session_duration_min | Recording duration rather than driving duration |
| journey_discharge_kwh | Direct component of target |
| journey_regen_kwh | Direct component of target |
| energy_per_km | Calculated directly from target |
| final_soc | Unavailable before departure |
| soc_drop | Requires final SOC |
| gps_distance_km | Supporting validation measurement |
| distance_difference_pct | Supporting validation measurement |

### 7.3 Prediction-Time Feature Availability

| Historical Training Feature | Intended Future Input |
|---|---|
| Actual distance | Planned route distance |
| Actual journey duration | Estimated journey duration |
| Actual average speed | Estimated average speed |
| Recorded destination | Planned destination |

Historical journey measurements were used as proxies
for planned journey characteristics.

Performance using genuine pre-departure estimates
has not yet been independently validated.

## 8. Model Preparation

### 8.1 Cross-Validation

Five-fold cross-validation was established exclusively
within the training dataset.

| Configuration | Value |
|---|---|
| Training observations | 959 |
| Validation folds | 5 |
| Training observations per fold | 767–768 |
| Validation observations per fold | 191–192 |
| Stratification | Vehicle ID |
| Random seed | 42 |

All models used identical validation folds to ensure
consistent comparison.

### 8.2 Encoding and Scaling

| Operation | Decision | Justification |
|---|---|---|
| Vehicle encoding | Binary one-hot encoding | Represent vehicle categories numerically |
| Linear regression | StandardScaler | Improve numerical conditioning and feature scale consistency |
| Tree-based models | No numerical scaling | Tree decisions are based on feature thresholds |
| Target transformation | None | Preserve energy measurements in kWh |
| Preprocessing | Model-specific pipelines | Fit transformations exclusively on training observations within each fold |

### 8.3 Final Model-Ready Dataset

| Property | Result |
|---|---:|
| Validated observations | 1,371 |
| Selected predictors | 14 |
| Prediction target | 1 |
| Training observations | 959 |
| Testing observations | 412 |
| Missing predictor values | 0 |
| Cross-validation folds | 5 |

Exported files:

- energy_train.csv
- energy_test.csv
- preprocessing_templates.joblib