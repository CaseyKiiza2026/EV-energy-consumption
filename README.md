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


## Vehicle Identification

The dataset contains driving sessions collected from two electric vehicles:

| Vehicle ID | Vehicle | Battery Capacity | Battery Chemistry |
|---|---|---|---|
| BEV1 | Tesla Model Y Standard Range | 60.5 kWh | LFP |
| BEV2 | Tesla Model Y Long Range | 78.8 kWh | NCA |

The vehicle identifier was extracted from each driving session's filename.

Vehicle ID was retained as a candidate categorical feature because the two vehicles have different physical and battery characteristics.

Battery capacity, chemistry and vehicle model were not included as separate initial model features because these characteristics are fixed for each vehicle in the available dataset.

With only two vehicles, their individual effects cannot be independently learned reliably.

Battery capacity remains relevant for the future EVRP research extension.

### Limitation

The initial model should not be assumed to generalize to electric vehicles outside the two represented in the training dataset.


## Investigation of Driving Session Classification

The original researchers' data processing script was investigated to understand how driving sessions were identified and numbered.

Reference: `data_processing_V2.py`

The researchers calculated the time difference between consecutive recorded timestamps.

A new driving session was created whenever this difference exceeded 60 seconds.

Therefore:

- A recording gap of 60 seconds or less remains within the same session.
- A recording gap greater than 60 seconds creates a new session.
- Session numbering identifies recorded segments rather than unique physical routes.

This classification is based on recording continuity, not necessarily continuous vehicle movement.

### Potential Limitations

A single physical journey could potentially be divided into multiple recorded driving sessions if recording was interrupted.

Similarly, multiple physical journeys could potentially appear within one recorded session if data collection continued during a prolonged stationary period.

These are potential limitations, not confirmed dataset-wide problems.

The original research paper mentions vehicle sleep mode during some charging sessions, resulting in reduced data coverage. However, this does not establish the reason for interruptions between driving sessions.

Further investigation of the researchers' choice of the 60-second threshold was deferred.

Automated validation will instead identify potentially fragmented journeys and prolonged stationary periods followed by resumed movement.


## Recorded Session Duration vs. Journey Duration

The initial duration calculation used the first and last timestamps of the entire recorded driving session.

However, further investigation revealed that the recording period included observations before the vehicle began moving and after its final recorded movement.

For the purpose of predicting journey energy consumption, a distinction was established between:

- Recorded session duration.
- Estimated journey duration.

The estimated journey boundaries were identified using the first and last positive vehicle speed readings from `DI_uiSpeed`.

All observations between these boundaries were retained, including stationary observations.

Stationary observations were retained because vehicles can continue consuming energy through auxiliary systems while stopped at traffic lights, in congestion or during other temporary stops.

The journey duration is calculated as:

$$
T_{\text{journey}} =
\frac{t_{\text{last positive speed}} -
t_{\text{first positive speed}}}{60}
$$

Where the timestamp difference is expressed in seconds.

### Drive 1 Results

| Measurement | Recorded Session | Estimated Journey |
|---|---|---|
| Start time (UTC) | 06:12:26 | 06:27:43 |
| End time (UTC) | 06:54:03 | 06:46:08 |
| Duration | 41.616667 min | 18.416667 min |
| Number of observations | 2,498 | 1,106 |

Approximately 23 minutes and 12 seconds of recording occurred outside the estimated journey window.

### Methodological Limitation

The first and last positive speed readings are approximations of physical departure and arrival.

Missing speed readings and prolonged stationary periods may affect the accuracy of these boundaries.

These conditions will be flagged during automated preprocessing rather than assuming that every recorded session represents exactly one physical journey.


## Temporal Feature Engineering

The original timestamps are recorded in UTC.

For temporal feature extraction, the estimated departure timestamp was converted to Belgian local time using the `Europe/Brussels` timezone.

The following candidate features were extracted:

- Departure month.
- Day of the week.
- Departure hour.

Local time was selected because traffic conditions, commuting patterns and other human activities are associated with local time.

The timezone conversion also accounts for daylight saving time.

UTC timestamps are retained for chronological processing and session identification.

### Drive 1 Results

| Variable | Value |
|---|---|
| Departure timestamp (UTC) | 2024-07-24 06:27:43 |
| Local departure timestamp | 2024-07-24 08:27:43 |
| Month | 7 |
| Day of week | 2 (Wednesday) |
| Hour | 8 |

The predictive usefulness of these temporal features will be evaluated during modeling.


## Journey-Specific Energy Consumption

The initial energy consumption calculation was performed across the entire recorded driving session.

Following the investigation of journey boundaries, energy consumption was recalculated within the estimated journey window.

The following cumulative counters were used:

- `TotalDischargeKWh3D2`
- `BMS_kwhRegenChargeTotal`

Total battery discharge was selected instead of driving-only discharge because it includes energy consumed by auxiliary systems in addition to vehicle propulsion.

Net energy consumption is calculated as:

$$
E_{\text{net}} =
E_{\text{discharge}} - E_{\text{regeneration}}
$$

Since both energy variables are cumulative counters, consumption over an interval is obtained from the change in the counter rather than the sum of its recorded values.

Counter monotonicity was checked before using maximum-minus-minimum calculations.

