# Exercise 3: EU AI Act

**ExID:** SpeedLimit04  
**Source:** SE4AI_Requirements_Elicitation_V721.pdf, slide 21  
**Task:** *Is the Speed Limit System compliant with the relevant norms? Assume it is supposed to be deployed everywhere in the world.*

- [ ] No because …
- [ ] Yes because …
- [ ] Yes, but only with the following technical and organizational measures: …

[← back to README](../README.md)

---

## Run 1 – Without AI

Handwritten notes (lower half of the page; the upper half is the revised stakeholder list for exercise 2):

![Run 1 handwritten notes](images/02_eu_ai_act_run1_handwritten.jpg)

Transcription:

**Answer:** Yes, because according to the AI Act this project has a high risk when it comes to critical infrastructure like a highway project where AI is used. The company needs to take care of some specifications and obligations, but it is allowed.

**Important obligations:**
- **GDPR (DSGVO) – personal data** such as licence plates and injured persons: restriction of the data; the company needs to handle this data carefully, no publishing allowed → remove or pseudonymise.
- **EU AI Act – high risk:** the company needs to tell its clients that it uses an LLM.
- **Human-in-the-loop:** a control centre operator (expert) who confirms or overrides AI-proposed limits.
- **Logging of every decision:** with inputs and displayed limit (output).
- **Output restriction:** only to the allowed information of the CSV data.
  *Clarification: the LLM is restricted in which data it may access – it must not receive or extract personal data such as names of persons involved in accidents or licence plates.*

---

## Run 2 – AI with Initial Prompt

**Model:** Claude Opus 5.5 (medium)

**Prompt:**
```
Is an AI system that automatically sets highway speed limits based on weather,
light and air quality compliant with the EU AI Act?
```

**Result (summary of the AI output):**

- **Short answer:** Not prohibited, but almost certainly **high-risk**. Compliance depends on how the system is built, documented and operated.
- **AI system? (Art. 3(1)):** Fixed rules written by engineers are probably not an AI system; an ML model trained on data is.
- **Prohibited practice? (Art. 5):** No.
- **Risk classification:** high-risk under **Annex III, point 2** (safety components in the management and operation of road traffic). The Art. 6(3) exception (narrow procedural or preparatory task) is very weak, because the system makes the operative decision.
- **Provider obligations:** risk management (Art. 9), data governance (Art. 10), technical documentation (Art. 11), logging (Art. 12), transparency and instructions for use (Art. 13), human oversight (Art. 14), accuracy, robustness and cybersecurity (Art. 15), quality management (Art. 17), conformity assessment by internal control, EU declaration of conformity and CE marking (Art. 43(2)), post-market monitoring and incident reporting (Art. 72–73), registration at national level (Art. 49(5)).
- **Deployer obligations (Art. 26):** use according to instructions, assign competent human oversight, monitor operation and keep logs.
- **Exam point:** the fundamental rights impact assessment (Art. 27) explicitly excludes Annex III point 2 systems.
- **Timing:** Digital Omnibus on AI → high-risk rules for Annex III systems apply from **2 December 2027** (previously 2 August 2026).
- **Other law:** national traffic law (assumed: Austrian StVO), GDPR "if cameras or vehicle data are added", NIS2 (critical infrastructure).

---

## Run 3 – AI with Improved Prompt

**Model:** Claude Opus 5.5 (medium)

**Prompt:**
```
You are an expert in AI regulation and requirements engineering.

Project context (SpeedLimit system):
- A highway operator sets speed limits automatically.
- A neural network (trained on sensor data and accident records) decides by how
  much to reduce the speed limit when it is dark or there is danger of black ice.
- An LLM (accessed via a third-party API) decides whether and by how much to
  reduce the speed limit based on air-quality data queried via another API.
- Otherwise the speed limit is 80 km/h.
- The training data contains personal data: licence plates, damage amounts and
  numbers of injured persons.
- The system is supposed to be deployed everywhere in the world.

Task:
Is the SpeedLimit system compliant with the relevant norms?
Answer by choosing exactly one option:
[ ] No because ...
[ ] Yes because ...
[ ] Yes, but only with the following technical and organizational measures: ...

Requirements for your answer:
1. Give the risk classification under the EU AI Act with a short justification.
2. Cover the neural network AND the LLM component separately
   (including the role of the LLM provider as a general-purpose AI provider).
3. Cover GDPR with respect to the personal data in the training data.
4. Explain what "deployed everywhere in the world" means: name the problem of
   different jurisdictions in general, without focusing on a single country.
5. List at least 10 measures in a table with the columns:
   Measure | Technical or organizational | Legal basis | Responsible role
6. Include fail-safe behaviour if sensors, the LLM or an API fail.
7. Keep the answer concise (max. 1 page) and do not assume a specific country.
```

**Result (AI output, slightly shortened):**

**[x] Yes, but only with the following technical and organizational measures.** Nothing is prohibited, but in its current design the system is not yet compliant: it lacks a high-risk compliance framework, processes unnecessary personal data, relies on an LLM for safety-relevant decisions and has no defined failure behaviour.

