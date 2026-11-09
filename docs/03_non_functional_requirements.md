# Exercise 4: Non-Functional Requirements

**ExID:** SpeedLimit07  
**Source:** SE4AI_Requirements_Structuring_V720.pdf, slide 10  
**Task:** *Define non-functional requirements for the SpeedLimit system.*

[← back to README](../README.md)

---

## Run 1 – Without AI

| ID | Category | Requirement | Priority | Stability | Rationale |
|---|---|---|---|---|---|
| REQ 1 | Safety | The software shall never increase the speed limit. | 1 | High | – |
| REQ 2 | Reliability | The system shall not make a wrong decision; if it does, it should correct it within 1 second. | 1 | High | It is important to double-check outputs to prevent displaying a wrong decision. |
| REQ 3 | Availability | The software shall have a downtime of less than 1%. | 2 | Medium | The project covers a critical infrastructure (traffic), and it is important to handle it as high risk. |
| REQ 4 | Accuracy | The software shall detect one near-accident per hour. | 3 | Medium | – |
| REQ 5 | Performance | The system shall display a new limit if black ice is detected. | 4 | High | – |
| REQ 6 | Security | The system shall have a human-in-the-loop that overrides limits or changes the system. | 5 | Medium | High risk based on the EU AI Act; a human-in-the-loop can cover this aspect best. |

---

## Run 2 – AI with Initial Prompt

**Model:** Claude Opus 5.5 (medium)

**Prompt:**
```
Define non-functional requirements for a system that automatically sets
highway speed limits based on weather, light and air quality.
```

**Result (summary of the AI output, ~37 NFRs in 10 categories):**

| Category | Requirements (shortened) |
|---|---|
| Safety | SAF-01 fail-safe default limit within 5 s, never blank or maximum; SAF-02 only approved values (e.g. 60/80/100/130 km/h); SAF-03 max. drop of 40 km/h between adjacent signs, gradual increase (one step per 5 min); SAF-04 no conflicting signs; SAF-05 manual override within 10 s, always takes precedence |
| Performance efficiency | PER-01 latency ≤ 30 s (95th percentile); PER-02 re-evaluation every 60 s; PER-03 scalability: 500 sensor stations, 300 signs per corridor |
| Reliability & availability | REL-01 99.95% availability (≤ ~4.4 h/year); REL-02 no single point of failure, failover within 60 s; REL-03 detect faulty sensors within 2 min; REL-04 hardware −30 °C to +50 °C, IP65 |
| Accuracy & data quality | ACC-01 sensor accuracy (visibility ±10%, PM ±15%, road state ≥ 95%); ACC-02 ≥ 95% agreement with expert decisions, errors conservative in ≥ 99%; ACC-03 data older than 5 min flagged as stale; ACC-04 drift monitoring, retraining alert after 7 days |
| Transparency & accountability | EXP-01 explanation of every limit change within 5 s; EXP-02 tamper-proof logs kept ≥ 3 years for speeding fines; EXP-03 clock synchronisation ±100 ms |
| Security | SEC-01 only authenticated components/operators (TLS 1.3); SEC-02 authenticated and plausibility-checked external data; SEC-03 NIS2, IEC 62443; SEC-04 audit log of operator actions |
| Usability | USA-01 signs readable from ≥ 200 m (EN 12966); USA-02 operator override in ≤ 3 interactions / 30 s; USA-03 reason shown on sign (optional) |
| Maintainability | MAI-01 configurable thresholds without code changes; MAI-02 model updates without downtime after regression test; MAI-03 modular inputs; MAI-04 monitoring dashboard |
| Compatibility | COM-01 standard interfaces (DATEX II); COM-02 limits published to navigation apps within 60 s |
| Legal compliance | LEG-01 IG-L and StVO (Austria); LEG-02 GDPR if cameras are used |

---

## Run 3 – AI with Improved Prompt

**Model:** Claude Opus 5.5 (medium)

**Prompt:**
```
You are an experienced requirements engineer for safety-critical AI systems.

Project context (SpeedLimit system, MVP):
- A highway operator sets speed limits automatically. Default and maximum: 80 km/h.
- REQ1: When it is dark (illuminance below 500 millilux) or there is danger of
  black ice (more than 1000 micrometers water on the road and temperature below
  0 °C), a neural network decides by how much to reduce the speed limit, so that
  on average there is at most one near-accident per hour.
- REQ2: When poor air quality is predicted, an LLM (accessed via a third-party
  API) decides by how much to reduce the speed limit, based on air-quality data
  from another API.
- REQ3: Otherwise the speed limit is 80 km/h.
- Sensors deliver readings about once per hour.
- The system is high-risk under the EU AI Act (road traffic). The training data
  contains licence plates, which must be removed.
- A control centre operator acts as human-in-the-loop.
- Deployment: everywhere in the world, do not assume a specific country.

Task:
Define the non-functional requirements for this system.

Output format (one line per requirement):
NFR<number> (<Category>): <measurable statement with a number>.
Priority = <1-5, 1 = highest>. Stability = <High/Medium/Low>.
Rationale: <one sentence>.

Rules:
- Exactly 10 to 12 requirements, realistic for an MVP built by one student.
- Each requirement must be measurable and testable.
- Use "shall".
- Cover at least: safety, reliability, availability, accuracy (based on REQ1),
  performance, security, privacy, traceability, maintainability, cost.
- Include at least two requirements specific to the neural network or the LLM
  (e.g. non-determinism, API failure, retraining).
- Do not repeat functional requirements.
```

