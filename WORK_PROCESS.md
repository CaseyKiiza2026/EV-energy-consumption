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

### 12.5 — Cross-Session Validation

Following the individual session investigations, cross-session
validation was performed to assess the integrity of the remaining
1,371 driving sessions.

The investigation focused on duplicate journeys, overlapping
journeys and potential journey fragmentation.

#### 12.5.1 — Duplicate Sessions

Potential duplicate journeys were identified using the following
combination of attributes:

- Vehicle identifier.
- Journey departure timestamp.
- Journey arrival timestamp.

**Result:** No duplicate journeys were identified under this
definition.

**Decision:** Retain all sessions.

#### 12.5.2 — Overlapping Sessions

Sessions were grouped by vehicle and sorted chronologically.

Each journey's departure timestamp was compared against the
latest arrival timestamp of preceding journeys belonging to
the same vehicle.

An overlap would occur if a journey began before a previously
recorded journey had ended.

**Result:** No overlapping journeys were identified.

Datetime columns were explicitly converted to datetime objects
to ensure reliable chronological comparisons.

**Decision:** Retain all sessions.

#### 12.5.3 — Potential Journey Fragmentation

The original researchers' methodology separates driving
recordings when the timestamp gap in the speed-containing
source data exceeds 60 seconds.

However, recording-based segmentation does not necessarily
establish the boundaries of every physical journey.

The elapsed time between consecutive estimated journeys
belonging to the same vehicle was investigated.

| Statistic | Time Between Journeys |
|---|---:|
| Consecutive journey comparisons | 1,369 |
| Minimum | 74 seconds |
| 25th percentile | 59.07 minutes |
| Median | 3.12 hours |
| 75th percentile | 10.02 hours |

The observed separation between journeys was consistent
with the original recording segmentation methodology.

However, these results do not establish whether recording
interruptions divided any physical journeys.

No sufficient evidence was identified to justify merging
or redefining the existing sessions.

**Decision:**

- Preserve the original session classification.
- Retain the established journey boundaries.
- Do not merge or split sessions without supporting evidence.
- Defer detailed chronological activity reconstruction to
  the extended research project.

**Additional exclusions:** 0.

**Remaining provisional dataset:** 1,371 sessions.

### 12.6 — Final Quality Checks

Following the missing data and cross-session investigations,
the remaining measurements were assessed for physical
plausibility and unusual observations.

The objective was to distinguish potentially unreliable
measurements from valid but uncommon vehicle behaviour.

#### 12.6.1 — Energy Consumption Validation

The distributions of total discharge energy, regenerative
energy, net energy consumption and energy consumption per
kilometre were investigated.

| Measurement | Minimum | Median | Maximum |
|---|---:|---:|---:|
| Discharge energy (kWh) | 0.012 | 1.658 | 55.362 |
| Regenerative energy (kWh) | 0.000 | 0.562 | 14.097 |
| Net energy (kWh) | -0.004 | 1.070 | 48.084 |
| Energy per kilometre (Wh/km) | -9.368 | 188.588 | 20,000 |

Ten sessions were identified for further investigation:

- Nine exceeded 1,000 Wh/km.
- One contained negative net energy consumption.

The 1,000 Wh/km threshold was used as an exploratory
investigation criterion rather than an automatic
exclusion threshold.

##### Extremely High Energy Consumption per Kilometre

The nine sessions with high energy consumption per kilometre
covered distances between approximately 1 and 50 metres.

The corresponding GPS distances, odometer distances and
positive speed observations were investigated.

GPS and odometer measurements broadly supported the
presence of genuine short-distance vehicle movement.

For example:

| Odometer Distance | GPS Distance |
|---|---:|
| 50 m | 51.37 m |
| 42 m | 42.41 m |
| 11 m | 11.10 m |
| 18 m | 17.80 m |
| 14 m | 14.20 m |

The most extreme observation contained:

- Distance: 1 metre.
- Journey duration: 107 seconds.
- Net energy consumption: 0.020 kWh.
- Energy consumption per kilometre: approximately 20,000 Wh/km.

The unusually high ratio resulted from dividing a small
energy consumption value by an extremely short distance.

Stationary auxiliary energy consumption and short vehicle
repositioning movements may contribute to these observations.

The exact activity responsible for each observation was
not independently established.

**Decision:**

- Retain all nine sessions.
- Preserve their original energy measurements.
- Avoid removing observations solely because their energy
  consumption per kilometre is unusually high.

##### Negative Net Energy Consumption

Session: BEV2_2024-10-06_drive3

| Measurement | Result |
|---|---:|
| Discharge energy | 0.154 kWh |
| Regenerative energy | 0.158 kWh |
| Net energy consumption | -0.004 kWh |
| Distance | 0.427 km |

The existing energy boundary validation report identified
insufficient regenerative counter boundary observations.

The negative net energy value may therefore be associated
with energy boundary uncertainty.

Genuine net regenerative energy recovery also remains
a possible explanation.

The investigation could not establish the exact cause.

**Decision:**

- Retain the session.
- Preserve the original negative energy target.
- Add a negative net energy validation flag.
- Do not artificially replace the target with zero.

**Additional exclusions:** 0.

#### 12.6.2 — Distance and Duration Validation

Average journey speed was calculated from the aggregated
distance and journey duration.

Average speed was used exclusively for validation and
was not introduced as a prediction feature.

| Measurement | Minimum | Median | Maximum |
|---|---:|---:|---:|
| Distance (km) | 0.001 | 5.373 | 279.666 |
| Journey duration (min) | 0.317 | 15.500 | 182.667 |
| Average speed (km/h) | 0.034 | 24.399 | 110.950 |

The investigation identified:

- No zero or negative distances.
- No zero or negative journey durations.
- No obviously physically unreasonable average speeds.

Extremely short movements had already been investigated
during energy consumption validation.

**Decision:**

- Retain all sessions.
- Repeat distance-related validation following the
  implementation of journey-level distance calculations.
- Recalculate dependent energy consumption measurements
  using the updated distance methodology.

**Additional exclusions:** 0.

#### 12.6.3 — Vehicle Conditions Validation

The distributions of initial SOC, final SOC, SOC reduction,
initial battery temperature and ambient temperature were
investigated.

| Measurement | Minimum | Maximum |
|---|---:|---:|
| Initial SOC (%) | 16.8 | 100.0 |
| Final SOC (%) | 6.8 | 99.8 |
| SOC reduction (percentage points) | 0.0 | 82.8 |
| Initial battery temperature (°C) | 2.0 | 60.75 |
| Initial ambient temperature (°C) | -8.5 | 39.5 |

All available SOC measurements remained within the
physically valid range of 0–100%.

Two extreme observations were investigated further.

##### Maximum SOC Reduction

Session: BEV1_2024-08-10_drive4

| Measurement | Result |
|---|---:|
| Distance | 279.666 km |
| Net energy consumed | 48.084 kWh |
| Initial SOC | 98.9% |
| Final SOC | 16.1% |
| SOC reduction | 82.8 percentage points |

The substantial SOC reduction was consistent with the
long recorded journey and high energy consumption.

**Decision:** Retain the session.

##### Maximum Initial Battery Temperature

Session: BEV2_2024-05-19_drive6

The recorded initial maximum battery pack temperature
was 60.75°C.

To determine whether this was an isolated abnormal
measurement, the battery temperature observations
throughout the journey were investigated.

| Statistic | Battery Temperature |
|---|---:|
| Valid observations | 861 |
| Minimum | 44.25°C |
| Mean | 53.14°C |
| Median | 53.25°C |
| Maximum | 60.75°C |

The elevated temperature was sustained across the available
journey observations rather than appearing as a single
isolated measurement.

Although the exact cause and absolute sensor accuracy
could not be independently established, insufficient
evidence existed to justify exclusion.

**Decision:**

- Retain the session.
- Preserve the original temperature measurements.
- Avoid arbitrary clipping or replacement of extreme values.
- Repeat SOC validation after initial condition recovery.

**Additional exclusions:** 0.

**Remaining provisional dataset:** 1,371 sessions.

### 12.7 — Pipeline Integration and Dataset Finalization

Following the completion of the dataset investigations,
the approved preprocessing and validation methodologies
were integrated into the reusable Python modules.

The objective was to reproduce the investigated results
automatically without relying on manual notebook corrections.

All original recordings and provisional processed files
were preserved.

#### 12.7.1 — Intermediate Charging Detection

A reusable validation function was implemented in
`src/validation.py`:

`validate_intermediate_charging(journey)`

The original investigation was converted into a vectorized
implementation using Pandas operations.

The methodology uses:

- Timestamp differences to identify recording gaps.
- Forward filling and shifting to identify preceding
  valid sensor observations.
- Backward filling to identify subsequent valid observations.
- Differences between surrounding sensor measurements.

A gap is flagged when the following conditions occur together:

- Total charged energy increases.
- Regenerative energy remains unchanged.
- State of charge increases.
- Odometer distance remains unchanged.

This combination provides evidence of intermediate external
charging within an estimated driving journey.

The function was verified against the 43 previously
investigated sessions containing journey-level timestamp gaps.

| Result | Expected | Actual |
|---|---:|---:|
| No intermediate charging detected | 34 | 34 |
| Intermediate charging detected | 9 | 9 |

The detected session IDs were also compared against
the original exclusion list and matched exactly.

The function was subsequently integrated into
`process_session()`.

Sessions satisfying the approved criteria are assigned
the status `intermediate_charging` and excluded from
the initial driving energy prediction dataset.

The original charging-line validation function remains
available as an independent validation check.

**Limitation:** The implemented rule detects the specific
charging pattern established during investigation. It
does not guarantee detection of every possible charging
event.

#### 12.7.2 — GPS Boundary Recovery

A reusable preprocessing function was implemented:

`recover_gps_boundaries(journey, raw_journey)`

The function identifies unresolved missing departure and
arrival coordinates following the existing GPS preprocessing.

The nearest valid original GPS coordinate pair within
the journey is used when it occurs within three seconds
of the relevant journey boundary.

Original observations are preserved separately so that
recovery is based on recorded rather than interpolated
coordinates.

The function produces:

- Recovered departure and arrival coordinate features.
- Boundary recovery flags.
- Temporal differences between the original boundary
  and the recovered coordinates.

Verification reproduced the original investigation:

| Boundary | Expected | Actual |
|---|---:|---:|
| Departure | 78 | 78 |
| Arrival | 3 | 3 |

Recovered coordinates update the aggregated session
features without modifying the original GPS trajectory.

Unresolved interior GPS observations remain unchanged.

**Limitation:** Spatial displacement could not be verified
for 57 of the 81 recovered boundary observations.

Recovered locations remain historical approximations.

