"""
Centralized configuration — all settings loaded from environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Paths ────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
CSV_PATH = DATA_DIR / "medicine_dataset.csv"

# ── API Keys ─────────────────────────────────────────────
HF_API_TOKEN = os.getenv("HF_API_TOKEN")

# ── Model Settings ───────────────────────────────────────
HF_MODEL = "Qwen/Qwen2.5-7B-Instruct"
HF_API_URL = f"https://api-inference.huggingface.co/models/{HF_MODEL}"

# ── Search Settings ──────────────────────────────────────
TOP_K_RESULTS = 5
