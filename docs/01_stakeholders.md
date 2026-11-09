# Exercise 2: Stakeholder Identification

**ExID:** SpeedLimit01  
**Source:** SE4AI_Requirements_Elicitation_V721.pdf, slide 10  
**Task:** *Who are the stakeholders of the SpeedLimit project?*  

[← back to README](../README.md)

---

## Run 1 – Without AI

Handwritten notes:

![Run 1 handwritten notes](images/01_stakeholders_run1_handwritten.jpg)

Transcription:

| # | Stakeholder | Reason |
|---|---|---|
| 1 | Driver | Customer who drives on the highway and wants to drive safely |
| 2 | Truck driver | Different driving conditions than normal drivers |
| 3 | Motorcycle driver | Different conditions for speed reduction |
| 4 | Animal protection organization | Looking after animals in danger |
| 5 | Weather expert | Advisor for the neural network |
| 6 | Lighting expert | Advisor for the neural network |
| 7 | Accident expert | When it comes to black ice |
| 8 | Air quality expert / LLM | To see whether the LLM can be relied on |
| 9 | Speed reduction specialist | – |
| 10 | Sensor specialist | Helping with the implementation |
| 11 | Other speed limit companies | Sharing experiences |
| 12 | Legal specialist | EU AI Act usage |

---

## Run 2 – AI with Initial Prompt

**Model:** Claude Opus 5.5 (medium)

**Prompt:**
```
Who are the stakeholders of a project where a highway speed limit is set
automatically based on weather, light and air quality?
```

**Result (summary of the AI output):**

| Group | Stakeholders |
|---|---|
| Primary stakeholders (directly affected) | Drivers (private motorists, commuters, tourists); professional drivers and logistics companies; motorcyclists and other vulnerable road users; emergency services |
| Operators and authorities | Highway operator (assumed: ASFINAG); ministry of transport (assumed: BMIMI); federal states and environmental agencies; traffic police and enforcement; courts and legal bodies |
| Data and technology providers | Weather services; air-quality monitoring networks; sensor, camera and signage manufacturers; software and AI developers, system integrators, maintenance staff; navigation/map providers and car manufacturers (ISA) |
| Indirectly affected | Residents near the highway; environmental and health organisations; automobile clubs (ÖAMTC, ARBÖ); insurance companies; businesses and the economy; general public and media; taxpayers |
| Oversight and regulation | Data protection authorities; standards bodies and EU regulators (ITS directives, possibly EU AI Act) |

---

## Run 3 – AI with Improved Prompt

**Model:** Claude Opus 5.5 (medium)

**Prompt:**
```
You are an experienced requirements engineer for AI systems.

Project context:
A highway operator company keeps records of the current speed limit, weather,
lighting conditions and accident history (including near-accidents).
- A neural network decides by how much to reduce the speed limit when it is dark
  (illuminance below 500 millilux) or there is danger of black ice
  (more than 1000 micrometers of water on the road and temperature below 0 °C).
  Goal: on average at most one near-accident per hour.
- An LLM decides, based on the current air quality (queried via an API),
  whether and by how much to reduce the speed limit.
- Otherwise the speed limit is 80 km/h.
- Training data: sensor readings (light, temperature, water, wind, humidity,
  noise, traffic, air pressure) and accident records including licence plates,
  damage, injured persons and near-accident details.
- The system is supposed to be deployed everywhere in the world.

Task:
Identify the stakeholders of this project.

Output format:
A table with these columns:
1. Stakeholder
2. Group (e.g. directly affected / operator & project team / authorities &
   regulation / technology & data providers / indirectly affected)
3. Interest or concern (one sentence)
4. Influence on the project (high / medium / low)
5. Best elicitation method according to the Kano model
   (interview / observation or prototype / document analysis / creativity methods)

Rules:
- Do not assume a specific country; use generic role names.
- Explicitly consider AI-specific stakeholders (data, neural network, LLM, APIs).
- Consider who could act as a human-in-the-loop.
- Maximum 25 stakeholders, most important first.
```

**Result (AI output):** 🧑‍✈️ = candidate for a human-in-the-loop role

