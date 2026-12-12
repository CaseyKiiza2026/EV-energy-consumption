# Electric Vehicle Energy Consumption Prediction

## Technical Documentation

For the complete research methodology, preprocessing
investigations, validation procedures, experimental decisions
and model development process, see [WORK_PROCESS.md](WORK_PROCESS.md).

**Initial Research Findings | Casey Kiiza |

## 1. Research Objective

Develop and evaluate machine learning models for estimating net electric vehicle energy consumption before a planned driving journey, using real-world vehicle telemetry, and investigate their potential application to electric vehicle routing optimization.

## 2. Dataset and Methodology

The research utilized the KU Leuven BEV Energy Dynamics Dataset (Version 2), containing telemetry from two Tesla Model Y vehicles operating in Belgium.

| Processing outcome | Result |
|---|---:|
| Original driving sessions | 1,396 |
| Validated driving sessions | 1,371 |
| Excluded sessions | 25 |
| Dataset retention | 98.21% |
| Final validation checks passed | 24/24 |
| Prediction features | 14 |
| Training observations | 959 |
| Testing observations | 412 |

Net energy consumption was calculated from cumulative total battery discharge minus recovered regenerative energy within the estimated journey boundaries.

Five regression algorithms and one mean prediction baseline were evaluated using five-fold cross-validation and a reserved 30% testing partition.

Hyperparameter optimization was performed across four ensemble models, comprising 320 model fits.

## 3. Predictive Performance

![Actual vs Predicted Energy](model_figures/actual_vs_predicted.png)

| Model | CV MAE | Test MAE | Test RMSE | Test R² |
|---|---:|---:|---:|---:|
| Gradient Boosting | 0.3492 | 0.3050 | 0.6808 | 0.9829 |
| XGBoost | 0.3550 | 0.2849 | 0.6977 | 0.9821 |
| LightGBM | 0.3620 | 0.3133 | 0.8208 | 0.9752 |
| Random Forest | 0.3713 | 0.2873 | 0.6436 | 0.9848 |
| Linear Regression | 0.4171 | 0.4009 | 0.6181 | 0.9859 |
| Mean Baseline | 3.6496 | 3.6084 | 5.2195 | -0.0028 |

MAE and RMSE are expressed in kWh.

Gradient Boosting was selected using cross-validation MAE before accessing the testing dataset. However, XGBoost achieved the lowest observed test MAE, while Multiple Linear Regression achieved the lowest RMSE and highest R².

These findings demonstrate that model suitability depends on the evaluation criterion rather than algorithmic complexity alone.

![Model Performance Comparison](model_figures/model_comparison.png)


![Absolute Prediction Error vs Distance](model_figures/error_vs_distance.png)

## 4. Additional Research Findings

### Vehicle-Specific Performance

All five regression models achieved lower MAE for BEV2 than BEV1. The greater representation of BEV2 in the training dataset may contribute to this difference, although other vehicle and journey characteristics may also influence performance.

### Distance-Specific Performance

Approximately 80.34% of testing journeys covered distances of 25 km or less.

Within this category, Random Forest achieved the lowest combined MAE and RMSE.

| Model | MAE (kWh) | RMSE (kWh) |
|---|---:|---:|
| Random Forest | 0.1348 | 0.2075 |
| XGBoost | 0.1394 | 0.2126 |
| LightGBM | 0.1427 | 0.2139 |
| Gradient Boosting | 0.1438 | 0.2104 |
| Linear Regression | 0.2792 | 0.3604 |

Random Forest therefore represents a promising candidate for further investigation in short-distance urban routing applications.

### Operational Underprediction

Underestimating energy consumption is particularly relevant to battery availability and charging feasibility.

| Model | Underprediction rate | Maximum underprediction (kWh) |
|---|---:|---:|
| Gradient Boosting | 48.79% | 4.1180 |
| Random Forest | 47.82% | 6.7179 |
| XGBoost | 50.97% | 5.4264 |
| LightGBM | 48.79% | 4.9852 |
| Linear Regression | 50.49% | 3.0792 |

Although Random Forest performed strongly on short journeys, it also produced the largest individual underprediction in the test dataset.

Operational model selection should therefore consider both average predictive accuracy and the potential consequences of larger errors.

## 5. Potential EVRP Application

The associated electric vehicle routing research utilizes a distance-proportional energy consumption formulation.

The aggregate distance-weighted consumption rate derived from the training dataset was approximately 0.177 kWh/km.

| Illustrative scenario | Existing rate assumption | Dataset-derived rate |
|---|---:|---:|
| Consumption rate | 0.090 kWh/km | 0.177 kWh/km |
| Battery capacity | 45 kWh | 45 kWh |
| Theoretical driving range | 500 km | 254 km |
| Energy required for 50 km | 4.50 kWh | 8.85 kWh |

These calculations assume fully usable battery capacity and consistent measurement units. They illustrate the sensitivity of routing feasibility to consumption-rate assumptions rather than establish an appropriate rate for the Amiens vehicle.

Potential extensions include empirical recalibration of constant consumption rates and integration of machine learning predictions into routing optimization.

## 6. Limitations

- Only two electric vehicles are represented.
- Long-distance journeys are comparatively underrepresented.
- Observed journey characteristics were used as proxies for planned pre-departure inputs.
- Generalization to Amiens and other geographical regions remains unverified.
- The current models have not been compared against a calibrated distance-based or physics-based benchmark.
- Operational energy reserves and prediction uncertainty remain to be investigated.

## 7. Proposed Research Discussion

- Establish appropriate vehicle and consumption-rate assumptions for the Amiens routing scenario.
- Investigate the distribution of customer-to-customer and cumulative route distances.
- Explore the integration of physics-based and machine learning energy estimation.
- Determine the priority of chronological vehicle activity reconstruction and charging analysis.
- Establish appropriate independent validation requirements for EVRP integration.

## References

- Dataset: https://doi.org/10.48804/8KPDTW
- Research paper: https://doi.org/10.1038/s41597-025-06148-5
