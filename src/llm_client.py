"""LLMClient: sends the prompt to the LLM and returns the raw answer.

Two interchangeable providers (config.LLM_PROVIDER):
- "ollama":    free local LLM (e.g. Llama 3.2) running on this computer via Ollama.
               No API key, no internet needed, the data never leave the computer.
- "anthropic": Claude via the paid Anthropic API (needs the environment variable
               ANTHROPIC_API_KEY; the key never appears in the source code, NFR9).

NFR5: temperature 0 (Ollama) and a JSON schema that only allows the allowed limits
(structured output). NFR6: timeout 30 s, at most 2 retries.
"""
import json
import os
import time
import urllib.request

from src import config

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {"speed_limit": {"type": "integer", "enum": config.ALLOWED_LIMITS}},
    "required": ["speed_limit"],
    "additionalProperties": False,
}


class LLMError(Exception):
    pass


def ask(system_prompt, user_prompt):
    """Return the raw answer of the LLM as text (e.g. "60")."""
    if config.LLM_PROVIDER == "ollama":
        text = _ask_ollama(system_prompt, user_prompt)
    else:
        text = _ask_anthropic(system_prompt, user_prompt)
    return extract_answer(text)


def _ask_ollama(system_prompt, user_prompt):
    body = json.dumps({
        "model": config.OLLAMA_MODEL,
        "messages": [{"role": "system", "content": system_prompt},
                     {"role": "user", "content": user_prompt}],
        "format": ANSWER_SCHEMA,
        "options": {"temperature": config.LLM_TEMPERATURE},
        "stream": False,
    }).encode("utf-8")
    request = urllib.request.Request(config.OLLAMA_URL, data=body,
                                     headers={"Content-Type": "application/json"})
    last_error = None
    for attempt in range(1 + config.API_MAX_RETRIES):
        try:
            with urllib.request.urlopen(request, timeout=config.API_TIMEOUT_SECONDS) as response:
                return json.loads(response.read().decode("utf-8"))["message"]["content"]
        except (OSError, ValueError, KeyError) as error:
            last_error = error
            if attempt < config.API_MAX_RETRIES:
                time.sleep(1)
    raise LLMError(f"Local LLM (Ollama, {config.OLLAMA_MODEL}) not reachable after "
                   f"{1 + config.API_MAX_RETRIES} attempts – is the Ollama app running? ({last_error})")


def _ask_anthropic(system_prompt, user_prompt):
    api_key = os.environ.get(config.LLM_API_KEY_ENV)
    if not api_key:
        raise LLMError(f"No API key: please set the environment variable {config.LLM_API_KEY_ENV}.")
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key, timeout=config.API_TIMEOUT_SECONDS,
                                     max_retries=config.API_MAX_RETRIES)
        message = client.messages.create(
            model=config.ANTHROPIC_MODEL,
            max_tokens=50,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
            output_config={"format": {"type": "json_schema", "schema": ANSWER_SCHEMA}},
        )
        return "".join(block.text for block in message.content if block.type == "text")
    except Exception as error:
        raise LLMError(f"LLM call failed: {error}") from error


def extract_answer(text):
    """Return the speed limit from the JSON answer as text; if the answer is not valid
    JSON, the raw text is returned unchanged and the validator will reject it."""
    try:
        return str(json.loads(text)["speed_limit"])
    except (ValueError, KeyError, TypeError):
        return text
