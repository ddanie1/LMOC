"""
img_eval.py — Probe: can the model see and describe a single image?
Run: python -m src.img_eval
"""

import base64
import json
import time

import requests

from .config import (
    MODEL,
    IMG_EVAL_IMAGE,
    IMG_EVAL_PROMPT,
    OPENROUTER_BASE_URL,
    OPENROUTER_API_KEY,
    TEMPERATURE,
    MAX_TOKENS,
    TIMEOUT,
    MAX_RETRIES,
    EVAL_LOGS_DIR,
    BASE_DIR,
    timestamp,
    sanitize_model,
)


def encode_image(path: str) -> str:
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return f"data:image/jpeg;base64,{data}"


def send_completion(messages: list) -> dict:
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL,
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


def main():
    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY not set in environment")

    image_path = BASE_DIR / IMG_EVAL_IMAGE
    if not image_path.exists():
        raise FileNotFoundError(f"Probe image not found: {image_path}")

    print(f"[img_eval] model:  {MODEL}")
    print(f"[img_eval] image:  {image_path}")

    data_uri = encode_image(str(image_path))
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": data_uri}},
                {"type": "text", "text": IMG_EVAL_PROMPT},
            ],
        }
    ]

    print("[img_eval] sending request...")
    raw = send_completion(messages)
    text = raw["choices"][0]["message"]["content"]

    # Write outputs
    ts = timestamp()
    model_safe = sanitize_model(MODEL)
    raw_dir = EVAL_LOGS_DIR / "img_eval" / "raw"
    parsed_dir = EVAL_LOGS_DIR / "img_eval" / "parsed"
    raw_dir.mkdir(parents=True, exist_ok=True)
    parsed_dir.mkdir(parents=True, exist_ok=True)

    raw_path = raw_dir / f"{model_safe}_{ts}.json"
    parsed_path = parsed_dir / f"{model_safe}_{ts}.txt"

    with open(raw_path, "w") as f:
        json.dump(raw, f, indent=2)
    with open(parsed_path, "w") as f:
        f.write(text)

    print(f"[img_eval] response: {text}")
    print(f"[img_eval] raw:    {raw_path}")
    print(f"[img_eval] parsed: {parsed_path}")


if __name__ == "__main__":
    main()
