"""Central configuration: all project decisions in one place.

Every value here corresponds to a decision documented in the README
("Project Decisions"). Change it here, not in the components.
"""
from pathlib import Path

# --- Paths -------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
MODEL_DIR = ROOT_DIR / "models"
LOG_DIR = ROOT_DIR / "logs"
PROCESSED_DIR = DATA_DIR / "processed"

SENSOR_TYPES_FILE = DATA_DIR / "Case_Study_Speed_Limit_SensorTypes_V100.csv"
SENSORS_FILE = DATA_DIR / "Case_Study_Speed_Limit_Sensors_V100.csv"
READINGS_FILE_YEAR_N = DATA_DIR / "Case_Study_Speed_Limit_SensorReadingsYearN_V100.csv"
ACCIDENTS_FILE_YEAR_N = DATA_DIR / "Case_Study_Speed_Limit_AccidentsYearN_V100.csv"
READINGS_FILE_YEAR_N1 = DATA_DIR / "Case_Study_Speed_Limit_SensorReadingsYearNPlus1_V100.csv"
ACCIDENTS_FILE_YEAR_N1 = DATA_DIR / "AccidentsYearNPlus1_V100.csv"

# Decision L (exercise 15): the production model is retrained on the newest year (N+1).
# Year N stays available for comparison (src/retraining_analyzer.py).
TRAINING_READINGS_FILE = READINGS_FILE_YEAR_N1
TRAINING_ACCIDENTS_FILE = ACCIDENTS_FILE_YEAR_N1

MODEL_FILE = MODEL_DIR / "near_accident_model.joblib"
DECISION_LOG_FILE = LOG_DIR / "decision_log.jsonl"

# --- Speed limits (NFR1, decisions 5, 6, 21, 24) ------------------------
ALLOWED_LIMITS = [80, 70, 60, 50, 40, 30]   # ordered from high to low
DEFAULT_LIMIT = 80                          # REQ3
FALLBACK_LIMIT = 60                         # NFR2, decision 6
MAX_NEAR_ACCIDENTS_PER_HOUR = 1.0           # REQ1: "on average at most one"

# --- Thresholds from the case study -------------------------------------
DARK_BELOW_LUX = 0.5            # SPEC1: 500 millilux = 0.5 lux
BLACK_ICE_WATER_ABOVE_UM = 1000 # SPEC2: more than 1000 micrometers water
BLACK_ICE_TEMP_BELOW_C = 0      # SPEC2: below zero degrees Celsius

# --- Sensor mapping (exercise 5, decision A) ---------------------------
SPEED_LIMIT_SENSOR_ID = -1      # special code: current speed limit
# Code "T" is used twice in SensorTypes (temperature and traffic).
# Until the data owner confirms, the T sensors are assigned by their values.
SENSOR_TYPE_OVERRIDES = {15: "temperature", 16: "traffic", 18: "temperature", 19: "temperature"}
# Change request 1: sensor IDs that deliver Fahrenheit (none so far)
FAHRENHEIT_SENSOR_IDS = []

# Unit corrections for SensorTypes (exercise 5, errors 9 and 10)
UNIT_CORRECTIONS = {"hm/h": "km/h", "mmHG": "hPa"}

# --- Features (exercises 5 and 7) --------------------------------------
# Sensor type name in SensorTypes.csv -> feature name
SENSOR_FEATURES = {
    "light": "light",
    "water": "water",
    "temperature": "temperature",
    "traffic": "traffic",
    "wind strength": "windStrength",
}
# Order of the model inputs
MODEL_FEATURES = ["light", "water", "temperature", "traffic", "windStrength",
                  "speedLimit", "isDark", "blackIceRisk"]
# Speed limit is normalized as value / 80 (exercise 6)
SPEED_LIMIT_RANGE = (0, 80)

# --- Neural network ----------------------------------------------------
HIDDEN_LAYERS = (16, 8)
RANDOM_SEED = 42
TEST_SIZE = 0.25

# --- Air quality and LLM (REQ2, NFR5, NFR6, NFR10) ----------------------
AIR_QUALITY_LOCATION = {"name": "Vienna", "latitude": 48.21, "longitude": 16.37}
AIR_QUALITY_API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
API_TIMEOUT_SECONDS = 30
API_MAX_RETRIES = 2

# LLM provider: "ollama" = free local LLM on this computer (default),
#               "anthropic" = Claude via the paid Anthropic API (needs ANTHROPIC_API_KEY)
LLM_PROVIDER = "ollama"
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2:3b"
ANTHROPIC_MODEL = "claude-haiku-5-5"
LLM_API_KEY_ENV = "ANTHROPIC_API_KEY"  # only needed for the anthropic provider
LLM_MODEL = OLLAMA_MODEL if LLM_PROVIDER == "ollama" else ANTHROPIC_MODEL
# Determinism (NFR5): temperature 0 (Ollama) plus structured output: the answer is
# forced into a JSON schema that only allows the allowed limits. The fixed prompt and
# the strict validator stay in place (defense in depth).
LLM_TEMPERATURE = 0
PROMPT_VERSION = "v3"

# --- Human-in-the-loop (decision 9) --------------------------------------
APPROVAL_TIMEOUT_MINUTES = 15
