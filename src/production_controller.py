"""ProductionController: runs one decision cycle (one hour) in the production phase.

Order (see the sequence diagram, exercise 11):
features -> WeatherLightDecider -> AirQualityDecider -> operator approval
-> SpeedLimitCombiner -> OutputGuardrail -> SignDisplay -> DecisionLogKeeper
Any failure -> FallbackHandler (decisions J, 23).
"""
from src import (air_quality_decider, config, fallback_handler, output_guardrail,
                 speed_limit_combiner, weather_light_decider)
from src.data_cleaner import clean_current_values
from src.data_pipeline import load_schema
from src.feature_builder import build_row_from_values
from src.feature_normalizer import normalize

SENSOR_INPUTS = ["light", "water", "temperature", "traffic", "windStrength"]


class ProductionController:
    def __init__(self, model, sign_display, log_keeper, propose_air_quality=air_quality_decider.propose):
        self.model = model
        self.sign = sign_display
        self.log = log_keeper
        self.propose_air_quality = propose_air_quality
        _, _, self.ranges = load_schema()

    def run_cycle(self, sensor_values, air_quality=None, approve=lambda proposal: True):
        """Run one decision cycle and return a trace of all steps (shown in the GUI).

        sensor_values: {"light", "water", "temperature", "traffic", "windStrength"}
        air_quality: manual values {"pm10", "pm2_5", "no2"} or None (-> fetched from the API)
        approve: operator approval callback for LLM reductions: True / False / None (no answer)
        """
        trace = {"steps": []}

        override = self.log.active_override()
        if override is not None:
            output_guardrail.publish(override, self.sign)
            trace["final_limit"] = override
            trace["steps"].append(f"Active operator override {override} km/h -> no automatic decision (NFR3)")
            self.log.log("decision_skipped", reason="active override", limit=override)
            return trace

        # 1. Clean the current values (DataCleaner)
        cleaned = clean_current_values(sensor_values, self.ranges)
        trace["sensor_values"] = cleaned
        missing = [name for name in SENSOR_INPUTS if cleaned.get(name) is None]
        if missing:
            return self._fallback(trace, f"missing or implausible sensor values: {', '.join(missing)}")

        # 2. Features (FeatureBuilder -> FeatureNormalizer)
        row = build_row_from_values(cleaned["light"], cleaned["water"], cleaned["temperature"],
                                    cleaned["traffic"], cleaned["windStrength"])
        is_dark, ice = int(row["isDark"][0]), int(row["blackIceRisk"][0])
        trace["flags"] = {"isDark": is_dark, "blackIceRisk": ice}
        trace["steps"].append(f"Flags: isDark = {is_dark}, blackIceRisk = {ice}")
        normalized = normalize(row, self.ranges)

        # 3. Weather/light proposal (WeatherLightDecider + NearAccidentModel)
        weather = weather_light_decider.decide(normalized, is_dark, ice, self.model)
        trace["weather"] = weather
        trace["steps"].append(f"Weather/light proposal: {weather['limit']} km/h ({weather['reason']})")
        if weather["warning"]:
            trace["warning"] = weather["warning"]

        # 4. Air-quality proposal (AirQualityDecider -> API, prompt, LLM, validator)
        try:
            air = self.propose_air_quality(air_quality)
        except air_quality_decider.AirQualityDecisionError as error:
            return self._fallback(trace, f"air-quality part failed: {error}")
        trace["air_quality"] = air
        trace["steps"].append(f"Air-quality proposal (LLM, prompt {air['prompt_version']}): {air['limit']} km/h "
                              f"- raw answer {air['raw_answer']!r}")

        # 5. Operator approval of an LLM reduction (decision 9)
        air_limit = air["limit"]
        if air_limit < config.DEFAULT_LIMIT:
            decision = approve(air)
            if decision is True:
                trace["approval"] = "approved"
            elif decision is False:
                trace["approval"] = "rejected by the operator -> no air-quality reduction"
                air_limit = config.DEFAULT_LIMIT
            else:
                trace["approval"] = f"no answer within {config.APPROVAL_TIMEOUT_MINUTES} min -> more cautious value"
            trace["steps"].append(f"Operator approval: {trace['approval']}")
        else:
            trace["approval"] = "not needed (no reduction)"

        # 6. Combine (lower limit wins)
        combined = speed_limit_combiner.combine(weather["limit"], air_limit)
        trace["steps"].append(f"Combined: min({weather['limit']}, {air_limit}) = {combined} km/h")

        # 7. Output guardrail -> sign
        if not output_guardrail.publish(combined, self.sign):
            return self._fallback(trace, f"guardrail rejected {combined}")
        trace["final_limit"] = combined
        trace["steps"].append(f"OutputGuardrail: {combined} km/h allowed -> shown on the sign")

        # 8. Log
        self.log.log("decision", limit=combined, sensor_values=cleaned, flags=trace["flags"],
                     weather_limit=weather["limit"], predictions=weather["predictions"],
                     air_quality=air["air_quality"], llm_raw_answer=air["raw_answer"], air_limit=air["limit"],
                     approval=trace["approval"], model_version=self.model.version,
                     prompt_version=air["prompt_version"], warning=trace.get("warning"))
        return trace

    def apply_override(self, limit, operator="operator"):
        """Operator override: also passes the guardrail and is logged (NFR3)."""
        if not output_guardrail.publish(limit, self.sign):
            return False
        self.log.log("override", limit=limit, operator=operator)
        return True

    def clear_override(self, operator="operator"):
        self.log.log("override_cleared", operator=operator)

    def _fallback(self, trace, reason):
        result = fallback_handler.handle(reason, self.sign.current)
        output_guardrail.publish(result["limit"], self.sign)
        trace["final_limit"] = result["limit"]
        trace["alert"] = result["alert"]
        trace["steps"].append(result["alert"])
        self.log.log("fallback", limit=result["limit"], reason=reason, model_version=self.model.version)
        return trace
