# Exercise 11: Sequence Diagram

**Source:** SE4AI_Architecture_of_LLM_Powered_Applications_V800.pdf, slide 138 (PDF page 71)  
**Task:** *Show in a sequence diagram how the various components of the SpeedLimit software interact in what order to set the speed limit.*

[← back to README](../README.md)

---

## Sequence Diagram (one normal hour in production)

Based on the full architecture from [exercise 9](08_full_architecture.md). Example: 22:00, dark, no black ice, poor air quality.

![Sequence diagram](images/10_sequence_diagram.png)

## Steps

| Steps | What happens | Example values |
|---|---|---|
| 1–8 | **Features:** ProductionController → FeatureNormalizer → FeatureBuilder → DataCleaner → SensorDataReader and back | normalized feature row for 22:00 |
| 9–10 | **Flags** from the FeatureBuilder (unnormalized) | isDark = 1, blackIceRisk = 0 |
| 11–16 | **Weather/light proposal:** WeatherLightDecider asks the NearAccidentModel per allowed limit, from 80 down | 80 km/h → 1.4 near-accidents/h; 70 km/h → 0.8 (≤ 1) → proposal **70 km/h** (model v1.2) |
| 17–26 | **Air-quality proposal:** AirQualityDecider → AirQualityApiClient (forecast) → AirQualityPromptBuilder (air-quality values only) → LLMClient (temperature 0) → LLMResponseValidator | PM10 = 95, NO2 = 120 µg/m³ (poor) → LLM answers "60" → valid → proposal **60 km/h** (prompt v3) |
| 27–28 | **Operator approval** via the OperatorDashboard | approved (no answer in 15 min → more cautious value) |
| 29–30 | **SpeedLimitCombiner:** the lower limit wins | combine(70, 60) → **60 km/h** |
| 31–34 | **OutputGuardrail** checks and passes the limit to the **SignDisplay** | 60 ∈ {80, 70, 60, 50, 40, 30} and ≤ 80 ✔ → displayed |
| 35–36 | **DecisionLogKeeper** logs the decision | inputs, 70 / 60, final 60, model v1.2, prompt v3, approved |

## Notes

- **Not shown:** the failure path (FallbackHandler → 60 km/h + operator alert) and operator overrides; they follow the component diagram of exercise 9.
- **Possible improvement:** the flags (step 9) could be returned together with the features in step 7, which would save one call to the FeatureBuilder.
- **Open point** (see exercise 8): before applying a new automatic limit, the ProductionController should check for an active operator override.

---

## AI Usage and Reflection

**Model:** Claude Opus 5.5 (medium). The AI explained the sequence-diagram notation; I drew the diagram myself (draw.io), based on my component diagram from exercise 9, with concrete example values.