| # | Stakeholder | Group | Interest or concern | Influence | Elicitation method (AI) |
|---|---|---|---|---|---|
| 1 | Highway operator (client and sponsor) | Operator & project team | Wants fewer accidents (at most 1 near-accident per hour) at acceptable cost, without taking on legal liability for wrong limits. | High | Interview |
| 2 | 🧑‍✈️ Traffic control centre operators | Operator & project team | Need to monitor, understand, confirm or override the speed limits the AI proposes in real time. | High | Observation or prototype |
| 3 | Road traffic authorities and legislators (per jurisdiction) | Authorities & regulation | Require automatically set limits to be legally valid, correctly signed and consistent with national traffic law. | High | Document analysis |
| 4 | AI regulators and conformity assessment bodies | Authorities & regulation | Expect risk management, transparency, human oversight and documentation for a safety-critical AI system in infrastructure. | High | Document analysis |
| 5 | Data protection authorities | Authorities & regulation | Require lawful, minimised processing of personal data such as licence plates and injury records. | High | Document analysis |
| 6 | Data subjects in accident records | Directly affected | Want their personal and health-related data protected, not reused without purpose, and deleted when no longer needed. | Low | Document analysis |
| 7 | Data scientists and neural-network developers | Operator & project team | Need representative, correctly labelled training data and a clear, measurable definition of "near-accident". | High | Interview |
| 8 | Prompt and LLM integration engineers | Operator & project team | Need deterministic, testable LLM outputs within allowed ranges, although LLMs are non-deterministic and can hallucinate. | High | Interview |
| 9 | LLM provider | Technology & data providers | Compliant use under terms of service, availability limits, model versioning, responsibility for outputs. | Medium | Document analysis |
| 10 | Air-quality API provider | Technology & data providers | Data accuracy, update frequency, worldwide coverage, licensing and service levels of the API. | Medium | Document analysis |
| 11 | Sensor manufacturers and maintenance staff | Technology & data providers | Need calibrated, reliable sensors so that thresholds (500 mlx, 1000 µm, 0 °C) are measured correctly. | Medium | Document analysis |
| 12 | 🧑‍✈️ Data stewards and annotators | Operator & project team | Check and label historic accident and near-accident data consistently. | Medium | Interview |
| 13 | Drivers (private motorists) | Directly affected | Want safe, understandable and not seemingly arbitrary speed limits. | Medium | Observation or prototype |
| 14 | Professional drivers and logistics companies | Directly affected | Need predictable travel times and no unnecessary slowdowns. | Medium | Interview |
| 15 | Traffic police and enforcement | Authorities & regulation | Need the displayed limit to be logged and provable so fines can be enforced. | High | Interview |
| 16 | 🧑‍✈️ Road maintenance and winter service crews | Operator & project team | Can confirm black ice on site and coordinate de-icing with speed reductions. | Medium | Observation or prototype |
| 17 | Emergency services | Directly affected | Want fewer and less severe accidents and safe access to accident sites. | Medium | Interview |
| 18 | Vulnerable road users (e.g. motorcyclists) | Directly affected | Face higher risk from darkness and black ice. | Low | Observation or prototype |
| 19 | Environmental and public-health agencies | Authorities & regulation | Expect air-quality-based limits to reduce emissions and health impacts measurably. | Medium | Interview |
| 20 | 🧑‍✈️ Independent AI auditors and ethics board | Authorities & regulation | Review bias, explainability and safety, and sign off before deployment and model updates. | Medium | Document analysis |
| 21 | Local highway operators and partners in other countries | Operator & project team | Need adaptation to local units (km/h vs. mph), sign standards, climate zones and laws. | High | Interview |
| 22 | Courts and legal advisors | Authorities & regulation | Require every decision to be traceable and explainable in case of disputes. | Medium | Document analysis |
| 23 | Vehicle, navigation and ISA providers | Technology & data providers | Want machine-readable, real-time limit data. | Low | Creativity methods |
| 24 | Insurance companies | Indirectly affected | Lower claims, clear liability rules, access to accident statistics. | Low | Interview |
| 25 | Residents near highways | Indirectly affected | Want less noise and air pollution. | Low | Creativity methods |

Additional points raised by the AI:
- **Human-in-the-loop:** control centre operators can override at runtime; maintenance crews can verify black ice; it must be clarified whether the LLM output is applied automatically or confirmed by a human.
- **Data minimisation:** licence plates are probably not needed to predict near-accidents → remove or pseudonymise.
- **Global deployment:** 80 km/h default, units and thresholds (e.g. 0 °C) must be validated per jurisdiction.
- **Goal conflict:** "at most one near-accident per hour" vs. short travel times for professional drivers.

---

## Reflection

| | Run 1 (without AI) | Run 2 (initial prompt) | Run 3 (improved prompt) |
|---|---|---|---|
| Number of stakeholders | 12 | ~30 | 25 |
| Structure | numbered list with reasons, no groups | 5 groups | table with group, interest, influence, method |
| Strengths | domain experts (weather, lighting, accidents, sensors, neural networks); different driver groups (trucks, motorcycles); legal specialist; reasons for each stakeholder | broad coverage: authorities, police, residents, insurers, data protection | project-specific (LLM provider, API, data scientists, licence plates), global view, human-in-the-loop, goal conflict |
| Weaknesses | client, authorities, police, residents and data protection missing; no prioritisation | assumed Austria; no project context → AI-specific stakeholders missing; no prioritisation | Kano model partly wrong; domain experts from run 1 missing |

**Run 1 (without AI):** I found 12 stakeholders, mainly different driver groups and domain experts, plus a legal specialist and an animal protection organization. I missed the client (the highway operator), authorities, police, residents and data protection.

**Run 2 (AI, initial prompt):** The AI produced about 30 well-grouped stakeholders. However, it assumed Austria without being asked, and because the prompt contained no project context, it missed AI-specific stakeholders such as the LLM provider, the air-quality API provider and the data scientists.

