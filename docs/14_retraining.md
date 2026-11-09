# Exercise 15: Retraining? – Speed Limit

**Source:** Case_Study_Speed_Limit_V220.pptx, slide 19  
**Task:** *Analyze SensorReadings.csv for the year after the training year and decide whether it is necessary to retrain the neural network.*

[← back to README](../README.md)

---

## Method

The analysis is code, so it can be repeated every year: `python -m src.retraining_analyzer` (`src/retraining_analyzer.py`).
Year N+1 goes through **exactly the same pipeline** as the training data (reader → cleaner → feature builder → labeler → normalizer, decision 19). Then four questions are checked:

| # | Question | How |
|---|---|---|
| 1 | Are there new data errors? | cleaning report of both years |
| 2 | **Data drift:** have the inputs changed? | mean and standard deviation of every feature; drift = mean shifts by more than 0.5 standard deviations |
| 3 | **Label drift:** have the near-accidents changed? | average near-accidents per hour |
| 4 | **Performance:** does the year-N model still work? | MSE of the year-N model on year N+1, compared with the baseline (always the average) |

In addition: an experiment with retrained models, and the impact on the displayed speed limits.

## Results

### 1. Data quality

| | Year N | Year N+1 |
|---|---|---|
| sensor readings | 12,648 (with header row) | 12,647 + **no header row** (handled by the SensorDataReader) |
| implausible / missing values | 0 / 0 | 0 / 0 |
| accident records | 997 → 996 (1 empty row) | 844 → 843 (1 empty row) |
| accidents at hour 24 converted | 44 | 31 |

New error: the N+1 readings file has **no header row**. The SensorDataReader recognizes this and uses the column names of year N.

### 2. Data drift: none – the readings are identical

**The sensor readings of year N+1 are identical to year N** – every value, hour by hour (only the header row is missing). Therefore every feature shifts by exactly 0.0 standard deviations: **no data drift**.

| Feature | Mean N | Mean N+1 | Shift (std) |
|---|---|---|---|
| light (lux) | 28,288 | 28,288 | 0.0 |
| water (µm) | 262 | 262 | 0.0 |
| temperature (°C) | −3.5 | −3.5 | 0.0 |
| traffic (cars/s) | 15.6 | 15.6 | 0.0 |
| wind strength (km/h) | 17.9 | 17.9 | 0.0 |
| speed limit (km/h) | 69.2 | 69.2 | 0.0 |

This is unusual for real sensors (a second January never has exactly the same weather) → **question to the data owner:** is the file a copy of year N by mistake?

### 3. Label drift: yes

| | Year N | Year N+1 |
|---|---|---|
| average near-accidents per hour | 1.34 | 1.13 (**−15.6 %**) |

Important observation: the weather was identical, but the number of near-accidents per hour in N and N+1 is **not related** (correlation 0.004). The correlation of every feature with the near-accidents stays close to 0 (|r| ≤ 0.10). The near-accidents behave almost like random noise – the same finding as in exercise 14.

### 4. Performance of the year-N model on N+1

| | MSE |
|---|---|
| year-N model on year N (its own test data) | 1.40 |
| year-N model on year N+1 | 1.07 |
| baseline on year N+1 (always the year-N average) | 1.07 |

The year-N model is not worse than before (so no performance trigger), but it is **still not better than the baseline**, and it predicts **too high**: on average 1.34 near-accidents/h, while N+1 only has 1.13.

### 5. Experiment: would a retrained model be better?

| Retrained on | Test MSE | Baseline MSE |
|---|---|---|
| year N+1 only | 0.987 | 0.979 |
| years N + N+1 | 1.281 | 1.265 |

No retrained model beats the baseline either – retraining cannot create a signal that is not in the data.

### 6. Impact on the speed limits

Speed limit chosen by the WeatherLightDecider in the 389 dark / black-ice hours of year N+1:

| Limit | Year-N model | Year-N+1 model |
|---|---|---|
| 80 | 0 | 5 |
| 70 | 0 | 70 |
| 60 | 0 | 126 |
| 50 | 5 | 84 |
| 40 | 110 | 58 |
| 30 (+ warning, decision K) | **274 (70 %)** | **46 (12 %)** |

The year-N model expects too many near-accidents, so in 70 % of the risk hours it ends with the emergency value 30 km/h + operator warning. The retrained model fits the lower accident level of N+1 and chooses realistic limits (mostly 50–70 km/h).

## Decision L: Retrain on Year N+1

Options:

| | Option | Trade-off |
|---|---|---|
| a | retrain on N + N+1 | twice as much data, but the average (1.23) still too high for the current situation |
| b | do not retrain, only set monitoring triggers and ask the data owner | no new model to approve, but the over-cautious 30 km/h decisions stay |
| **c** | **retrain on N+1 only** ✔ | the model learns the **current** accident level; half the data is not used |

**Decision: c – the neural network is retrained on year N+1.**

**Reasons:**
- The **label drift** trigger is reached (−15.6 % > 10 %): the situation on the road has changed, and the year-N model systematically overestimates the risk.
- The newest data describe the current situation best. Because the readings of N and N+1 are identical, combining both years would not add new weather situations – only two different accident levels for the same hours.
- **Measurable effect:** 30 km/h + warning drops from 70 % to 12 % of the risk hours – fewer unnecessary slowdowns and fewer warnings (less alarm fatigue for the operator, exercise 10).

**Limits (honest assessment):**
- Retraining does **not** solve the main problem: the model is still not better than the baseline (0.987 vs. 0.979). The near-accidents can hardly be predicted from these sensors.
- Lower limits are chosen less often – this is acceptable because the human-in-the-loop (decision 9), the output guardrail and the decision log stay in place.

**Follow-up actions:**
1. **Ask the data owner:** are the N+1 readings a copy of year N? Are near-accidents the right label (oracle problem)?
2. **Monitoring triggers** for every new data year (in `src/retraining_analyzer.py`): retrain when
   - a feature mean shifts by more than 0.5 standard deviations (data drift), or
   - the average near-accidents per hour changes by more than 10 % (label drift), or
   - the MSE on new data is more than 10 % worse than the test MSE (performance).
3. Collect data from **other months** – the model is still only valid for January (decision 12).

## Implementation

| Change | File |
|---|---|
| training data switched to year N+1 (one line, decision L) | `src/config.py` (`TRAINING_READINGS_FILE`, `TRAINING_ACCIDENTS_FILE`) |
| the model stores which data it was trained on; `run.py` retrains automatically if the saved model was trained on other data | `src/near_accident_model.py`, `run.py` |
| analysis and monitoring triggers | `src/retraining_analyzer.py` |
| the dashboard shows the training year of the model | `src/operator_dashboard.py` |

New production model: trained on 558 hours of year N+1, test MSE 0.987, baseline 0.979.

---

## AI Usage and Reflection

**Model:** Claude Opus 5.5 (medium). The AI wrote the analysis code and found that the N+1 readings are identical to year N. It recommended option b (no retraining) because retraining does not beat the baseline; I chose option c, and the impact analysis (30 km/h decisions dropping from 70 % to 12 %) showed that retraining still has a practical benefit. Lesson: "Is the model better than the baseline?" and "Do the decisions get better?" are two different questions – a retraining decision needs both.