Unexpected counter decreases or resets could otherwise produce incorrect energy consumption values.

### Regenerative Energy Boundary Validation

The total discharge counter was available at one-second resolution, whereas the regenerative energy counter was recorded at approximately 12-second intervals.

Consequently, regeneration readings may not be available at the exact departure and arrival timestamps.

The regenerative counter readings within the estimated journey were compared against readings outside the journey window.

For Drive 1, the available boundary readings provided evidence that additional regenerative energy was not missed at the estimated journey boundaries.

This condition must be validated independently for other sessions.

### Full Session vs. Journey Energy Consumption

| Measurement | Recorded Session | Estimated Journey |
|---|---:|---:|
| Duration (min) | 41.616667 | 18.416667 |
| Total discharge (kWh) | 4.724 | 4.652 |
| Regenerated energy (kWh) | 1.616 | 1.616 |
| Net energy consumption (kWh) | 3.108 | 3.036 |

The difference between the two net energy measurements is:

$$
3.108 - 3.036 = 0.072 \text{ kWh}
$$

The additional 72 Wh was recorded outside the estimated journey window.

### Final Decision

The journey-specific net energy consumption of 3.036 kWh was selected as the target variable for Drive 1.

The corresponding journey duration was retained as a candidate predictor.

The full-session energy consumption and duration remain useful for comparison and validation but are not the selected prediction target and duration input.


## Alignment of Geographical and Initial Condition Features

Following the establishment of the estimated journey boundaries, the geographical, battery and environmental measurements were aligned with the journey rather than the entire recording period.

The previous extraction of initial conditions from the beginning of the recorded session was superseded because conditions could change before departure.

The following variables were extracted at the estimated journey boundaries:

- Origin coordinates.
- Destination coordinates.
- Initial state of charge.
- Final state of charge.
- Initial maximum battery pack temperature.
- Initial ambient temperature.

### Drive 1 Results

| Variable | Value |
|---|---:|
| Origin latitude | 50.929482 |
| Origin longitude | 5.324553 |
| Destination latitude | 50.817349 |
| Destination longitude | 5.213353 |
| Initial SOC (%) | 90.4 |
| Final SOC (%) | 85.1 |
| Initial battery temperature (°C) | 26.25 |
| Initial ambient temperature (°C) | 20.0 |

The departure readings are treated as approximations of the conditions at the beginning of the journey.

For future pre-departure predictions, equivalent measurements must be available at or before departure.


## Distance Measurement and Validation

The odometer was retained as the primary source of historical distance traveled.

An invalid odometer reading of 4294967.295 km was identified during the investigation of Drive 1.

This value corresponds numerically to the maximum unsigned 32-bit integer multiplied by the odometer scaling factor of 0.001.

The invalid reading was replaced with a missing value without modifying the original raw dataset.

The remaining valid odometer readings were checked for monotonicity before calculating distance.

GPS distance was calculated using the Haversine formula between consecutive geographical coordinates and summing the resulting segment distances.

Two isolated missing GPS observations were interpolated during the Drive 1 analysis.

Longer or boundary-related missing GPS intervals will require separate validation during automation.

### Distance Cross-Validation Results

| Measurement | Value |
|---|---:|
| Odometer distance (km) | 18.031 |
| GPS distance (km) | 18.026118 |
| Absolute difference (m) | Approximately 4.88 |
| Percentage difference (%) | 0.027074 |

Percentage difference was calculated as:

$$
D_{\text{difference}} =
\frac{|D_{\text{odometer}}-D_{\text{GPS}}|}
{D_{\text{odometer}}}
\times 100
$$

The close agreement supports retaining the odometer-derived distance for Drive 1.

Both distance measurements were obtained from historical recorded data.

The GPS and odometer distance calculations were performed over their available session coverage. Their agreement provides supporting evidence, but does not independently prove exact journey-boundary coverage.

The additional speed-integrated distance calculation proposed in the original roadmap was deferred.


## State of Charge Change

SOC change was calculated as:

$$
\Delta SOC = SOC_{\text{initial}} - SOC_{\text{final}}
$$

For Drive 1:

$$
\Delta SOC = 90.4 - 85.1 = 5.3
$$

The journey produced a reduction of 5.3 percentage points in battery state of charge.

Initial SOC was retained as a candidate prediction feature.

Final SOC and SOC change were retained for validation and analysis but excluded from the proposed model inputs because they are only known after the journey.


## Energy Consumption per Kilometer

Energy consumption per kilometer was recalculated using the journey-specific net energy consumption.

$$
E_{\text{Wh/km}} =
\frac{E_{\text{net,kWh}}\times1000}
{D_{\text{km}}}
$$

For Drive 1:

$$
E_{\text{Wh/km}} =
\frac{3.036\times1000}{18.031}
$$

$$
E_{\text{Wh/km}} \approx 168.38
$$

| Measurement | Value |
|---|---:|
| Full-session energy per kilometer | 172.37 Wh/km |
| Journey energy per kilometer | 168.38 Wh/km |

Energy per kilometer was retained for:

- Energy efficiency analysis.
- Comparison between driving sessions.
- Identification of potentially anomalous energy consumption values.

It will not be used as an input feature because it is calculated directly from the target variable and would introduce target leakage.


