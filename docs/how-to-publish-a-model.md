# How to Publish an AI Model on AI Market

This guide walks you through every step: from picking a small pre-trained model, containerising it with Docker, and uploading it to the platform.

---

## Prerequisites

| Tool           | Version | Install |
|----------------|---------|---------|
| Python         | 3.9 +   | https://python.org |
| Docker Desktop | latest  | https://docker.com/products/docker-desktop |
| Git            | any     | https://git-scm.com |
| A registered account | developer role | http://localhost/auth/register |

> **Upgrade to Developer:** Log in → Profile → request the Developer role, or ask an admin to promote you.

---

## Step 1 — Choose a Small Model

For a first upload we recommend something lightweight that runs on CPU.

### Option A — Sentiment Analysis (text → label)
Uses **`cardiffnlp/twitter-roberta-base-sentiment-latest`** from HuggingFace.  
~500 MB, CPU-only, outputs a single text file.

### Option B — Text Summarisation (text → text)
Uses **`sshleifer/distilbart-cnn-6-6`** from HuggingFace.  
~1.2 GB, CPU-only, outputs a text file.

### Option C — Text Echo (zero-dependency test)
No model — just echoes and analyses the input.  
< 10 MB, instant build, great for testing the pipeline.

This guide uses **Option A (Sentiment Analysis)** as the example.

---

## Step 2 — Understand the Sandbox Protocol

Every model container on this platform follows one simple contract:

```
/sandbox/input.txt     ← the platform writes the user's input here (read-only)
/sandbox/params.json   ← the platform writes user-chosen parameters here (read-only)
/sandbox/output/       ← your model must write all results here
```

- The platform mounts all three paths at runtime.
- Any file written to `/sandbox/output/` is shown to the user.
- Common output files: `result.txt`, `result.json`, `output.png`, `audio.wav`.
- `params.json` may be empty (`{}`), but it is **always present** — always read it defensively.

### What is params.json?

Params are key/value settings you define in the Developer Portal when uploading a model.  
Users can change them before running the model (e.g. choose a voice, set a language, toggle an option).

Example value the platform writes:

```json
{"speaker": "male_1", "speed": 1.2}
```

Your script reads it like this:

```python
import json, os

params = {}
if os.path.exists("/sandbox/params.json"):
    try:
        with open("/sandbox/params.json", "r") as f:
            params = json.load(f)
    except Exception:
        pass  # fall back to defaults silently

# Use individual params with a default fallback:
speaker     = params.get("speaker", "default")
speed       = float(params.get("speed", 1.0))
verbose     = bool(params.get("verbose", False))
```

> **Always provide a sensible default** — users might not set every param.

---

## Step 3 — Create the Project Folder

```bash
mkdir sentiment-model
cd sentiment-model
```

Create these two files inside the folder:

```
sentiment-model/
├── Dockerfile
└── run.py
```

---

## Step 4 — Write `run.py`

This is the script Docker runs when the container starts.

```python
# run.py — Sentiment Analysis sandbox model
import os, sys, json

INPUT_FILE  = "/sandbox/input.txt"
PARAMS_FILE = "/sandbox/params.json"
OUTPUT_DIR  = "/sandbox/output"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "result.txt")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Read params (always include this block) ───────────────────────────────────
params = {}
if os.path.exists(PARAMS_FILE):
    try:
        with open(PARAMS_FILE, "r") as f:
            params = json.load(f)
    except Exception:
        pass

# Extract individual params with sensible defaults:
truncate_to = int(params.get("truncate_to", 512))   # example number param
verbose     = bool(params.get("verbose", False))      # example boolean param

# ── Read input ────────────────────────────────────────────────────────────────
if not os.path.exists(INPUT_FILE):
    with open(OUTPUT_FILE, "w") as f:
        f.write("ERROR: No input file found at /sandbox/input.txt\n")
    sys.exit(1)

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    text = f.read().strip()

if not text:
    with open(OUTPUT_FILE, "w") as f:
        f.write("ERROR: Input file is empty.\n")
    sys.exit(1)

# ── Run the model ─────────────────────────────────────────────────────────────
from transformers import pipeline

print("Loading sentiment model...", flush=True)
classifier = pipeline(
    "sentiment-analysis",
    model="/app/model",          # model baked into the image at build time
    device=-1,                   # force CPU
)

if verbose:
    print(f"Params in use: truncate_to={truncate_to}, verbose={verbose}", flush=True)

print(f"Analysing: {text[:80]}...", flush=True)
results = classifier(text, truncation=True, max_length=truncate_to)

# ── Write output ──────────────────────────────────────────────────────────────
label_map = {"LABEL_0": "Negative 😠", "LABEL_1": "Neutral 😐", "LABEL_2": "Positive 😊"}
label = label_map.get(results[0]["label"], results[0]["label"])
score = results[0]["score"]

output = (
    f"Sentiment Analysis Result\n"
    f"{'='*30}\n"
    f"Input      : {text[:200]}\n"
    f"Result     : {label}\n"
    f"Confidence : {score*100:.1f}%\n"
    f"Truncated to: {truncate_to} tokens\n"
)

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(output)

print("Done. Output written to /sandbox/output/result.txt", flush=True)
```

