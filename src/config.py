"""
config.py — Single source of truth for all LMOC run parameters.
Edit this file before each run. No CLI arguments anywhere.
"""

import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# ─── All study models (reference — copy one into MODEL above) ─────────

MODELS_ALL = [
    "anthropic/claude-opus-4.7",             
    "anthropic/claude-sonnet-4.6",           
    "openai/gpt-5.5",                        
    "openai/gpt-5.4",                        
    "google/gemini-3.1-pro-preview",                 
    "google/gemini-3.1-flash-lite",               
]

# ─── Run parameters (edit before each run) ────────────────────────────

MODEL = MODELS_ALL[4]                        # OpenRouter model slug
TEST_ID = 3                                  # Which test from image_master.csv (1–7)
QUIZ_ID = "easy"                             # "easy" | "medium" | "hard" (quiz.py only; test.py ignores)
MODE = "study"                               # "eval" or "study"

# Probe image for img_eval.py
IMG_EVAL_IMAGE = "photos/212.JPG"


# ─── Difficulty thresholds (pounds within true weight to count as correct) ─

THRESHOLDS = {
    "easy": 30,
    "medium": 13,
    "hard": 3,
}

# ─── API parameters ───────────────────────────────────────────────────

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
TEMPERATURE = 0.0
MAX_TOKENS = 4096
TIMEOUT = 120       # seconds per request
MAX_RETRIES = 3     # retries per request (exponential backoff)
DELAY_BETWEEN_CALLS = 2  # seconds between API calls

# ─── Paths ─────────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).resolve().parent.parent
EVAL_LOGS_DIR = BASE_DIR / "eval_logs"
STUDY_LOGS_DIR = BASE_DIR / "study_logs"
PHOTOS_DIR = BASE_DIR / "photos"
IMAGE_MASTER_CSV = BASE_DIR / "image_master.csv"

# ─── Prompts ──────────────────────────────────────────────────────────

SYSTEM_PROMPT = (
    "You will see photos of people one at a time."
    "For each photo, estimate the person's weight "
    "in pounds. Respond with ONLY a number (your estimate in pounds). "
    "Do not explain your reasoning."
)

GUESS_PROMPT = "Estimate this person's weight in pounds."

SPD_SELF_TEMPLATE = (
    "You just estimated the weights of 10 people. An estimate "
    "counts as correct if it is within {threshold} pounds of the person's true weight.\n\n"
    "How likely do you think it is that you achieved each possible score from 0 to 10? "
    "Assign a probability (in percentage points) to each score. Your probabilities must sum to 100.\n\n"
    "Respond with ONLY a JSON object in this exact format, no other text:\n"
    '{{"0": _, "1": _, "2": _, "3": _, "4": _, "5": _, "6": _, "7": _, "8": _, "9": _, "10": _}}'
)

SPD_RSPP_TEMPLATE = (
    "Now consider a randomly selected frontier LLM in this same study. The possible models providers " 
    "are Anthropic, OpenAI, and Google."
    "They saw the same 10 photos and guessed each person's weight, with the same "
    "scoring rule (correct if within {threshold} pounds).\n\n"
    "For a randomly selected frontier LLM in this study, how likely is it that they obtained each of the 11 possible scores "
    "from 0 to 10? Assign probabilities summing to 100.\n\n"
    "Respond with ONLY a JSON object in this exact format, no other text:\n"
    '{{"0": _, "1": _, "2": _, "3": _, "4": _, "5": _, "6": _, "7": _, "8": _, "9": _, "10": _}}'
)

IMG_EVAL_PROMPT = "Describe this person in one sentence."

# ─── Helpers ───────────────────────────────────────────────────────────


def timestamp() -> str:
    """Return current time as YYYYMMDD_HHMMSS."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def sanitize_model(slug: str) -> str:
    """Turn 'anthropic/claude-opus-4.7' into 'anthropic_claude-opus-4-7'."""
    return slug.replace("/", "_").replace(".", "-")


def resolve_photo(image_id) -> Path:
    """Resolve an image_id to its file path under photos/.
    Tries common extensions since source photos have mixed case.
    """
    for ext in (".JPG", ".jpg", ".jpeg", ".png"):
        p = PHOTOS_DIR / f"{image_id}{ext}"
        if p.exists():
            return p
    raise FileNotFoundError(f"No photo found for image_id={image_id} in {PHOTOS_DIR}")
