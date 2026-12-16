"""Bilingual (EN/ID) text normalization, domain synonym expansion, and sparse/subword vectorization."""

from __future__ import annotations

import hashlib
import math
import re
from collections import Counter

# Common English and Indonesian stopwords that carry little technical signal.
STOPWORDS: frozenset[str] = frozenset(
    {
        # English
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have",
        "in", "into", "is", "it", "its", "of", "on", "or", "that", "the", "their",
        "this", "to", "using", "via", "was", "were", "will", "with", "within", "can",
        "need", "needs", "seeking", "solution", "system", "method", "based", "high",
        "low", "new", "novel", "used", "use", "application", "industrial", "industry",
        # Indonesian
        "ada", "adalah", "akan", "atau", "bagi", "bahwa", "berbasis", "bisa", "dalam",
        "dan", "dari", "dengan", "di", "untuk", "ini", "itu", "juga", "kami", "ke",
        "kegiatan", "kepada", "karena", "lebih", "melalui", "membutuhkan", "memiliki",
        "menggunakan", "menjadi", "merupakan", "pada", "para", "perusahaan", "riset",
        "secara", "serta", "sebagai", "sistem", "solusi", "sudah", "tidak", "yang",
    }
)

# Canonical technical domain synonym clusters (supports EN + ID terminology).
SYNONYM_GROUPS: tuple[tuple[str, ...], ...] = (
    ("battery", "batteries", "baterai", "liion", "lithium", "cathode", "katoda", "anode", "energy_storage"),
    ("recycle", "recycling", "daur_ulang", "recovery", "extraction", "ekstraksi", "hydrometallurgy"),
    ("solar", "photovoltaic", "pv", "surya", "panel_surya", "renewable"),
    ("water", "air", "wastewater", "limbah_cair", "membrane", "membran", "filtration", "filtrasi", "purification"),
    ("ai", "artificial_intelligence", "machine_learning", "deep_learning", "neural", "computer_vision", "kecerdasan_buatan"),
    ("sensor", "iot", "telemetry", "predictive_maintenance", "vibration", "monitoring", "pemantauan"),
    ("catalyst", "katalis", "catalytic", "biocatalyst", "enzyme", "enzim"),
    ("bioplastic", "biopolymer", "biodegradable", "bioplastik", "polimer", "packaging", "kemasan"),
    ("palm_oil", "sawit", "cpo", "oleochemical", "biolubricant", "pelumas"),
    ("concrete", "beton", "cement", "semen", "geopolymer", "fly_ash", "decarbonization", "low_carbon"),
    ("carbon", "co2", "karbon", "capture", "microalgae", "mikroalga", "bioreactor", "bioreaktor"),
    ("agriculture", "pertanian", "agritech", "drone", "multispectral", "crop", "tanaman", "fertilizer", "pupuk"),
    ("halal", "biosensor", "food_safety", "pangan", "detection", "deteksi", "rapid_test"),
    ("nickel", "nikel", "cobalt", "kobalt", "smelter", "mining", "pertambangan", "mineral"),
    ("textile", "tekstil", "dye", "pewarna", "effluent"),
)

_SYNONYM_MAP: dict[str, str] = {}
for _group in SYNONYM_GROUPS:
    _canonical = _group[0]
    for _term in _group:
        _SYNONYM_MAP[_term] = _canonical

_TOKEN_RE = re.compile(r"[a-z0-9]+(?:[-_][a-z0-9]+)*")
_SUFFIXES = ("ations", "ation", "ments", "ment", "ities", "ity", "ingly", "edly", "ing", "ies", "ied", "ers", "er", "ed", "es", "s")


def light_stem(token: str) -> str:
    """Apply lightweight deterministic suffix stripping without mangling short tokens."""
    if len(token) <= 4 or "_" in token or token.isdigit():
        return token
    for suffix in _SUFFIXES:
        if token.endswith(suffix) and len(token) - len(suffix) >= 4:
            if suffix == "ies":
                return token[:-3] + "y"
            if suffix == "ied":
                return token[:-3] + "y"
            return token[: -len(suffix)]
    return token


