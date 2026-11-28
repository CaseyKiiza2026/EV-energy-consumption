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

## Current Status

Initial data exploration and project setup.
Session summarisation and model development are in progress.
No model results are reported yet.
