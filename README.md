# SpeedLimit – Adaptive Highway Speed Limit

Portfolio project for the course **Software Engineering for AI (SEA1)**
Author: Jessica Vanessa Iozo

**Status:** complete – all 16 exercises done, application running (training + operator dashboard with local LLM), 41 automated tests passing. Last updated: 9 November 2026.

## 1. Project Overview

A highway operator company keeps records of the current speed limit, weather, lighting conditions and accident history (including near-accidents). The SpeedLimit system sets the speed limit automatically:

| Situation | Component | Decision |
|---|---|---|
| Dark (illuminance < 500 millilux) or danger of black ice (water > 1000 µm and temperature < 0 °C) | Neural network (Software 2.0) | By how much to reduce the speed limit (goal: on average at most one near-accident per hour) |
| Poor air quality (queried via API) | LLM (Software 3.0) | Whether and by how much to reduce the speed limit |
| None of the above | Classic code (Software 1.0) | Speed limit stays at 80 km/h |

## 2. Working Method

The course rule says that, **by default**, every exercise is done three times (Introduction, slide 27):

1. without AI
2. with AI, using an initial prompt
3. with AI, using an improved prompt

How this was applied:

| Exercises | Documentation |
|---|---|
| 2, 3, 4, 10, 12, 13 (stakeholders, EU AI Act, non-functional requirements, human-in-the-loop, test cases for the router and the LLM component) | **all three runs**, with prompts, model and a reflection on the quality differences |
| 5 (data preparation) | run 1 without AI, then the final result with AI support |
| 6–9, 11, 14–16 (data, architecture, sequence diagram, development, retraining, implementation) | the **final result and my decisions** (with the options I compared), followed by an **"AI Usage and Reflection"** section (model, how the AI was used, what it did well and badly) |

For the later exercises the decisions are the main result: the AI proposed options and wrote code, I decided between the options (decisions A–L, 1–27) and checked the result. The end-to-end responsibility for every result is mine.

## 3. Exercises

| # | Exercise | ExID | Documentation | Status |
|---|---|---|---|---|
| 1 | Familiarize yourself with the SpeedLimit project | – | – | done |
| 2 | Stakeholder identification | SpeedLimit01 | [docs/01_stakeholders.md](docs/01_stakeholders.md) | done |
| 3 | EU AI Act | SpeedLimit04 | [docs/02_eu_ai_act.md](docs/02_eu_ai_act.md) | done |
| 4 | Non-functional requirements | SpeedLimit07 | [docs/03_non_functional_requirements.md](docs/03_non_functional_requirements.md) | done |
| 5 | Data preparation | – | [docs/04_data_preparation.md](docs/04_data_preparation.md) | done |
| 6 | Data cleaning | – | [docs/05_data_cleaning.md](docs/05_data_cleaning.md) | done |
| 7 | Feature engineering | – | [docs/06_feature_engineering.md](docs/06_feature_engineering.md) | done |
| 8 | Architecture (weather and light) | SpeedLimit21 | [docs/07_architecture_weather_light.md](docs/07_architecture_weather_light.md) | done |
| 9 | Full architecture | SpeedLimit21 | [docs/08_full_architecture.md](docs/08_full_architecture.md) | done |
| 10 | Human-in-the-loop | SpeedLimit32b | [docs/09_human_in_the_loop.md](docs/09_human_in_the_loop.md) | done |
| 11 | Sequence diagram | – | [docs/10_sequence_diagram.md](docs/10_sequence_diagram.md) | done |
| 12 | Test cases: router component | SpeedLimit10b | [docs/11_test_cases_router.md](docs/11_test_cases_router.md) | done |
| 13 | Test cases: LLM air-quality component | SpeedLimit10c | [docs/12_test_cases_llm.md](docs/12_test_cases_llm.md) | done |
| 14 | Development: data repair and transformation | – | [docs/13_development.md](docs/13_development.md) | done |
| 15 | Retraining analysis | – | [docs/14_retraining.md](docs/14_retraining.md) | done |
| 16 | Main exercise: full implementation | SpeedLimit21 | [docs/15_implementation.md](docs/15_implementation.md), code in `src/`, `run.py` | done |

## 4. Project Decisions

*(collected from the exercises, with a link to where each decision was made)*