---

## Step 5 — Write the `Dockerfile`

```dockerfile
# syntax=docker/dockerfile:1
# Sentiment Analysis Model — AI Market compatible
# Bakes the HuggingFace model into the image at build time.

FROM python:3.11-slim

LABEL maintainer="your-name" \
      description="Twitter RoBERTa Sentiment Analysis"

# Install Python dependencies
RUN pip install --no-cache-dir \
    transformers==4.40.0 \
    torch==2.2.2 \
    sentencepiece

# Download the model from HuggingFace during build
RUN python -c "\
from transformers import AutoTokenizer, AutoModelForSequenceClassification; \
model_id='cardiffnlp/twitter-roberta-base-sentiment-latest'; \
AutoTokenizer.from_pretrained(model_id, cache_dir='/app/model'); \
AutoModelForSequenceClassification.from_pretrained(model_id, cache_dir='/app/model'); \
print('Model downloaded successfully.')"

WORKDIR /app

# Copy inference script
COPY run.py /app/run.py

# Sandbox mount points (created so Docker doesn't auto-create them as root)
RUN mkdir -p /sandbox/input /sandbox/output

CMD ["python", "/app/run.py"]
```

> **Note:** The model is downloaded **once during `docker build`** and baked into the image. Users who buy the model don't need internet access to run it.

---

## Step 6 — Build the Docker Image

```bash
# Inside the sentiment-model/ folder
docker build -t sentiment-model:latest .
```

This downloads ~500 MB on first run (torch + model weights). Subsequent builds are cached.

**Expected output at the end:**

```
Model downloaded successfully.
...
Successfully built abc123def456
Successfully tagged sentiment-model:latest
```

---

## Step 7 — Test Locally

Before uploading, always test that the sandbox protocol works.

```bash
# 1. Create a test input file
mkdir -p /tmp/sandbox/output
echo "I absolutely love this product, it works perfectly!" > /tmp/sandbox/input.txt

# 2. Run the container with sandbox mounts
docker run --rm \
  -v /tmp/sandbox/input.txt:/sandbox/input.txt:ro \
  -v /tmp/sandbox/output:/sandbox/output \
  sentiment-model:latest

# 3. Check the output
cat /tmp/sandbox/output/result.txt
```

**Expected output:**

```
Sentiment Analysis Result
==============================
Input   : I absolutely love this product, it works perfectly!
Result  : Positive 😊
Confidence: 97.3%
```

If you see the result, the model works correctly.

---

## Step 8 — Export the Image to a `.tar` File

The platform accepts Docker images as `.tar` archives.

```bash
docker save sentiment-model:latest -o sentiment-model.tar
```

This creates `sentiment-model.tar` in your current folder (~600 MB).

---

## Step 9 — Define Model Parameters (optional)

If your model has settings that users can change (e.g. voice selection, output language, temperature), define them **before** uploading.

1. In the **Upload New Model** form, scroll to the **Model Parameters** section.
2. Click **+ Add Parameter** for each setting you want to expose.

| Parameter type | Use for | Example |
|---------------|---------|--------|
| **Select** | Pick one option from a list | `speaker` → `male_1 \| female_1 \| default` |
| **Number** | Numeric range slider | `temperature` → min 0.1, max 2.0, default 1.0 |
| **Boolean** | On/off toggle | `verbose` → default false |
| **Text** | Free-text input | `language` → default `"en"` |

3. For each parameter, set a **name** (used as the JSON key), a **label** (shown to users), and a **default value**.

The platform writes these at runtime as `/sandbox/params.json`.  
Your `run.py` reads them with `params.get("your_key", default_value)` as shown in Step 4.