## Investigation of Speed as a Prediction Feature

Vehicle speed was investigated as a potential predictor of energy consumption.

Speed is physically relevant because aerodynamic resistance, acceleration, deceleration and regenerative braking influence energy requirements.

The following speed statistics were considered:

- Average journey speed.
- Maximum speed.
- Minimum speed.
- Speed standard deviation.
- Upper speed percentiles.

Average journey speed can also be derived from distance and journey duration.

Maximum speed and speed variability could provide additional information about historical driving behavior.

However, observed speed statistics are only fully known after the journey has been completed.

### Final Decision

No additional observed speed features will be included in the initial model.

This decision was made to preserve the intended pre-departure prediction setting.

Recorded vehicle speed will continue to be used for:

- Identification of journey boundaries.
- Detection of stationary periods.
- Automated data quality validation.

Expected average speed or estimated route speed may be investigated during the future research extension.


## Historical Measurements vs. Pre-Departure Estimates

An important distinction was identified between historical measurements and the corresponding values available before a future journey.

| Historical Measurement | Future Equivalent |
|---|---|
| Actual odometer distance | Planned route distance |
| Observed journey duration | Estimated journey duration |
| Recorded destination | Planned destination |

The model does not inherently distinguish measured numerical inputs from estimated numerical inputs.

However, differences between observed and estimated values may affect prediction accuracy.

### Agreed Decision

Historical odometer distance and observed journey duration will be retained as candidate predictors for the initial research models.

The immediate research objective is to develop and evaluate energy consumption prediction models using the available dataset.

The impact of estimated route distance and journey duration on future predictions remains a documented modeling limitation.

This limitation does not prevent automated preprocessing or initial model development.

Evaluation using observed inputs alone must not be interpreted as establishing the same accuracy under pre-departure estimation conditions.


## Session-Level Data Aggregation

After completing the manual calculations and methodological review, a new DataFrame named `session_summary` was created.

The purpose of this DataFrame is to represent each recorded driving session using one structured row.

For Drive 1, the data processing workflow produced:

| DataFrame | Number of Rows |
|---|---:|
| Original driving session | 2,498 |
| Estimated journey window | 1,106 |
| Aggregated session | 1 |

The final aggregated reference DataFrame contains 25 columns.

### Candidate Input Features

| Variable | Drive 1 Value |
|---|---:|
| vehicle_id | BEV1 |
| month | 7 |
| day_of_week | 2 |
| hour | 8 |
| start_lat | 50.929482 |
| start_lon | 5.324553 |
| end_lat | 50.817349 |
| end_lon | 5.213353 |
| distance_km | 18.031 |
| journey_duration_min | 18.416667 |
| initial_soc | 90.4 |
| initial_battery_temp | 26.25 |
| initial_ambient_temp | 20.0 |

These 13 variables represent candidate input features rather than the final statistically selected feature set.

Distance and duration are historical training measurements. Their corresponding future inputs would be planned distance and estimated duration.

### Target Variable

| Variable | Drive 1 Value |
|---|---:|
| net_energy_kwh | 3.036 |

### Supporting Variables

| Variable | Purpose |
|---|---|
| session_id | Session identification |
| journey_start | Chronological metadata |
| journey_end | Chronological metadata |
| session_duration_min | Recorded session duration |
| journey_discharge_kwh | Target construction |
| journey_regen_kwh | Target construction |
| energy_per_km | Energy efficiency analysis |
| final_soc | Validation |
| soc_drop | Validation |
| gps_distance_km | Distance validation |
| distance_difference_pct | Distance consistency |

Supporting variables are retained within the processed research dataset but are not automatically included as model inputs.

This preserves information necessary for validation, investigation and reproducibility.

The full-session net energy result of 3.108 kWh is retained in the research documentation. It is not currently a separate column in the 25-column aggregated DataFrame.


## Final Verification of Drive 1

The aggregated DataFrame was inspected to verify its dimensions, completeness and consistency with the preceding calculations.

The resulting shape was:

    (1, 25)

The DataFrame contained:

- 13 candidate input features.
- 1 target variable.
- 11 supporting variables.

All 25 columns contained visible values.

The aggregated energy, distance, duration, SOC, temperature and energy efficiency measurements were consistent with the preceding manual calculations.

This verification establishes consistency for the reference session. It does not establish that the same methodology will work without exceptions across the remaining driving files.

The automated preprocessing phase will therefore implement additional validation and exception handling.


## Revision of the Research Roadmap

Several alternative execution roadmaps were considered during methodology development.

The original November 30 roadmap focused on manual preprocessing, feature decisions, automated preprocessing and machine learning.

A subsequent expanded roadmap introduced chronological vehicle activity reconstruction and EVRP integration.

Following a review of the professors' assigned action items, the immediate research scope was clarified.

The primary objective is to develop, evaluate and compare machine learning models that predict electric vehicle energy consumption.

Vehicle activity reconstruction, charging analysis and EVRP integration are not prerequisites for delivering the initial machine learning results.

The agreed Master Research Roadmap therefore separates the research into two consecutive parts.

### Part I — Professor-Aligned Research

| Phase | Objective |
|---|---|
| 1 | Establish and verify the preprocessing methodology |
| 2 | Automate preprocessing and validation |
| 3 | Perform feature selection and the 70/30 training-test split |
| 4 | Train and compare regression models |
| 5 | Evaluate and present research results |

