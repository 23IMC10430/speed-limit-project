"""AirQualityDecider: coordinates the LLM part and proposes a limit (REQ2).

AirQualityApiClient -> AirQualityPromptBuilder -> LLMClient -> LLMResponseValidator
"""
from src import air_quality_api_client, air_quality_prompt_builder, llm_client, llm_response_validator


class AirQualityDecisionError(Exception):
    pass


def propose(air_quality=None, fetch=air_quality_api_client.fetch_air_quality, ask=llm_client.ask):
    """Return {"limit", "air_quality", "raw_answer", "prompt_version"}.

    air_quality: optional values entered manually (demo); otherwise they are fetched from the API.
    fetch / ask can be replaced by stubs in tests.
    Raises AirQualityDecisionError if no valid proposal is possible (-> fallback, decision J).
    """
    try:
        values = air_quality if air_quality is not None else fetch()
        system_prompt, user_prompt, version = air_quality_prompt_builder.build_prompt(values)
        raw_answer = ask(system_prompt, user_prompt)
    except Exception as error:
        raise AirQualityDecisionError(str(error)) from error

    limit = llm_response_validator.validate(raw_answer)
    if limit is None:
        raise AirQualityDecisionError(f"LLM answer rejected by the validator: {raw_answer!r}")
    return {"limit": limit, "air_quality": values, "raw_answer": raw_answer, "prompt_version": version}
