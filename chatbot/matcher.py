"""
matcher.py – Pure Python & numpy offline TF-IDF/keyword matcher for Seric AI Chatbot.
No external APIs or heavy NLP dependencies.
"""
import re
import json
import math
from pathlib import Path
from collections import Counter

DATA_PATH = Path(__file__).resolve().parent / "data" / "kb.json"

_KB = None
_INDEX = None

CONFIDENCE_THRESHOLD = 0.20

FALLBACK_MESSAGES = {
    "en": "I don't know, please contact your sericulture officer.",
    "kn": "ನನಗೆ ಈ ಮಾಹಿತಿ ತಿಳಿದಿಲ್ಲ, ದಯವಿಟ್ಟು ನಿಮ್ಮ ರೇಷ್ಮೆ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    "hi": "मुझे इसकी जानकारी नहीं है, कृपया अपने रेशम अधिकारी से संपर्क करें।"
}


def _tokenize(text: str) -> list:
    """Normalize text and split into word tokens."""
    if not text:
        return []
    # Lowercase and clean punctuation while keeping unicode letters (Kannada/Hindi)
    cleaned = re.sub(r"[^\w\s]", " ", text.lower(), flags=re.UNICODE)
    tokens = [t.strip() for t in cleaned.split() if len(t.strip()) > 1]
    return tokens


def _load_kb():
    global _KB, _INDEX
    if _KB is None:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            _KB = json.load(f)

        # Build token document frequencies for TF-IDF style scoring
        doc_count = len(_KB)
        df = Counter()
        for entry in _KB:
            entry_tokens = set()
            for lang in ("en", "kn", "hi"):
                for kw in entry.get("keywords", {}).get(lang, []):
                    entry_tokens.update(_tokenize(kw))
                for q in entry.get("questions", {}).get(lang, []):
                    entry_tokens.update(_tokenize(q))
            for tok in entry_tokens:
                df[tok] += 1

        # Compute IDF
        idf = {tok: math.log((doc_count + 1) / (count + 1)) + 1.0 for tok, count in df.items()}
        _INDEX = {"idf": idf, "doc_count": doc_count}
    return _KB, _INDEX


def find_answer(query: str, lang: str = "en") -> dict:
    """Match query against offline KB and return answer with confidence score."""
    kb, index = _load_kb()
    lang = lang if lang in ("en", "kn", "hi") else "en"
    q_tokens = _tokenize(query)

    if not q_tokens:
        return {
            "matched": False,
            "answer": FALLBACK_MESSAGES[lang],
            "confidence": 0.0,
            "matched_id": None,
            "matched_question": "",
            "suggestions": get_suggestions(lang, n=3),
            "fallback": True,
            "source": "Fallback",
            "verified": False
        }

    idf = index["idf"]
    scored = []

    for entry in kb:
        score = 0.0

        # 1. Keyword matching (weighted x2)
        kw_list = entry.get("keywords", {}).get(lang, []) + entry.get("keywords", {}).get("en", [])
        kw_tokens = set()
        for kw in kw_list:
            kw_tokens.update(_tokenize(kw))

        for tok in q_tokens:
            if tok in kw_tokens:
                score += 2.0 * idf.get(tok, 1.0)
            else:
                # Substring match in Indic or English words
                for kt in kw_tokens:
                    if tok in kt or kt in tok:
                        score += 1.0 * idf.get(tok, 0.5)
                        break

        # 2. Question similarity matching
        q_list = entry.get("questions", {}).get(lang, []) + entry.get("questions", {}).get("en", [])
        best_q_sim = 0.0
        best_q_text = entry.get("questions", {}).get(lang, [""])[0]

        for cand_q in q_list:
            c_tokens = _tokenize(cand_q)
            overlap = set(q_tokens).intersection(set(c_tokens))
            if overlap:
                sim = sum(idf.get(t, 1.0) for t in overlap) / (math.sqrt(len(q_tokens) * len(c_tokens)) + 1e-5)
                if sim > best_q_sim:
                    best_q_sim = sim
                    best_q_text = cand_q

        total_score = (score * 0.5) + (best_q_sim * 0.5)
        scored.append((entry, total_score, best_q_text))

    # Rank entries by score
    scored.sort(key=lambda x: x[1], reverse=True)
    best_entry, best_score, best_q = scored[0]

    # Normalize confidence to [0.0, 1.0]
    confidence = round(min(best_score / 3.5, 0.98), 2)

    if confidence < CONFIDENCE_THRESHOLD:
        top_suggestions = []
        for e, _, _ in scored[:3]:
            qs = e.get("questions", {}).get(lang, [])
            if qs:
                top_suggestions.append(qs[0])

        return {
            "matched": False,
            "answer": FALLBACK_MESSAGES[lang],
            "confidence": confidence,
            "matched_id": None,
            "matched_question": "",
            "suggestions": top_suggestions or get_suggestions(lang, n=3),
            "fallback": True,
            "source": "Fallback",
            "verified": False
        }

    # Successful match
    top_suggestions = []
    for e, _, _ in scored[1:4]:
        qs = e.get("questions", {}).get(lang, [])
        if qs:
            top_suggestions.append(qs[0])

    ans = best_entry.get("answer", {}).get(lang) or best_entry.get("answer", {}).get("en", "")

    return {
        "matched": True,
        "answer": ans,
        "confidence": confidence,
        "matched_id": best_entry.get("id"),
        "matched_question": best_q,
        "suggestions": top_suggestions,
        "fallback": False,
        "source": best_entry.get("source", "Central Silk Board"),
        "verified": best_entry.get("verified", False)
    }


def get_suggestions(lang: str = "en", n: int = 5) -> list:
    """Return top default suggested questions for quick chip tapping."""
    kb, _ = _load_kb()
    lang = lang if lang in ("en", "kn", "hi") else "en"
    # Curated varied starter IDs: 1 (grasserie), 9 (chawki feeding), 16 (disinfectant), 28 (incubation), 41 (market price)
    starter_ids = [1, 9, 16, 28, 41]
    suggestions = []
    for entry in kb:
        if entry.get("id") in starter_ids:
            qs = entry.get("questions", {}).get(lang, [])
            if qs:
                suggestions.append(qs[0])
        if len(suggestions) >= n:
            break
    return suggestions