#### 12.7.3 — Journey-Level Distance Calculations

The original preprocessing methodology calculated both
GPS and odometer distances over the full recorded session.

However, net energy consumption and journey duration were
calculated within the estimated journey boundaries.

This created a potential inconsistency between the
measurement intervals used for energy, distance and duration.

Before changing the methodology, session-level and journey-level
odometer distances were compared across all 1,371 retained
sessions.

The objective was to establish whether restricting the
calculation to the journey window would introduce significant
distance underestimation.

##### Odometer Boundary Coverage

| Boundary | Missing Measurements |
|---|---:|
| Departure | 79 |
| Arrival | 4 |
| Total | 83 |

Despite these missing boundary observations, all 1,371
journeys contained sufficient valid odometer readings
to calculate a journey-level distance.

##### Distance Comparison

| Measurement | Result |
|---|---:|
| Sessions investigated | 1,371 |
| Unavailable journey distances | 0 |
| Mean distance reduction | 0.063 m |
| Median distance reduction | 0 m |
| 95th percentile reduction | 1 m |
| 99th percentile reduction | 1 m |
| Maximum distance reduction | 2 m |
| Mean percentage reduction | 0.0123% |
| Maximum percentage reduction | 4.17% |

The investigation established that restricting the
odometer calculation to the estimated journey introduced
minimal absolute differences relative to the original
full-session methodology.

The maximum relative discrepancy remains relevant for
extremely short journeys, although the maximum absolute
difference was only two metres.

**Decision:**

- Calculate odometer distance within the journey window.
- Calculate GPS distance within the journey window.
- Retain odometer distance as the primary distance measurement.
- Do not introduce additional odometer imputation.
- Recalculate energy consumption per kilometre.
- Recalculate GPS and odometer distance discrepancies.
- Retain all sessions.

Both distance calculation functions were updated to receive
the extracted journey rather than the full recorded session.

GPS and odometer calculations now use the same intended
journey interval, although their actual sensor coverage
within that interval may still differ.

This change improves alignment with the energy target
and journey duration while preventing missing coordinates
outside the journey from invalidating GPS distance.

#### 12.7.4 — Initial Condition Recovery

A reusable preprocessing function was implemented:

`recover_initial_conditions(session, journey)`

The function implements the empirically justified
three-second recovery methodology established in
Task 12.4.5.

The recovery priority is:

1. Preserve an available original departure measurement.
2. Search for the nearest valid measurement within three
   seconds before departure.
3. If unavailable, search within three seconds after departure.
4. Leave the measurement missing if no suitable observation
   exists within the approved window.

The function records:

- Recovered measurement values.
- Recovery flags.
- Signed temporal differences from departure.

Negative recovery times indicate measurements obtained
before departure, while positive recovery times indicate
historical post-departure approximations.

Verification reproduced the original recovery counts.

| Feature | Expected | Actual |
|---|---:|---:|
| Initial SOC | 3 | 3 |
| Initial battery temperature | 73 | 73 |
| Initial ambient temperature | 70 | 70 |
| Total | 146 | 146 |

| Recovery Direction | Measurements |
|---|---:|
| Before departure | 1 |
| After departure | 145 |

The function was integrated into `process_session()`.

Recovered conditions update the aggregated features.

SOC reduction is subsequently recalculated using the
recovered initial SOC and the original final SOC.

The original raw measurements remain unchanged.

**Limitation:** Post-departure recovery introduces historical
approximations of pre-departure conditions.

The recovery methodology was supported by the observed
stability of SOC and temperature measurements during
the first three seconds of driving.

However, the observed stability statistics are not
guaranteed error bounds for individual recovered values.

#### 12.7.5 — Remaining Validation Flags

The approved validation decisions were consolidated into
the preprocessing pipeline and validation report.

A negative net energy flag was introduced to identify
sessions whose regenerative energy exceeds their recorded
discharge energy.

The original negative energy target was preserved.

Existing validation information was retained, including:

- Timestamp integrity.
- Energy counter integrity.
- Energy boundary uncertainty.
- Charging-line observations.
- Intermediate charging detection.
- GPS coverage.
- Odometer integrity.
- Distance discrepancies.
- Vehicle condition validity.
- GPS boundary recovery.
- Initial condition recovery.

No additional arbitrary exclusion criteria were introduced.

#### 12.7.6 — Complete Pipeline Execution

The updated preprocessing and validation modules were
reloaded and executed across all 1,396 original driving files.

The original provisional dataset and investigation
results were retained for comparison.

##### Processing Outcomes

| Processing Status | Expected | Actual |
|---|---:|---:|
| Provisionally retained | 1,371 | 1,371 |
| No observed movement | 10 | 10 |
| Intermediate charging | 9 | 9 |
| Invalid energy counter | 6 | 6 |
| Unexpected processing errors | 0 | 0 |
| Total | 1,396 | 1,396 |

The updated pipeline produced:

- Session-level dataset: 1,371 rows and 25 columns.
- Validation report: 1,396 rows and 75 columns.

The validation report expanded from 62 to 75 columns
following the integration of additional validation and
recovery information.

##### Recovery Verification

Initial recovery counts across the complete validation
report were slightly higher than expected.

This occurred because some recovery operations were
performed before subsequent energy counter validation
and exclusion.

Recovery counts were therefore verified using only the
retained sessions.

| Measurement | Expected | Actual |
|---|---:|---:|
| Departure GPS locations | 78 | 78 |
| Arrival GPS locations | 3 | 3 |
| Initial SOC measurements | 3 | 3 |
| Initial battery temperatures | 73 | 73 |
| Initial ambient temperatures | 70 | 70 |
| Total recovery events | 227 | 227 |

The results matched the original investigations.

The 227 recovery events consist of 81 GPS coordinate
pairs and 146 individual initial condition measurements.

##### Missing Value Verification

Following pipeline integration, the updated dataset
contained no missing candidate prediction features.

| Measurement | Missing Values |
|---|---:|
| Candidate prediction features | 0 |
| Net energy consumption target | 0 |
| Odometer distance | 0 |
| Journey duration | 0 |
| GPS distance | 100 |
| GPS and odometer distance discrepancy | 100 |

The remaining missing GPS distances were expected.

GPS boundary recovery updates the aggregated location
features without modifying the original GPS trajectory.

Therefore, the recovery of departure and arrival locations
does not automatically produce complete GPS trajectories.

These missing supporting validation measurements were
retained rather than artificially imputed.

##### Energy Target Verification

The updated and original net energy consumption targets
were aligned using their unique session IDs.

Numerical comparisons confirmed that the approved
preprocessing changes did not alter the original energy
targets of the retained sessions.

Floating-point tolerance was used to avoid treating
minor numerical representation differences as errors.

##### Comprehensive Final Verification

A consolidated verification procedure was implemented
to assess the updated dataset against the approved
investigation results.

The verification consisted of 24 checks:

1. Correct dataset dimensions.
2. All original sessions accounted for.
3. Correct exclusion counts.
4. Correct retained session IDs.
5. Correct recovery counts.
6. No unexpected missing values.
7. Expected missing GPS distances.
8. Unchanged energy targets.
9. Correct net energy calculation.
10. Correct journey-level distances.
11. Positive distances.
12. Positive journey durations.
13. Average speeds consistent with previous results.
14. Correct energy consumption per kilometre.
15. Valid initial SOC.
16. Valid final SOC.
17. Correct SOC reduction calculation.
18. No negative SOC reductions.
19. Expected negative energy session.
20. Correct negative energy flag.
21. Valid GPS coordinate ranges.
22. Unique session IDs.
23. No duplicate journeys.
24. No overlapping journeys.

The checks were implemented as Boolean expressions and
converted into readable PASS and FAIL results.

This approach provided regression testing for the
preprocessing pipeline and established whether the
integrated changes reproduced the approved results.

| Verification Result | Count |
|---|---:|
| Total checks | 24 |
| Passed | 24 |
| Failed | 0 |

The average-speed verification used 111 km/h as a
regression threshold based on the previously observed
maximum of approximately 110.95 km/h.

This was not introduced as a universal vehicle speed
limit or an additional exclusion criterion.

##### Final Descriptive Statistics

| Measurement | Mean | Median | Maximum |
|---|---:|---:|---:|
| Distance (km) | 19.654 | 5.372 | 279.666 |
| Journey duration (min) | 23.755 | 15.500 | 182.667 |
| Energy per kilometre (Wh/km) | 233.836 | 188.588 | 20,000 |

The maximum calculated average journey speed remained
approximately 110.95 km/h.

The updated descriptive statistics remained consistent
with the previous investigations.

Passing all verification checks establishes implementation
consistency with the approved methodology.

It does not independently guarantee perfect sensor
accuracy or future predictive performance.

#### 12.7.7 — Final Dataset Export

Following successful verification, the validated dataset
and supporting reports were exported.

An assertion was used to prevent export if any of the
24 verification checks failed.

The following files were generated:

    data/processed/
    ├── driving_sessions_provisional.csv
    ├── validation_report.csv
    ├── driving_sessions_validated.csv
    ├── validation_report_final.csv
    └── final_verification.csv

| File | Purpose |
|---|---|
| driving_sessions_provisional.csv | Original automated dataset before final corrections |
| validation_report.csv | Original validation report |
| driving_sessions_validated.csv | Validated dataset for machine learning |
| validation_report_final.csv | Complete processing, exclusion and recovery information |
| final_verification.csv | Results of the 24 final verification checks |

The original provisional files and raw recordings were
not overwritten.

The retained sessions preserve the processing status
`provisional` in the validation report. Final dataset
acceptance was established separately through the
successful verification and export procedure.

## Phase 2 — Final Results

Phase 2 of the professor-aligned research roadmap has
been completed.

All 1,396 original driving sessions were processed,
investigated and accounted for.

| Metric | Final Result |
|---|---:|
| Original driving sessions | 1,396 |
| Validated driving sessions | 1,371 |
| Excluded sessions | 25 |
| Dataset retention | 98.21% |
| Dataset columns | 25 |
| Validation report columns | 75 |
| GPS boundary recovery events | 81 |
| Initial condition recoveries | 146 |
| Total recovery events | 227 |
| Missing candidate prediction features | 0 |
| Missing energy targets | 0 |
| Unexpected processing errors | 0 |
| Final verification checks passed | 24/24 |

### Final Exclusion Summary

| Exclusion Reason | Sessions |
|---|---:|
| No reliable observed movement | 10 |
| Insufficient regenerative energy counter readings | 6 |
| Evidence of intermediate external charging | 9 |
| Total | 25 |

All excluded recordings remain available for future
investigation and research extensions.

## Methodologies Preserved for the Initial Model

The following methodological decisions remain in effect:

