# Exercise 6: Data Cleaning

**Source:** SE4AI_Architecture_of_Machine_Learning_Powered_Applications_V707.pdf, slide 56 (PDF page 36)  
**Task:** *Take a look at the data of SpeedLimit. What cleaning needs do you see? Where do you use imputation? How?*

[← back to README](../README.md)

---

## 1. Cleaning Needs

The cleaning needs are the 14 data errors found in [exercise 5](04_data_preparation.md), grouped by the categories of the lecture:

| Category | Meaning | Cleaning needs in SpeedLimit |
|---|---|---|
| **Data integrity** (structure / schema) | data matches the expected schema (types, ranges, constraints) | trailing spaces in codes ("W ", "degrees   "); accident hour 24 although 0–23 is expected; sensor −1 and 19 without entry in Sensors.csv |
| **Data quality – consistency** | the data agrees with each other | code "T" used for temperature and traffic; units "hm/h", "mmHG"; lux vs. millilux |
| **Data quality – completeness** | all relevant data was recorded | January only; sensors 7, 10, 17 without readings (no air pressure at all); no minute column in Accidents |
| **Data quality – accuracy / uniqueness** | data recorded correctly, each entry once | one accident row without any information; no unique IDs |

How each need is handled: see the table in [exercise 5, part 2](04_data_preparation.md).

## 2. Imputation

**Training data (January):** every sensor has a value for all 744 hours, so **no imputation is needed** for training. The blank fields in Accidents are not missing values: a near-accident is either too close to a car, too close to the guardrail or skidding, so the other columns are empty on purpose. Hours without accidents get the count **0** – this is a correct value, not an imputation.

**Production (while the system is running):** a sensor can fail or deliver an implausible value (outside min/max of SensorTypes). Then:

| Situation | Handling | Reason |
|---|---|---|
| **D – one sensor fails** | 1. average of the other sensors of the same type (current) → 2. if none: last valid value of the sensor, if less than 1 hour old → 3. otherwise fallback | the sensors of one type are close together (e.g. temperature 15/18/19: −3.27 / −2.95 / −2.73), so a current value from a neighbour is better than an old value; old values are risky at dawn/dusk and when temperature drops below 0 °C |
| **E – all sensors of one type fail** | no NN decision; fallback 60 km/h, the limit is never raised automatically, the control centre operator is alerted | the NN needs all inputs; without e.g. temperature, black ice cannot be detected; consistent with NFR2/NFR3 (exercise 4) |

## 3. Normalization

All features are scaled into 0–1 (min-max scaling), using the ranges from SensorTypes.csv (the data schema):

| Feature | Range | Normalization | Example |
|---|---|---|---|
| Light | 0 – 1,000,000 lux | value / 1,000,000 | 110,000 lux → 0.11 |
| Water | 0 – 10,000 µm | value / 10,000 | 1,173 µm → 0.12 |
| Temperature | −30 – 70 °C | (value + 30) / 100 | −3 °C → 0.27 |
| Traffic | 0 – 50 cars/second | value / 50 | 13 → 0.26 |
| Wind strength | 0 – 300 km/h | value / 300 | 60 → 0.20 |
| Speed limit | 30 – 80 km/h | value / 80 | 60 → 0.75 |

**Known weakness:** "dark" means below 0.5 lux, but after dividing by 1,000,000 all night values are practically 0, so the network can hardly tell "dark" from 
"very dark". → addressed with derived features in [exercise 7] (06_feature_engineering.md).

---

## AI Usage and Reflection

**Model:** Claude Opus 5.5 (medium), used as a tutor in a dialogue.

The AI checked the data and found that no imputation is needed for the January training data – I had assumed that the blank accident fields needed imputation. 
For production, the AI presented options; I first chose "last valid value", then switched to the combined approach after discussing that values can be up to 
one hour old (dawn, temperature dropping below 0 °C). I also corrected a misunderstanding: sensors of one type are averaged, not added up.

**Which parts suit AI?** Checking thousands of rows for gaps. **Which parts need me?** Deciding what is safe when data is missing.
