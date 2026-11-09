# Exercise 14: Development – Data Repair and Transformation

**Source:** Case_Study_Speed_Limit_V220.pptx, slide 18  
**Task:** *Write code that repairs the data errors and transforms the data into the input format of the neural network.*

[← back to README](../README.md)

---

## Code

| Step | Component (file) | What it does |
|---|---|---|
| read | `src/sensor_data_reader.py`, `src/accident_data_reader.py` | reads the CSV files (comma decimals, UTF-8 byte-order mark, files with and without header row) |
| repair | `src/data_cleaner.py` | trims codes, corrects units, maps the T sensors by value (decision A), adds sensor 19, separates the speed limit (sensor −1), converts Fahrenheit (CR 1, configurable), plausibility check (min/max), imputation (decision D), deletes the empty accident row, hour 24 → hour 0 of the next day (decision B) |
| transform | `src/feature_builder.py` | one row per hour: hourly averages per type + isDark + blackIceRisk |
| label | `src/near_accident_labeler.py` | counts the near-accidents per hour |
| scale | `src/feature_normalizer.py` | min-max normalization with the ranges from SensorTypes |
| run | `src/training_controller.py` | chains the steps, saves the hourly table to `data/processed/` |

All decisions (thresholds, sensor mapping, units, …) are constants in `src/config.py`, so a change request changes one line, not the logic.

## Result for Year N

| Check | Result |
|---|---|
| sensor readings in / out | 12,648 / 12,648 (no unknown sensors after mapping sensor 19, no implausible values, no missing values) |
| accident records in / out | 997 / 996 (1 empty row deleted) |
| accidents at hour 24 converted | 44 |
| hourly table | 744 rows × (Month, Day, Hour, light, water, temperature, traffic, windStrength, speedLimit, isDark, blackIceRisk, nearAccidents) |
| near-accidents in the table | 995 (one accident moved from 31 Jan 24:00 to 1 Feb 0:00, which is outside the data) |

Output file: `data/processed/training_table_Case_Study_Speed_Limit_SensorReadingsYearN_V100.csv`

## Important Finding: Little Learnable Signal

After training (75 % training / 25 % test data), the neural network is **not better than a simple baseline** that always predicts the average:

| | MSE on the test data |
|---|---|
| neural network | 1.40 |
| baseline (always the average, 1.34 near-accidents/h) | 1.37 |

The correlations between the near-accidents and every feature (light, water, temperature, traffic, wind, speed limit) are close to 0 (|r| < 0.06). The data contain almost no relationship that a model could learn. Consequences:

- The model predicts about 1.0–1.7 near-accidents/h for every situation – almost always > 1.
- When it is dark or there is black-ice risk, the WeatherLightDecider therefore usually ends with **30 km/h + operator warning** (decision K). The system is safe, but in practice too restrictive.
- 30 km/h never occurs in the training data (lowest limit: 40 km/h), so the prediction for 30 km/h is an **extrapolation**.
- **Lesson learned:** before deploying a model, compare it with a baseline. Here, more and better data (other months, more sensors) are needed before the neural network adds value; until then the operator (human-in-the-loop) must review the limits.

---

## AI Usage and Reflection

**Model:** Claude Opus 5.5 (medium). The code was generated with AI ("vibe coding" is allowed in the course) following my architecture and decisions; I defined the components, rules and test cases. The AI found the "little learnable signal" result by comparing the model with a baseline – an important evaluation step for any ML component.
