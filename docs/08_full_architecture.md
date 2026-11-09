# Exercise 9: Full Architecture

**ExID:** SpeedLimit21  
**Source:** SE4AI_Architectural_Quality_V702.pdf, slide 229 (PDF page 22)  
**Task:** *Design an architecture for the SpeedLimit software (training phase and production phase). Give each component an appropriate name and a one-sentence description. Visualize the architecture appropriately. Explain how the components cooperate to turn the sensor readings and other input into a speed limit. Write five test cases for each of your components. Explain what components would need to be adapted how if the following change requests arrived: (1) Some temperature sensors return Fahrenheit instead of Celsius. (2) Only skidding counts as a near-accident. (3) Electric cars are exempt from a speed limit caused by bad air quality.*

[← back to README](../README.md)

---

## Part 1: Architecture

The full architecture extends the weather/light architecture from [exercise 8](07_architecture_weather_light.md) with the air-quality part (REQ2, LLM). The **training phase is unchanged** (the LLM is not trained by us) – see exercise 8.

### Production Phase

![Full architecture, production phase](images/08_architecture_full_production.png)

### Components

Components from exercise 8: ProductionController, SensorDataReader, DataCleaner, FeatureBuilder, FeatureNormalizer, NearAccidentModel, WeatherLightDecider, OutputGuardrail, FallbackHandler, SignDisplay, DecisionLogKeeper, OperatorDashboard (see [exercise 8](07_architecture_weather_light.md)).

New components:

| Component | Description | Knowledge (form) |
|---|---|---|
| **AirQualityDecider** | coordinates the LLM part: gets the air-quality forecast, builds the prompt, gets and validates the LLM answer, and proposes a limit (REQ2) | decision rules REQ2 (code) |
| **AirQualityApiClient** | fetches the current air-quality forecast from the external API (30 s timeout, ≤ 2 retries) | API format (code) |
| **AirQualityPromptBuilder** | builds the fixed, versioned prompt from the air-quality values only (no personal data) | prompt template |
| **LLMClient** | sends the prompt to the external LLM (temperature 0) and returns the raw answer (timeout, retries) | API format (code) |
| **LLMResponseValidator** | parses the LLM answer and rejects anything that is not an allowed reduction | allowed answers (code) |
| **SpeedLimitCombiner** | combines the weather/light proposal and the approved air-quality proposal into one limit: the lower limit wins | combination rule (code) |

Changed component: **OperatorDashboard** now also approves LLM reductions (human-in-the-loop, decision 9).

### New «use» relationships

| Arrow («use») | Rationale |
|---|---|
| ProductionController → AirQualityDecider | to get the validated air-quality proposal |
| AirQualityDecider → AirQualityApiClient | to get the air-quality forecast |
| AirQualityDecider → AirQualityPromptBuilder | to build the prompt |
| AirQualityDecider → LLMClient | to get the raw LLM answer |
| AirQualityDecider → LLMResponseValidator | to reject anything that is not an allowed reduction |
| ProductionController → OperatorDashboard | to get the operator's approval of the LLM reduction (no answer within 15 min → the more cautious value) |
| ProductionController → SpeedLimitCombiner | to combine both proposals into one limit |
| ProductionController → OutputGuardrail | to validate the combined limit |
| ProductionController → FallbackHandler | when the guardrail rejects, a sensor type fails, or the API/LLM fails after retries |

**Cycle check:** no cycles – all arrows point from the controller/dashboard towards deciders, clients, keepers and the sign.

### How the Components Cooperate (production, every hour)