The original November 30 roadmap is retained as the detailed preprocessing reference.

The initial model comparison will include a mean prediction baseline, multiple linear regression, random forest, gradient boosting and XGBoost.

Performance will be evaluated using MAE, RMSE and R².

Data-dependent feature selection, preprocessing transformations and model tuning will be fitted using training data rather than the held-out test set.

### Part II — Research Extension

The expanded roadmap will be pursued after the professors' initial research requirements have been fulfilled.

The extension will build upon the completed preprocessing pipeline, validated dataset and predictive models.

Its objectives include:

- Chronological reconstruction of vehicle activity.
- Integration of driving, parking and charging sessions.
- Investigation of additional predictive features.
- Improvement of the energy consumption prediction model.
- Exploration of EVRP integration.

This extension reuses the initial research rather than restarting it.


## Research Limitations and Validation Requirements

The following limitations were identified during manual preprocessing:

| Limitation | Planned Handling |
|---|---|
| Only two vehicles | Restrict model generalization claims |
| Limited number of driving sessions | Evaluate overfitting during modeling |
| Recording-based session classification | Automated boundary validation |
| Potentially fragmented journeys | Compare consecutive sessions |
| Prolonged stationary periods | Automated anomaly flags |
| Missing speed observations | Journey-boundary validation |
| Counter resets and invalid readings | Automated sensor validation |
| Different sensor sampling frequencies | Energy boundary coverage checks |
| External charging during driving files | Charging contamination validation |
| Repeated routes | Consider dependence when splitting data |
| Observed versus estimated inputs | Document and evaluate prediction limitations |
| Limited route and environmental information | Investigate during future extension |

The separate `VALIDATION_CHECKLIST.md` document contains the detailed automated validation requirements.

Thresholds and exception handling rules will be evaluated using representative sessions rather than assumed to be suitable for the entire dataset based on Drive 1.

Flagged sessions will not be silently corrected, merged or removed without documented justification.


## Transition to Phase 2 — Automated Preprocessing

Following the manual preprocessing and reference-row verification, the next objective is to apply the established methodology across all 1,396 driving files.

Instead of duplicating preprocessing code across notebooks, a modular project structure was proposed.

### Proposed Project Structure

    EV-energy-consumption/
    ├── data/
    │   ├── raw/
    │   └── processed/
    ├── notebooks/
    │   ├── data_exploration.ipynb
    │   └── data_preprocessing.ipynb
    ├── src/
    │   ├── __init__.py
    │   ├── preprocessing.py
    │   └── validation.py
    ├── tests/
    │   └── test_preprocessing.py
    ├── VALIDATION_CHECKLIST.md
    ├── README.md
    ├── requirements.txt
    └── .gitignore

The exploration notebook will preserve the original investigation and methodology.

Reusable preprocessing functions will be implemented in Python modules under `src/`.

The preprocessing notebook will be used to execute, inspect and test the reusable functions.

This structure supports:

- Modularity.
- Separation of concerns.
- Reusability.
- Maintainability.
- Reproducibility.
- Automated testing.

The final implementation structure remains subject to approval.


## Phase 2 Execution Plan

1. Establish the preprocessing project structure.
2. Convert existing calculations into reusable functions.
3. Implement the automated validation requirements.
4. Test the pipeline against the verified Drive 1 reference row.
5. Test representative sessions and problematic cases.
6. Process all 1,396 driving files.
7. Investigate flagged sessions.
8. Spot-check accepted sessions.
9. Export the validated session-level dataset and validation report.

### Expected Deliverables

- Reusable preprocessing functions.
- Automated data quality checks.
- Preprocessing tests.
- Processed driving-session dataset.
- Validation report.
- Documented exclusions.

The processed dataset will contain up to 1,396 accepted session-level rows.

The final number of accepted sessions will depend on the automated validation results.


## Current Research Status — December 3, 2026

- [x] Investigate the dataset and source processing methodology.
- [x] Establish the manual preprocessing methodology.
- [x] Calculate and validate Drive 1 reference measurements.
- [x] Define the energy consumption target.
- [x] Identify candidate prediction features.
- [x] Aggregate Drive 1 into one session-level row.
- [x] Inspect the aggregated reference DataFrame.
- [x] Approve and establish the automated preprocessing structure.
- [ ] Implement reusable preprocessing functions.
- [ ] Implement automated validation checks.
- [ ] Process the complete driving dataset.
- [ ] Perform feature selection and the 70/30 split.
- [ ] Train and compare machine learning models.
- [ ] Evaluate and present initial research results.

No machine learning models have been trained at this stage.

The immediate priority is Phase 2: automated preprocessing.

## Phase 2 — Automated Dataset Construction

Following the verification of Drive 1, the manual
preprocessing methodology was converted into reusable
Python functions.

### Pipeline Architecture

| Module | Responsibility |
|---|---|
| preprocessing.py | Data cleaning, transformation, calculations and session aggregation |
| validation.py | Data quality checks and anomaly detection |
| pipeline.py | File discovery, batch processing and exception handling |
| data_preprocessing.ipynb | Function testing, execution and inspection |

### Implemented Operations