- Journey boundaries are defined using the first and last
  positive vehicle speed observations.
- Stationary observations within the journey are retained.
- Net energy consumption is calculated from total discharge
  minus regenerative energy.
- Odometer distance is the primary distance measurement.
- GPS distance is a supporting validation measurement.
- Distance calculations use the estimated journey window.
- Missing GPS boundary locations are approximated using
  recorded observations within three seconds.
- Missing initial conditions are recovered using the
  empirically investigated three-second window.
- Pre-departure measurements take priority over
  post-departure approximations.
- Valid extreme observations are retained unless evidence
  supports their exclusion.
- Original negative energy measurements are preserved.
- Original session classifications are maintained.
- Raw recordings remain unchanged.

## Remaining Research Limitations

The following limitations are accepted for the initial
machine learning research:

| Limitation | Handling |
|---|---|
| Energy counter boundary uncertainty | Retain and document |
| Unavailable GPS distances in 100 sessions | Retain as missing supporting measurements |
| Unverified spatial displacement during GPS recovery | Preserve recovery provenance |
| Post-departure initial condition approximations | Document and assess their potential influence |
| Potential undetected intermediate charging | Acknowledge detection-rule limitations |
| Potential physical journey fragmentation | Preserve source session classification |
| Extremely short journeys | Retain and evaluate prediction errors |
| Negative net energy observation | Preserve target and validation flag |
| Elevated battery temperature | Retain original measurements |
| Only two represented vehicles | Restrict model generalization claims |
| Observed distance and duration | Treat as historical proxies for planned inputs |
| Limited route and environmental information | Investigate during future research |

The dataset-level quality investigations were performed
before establishing the training and test partitions.

Subsequent data-dependent feature selection, normalization,
encoding and model optimization must therefore be performed
using training data only.

The held-out test set must not be used for model selection
or hyperparameter tuning.

## Deferred Research Extensions

The following investigations are not prerequisites
for the initial machine learning results:

- Chronological reconstruction of vehicle activities.
- Integration of driving, parking and charging recordings.
- Reconstruction of the nine intermediate charging sessions.
- Detailed physical journey fragmentation analysis.
- Improved charging event detection.
- Parking energy consumption prediction.
- Charging duration and energy replenishment prediction.
- Additional route and environmental feature integration.
- Electric vehicle routing and optimization.

These investigations will build upon the completed
preprocessing pipeline rather than require the initial
research to be restarted.

## Current Research Status — December 8, 2026

| Phase | Objective | Status |
|---|---|---|
| Phase 1 | Manual preprocessing methodology | Complete |
| Phase 2 | Automated preprocessing and validation | Complete |
| Phase 3 | Feature selection and dataset preparation | Next |
| Phase 4 | Regression model development | Pending |
| Phase 5 | Model evaluation and research presentation | Pending |

### Next Phase — Feature Selection and Dataset Preparation

The validated dataset will now be used to establish
the final machine learning inputs and prediction target.

The next phase will focus on:

- Reviewing candidate prediction features.
- Establishing feature definitions and availability.
- Investigating feature relevance and redundancy.
- Preventing target leakage.
- Designing a defensible 70/30 training-test split.
- Performing justified feature engineering.
- Encoding categorical variables.
- Applying appropriate feature normalization.
- Fitting data-dependent transformations on training
  observations only.
- Preparing reproducible model-ready datasets.

The initial regression models will include:

- Mean prediction baseline.
- Multiple linear regression.
- Random forest.
- Gradient boosting.
- XGBoost.

Model performance will subsequently be evaluated using
MAE, RMSE and R² on held-out observations.

The immediate research objective remains predicting net
battery energy consumption before a planned driving journey.

Full vehicle activity reconstruction and EV routing
optimization remain part of the subsequent research extension.

## 13. Phase 3 — Exploratory Data Analysis, Feature Selection and Data Preparation

### 13.1 Objective

The objective of Phase 3 was to transform the validated driving-session dataset into a machine-learning-ready dataset for predicting net electric vehicle energy consumption.

This phase focused on:

- Understanding dataset structure and distributions.
- Identifying physically relevant predictors.
- Preventing target leakage and train-test leakage.
- Engineering additional predictive features.
- Establishing a reproducible training, validation and testing methodology.
- Defining model-specific preprocessing configurations.

All analysis was conducted in `notebooks/exploratory_data_analysis.ipynb`, using `data/processed/driving_sessions_validated.csv`.

### 13.2 Structural Exploratory Data Analysis

The validated dataset was examined to establish its dimensions, data types, completeness and feature cardinality.

| Property | Result |
|---|---:|
| Total driving journeys | 1,371 |
| Original columns | 25 |
| Floating-point columns | 18 |
| Integer columns | 3 |
| String columns | 4 |
| Unique session identifiers | 1,371 |
| Unique vehicles | 2 |

Missing values were restricted to the two supporting GPS validation variables:

- `gps_distance_km`: 100 missing values.
- `distance_difference_pct`: 100 missing values.

Neither variable was selected as a predictor. Consequently, no additional imputation or observation removal was required.

### 13.3 Dataset Distribution Analysis

#### 13.3.1 Vehicle Representation

| Vehicle | Journeys | Percentage |
|---|---:|---:|
| BEV1 | 379 | 27.64% |
| BEV2 | 992 | 72.36% |
| Total | 1,371 | 100% |

BEV2 accounts for approximately 2.6 times as many observations as BEV1.

This imbalance was considered when establishing the train-test splitting methodology. Vehicle stratification was selected to preserve approximately the same vehicle proportions across training and testing datasets.

No oversampling, undersampling or synthetic observations were introduced.

#### 13.3.2 Temporal Distribution

The dataset covers driving journeys recorded between May 16, 2024, and May 27, 2025.

| Temporal property | Coverage |
|---|---|
| Months | 12 of 12 |
| Days of the week | 7 of 7 |
| Hours of the day | 23 of 24 |
| Missing departure hour | 02:00 |
| Months without BEV1 observations | March, April and June |

Vehicle representation varied across months and hours, demonstrating uneven temporal coverage.

Month, day of the week and departure hour were retained as candidate predictors because they may indirectly represent seasonal conditions, traffic patterns and variations in vehicle usage.

#### 13.3.3 Geographical Distribution

The geographical distribution of journeys was examined using scatter plots of departure and arrival coordinates.

The visualization demonstrated substantial concentration around several geographical locations, together with less frequent journeys extending beyond these areas.

Geographical coordinates were retained as potential proxies for location-dependent influences on energy consumption, including terrain, road characteristics and traffic conditions.

However, geographical coordinates do not directly provide information about road elevation, traffic conditions or the exact route traveled.

#### 13.3.4 Repeated Origin-Destination Analysis

An investigation was conducted to determine whether journeys shared approximately similar departure and arrival locations.

The four geographical coordinates were rounded to different decimal precisions for analytical purposes.

| Decimal precision | Unique origin-destination pairs | Repeated groups | Journeys in repeated groups | Largest group |
|---:|---:|---:|---:|---:|
| 6 | 1,371 | 0 | 0 | 1 |
| 4 | 1,134 | 104 | 341 | 12 |
| 3 | 785 | 132 | 718 | 53 |

At three decimal places, approximately 52.37% of journeys belonged to repeated origin-destination groups.

However, coordinate rounding introduces arbitrary geographical boundaries. Nearby locations may fall into different groups, while journeys with similar endpoints may follow different roads.

Consequently, geographical grouping was not adopted as the final splitting methodology.

The original geographical coordinates were preserved without rounding or modification for model training.

### 13.4 Feature Eligibility and Target Leakage Prevention

Predictors were selected according to their physical relevance, potential availability before departure, reliability and relationship with the prediction objective.

The target variable is:

`net_energy_kwh`

This represents the net energy consumed during a driving journey:

**Net energy consumption = Journey discharge energy − Journey regenerated energy**

Variables containing post-journey information or direct components of the target were excluded from the predictor set.

| Excluded variable | Reason |
|---|---|
| `session_id` | Unique identifier |
| `journey_start` | Timestamp metadata; temporal components already extracted |
| `journey_end` | Unavailable before journey completion |
| `session_duration_min` | Recording-session duration rather than planned journey duration |
| `journey_discharge_kwh` | Direct component of the target |
| `journey_regen_kwh` | Direct component of the target |
| `energy_per_km` | Calculated using the target |
| `final_soc` | Unavailable before departure |
| `soc_drop` | Requires post-journey SOC |
| `gps_distance_km` | Supporting validation measurement |
| `distance_difference_pct` | Supporting validation measurement |

Excluded variables were preserved in the original validated dataset for traceability and subsequent research requirements.

### 13.5 Feature Engineering

#### 13.5.1 Average Journey Speed

Average journey speed was introduced as an additional physically meaningful predictor.

**Average speed (km/h) = [Distance (km) / Journey duration (minutes)] × 60**

Although average speed does not introduce independent information beyond distance and duration, it provides an explicit representation of their relationship.

Vehicle speed influences energy consumption through aerodynamic resistance and other driving-related effects. Providing this relationship explicitly may reduce the complexity required for a model to learn it independently.

Distance, duration and average speed were therefore retained together.

The transformation was performed before dataset splitting because it is a deterministic, observation-level calculation that does not depend on information from other observations.

The engineered feature was named:

`average_speed_kmh`

#### 13.5.2 Prediction-Time Availability

The historical dataset contains observed journey distance and duration rather than planned distance and estimated journey duration.

These measurements are treated as proxies for information that could be obtained from route-planning and navigation systems before departure.

In a practical deployment:

- Planned journey distance would replace observed distance.
- Estimated journey duration would replace observed duration.
- Estimated average speed would be calculated from these planned inputs.
- Planned destination coordinates would replace observed arrival coordinates.

The current evaluation therefore represents prediction using observed journey characteristics as proxies. It does not independently establish performance when using potentially inaccurate pre-departure estimates.

Initial conditions recovered shortly after departure during Phase 2 also represent approximate departure measurements rather than guaranteed pre-departure readings.

### 13.6 Train-Test Splitting Methodology

A reproducible stratified random train-test split was implemented.

| Parameter | Configuration |
|---|---|
| Training proportion | 70% |
| Testing proportion | 30% |
| Stratification variable | `vehicle_id` |
| Random seed | 42 |
| Training observations | 959 |
| Testing observations | 412 |

#### 13.6.1 Justification

Random, chronological and geographical grouping approaches were considered.

A stratified random split was selected because:

- The dataset contains a relatively limited number of observations.
- Vehicle representation is unequal.
- Temporal coverage varies substantially between vehicles.
- Random sampling allows both partitions to contain a mixture of journey characteristics.
- Stratification preserves the original vehicle representation.