**Result (AI output):**

| ID | Category | Requirement | Prio | Stab. | Rationale |
|---|---|---|---|---|---|
| NFR1 | Safety | Never display a limit above 80 km/h or below 30 km/h; only 10 km/h steps (0 violations in 10,000 randomized test inputs). | 1 | High | Output limits must hold however the NN or LLM behaves. |
| NFR2 | Safety / Human oversight | If no valid decision is available, keep the last valid limit, or apply 60 km/h when REQ1 conditions are met, and alert the operator within 60 s. Operator overrides take effect within 60 s and take precedence. | 1 | High | EU AI Act requires effective human oversight; a model failure must not leave a dangerous limit. |
| NFR3 | Accuracy | The NN shall achieve ≤ 1.0 near-accidents per hour on average over ≥ 1,000 hours of held-out test data or validated simulation; ≥ 99% of errors conservative. | 1 | Medium | REQ1 sets the target, which needs a defined test basis. |
| NFR4 | Reliability – LLM | Temperature 0 and a fixed versioned prompt; ≥ 9 of 10 repeated calls return the same limit; 100% of unparsable or out-of-range responses rejected. | 2 | Medium | LLM outputs are non-deterministic and unstructured. |
| NFR5 | Reliability – APIs | Timeout 30 s, max. 2 retries, then fallback per NFR2; failure rate and latency monitored per hour. | 2 | Medium | Third-party APIs are outside the operator's control. |
| NFR6 | Availability | ≥ 99.5% per month, measured as share of hourly cycles with a valid published limit. | 2 | Medium | Realistic for a single-student MVP. |
| NFR7 | Performance | Publish the decision within 60 s of receiving a sensor reading (95th percentile), including any LLM call. | 3 | High | Sensors deliver hourly, so 60 s is negligible but testable. |
| NFR8 | Security | TLS 1.2+; API keys only in a secrets store (0 secrets in source code, automated scan); every operator action authenticated. | 2 | High | Manipulated inputs or unauthorized overrides affect a public road. |
| NFR9 | Privacy | Licence plates removed or irreversibly blurred before storage or training; manual audit of 1,000 images finds 0 readable plates. | 1 | High | Licence plates are personal data worldwide. |
| NFR10 | Traceability | 100% of decisions logged (timestamp, sensor values, triggered rule, model/prompt version, raw LLM response, displayed limit, override); tamper-evident, kept ≥ 6 months. | 2 | High | EU AI Act requires logging; every limit must be explainable. |
| NFR11 | Maintainability | Retraining and redeployment with one documented script in ≤ 4 h; deploy only after passing the NFR3 test; thresholds configurable without code changes. | 3 | Medium | Model drift and regional differences require safe, frequent updates. |
| NFR12 | Cost | Operating costs (LLM API, air-quality API, hosting) ≤ 100 € per month per highway segment at one decision per hour. | 4 | Low | API prices change often. |

*AI's stated assumption: the 30 km/h lower bound and the 60 km/h fallback are its own choices.*

---

## Reflection

| | Run 1 (without AI) | Run 2 (initial prompt) | Run 3 (improved prompt) |
|---|---|---|---|
| Number of NFRs | 6 | ~37 | 12 |
| Format | IMS style, partly with rationale | categories with IDs, no priority/stability | full IMS style with rationale |
| Measurable | only availability (1%) | almost all | all |
| Project-specific | partly (black ice, human-in-the-loop) | ✘ invented its own system (fog, cameras, 130 km/h, Austria) | ✔ REQ1–3, 80 km/h, thresholds, LLM, licence plates |
| AI-specific | ✘ | drift, stale data, conservative errors | LLM non-determinism (temperature 0), API failure, retraining |
| Main weaknesses | not measurable; "never increase" too strong; accuracy goal misread; functional and non-functional mixed | too many for an MVP; no priority; LLM and personal data missing | assumes licence plates are in *images*; several requirements combined in one; usability missing; 6-month log retention too short for fines |

**Run 1 (without AI):** I chose six different categories and put safety first, which was right for a high-risk system. However, most requirements were not measurable (e.g. "shall not make a wrong decision"), some were really functional (displaying a new limit, having a human-in-the-loop), "never increase the speed limit" was too strong (the limit could never return to 80 km/h), and I misread the accuracy goal of REQ1 (at most one near-accident per hour, not detecting one).

**Run 2 (AI, initial prompt):** The AI produced a very thorough, measurable list with good safety ideas (conservative fallback, gradual increase, override precedence) and AI-specific requirements (model drift, stale data). Without project context, however, it invented its own system: visibility sensors, cameras, limits up to 130 km/h and Austrian law. It missed the LLM, the near-accident target and the personal data, gave no priorities and produced far too many requirements for an MVP.