- CSV loading and schema validation.
- Timestamp conversion and validation.
- Recorded session duration calculation.
- Speed validation and journey boundary identification.
- External charging detection.
- Cumulative energy counter validation.
- Journey-specific net energy calculation.
- Energy counter boundary validation.
- GPS validation and isolated missing-value interpolation.
- Odometer cleaning and distance calculation.
- Haversine distance calculation and distance comparison.
- SOC and temperature feature extraction.
- Temporal feature extraction.
- Session-level aggregation.
- Single-session and batch processing.

### Reference Session Verification

The automated preprocessing functions successfully
reproduced all 25 variables from the manually verified
Drive 1 reference row.

The pipeline was subsequently tested on three driving
sessions representing both BEV1 and BEV2.

Missing GPS distance measurements were identified in the
two BEV2 test sessions and retained for investigation.

## Full Dataset Construction

The automated pipeline was executed across all 1,396
driving-session files.

### Processing Results

| Metric | Result |
|---|---:|
| Input files | 1,396 |
| Successfully aggregated sessions | 1,380 |
| Sessions without summaries | 16 |
| Aggregation success rate | 98.85% |
| Processing exceptions | 0 |
| Execution time | 63.6 seconds |

### Processing Status

| Status | Number of Sessions |
|---|---:|
| Provisional | 1,380 |
| No observed movement | 10 |
| Invalid energy counter | 6 |
| Total | 1,396 |

Sessions classified as having no observed movement
contained no positive speed readings from which
journey boundaries could be established.

Sessions classified as having invalid energy counters
failed the implemented counter validation requirements.

These sessions require further investigation before
permanent exclusion.

### Generated Dataset Dimensions

| Dataset | Shape |
|---|---|
| Session-level dataset | (1380, 25) |
| Validation report | (1396, 62) |

The session-level dataset contains:

- 13 candidate prediction features.
- 1 target variable.
- 11 supporting variables.

The validation report accounts for every input file,
including sessions for which summaries could not be
constructed.

### Dataset Acceptance

Successful aggregation does not establish that a session
is suitable for model training.

All successfully constructed rows remain provisional
until dataset-level validation and anomaly investigation
have been completed.

Outstanding validation safeguards and thresholds will
be addressed using evidence from the complete dataset
and representative raw driving sessions.

### Feature Normalization

The constructed dataset retains measurements in their
original physical units.

Feature normalization will be performed during the
machine learning preprocessing stage, after the
training-test split.

Normalization parameters will be fitted exclusively
using training data to prevent data leakage.

## Current Research Checkpoint

- [x] Manual preprocessing methodology.
- [x] Drive 1 reference verification.
- [x] Reusable preprocessing functions.
- [x] Core validation functions.
- [x] Session-level aggregation.
- [x] Single-session automation.
- [x] Batch processing pipeline.
- [x] Provisional dataset construction.
- [ ] Dataset-level validation.
- [ ] Outstanding validation safeguards.
- [ ] Anomaly investigation and documented exclusions.
- [ ] Final dataset acceptance.
- [ ] Exploratory data analysis.
- [ ] Feature engineering and selection.
- [ ] 70/30 training-test split.
- [ ] Feature normalization.
- [ ] Model development.
- [ ] Model evaluation and comparison.

## Task 12 — Dataset-Level Validation

Following the implementation of the automated preprocessing
pipeline, all 1,396 driving sessions were processed to assess
data quality, identify anomalies and establish reliable
acceptance criteria for the initial machine learning dataset.

The pipeline produced:

- 1,380 provisional session-level observations.
- 1,396 session-level validation reports.
- 25 aggregated dataset columns.
- Zero unexpected processing exceptions.

Flagged sessions were investigated before making exclusion
or recovery decisions, rather than automatically removing
observations with missing or unusual measurements.

### 12.1 — Missing Value Assessment

An initial assessment identified missing values in:

- Departure and arrival coordinates.
- Initial state of charge (SOC).
- Initial battery temperature.
- Initial ambient temperature.
- Calculated GPS distance.
- GPS and odometer distance discrepancy.

The primary odometer distance and net energy consumption
target contained no missing values within the provisional
dataset.

Missing values were investigated individually according
to their importance to the prediction objective.

### 12.2 — Validation Report Assessment

The automated validation report identified several areas
requiring further investigation:

- External charging observations.
- Energy counter boundary uncertainty.
- Unexpected timestamp gaps.
- Unresolved missing GPS coordinates.
- Missing initial vehicle conditions.

Validation flags were treated as investigation requirements
rather than automatic exclusion criteria.

### 12.3 — Investigation of Unsuccessful Sessions

Of the 1,396 original driving sessions, 16 could not be
successfully aggregated.

#### No Observed Movement

Ten sessions contained no positive vehicle speed readings.

Investigation of their cleaned odometer measurements also
identified zero recorded distance change.

Although incomplete sensor coverage prevents confirmation
that the vehicles remained stationary throughout the entire
recording, reliable driving journey boundaries could not
be established.

**Decision:** Exclude these ten sessions from the initial
driving energy prediction dataset.

#### Insufficient Energy Counter Readings

Six sessions contained insufficient regenerative energy
counter observations within their estimated journey windows.

