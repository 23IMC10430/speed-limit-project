# Exercise 10: Human-in-the-Loop

**ExID:** SpeedLimit32b  
**Source:** SE4AI_Architecture_of_LLM_Powered_Applications_V800.pdf, slide 34  
**Task:** *Would you put a human (or even several humans) in the loop? Where exactly? What skills do they need?*

[← back to README](../README.md)

---

## Run 1 – Without AI

I would put a human in the loop when it comes to checks like:
- a **new software update**,
- whether the system **really excludes the drivers' licence plates**, because there we have a high risk.

The human shall have **expertise in the implementation of software versions**.

I would also put a human in the loop when it comes to the **rules (black ice or not)**.

---

## Run 2 – AI with Initial Prompt

**Model:** Claude Opus 5.5 (medium)

**Prompt:**
```
Would you put a human in the loop in an AI system that automatically sets
highway speed limits? Where exactly, and what skills do they need?
```

**Result (summary of the AI output):**

**Answer:** Yes, but not as a person approving every single change (that would slow the system down or turn the operator into a "rubber stamp" → automation bias). Instead: different levels of human involvement depending on the decision.

| Level | Phase | What the human does |
|---|---|---|
| **Human-in-command** | before deployment | sets the objective, hard bounds (e.g. never below 60 or above 130 km/h, max. 20 km/h drop between gantries) and hand-over situations; policy decisions of the road authority |
| **Human-on-the-loop** | routine operation | operator in the traffic control centre watches a dashboard and can override or freeze the system at any time |
| **Human-in-the-loop** | defined triggers | explicit approval before the system acts: accidents, wrong-way drivers, emergency corridors, road closures, low model confidence, conflicting sensor data, unusual recommendations, sensor failures or manipulation; safe default if nobody responds |
| **Human-over-the-loop** | afterwards | audits of logs, near-misses, overrides and outcomes; drift checks; feedback into the rules |

Legal accountability: a displayed speed limit is a legally binding order, so a named authority must stand behind it.

**Operator skills:** domain knowledge (traffic engineering), understanding of the system's limits and confidence scores, awareness of automation bias, authority and confidence to override, decisions under time pressure, coordination with police and emergency services, basic data literacy.

**Regulatory angle:** EU AI Act Annex III (critical infrastructure) and Art. 14 (human oversight: understand capabilities and limits, be aware of automation bias, interpret outputs, override, stop the system).

**Main design point:** place the human where their judgement adds something the system lacks (rare events, ambiguous data, value trade-offs, accountability), not everywhere just to satisfy the label.

---

## Run 3 – AI with Improved Prompt

**Model:** Claude Opus 5.5 (medium)

**Prompt:**
```
You are an expert in human oversight of high-risk AI systems.

Project context (SpeedLimit system, MVP):
- Default and maximum speed limit: 80 km/h. Allowed values: 80, 70, 60, 50, 40, 30.
- A neural network decides how much to reduce the limit when it is dark
  (below 500 millilux) or there is danger of black ice (water > 1000 µm and
  temperature < 0 °C). Goal: at most one near-accident per hour on average.
- An LLM (third-party API) decides how much to reduce the limit for poor air
  quality (air-quality data from another API).
- Sensors deliver readings about once per hour.
- High-risk under the EU AI Act (road traffic). Licence plates must be removed
  from the training data. On failure, a fallback limit of 60 km/h applies.

Task:
1. Would you put a human (or several humans) in the loop? Answer yes/no in one sentence.
2. Where exactly? Answer in a table with the columns:
   Role | Phase (training / before deployment / production / afterwards) |
   Level (human-in-command / in-the-loop / on-the-loop / over-the-loop) |
   What the human does | Trigger (when exactly)
   Treat the neural network and the LLM separately.
   Include checking that licence plates are removed and approving new model versions.
3. What skills do they need? For each role, list 3 skills.
4. Name one risk of too much human involvement.

Keep it concise (max. 1 page). Do not assume a specific country.
```

**Result (AI output):**

