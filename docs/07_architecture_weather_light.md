# Exercise 8: Architecture – Weather and Light Part

**ExID:** SpeedLimit21  
**Source:** SE4AI_Architecture_of_Machine_Learning_Powered_Applications_V707.pdf, slide 97 (PDF page 67)  
**Task:** *Design an architecture for the part of the SpeedLimit software that is about reducing the speed limit because of the weather and the light. Be aware that the software uses a neural network that needs training, so there is a training phase and a production phase. Give each component an appropriate name and a one-sentence description. Visualize the architecture appropriately. Explain how the components cooperate to turn the sensor readings and other input into a speed limit.*

[← back to README](../README.md)

---

## Components

| Component | Description | Knowledge (form) | Phase |
|---|---|---|---|
| **TrainingController** | starts and coordinates a training run | sequence of training steps (code) | training |
| **ProductionController** | triggers a new decision every hour when new sensor readings arrive | schedule (code) | production |
| **SensorDataReader** | reads the raw sensor readings and the sensor and type lists | file/sensor formats (code) | both |
| **AccidentDataReader** | reads the raw accident records | file format (code) | training |
| **DataCleaner** | trims codes, corrects units, maps the T sensors, converts hour 24, deletes the empty accident row, imputes failed sensors | cleaning rules (code) | both |
| **FeatureBuilder** | builds one row per hour: hourly averages per sensor type, isDark, blackIceRisk | feature definitions (code) | both |
| **FeatureNormalizer** | scales all features into 0–1 using the ranges from SensorTypes | min/max ranges | both |
| **NearAccidentLabeler** | counts the near-accidents per hour (the label) | counting rule (code) | training |
| **NearAccidentModel** | neural network that predicts the number of near-accidents per hour; can be trained and saved | NN parameters | both |
| **WeatherLightDecider** | if isDark or blackIceRisk: asks the model for each allowed limit and picks the highest one with prediction ≤ 1; otherwise 80 km/h | decision rules REQ1/REQ3 (code) | production |
| **OutputGuardrail** | lets only limits from {80, 70, 60, 50, 40, 30} (≤ 80) through to the sign | allowed values (code) | production |
| **FallbackHandler** | applies the 60 km/h fallback when no valid decision is possible | fallback rules (code) | production |
| **SignDisplay** | shows the limit on the overhead sign | sign protocol (code) | production |
| **DecisionLogKeeper** | stores every decision, fallback and override with inputs, output and model version | logs (database) | production |
| **OperatorDashboard** | shows the decisions to the control-centre operator and lets them override | display logic (code) | production |

Re-use in inference: SensorDataReader, DataCleaner, FeatureBuilder, FeatureNormalizer and NearAccidentModel are used in **both** phases, so the network gets exactly the same kind of data in production as in training.

---

## Training Phase

![Training phase](images/07_architecture_training.png)

| Arrow («use») | Rationale |
|---|---|
| TrainingController → NearAccidentModel | to train the model with features and labels and save it |
| TrainingController → FeatureNormalizer | to get the finished, normalized features |
| TrainingController → NearAccidentLabeler | to get the labels (near-accidents per hour) |
| FeatureNormalizer → FeatureBuilder | to get the hourly rows it scales |
| FeatureBuilder → DataCleaner | to get cleaned sensor readings |
| NearAccidentLabeler → DataCleaner | to get cleaned accident records (hour 24 converted, empty row deleted) |
| DataCleaner → SensorDataReader | to get the raw sensor readings |
| DataCleaner → AccidentDataReader | to get the raw accident records |

The labels come from the accident recording system (oracle: "non-AI software systems"), so no manual labeling is needed.

## Production Phase

![Production phase](images/07_architecture_production.png)

| Arrow («use») | Rationale |
|---|---|
| ProductionController → FeatureNormalizer | to get the normalized features |
| ProductionController → FeatureBuilder | to get the unnormalized flags isDark / blackIceRisk |
| ProductionController → WeatherLightDecider | to pass features and flags and get a proposed limit |
| ProductionController → OutputGuardrail | to validate the proposed limit |
| ProductionController → FallbackHandler | when the guardrail rejects a value or a sensor type fails completely |
| ProductionController → DecisionLogKeeper | to log every decision (inputs, output, model version) |
| WeatherLightDecider → NearAccidentModel | to predict the near-accidents for each allowed limit |
| FeatureNormalizer → FeatureBuilder → DataCleaner → SensorDataReader | same pipeline as in training |
| FallbackHandler → OutputGuardrail | the 60 km/h fallback also passes the guardrail |
| FallbackHandler → DecisionLogKeeper | to log the fallback and alert the operator |
| OperatorDashboard → OutputGuardrail | to validate overrides |
| OperatorDashboard → DecisionLogKeeper | to read decisions and log every override |
| OutputGuardrail → SignDisplay | so that only validated limits are shown |

**Cycle check:** no cycles – every arrow points "downwards" from the controllers/dashboard to the keepers, readers and the sign.

---

## How the Components Cooperate (production, every hour)

1. The **ProductionController** is triggered when new sensor readings arrive.
2. It gets the hourly row: **SensorDataReader** → **DataCleaner** (incl. imputation of failed sensors) → **FeatureBuilder** (isDark, blackIceRisk) → **FeatureNormalizer**.
3. It passes features and flags to the **WeatherLightDecider**:
   - not dark and no black-ice risk → 80 km/h (REQ3);
   - otherwise it asks the **NearAccidentModel** for each allowed limit (80, 70, …, 30) and chooses the highest limit with a prediction ≤ 1 near-accident per hour (REQ1).
4. The **OutputGuardrail** checks the proposed limit and passes it to the **SignDisplay**.
5. If no valid decision is possible (guardrail rejects, all sensors of one type failed), the **FallbackHandler** applies 60 km/h, which also passes the guardrail.
6. Every decision and fallback is stored by the **DecisionLogKeeper**; the **OperatorDashboard** shows them, and operator overrides also pass the guardrail and are logged.

## Design Decisions and Principles

| Decision | Principle |
|---|---|
| Same cleaning and feature components in training and production | re-use in inference |
| Rules (WeatherLightDecider) separate from the model (NearAccidentModel) | separate models from business logic |
| Every limit passes the OutputGuardrail before reaching the sign | output guardrail ("you can't hand the output of inference directly to the user") |
| Fallback in its own component | separate normal processing from exception handling |
| Pipeline: each step only uses the previous one | low coupling, no cycles (ADP) |

**Open point for later:** an operator override must take precedence over the next hourly automatic decision. The ProductionController therefore has to check for an active override (e.g. in the DecisionLogKeeper) before applying a new automatic limit.

---

## AI Usage and Reflection

**Model:** Claude Opus 5.5 (medium), used as a tutor.

The AI proposed the component list with descriptions; I designed the «use» relationships myself in draw.io for both phases. In the training phase I first missed the arrow to the NearAccidentLabeler (nobody used it), which the AI pointed out. The production phase was complete and cycle-free on the first attempt.

**Which parts suit AI?** Proposing a component list and checking the diagram against the principles. **Which parts need me?** Deciding who may use whom, and understanding the flow well enough to explain it.