A chronological split could introduce substantial differences in seasonal and vehicle coverage between partitions.

Geographical grouping was not selected because origin-destination similarity does not reliably establish identical driving routes.

The selected methodology evaluates generalization to held-out journeys drawn from the observed vehicle population and dataset distribution.

It does not exclusively evaluate generalization to unfamiliar routes, unseen vehicles or future chronological periods.

#### 13.6.2 Split Verification

| Vehicle | Original | Training | Testing |
|---|---:|---:|---:|
| BEV1 | 27.6441% | 27.6330% | 27.6699% |
| BEV2 | 72.3559% | 72.3670% | 72.3301% |

The following conditions were verified:

- Training dataset contains 959 observations.
- Testing dataset contains 412 observations.
- Both datasets contain 14 candidate predictors.
- No candidate predictor values are missing.
- No overlapping observation indices exist.
- No shared session identifiers exist across training and testing datasets.

#### 13.6.3 Cross-Validation

Five-fold cross-validation was established exclusively within the training dataset.

The folds were stratified by vehicle ID rather than the continuous energy consumption target.

| Parameter | Configuration |
|---|---|
| Cross-validation method | Stratified five-fold |
| Available observations | 959 |
| Shuffle | True |
| Random seed | 42 |
| Stratification variable | Vehicle ID |
| Validation observations per fold | Approximately 192 |
| Training observations per fold | Approximately 767–768 |

Each training observation is assigned to one validation fold and participates in training during the remaining four rounds.

This approach allows model selection and hyperparameter optimization without sacrificing a separate permanent validation dataset.

The 412 testing observations are excluded from cross-validation and reserved for final model evaluation.

### 13.7 Training-Set Exploratory Data Analysis

Following the train-test split, all feature-target analysis was restricted to the 959 training observations.

#### 13.7.1 Descriptive Statistics

| Feature | Mean | Median | Standard deviation | Maximum |
|---|---:|---:|---:|---:|
| Distance (km) | 20.161 | 5.668 | 30.464 | 279.666 |
| Journey duration (min) | 23.919 | 15.850 | 23.790 | 182.667 |
| Average speed (km/h) | 35.269 | 25.140 | 23.809 | 110.950 |
| Initial SOC (%) | 74.911 | 78.800 | 17.307 | 100.000 |
| Battery temperature (°C) | 22.699 | 22.250 | 9.074 | 59.750 |
| Ambient temperature (°C) | 14.912 | 15.000 | 8.173 | 39.500 |
| Net energy consumption (kWh) | 3.570 | 1.109 | 5.352 | 48.084 |

Distance, journey duration and net energy consumption exhibited positively skewed distributions, reflecting a greater concentration of shorter journeys and fewer long-distance journeys.

The original distributions were preserved.

No additional outlier removal, clipping or logarithmic transformations were performed because the validity of unusual observations had already been addressed during Phase 2.

#### 13.7.2 Feature-Target Correlation

Pearson correlation coefficients were calculated between numerical predictors and net energy consumption.

| Feature | Pearson correlation |
|---|---:|
| `distance_km` | 0.989941 |
| `journey_duration_min` | 0.899953 |
| `average_speed_kmh` | 0.784911 |
| `initial_battery_temp` | 0.127458 |
| `initial_soc` | 0.074570 |
| `month` | 0.063722 |
| `end_lon` | 0.042676 |
| `initial_ambient_temp` | 0.040062 |
| `day_of_week` | 0.027309 |
| `end_lat` | -0.025955 |
| `start_lon` | -0.051247 |
| `hour` | -0.054256 |
| `start_lat` | -0.074731 |

Distance exhibited the strongest linear relationship with net energy consumption, followed by journey duration and average speed.

The exceptionally strong correlation between distance and energy consumption supported retaining multiple linear regression as a benchmark model.

Features with weaker individual correlations were not automatically excluded because Pearson correlation measures linear association and does not capture all nonlinear relationships or feature interactions.

#### 13.7.3 Feature Redundancy and Multicollinearity

The following relatively strong predictor correlations were identified:

| Feature pair | Correlation |
|---|---:|
| Distance and journey duration | 0.92 |
| Distance and average speed | 0.80 |
| Start and end longitude | 0.80 |
| Battery and ambient temperature | 0.77 |
| Start and end latitude | 0.75 |
| Journey duration and average speed | 0.65 |

These relationships indicate redundancy among several predictors.

Multicollinearity may affect the stability and interpretation of linear regression coefficients. Tree-based models are generally less sensitive to this issue in predictive performance, although correlated predictors can complicate feature importance interpretation.

All predictors were retained because each had a defensible physical or contextual justification.

#### 13.7.4 Feature-Target Visualization

Scatter plots were generated for all numerical predictors against net energy consumption.

A box plot was generated to examine energy consumption distributions across the two vehicles.

The visualizations supported the strong positive associations between journey characteristics and net energy consumption.

Other predictors exhibited weaker marginal relationships and greater variability. Their independent or combined predictive contributions will be assessed through subsequent model evaluation rather than inferred solely from exploratory visualization.

### 13.8 Final Feature Selection

A total of 14 predictors were selected for model development.

| Category | Feature | Justification |
|---|---|---|
| Vehicle | `vehicle_id` | Differences between the two vehicles |
| Temporal | `month` | Seasonal patterns |
| Temporal | `day_of_week` | Potential weekly traffic and usage patterns |
| Temporal | `hour` | Potential time-dependent driving conditions |
| Geographical | `start_lat` | Departure location |
| Geographical | `start_lon` | Departure location |
| Geographical | `end_lat` | Destination location |
| Geographical | `end_lon` | Destination location |
| Journey | `distance_km` | Distance-dependent energy demand |
| Journey | `journey_duration_min` | Time-dependent energy demand |
| Journey | `average_speed_kmh` | Estimated speed-related energy demand |
| Initial conditions | `initial_soc` | Initial battery charge and potential regenerative constraints |
| Initial conditions | `initial_battery_temp` | Battery operating conditions |
| Initial conditions | `initial_ambient_temp` | Environmental and thermal conditions |

**Target:** `net_energy_kwh`

No predictor was eliminated solely on the basis of weak Pearson correlation or correlation with another predictor.

### 13.9 Encoding and Feature Scaling

Model-specific preprocessing configurations were established using Scikit-learn's `ColumnTransformer`.

#### 13.9.1 Categorical Encoding

Vehicle ID was encoded using binary one-hot encoding.

| Vehicle | Encoded value |
|---|---:|
| BEV1 | 0 |
| BEV2 | 1 |

Because the dataset contains only two vehicle categories, a single binary indicator preserves the available vehicle identity information.

The first category, BEV1, was dropped to avoid introducing redundant indicator columns.

#### 13.9.2 Numerical Standardization

Z-score standardization was selected for the multiple linear regression preprocessing configuration.

**Standardized value = (Original value − Training mean) / Training standard deviation**

Standardization places numerical predictors on comparable scales and can improve numerical conditioning.

It is not strictly necessary for ordinary least-squares regression but was retained as part of the linear model preprocessing methodology.

#### 13.9.3 Tree-Based Model Preprocessing

Numerical scaling was not applied to tree-based models because these algorithms partition observations using feature thresholds rather than requiring comparable numerical magnitudes.

Two separate preprocessing configurations were therefore established.

| Transformation | Linear regression | Tree-based models |
|---|---|---|
| Vehicle encoding | Binary one-hot | Binary one-hot |
| Numerical predictors | StandardScaler | Passthrough |
| Target transformation | None | None |
| Resulting predictor count | 14 | 14 |

Tree-based preprocessing applies to Random Forest, Gradient Boosting, XGBoost and LightGBM.

#### 13.9.4 Cross-Validation Leakage Prevention

The preprocessing configurations were deliberately left unfitted during Phase 3.

During model training, preprocessing will be incorporated into model pipelines so that any learned transformation parameters are fitted exclusively on the training observations within each cross-validation fold.

Validation observations will receive transformations fitted on their corresponding training fold.

Following model and hyperparameter selection, the final pipeline will be fitted using all 959 training observations.

The testing dataset will receive transformations fitted exclusively on the training dataset.

This prevents validation or testing statistics from influencing the fitted preprocessing transformations.

### 13.10 Final Dataset Verification and Export

Cross-validation fold assignments were generated and preserved alongside the training dataset.

Each training observation was assigned a validation fold identifier between 1 and 5.

Before exporting, assertions verified:

- Correct training observation count.
- Correct testing observation count.
- No shared session identifiers between partitions.
- Assignment of every training observation to a validation fold.

All export assertions executed successfully.

#### 13.10.1 Exported Files

The following files were saved to `data/processed/`:

| File | Description |
|---|---|
| `energy_train.csv` | Training predictors, target, session identifiers and validation fold assignments |
| `energy_test.csv` | Testing predictors, target and session identifiers |
| `preprocessing_templates.joblib` | Unfitted linear and tree-based preprocessing configurations and predictor definitions |

#### 13.10.2 Exported Dataset Structure

| Property | Training dataset | Testing dataset |
|---|---:|---:|
| Observations | 959 | 412 |
| Predictors | 14 | 14 |
| Target columns | 1 | 1 |
| Session identifier | 1 | 1 |
| Cross-validation fold column | 1 | 0 |
| Total columns | 17 | 16 |

The `session_id` and `cv_fold` columns are retained exclusively for traceability and validation management. Neither is eligible as a model predictor.

Exported numerical features remain in their original units, and vehicle IDs remain unencoded until the preprocessing configurations are fitted during model training.

The original validated dataset was preserved unchanged on disk.

### 13.11 Methodological Limitations

The following limitations were identified and retained for subsequent interpretation of model performance:

1. The dataset contains observations from only two electric vehicles, limiting generalization to unseen vehicles and vehicle configurations.
2. Vehicle representation is unequal, with BEV2 accounting for approximately 72.36% of observations.
3. Random splitting may place geographically similar journeys in both training and testing datasets.
4. Historical journey distance, duration, speed and destination serve as proxies for planned pre-departure information.
5. Recovered initial conditions may approximate rather than exactly represent pre-departure measurements.
6. Geographical coordinates do not directly describe road elevation, terrain or traffic conditions.
7. Average speed does not capture individual acceleration, braking or speed fluctuations.
8. Correlated predictors may complicate coefficient and feature importance interpretation.
9. The dataset contains substantially more short journeys than long-distance journeys.
10. Exploratory feature analysis does not independently establish the predictive contribution of every retained feature.

These limitations define the scope within which subsequent model performance should be interpreted.

### 13.12 Phase 3 Completion Status

**Status: COMPLETE**

