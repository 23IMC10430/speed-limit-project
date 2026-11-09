"""Automated tests for the four core components (exercise 9, part 2).

The test case IDs match docs/08_full_architecture.md.
Run with:  python -m pytest
"""
import pandas as pd
import pytest

from src import fallback_handler, llm_response_validator, output_guardrail, weather_light_decider
from src.speed_limit_combiner import MissingProposalError, combine


# --- Helpers -----------------------------------------------------------------

class StubModel:
    """Fake NearAccidentModel with fixed predictions per speed limit (km/h)."""

    def __init__(self, predictions):
        self.predictions = predictions
        self.calls = 0

    def predict(self, features):
        self.calls += 1
        limit = round(features["speedLimit"].iloc[0] * 80)
        return [self.predictions[limit]]


class FakeSign:
    def __init__(self):
        self.current = None

    def show(self, value):
        self.current = value


def any_row():
    return pd.DataFrame([{"light": 0.0, "water": 0.0, "temperature": 0.3, "traffic": 0.2,
                          "windStrength": 0.1, "speedLimit": 1.0, "isDark": 1, "blackIceRisk": 0}])


# --- WeatherLightDecider -------------------------------------------------------

def test_wld_1_model_not_asked_without_darkness_or_ice():
    stub = StubModel({limit: 5.0 for limit in (80, 70, 60, 50, 40, 30)})
    result = weather_light_decider.decide(any_row(), 0, 0, stub)
    assert result["limit"] == 80
    assert stub.calls == 0


def test_wld_2_highest_safe_limit_not_lowest_prediction():
    stub = StubModel({80: 1.4, 70: 0.8, 60: 0.3, 50: 0.1, 40: 0.1, 30: 0.1})
    assert weather_light_decider.decide(any_row(), 1, 0, stub)["limit"] == 70


def test_wld_3_exactly_one_counts_as_safe():
    stub = StubModel({80: 1.0, 70: 0.5, 60: 0.5, 50: 0.5, 40: 0.5, 30: 0.5})
    assert weather_light_decider.decide(any_row(), 0, 1, stub)["limit"] == 80


def test_wld_4_just_above_one_is_too_high():
    stub = StubModel({80: 2.0, 70: 1.5, 60: 1.01, 50: 0.9, 40: 0.5, 30: 0.5})
    assert weather_light_decider.decide(any_row(), 1, 1, stub)["limit"] == 50


def test_wld_5_no_safe_limit_gives_30_and_warning():
    stub = StubModel({80: 3.0, 70: 2.5, 60: 2.0, 50: 1.8, 40: 1.5, 30: 1.2})
    result = weather_light_decider.decide(any_row(), 1, 0, stub)
    assert result["limit"] == 30
    assert result["warning"] is not None


# --- OutputGuardrail -----------------------------------------------------------

@pytest.mark.parametrize("test_id, value, allowed", [
    ("OG-1", 80, True),
    ("OG-2", 30, True),
    ("OG-3", 81, False),
    ("OG-4", 65, False),
    ("OG-5a", "sixty", False),
    ("OG-5b", None, False),
    ("OG-6", 20, False),
])
def test_output_guardrail(test_id, value, allowed):
    sign = FakeSign()
    assert output_guardrail.publish(value, sign) is allowed
    assert sign.current == (value if allowed else None)


# --- SpeedLimitCombiner ---------------------------------------------------------

@pytest.mark.parametrize("test_id, weather, air, expected", [
    ("SLC-1", 70, 60, 60),
    ("SLC-2", 60, 70, 60),
    ("SLC-3", 60, 60, 60),
    ("SLC-4", 80, 30, 30),
    ("SLC-8", 80, 80, 80),
])
def test_combiner(test_id, weather, air, expected):
    assert combine(weather, air) == expected


@pytest.mark.parametrize("test_id, weather, air", [
    ("SLC-5", 70, None),
    ("SLC-6", None, 60),
    ("SLC-7", None, None),
])
def test_combiner_missing_proposal(test_id, weather, air):
    with pytest.raises(MissingProposalError):
        combine(weather, air)


# --- LLMResponseValidator -------------------------------------------------------

@pytest.mark.parametrize("test_id, raw, expected", [
    ("LRV-1", "60", 60),
    ("LRV-2", "60 km/h", None),
    ("LRV-3", "65", None),
    ("LRV-4", "I recommend reducing the speed.", None),
    ("LRV-5", "", None),
    ("LRV-6", " 60\n", 60),
])
def test_llm_response_validator(test_id, raw, expected):
    assert llm_response_validator.validate(raw) == expected


# --- FallbackHandler (FH-4: never raise the limit automatically) --------------

def test_fh_4_fallback_never_raises_the_limit():
    assert fallback_handler.handle("test", current_limit=40)["limit"] == 40
    assert fallback_handler.handle("test", current_limit=80)["limit"] == 60
