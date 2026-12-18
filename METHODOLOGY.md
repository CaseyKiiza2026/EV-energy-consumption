# EV Energy Consumption Prediction — Research Methodology

**Initial research | December 2026**

## Research objective

Develop and compare regression models for estimating net battery energy consumption (kWh) for a planned driving journey using real-world vehicle telemetry. The initial study evaluates predictions using historical journey characteristics as proxies for planned inputs; genuine pre-departure performance has not yet been established.

**Workflow:** Raw telemetry → Journey extraction → Automated validation → Feature engineering → Dataset preparation → Model training → Held-out evaluation

## 1. Data acquisition

The [KU Leuven BEV Energy Dynamics Dataset (Version 2)](https://doi.org/10.48804/8KPDTW) contains 2,310 recordings from two Tesla Model Y vehicles operating in Belgium. The initial study uses the 1,396 driving recordings; parking and charging are reserved for future research.

| Vehicle | Configuration | Validated journeys |
|---|---|---:|
| BEV1 | Standard Range, 60.5 kWh, LFP | 379 |
| BEV2 | Long Range, 78.8 kWh, NCA | 992 |

The raw telemetry includes timestamps, vehicle speed, odometer readings, GPS coordinates, cumulative energy counters, state of charge and temperatures. Signals have different sampling frequencies despite the one-second timestamp resolution.

## 2. Data preprocessing and target construction

A reference driving session was investigated manually before the methodology was automated across the dataset using `src/preprocessing.py`, `src/validation.py` and `src/pipeline.py`.

| Operation | Method and rationale |
|---|---|
| Journey boundaries | First and last positive speed readings; retain intermediate stops to capture auxiliary consumption. |
| Energy target | Difference between first and last valid cumulative counter readings within the journey, accounting for regeneration. |
| Distance | Cleaned odometer difference within the journey; GPS Haversine distance provides supporting validation. |
| Initial conditions | Extract SOC, maximum battery pack temperature and ambient temperature near departure. |
| Time and location | Extract origin, destination and departure time features in Belgian local time. |

**Net energy (kWh) = Δ TotalDischargeKWh3D2 − Δ BMS_kwhRegenChargeTotal**

Total battery discharge includes propulsion and auxiliary consumption, unlike driving-only discharge. Counter differences avoid summing cumulative readings. Journey boundaries and counter coverage remain approximations of physical journey energy.

## 3. Automated validation and dataset acceptance

Validation examined timestamp integrity, energy counters, external charging, GPS coverage, odometer consistency, vehicle conditions and cross-session duplication or overlap. Flagged observations were investigated rather than automatically removed.

| Processing outcome | Sessions |
|---|---:|
| Original driving recordings | 1,396 |
| Excluded: no observed movement | 10 |
| Excluded: insufficient regenerative counter readings | 6 |
| Excluded: evidence of intermediate external charging | 9 |
| **Final validated dataset** | **1,371** |

Missing GPS endpoints (81 recovery events) and initial conditions (146 measurements) were recovered using nearby recorded observations within three seconds. Pre-departure initial readings took priority; 145 initial measurements were recovered after departure and remain historical approximations. Unresolved GPS distance measurements in 100 sessions were retained as missing supporting variables, not model inputs.

The final 1,371 × 25 dataset retained 98.21% of recordings, contained no missing candidate predictors or energy targets, and passed all 24 implementation verification checks. Raw recordings and exclusion records were preserved.

## 4. Feature selection and engineering

Fourteen predictors were retained based on physical relevance and potential availability at prediction time.

| Category | Predictors |
|---|---|
| Vehicle (1) | `vehicle_id` |
| Temporal (3) | `month`, `day_of_week`, `hour` |
| Geographical (4) | `start_lat`, `start_lon`, `end_lat`, `end_lon` |
| Journey (3) | `distance_km`, `journey_duration_min`, `average_speed_kmh` |
| Initial conditions (3) | `initial_soc`, `initial_battery_temp`, `initial_ambient_temp` |

Average speed was engineered as distance divided by journey duration in hours. Vehicle ID captures differences between the two vehicles without introducing separate vehicle specifications whose effects cannot be independently learned from only two vehicles.

Final SOC, SOC reduction, discharge, regeneration and energy per kilometre were excluded to prevent outcome or target leakage. Historical distance, duration, average speed and destination are proxies for equivalent planned inputs, not verified pre-departure measurements.

## 5. Dataset preparation

| Parameter | Configuration |
|---|---|
| Train/test split | 70/30; 959 training and 412 testing journeys |
| Sampling | Stratified random split by vehicle ID; seed 42 |
| Cross-validation | Five vehicle-stratified folds within training data |
| Categorical encoding | Binary one-hot encoding of vehicle ID |
| Numerical preprocessing | StandardScaler for linear regression; passthrough for tree models |

Stratification preserves vehicle representation. The same predefined folds were used across all models. Learned preprocessing transformations were fitted within each training fold, not on validation or test observations. The random split assesses held-out journeys from the observed population, not exclusively new routes or future periods.

## 6. Model training and optimization

Six models were compared: a mean prediction baseline, Multiple Linear Regression, Random Forest, Gradient Boosting, XGBoost and LightGBM.

The four ensemble models were optimized using `RandomizedSearchCV`: 16 configurations per algorithm × five folds × four algorithms = **320 optimization fits**. MAE was the predefined selection criterion; RMSE and R² were complementary metrics. Gradient Boosting was selected before test evaluation because it achieved the lowest mean cross-validation MAE. All six final pipelines were fitted on the 959 training journeys and saved for evaluation.

## 7. Final model evaluation

The same 412 held-out journeys were used for all six models without further fitting or tuning.

| Evaluation | Purpose |
|---|---|
| MAE, RMSE and R² | Compare average error, sensitivity to large errors and fit relative to the mean. |
| CV versus test results | Assess observed performance differences between partitions. |
| Actual versus predicted plots | Examine prediction alignment and large deviations. |
| Absolute error versus distance | Investigate error magnitude across journey distances. |
| Vehicle and 25 km distance groups | Identify differences hidden by aggregate performance. |
| Signed residuals (actual − predicted) | Assess frequency and magnitude of energy underprediction, relevant to routing feasibility. |

Subgroup comparisons are exploratory; sparse long-distance categories and the use of test outcomes to identify promising alternative models require independent validation before operational selection.

## Methodological scope

Only two vehicles are represented. Similar journeys may occur across partitions, and real pre-departure estimates, new geographical regions and EVRP integration have not been independently validated. The mean prediction baseline is not a calibrated constant-rate or physics-based energy benchmark. These are limitations of the present study, not completed research extensions.

**Supporting documentation:** [README.md](README.md) contains the findings and results. [WORK_PROCESS.md](WORK_PROCESS.md) contains the detailed investigation history and methodological decisions.