| # | Decision | Reason | Source |
|---|---|---|---|
| 1 | Licence plates are removed from the training data | Not needed for the prediction; GDPR data minimisation | [Exercise 3](docs/02_eu_ai_act.md) |
| 2 | The system is treated as a high-risk AI system (EU AI Act, Annex III point 2) | Safety component in road traffic management | [Exercise 3](docs/02_eu_ai_act.md) |
| 3 | LLM output is restricted to a fixed range of allowed reductions | LLMs are non-deterministic and can hallucinate | [Exercise 3](docs/02_eu_ai_act.md) |
| 4 | On any component failure, a conservative fallback limit applies; the limit is never raised automatically | Fail-safe behaviour for a safety-critical system | [Exercise 3](docs/02_eu_ai_act.md) |
| 5 | Displayed limits are restricted to {80, 70, 60, 50, 40, 30} km/h | Bounded outputs, however the NN or LLM behaves | [Exercise 4](docs/03_non_functional_requirements.md) |
| 6 | Fallback limit of 60 km/h when REQ1 conditions are met but no valid decision is available | Conservative fail-safe | [Exercise 4](docs/03_non_functional_requirements.md) |
| 7 | LLM calls use temperature 0 and a fixed, versioned prompt; invalid answers are rejected | LLMs are non-deterministic | [Exercise 4](docs/03_non_functional_requirements.md) |
| 8 | Decision logs are kept for at least 3 years | Speeding fines must remain legally verifiable | [Exercise 4](docs/03_non_functional_requirements.md) |
| 9 | Every LLM reduction is approved by an operator; NN decisions are only monitored (on-the-loop) | Hourly rhythm makes LLM approval feasible; approving everything causes automation bias | [Exercise 10](docs/09_human_in_the_loop.md) |
| 10 | T sensors are assigned by their values: 15, 18, 19 = temperature, 16 = traffic (until the data owner confirms) | Code "T" is used twice; without temperature no black-ice detection | [Exercise 5](docs/04_data_preparation.md) |
| 11 | Accident hour 24 = hour 0 of the next day | Accidents use hours 1–24, readings 0–23 | [Exercise 5](docs/04_data_preparation.md) |
| 12 | The model is only valid for winter conditions (training data: January only, now of year N+1, decision 27) | Data limitation; retraining needed for other seasons | [Exercise 5](docs/04_data_preparation.md) |
| 13 | Air pressure is not used (sensor 17 has no readings) | No data available | [Exercise 5](docs/04_data_preparation.md) |
| 14 | The NN predicts the number of near-accidents per hour (input: light, water, temperature, traffic, wind strength, speed limit); the decider chooses the highest limit with a prediction ≤ 1 | No "correct" speed limit in the data; REQ1 is about an average | [Exercise 5](docs/04_data_preparation.md) |
| 15 | The NN is trained on all hours; the router decides when it is asked | More training data; rules and model separated | [Exercise 5](docs/04_data_preparation.md) |
| 16 | Failed sensor: average of other sensors of the same type → last valid value (< 1 h old) → fallback 60 km/h; all sensors of one type failed: fallback + operator alert | Current values are safer than old ones; the NN needs all inputs | [Exercise 6](docs/05_data_cleaning.md) |
| 17 | Features are min-max normalized with the ranges from SensorTypes.csv | The NN needs small numbers; the schema defines the ranges | [Exercise 6](docs/05_data_cleaning.md) |
| 18 | Derived features isDark (light < 0.5 lux) and blackIceRisk (water > 1000 µm and temperature < 0 °C) are added; raw values are kept | Encode SPEC1/SPEC2 directly; normalization hides darkness; raw values keep detail | [Exercise 7](docs/06_feature_engineering.md) |
| 19 | The same cleaning and feature components are used in training and production | Re-use in inference: the NN gets the same kind of data it was trained on | [Exercise 8](docs/07_architecture_weather_light.md) |
| 20 | Every speed limit (also fallback and overrides) passes the OutputGuardrail before reaching the sign | Output guardrail; NFR1 | [Exercise 8](docs/07_architecture_weather_light.md) |
| 21 | The combiner takes the lower of the weather/light and air-quality proposals | The more critical condition decides; averages are not allowed values | [Exercise 9](docs/08_full_architecture.md) |
| 22 | LLM answer path: validator → operator approval → combiner → output guardrail | Operator only sees valid proposals; defense in depth | [Exercise 9](docs/08_full_architecture.md) |
| 23 | Any failure (incl. only API/LLM) → 60 km/h fallback | Simplest and most cautious rule (trade-off: unnecessary slowdowns when only the LLM fails) | [Exercise 9](docs/08_full_architecture.md) |
| 24 | If no limit is safe (prediction > 1 even at 30 km/h): set 30 km/h and warn the operator | The 60 km/h fallback would be less safe; not a technical failure | [Exercise 9](docs/08_full_architecture.md) |
| 25 | The LLMResponseValidator is strict: only exactly one allowed number (after trimming) is accepted | Extra text means something changed; guessing numbers from text is error-prone | [Exercise 9](docs/08_full_architecture.md) |
| 26 | The LLM runs locally via Ollama (Llama 3.2, 3B) with temperature 0 and a JSON schema that only allows the allowed limits (structured output); the Anthropic API stays as an optional provider in `config.py` | Free, no API key, data never leave the computer; the provider can be swapped in one line because only the LLMClient talks to the LLM | [Exercise 16](docs/15_implementation.md) |
| 27 | The neural network is retrained on year N+1; retraining is checked every year with monitoring triggers (data drift > 0.5 std, label drift > 10 %, MSE > 10 % worse) | Label drift −15.6 %: the year-N model overestimated the risk (30 km/h in 70 % of the risk hours, after retraining 12 %); the N+1 readings are identical to year N → question to the data owner | [Exercise 15](docs/14_retraining.md) |