No counter decreases were identified in these sessions.
However, reliable net energy consumption targets could not
be established using the existing calculation methodology.

**Decision:** Exclude these six sessions.

All original recordings are preserved for future analysis.

**Remaining provisional dataset: 1,380 sessions.**

### 12.4 — Investigation of Flagged Sessions

#### 12.4.1 — External Charging

The initial validation report identified 93 sessions with
positive charging-line current or charging-line power
somewhere within their recorded session periods.

The existing journey extraction and charging validation
functions were reused to distinguish charging observations
inside and outside the estimated journey.

Results:

| Investigation result | Sessions |
|---|---:|
| No charging detected within journey | 91 |
| Charging detected within journey | 2 |

The two affected sessions each contained a single positive
charging current observation.

| Session | Current | Recorded charging power |
|---|---:|---:|
| BEV2_2024-08-02_drive6 | 2.0 A | 0 |
| BEV2_2024-09-08_drive1 | 0.3 A | 0 |

Vehicle speed was unavailable at both observations.

These isolated readings did not independently establish
that external energy transfer occurred.

**Initial decision:**

- Retain both sessions provisionally.
- Preserve the original charging measurements.
- Document the ambiguous observations.
- Investigate further if additional evidence becomes available.

Both sessions were subsequently identified during the
timestamp gap investigation as containing strong evidence
of intermediate external charging.

This demonstrated that charging-line observations alone
were insufficient to detect all charging activity.

#### 12.4.2 — Energy Boundary Uncertainty

The energy counter boundary validation assessed whether
valid measurements were available immediately before and
after the estimated journey boundaries.

| Boundary issue | Sessions |
|---|---:|
| Insufficient discharge boundary readings | 78 |
| Discharge boundary uncertainty | 2 |
| Insufficient regeneration boundary readings | 228 |
| Regeneration boundary uncertainty | 141 |

Accounting for overlapping validation flags, 370 unique
sessions required investigation.

The nearest valid counter measurements surrounding each
journey boundary were compared to quantify the potential
energy discrepancy.

| Counter | Boundary | Maximum measurable discrepancy |
|---|---|---:|
| Regeneration | Departure | 0.025 kWh |
| Regeneration | Arrival | 0.022 kWh |
| Discharge | Departure | 0.002 kWh |
| Discharge | Arrival | 0.000 kWh |

Missing surrounding counter measurements were investigated
by measuring the available recording duration outside the
journey boundaries.

| Counter | Boundary | Maximum available duration |
|---|---|---:|
| Regeneration | Departure | 11 seconds |
| Regeneration | Arrival | 11 seconds |
| Discharge | Departure | 0 seconds |
| Discharge | Arrival | 0 seconds |

The missing discharge observations occurred where the
recording started or ended at the journey boundary.

The missing regeneration observations were consistent with
the approximately 12-second sampling interval of the
regenerative energy counter and limited recording coverage.

These findings did not indicate prolonged boundary-related
sensor failure.

**Decision:**

- Retain all 370 affected sessions provisionally.
- Preserve the existing energy calculation methodology.
- Use the first and last valid counter measurements within
  the estimated journey.
- Document unquantifiable boundary energy as a limitation.

The measurable discrepancies were small, but their relative
importance may vary with total journey energy consumption.

The investigation does not establish that unobserved
boundary energy is zero.

**Additional exclusions: 0.**

#### 12.4.3 — Timestamp Gaps and Intermediate Charging

The validation report initially identified 93 sessions
containing unexpected timestamp gaps.

After isolating the estimated driving journeys:

| Gap location | Sessions |
|---|---:|
| Outside journey only | 50 |
| Within journey | 43 |

The 43 affected journeys were investigated to quantify
the number and severity of missing expected observations.

| Statistic | Missing expected observations |
|---|---:|
| Minimum | 1 |
| Median | 30 |
| 75th percentile | 47 |
| Maximum | 3,472 |

Missing observations were also expressed as a percentage
of the expected journey observations.

Nine sessions exhibited approximately 17% to 54% missing
observations, while the remaining 34 contained less than
10% missing observations.

However, missing timestamps alone do not establish that
energy consumption or distance measurements are unreliable,
because cumulative counters may preserve changes across
recording interruptions.

To investigate the underlying vehicle activity, the
following measurements were compared across each gap:

- Odometer distance.
- Total discharge energy.
- Regenerative energy.
- Total charged energy.
- State of charge.

Several long recording gaps contained substantial increases
in SOC and total charged energy, without corresponding
increases in recorded distance or regenerative energy.

For example, BEV2_2024-11-22_drive4 exhibited:

| Measurement | Change |
|---|---:|
| Recording gap | 3,473 seconds |
| Odometer distance | 0 km |
| Discharge energy | 0.018 kWh |
| Regenerative energy | 0 kWh |
| Total charged energy | 38.468 kWh |
| SOC | +47.6 percentage points |

This provided strong evidence of intermediate external
charging during the missing recording period.

Nine unique sessions were identified:

- BEV2_2024-11-22_drive4
- BEV2_2024-09-08_drive1
- BEV2_2024-08-02_drive6
- BEV2_2024-07-05_drive7
- BEV2_2025-04-06_drive2
- BEV2_2024-08-31_drive3
- BEV2_2024-09-07_drive7
- BEV2_2025-04-05_drive3
- BEV2_2025-02-16_drive5

