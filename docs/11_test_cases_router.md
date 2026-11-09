# Exercise 12: Test Cases for the Router

**ExID:** SpeedLimit10b  
**Source:** SE4AI_The_Importance_of_Testing_V705.pdf, slide 79 (PDF page 24)  
**Task:** *The router component has three integers as input: illuminance in millilux, water level on the highway in micrometers, temperature in degrees Celsius. It decides whether the speed limit should be reduced because of the weather (yes/no). Based on the requirements, write four test cases that will find as many software defects as possible, as a table with five columns: test case ID, the three input parameters, the expected output. No negative testing.*

[← back to README](../README.md)

---

## Run 1 – Without AI

| ID | Illuminance | Water | Temperature | Reduce |
|---|---|---|---|---|
| TC1 | 499 | 1000 | 0 | yes |
| TC2 | 500 | 1001 | −1 | yes |
| TC3 | 500 | 1000 | −1 | no |
| TC4 | 500 | 1001 | 0 | no |

---

## Run 2 – AI with Initial Prompt

**Model:** Claude Opus 5.5 (medium)

**Prompt:**
```
A router component has three integers as input: illuminance in millilux, water
level on the highway in micrometers and temperature in degrees Celsius. It decides
whether the speed limit should be reduced because of the weather (yes/no).
Write four test cases that find as many software defects as possible, as a table
with five columns: test case ID, the three inputs, the expected output.
No negative testing.
```

**Result (summary of the AI output):**

The AI first stated that it does not know the requirements and **assumed** its own rules: "dark" below 1,000 millilux (twilight), "wet road" from 500 µm, "freezing" at 0 °C or below; reduce if dark or (wet and freezing). Then it used **equivalence partitioning** with one typical value per class:

| ID | Illuminance (millilux) | Water (µm) | Temperature (°C) | Expected |
|---|---|---|---|---|
| TC1 | 50,000 (day) | 0 (dry) | 15 | no |
| TC2 | 200 (night) | 0 (dry) | 15 | yes |
| TC3 | 50,000 (day) | 2,000 (wet) | −5 | yes |
| TC4 | 200 (night) | 2,000 (wet) | −5 | yes |

It recommended adding boundary values "once the exact thresholds are known".

---

## Run 3 – AI with Improved Prompt

**Model:** Claude Opus 5.5 (medium)

**Prompt:**
```
Router component of the SpeedLimit project. Inputs (integers): illuminance in
millilux, water on the highway in micrometers, temperature in °C. Output: reduce
the speed limit because of the weather (yes/no).
Requirements:
- SPEC1: dark = illuminance below 500 millilux
- SPEC2: black ice = water more than 1000 µm AND temperature below 0 °C
- REQ1: reduce = yes if dark OR black ice
Write exactly four test cases that find as many defects as possible
(no negative testing). Use boundary value analysis: test the last value where a
condition is true and the first where it is false. In every test case, exactly one
condition should decide the result, so a failing test points to the faulty
condition. Table: ID | illuminance | water | temperature | expected output.
Then list which typical coding defects each test case catches.
```

**Result:** the boundary-value table, the four test cases and the defect table shown in the final result below.

---

## Reflection

| | Run 1 (without AI) | Run 2 (initial prompt) | Run 3 (improved prompt) |
|---|---|---|---|
| Requirements used | ✔ SPEC1, SPEC2, REQ1 | ✘ invented its own thresholds (1,000 millilux, 500 µm, ≤ 0 °C) | ✔ SPEC1, SPEC2, REQ1 |
| Technique | boundary values | equivalence partitioning (typical values) | boundary values + "one condition decides" |
| Boundaries tested | all 6 (499/500, 1000/1001, −1/0) | none | all 6 |
| Explanation of which defects are found | ✘ | ✘ | ✔ defect table |
| Main weakness | no justification | wrong thresholds → the tests would test the wrong system; off-by-one errors (`<=` instead of `<`) are not found | – |

**Run 1:** my four test cases already use all six boundary values, and in every test exactly one condition decides the result. I did not write down *why* these four cases are the best choice.

**Run 2:** without the requirements, the AI invented plausible but wrong thresholds and chose typical values from the middle of each class (50,000 millilux, 2,000 µm, −5 °C). These tests pass for almost any implementation, including one with off-by-one errors – they would find very few defects. This shows the main risk of an AI in testing: it fills missing information with assumptions instead of asking.

**Run 3:** with the exact requirements and the instruction to use boundary value analysis, the AI produced the same four test cases as my run 1 and added the defect table, which explains which faulty code (`<=` instead of `<`, `or` instead of `and`, …) each test catches.

**Conclusion:** test design depends completely on the requirements. The AI is useful for checking expected results and for explaining which defects a test finds, but only if the prompt contains the exact requirements and names the technique (boundary values instead of equivalence classes). Choosing the technique is the tester's decision.

---

## Final Result

### Requirements Used

- **SPEC1:** dark = illuminance **below 500** millilux
- **SPEC2:** black ice = water **more than 1000** µm **and** temperature **below 0** °C
- **REQ1:** reduce = yes if dark **or** black ice

### Step 1: Boundary Values

| Input | Condition | Last value where it is true | First value where it is false |
|---|---|---|---|
| Illuminance | < 500 millilux → dark | 499 → dark | 500 → not dark |
| Water | > 1000 µm (part of black ice) | 1001 → wet | 1000 → not wet |
| Temperature | < 0 °C (part of black ice) | −1 → freezing | 0 → not freezing |

### Step 2: The Four Test Cases

| ID | Illuminance (millilux) | Water (µm) | Temperature (°C) | Expected: reduce |
|---|---|---|---|---|
| TC1 | 499 | 1000 | 0 | **yes** (dark only) |
| TC2 | 500 | 1001 | −1 | **yes** (black ice only) |
| TC3 | 500 | 1000 | −1 | **no** (water just too low) |
| TC4 | 500 | 1001 | 0 | **no** (temperature just too high) |

### Why These Four Find the Most Defects

- All **six boundary values** are tested: 499 and 500, 1000 and 1001, −1 and 0 (boundary value analysis: programmers often make off-by-one errors at boundaries).
- **Each test makes exactly one condition decide the result**, so a failing test points directly to the faulty condition:
  - TC1: only "dark" is true.
  - TC2: only "black ice" is true.
  - TC3: black ice fails only because of the water.
  - TC4: black ice fails only because of the temperature.

| Defect in the code | Caught by |
|---|---|
| illuminance `<= 500` instead of `< 500` | TC3, TC4 (would say yes) |
| water `>= 1000` instead of `> 1000` | TC3 (would say yes) |
| temperature `<= 0` instead of `< 0` | TC4 (would say yes) |
| boundaries shifted the other way (e.g. `< 499`, `> 1001`, `< −1`) | TC1, TC2 (would say no) |
| `or` instead of `and` inside black ice | TC3, TC4 |
| `and` instead of `or` between dark and black ice | TC1, TC2 |

**Equivalence classes vs. boundary values:** equivalence partitioning alone would allow any value per class (e.g. 100 millilux for "dark"); boundary value analysis chooses the values directly at the edges of the classes, which also catches off-by-one errors.