## 5. Repository Structure

The code mirrors the architecture (exercises 8 and 9): one Python file per component.

```
speed-limit-project/
├── README.md                ← this file
├── run.py                   ← starts the program
├── requirements.txt         ← Python packages
├── docs/                    ← one file per exercise (runs, decisions, diagrams)
├── data/                    ← case-study data (CSV) of year N and N+1; data/processed/ = cleaned hourly tables;
│                              data/DataCleaning_and_Errors/ = my manual inspection of the year-N files (Excel)
├── src/
│   ├── config.py            ← all project decisions as constants (limits, thresholds, ranges, LLM settings)
│   ├── sensor_data_reader.py, accident_data_reader.py
│   ├── data_cleaner.py, feature_builder.py, feature_normalizer.py, near_accident_labeler.py
│   ├── data_pipeline.py     ← helper that chains reader → cleaner → feature builder (same in training and production)
│   ├── near_accident_model.py, training_controller.py
│   ├── retraining_analyzer.py ← compares year N and N+1, monitoring triggers (exercise 15)
│   ├── weather_light_decider.py
│   ├── air_quality_decider.py, air_quality_api_client.py, air_quality_prompt_builder.py,
│   │   llm_client.py, llm_response_validator.py
│   ├── speed_limit_combiner.py, output_guardrail.py, fallback_handler.py
│   ├── decision_log_keeper.py, production_controller.py
│   └── operator_dashboard.py ← Tkinter GUI incl. the SignDisplay
└── tests/                   ← automated tests (pytest), IDs match docs/08_full_architecture.md
```

## 6. How to Run the Program

**Requirements:** Python 3.10+ with Tkinter (e.g. Anaconda) and [Ollama](https://ollama.com) for the local LLM (free, no API key).

```bash
# 1. install the packages (once)
pip install -r requirements.txt

# 2. install Ollama (once) and download the local LLM (~2 GB, once)
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3.2:3b

# 3. start: trains the neural network if no model exists yet, then opens the dashboard
#    (the Ollama app must be running)
python run.py

# optional
python run.py --train      # retrain the model
python -m src.retraining_analyzer   # retraining analysis year N vs. N+1
python -m pytest           # run the automated tests
```

*Optional: Claude instead of the local LLM.* Set `LLM_PROVIDER = "anthropic"` in `src/config.py` and the environment variable `ANTHROPIC_API_KEY` (paid API; the key is never stored in the code). If the LLM is not reachable, the system uses the 60 km/h fallback (decision 23).

**Using the dashboard:** enter the sensor values of one hour (or load an hour from the January data), choose manual or live air-quality values, click *Run decision*. Every step is shown in the decision trace; LLM reductions must be approved by the operator; every decision is logged (tamper-evident hash chain).
