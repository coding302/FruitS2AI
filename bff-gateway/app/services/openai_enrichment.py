"""
Enrichissement des données magasins (manager, section, description) via GPT-4o
en utilisant le contexte existant dans MongoDB (stores, last_analysis, détections).

Utilisé par store-status-summary quand MongoDB retourne des magasins avec
manager/section/description manquants : GPT génère des métadonnées cohérentes
avec les données réelles (nom magasin, région, dernier état rayon, etc.).
"""

from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, List, Optional

# Same env as pipeline_aisearch_to_mongodb
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "").strip()
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "").strip()
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-for-fruit-quality")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")


SYSTEM_PROMPT = """Tu es un assistant pour un tableau de bord exécutif de qualité fruits (réseau retail Maroc).
On te donne une liste de magasins avec les données existantes en base (nom, storeId, et éventuellement dernier état rayon / détections).
Pour chaque magasin, génère des métadonnées réalistes et cohérentes :
- manager : un prénom + nom réaliste marocain (ex: Ahmed Benani, Fatima Zahra El Mansouri)
- managerCode : un code du type #M suivi de 4 chiffres (ex: #M2047)
- section : une section fruits en français (ex: Bananes, Agrumes, Pommes, Fraises, Raisins, Fruits Mixtes)
- sectionEmoji : un seul emoji de fruit correspondant (🍌 🍋 🍏 🍓 🍇 🍎 etc.)
- description : une courte phrase en français décrivant la situation du magasin (qualité, stock, tendance). Utilise les champs shelf_state, total_detections, defects_count quand ils sont fournis pour adapter la description.

Réponds UNIQUEMENT avec un objet JSON valide de la forme :
{"stores": [ {"storeId": "...", "manager": "...", "managerCode": "...", "section": "...", "sectionEmoji": "...", "description": "..." }, ... ]}
Un objet par magasin, dans le même ordre que la liste fournie. Pas de texte avant ni après le JSON."""


def _build_user_content(store_statuses: List[Dict[str, Any]], last_analysis: Optional[Dict[str, Any]]) -> str:
    """Build context for GPT from MongoDB store list + last_analysis."""
    rows = []
    for s in store_statuses:
        store_id = s.get("storeId") or s.get("name") or ""
        name = s.get("name") or s.get("storeName") or store_id
        manager = s.get("manager")
        if isinstance(manager, dict):
            manager = manager.get("name") or ""
        else:
            manager = str(manager or "")
        section = s.get("section")
        if isinstance(section, dict):
            section = section.get("name") or ""
        else:
            section = str(section or "")
        desc = s.get("description") or ""

        ctx = {"storeId": store_id, "name": name}
        if manager:
            ctx["manager"] = manager
        if section:
            ctx["section"] = section
        if desc:
            ctx["description"] = desc

        # Attach last_analysis for this store if it matches
        if last_analysis:
            la_store_id = last_analysis.get("store_id") or last_analysis.get("storeId") or ""
            la_name = (last_analysis.get("store_name") or "").lower()
            if la_store_id == store_id or (la_name and name.lower() in la_name) or (name.lower() in la_name):
                ctx["shelf_state"] = last_analysis.get("shelf_state") or ""
                ctx["total_detections"] = last_analysis.get("total_detections") or 0
                ctx["defects_count"] = last_analysis.get("defects_count") or 0
        rows.append(ctx)
    return json.dumps(rows, ensure_ascii=False, indent=2)


def _parse_gpt_response(text: str) -> Dict[str, Dict[str, str]]:
    """Parse GPT JSON response into storeId -> { manager, managerCode, section, sectionEmoji, description }."""
    text = (text or "").strip()
    if "```" in text:
        m = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
        if m:
            text = m.group(1).strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {}
    stores = data.get("stores") if isinstance(data, dict) else None
    if not isinstance(stores, list):
        return {}
    result = {}
    for s in stores:
        if not isinstance(s, dict):
            continue
        sid = s.get("storeId")
        if not sid:
            continue
        result[str(sid)] = {
            "manager": str(s.get("manager") or "").strip(),
            "managerCode": str(s.get("managerCode") or "").strip(),
            "section": str(s.get("section") or "").strip(),
            "sectionEmoji": str(s.get("sectionEmoji") or "🍎").strip() or "🍎",
            "description": str(s.get("description") or "").strip(),
        }
    return result


async def enrich_store_statuses_from_context(
    store_statuses: List[Dict[str, Any]],
    last_analysis: Optional[Dict[str, Any]] = None,
) -> Dict[str, Dict[str, str]]:
    """
    Call GPT-4o to fill missing manager / section / description for each store
    using existing MongoDB context (store names, last_analysis when present).

    Returns a dict storeId -> { manager, managerCode, section, sectionEmoji, description }.
    Empty dict if OpenAI is not configured or the call fails.
    """
    if not AZURE_OPENAI_API_KEY or not AZURE_OPENAI_ENDPOINT or not store_statuses:
        return {}

    user_content = _build_user_content(store_statuses, last_analysis)
    try:
        from openai import AsyncAzureOpenAI
    except ImportError:
        return {}

    client = AsyncAzureOpenAI(
        api_key=AZURE_OPENAI_API_KEY,
        api_version=AZURE_OPENAI_API_VERSION,
        azure_endpoint=AZURE_OPENAI_ENDPOINT.rstrip("/"),
    )
    try:
        response = await client.chat.completions.create(
            model=AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_content},
            ],
            temperature=0.2,
            max_tokens=2048,
        )
        text = (response.choices[0].message.content or "").strip()
        return _parse_gpt_response(text)
    except Exception:
        return {}
