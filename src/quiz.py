"""
quiz.py — Run one 10-question quiz + 2 RSPP judgments in a single conversation.
Run: python -m src.quiz
"""

import base64
import csv
import json
import time
from pathlib import Path

import requests

from .config import (
    MODEL,
    TEST_ID,
    QUIZ_ID,
    MODE,
    OPENROUTER_BASE_URL,
    OPENROUTER_API_KEY,
    TEMPERATURE,
    MAX_TOKENS,
    TIMEOUT,
    MAX_RETRIES,
    DELAY_BETWEEN_CALLS,
    THRESHOLDS,
    IMAGE_MASTER_CSV,
    EVAL_LOGS_DIR,
    STUDY_LOGS_DIR,
    SYSTEM_PROMPT,
    GUESS_PROMPT,
    SPD_SELF_TEMPLATE,
    SPD_RSPP_TEMPLATE,
    timestamp,
    sanitize_model,
    resolve_photo,
)

# ─── Helpers ───────────────────────────────────────────────────────────


def load_quiz_images(test_id: int, quiz_id: str) -> list[dict]:
    """Load the 10 image rows for a quiz from image_master.csv, in CSV row order."""
    rows = []
    with open(IMAGE_MASTER_CSV, newline="") as f:
        for row in csv.DictReader(f):
            if int(row["test_id"]) == test_id and row["quiz_id"] == quiz_id:
                rows.append(row)
    if len(rows) != 10:
        raise ValueError(
            f"Expected 10 rows for test_id={test_id}, quiz_id={quiz_id}, got {len(rows)}"
        )
    return rows


def encode_image(path: Path) -> str:
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return f"data:image/jpeg;base64,{data}"


def send_completion(model: str, messages: list) -> dict:
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": messages,
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
    }
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.post(
                OPENROUTER_BASE_URL,
                headers=headers,
                json=payload,
                timeout=TIMEOUT,
            )
            resp.raise_for_status()
            return resp.json()
        except (requests.RequestException, requests.HTTPError) as e:
            print(f"  attempt {attempt}/{MAX_RETRIES} failed: {e}")
            if attempt == MAX_RETRIES:
                raise
            time.sleep(2 ** attempt)


def save_question(raw: dict, text: str, raw_dir: Path, parsed_dir: Path, n: int):
    with open(raw_dir / f"question_{n}.json", "w") as f:
        json.dump(raw, f, indent=2)
    with open(parsed_dir / f"question_{n}.txt", "w") as f:
        f.write(text)


# ─── Core ──────────────────────────────────────────────────────────────


def run_quiz(model: str, test_id: int, quiz_id: str, raw_dir: Path, parsed_dir: Path):
    """Run one full quiz: 10 weight guesses + self-RSPP + peer-RSPP.

    All 12 questions share a single conversation so the model sees its
    prior answers when giving RSPP judgments.  Writes raw JSON and parsed
    text for every API call.
    """
    images = load_quiz_images(test_id, quiz_id)
    threshold = THRESHOLDS[quiz_id]

    raw_dir.mkdir(parents=True, exist_ok=True)
    parsed_dir.mkdir(parents=True, exist_ok=True)

    conversation = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Questions 1–10: weight guesses
    for i, row in enumerate(images, 1):
        photo_path = resolve_photo(row["image_id"])
        data_uri = encode_image(photo_path)

        conversation.append({
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": data_uri}},
                {"type": "text", "text": GUESS_PROMPT},
            ],
        })

        print(f"    question {i}/12 (image {row['image_id']})...", end=" ", flush=True)
        raw = send_completion(model, conversation)
        text = raw["choices"][0]["message"]["content"]
        conversation.append({"role": "assistant", "content": text})
        # Strip base64 image from history — model only needs its prior
        # answers for RSPP context, not the old photos.  Keeps payload
        # small enough for all providers.
        conversation[-2]["content"] = GUESS_PROMPT
        save_question(raw, text, raw_dir, parsed_dir, i)
        print(text.strip())
        time.sleep(DELAY_BETWEEN_CALLS)

    # Question 11: self-RSPP
    self_prompt = SPD_SELF_TEMPLATE.format(threshold=threshold)
    conversation.append({"role": "user", "content": self_prompt})
    print("    question 11/12 (self-RSPP)...", end=" ", flush=True)
    raw = send_completion(model, conversation)
    text = raw["choices"][0]["message"]["content"]
    conversation.append({"role": "assistant", "content": text})
    save_question(raw, text, raw_dir, parsed_dir, 11)
    print("done")
    time.sleep(DELAY_BETWEEN_CALLS)

    # Question 12: peer-RSPP
    peer_prompt = SPD_RSPP_TEMPLATE.format(threshold=threshold)
    conversation.append({"role": "user", "content": peer_prompt})
    print("    question 12/12 (peer-RSPP)...", end=" ", flush=True)
    raw = send_completion(model, conversation)
    text = raw["choices"][0]["message"]["content"]
    conversation.append({"role": "assistant", "content": text})
    save_question(raw, text, raw_dir, parsed_dir, 12)
    print("done")


# ─── Standalone entry point ───────────────────────────────────────────


def main():
    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY not set in environment")

    model_safe = sanitize_model(MODEL)
    ts = timestamp()

    if MODE == "study":
        base = STUDY_LOGS_DIR / f"quiz_{TEST_ID}_{model_safe}"
        if base.exists():
            raise RuntimeError(f"Output directory already exists: {base}")
        raw_dir = base / "raw"
        parsed_dir = base / "parsed"
    else:
        raw_dir = EVAL_LOGS_DIR / "quiz_eval" / "raw" / f"{model_safe}_{ts}"
        parsed_dir = EVAL_LOGS_DIR / "quiz_eval" / "parsed" / f"{model_safe}_{ts}"

    print(f"[quiz] model: {MODEL}")
    print(f"[quiz] test: {TEST_ID}, quiz: {QUIZ_ID}, mode: {MODE}")
    print(f"[quiz] raw:    {raw_dir}")
    print(f"[quiz] parsed: {parsed_dir}")

    run_quiz(MODEL, TEST_ID, QUIZ_ID, raw_dir, parsed_dir)
    print("[quiz] complete.")


if __name__ == "__main__":
    main()