| Task | Status |
|---|---|
| Structural EDA | Complete |
| Dataset distribution analysis | Complete |
| Feature eligibility and engineering | Complete |
| Stratified train-test splitting | Complete |
| Cross-validation configuration | Complete |
| Training-set feature analysis | Complete |
| Final feature selection | Complete |
| Encoding and scaling configuration | Complete |
| Dataset verification and export | Complete |

**Final outcome:**

- 1,371 retained driving journeys.
- 14 selected predictors.
- One engineered feature.
- One continuous prediction target.
- 959 training observations.
- 412 held-out testing observations.
- Five reproducible validation folds.
- Two model-specific preprocessing configurations.
- Zero missing predictor values.
- Zero overlapping training and testing session identifiers.
- Zero additional observations removed during Phase 3.

Phase 3 establishes the finalized dataset and preprocessing methodology required for model development.

### 13.13 Next Phase — Model Training and Optimization

Phase 4 will focus on training and optimizing the following models:

1. Mean prediction baseline.
2. Multiple Linear Regression.
3. Random Forest Regressor.
4. Gradient Boosting Regressor.
5. XGBoost Regressor.
6. LightGBM Regressor.

Model selection and hyperparameter optimization will utilize the predefined five-fold cross-validation assignments within the training dataset.

The held-out testing dataset will remain reserved for final evaluation during Phase 5.

## 14. Phase 4 — Model Training and Hyperparameter Optimization

### 14.1 Objective

The objective of Phase 4 was to train, compare and optimize regression models for predicting net electric vehicle energy consumption using the dataset established during Phase 3.

This phase focused on:

- Establishing baseline prediction performance.
- Training linear and nonlinear regression models.
- Evaluating model performance through five-fold cross-validation.
- Optimizing the hyperparameters of nonlinear models.
- Selecting the leading model according to a predefined evaluation metric.
- Training and exporting final fitted model pipelines.

All implementation was conducted in `notebooks/model_training.ipynb`.

The 412 held-out testing observations were not used during model training, hyperparameter optimization or model selection.

### 14.2 Training Configuration

The training dataset and preprocessing configurations exported during Phase 3 were reused without modification.

| Parameter | Configuration |
|---|---|
| Training observations | 959 |
| Reserved testing observations | 412 |
| Input predictors | 14 |
| Prediction target | `net_energy_kwh` |
| Cross-validation folds | 5 |
| Cross-validation stratification | Vehicle ID |
| Random seed | 42 |
| Primary selection metric | MAE |
| Secondary evaluation metrics | RMSE and R² |

The previously generated validation fold assignments were loaded using Scikit-learn's `PredefinedSplit`.

This ensured that every model was evaluated using the same training and validation observations, providing a consistent basis for comparison.

No additional dataset splitting or feature engineering was performed.

### 14.3 Evaluation Metrics

Three regression evaluation metrics were selected to assess complementary aspects of model performance.

#### 14.3.1 Mean Absolute Error (MAE)

MAE measures the average absolute difference between observed and predicted energy consumption.

MAE = (1/n) × Σ|yᵢ − ŷᵢ|

The metric is expressed in kilowatt-hours (kWh), allowing direct interpretation of prediction error.

MAE was selected as the primary model-selection and hyperparameter optimization metric because it represents the average absolute magnitude of prediction errors.

#### 14.3.2 Root Mean Squared Error (RMSE)

RMSE measures prediction error while assigning greater penalties to larger individual errors.

RMSE = √[(1/n) × Σ(yᵢ − ŷᵢ)²]

RMSE is particularly relevant to electric vehicle energy prediction because substantial prediction errors may affect energy planning and battery availability.

However, RMSE penalizes both overprediction and underprediction and does not independently distinguish their operational consequences.

#### 14.3.3 Coefficient of Determination (R²)

R² measures model performance relative to predicting the mean of the observed target values.

R² = 1 − [Σ(yᵢ − ŷᵢ)² / Σ(yᵢ − ȳ)²]

An R² closer to 1 indicates a stronger fit relative to the mean benchmark.

R² was used as a complementary evaluation metric rather than the primary selection criterion.

#### 14.3.4 Cross-Validation Performance Variability

The mean and standard deviation of each evaluation metric were calculated across the five validation folds.

The mean summarizes overall cross-validation performance, while the standard deviation provides an indication of performance consistency across different validation subsets.

### 14.4 Model Preprocessing Pipelines

Each regression model was incorporated into a Scikit-learn pipeline containing the appropriate preprocessing configuration established during Phase 3.

| Preprocessing operation | Linear regression | Tree-based models |
|---|---|---|
| Binary vehicle encoding | Applied | Applied |
| Numerical standardization | Applied | Not applied |
| Target transformation | None | None |
| Number of model inputs | 14 | 14 |

Numerical standardization was applied to multiple linear regression to place numerical predictors on comparable scales.

Tree-based models retained the original numerical scales because their decision-making processes are based on feature thresholds.

Preprocessing transformations were fitted independently within each cross-validation training fold. Corresponding validation observations were transformed using parameters learned exclusively from that training fold.

This prevented validation statistics from influencing fitted preprocessing parameters.

### 14.5 Baseline Model Development

Two benchmark models were established before training the nonlinear regression models.

#### 14.5.1 Mean Prediction Baseline

Scikit-learn's `DummyRegressor` was configured using the mean prediction strategy.

The model predicts the mean net energy consumption calculated from its training observations, regardless of the journey characteristics.

During cross-validation, the mean was recalculated independently within each training fold.

This established a minimum performance benchmark against which feature-based regression models could be compared.

#### 14.5.2 Multiple Linear Regression

Multiple Linear Regression was trained using ordinary least squares.

The model estimates net energy consumption as a weighted linear combination of the 14 predictors.

Although nonlinear models were initially expected to offer advantages in representing complex feature interactions, multiple linear regression was retained as a benchmark to establish whether increased algorithmic complexity was justified.

The strong linear association between distance and energy consumption identified during Phase 3 provided additional justification for retaining this model.

#### 14.5.3 Benchmark Results

| Model | MAE | MAE Std | RMSE | RMSE Std | R² | R² Std |
|---|---:|---:|---:|---:|---:|---:|
| Mean Baseline | 3.6496 | 0.1503 | 5.3227 | 0.5867 | -0.0084 | 0.0119 |
| Multiple Linear Regression | 0.4171 | 0.0310 | 0.7275 | 0.0792 | 0.9806 | 0.0044 |

Multiple Linear Regression reduced MAE by approximately 88.57% relative to the mean prediction baseline.

The model achieved an average cross-validation R² of 0.9806, demonstrating that the selected predictors captured a substantial proportion of the variation in net energy consumption.

The slightly negative R² of the mean baseline occurred because the mean calculated from each training fold did not necessarily equal the mean of its corresponding validation fold.

### 14.6 Nonlinear Model Development

Four nonlinear ensemble regression algorithms were selected.

#### 14.6.1 Random Forest Regressor

Random Forest constructs an ensemble of decision trees using randomized training samples and feature subsets.

Individual tree predictions are averaged to produce the final prediction.

The algorithm was selected because it can represent nonlinear relationships and feature interactions while reducing the variance associated with individual decision trees.

#### 14.6.2 Gradient Boosting Regressor

Gradient Boosting constructs decision trees sequentially, with each successive tree improving the existing ensemble by reducing prediction error.

The algorithm was selected for its ability to model nonlinear relationships and progressively improve prediction performance.

#### 14.6.3 XGBoost Regressor

XGBoost implements optimized gradient boosting with explicit regularization mechanisms.

The algorithm was selected to investigate whether regularized boosting could improve prediction accuracy while controlling model complexity.

The regression objective was configured as `reg:squarederror`.

#### 14.6.4 LightGBM Regressor

LightGBM implements gradient boosting using histogram-based learning and leaf-wise tree growth.

The algorithm was selected as an alternative boosting architecture capable of representing complex feature interactions efficiently.

#### 14.6.5 Initial Model Configuration

The four nonlinear models were initially trained using their library-default predictive hyperparameters, with explicit reproducibility, objective and computational settings where appropriate.

A fixed random seed of 42 was used.

Internal parallelism was restricted to one worker for Random Forest, XGBoost and LightGBM because cross-validation was already configured to execute in parallel.

### 14.7 Initial Cross-Validation Results

All six models were evaluated using identical predefined validation folds.

| Model | MAE | MAE Std | RMSE | RMSE Std | R² | R² Std |
|---|---:|---:|---:|---:|---:|---:|
| Gradient Boosting | 0.3602 | 0.0640 | 1.0125 | 0.4323 | 0.9628 | 0.0242 |
| Random Forest | 0.3718 | 0.0890 | 1.0192 | 0.4656 | 0.9619 | 0.0261 |
| LightGBM | 0.3958 | 0.1045 | 1.0743 | 0.5693 | 0.9563 | 0.0368 |
| Multiple Linear Regression | 0.4171 | 0.0310 | 0.7275 | 0.0792 | 0.9806 | 0.0044 |
| XGBoost | 0.4300 | 0.0892 | 1.3059 | 0.4558 | 0.9388 | 0.0295 |
| Mean Baseline | 3.6496 | 0.1503 | 5.3227 | 0.5867 | -0.0084 | 0.0119 |

Gradient Boosting achieved the lowest initial MAE.

However, Multiple Linear Regression achieved the lowest RMSE, highest R² and lowest variation in MAE across validation folds.

These results demonstrated that increased model complexity did not automatically produce superior performance across every evaluation metric.

### 14.8 Hyperparameter Optimization

#### 14.8.1 Optimization Methodology

Hyperparameter optimization was performed using Scikit-learn's `RandomizedSearchCV`.

Randomized search was selected instead of exhaustive grid search to provide a computationally efficient exploration of relevant hyperparameter configurations.

| Parameter | Configuration |
|---|---|
| Models optimized | 4 |
| Configurations sampled per model | 16 |
| Cross-validation folds | 5 |
| Fits per model | 80 |
| Total optimization fits | 320 |
| Primary optimization metric | MAE |
| Random seed | 42 |
| Automatic refitting | Disabled |

MAE, RMSE and R² were recorded for each evaluated configuration.

The best configuration for each algorithm was selected according to its mean cross-validation MAE.

Automatic refitting was disabled because final model fitting was performed separately after model and hyperparameter selection.

#### 14.8.2 Models Excluded from Optimization

The mean prediction baseline was not optimized because its prediction strategy was fixed.

Multiple Linear Regression was not optimized because ordinary least squares does not contain meaningful model-complexity hyperparameters comparable to those of the ensemble models.

Regularized linear regression alternatives, such as Ridge and Lasso, were not introduced because they were outside the established model comparison scope.

#### 14.8.3 Random Forest Search Space

