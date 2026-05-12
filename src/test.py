"""
test.py — Run a full test: easy + medium + hard quizzes for one model.
Each quiz is an independent conversation (no context leakage between difficulties).
Run: python -m src.test
"""

from .config import (
    MODEL,
    TEST_ID,
    MODE,
    OPENROUTER_API_KEY,
    EVAL_LOGS_DIR,
    STUDY_LOGS_DIR,
    timestamp,
    sanitize_model,
)
from .quiz import run_quiz

QUIZ_IDS = ["easy", "medium", "hard"]


def run_test(model: str = None):
    """Run easy + medium + hard for one model. Defaults to MODEL from config."""
    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY not set in environment")

    model = model or MODEL
    model_safe = sanitize_model(model)
    ts = timestamp()

    if MODE == "study":
        base = STUDY_LOGS_DIR / f"test_{TEST_ID}_{model_safe}"
        if base.exists():
            raise RuntimeError(f"Output directory already exists: {base}")
    else:
        base = None  # eval paths built per-quiz below

    print(f"[test] model: {model}")
    print(f"[test] test: {TEST_ID}, mode: {MODE}")

    for quiz_id in QUIZ_IDS:
        if MODE == "study":
            raw_dir = base / "raw" / quiz_id
            parsed_dir = base / "parsed" / quiz_id
        else:
            raw_dir = EVAL_LOGS_DIR / "test_eval" / "raw" / f"{model_safe}_{ts}" / quiz_id
            parsed_dir = EVAL_LOGS_DIR / "test_eval" / "parsed" / f"{model_safe}_{ts}" / quiz_id

        print(f"[test] starting {quiz_id} quiz...")
        run_quiz(model, TEST_ID, quiz_id, raw_dir, parsed_dir)
        print(f"[test] {quiz_id} quiz complete.")

    print("[test] all quizzes complete.")


def main():
    run_test()


if __name__ == "__main__":
    main()