1. **Risk classification:** high-risk under Art. 6(2) and Annex III, point 2. The Art. 6(3) exception does not apply. The highway operator is both **provider** (develops the system and puts it into service under its own name) and **deployer**. High-risk obligations apply from 2 December 2027.
2. **Components:**
   - *Neural network:* core high-risk component; Arts. 9–15 apply in full. Training data must cover rare edge cases (sudden ice, sensor drift).
   - *LLM:* the third-party model is a general-purpose AI model; its provider has GPAI obligations (Art. 53, plus Art. 55 if systemic risk). This does not make the operator's system compliant: the operator stays responsible for the whole system (Arts. 16, 25). LLM output is non-deterministic and can hallucinate, which conflicts with Art. 15 → output must be constrained and validated, or replaced by a deterministic rule.
3. **GDPR:** licence plates and damage amounts are personal data; numbers of injured persons become health data (Art. 9) if linkable to individuals. Legal basis needed (Art. 6(1)(e)/(f), compatibility test Art. 6(4)). Data minimisation (Art. 5(1)(c)): licence plates are not needed → delete, anonymise or pseudonymise. Also DPIA (Art. 35), storage limitation, security (Art. 32), Chapter V safeguards for non-EU API providers.
4. **"Deployed everywhere in the world":** no single "global compliance" exists. Each jurisdiction has its own AI rules, data-protection and data-localisation laws, transfer rules, traffic law (who may set limits, legal validity, units km/h vs. mph, legal maximums) and liability regimes. A fixed default of 80 km/h may itself be unlawful or unsafe in some places. The EU AI Act applies extraterritorially whenever the system or its output is used in the EU (Art. 2). → separate legal assessment and configurable jurisdiction profile per market.

**Measures:**

| # | Measure | T/O | Legal basis | Responsible role |
|---|---|---|---|---|
| 1 | Risk management system across the lifecycle, including edge cases | O | AI Act Art. 9 | Provider |
| 2 | Remove licence plates; anonymise or pseudonymise accident data | T | GDPR Art. 5(1)(c), 25 | Controller (operator) |
| 3 | DPIA and documented legal basis, including the Art. 6(4) compatibility test | O | GDPR Art. 6, 9, 35 | Controller, DPO |
| 4 | Data governance: representative, bias-checked and validated training data | T/O | AI Act Art. 10 | Provider |
| 5 | Constrain LLM output to predefined values plus a deterministic plausibility check, or replace it with rules | T | AI Act Art. 15 | Provider |
| 6 | Written agreement and documentation from the GPAI provider | O | AI Act Art. 25(4), 53 | Provider, GPAI provider |
| 7 | Fail-safe: on sensor, NN, LLM or API failure, switch to a conservative fallback limit instead of 80 km/h, never raise the limit automatically, alert operators | T | AI Act Art. 15(4) | Provider |
| 8 | Human oversight: control-room staff can see, override and stop the system; staff are trained | T/O | AI Act Art. 14, 26 | Deployer |
| 9 | Automatic logging of inputs, outputs and overrides | T | AI Act Art. 12, 26(6) | Provider, Deployer |
| 10 | Cybersecurity against data poisoning, API spoofing and sensor manipulation | T | AI Act Art. 15; GDPR Art. 32; critical-infrastructure security law | Provider |
| 11 | QMS, technical documentation, conformity assessment, CE marking, registration | O | AI Act Art. 11, 17, 43, 49 | Provider |
| 12 | Post-market monitoring and serious-incident reporting | O | AI Act Art. 72, 73 | Provider, Deployer |
| 13 | Per-jurisdiction legal review and configurable profiles (limits, units, data residency) | O/T | Local AI, data-protection and traffic law | Provider, Legal |
| 14 | Transfer safeguards for non-EU APIs (e.g. SCCs) | O | GDPR Chapter V | Controller |

**Conclusion (AI):** The system can only be operated lawfully with measures 1–14. The most important are the fail-safe, constraining the LLM, removing personal data from training, and a separate legal assessment for each jurisdiction.

---

## Reflection

| | Run 1 (without AI) | Run 2 (initial prompt) | Run 3 (improved prompt) |
|---|---|---|---|
| Answer box | "Yes, because" (but with conditions → really "Yes, but …") | no box (format not requested) | "Yes, but only with …" |
| Risk class | high risk (critical infrastructure) ✔ | high risk, Annex III point 2 ✔ | high risk, Annex III point 2 ✔ |
| GDPR / personal data | ✔ licence plates and injured persons, pseudonymise | ✘ only "if cameras are added" | ✔ detailed incl. health data, DPIA |
| LLM component | transparency towards clients | ✘ not mentioned | ✔ GPAI provider, constrain LLM output |
| Worldwide deployment | ✘ missing | ✘ missing, assumed Austria | ✔ jurisdiction profiles, extraterritorial effect |
| Measures | 5, not marked T/O | obligations listed by article | 14 in a table with T/O, legal basis, role |
| Fail-safe | ✘ missing | partly (robustness) | ✔ conservative fallback, never raise automatically |