| Hyperparameter | Candidate values |
|---|---|
| `n_estimators` | 100, 200, 300 |
| `max_depth` | None, 5, 10, 15 |
| `min_samples_leaf` | 1, 2, 4 |
| `max_features` | 0.7, 1.0 |

The search focused on controlling tree complexity, ensemble size and feature selection at individual tree splits.

#### 14.8.4 Gradient Boosting Search Space

| Hyperparameter | Candidate values |
|---|---|
| `n_estimators` | 100, 200, 300 |
| `learning_rate` | 0.01, 0.05, 0.1 |
| `max_depth` | 1, 2, 3, 4 |
| `min_samples_leaf` | 1, 3, 5 |

The search focused on balancing learning rate, ensemble size and individual tree complexity.

#### 14.8.5 XGBoost Search Space

| Hyperparameter | Candidate values |
|---|---|
| `n_estimators` | 100, 200, 300 |
| `learning_rate` | 0.01, 0.05, 0.1 |
| `max_depth` | 2, 3, 5 |
| `min_child_weight` | 1, 3, 5 |
| `reg_lambda` | 1, 5, 10 |

The search included L2 regularization to control model complexity alongside tree depth, learning rate and ensemble size.

#### 14.8.6 LightGBM Search Space

| Hyperparameter | Candidate values |
|---|---|
| `n_estimators` | 100, 200, 300 |
| `learning_rate` | 0.01, 0.05, 0.1 |
| `num_leaves` | 7, 15, 31 |
| `min_child_samples` | 5, 10, 20 |

The search focused on controlling leaf-wise tree complexity, minimum leaf representation and boosting behavior.

#### 14.8.7 Search Space Justification

The hyperparameter search spaces were deliberately bounded because the dataset contains only 959 training observations.

Approximately 767–768 observations were available for model fitting during each cross-validation round.

Excessively complex models could learn patterns specific to individual training observations rather than relationships that generalize to unseen journeys.

The optimization process was intended to identify effective configurations within reasonable computational and methodological constraints, rather than guarantee globally optimal hyperparameters.

### 14.9 Hyperparameter Optimization Results

#### 14.9.1 MAE Improvement

| Model | Initial MAE | Optimized MAE | Improvement |
|---|---:|---:|---:|
| Random Forest | 0.3718 | 0.3713 | 0.13% |
| Gradient Boosting | 0.3602 | 0.3492 | 3.03% |
| XGBoost | 0.4300 | 0.3550 | 17.44% |
| LightGBM | 0.3958 | 0.3620 | 8.54% |

All four nonlinear models improved according to the primary optimization metric.

XGBoost demonstrated the largest relative improvement, while Random Forest demonstrated the smallest improvement.

Gradient Boosting retained the lowest absolute MAE following optimization.

#### 14.9.2 RMSE Comparison

| Model | Initial RMSE | Optimized RMSE |
|---|---:|---:|
| Random Forest | 1.0192 | 1.0115 |
| Gradient Boosting | 1.0125 | 0.9585 |
| XGBoost | 1.3059 | 0.9461 |
| LightGBM | 1.0743 | 0.9654 |

All four ensemble models improved in RMSE.

However, none achieved a lower RMSE than Multiple Linear Regression, which retained an RMSE of 0.7275 kWh.

#### 14.9.3 R² Comparison

| Model | Initial R² | Optimized R² |
|---|---:|---:|
| Random Forest | 0.9619 | 0.9617 |
| Gradient Boosting | 0.9628 | 0.9668 |
| XGBoost | 0.9388 | 0.9665 |
| LightGBM | 0.9563 | 0.9660 |

Gradient Boosting, XGBoost and LightGBM improved in R² following optimization.

Random Forest experienced a marginal reduction in R² despite improving in MAE and RMSE.

This illustrates that optimizing one evaluation metric does not necessarily improve every other metric.

#### 14.9.4 Optimization Stopping Decision

Further optimization rounds were not conducted.

The initial randomized search established competitive nonlinear model configurations, and the improvements observed across several algorithms were relatively modest.

Additional hyperparameter searches could increase computational expenditure and the risk of adapting model configurations excessively to the existing validation folds.

The optimized models were therefore retained for final evaluation.

### 14.10 Final Cross-Validation Model Comparison

| Model | MAE | MAE Std | RMSE | RMSE Std | R² | R² Std |
|---|---:|---:|---:|---:|---:|---:|
| Gradient Boosting | 0.3492 | 0.0567 | 0.9585 | 0.3716 | 0.9668 | 0.0188 |
| XGBoost | 0.3550 | 0.0855 | 0.9461 | 0.4757 | 0.9665 | 0.0269 |
| LightGBM | 0.3620 | 0.0693 | 0.9654 | 0.3875 | 0.9660 | 0.0203 |
| Random Forest | 0.3713 | 0.0938 | 1.0115 | 0.5190 | 0.9617 | 0.0307 |
| Multiple Linear Regression | 0.4171 | 0.0310 | 0.7275 | 0.0792 | 0.9806 | 0.0044 |
| Mean Baseline | 3.6496 | 0.1503 | 5.3227 | 0.5867 | -0.0084 | 0.0119 |

#### 14.10.1 Leading Model by Evaluation Metric

| Criterion | Leading model | Result |
|---|---|---:|
| Lowest MAE | Gradient Boosting | 0.3492 kWh |
| Lowest RMSE | Multiple Linear Regression | 0.7275 kWh |
| Highest R² | Multiple Linear Regression | 0.9806 |
| Lowest MAE variability | Multiple Linear Regression | 0.0310 |
| Lowest RMSE variability | Multiple Linear Regression | 0.0792 |

No single model achieved the strongest performance across all evaluation metrics.

### 14.11 Interpretation of Model Performance

#### 14.11.1 Gradient Boosting Performance

Gradient Boosting achieved the strongest performance according to the predefined primary evaluation metric.

Its mean cross-validation MAE of 0.3492 kWh corresponds to an average absolute prediction error of approximately 349.2 Wh.

Compared with Multiple Linear Regression, Gradient Boosting reduced MAE by approximately 16.28%.

However, Gradient Boosting exhibited higher RMSE and greater performance variability across validation folds.

This indicates a trade-off between average absolute prediction accuracy and performance under metrics that penalize larger errors more heavily.

#### 14.11.2 Multiple Linear Regression Performance

Multiple Linear Regression achieved:

- An average cross-validation R² of 0.9806.
- An RMSE of 0.7275 kWh.
- An MAE of 0.4171 kWh.
- The lowest MAE, RMSE and R² standard deviations across validation folds.

Despite its comparatively simple architecture, Multiple Linear Regression remained highly competitive against all optimized nonlinear models.

Its RMSE was approximately 24.1% lower than that of Gradient Boosting.

The results suggest that the relationship between journey characteristics and energy consumption contains a substantial linear component.

This interpretation is consistent with the Pearson correlation coefficient of approximately 0.9899 observed between distance and energy consumption during Phase 3.

#### 14.11.3 Dataset Size and Model Complexity

The relatively limited dataset may constrain the ability of nonlinear models to learn reliable feature interactions.

The training dataset contains:

- 959 driving observations.
- 14 predictors.
- Two electric vehicles.
- Approximately 767–768 fitting observations per cross-validation round.

The nonlinear models may therefore have limited exposure to some combinations of journey characteristics, geographical conditions and environmental conditions.

Furthermore, the training dataset contains substantially more short journeys than long journeys.

Standard tree-based regression models also have limited ability to extrapolate trends beyond the range of their training observations. Multiple Linear Regression can extend learned linear relationships beyond observed feature ranges, although such extrapolation is not necessarily physically accurate.

These characteristics provide plausible explanations for the comparatively higher RMSE observed among the ensemble models.

However, the available cross-validation results do not independently establish that dataset size, extrapolation limitations or long-distance journeys caused the observed differences.

These explanations remain research hypotheses rather than confirmed causal findings.

### 14.12 Final Model Selection

Gradient Boosting was selected as the leading candidate because it achieved the lowest mean cross-validation MAE, consistent with the predefined model-selection criterion.

**Selected model:** Gradient Boosting Regressor

| Metric | Cross-validation result |
|---|---:|
| MAE | 0.3492 kWh |
| RMSE | 0.9585 kWh |
| R² | 0.9668 |
| MAE standard deviation | 0.0567 kWh |

Multiple Linear Regression was retained as a strong competing model because of its superior RMSE, R² and performance consistency.

All six models were retained for held-out test evaluation to provide a complete comparison of the investigated approaches.

The selected model was determined before accessing the held-out testing observations.

### 14.13 Final Model Training

Following hyperparameter optimization and model selection, all six model pipelines were fitted using the complete training dataset of 959 observations.

For each nonlinear model, the optimized configuration was retained when it achieved a lower cross-validation MAE than the initial configuration.

All four optimized configurations met this criterion.

The final training process fitted:

- The required categorical encoding.
- Numerical standardization where applicable.
- The regression estimator using its selected hyperparameters.

Multiple Linear Regression and the mean prediction baseline retained their original configurations.

No testing observations were included during final model fitting.

### 14.14 Model and Results Export

The trained model pipelines and model-development results were exported to the `models/` directory.

| File | Description |
|---|---|
| `trained_models.joblib` | Six fitted model pipelines, predictor definitions, selected model and optimized hyperparameters |
| `initial_cv_results.csv` | Initial cross-validation results |
| `tuned_cv_results.csv` | Optimized nonlinear model results |
| `final_cv_results.csv` | Final cross-validation comparison of all six models |

The serialized model artifact contains the following components:

| Component | Description |
|---|---|
| `models` | Dictionary containing all six fitted model pipelines |
| `feature_cols` | Ordered list of the 14 selected predictors |
| `selected_model` | Leading model according to cross-validation MAE |
| `tuned_params` | Selected hyperparameter configurations for the four nonlinear models |

The exact optimized hyperparameter combinations are preserved in `tuned_params` within the exported artifact.

Saving complete fitted pipelines ensures that future predictions use the same preprocessing transformations learned during final training.

All model training and export operations executed successfully.

### 14.15 Methodological Limitations

The following limitations must be considered when interpreting Phase 4 results:

1. All reported performance metrics are cross-validation results rather than independent test-set results.
2. Hyperparameter optimization and model selection utilized the same predefined validation folds, meaning optimized validation scores may contain model-selection optimism.
3. Exploratory feature analysis and final feature selection were conducted using the complete training partition before cross-validation. Consequently, the validation folds were not independent of the overall feature development process.
4. The limited number of training observations may constrain the learning of complex nonlinear relationships.
5. Observations originate from only two electric vehicles.
6. Geographically similar journeys may occur across validation folds.
7. Historical journey measurements remain proxies for planned pre-departure inputs.
8. Randomized hyperparameter optimization does not guarantee globally optimal configurations.
9. Aggregate MAE, RMSE and R² do not independently establish performance across individual vehicles, journey distances or operating conditions.
10. The comparatively strong performance of linear regression does not establish that every physical relationship influencing energy consumption is linear.

