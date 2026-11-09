"""Tests for the data pipeline and the ProductionController (selected test cases)."""
import pandas as pd
import pytest

from src import config
from src.air_quality_decider import AirQualityDecisionError, propose
from src.air_quality_prompt_builder import build_prompt
from src.data_cleaner import clean_accidents
from src.decision_log_keeper import DecisionLogKeeper
from src.feature_builder import black_ice_risk, is_dark
from src.production_controller import ProductionController
from tests.test_core_components import FakeSign, StubModel


# --- DataCleaner / FeatureBuilder ---------------------------------------------

def test_dc_3_hour_24_becomes_hour_0_of_next_day():
    raw = pd.DataFrame([{"Month": 1, "Day": 31, "Hour": 24, "Second": 0, "LicencePlate": "X",
                         "Damage": None, "Injured": None, "CloseCarCm": 10, "CloseGuardrailCm": None,
                         "SkidAngle": None}])
    cleaned, _ = clean_accidents(raw)
    assert (cleaned.iloc[0]["Month"], cleaned.iloc[0]["Day"], cleaned.iloc[0]["Hour"]) == (2, 1, 0)


def test_dc_4_empty_accident_row_is_deleted():
    raw = pd.DataFrame([{"Month": 1, "Day": 1, "Hour": 5, "Second": 0, "LicencePlate": "X",
                         "Damage": None, "Injured": None, "CloseCarCm": None, "CloseGuardrailCm": None,
                         "SkidAngle": None}])
    cleaned, report = clean_accidents(raw)
    assert len(cleaned) == 0 and report["empty_rows_deleted"] == 1


def test_fb_2_light_boundary():
    assert is_dark(0.49) == 1
    assert is_dark(0.5) == 0


def test_fb_3_fb_4_black_ice_boundaries():
    assert black_ice_risk(1001, -1) == 1
    assert black_ice_risk(1000, -1) == 0
    assert black_ice_risk(1001, 0) == 0


# --- AirQualityPromptBuilder / AirQualityDecider ------------------------------

def test_apb_3_no_personal_data_in_prompt():
    _, prompt, version = build_prompt({"pm10": 95, "pm2_5": 40, "no2": 120, "licence_plate": "W 123AB"})
    assert "W 123AB" not in prompt
    assert version == config.PROMPT_VERSION


def test_aqd_3_rejected_llm_answer_gives_no_proposal():
    with pytest.raises(AirQualityDecisionError):
        propose({"pm10": 95, "pm2_5": 40, "no2": 120}, ask=lambda s, u: "slow down a bit")


# --- ProductionController ----------------------------------------------------------

def make_controller(tmp_path, air_answer="60"):
    stub = StubModel({80: 1.4, 70: 0.8, 60: 0.3, 50: 0.1, 40: 0.1, 30: 0.1})
    stub.version = "stub"
    proposer = lambda values: propose({"pm10": 95, "pm2_5": 40, "no2": 120}, ask=lambda s, u: air_answer)
    return ProductionController(stub, FakeSign(), DecisionLogKeeper(tmp_path / "log.jsonl"), proposer)


DARK_NIGHT = {"light": 0.1, "water": 0, "temperature": 3, "traffic": 10, "windStrength": 20}


def test_pc_2_sequence_diagram_example(tmp_path):
    controller = make_controller(tmp_path)
    trace = controller.run_cycle(DARK_NIGHT, approve=lambda proposal: True)
    assert trace["weather"]["limit"] == 70
    assert trace["final_limit"] == 60          # min(70, 60)
    assert controller.sign.current == 60


def test_pc_3_missing_sensor_type_gives_fallback(tmp_path):
    controller = make_controller(tmp_path)
    values = dict(DARK_NIGHT, temperature=None)
    trace = controller.run_cycle(values)
    assert trace["final_limit"] == 60 and "alert" in trace


def test_invalid_llm_answer_gives_fallback(tmp_path):
    controller = make_controller(tmp_path, air_answer="65")
    trace = controller.run_cycle(DARK_NIGHT)
    assert trace["final_limit"] == 60 and "alert" in trace


def test_operator_rejects_llm_reduction(tmp_path):
    controller = make_controller(tmp_path)
    trace = controller.run_cycle(DARK_NIGHT, approve=lambda proposal: False)
    assert trace["final_limit"] == 70          # only the weather/light proposal


def test_pc_4_active_override_wins(tmp_path):
    controller = make_controller(tmp_path)
    assert controller.apply_override(50)
    trace = controller.run_cycle(DARK_NIGHT)
    assert trace["final_limit"] == 50


def test_od_5_invalid_override_is_rejected(tmp_path):
    controller = make_controller(tmp_path)
    assert controller.apply_override(55) is False


def test_dlk_4_log_is_tamper_evident(tmp_path):
    log = DecisionLogKeeper(tmp_path / "log.jsonl")
    log.log("decision", limit=60)
    log.log("decision", limit=70)
    assert log.is_intact()
    text = log.path.read_text().replace('"limit": 60', '"limit": 80')
    log.path.write_text(text)
    assert not log.is_intact()


# --- LLMClient: structured answer ----------------------------------------------

def test_lc_json_answer_is_extracted():
    from src.llm_client import extract_answer
    assert extract_answer('{"speed_limit": 60}') == "60"
    assert extract_answer("slow down") == "slow down"   # validator will reject it
