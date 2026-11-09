# Exercise 7: Feature Engineering

**Source:** SE4AI_Architecture_of_Machine_Learning_Powered_Applications_V707.pdf, slide 41 (PDF page 26)  
**Task:** *Define the features for machine learning using the speed limit data. How would you compute them?*

[← back to README](../README.md)

---

## Features

One row per hour; all features are normalized into 0–1 (see [exercise 6](05_data_cleaning.md)).

### Base features (from the raw data)

| # | Feature | Computed from | How | Reason |
|---|---|---|---|---|
| 1 | light | light sensors 2, 9, 12 | average per hour, / 1,000,000 | darkness (SPEC1) |
| 2 | water | water sensors 1, 8, 11 | average per hour, / 10,000 | water that can freeze (SPEC2) |
| 3 | temperature | temperature sensors 15, 18, 19 | average per hour, (value + 30) / 100 | below 0 °C → black ice (SPEC2) |
| 4 | traffic | traffic sensor 16 | value per hour, / 50 | more cars → cars get closer to each other |
| 5 | windStrength | wind strength sensors 6, 14 | average per hour, / 300 | strong wind can push cars toward the guardrail |
| 6 | speedLimit | sensor −1 | value per hour, / 80 | the value that is varied to find the highest safe limit |

### Derived features (combined attributes, domain knowledge)

| # | Feature | Computed from | Value | Reason |
|---|---|---|---|---|
| 7 | isDark | light < 0.5 lux (= 500 millilux, SPEC1) | 1 = dark, 0 = not dark | darkness is a separate danger (visibility); after normalization the network could hardly distinguish "dark" from "very dark" |
| 8 | blackIceRisk | water > 1000 µm **and** temperature < 0 °C (SPEC2) | 1 = risk, 0 = no risk | combines the two conditions for black ice into one clear signal |

**Decision G:** the raw values (features 1–3) are **kept** in addition to the derived features. *Reason:* they contain more detail (e.g. −15 °C and −1 °C both give blackIceRisk = 1, but are different situations). The derived features encode our domain knowledge from SPEC1/SPEC2 directly, so the network does not have to learn these thresholds itself.

### Not used

| Attribute | Reason |
|---|---|
| noise (sensors 3, 10) | redundant – mostly mirrors traffic |
| air pressure (sensor 17) | no readings |
| wind direction (sensors 5, 13), humidity (sensor 4) | little expected influence |
| licence plate, damage, injured, … (Accidents) | not inputs; accidents are only **counted** for the output |

### Output (label)

| Attribute | Computed from | How |
|---|---|---|
| nearAccidents | Accidents | count of accident rows per hour (after deleting the empty row and converting hour 24 → hour 0 of the next day) |

## How the Features Are Computed (pipeline)

1. Load the CSV files; trim spaces; correct units (exercise 5, errors 7–11).
2. Map each reading to its sensor type via Sensors.csv; T sensors by values (15, 18, 19 = temperature, 16 = traffic).
3. Group the readings by month, day, hour and sensor type → average.
4. Take the speed limit (sensor −1) per hour.
5. Count the accidents per hour → nearAccidents (0 if none).
6. Compute isDark and blackIceRisk from the **unnormalized** values.
7. Normalize features 1–6 (min-max with the ranges from SensorTypes.csv).
8. Result: 744 rows × 8 features + 1 output.

---

## AI Usage and Reflection

**Model:** Claude Opus 5.5 (medium), used as a tutor in a dialogue.

The base features were already chosen by me in exercise 5. The AI suggested the two derived features after we found that normalization makes "dark" almost invisible to the network; I decided to add both and to keep the raw values. The AI corrected my reasoning for isDark: darkness is not needed for black ice, it is a separate danger.

**Which parts suit AI?** Spotting the normalization problem and suggesting derived features. **Which parts need me?** Knowing which conditions matter (SPEC1/SPEC2) and deciding which features to keep.