1. **ProductionController** is triggered by new sensor readings.
2. **Weather/light path** (as in exercise 8): SensorDataReader → DataCleaner → FeatureBuilder → FeatureNormalizer → **WeatherLightDecider** (uses NearAccidentModel) → weather/light proposal.
3. **Air-quality path:** **AirQualityDecider** → AirQualityApiClient (forecast) → AirQualityPromptBuilder (prompt with air-quality values only) → LLMClient (temperature 0) → **LLMResponseValidator** → air-quality proposal.
4. **Operator approval** of the LLM reduction via the **OperatorDashboard**; no answer within 15 min → the more cautious value applies.
5. **SpeedLimitCombiner:** the lower of the two proposals wins.
6. **OutputGuardrail** checks the final limit → **SignDisplay**.
7. Any failure (guardrail rejects, sensor type fails, API/LLM fails after retries) → **FallbackHandler**: 60 km/h (also passes the guardrail) + operator alert.
8. **DecisionLogKeeper** stores every decision with inputs, output, model and prompt version, approval and overrides.

### Design Decisions

| Decision | Reason |
|---|---|
| **H:** the combiner takes the **lower** limit | the more critical condition decides; an average would not be an allowed value |
| **I:** LLM answer path: validator → operator approval → combiner → output guardrail | the operator only sees valid proposals (less automation bias); two technical checks plus a human ("defense in depth") |
| **J:** any failure (also only the API/LLM) → 60 km/h fallback | the simplest and most cautious rule; *trade-off:* if the LLM part fails, the limit drops to 60 km/h even when weather and light would allow 80 |
| ProductionController as orchestrator with many arrows | its only job is to call the steps in the right order; the other components do not know each other (loose coupling between them) |

---

## Part 2: Test Cases

Each test case: ID, input (incl. state), expected result. Techniques: equivalence classes, boundary values, negative tests (invalid input), failure cases. The test cases can be written before the code exists (test-driven / evaluation-driven development).

### Core components (written by myself)

#### WeatherLightDecider

The NearAccidentModel is replaced by a **stub** (a fake model with fixed predictions), so the decider can be tested in isolation and deterministically.

| ID | isDark, blackIceRisk | Stub predictions | Expected result | What it tests |
|---|---|---|---|---|
| WLD-1 | 0, 0 | always 5.0 | 80 km/h, model **not** called (0 calls) | REQ3: no darkness and no ice → the model is not asked |
| WLD-2 | 1, 0 | 80 → 1.4, 70 → 0.8, 60 → 0.3, 50/40/30 → 0.1 | 70 km/h | dark only; chooses the **highest** limit with prediction ≤ 1, not the one with the lowest prediction |
| WLD-3 | 0, 1 | 80 → 1.0, others → 0.5 | 80 km/h | black ice only; boundary: exactly 1.0 counts as safe (≤ 1, not < 1) |
| WLD-4 | 1, 1 | 80 → 2.0, 70 → 1.5, 60 → 1.01, 50 → 0.9, 40/30 → 0.5 | 50 km/h | both conditions; 1.01 just above the boundary is too high |
| WLD-5 | 1, 0 | all limits > 1 (30 → 1.2) | 30 km/h + operator warning | decision K: no safe limit |

| Defect in the code | Caught by |
|---|---|
| asks the model even when isDark = 0 and blackIceRisk = 0 | WLD-1 (stub call count) |
| `and` instead of `or` between isDark and blackIceRisk | WLD-2, WLD-3 (would return 80 without asking the model) |
| `< 1` instead of `<= 1` | WLD-3 (would return 70) |
| boundary shifted the other way (e.g. `<= 1.1`) | WLD-4 (would return 60) |
| picks the lowest prediction instead of the highest safe limit | WLD-2 (would return 30) |
| searches from 30 upwards instead of from 80 downwards | WLD-2 (would return 30) |
| crashes or returns nothing when there is no safe limit | WLD-5 |

**Decision K – no safe limit, even at 30 km/h:** set 30 km/h (the lowest allowed limit) and warn the operator via log and dashboard. *Reason:* the 60 km/h fallback would be less safe here, because the model says even 30 is risky; this is not a technical failure – the model works, the situation is just dangerous.

#### OutputGuardrail

