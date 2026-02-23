"""
RAG Service — Retrieval Augmented Generation Engine.

Responsibilities:
  - Load CSV medicine data with pandas
  - Perform keyword search against the dataframe
  - Generate AI responses using Qwen via HuggingFace Inference API
"""

import random
import pandas as pd
import requests

from src.core.config import (
    CSV_PATH, HF_API_TOKEN, HF_API_URL, TOP_K_RESULTS,
)
from src.core.prompts import SYSTEM_PROMPT, NO_RESULTS_MESSAGE, ERROR_MESSAGES


# ── Load Medicine Data ───────────────────────────────────
_df = None


def _get_dataframe() -> pd.DataFrame:
    """Lazy-load the CSV into a DataFrame (cached after first call)."""
    global _df
    if _df is None:
        print("📦 Loading CSV data...")
        _df = pd.read_csv(CSV_PATH)
        # Pre-build a combined searchable text column
        _df["_search"] = (
            _df["Name"].fillna("") + " " +
            _df["Category"].fillna("") + " " +
            _df["Indication"].fillna("") + " " +
            _df["Dosage Form"].fillna("") + " " +
            _df["Classification"].fillna("")
        ).str.lower()
        print(f"✅ {len(_df)} obat dimuat dari CSV.")
    return _df


# ── Indonesian → English Symptom Mapping ─────────────────

_ID_TO_EN = {
    # Gejala umum
    "pilek": "virus", "flu": "virus", "influenza": "virus",
    "batuk": "infection", "berdahak": "infection",
    "demam": "fever", "panas": "fever", "meriang": "fever",
    "sakit": "pain", "nyeri": "pain", "pegal": "pain", "ngilu": "pain",
    "pusing": "pain", "migrain": "pain", "cephalgia": "pain",
    "luka": "wound", "lecet": "wound", "gores": "wound",
    "infeksi": "infection", "radang": "infection", "bengkak": "infection",
    "jamur": "fungus", "kurap": "fungus", "panu": "fungus", "gatal": "fungus",
    "diabetes": "diabetes", "gula": "diabetes", "kencing": "diabetes",
    "depresi": "depression", "sedih": "depression", "cemas": "depression",
    "stress": "depression", "gelisah": "depression",
    # Kategori obat
    "antibiotik": "antibiotic", "antijamur": "antifungal",
    "antiseptik": "antiseptic", "antivirus": "antiviral",
    "pereda": "analgesic", "obat": "",
    # Bentuk sediaan
    "tablet": "tablet", "sirup": "syrup", "kapsul": "capsule",
    "salep": "ointment", "krim": "cream", "suntik": "injection",
}


def _translate_keywords(keywords: list[str]) -> list[str]:
    """Translate Indonesian symptom keywords to English equivalents."""
    translated = []
    for kw in keywords:
        en = _ID_TO_EN.get(kw)
        if en:
            translated.append(en)
        translated.append(kw)  # keep original too
    return [k for k in translated if k]  # remove empty strings


# ── Search ───────────────────────────────────────────────

def search(query: str, top_k: int = TOP_K_RESULTS) -> list[dict]:
    """
    Perform keyword search in the medicine DataFrame.

    Translates Indonesian keywords to English, then finds rows
    matching ANY keyword. Results are ranked by number of matches.
    """
    df = _get_dataframe()
    keywords = query.lower().split()

    if not keywords:
        return []

    # Translate Indonesian → English
    keywords = _translate_keywords(keywords)

    # Count how many keywords each row matches
    df = df.copy()
    df["_score"] = sum(
        df["_search"].str.contains(kw, case=False, na=False)
        for kw in keywords
    )

    # Filter rows with at least 1 match, sort by score
    matches = df[df["_score"] > 0].nlargest(top_k, "_score")

    if matches.empty:
        return []

    return matches[
        ["Name", "Category", "Dosage Form", "Strength",
         "Manufacturer", "Indication", "Classification"]
    ].to_dict("records")


# ── Response Generation ──────────────────────────────────

def generate_response(user_query: str) -> str:
    """
    Full RAG pipeline: search → build context → Qwen → formatted response.
    """
    # 1. Retrieve relevant medicines
    medicines = search(user_query)

    if not medicines:
        return NO_RESULTS_MESSAGE

    # 2. Build context from search results
    context_lines = ["DATA OBAT YANG RELEVAN:"]
    for i, m in enumerate(medicines, 1):
        context_lines.append(
            f"{i}. {m['Name']} | {m['Category']} | {m['Dosage Form']} "
            f"| {m['Strength']} | {m['Manufacturer']} "
            f"| Indikasi: {m['Indication']} | {m['Classification']}"
        )
    context = "\n".join(context_lines)

    # 3. Build prompt
    full_prompt = f"""{SYSTEM_PROMPT}

{context}

KELUHAN DARI KONSUMEN:
{user_query}

Berikan rekomendasi yang hangat dan informatif berdasarkan data obat di atas:"""

    # 4. Call HuggingFace Inference API
    try:
        headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}
        payload = {
            "inputs": full_prompt,
            "parameters": {
                "max_new_tokens": 1024,
                "temperature": 0.7,
                "return_full_text": False,
            },
        }

        response = requests.post(HF_API_URL, headers=headers, json=payload, timeout=60)

        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get("generated_text", "").strip()
            return str(result)
        elif response.status_code == 503:
            # Model is loading (cold start)
            return "Model sedang dimuat, coba lagi dalam 20-30 detik ya! ⏳"
        else:
            return random.choice(ERROR_MESSAGES)

    except Exception:
        return random.choice(ERROR_MESSAGES)
