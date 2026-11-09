# Exercise 5: Data Preparation

**Source:** Case_Study_Speed_Limit_V220.pptx, slide 16  
**Task:**
1. *Visualize the structure of the data using a class diagram.*
2. *Analyze the data: What errors (inconsistencies, redundancies, missing values, wrong values, …) have you found? Specify how you will deal with those errors.*
3. *How will you use the neural network? What attributes does the input have (feature engineering)? What is the attribute to be predicted by the network? Specify how you get the input from the raw data.*

[← back to README](../README.md)

---

## Run 1 – Without AI

### Part 1: Class Diagram

| Class (file) | Attributes |
|---|---|
| **Accident** (AccidentsYearN) | month: Integer · day: Integer · hour: Integer · second: Integer · licencePlate: String · damage: Integer [0..1] · injured: Integer [0..1] · closeCarCm: Integer [0..1] · closeGuardrailCm: Integer [0..1] · skidAngle: Integer [0..1] |
| **SensorReading** (SensorReadingsYearN) | month: Integer · day: Integer · hour: Integer · minute: Integer · second: Integer · sensor: Integer · value: Decimal |
| **Sensor** (Sensors) | sensorID: Integer · sensorTypeCode: String |
| **SensorType** (SensorTypes) | sensorTypeCode: String · type: String · unit: String · min: Integer · max: Integer |

Class diagram (drawn in draw.io):

![Run 1 class diagram](images/04_class_diagram_run1.png)

Associations:
- **SensorType 1 ── \* Sensor** (via sensorTypeCode)
- **Sensor 1 ── \* SensorReading** (via sensorID / column "Sensor")
- **Accident \* ── \* SensorReading**: no common column; linked only via the time (month, day, hour). Accident has no "minute" column, so the two can only be matched to the hour. Idea for part 3: a derived timestamp attribute to merge readings and accidents per hour.

Observations noted during part 1 (input for part 2):
- Accidents have no unique ID.
- SensorReadings have no unique ID.

### Part 2: Data Errors

**Found by myself (without AI):**
- Accidents have no "minute" column, so accidents can only be matched to readings per hour.
- Accidents and SensorReadings have no unique ID.
- Blank fields in Damage, Injured, CloseGuardrailCm, SkidAngle (later clarified: mostly normal, see below).
- Negative values in SensorReadings (later clarified: temperatures in January, not an error).
- Sensor IDs in SensorReadings go up to 19, but Sensors.csv only goes up to 18.
- Sensor −1 has no entry in Sensors.csv.

**Completed together with AI (Claude Opus 5.5) – full list:**

| # | Error | Category | Where | How we deal with it |
|---|---|---|---|---|
| 1 | No "minute" column | inconsistency between files | Accidents | match accidents and readings per hour |
| 2 | No unique ID | missing key | Accidents, SensorReadings | not needed: data is aggregated per hour |
| 3 | One accident row without any information (all 5 indicator columns empty) | missing values | Accidents (1 row, e.g. KD 305RTV) | delete the row (not clear whether it is a near-accident) |
| 4 | Sensor −1 has no entry in Sensors.csv | special code mixed into the data | SensorReadings | not an error: −1 = current speed limit → separate into its own data series |
| 5 | Sensor 19 has readings but no entry in Sensors.csv | wrong reference | SensorReadings / Sensors | ask the data owner; meanwhile treat as temperature (values match sensors 15 and 18) – documented assumption |
| 6 | Code "T" is used twice (temperature and traffic) | inconsistency | SensorTypes | ask the data owner; meanwhile assign by values: 15, 18, 19 = temperature, 16 = traffic (values 2–30 fit cars/second) – documented assumption |
| 7 | "W " with trailing space | wrong value (format) | SensorTypes | trim spaces when loading (otherwise the water sensors have no type) |
| 8 | "degrees   " with trailing spaces | wrong value (format) | SensorTypes | trim spaces |
| 9 | Unit "hm/h" | wrong value (typo) | SensorTypes, wind strength | correct to km/h |
| 10 | Air pressure in "mmHG" with range 900–1000 | wrong value (unit) | SensorTypes | range fits hPa, not mmHg (~760) → correct unit to hPa (assumption) |
| 11 | Light measured in lux, SPEC1 uses millilux | unit mismatch | SensorTypes vs. case study | dark = below 0.5 lux |
| 12 | Sensors 7, 10, 17 have no readings | missing values | Sensors vs. SensorReadings | 17 is the only air pressure sensor → air pressure not used as a feature |
| 13 | Accidents use hours 1–24, readings use 0–23 (44 accidents at hour 24, none at hour 0) | inconsistency between files | Accidents | hour 24 = midnight → hour 0 of the next day; other hours unchanged (assumption) |
| 14 | Data covers January only (744 hours), although the file is called "year N" | missing values | SensorReadings, Accidents | accept and document: the model is only valid for winter conditions; retrain with data from other seasons (→ exercise 15) |
| – | Many blank fields in Damage, Injured, CloseCarCm, CloseGuardrailCm, SkidAngle | not an error | Accidents | normal: a near-accident is either too close to a car, too close to the guardrail or skidding; damage/injured only for real accidents |
| – | Negative values (sensors 15, 18, 19) | not an error | SensorReadings | temperatures below 0 °C in January |