| ID | Input | Expected result | What it tests |
|---|---|---|---|
| OG-1 | 80 | valid → shown on the sign | highest allowed value (upper boundary) |
| OG-2 | 30 | valid → shown on the sign | lowest allowed value (lower boundary) |
| OG-3 | 81 | rejected → FallbackHandler | just above the maximum; catches `<= 81` instead of `<= 80` |
| OG-4 | 65 | rejected → FallbackHandler | between two allowed values; catches a guardrail that only checks the range 30–80 instead of the exact set |
| OG-5 | "sixty" / empty | rejected → FallbackHandler | negative test: not a number or missing value |
| OG-6 | 20 | rejected → FallbackHandler | just below the minimum (lower outside boundary) |

#### SpeedLimitCombiner

| ID | Input (weather, air quality) | Expected result | What it tests |
|---|---|---|---|
| SLC-1 | (70, 60) | 60 | air quality is lower → the air-quality value wins |
| SLC-2 | (60, 70) | 60 | weather is lower → the order of the inputs does not matter |
| SLC-3 | (60, 60) | 60 | both the same → no error, same value |
| SLC-4 | (80, 30) | 30 | extreme values: highest vs. lowest allowed limit |
| SLC-5 | (70, missing) | no combination → fallback 60 km/h (decision J) | one proposal missing, e.g. the LLM failed |
| SLC-6 | (missing, 60) | fallback 60 km/h | the other proposal missing |
| SLC-7 | (missing, missing) | fallback 60 km/h | both missing |
| SLC-8 | (80, 80) | 80 | no reduction at all → the normal limit stays |

| Defect in the code | Caught by |
|---|---|
| takes the higher value instead of the lower | SLC-1, SLC-2, SLC-4 |
| always takes the air-quality value (or always the second input) | SLC-2 |
| always takes the weather value (or always the first input) | SLC-1, SLC-4 |
| takes the average (65, 55) | SLC-1, SLC-4 (and 55 is not even allowed) |
| fails when both values are equal | SLC-3 |
| treats a missing proposal as 0 or 80 instead of triggering the fallback | SLC-5 |

#### LLMResponseValidator

**Decision: strict.** Only exactly one allowed number is accepted; leading/trailing spaces and line breaks are removed first, anything else is rejected. *Reason:* guessing a number out of free text is error-prone ("not 60, rather 40", "60 or 50"). With temperature 0 and a fixed prompt, a correct LLM always answers in the same format, so extra text means something has changed (prompt, model or API) – the safe reaction is to reject and use the fallback.

| ID | Raw LLM answer | Expected result | What it tests |
|---|---|---|---|
| LRV-1 | "60" | valid → 60 | clean answer with an allowed value |
| LRV-2 | "60 km/h" | rejected → fallback | extra text or unit (strict format) |
| LRV-3 | "65" | rejected → fallback | a number that is not in the allowed set |
| LRV-4 | "I recommend reducing the speed." | rejected → fallback | free text with no number |
| LRV-5 | "" (empty) | rejected → fallback | empty answer |
| LRV-6 | " 60\n" | valid → 60 | trimming of spaces and line breaks works |

### Other components (drafted with AI, reviewed by me)

#### SensorDataReader
| ID | Input | Expected result |
|---|---|---|
| SDR-1 | valid SensorReadings file (12,648 rows) | 12,648 readings returned, values as decimals (comma "70,00" → 70.0) |
| SDR-2 | file with UTF-8 byte-order mark in the header | header recognised correctly (first column "Month", not "\ufeffMonth") |
| SDR-3 | empty file (header only) | empty list, no crash |
| SDR-4 | file missing | clear error message; ProductionController triggers the fallback |
| SDR-5 | row with a non-numeric value ("abc") | row reported as invalid, other rows still read |