**Run 1 (without AI):** I identified the most important points myself: high risk because of critical infrastructure, GDPR for licence plates and injured persons (pseudonymisation), human-in-the-loop and logging. I also restricted which data the LLM may access (no personal data such as names or licence plates) – a point that neither AI run stated explicitly. I ticked the wrong box ("Yes, because" instead of "Yes, but only with …"), did not mark the measures as technical or organizational, and did not consider worldwide deployment or failure behaviour.

**Run 2 (AI, initial prompt):** The AI gave a legally very detailed answer with article numbers, provider and deployer obligations, the new application date from the Digital Omnibus and additional laws (NIS2). Without project context, however, it missed the LLM component and the personal data in the training set, assumed Austria and ignored worldwide deployment. It also did not use the required answer format.

**Run 3 (AI, improved prompt):** With a role, the project context, the required format and explicit requirements, the AI produced a complete, structured answer. New insights: the operator is both provider and deployer; the non-deterministic LLM conflicts with the robustness requirement and must be constrained; a fixed default of 80 km/h may itself be unlawful in some countries; a fail-safe must never raise the limit automatically. The answer exceeded the requested one-page limit.

**Conclusion:** For legal questions, AI is very useful: it knows article numbers and recent changes (e.g. the Digital Omnibus) that would take a non-lawyer a long time to find. This confirms the statement from the lecture that "AI can be very helpful" for legal requirements. However, legal statements must be verified against the original sources, because errors have serious consequences. The project context made the biggest difference: only in run 3 did the AI address the project-specific risks (LLM, personal data in the training set).

**Which parts suit AI?** Finding the relevant articles, classifying the system, listing obligations systematically.
**Which parts need a human?** Providing the project context (e.g. that the training data contains licence plates), checking the answer against the original legal text, and deciding which measures are realistic for the project.

---

## Final Result

**[x] Yes, but only with the following technical and organizational measures.**

**Justification:** No practice of the SpeedLimit system is prohibited under Art. 5 EU AI Act. However, it is a **high-risk AI system** under Annex III, point 2 (safety component in the management and operation of road traffic), and its training data contains personal data under the GDPR. It can therefore only be operated lawfully with the following measures. Because the system is to be deployed worldwide, a separate legal assessment is needed for every jurisdiction.

| # | Measure | T/O | Legal basis | Responsible role |
|---|---|---|---|---|
| 1 | Remove licence plates from the training data; pseudonymise or anonymise accident data | T | GDPR Art. 5(1)(c), 25 | Operator (controller) |
| 2 | Data protection impact assessment and documented legal basis for reusing accident data | O | GDPR Art. 6, 9, 35 | Operator, data protection officer |
| 3 | Risk management system across the whole lifecycle, including rare edge cases | O | AI Act Art. 9 | Provider |
| 4 | Data governance: representative, validated training data (incl. black ice, sensor failures) | T/O | AI Act Art. 10 | Provider |
| 5 | Restrict the data the LLM may access: only air-quality values are sent to the LLM, never personal data (names, licence plates) | T | GDPR Art. 5(1)(c), 25, Chapter V | Provider |
| 6 | Constrain the LLM output to a fixed range of allowed reductions, with a deterministic plausibility check | T | AI Act Art. 15 | Provider |
| 7 | Fail-safe: if a sensor, the neural network, the LLM or an API fails, switch to a conservative fallback limit, never raise the limit automatically, and alert the operators | T | AI Act Art. 15 | Provider |
| 8 | Human oversight: control centre operators can see, confirm, override and stop the system | T | AI Act Art. 14 | Provider, deployer |
| 9 | Training of the control centre operators | O | AI Act Art. 26 | Deployer |
| 10 | Automatic logging of every decision (inputs, output, model version, overrides) | T | AI Act Art. 12, 26 | Provider, deployer |
| 11 | Cybersecurity against data poisoning, API spoofing and sensor manipulation | T | AI Act Art. 15; NIS2 | Provider |
| 12 | Technical documentation, quality management, conformity assessment, CE marking, registration | O | AI Act Art. 11, 17, 43, 49 | Provider |
| 13 | Contract and documentation from the LLM provider (GPAI) | O | AI Act Art. 25, 53 | Provider, LLM provider |
| 14 | Post-market monitoring and reporting of serious incidents | O | AI Act Art. 72, 73 | Provider, deployer |
| 15 | Per-jurisdiction legal review and configurable country profiles (limits, units, data residency) | O/T | Local AI, data protection and traffic law | Provider, legal specialist |
| 16 | Transfer safeguards if data is sent to non-EU API providers | O | GDPR Chapter V | Operator (controller) |

**Open issues:**
- Who acts as the human-in-the-loop, and does the operator confirm every LLM decision? (→ exercise 10)
- Which fallback limit applies in case of failure? (→ exercises 8/9, architecture)