**Run 3 (AI, improved prompt):** With the project context, the IMS format and explicit rules, the result was project-specific, measurable and realistic for an MVP. The AI handled LLM non-determinism (temperature 0, rejecting invalid outputs) and API failures, and it stated its own assumptions (30 km/h minimum, 60 km/h fallback) transparently. Still, it made a context error: it assumed the licence plates are in images, although they are a text column in the accident CSV file. It also combined several requirements in one statement (NFR2) and left out usability because my prompt did not ask for it.

**Conclusion:** For non-functional requirements, AI is very strong at making requirements **measurable** and at covering many quality categories, which was my biggest weakness in run 1. Without context, however, it describes a generic system instead of ours. Even with context, it still needs a human to check facts about the data and to decide on values such as log retention or the fallback limit. The prompt determines which categories appear: a category missing from the prompt (usability) was missing from the answer.

**Which parts suit AI?** Formulating measurable values, finding AI-specific quality aspects, covering categories systematically.
**Which parts need a human?** Knowing the actual data, choosing realistic values for the project, resolving conflicts (e.g. log retention), and splitting combined requirements.

---

## Final Result

Merged from runs 1–3. Allowed output values and the fallback limit are project decisions (see README).

| ID | Category | Requirement | Prio | Stab. | Rationale |
|---|---|---|---|---|---|
| NFR1 | Safety | The system shall never display a speed limit above 80 km/h and shall only display values from the set {80, 70, 60, 50, 40, 30} km/h (0 violations in 10,000 randomized test inputs). | 1 | High | The output limits must hold however the neural network or the LLM behaves. |
| NFR2 | Safety (fail-safe) | If no valid decision is available (sensor, neural network, LLM or API failure), the system shall keep the last valid limit or, if the REQ1 conditions are met, apply 60 km/h, and it shall never raise the limit automatically in this case. | 1 | High | A component failure must not lead to a dangerous limit. |
| NFR3 | Human oversight | The control centre operator shall be alerted within 60 s of any failure, and any operator override shall take effect within 60 s and take precedence over all automatic decisions. | 1 | High | The EU AI Act requires effective human oversight for high-risk systems. |
| NFR4 | Accuracy | The neural network shall achieve on average ≤ 1.0 near-accidents per hour over ≥ 1,000 hours of validated simulation covering darkness and black ice, with ≥ 99% of its errors in the conservative direction (limit too low rather than too high). | 1 | Medium | REQ1 sets the near-accident target, which needs a defined test basis. |
| NFR5 | Reliability (LLM) | LLM calls shall use temperature 0 and a fixed, versioned prompt; 100% of responses that cannot be parsed or are outside the allowed value set shall be rejected and handled per NFR2. | 2 | Medium | LLM outputs are non-deterministic and can be hallucinated. |
| NFR6 | Reliability (APIs) | Each call to the LLM API or the air-quality API shall time out after 30 s and be retried at most 2 times before the fallback per NFR2 applies. | 2 | Medium | Third-party APIs are outside the operator's control. |
| NFR7 | Availability | The decision service shall publish a valid limit in ≥ 99.5% of all hourly cycles per month (MVP target; production target ≥ 99.9%). | 2 | Medium | Traffic is critical infrastructure, but the MVP runs on a single machine. |
| NFR8 | Performance | The system shall display the new speed limit within 60 s after receiving a sensor reading (95th percentile), including any LLM call. | 3 | High | Sensors deliver readings about once per hour, so 60 s is negligible but testable. |
| NFR9 | Security | All communication shall use TLS 1.2 or higher, API keys shall not appear in the source code (0 findings in an automated scan), and every operator action shall require authentication. | 2 | High | Manipulated inputs or unauthorized overrides would directly affect a public road. |
| NFR10 | Privacy | The training data shall contain 0 licence plates (automated check of all records), and the LLM shall receive only air-quality values, never personal data. | 1 | High | Licence plates are personal data and are not needed for the prediction (exercise 3). |
| NFR11 | Traceability | 100% of decisions shall be logged with timestamp, sensor values, triggered rule (REQ1/2/3), model and prompt version, raw LLM response, displayed limit and any override; logs shall be tamper-evident and kept for ≥ 3 years. | 2 | High | The EU AI Act requires logging, and speeding fines must remain legally verifiable. |
| NFR12 | Usability | A trained operator shall be able to override the limit in ≤ 3 interactions within 30 s. | 3 | Medium | Overrides are only effective if they are fast and simple. |
| NFR13 | Maintainability | The neural network shall be retrainable and redeployable with one documented script in ≤ 4 h, and a new model shall only be deployed after passing the NFR4 test. | 3 | Medium | Model drift requires safe updates that one person can carry out. |
| NFR14 | Cost | Operating costs (LLM API, air-quality API, hosting) shall not exceed 100 € per month at one decision per hour. | 4 | Low | The MVP must stay affordable; API prices change often. |
