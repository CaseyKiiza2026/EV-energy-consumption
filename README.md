# EV-energy-consumption
Session-level EV energy consumption modelling using KU Leuven driving data, with chronological activity reconstruction.

# EV Energy Consumption Modelling

Research project using KU Leuven BEV telemetry to model energy
consumption for individual driving sessions.

## Objective

Convert each driving session into one summary row containing
meaningful measurements, then compare machine-learning models
for predicting session energy consumption.

## Dataset

KU Leuven BEV Energy Dynamic Data, version 2.

The dataset contains driving, parking, slow-charging and
fast-charging recordings for two electric vehicles.

The initial modelling stage focuses on the 1,396 driving files.
Raw data is stored locally and is not included in this repository.

## Workflow

1. Inspect and prepare one driving session.
2. Check missing values, invalid measurements and timestamp gaps.
3. Extract geographical information and calculate driving distance.
4. Calculate total session energy consumption.
5. Summarise the session into one row with data-quality flags.
6. Automate the process across all driving files.
7. Reconstruct and validate chronological vehicle activities,
   including connections to parking and charging recordings.
8. Train and evaluate baseline and comparison models.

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