These recordings likely contain a combination of driving
and intermediate charging activity rather than uninterrupted
driving journeys.

Where sensor readings are sparse, the same counter change
may span multiple timestamp gaps. Individual gap energy
changes must therefore not be summed without checking
their measurement intervals.

**Decision:**

- Exclude the nine identified sessions from the initial
  driving energy prediction dataset.
- Retain the remaining sessions for further validation.
- Preserve excluded session IDs and exclusion reasons.
- Preserve all original recordings for the extended project.

These sessions are particularly relevant to future
chronological reconstruction of vehicle activities:

Driving → Parking → Charging → Driving

The identified nine sessions are not necessarily the only
sessions containing intermediate charging. Additional
cross-session and activity validation remains necessary.

**Additional exclusions: 9.**

**Remaining provisional dataset: 1,371 sessions.**

#### 12.4.4 — Missing GPS Data

The original GPS distance calculation used coordinates
across the full recorded session.

Because the Haversine calculation propagates missing
coordinate values, even a single unresolved GPS pair
could cause the calculated distance to become unavailable.

Following the exclusion of the nine intermediate charging
sessions, GPS coverage was investigated across the remaining
1,371 sessions.

| Metric | Result |
|---|---:|
| Mean missing GPS pairs before interpolation | 2.628 |
| Mean missing GPS pairs after interpolation | 1.848 |
| Median missing GPS pairs after interpolation | 1 |
| Maximum unresolved missing GPS pairs | 508 |

The investigation distinguished missing coordinates inside
and outside the estimated driving journey.

| GPS coverage | Sessions |
|---|---:|
| Complete GPS throughout recording | 222 |
| Missing GPS only outside journey | 1,049 |
| Missing GPS within journey | 100 |
| Total | 1,371 |

Approximately 92.7% of the remaining sessions contained
complete GPS coordinate pairs within their estimated
journey windows at the available recorded timestamps.

Missing GPS observations outside the journey were therefore
not considered sufficient justification for exclusion.

##### GPS Boundary Recovery

The 100 sessions containing missing GPS observations within
the journey were investigated further.

| Missing location | Sessions |
|---|---:|
| Departure | 78 |
| Arrival | 3 |
| Journey interior | 20 |

These categories were not mutually exclusive.

An initial recovery investigation searched for valid GPS
coordinates before departure and after arrival.

Only one missing departure location had a preceding valid
GPS observation, recorded two seconds before departure.

No missing arrival locations had subsequent valid GPS
observations outside the journey.

An alternative investigation examined the nearest valid
GPS observations inside the journey.

| Measurement | Departure | Arrival |
|---|---:|---:|
| Recoverable locations | 78 | 3 |
| Median time difference | 1 second | 1 second |
| Maximum time difference | 3 seconds | 1 second |
| Verifiable odometer displacement | 24 | 0 |

The maximum measurable displacement was 34 meters.

Displacement could not be verified for the remaining
57 boundary observations due to missing odometer readings
at the required timestamps.

**Decision:**

- Recover missing departure and arrival coordinates using
  the nearest valid GPS observation within the journey,
  subject to a maximum three-second recovery window.
- Flag recovered coordinates as historical approximations.
- Preserve the original raw GPS measurements.
- Acknowledge that spatial displacement could not be
  verified for every recovered observation.

The three-second threshold was selected based on the
observed availability of nearby GPS measurements.

Its effect on predictive performance remains to be evaluated.

##### Interior GPS Gaps

Investigation of unresolved gaps between valid GPS
observations identified:

| Metric | Result |
|---|---:|
| Identified interior gaps | 225 |
| Median gap duration | 3 seconds |
| Maximum gap duration | 56 seconds |
| Maximum missing pairs per identified gap | 5 |

The number of missing coordinate pairs did not necessarily
correspond to the elapsed gap duration because timestamps
could also be missing.

Further interpolation across extended gaps could introduce
artificial trajectories and inaccurate GPS distances.

**Decision:**

- Leave unresolved interior GPS observations unchanged.
- Retain odometer distance as the primary distance measurement.
- Calculate GPS distance over the journey window where
  reliable coordinate coverage permits.
- Compare GPS and odometer distances over equivalent
  measurement intervals.
- Preserve full recorded GPS trajectories for future
  vehicle activity reconstruction.

GPS distance is a secondary validation measurement rather
than a required prediction feature.

Departure and arrival coordinates remain candidate
prediction features, whose usefulness will be evaluated
during feature selection and model evaluation.

**Additional exclusions: 0.**

**Remaining provisional dataset: 1,371 sessions.**

#### 12.4.5 — Missing Initial Vehicle Conditions

Following the agreed exclusions, missing values remained
in three candidate pre-departure prediction features.

| Feature | Missing measurements |
|---|---:|
| Initial SOC | 3 |
| Initial battery temperature | 73 |
| Initial ambient temperature | 70 |
| Total | 146 |

An initial recovery investigation searched for the nearest
valid measurement before departure.

Only one missing battery temperature could be recovered
using a measurement recorded one second before departure.

An alternative recovery methodology was investigated
using the nearest valid measurements after departure.

