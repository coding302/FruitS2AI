"""
i18n utility – locale extraction for documents stored in Cosmos DB.

Strategy: inline locale map
-----------------------------
Locale-sensitive text fields are stored as dicts inside a document
rather than in separate per-language documents:

    {
        "id": "store-001",
        "name": "Marjane Casa",          # locale-neutral (proper noun)
        "qualityScore": 87.3,            # locale-neutral (number)
        "primaryIssue": {                # locale-sensitive
            "fr": "Rupture de stock critique",
            "en": "Critical stock shortage"
        },
        "recommendations": [
            {
                "title": {               # locale-sensitive
                    "fr": "Réapprovisionner les bananes",
                    "en": "Restock bananas"
                },
                "priority": "critical"   # locale-neutral (enum code)
            }
        ]
    }

The BFF calls pick_locale(doc, language) before returning, so the
Angular client always receives a flat, language-specific document —
it never sees the {fr, en} map at all.

What to localize vs what to leave alone
-----------------------------------------
Localize  → free-text fields: descriptions, titles, recommendations,
             alert messages, AI insight summaries, best-practice text.
Leave as-is → IDs, enum codes, numbers, timestamps, coordinates,
              confidence scores, boolean flags.
Don't store → UI labels (button text, column headers, "Critical" badges).
              Those belong in Angular assets/i18n/fr.json / en.json.
"""

from __future__ import annotations

from typing import Any

SUPPORTED_LOCALES = {"fr", "en"}
DEFAULT_LOCALE = "fr"


def pick_locale(obj: Any, lang: str, fallback: str = DEFAULT_LOCALE) -> Any:
    """
    Recursively walk *obj* and replace every locale map with the value
    for the requested *lang*.

    A dict is treated as a locale map when ALL its keys are known locale
    codes (fr, en, ar, …).  Any dict that contains at least one non-locale
    key is treated as a regular document and its values are walked instead.

    Args:
        obj:      A document (dict), list, or scalar value.
        lang:     The requested locale, e.g. "fr" or "en".
        fallback: Locale to use when *lang* is missing from a locale map.

    Returns:
        A new object of the same shape with locale maps replaced by their
        resolved string (or whatever type the locale value is).

    Example:
        >>> doc = {"score": 87, "label": {"fr": "Excellent", "en": "Excellent"}}
        >>> pick_locale(doc, "fr")
        {"score": 87, "label": "Excellent"}
    """
    if isinstance(obj, dict):
        if _is_locale_map(obj):
            # Resolve: prefer requested lang, fall back, then return empty string
            return obj.get(lang) or obj.get(fallback) or next(iter(obj.values()), "")
        return {k: pick_locale(v, lang, fallback) for k, v in obj.items()}

    if isinstance(obj, list):
        return [pick_locale(item, lang, fallback) for item in obj]

    # Scalar (str, int, float, bool, None) — pass through unchanged
    return obj


# ── Private helpers ────────────────────────────────────────────────────────


def _is_locale_map(d: dict) -> bool:
    """
    Return True when every key in *d* is a known locale code.
    This distinguishes {"fr": "...", "en": "..."} locale maps from
    regular document dicts like {"storeId": "...", "name": "..."}.
    """
    return bool(d) and all(k in SUPPORTED_LOCALES for k in d)