**Run 3 (AI, improved prompt):** Adding a role, the project context, an output format and rules led to a project-specific, prioritised table including human-in-the-loop candidates, global deployment issues and a goal conflict. However, the AI misrepresented the Kano model: it assigned prototypes to excitement requirements (according to the lecture, prototypes and observation belong to basic requirements) and did not treat legal requirements (document analysis) separately. It also omitted the domain experts from run 1.

**Conclusion:** AI is very suitable for broad, structured brainstorming of stakeholders once it gets enough context. Human input remains necessary to check methodological correctness (Kano model) and to contribute domain knowledge. The quality of the result depends strongly on the prompt: role, context, output format and explicit rules made the biggest difference.

**Which parts suit AI?** Finding many stakeholder groups quickly, structuring them, and pointing out regulatory and data-related stakeholders.
**Which parts need a human?** Checking the method against the lecture, adding domain knowledge, and deciding which stakeholders really matter for this project.

---

## Final Result

> Merged from runs 1–3; elicitation methods corrected according to the lecture (Basic → observation/prototype, Legal → document analysis, Excitement → creativity methods, Performance → interview).

| # | Stakeholder | Group | Interest or concern | Influence | Elicitation method |
|---|---|---|---|---|---|
| 1 | Highway operator (client and sponsor) | Operator & project team | Fewer accidents at acceptable cost, no legal liability for wrong limits | High | Interview |
| 2 | 🧑‍✈️ Traffic control centre operators | Operator & project team | Monitor, confirm or override AI-proposed limits in real time | High | Observation / prototype |
| 3 | Road traffic authorities and legislators | Authorities & regulation | Legally valid, correctly signed limits | High | Document analysis |
| 4 | AI regulators (EU AI Act) | Authorities & regulation | Risk management, transparency, human oversight | High | Document analysis |
| 5 | Data protection authorities | Authorities & regulation | Lawful, minimised processing of licence plates and injury data | High | Document analysis |
| 6 | Traffic police and enforcement | Authorities & regulation | Logged, provable limits so fines can be enforced | High | Interview |
| 7 | Data scientists / neural-network developers | Operator & project team | Clean training data, measurable definition of "near-accident" | High | Interview |
| 8 | LLM integration engineers | Operator & project team | Testable LLM outputs within allowed ranges | High | Interview |
| 9 | Local operators in other countries | Operator & project team | Local units, laws, climate zones | High | Interview |
| 10 | Drivers (private motorists) | Directly affected | Safe, understandable, fair limits | Medium | Observation / prototype |
| 11 | Professional drivers, truck drivers, logistics companies | Directly affected | Predictable travel times, no unnecessary slowdowns | Medium | Interview |
| 12 | Vulnerable road users (e.g. motorcyclists) | Directly affected | Higher risk in darkness and black ice | Low | Observation / prototype |
| 13 | Emergency services | Directly affected | Fewer accidents, safe access to accident sites | Medium | Interview |
| 14 | Domain experts: weather, lighting, road safety/accidents, air quality | Operator & project team | Provide expert knowledge for thresholds and features | Medium | Interview |
| 15 | Sensor manufacturers and maintenance staff | Technology & data providers | Calibrated, reliable sensors | Medium | Document analysis |
| 16 | 🧑‍✈️ Road maintenance and winter service crews | Operator & project team | Confirm black ice on site, coordinate de-icing | Medium | Observation / prototype |
| 17 | LLM provider | Technology & data providers | Terms of service, availability, model versioning | Medium | Document analysis |
| 18 | Air-quality API provider | Technology & data providers | Data accuracy, coverage, service levels | Medium | Document analysis |
| 19 | 🧑‍✈️ Independent AI auditors / ethics board | Authorities & regulation | Review bias, explainability, safety before deployment | Medium | Document analysis |
| 20 | Environmental and public-health agencies | Authorities & regulation | Measurable reduction of emissions and health impacts | Medium | Interview |
| 21 | Courts and legal advisors | Authorities & regulation | Traceable, explainable decisions | Medium | Document analysis |
| 22 | Data subjects in accident records | Directly affected | Protection of personal data | Low | Document analysis |
| 23 | Residents near highways | Indirectly affected | Less noise and air pollution | Low | Interview |
| 24 | Environmental / animal protection organisations | Indirectly affected | Environmental impact, wildlife near highways | Low | Interview |
| 25 | Insurance companies | Indirectly affected | Lower claims, clear liability | Low | Interview |
| 26 | Navigation, vehicle and ISA providers | Technology & data providers | Real-time, machine-readable limit data | Low | Creativity methods |
| 27 | Operators of similar systems (competing products) | Requirements source | Experience from existing adaptive speed-limit systems | – | Document analysis / interview |
| 28 | Legal specialist | Operator & project team | Interprets the EU AI Act, GDPR and traffic law for the project | High | Document analysis |
| 29 | Speed reduction / traffic safety specialist | Operator & project team | Knows which reductions are effective and accepted by drivers | Medium | Interview |

**Open issues to clarify with stakeholders:**
- Is the LLM output applied automatically, or does a control centre operator confirm it? (→ exercise 10, human-in-the-loop)
- Remove or pseudonymise licence plates in the training data? (→ exercise 3, EU AI Act; exercise 6, data cleaning)
- Goal conflict between safety target and travel time.
