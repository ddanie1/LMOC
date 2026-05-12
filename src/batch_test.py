"""
batch_test.py — Run test.py sequentially for all models on the configured TEST_ID.
Ignores MODEL from config — iterates MODELS_ALL instead.
Run: python -m src.batch_test
"""

from .config import MODELS_ALL, TEST_ID
from .test import run_test


def main():
    print(f"[batch] running test {TEST_ID} for {len(MODELS_ALL)} models\n")

    for i, model in enumerate(MODELS_ALL, 1):
        print(f"\n{'='*60}")
        print(f"  [{i}/{len(MODELS_ALL)}] {model}")
        print(f"{'='*60}\n")

        try:
            run_test(model)
        except Exception as e:
            print(f"[batch] FAILED: {model} — {e}")
            continue

    print(f"\n[batch] done.")


if __name__ == "__main__":
    main()