#### AccidentDataReader (training)
| ID | Input | Expected result |
|---|---|---|
| ADR-1 | valid Accidents file (997 rows) | 997 records returned |
| ADR-2 | record with empty Damage/Injured | fields returned as "missing" (not 0) |
| ADR-3 | record with all five indicator columns empty | record returned (deletion is the DataCleaner's job) |
| ADR-4 | file missing | clear error message, training stops |
| ADR-5 | hour = 24 | value returned unchanged (conversion is the DataCleaner's job) |

#### DataCleaner
| ID | Input | Expected result |
|---|---|---|
| DC-1 | sensor type code "W " | trimmed to "W", water sensors 1, 8, 11 get type water |
| DC-2 | sensors 15, 16, 18, 19 (code "T") | 15, 18, 19 → temperature; 16 → traffic |
| DC-3 | accident at hour 24 on 1 January | converted to hour 0 on 2 January |
| DC-4 | accident record with all indicator columns empty | deleted |
| DC-5 | light sensor 9 missing in one hour, sensors 2 and 12 present | value of sensor 9 = average of 2 and 12 (imputation, decision D) |

#### FeatureBuilder
| ID | Input | Expected result |
|---|---|---|
| FB-1 | light sensors 2, 9, 12 = 0.2, 0.3, 0.4 lux | light = 0.3 lux, isDark = 1 |
| FB-2 | light = 0.5 lux (boundary) | isDark = 0 (dark means < 0.5 lux) |
| FB-3 | water = 1001 µm, temperature = −1 °C | blackIceRisk = 1 |
| FB-4 | water = 1000 µm, temperature = −1 °C | blackIceRisk = 0 (boundary) |
| FB-5 | readings at 22:03 and 22:49 for the same hour | both in the row for hour 22 |

#### FeatureNormalizer
| ID | Input | Expected result |
|---|---|---|
| FN-1 | temperature = −30 °C (min) | 0.0 |
| FN-2 | temperature = 70 °C (max) | 1.0 |
| FN-3 | speed limit = 60 km/h | 0.75 |
| FN-4 | water = 1173 µm | 0.1173 |
| FN-5 | traffic = 60 cars/s (above max 50) | rejected as implausible → reported (not silently > 1) |

#### NearAccidentLabeler (training)
| ID | Input | Expected result |
|---|---|---|
| NAL-1 | 3 accidents on 1 Jan between 7:00 and 7:59 | label for 1 Jan, hour 7 = 3 |
| NAL-2 | no accidents in an hour | label = 0 |
| NAL-3 | accident at 7:59:59 | counted in hour 7, not hour 8 |
| NAL-4 | accident converted from hour 24 | counted in hour 0 of the next day |
| NAL-5 | whole January | sum of labels = number of cleaned accident records (996) |

#### NearAccidentModel
| ID | Input | Expected result |
|---|---|---|
| NAM-1 | trained model, any valid feature row | prediction ≥ 0 (no negative near-accidents) |
| NAM-2 | same features, speed limit 80 vs. 40 | prediction at 80 ≥ prediction at 40 (plausibility: higher speed, not fewer accidents) |
| NAM-3 | held-out test data (25 %) | test loss (MSE) below the agreed threshold; no strong overfitting (test loss not much higher than training loss) |
| NAM-4 | same input twice | identical prediction (deterministic inference) |
| NAM-5 | save and reload the model | identical predictions before and after |

#### WeatherLightDecider – see core components

#### AirQualityDecider
| ID | Input | Expected result |
|---|---|---|
| AQD-1 | forecast "good", LLM answers 80 | proposal 80 |
| AQD-2 | forecast "poor", LLM answers 60, validator accepts | proposal 60 |
| AQD-3 | validator rejects the LLM answer | no proposal → fallback signalled |
| AQD-4 | air-quality API fails after retries | no proposal → fallback signalled |
| AQD-5 | normal case | the prompt version is returned together with the proposal (for logging) |

#### AirQualityApiClient
| ID | Input | Expected result |
|---|---|---|
| AQA-1 | API answers with PM10/NO2 values | values returned as numbers |
| AQA-2 | API does not answer | timeout after 30 s, then retry |
| AQA-3 | API fails 3 times | after 2 retries: error returned |
| AQA-4 | API returns invalid JSON | error returned, no crash |
| AQA-5 | API returns a negative PM10 value | rejected as implausible |

#### AirQualityPromptBuilder
| ID | Input | Expected result |
|---|---|---|
| APB-1 | PM10 = 95, NO2 = 120 | prompt contains both values in the fixed template |
| APB-2 | any input | prompt contains the version number (e.g. v3) |
| APB-3 | input that accidentally contains a licence plate | licence plate is not in the prompt (NFR10) |
| APB-4 | same input twice | identical prompt |
| APB-5 | missing NO2 value | prompt not built → error returned |

#### LLMClient
| ID | Input | Expected result |
|---|---|---|
| LC-1 | valid prompt | request sent with temperature 0 |
| LC-2 | LLM answers "60" | raw answer "60" returned unchanged |
| LC-3 | no answer within 30 s | timeout, then retry |
| LC-4 | 3 failed attempts | error returned |
| LC-5 | API key missing | clear error, no request sent |

#### LLMResponseValidator – see core components

#### SpeedLimitCombiner – see core components

#### OutputGuardrail – see core components

#### FallbackHandler
| ID | Input | Expected result |
|---|---|---|
| FH-1 | "guardrail rejected" | 60 km/h + operator alert |
| FH-2 | "all temperature sensors failed" | 60 km/h + operator alert |
| FH-3 | "LLM failed after retries" | 60 km/h + operator alert |
| FH-4 | fallback while the current limit is 40 km/h | limit is not raised to 60 (never raise automatically) → stays 40 |
| FH-5 | any fallback | fallback is logged with its reason |

#### SignDisplay
| ID | Input | Expected result |
|---|---|---|
| SD-1 | show(60) | sign shows 60 |
| SD-2 | show(80) after 60 | sign shows 80 |
| SD-3 | sign does not confirm | error reported → operator alert |
| SD-4 | show(60) twice | sign shows 60, no flicker / no double change |
| SD-5 | called without going through the guardrail | not possible – only the OutputGuardrail may use the SignDisplay (allowed-to-use) |

#### DecisionLogKeeper
| ID | Input | Expected result |
|---|---|---|
| DLK-1 | log(decision) | entry stored with timestamp, inputs, output, model and prompt version |
| DLK-2 | log(override) | entry stored with operator ID |
| DLK-3 | read last 24 hours | all entries of the last 24 hours, newest first |
| DLK-4 | try to change an existing entry | not possible (tamper-evident) |
| DLK-5 | entry older than 3 years | still readable (retention ≥ 3 years) |

#### OperatorDashboard
| ID | Input | Expected result |
|---|---|---|
| OD-1 | new LLM reduction 60 km/h | shown for approval |
| OD-2 | operator approves | "approved" returned |
| OD-3 | no answer within 15 min | more cautious value applies (60 vs. current 70 → 60) |
| OD-4 | operator overrides with 50 | override passes the guardrail and is logged |
| OD-5 | operator enters 55 | rejected by the guardrail, error shown |

#### ProductionController
| ID | Input | Expected result |
|---|---|---|
| PC-1 | new readings, day, no ice, good air | 80 km/h displayed and logged |
| PC-2 | dark, poor air (sequence-diagram example) | 60 km/h displayed and logged |
| PC-3 | all temperature sensors failed | FallbackHandler called → 60 km/h |
| PC-4 | active operator override | no new automatic limit applied |
| PC-5 | no new readings within the hour | last limit stays, operator alerted |

#### TrainingController (training)
| ID | Input | Expected result |
|---|---|---|
| TC-1 | January data | model trained on 744 rows, saved with a new version number |
| TC-2 | data split | 75 % training, 25 % test, no hour in both |
| TC-3 | test loss above threshold | model not saved as a release candidate |
| TC-4 | input files missing | training stops with a clear error |
| TC-5 | training run twice with the same seed | identical model |

---

## Part 3: Change Requests

A good architecture limits each change to as few components as possible (SRP, CCP, low coupling).

### CR 1: Some temperature sensors return Fahrenheit instead of Celsius

| | |
|---|---|
| **Component to change** | **DataCleaner** only – it already corrects units (exercise 5, errors 9–11), so this is one more correction of the same kind |
| **How** | the DataCleaner keeps a list of the sensor IDs that deliver Fahrenheit (configuration / sensor metadata) and converts their values: °C = (°F − 32) × 5/9 |
| **Retrain?** | no – after cleaning, the model gets Celsius values as before. *Exception:* if Fahrenheit values were already in the old training data without conversion, the model learned from wrong data → clean the data and retrain |
| **Unchanged** | SensorDataReader, FeatureBuilder, FeatureNormalizer, NearAccidentModel, WeatherLightDecider, the whole air-quality path, OutputGuardrail, SignDisplay. The blackIceRisk rule ("below 0 °C") stays correct because it only sees cleaned values |

### CR 2: Only skidding counts as a near-accident

| | |
|---|---|
| **Component to change** | **NearAccidentLabeler** (training only); the DataCleaner must keep the SkidAngle column |
| **How** | the labeler counts only accident records with a filled SkidAngle, instead of all near-accidents per hour (SPEC4 changes) |
| **Retrain?** | **yes** – the label means something different now, so the old model predicts the wrong thing. Run the TrainingController again and deploy a new model version |
| **Also check** | (1) the threshold "≤ 1 near-accident per hour" in the WeatherLightDecider – skidding counts are lower, so the stakeholders must confirm the threshold; (2) **data volume:** in January only 15 of 997 accident records have a SkidAngle, so most hours would have the label 0 and the model would have very few positive examples → check whether there is enough data (e.g. more months) before retraining |
| **Unchanged** | all production components except the swapped model version; the model version is logged with every decision, so decisions of the old and new model can be told apart |

### CR 3: Electric cars are exempt from a speed limit caused by bad air quality

| | |
|---|---|
| **The problem** | an overhead sign cannot show different limits for different cars, and the system does not know which car is electric. It does not need to: drivers apply the exemption themselves, and the police check it (e.g. via special licence plates for electric cars) |
| **SpeedLimitCombiner** | returns two values: the general limit and the limit for electric cars. Example: weather 70, air quality 60 → 60 for everyone, 70 for electric cars (electric cars still have to follow the weather limit) |
| **OutputGuardrail** | checks both values: the electric-car limit must also be an allowed value, ≤ 80, and never lower than the general limit |
| **SignDisplay** | shows an additional panel, e.g. "electric vehicles 70" or "except electric vehicles"; may need new sign hardware or an extended sign protocol |
| **DecisionLogKeeper / OperatorDashboard** | log and show both values |
| **Retrain?** | no – neither the model nor the LLM changes |
| **Unchanged** | AirQualityDecider, AirQualityApiClient, AirQualityPromptBuilder, LLMClient, LLMResponseValidator, WeatherLightDecider and the whole feature pipeline – they compute their proposals exactly as before |
| **New component?** | no – the exemption rule belongs into the SpeedLimitCombiner, because it is about combining the two proposals (SRP) |

**Conclusion:** each change request affects only a few components with a clearly defined job; the AI components (model, LLM) only change in CR 2, where the meaning of the label changes.

---

## AI Usage and Reflection

**Model:** Claude Opus 5.5 (medium), used as a tutor.

The AI proposed the new LLM components with descriptions; I made decisions H, I and J and extended the production diagram in draw.io myself. The diagram was complete and cycle-free; the AI pointed out the high number of arrows of the ProductionController as a possible Q&A question and the trade-off of decision J.