Rather than assuming nearby measurements were sufficiently
accurate, an empirical stability investigation was proposed.

The methodology consisted of:

1. Identify the first available measurement after departure
   for sessions containing missing initial conditions.
2. Use sessions with complete initial measurements as
   reference observations.
3. Compare measurements during the first 30 seconds against
   their recorded departure values.
4. Quantify absolute changes using the mean, median,
   95th percentile and maximum.
5. Establish a justified recovery window based on reading
   availability and observed feature stability.

##### Recovery Availability

| Feature | Missing | Median delay | Maximum delay |
|---|---:|---:|---:|
| Ambient temperature | 70 | 1 second | 3 seconds |
| Battery temperature | 73 | 1 second | 3 seconds |
| SOC | 3 | 1 second | 1 second |

All 146 missing measurements had an available observation
within three seconds after departure.

##### Empirical Stability Assessment

The following changes were observed three seconds after
departure in sessions with complete initial measurements.

| Feature | Mean absolute change | 95th percentile | Maximum |
|---|---:|---:|---:|
| Ambient temperature (°C) | 0.029977 | 0.50 | 1.00 |
| Battery temperature (°C) | 0.008860 | 0.00 | 0.25 |
| SOC (percentage points) | 0.005526 | 0.058444 | 0.10 |

The median absolute change was zero for all three features.

These results demonstrated that the measured variables
were relatively stable during the initial three seconds
of the recorded journeys.

This provided empirical justification for using nearby
measurements instead of arbitrary statistical imputation
or unnecessary session exclusion.

**Decision:**

- Recover the one available battery temperature using the
  measurement recorded before departure.
- Recover the remaining 145 missing initial measurements
  using the nearest valid reading within three seconds
  after departure.
- Flag recovered measurements and record their temporal
  distance from the journey boundary.
- Preserve all original raw measurements.

Post-departure readings represent historical approximations
rather than genuine pre-departure observations.

The observed stability statistics do not guarantee identical
accuracy for sessions with missing initial measurements.

The potential impact of these approximations on predictive
performance must be acknowledged during model evaluation.

**Additional exclusions: 0.**

**Remaining provisional dataset: 1,371 sessions.**

## Task 12.4 — Consolidated Validation Decisions

| Investigation | Approved decision | Exclusions |
|---|---|---:|
| Unsuccessful session aggregation | Exclude unreliable journeys and targets | 16 |
| External charging observations | Retain ambiguous observations pending further evidence | 0 |
| Energy boundary uncertainty | Retain and document measurement limitations | 0 |
| Timestamp gaps | Exclude identified intermediate charging sessions | 9 |
| Missing GPS | Recover boundary locations and preserve unresolved interior gaps | 0 |
| Missing initial conditions | Recover using empirically justified nearby observations | 0 |
| Total | | 25 |

### Dataset Retention

| Metric | Result |
|---|---:|
| Original driving sessions | 1,396 |
| Successfully aggregated sessions | 1,380 |
| Additional approved exclusions | 9 |
| Provisionally retained sessions | 1,371 |
| Total excluded sessions | 25 |
| Dataset retention | 98.21% |

## Approved Changes Pending Pipeline Integration

The investigations and methodological decisions are complete
through Task 12.4.5.

The approved changes must be consolidated into the reusable
preprocessing and validation pipeline during finalization.

Pending implementation includes:

- Intermediate charging detection and exclusion reporting.
- GPS boundary recovery using the three-second window.
- Journey-level GPS and odometer distance comparison.
- Initial condition recovery using nearby measurements.
- Recovery flags and measurement provenance.
- Preservation of original and excluded session records.
- Verification of the updated pipeline against the original
  reference session and representative affected sessions.
- Regeneration of the processed dataset and validation report.

The provisional dataset must not yet be considered the final
machine learning dataset.

## Current Research Status — December 7, 2026

### Phase 2 — Automated Preprocessing and Validation

- [x] Implement reusable preprocessing functions.
- [x] Implement initial automated validation functions.
- [x] Verify the automated Drive 1 reference row.
- [x] Process all 1,396 driving sessions.
- [x] Investigate unsuccessful sessions.
- [x] Investigate external charging observations.
- [x] Investigate energy boundary uncertainty.
- [x] Investigate timestamp gaps.
- [x] Investigate missing GPS observations.
- [x] Investigate missing initial conditions.
- [ ] Task 12.5 — Cross-session validation.
- [ ] Task 12.6 — Final quality checks and acceptance criteria.
- [ ] Task 12.7 — Pipeline integration and dataset finalization.

### Next Research Checkpoint

Task 12.5 will investigate relationships between sessions
belonging to the same vehicle, including:

- Duplicate journeys.
- Overlapping recording periods.
- Potentially fragmented journeys.
- Chronological consistency between consecutive sessions.

Following cross-session validation, the remaining quality
checks and approved preprocessing changes will be completed.

The validated dataset will then support Phase 3:

- Feature selection and feature engineering.
- Defensible 70/30 training-test split.
- Feature encoding and normalization.
- Prevention of data leakage.
- Preparation for regression model development.

The immediate research objective remains the delivery of
the professors' assigned driving energy prediction results.

Full vehicle activity reconstruction, charging prediction
and EV routing optimization remain part of the subsequent
research extension.