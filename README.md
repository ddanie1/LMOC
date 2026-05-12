# LMOC — LLM Calibration Study

Queries frontier LLMs with photos of people, collects weight estimates and subjective probability distributions over scores. All calls go through OpenRouter. Output is raw JSON + parsed text per API call.

## Models

| Provider | Model |
|----------|-------|
| Anthropic | claude-opus-4.7, claude-sonnet-4.6 |
| OpenAI | gpt-5.5, gpt-5.4 |
| Google | gemini-3.1-pro-preview, gemini-3.1-flash-lite |

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Add your OpenRouter key to `.env`:

```
OPENROUTER_API_KEY=
```

## Running

All parameters live in `src/config.py`. Edit, save, run. No CLI arguments.

### 1. Image probe (verify model can see images)

Set `MODEL` and `IMG_EVAL_IMAGE` in `config.py`, then:

```bash
python -m src.img_eval
```

Output: `eval_logs/img_eval/{raw,parsed}/{model}_{timestamp}.{json,txt}`

### 2. Single quiz eval

Set `MODEL`, `TEST_ID`, `QUIZ_ID`, `MODE = "eval"`, then:

```bash
python -m src.quiz
```

Output: `eval_logs/quiz_eval/{raw,parsed}/{model}_{timestamp}/question_{n}.{json,txt}`

### 3. Full test eval (easy + medium + hard)

Set `MODEL`, `TEST_ID`, `MODE = "eval"`, then:

```bash
python -m src.test
```

Output: `eval_logs/test_eval/{raw,parsed}/{model}_{timestamp}/{difficulty}/question_{n}.{json,txt}`

### 4. Study mode (single model)

Set `MODE = "study"`, `MODEL`, `TEST_ID`, then:

```bash
python -m src.test      # full test (easy + medium + hard)
python -m src.quiz      # single quiz
```

Output: `study_logs/test_{TEST_ID}_{model}/` or `study_logs/quiz_{TEST_ID}_{model}/`

Study mode errors out if the output directory already exists (no accidental overwrites).

### 5. Batch study (all models)

Set `MODE = "study"`, `TEST_ID`, then:

```bash
python -m src.batch_test
```

Runs `test.py` sequentially for all 6 models in `MODELS_ALL` on the configured `TEST_ID`. Skips `MODEL` from config. If one model fails, logs the error and continues to the next.

Output: `study_logs/test_{TEST_ID}_{model}/` for each model.

## File structure

```
LMOC/
├── src/
│   ├── config.py           # All run parameters, prompts, paths — the only knob
│   ├── img_eval.py         # Image probe
│   ├── quiz.py             # Core: 10 guesses + 2 RSPP judgments
│   ├── test.py             # Wrapper: 3 quizzes = 1 test
│   └── batch_test.py       # Wrapper: test.py × all models
├── image_master.csv        # Source of truth: test/quiz/image allocation
├── photos/                 # All study images (231 photos)
├── eval_logs/              # Eval/testing output
│   ├── img_eval/{raw,parsed}/
│   ├── quiz_eval/{raw,parsed}/{model}_{ts}/
│   └── test_eval/{raw,parsed}/{model}_{ts}/{difficulty}/
└── study_logs/             # Preregistered study output
    └── test_{test_id}_{model}/{raw,parsed}/{difficulty}/
```

## image_master.csv

| test_id | quiz_id | image_id | age | weight | identifiers |
|---------|---------|----------|-----|--------|-------------|
| 1       | easy    | 227      | 20  | 180    | "Champion" gray cap, ... |
| 1       | easy    | 222      | 19  | 115    | short dark hair, ... |
| 1       | medium  | 228      | 25  | 135    | long dark hair, ... |

7 tests x 3 quizzes x 10 images = 210 rows total. Quiz composition is derived from this CSV at runtime.

## Quiz structure

Each quiz = 12 sequential API calls in one conversation:
- Questions 1-10: weight estimation (image + prompt, one per photo)
- Question 11: self-RSPP (probability distribution over own score 0-10)
- Question 12: peer-RSPP (probability distribution over random LLM's score 0-10)

Each difficulty has a scoring threshold: easy = +/-30 lbs, medium = +/-13 lbs, hard = +/-3 lbs.