Independent evaluation using the reserved test dataset is required before drawing final conclusions regarding generalization performance.

### 14.16 Phase 4 Completion Status

**Status: COMPLETE**

| Task | Status |
|---|---|
| Mean prediction baseline | Complete |
| Multiple Linear Regression | Complete |
| Random Forest | Complete |
| Gradient Boosting | Complete |
| XGBoost | Complete |
| LightGBM | Complete |
| Initial cross-validation comparison | Complete |
| Hyperparameter optimization | Complete |
| Final model selection | Complete |
| Final model training | Complete |
| Model and results export | Complete |

**Final outcomes:**

- Six regression models trained and compared.
- Four nonlinear models optimized.
- Five predefined validation folds used consistently.
- 320 hyperparameter optimization fits completed.
- Gradient Boosting selected according to the primary MAE criterion.
- Multiple Linear Regression achieved the strongest RMSE and R².
- All six final model pipelines trained on 959 observations.
- All trained models and development results successfully exported.
- All 412 held-out testing observations remain reserved for final evaluation.

### 14.17 Next Phase — Final Model Evaluation and Research Findings

Phase 5 will evaluate the six fitted model pipelines using the independent testing dataset.

The planned evaluation includes:

- Final held-out MAE, RMSE and R².
- Comparison between cross-validation and test performance.
- Actual versus predicted energy consumption visualizations.
- Residual analysis.
- Vehicle-specific prediction performance.
- Interpretation of research findings and methodological limitations.

No additional hyperparameter optimization, feature engineering or model retraining is planned during final evaluation.

**Phase 4 completion date:** December 8, 2026.

**Phase 5 status:** Not started.
# Phase 5.3 — Residual Analysis

## 15. Phase 5 — Final Model Evaluation and Research Findings

### 15.1 Objective and Evaluation Methodology

The objective of Phase 5 was to evaluate the predictive performance of the six previously fitted regression models using the reserved held-out testing dataset.

All evaluation was conducted in `notebooks/model_evaluation.ipynb`.

| Parameter | Configuration |
|---|---|
| Training observations | 959 |
| Testing observations | 412 |
| Input predictors | 14 |
| Prediction target | `net_energy_kwh` |
| Primary evaluation metric | MAE |
| Secondary evaluation metrics | RMSE and R² |
| Previously selected model | Gradient Boosting |

The fitted pipelines were loaded from `models/trained_models.joblib`.

No additional model fitting, hyperparameter optimization or feature engineering was performed using the testing dataset.

All six models generated predictions for the same 412 held-out driving journeys.

### 15.2 Overall Test-Set Performance

| Model | MAE (kWh) | RMSE (kWh) | R² |
|---|---:|---:|---:|
| XGBoost | 0.2849 | 0.6977 | 0.9821 |
| Random Forest | 0.2873 | 0.6436 | 0.9848 |
| Gradient Boosting | 0.3050 | 0.6808 | 0.9829 |
| LightGBM | 0.3133 | 0.8208 | 0.9752 |
| Multiple Linear Regression | 0.4009 | 0.6181 | 0.9859 |
| Mean Baseline | 3.6084 | 5.2195 | -0.0028 |

#### Key Findings

- XGBoost achieved the lowest observed test MAE.
- Multiple Linear Regression achieved the lowest test RMSE and highest R².
- Random Forest achieved competitive performance across both MAE and RMSE.
- Gradient Boosting reduced test MAE by approximately 91.55% relative to the mean prediction baseline.
- All five feature-based regression models substantially outperformed the mean baseline.

No single model achieved the strongest performance across every evaluation metric.

The mean baseline establishes the predictive value of the feature-based models relative to a constant mean prediction. It does not establish superiority over a calibrated distance-based or physics-based energy consumption model.

### 15.3 Cross-Validation and Test Performance Comparison

| Model | CV MAE | Test MAE | CV RMSE | Test RMSE | CV R² | Test R² |
|---|---:|---:|---:|---:|---:|---:|
| Gradient Boosting | 0.3492 | 0.3050 | 0.9585 | 0.6808 | 0.9668 | 0.9829 |
| XGBoost | 0.3550 | 0.2849 | 0.9461 | 0.6977 | 0.9665 | 0.9821 |
| LightGBM | 0.3620 | 0.3133 | 0.9654 | 0.8208 | 0.9660 | 0.9752 |
| Random Forest | 0.3713 | 0.2873 | 1.0115 | 0.6436 | 0.9617 | 0.9848 |
| Multiple Linear Regression | 0.4171 | 0.4009 | 0.7275 | 0.6181 | 0.9806 | 0.9859 |
| Mean Baseline | 3.6496 | 3.6084 | 5.3227 | 5.2195 | -0.0084 | -0.0028 |

All six models achieved lower MAE and RMSE on the held-out test dataset than their corresponding mean cross-validation results.

Potential explanations include:

- Final models were fitted using all 959 training observations, compared with approximately 767–768 observations per cross-validation training fold.
- Differences in journey characteristics and prediction difficulty between validation and testing subsets.

The available results do not establish the individual contribution of either explanation.

No deterioration in aggregate predictive performance was observed on the selected test partition. However, this does not independently establish the absence of overfitting or generalization to unseen vehicles, geographical regions or future periods.

### 15.4 Residual Analysis

#### 15.4.1 Actual versus Predicted Energy Consumption

Scatter plots were generated for all six models using actual and predicted net energy consumption.

A diagonal reference line represented perfect predictions.

- Points above the reference line indicate overprediction.
- Points below the reference line indicate underprediction.
- Larger deviations indicate greater prediction errors.

The mean baseline produced approximately constant predictions, while the five regression models generally demonstrated close alignment with actual consumption.

Greater dispersion was observed among some higher-energy journeys.

#### 15.4.2 Absolute Prediction Error versus Journey Distance

Absolute prediction errors were calculated as:

Absolute error = |Actual energy − Predicted energy|

Scatter plots were generated to investigate the relationship between journey distance and prediction error.

A rolling median using 50 distance-ordered observations was included to summarize changes in typical absolute error.

The regression models maintained substantially lower errors than the mean baseline. However, some longer journeys exhibited considerably larger individual prediction errors.

The rolling median was relatively low compared with the baseline, although its interpretation is limited by the unequal representation of journey distances and the shared visualization scale.

Subsequent distance-specific evaluation was performed to quantify these differences more directly.

### 15.5 Vehicle-Specific Performance

The testing dataset contained 114 BEV1 journeys and 298 BEV2 journeys.

| Model | BEV1 MAE | BEV1 RMSE | BEV2 MAE | BEV2 RMSE |
|---|---:|---:|---:|---:|
| LightGBM | 0.4008 | 1.0606 | 0.2798 | 0.7078 |
| Gradient Boosting | 0.4361 | 0.9243 | 0.2549 | 0.5603 |
| Random Forest | 0.4377 | 0.9817 | 0.2297 | 0.4517 |
| XGBoost | 0.4411 | 1.0526 | 0.2252 | 0.4991 |
| Multiple Linear Regression | 0.5498 | 0.8368 | 0.3440 | 0.5102 |

All energy errors are expressed in kWh.

#### Findings

- LightGBM achieved the lowest MAE for BEV1.
- XGBoost achieved the lowest MAE for BEV2.
- Multiple Linear Regression achieved the lowest RMSE for BEV1.
- Random Forest achieved the lowest RMSE for BEV2.
- All five regression models achieved lower MAE for BEV2 than BEV1.

BEV2 was more extensively represented in the training dataset, with 694 observations compared with 265 for BEV1.

Unequal training representation may contribute to the observed performance differences. However, differences in vehicle characteristics, routes and driving conditions prevent this explanation from being established causally.

### 15.6 Distance-Specific Model Evaluation

#### 15.6.1 Methodology

The five feature-based regression models were evaluated across 25 km journey-distance intervals.

Evaluation was performed:

- Across both vehicles combined.
- For BEV1 independently.
- For BEV2 independently.

Each distance category was evaluated using observation count, mean actual consumption, mean predicted consumption, MAE, RMSE and mean signed residual.

The mean baseline was excluded from these comparisons because its benchmarking purpose had already been established.

#### 15.6.2 Test Journey Distribution

| Distance range | Journeys |
|---|---:|
| 0–25 km | 331 |
| 25–50 km | 26 |
| 50–75 km | 27 |
| 75–100 km | 17 |
| 100–125 km | 5 |
| 125–150 km | 4 |
| 150–175 km | 1 |
| 250–275 km | 1 |
| Total | 412 |

Approximately 80.34% of testing observations fall within the 0–25 km distance category.

Longer journeys are substantially less represented.

#### 15.6.3 Short-Distance Performance — 0–25 km

| Model | Combined MAE | Combined RMSE | BEV1 MAE | BEV2 MAE |
|---|---:|---:|---:|---:|
| Random Forest | 0.1348 | 0.2075 | 0.1794 | 0.1171 |
| XGBoost | 0.1394 | 0.2126 | 0.1828 | 0.1222 |
| LightGBM | 0.1427 | 0.2139 | 0.1874 | 0.1249 |
| Gradient Boosting | 0.1438 | 0.2104 | 0.2034 | 0.1201 |
| Multiple Linear Regression | 0.2792 | 0.3604 | 0.3692 | 0.2435 |

Random Forest achieved the lowest combined MAE and RMSE across the 331 short-distance journeys.

It also achieved the lowest MAE for both vehicles independently within this distance category.

This makes Random Forest a promising candidate for further investigation in applications involving predominantly short-distance journeys.

#### 15.6.4 Leading Models by Vehicle and Distance

| Distance | BEV1 journeys | BEV1 lowest MAE | BEV2 journeys | BEV2 lowest MAE |
|---|---:|---|---:|---|
| 0–25 km | 94 | Random Forest | 237 | Random Forest |
| 25–50 km | 8 | LightGBM | 18 | XGBoost |
| 50–75 km | 7 | Linear Regression | 20 | XGBoost |
| 75–100 km | 1 | Linear Regression | 16 | XGBoost |
| 100–125 km | 3 | Linear Regression | 2 | Gradient Boosting |
| 125–150 km | 0 | — | 4 | Linear Regression |
| 150–175 km | 0 | — | 1 | Linear Regression |
| 250–275 km | 1 | Gradient Boosting | 0 | — |

Multiple Linear Regression achieved competitive performance across several longer-distance categories, while XGBoost performed strongly across intermediate-distance BEV2 journeys.