**1.** Yes: several humans, placed at specific points rather than on every decision. The hourly sensor rhythm makes real-time approval feasible where it matters, especially for the LLM.

**2. Where**

| Role | Phase | Level | What the human does | Trigger |
|---|---|---|---|---|
| Road authority (system owner) | Before deployment | In-command | Sets allowed values (80–30), fallback (60), target (≤ 1 near-accident/h) and when humans must decide | Initial setup; any change to rules or targets |
| Data protection officer | Training | In-the-loop | Checks a sample of the training data and the anonymisation pipeline; signs off the dataset | Each new or updated training dataset |
| Traffic safety engineer | Before deployment | In-the-loop | Validates the NN against the near-accident target incl. edge cases; checks that outputs are always allowed values | Each new NN version |
| Traffic safety engineer | Before deployment | In-the-loop | Tests the LLM with fixed test cases (consistency, allowed values, robustness to manipulated data) | Initial integration; any provider model update |
| Release approver (authority) | Before deployment | In-command | Formally approves or rejects new NN or LLM versions based on validation reports | Each release candidate |
| Traffic operator | Production | On-the-loop | Monitors NN decisions on a dashboard; can override or freeze | Continuous; must act on alerts (jump ≥ 20 km/h, conflicting sensors, missing readings) |
| Traffic operator | Production | In-the-loop | Approves each LLM-proposed reduction before it goes live; if not approved, the current limit stays | Every LLM reduction (hourly at most) |
| Traffic operator | Production | In-the-loop | Confirms the cause of a 60 km/h fallback and decides when normal operation resumes | Any failure (sensor, API, model) |
| Auditor / safety engineer | Afterwards | Over-the-loop | Reviews logs, overrides, near-accident rate and drift; feeds findings back | Monthly; after any incident or target breach |

**3. Skills**
- *Road authority:* risk-based policy setting · AI Act duties for high-risk systems · weighing safety against traffic flow and emissions
- *Data protection officer:* GDPR and anonymisation methods · dataset sampling and audit · documentation for conformity assessment
- *Traffic safety engineer:* road safety and speed-related accident mechanisms · ML evaluation (edge cases, metrics, drift) · LLM testing (non-determinism, prompt injection)
- *Release approver:* reading and challenging validation reports · change management and versioning · accountability for go/no-go decisions
- *Traffic operator:* judging plausible limits in context · awareness of automation bias and confidence to override · incident handling and escalation
- *Auditor:* log and statistical analysis · knowledge of model and data limitations · independence and clear reporting

**4. Risk of too much human involvement:** If operators had to approve every NN decision as well, routine approvals would lead to fatigue and rubber-stamping. Oversight would then exist only on paper, and delays in critical cases such as sudden black ice could leave an unsafe limit in place longer than the system alone would.

---

## Reflection

| | Run 1 (without AI) | Run 2 (initial prompt) | Run 3 (improved prompt) |
|---|---|---|---|
| Yes/no | implicitly yes | yes, but not on every decision | yes, several humans at specific points |
| Places | software updates, licence-plate check, black-ice rules | 4 levels (in-command, on-, in-, over-the-loop), generic triggers | 9 roles/places across all phases, NN and LLM separated |
| Skills | one role only (software versions) | operator only | 3 skills for each of 6 roles |
| Project-specific | ✔ licence plates, black ice | ✘ cameras, fog, 130 km/h, gantries | ✔ 80–30 km/h, 60 km/h fallback, hourly rhythm, LLM |
| Main weakness | production phase (real-time override) and LLM missing; skills for one role only | no project context; NN and LLM not distinguished | road maintenance crew (on-site confirmation of black ice) missing; LLM reductions are skipped if no operator approves |

**Run 1 (without AI):** I identified human checks before deployment (software updates, verifying that licence plates are removed) and for the black-ice rules. These are real human-in-the-loop points that the initial AI prompt missed. However, I did not cover the production phase (an operator who watches and overrides limits in real time), did not treat the LLM separately and named skills for only one role.