**Decisions (with reasons):**
- **A – T sensors:** assign by values (15, 18, 19 = temperature, 16 = traffic) and ask the data owner. *Reason:* without temperature, black ice (SPEC2) cannot be detected; a mapping table can easily be changed later.
- **B – hour 24:** = hour 0 of the next day. *Reason:* common 24:00 notation; no accident has hour 0.
- **C – January only:** accept and document the limitation. *Reason:* black ice only occurs in winter; but darkness occurs all year, so the model must be retrained with other seasons.

### Part 3: Input and Output of the Neural Network

*(Worked out together with AI – Claude Opus 5.5 – as a dialogue; the decisions are mine.)*

**How the neural network is used (key idea):**
The data contains no "correct" speed limit to learn from, only the limit that was set and the near-accidents that happened. Therefore the network does **not** predict the speed limit directly. Following SPEC3 ("learn how weather, current speed limit and number of near-accidents are connected"), it predicts the **number of near-accidents** for given weather and a given speed limit. The decider then uses it "the other way round":

```
TRAINING:   weather + speed limit  ──►  NN  ──►  number of near-accidents in that hour

USING IT:   for each allowed limit (80, 70, 60, 50, 40, 30):
               weather + limit  ──►  NN  ──►  predicted near-accidents
            → choose the HIGHEST limit with a prediction ≤ 1   (REQ1)
```

**Input attributes (features):**

| Included | Reason |
|---|---|
| Light | darkness (SPEC1: dark = below 500 millilux = 0.5 lux) |
| Water | water on the road that can freeze (SPEC2) |
| Temperature | below 0 °C → black ice (SPEC2) |
| Traffic | more cars → cars get closer to each other |
| Wind strength | strong wind can push cars toward the guardrail or make them skid |
| Current speed limit | the value that is varied to find the highest safe limit |

| Excluded | Reason |
|---|---|
| Noise | redundant: mostly mirrors traffic, which is already included |
| Air pressure | no data (sensor 17 has no readings) |
| Wind direction, humidity | little expected influence |

**Attribute to be predicted (output):** the **number of near-accidents per hour** (a number, e.g. 0.7), not yes/no.
*Reason:* REQ1 talks about an **average** ("on average at most one near-accident per hour"); a number can be compared with 1 directly, and yes/no would throw away information (2 and 3 near-accidents would both just be "yes"). The yes/no decision ("safe or not") happens afterwards in the decider: prediction ≤ 1 → safe.

**Training data:** all 744 hours of January. *Reason:* more data to learn from; since light is an input, the network still learns the difference between day and night. Whether the NN is asked at all is decided by the router (rules from REQ1/REQ3), not by the NN (separation of concerns).

**How the input is built from the raw data (one row per hour):**
1. Load the CSV files, trim spaces in codes (e.g. "W "), correct units (errors 7–11).
2. Map sensors to types (Sensors.csv); T sensors by their values: 15, 18, 19 = temperature, 16 = traffic (decision A).
3. Delete the empty accident row; convert accident hour 24 to hour 0 of the next day (decision B).
4. Per hour and sensor type: take the **average** of all sensors of that type (e.g. light = mean of sensors 2, 9, 12).
5. Speed limit: the value of sensor −1 in that hour.
6. Output: **count** the accidents in that hour.
7. Result: one table with 744 rows: month, day, hour, light, water, temperature, traffic, wind strength, speed limit, near-accidents.

| Month | Day | Hour | Light | Water | Temperature | Traffic | Wind strength | Speed limit | **Near-accidents** |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 7 | … | … | … | … | … | 80 | **3** |

---

## AI Usage and Reflection

**Model:** Claude Opus 5.5 (medium), used as a tutor in a dialogue (no single prompt).

- **Part 1 (class diagram):** done by myself; the AI checked data types, multiplicities and notation (e.g. SensorType 1 ── \* Sensor instead of 1 ── 1, no arrowheads in class diagrams).
- **Part 2 (data errors):** I found 6 issues myself (missing minute column, missing IDs, blank fields, negative values, sensor 19, sensor −1). The AI analysed the files completely and found the remaining ones (duplicate code "T", trailing spaces, wrong units, missing sensors, hour 1–24 vs. 0–23, January only). It also corrected two of my misinterpretations: negative values are temperatures, and −1 is the speed-limit code (changing it to 1 would have mixed speed limits into the water data).
- **Part 3 (input/output):** the AI explained options; I made the decisions (features, all hours, number of near-accidents as output) and changed two of them after discussing the consequences (T sensors by values instead of not using them; number instead of yes/no).

**Which parts suit AI?** Checking every value in thousands of rows systematically (e.g. hours 1–24, empty rows) and spotting unit errors. **Which parts need me?** The decisions and their consequences (e.g. without temperature no black-ice detection) – the AI only showed options.

---

## Final Result

The final result consists of parts 1–3 above: the class diagram, the list of 14 data errors with their handling, and the input/output definition of the neural network. The decisions are also listed in the README (project decisions 10–15).