> **Tip:** Use the **AI Prompt Generator** in the developer portal → it automatically includes
> the correct `params.json` reading code for every parameter you defined.

---

## Step 10 — Upload to the Platform

1. Go to **http://localhost** and log in with your developer account.
2. Navigate to **Developer Portal** (top-right menu → Developer Portal).
3. Click **"Upload New Model"**.
4. Fill in the form:

| Field | Example value |
|-------|--------------|
| **Name** | Sentiment Analyser |
| **Category** | NLP |
| **Description** | Detects positive, neutral, or negative sentiment in any text using RoBERTa. |
| **Price** | 9.99 (or 0 for free) |
| **Input format** | Plain text (max 512 tokens) |
| **Output format** | Text report with label and confidence score |

5. Under **"Model Parameters"** → add any parameters your model reads from `params.json` (see Step 9).
6. Under **"Docker Image"** → click **Choose File** → select `sentiment-model.tar`.
7. Click **Submit**.

---

## Step 11 — Wait for Automated Testing

After upload the platform automatically:

1. Loads the image from the `.tar` file
2. Runs a sandbox test with a sample input
3. Checks that `/sandbox/output/` contains at least one file
4. Marks the model as **Passed** or **Failed**

You will receive a **notification** in the top-right bell icon with the result.

- ✅ **Passed** → model is sent to admin for approval
- ❌ **Failed** → check the error in Developer Portal → Upload History

---

## Step 12 — Admin Approval

An admin reviews the model in **http://localhost/admin/models** and either:

- ✅ **Approves** → model appears on the Marketplace for users to buy
- ❌ **Rejects** → you get a notification with the reason

---

## Troubleshooting

### Build fails — "torch not found"
Make sure you have enough disk space. `torch` is ~800 MB.

```bash
docker system df          # check disk usage
docker system prune -f    # remove unused images/containers
```

### Container runs but output folder is empty
- Check that your script always writes to `/sandbox/output/` (not a relative path).
- Check the container logs:
  ```bash
  docker run --rm -v /tmp/sandbox/input.txt:/sandbox/input.txt:ro \
    -v /tmp/sandbox/output:/sandbox/output \
    sentiment-model:latest 2>&1
  ```

### Upload rejected — "image failed to load"
- Make sure you exported with `docker save`, not `docker export`.
- `save` = full image with layers (correct ✅)
- `export` = flat filesystem snapshot (wrong ❌)

### Model marked as Failed after testing
- The test runner writes a sample `/sandbox/input.txt` and checks for output.
- Make sure your `CMD` in the Dockerfile points to your run script.
- Test locally with Step 7 first.

---

## Quick Reference — Sandbox File Paths

| Path | Who reads/writes | Purpose |
|------|-----------------|---------|
| `/sandbox/input.txt` | Platform writes, model reads | User's text input (always present) |
| `/sandbox/params.json` | Platform writes, model reads | User-chosen parameters (always present, may be `{}`) |
| `/sandbox/output/result.txt` | Model writes | Primary text output |
| `/sandbox/output/result.json` | Model writes (optional) | Structured output |
| `/sandbox/output/output.png` | Model writes (optional) | Image output |
| `/sandbox/output/audio.wav` | Model writes (optional) | Audio output |

### params.json — Type Reference

| Param type | JSON value | Python read |
|------------|-----------|------------|
| select | `"male_1"` | `params.get("speaker", "default")` |
| number | `1.5` | `float(params.get("temperature", 1.0))` |
| boolean | `true` / `false` | `bool(params.get("verbose", False))` |
| text | `"en"` | `str(params.get("language", "en"))` |

---

## Complete File Listing

```
sentiment-model/
├── Dockerfile            # builds the container image
├── run.py                # inference script (follows sandbox protocol)
└── sentiment-model.tar   # exported image (created by docker save)
```

---

## Checklist Before Upload

- [ ] `run.py` reads `/sandbox/input.txt` (exits gracefully if missing)
- [ ] `run.py` reads `/sandbox/params.json` with a try/except and default fallback
- [ ] `run.py` writes at least one file to `/sandbox/output/`
- [ ] `run.py` calls `os.makedirs("/sandbox/output", exist_ok=True)` before any write
- [ ] Container exits cleanly (no blocking server, no `input()`)
- [ ] All model weights are baked into the image (no internet needed at runtime)
- [ ] Tested locally with Step 7 before exporting the `.tar`
- [ ] Parameters defined in the portal match the keys read in `run.py`

---

*For questions open an issue or contact the platform admin.*