However, several categories contain insufficient observations to establish reliable model superiority.

#### 15.6.5 Long-Distance Prediction Example

One BEV1 journey within the 250–275 km distance category recorded an actual net energy consumption of 41.265 kWh.

| Model | Predicted energy | Signed residual |
|---|---:|---:|
| Gradient Boosting | 40.6378 | +0.6272 |
| LightGBM | 40.3383 | +0.9267 |
| Multiple Linear Regression | 44.4072 | -3.1422 |
| XGBoost | 37.1870 | +4.0780 |
| Random Forest | 34.5471 | +6.7179 |

Despite achieving competitive overall MAE, Random Forest substantially underestimated energy consumption for this particular journey.

This demonstrates why aggregate performance metrics should be supplemented with segment-specific evaluation.

However, a single observation does not establish consistent long-distance performance.

### 15.7 Operational Underprediction Analysis

In EV routing applications, underestimating energy consumption may result in insufficient available battery energy, whereas overestimating consumption may result in unnecessary charging or conservative routing decisions.

Signed residuals were calculated as:

Residual = Actual energy − Predicted energy

Positive residuals represent underprediction, while negative residuals represent overprediction.

#### 15.7.1 Combined Operational Performance

| Model | Underpredictions | Rate | Mean underprediction (kWh) | Maximum underprediction (kWh) |
|---|---:|---:|---:|---:|
| XGBoost | 210 | 50.97% | 0.2890 | 5.4264 |
| Random Forest | 197 | 47.82% | 0.3069 | 6.7179 |
| Gradient Boosting | 201 | 48.79% | 0.2846 | 4.1180 |
| LightGBM | 201 | 48.79% | 0.2808 | 4.9852 |
| Multiple Linear Regression | 208 | 50.49% | 0.4084 | 3.0792 |

Mean underprediction was calculated exclusively across observations where actual consumption exceeded predicted consumption.

#### 15.7.2 Vehicle-Specific Operational Performance

| Model | BEV1 mean underprediction | BEV1 maximum | BEV2 mean underprediction | BEV2 maximum |
|---|---:|---:|---:|---:|
| LightGBM | 0.3848 | 2.5635 | 0.2500 | 4.9852 |
| Gradient Boosting | 0.4263 | 2.5215 | 0.2390 | 4.1180 |
| Random Forest | 0.5232 | 6.7179 | 0.2354 | 2.6144 |
| XGBoost | 0.4281 | 4.0780 | 0.2455 | 5.4264 |
| Multiple Linear Regression | 0.6495 | 3.0792 | 0.3579 | 2.1995 |

#### Findings

- Random Forest achieved the lowest overall underprediction frequency.
- LightGBM achieved the lowest conditional mean underprediction.
- Multiple Linear Regression achieved the smallest maximum observed underprediction.
- Gradient Boosting achieved a competitive balance across the evaluated criteria.

Underprediction frequency alone is insufficient for selecting an operational model because consistently overestimating consumption would also reduce prediction usefulness.

Maximum observed underprediction represents the largest error within the available test sample, not a guaranteed bound on future prediction errors.

### 15.8 Final Model Assessment

Gradient Boosting remains the primary research model because it achieved the lowest mean cross-validation MAE under the selection criterion established before test-set evaluation.

| Evaluation criterion | Leading model | Result |
|---|---|---:|
| Cross-validation MAE | Gradient Boosting | 0.3492 kWh |
| Overall test MAE | XGBoost | 0.2849 kWh |
| Overall test RMSE | Multiple Linear Regression | 0.6181 kWh |
| Overall test R² | Multiple Linear Regression | 0.9859 |
| Short-distance test MAE | Random Forest | 0.1348 kWh |
| Maximum observed underprediction | Multiple Linear Regression | 3.0792 kWh |

#### Selected Model — Gradient Boosting

| Metric | Result |
|---|---:|
| CV MAE | 0.3492 kWh |
| Test MAE | 0.3050 kWh |
| Test RMSE | 0.6808 kWh |
| Test R² | 0.9829 |
| Mean underprediction | 0.2846 kWh |
| Maximum observed underprediction | 4.1180 kWh |

The test-set results were used to characterize model strengths and weaknesses rather than retrospectively replace the original model-selection criterion.

Random Forest remains a promising candidate for short-distance applications, while Multiple Linear Regression demonstrated advantages under metrics that emphasize larger prediction errors.

Any alternative model selected using these exploratory test results requires additional independent validation.

### 15.9 Relevance to Electric Vehicle Routing Research

The associated EV routing research currently represents energy consumption using a constant consumption rate proportional to distance:

Energy consumption = Consumption rate × Distance

This formulation simplifies routing optimization but does not explicitly account for variations in driving and environmental conditions.

The aggregate distance-weighted energy consumption rate calculated from the 959 training journeys is approximately:

**0.177 kWh/km**

This value represents total recorded net energy divided by total recorded distance rather than the arithmetic mean of individual journey consumption rates.

The result provides an empirical reference for investigating the consumption-rate assumptions discussed during the research meeting.

#### Potential Application

Two potential research directions were identified:

1. Recalibration of constant energy consumption rates using real-world vehicle measurements.
2. Integration of machine learning energy predictions into routing and charging feasibility calculations.

#### Battery Capacity Considerations

| Vehicle | Reported battery capacity |
|---|---:|
| BEV1 | 60.5 kWh |
| BEV2 | 78.8 kWh |
| Associated Amiens routing scenario | 45 kWh |

The different battery capacities do not independently determine journey energy consumption.

However, battery capacity and initial state of charge directly influence available energy and routing feasibility.

The associated routing model's reported consumption rate of 0.09 and battery capacity of 45 kWh require investigation in relation to actual route distances and consistent measurement units.

Assuming a rate of 0.09 kWh/km and fully usable battery capacity, the theoretical driving range would be 500 km.

The current dataset-derived rate of 0.177 kWh/km would produce an illustrative theoretical range of approximately 254 km using the same battery capacity.

These calculations do not establish the correct consumption rate for the simulated vehicle.

#### Amiens Distance Considerations

Preliminary geographical investigation identified several illustrative cross-city journeys of approximately 8–11 km.

This suggests that short-distance prediction performance may be particularly relevant to urban routing.

However, these illustrative distances do not establish the distribution of customer-to-customer distances or cumulative delivery-route distances in the actual Amiens dataset.

Random Forest's observed short-distance performance therefore represents a potential integration research direction rather than a validated operational recommendation.

Direct integration remains subject to vehicle compatibility, input availability, geographical generalization and independent validation.

### 15.10 Research Limitations

The following limitations define the boundaries of the initial research findings:

1. **Vehicle generalization:** Only two Tesla Model Y vehicles are represented. Performance on unseen vehicle configurations remains unverified.

2. **Dataset size and imbalance:** The dataset contains 1,371 validated journeys, with substantially greater representation of BEV2.

3. **Distance imbalance:** Short journeys dominate the dataset, limiting confidence in model comparisons across sparsely represented longer distances.

4. **Prediction-time availability:** Historical distance, duration, average speed and destination were used as proxies for planned pre-departure information. Evaluation using genuine route-planning estimates remains outstanding.

5. **Initial condition recovery:** Some departure measurements were approximated using observations recorded shortly after departure.

6. **Geographical generalization:** Random splitting may place similar journeys in both training and testing partitions. Performance in new geographical regions remains unverified.

7. **Missing physical variables:** Road elevation, payload, traffic conditions and detailed driving behavior were not explicitly represented.

8. **Operational uncertainty:** The evaluated errors do not establish guaranteed battery reserves, prediction intervals or routing safety.

9. **Exploratory subgroup comparisons:** Vehicle-specific and distance-specific model preferences require independent validation before operational adoption.

10. **Baseline limitations:** The mean prediction baseline does not establish whether machine learning outperforms a properly calibrated constant-rate or physics-based model.

11. **Research scope:** Parking, charging and chronological vehicle activity reconstruction were excluded from the initial predictive modelling stage.

### 15.11 Evaluation Artifacts

The following evaluation files were exported to the `models/` directory:

| File | Purpose |
|---|---|
| `test_model_results.csv` | Overall held-out model performance |
| `cv_vs_test_comparison.csv` | Cross-validation and test performance comparison |
| `test_vehicle_results.csv` | Vehicle-specific test performance |

The residual visualizations, distance-specific comparisons and operational underprediction results were generated within `notebooks/model_evaluation.ipynb`.

### 15.12 Final Research Conclusions

The initial research successfully established an automated preprocessing, validation and machine learning framework for predicting net electric vehicle energy consumption using real-world telemetry.

The main outcomes include:

- Processing and accounting for all 1,396 original driving recordings.
- Constructing 1,371 validated journey-level observations.
- Establishing 14 prediction features and one continuous target.
- Training and comparing six prediction models.
- Completing 320 hyperparameter optimization fits.
- Evaluating all models using 412 held-out journeys.
- Identifying vehicle-specific and distance-specific performance differences.
- Investigating the frequency and magnitude of energy underprediction.

Gradient Boosting was retained as the original cross-validation-selected model, achieving a held-out MAE of 0.3050 kWh and an R² of 0.9829.

The additional investigations identified Random Forest as a promising candidate for short-distance applications and demonstrated the continued relevance of Multiple Linear Regression when larger prediction errors are emphasized.

The results establish a foundation for further investigation of machine learning-based energy consumption estimation within electric vehicle routing and optimization.

They do not establish operational readiness or successful integration with the associated routing model.

### 15.13 Future Research Directions

Potential extensions include:

- Comparison against a calibrated constant-rate energy consumption baseline.
- Integration of physics-based and machine learning-based energy models.
- Validation using planned route characteristics rather than observed journey measurements.
- Collection of additional representative vehicle and journey data.
- Investigation of vehicle-specific and distance-specific model routing.
- Development of uncertainty estimates and energy reserve requirements.
- Chronological reconstruction of driving, parking and charging activities.
- Investigation of parking and charging energy dynamics.
- Integration with the associated EV routing framework.

The scope and priority of these extensions remain subject to discussion with the research team.

## Current Research Status — December 12, 2026

| Phase | Objective | Status |
|---|---|---|
| Phase 1 | Manual preprocessing methodology | Complete |
| Phase 2 | Automated preprocessing and validation | Complete |
| Phase 3 | Feature engineering and dataset preparation | Complete |
| Phase 4 | Model training and hyperparameter optimization | Complete |
| Phase 5 | Final model evaluation and research findings | Complete |
| Research presentation | Communication of findings to the research team | Pending |
| Part II | Extended research and EVRP integration | Pending discussion |

**Part I — Initial experimental research complete.**