**Run 2 (AI, initial prompt):** The AI introduced a very useful structure with four levels of human involvement and the concept of automation bias: a human who approves everything becomes a "rubber stamp". Without project context, however, it described a generic system (cameras, fog, 130 km/h) and did not distinguish between the neural network and the LLM.

**Run 3 (AI, improved prompt):** With the project context and a required table, the AI produced a complete, project-specific plan with roles across all phases, NN and LLM treated separately, and three skills per role. A key insight: because sensors deliver readings only once per hour, an operator can realistically approve every LLM decision, but not every NN decision. Weaknesses: the road maintenance crew who can confirm black ice on site is missing, and if no operator approves an LLM reduction, a needed reduction for bad air is simply not applied.

**Conclusion:** The AI is good at structuring oversight (levels, phases, triggers) and at applying concepts like automation bias. My run 1 contributed project-specific checks (licence plates, software releases) that only appeared in the AI answer once I put them into the prompt. Deciding *where* human judgement really adds value, and what happens if the human does not respond, remains a design decision for me.

---

## Final Result

**Yes**, several humans, placed at specific points rather than on every decision: approving every decision would cause automation bias ("rubber-stamping"). Because sensor readings arrive about once per hour, real-time approval is realistic for the LLM decisions, which are the least predictable.

| Role | Phase | Level | What the human does | Trigger |
|---|---|---|---|---|
| Road authority (system owner) | Before deployment | Human-in-command | Sets the allowed values (80–30 km/h), the 60 km/h fallback, the target (≤ 1 near-accident/h) and when humans must decide | Initial setup; any change of rules or targets |
| Data protection officer | Training | Human-in-the-loop | Checks the training data and the anonymisation step; confirms that no licence plates remain; signs off the dataset | Each new or updated training dataset |
| ML / safety engineer | Before deployment | Human-in-the-loop | Validates the neural network against the near-accident target (incl. darkness plus black ice, sensor gaps) and tests the LLM with fixed test cases | Each new NN version; LLM integration and any provider model update |
| Release approver | Before deployment | Human-in-command | Formally approves or rejects new software, NN or LLM versions based on the validation reports | Each release candidate |
| Traffic operator | Production | Human-on-the-loop | Monitors the NN decisions on a dashboard; can override or freeze the system | Continuously; must act on alerts (jump ≥ 20 km/h, conflicting sensors, missing readings) |
| Traffic operator | Production | Human-in-the-loop | Approves each LLM-proposed reduction before it is displayed; if there is no response within 15 min, the more cautious of the two values (current limit or proposed limit) applies | Every LLM reduction (at most hourly) |
| Traffic operator | Production | Human-in-the-loop | Confirms the cause of a 60 km/h fallback and decides when normal operation resumes | Any failure (sensor, API, model) |
| Road maintenance crew | Production | Human-in-the-loop | Confirms or rejects black ice on site and reports it to the control centre | Black-ice alert from the system |
| Auditor | Afterwards | Human-over-the-loop | Reviews logs, overrides, near-accident rate and drift; feeds findings back to the system owner | Monthly; after any incident or target breach |

**Skills (3 per role)**
- **Road authority:** risk-based policy setting · EU AI Act duties for high-risk systems · weighing safety against traffic flow and emissions
- **Data protection officer:** GDPR and anonymisation methods · data sampling and audits · documentation for conformity assessment
- **ML / safety engineer:** road safety and accident mechanisms · ML evaluation (edge cases, metrics, drift) · LLM testing (non-determinism, prompt injection)
- **Release approver:** reading and challenging validation reports · change management and versioning · accountability for go/no-go decisions
- **Traffic operator:** judging plausible limits in context · awareness of automation bias and confidence to override · incident handling and escalation
- **Road maintenance crew:** recognising black ice and road conditions · winter service procedures · clear reporting to the control centre
- **Auditor:** log and statistical analysis · knowledge of model and data limitations · independence and clear reporting

**Risk of too much human involvement:** if operators also had to approve every NN decision, routine approvals would cause fatigue and rubber-stamping, and in urgent cases such as sudden black ice, waiting for approval could leave an unsafe limit in place.
