# Exercise 16: Main Home Exercise – Full Implementation

**Source:** SE4AI_Introduction_V720.pdf, slide 30 (ExID: SpeedLimit21)  
**Task:** *Implement the SpeedLimit project (vibe coding allowed). The implementation should cover both the training stage (set up a neural network and train it with the provided data after cleaning and transforming it) and the operational stage (the speed limit is set on a regular basis; instead of sensors, a GUI is used to enter parameters like the temperature). Minimum viable product (MVP), no high-performance deployment needed.*

[← back to README](../README.md)

---

## How to Run

```bash
python run.py                       # trains the model if needed, then opens the operator dashboard
python run.py --train               # retrain the model
python -m src.retraining_analyzer   # retraining analysis (exercise 15)
python -m pytest                    # 41 automated tests
```

The LLM runs locally and for free via Ollama (`ollama pull llama3.2:3b`, decision 26). Details: README, section 6.

## Training Stage

| Step | Component (file) | Exercise |
|---|---|---|
| read CSV files (with and without header row) | `SensorDataReader`, `AccidentDataReader` | 5, 14 |
| repair data errors | `DataCleaner` | 5, 6, 14 |
| hourly features + isDark + blackIceRisk | `FeatureBuilder` | 7 |
| label: near-accidents per hour | `NearAccidentLabeler` | 5 |
| min-max normalization | `FeatureNormalizer` | 6 |
| train + evaluate (test data, baseline) + save | `NearAccidentModel`, `TrainingController` | 8, 14 |
| retraining check (drift, performance, monitoring triggers) | `RetrainingAnalyzer` | 15 |

**Neural network:** multi-layer perceptron (scikit-learn `MLPRegressor`), 8 inputs, two hidden layers (16 and 8 neurons), output = predicted near-accidents per hour. 75 % training / 25 % test data, early stopping, fixed random seed (reproducible). Since decision 27 the production model is trained on year N+1.

## Operational Stage

One click on *Run decision* = one hourly cycle of the `ProductionController` (sequence diagram, exercise 11):

1. **Override check:** an active operator override wins (decision log + guardrail still apply).
2. **Cleaning and features:** the GUI values go through the same `DataCleaner` and `FeatureBuilder` as in training (decision 19 – re-use in inference).
3. **WeatherLightDecider:** not dark and no black ice → 80 km/h; otherwise the highest limit with ≤ 1 predicted near-accident/h; no safe limit → 30 km/h + warning (decision K).
4. **AirQualityDecider:** manual values or live Open-Meteo API → fixed prompt v3 → local LLM → strict `LLMResponseValidator` (decision 25).
5. **Human-in-the-loop:** every LLM reduction must be approved by the operator (Yes / No / Cancel = more cautious value applies; decision 9).
6. **SpeedLimitCombiner:** the lower proposal wins (decision 21).
7. **OutputGuardrail:** only 80/70/60/50/40/30 reaches the sign (decision 20).
8. **DecisionLogKeeper:** every decision is logged in a tamper-evident hash chain (decision 8).

Any failure (missing sensor type, API/LLM error, invalid answer) → **FallbackHandler: 60 km/h** (never higher than the current limit) + operator alert (decision 23).

## Architecture → Code

Every component of the architecture (exercises 8 and 9) is **one Python file** in `src/`. Only the `ProductionController` and the `TrainingController` know the order of the steps; all thresholds and decisions are constants in `src/config.py`, so a change request changes one line (e.g. LLM provider, training year, fallback limit).

![Full architecture](images/08_architecture_full_production.png)

## GUI (Operator Dashboard, Tkinter)

| Area | Function |
|---|---|
| 1. Sensor values | enter light, water, temperature, traffic, wind – or load an hour from the January data |
| 2. Air quality | manual values or live API (Open-Meteo, Vienna) |
| 3. Decision trace | every step of the cycle incl. the model predictions per limit |
| 4. Decision log | latest entries + hash-chain integrity check |
| Overhead sign | the displayed limit (SignDisplay) + warnings |
| Operator override | set / clear a manual limit |

Example run (dark night, PM10 95, NO2 120): the LLM proposes 60 km/h, the operator approves, the WeatherLightDecider finds no safe limit (30 km/h + warning), the combiner chooses min(30, 60) = 30.

![Approval dialog](images/15_dashboard_approval.png)

![Decision trace and sign](images/15_dashboard_result.png)

*(Screenshots taken with the year-N model, before retraining.)*

## Tests

41 automated tests (`pytest`), named after the test-case IDs of exercises 9, 12 and 13, e.g.:

| Test case | What is checked |
|---|---|
| WLD-1 … WLD-5 | router logic incl. boundary values (exactly 1.0 is safe, 1.001 is not, no safe limit → 30 + warning) |
| FB-2, FB-3/4 | boundary values isDark (0.49 / 0.5 lux) and blackIceRisk (1000 / 1001 µm, 0 / −1 °C) |
| LRV, AQD-3 | only exactly one allowed number is accepted; "65" or free text → no proposal |
| APB-3 | no personal data (licence plate) in the prompt |
| PC-2 … PC-4 | sequence-diagram example, missing sensor type → fallback, active override wins |
| FH-4, OG, SLC | fallback never raises the limit, guardrail, combiner |
| DLK-4 | manipulated log entry is detected |

The model and the LLM are replaced by **stubs** in the tests, so the tests are deterministic and need no network.

## Lessons Learned

1. **Compare the model with a baseline.** The neural network is not better than "always predict the average" – the data contain almost no learnable signal (exercise 14). Without the baseline this would have stayed unnoticed.
2. **Guardrails make an uncertain model safe to use.** Allowed values, fallback, human approval and the log keep the system safe even though the model is weak.
3. **The LLM is the least trustworthy component** – temperature 0, a JSON schema with only the allowed values, a strict validator and human approval are layered (defense in depth).
4. **Architecture pays off in change.** Switching from the paid Anthropic API to a free local LLM only changed the `LLMClient` and one line in `config.py`; switching the training year only changed one line.
5. **Retraining needs two questions:** is the new model better than the baseline, and do the *decisions* get better? (exercise 15)
6. **Data have to be questioned:** identical sensor files for two years, ambiguous sensor codes, hour 24 – talk to the data owner instead of guessing.

---

## AI Usage and Reflection

**Model:** Claude Opus 5.5 (medium), "vibe coding" as allowed in the task. I specified the architecture, the components, all decisions (A–L, 1–27) and the test cases in the earlier exercises; the AI wrote the code along this specification and the tests along my test cases. I tested the application myself on my computer (training, dashboard, LLM approval, override, log).

**Reflection:** the AI was very good at turning the specification into code and at finding data problems (identical N+1 file, model vs. baseline). It also made mistakes that only showed up when running the program on my computer (an API parameter the installed library no longer supported, VS Code starting the wrong Python version) – end-to-end responsibility means running and checking everything yourself.