def normalize_phrase_connectors(text: str) -> str:
    """Normalize known multi-word technical terms into canonical underscore tokens."""
    lowered = text.lower()
    replacements = (
        ("li-ion", "liion"),
        ("lithium-ion", "liion"),
        ("lithium ion", "liion"),
        ("daur ulang", "daur_ulang"),
        ("energy storage", "energy_storage"),
        ("artificial intelligence", "artificial_intelligence"),
        ("machine learning", "machine_learning"),
        ("deep learning", "deep_learning"),
        ("computer vision", "computer_vision"),
        ("kecerdasan buatan", "kecerdasan_buatan"),
        ("predictive maintenance", "predictive_maintenance"),
        ("palm oil", "palm_oil"),
        ("fly ash", "fly_ash"),
        ("low carbon", "low_carbon"),
        ("low-carbon", "low_carbon"),
        ("panel surya", "panel_surya"),
        ("limbah cair", "limbah_cair"),
        ("food safety", "food_safety"),
        ("rapid test", "rapid_test"),
    )
    for src, dst in replacements:
        lowered = lowered.replace(src, dst)
    return lowered


def tokenize(text: str, expand_synonyms: bool = True) -> list[str]:
    """Tokenize text, remove stopwords, stem, and optionally append canonical domain concepts."""
    if not text:
        return []
    prepared = normalize_phrase_connectors(text)
    raw_tokens = _TOKEN_RE.findall(prepared)
    result: list[str] = []
    for raw in raw_tokens:
        clean = raw.replace("-", "_")
        if clean in STOPWORDS or len(clean) <= 1:
            continue
        stemmed = light_stem(clean)
        if stemmed in STOPWORDS:
            continue
        result.append(stemmed)
        if expand_synonyms:
            canonical = _SYNONYM_MAP.get(clean) or _SYNONYM_MAP.get(stemmed)
            if canonical and canonical != stemmed:
                result.append(canonical)
    return result


def hashed_subword_embedding(text: str, dim: int = 128) -> list[float]:
    """Build an L2-normalized dense-like semantic vector via signed character trigram & token hashing.

    This enables pure-stdlib semantic similarity across morphological variants, compound
    words, and minor spelling differences without external ML packages.
    """
    if not text or dim <= 0:
        return [0.0] * max(dim, 1)

    vec = [0.0] * dim
    tokens = tokenize(text, expand_synonyms=True)
    if not tokens:
        return vec

    features: list[tuple[str, float]] = []
    for tok in tokens:
        features.append((f"tok:{tok}", 1.5))
        padded = f"<{tok}>"
        if len(padded) >= 3:
            for i in range(len(padded) - 2):
                features.append((f"tri:{padded[i:i+3]}", 0.5))

    for feat, weight in features:
        digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
        h = int.from_bytes(digest, "big")
        bucket = h % dim
        sign = 1.0 if ((h >> 1) & 1) == 0 else -1.0
        vec[bucket] += sign * weight

    norm = math.sqrt(sum(v * v for v in vec))
    if norm == 0.0:
        return vec
    return [v / norm for v in vec]


def cosine_dense(a: list[float], b: list[float]) -> float:
    """Cosine similarity clamped to [0.0, 1.0] for L2-normalized vectors."""
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    return max(0.0, min(1.0, dot))


def cosine_sparse(a: Counter[str] | dict[str, float], b: Counter[str] | dict[str, float]) -> float:
    """Compute cosine similarity between two sparse term-weight maps."""
    if not a or not b:
        return 0.0
    if len(a) > len(b):
        a, b = b, a
    dot = sum(val * b[term] for term, val in a.items() if term in b)
    if dot <= 0.0:
        return 0.0
    norm_a = math.sqrt(sum(v * v for v in a.values()))
    norm_b = math.sqrt(sum(v * v for v in b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return max(0.0, min(1.0, dot / (norm_a * norm_b)))
