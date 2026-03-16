#!/usr/bin/env python3
"""
Pipeline: AI Search → GPT-4o (schema + transform) → MongoDB (qfruit)

Écrit dans MongoDB :
  - qfruit.detections   : documents transformés par GPT-4o (détections qualité/stock)
  - qfruit.last_analysis : dernier résumé d'analyse (store, shelf_state, détections, défauts) → alimente tous les écrans
  - qfruit.stores       : upsert des magasins issus des détections (storeId, name, regionId) pour que le BFF ait toutes les infos

Tous les écrans (Tableau de bord, Alertes, Performance magasins, Vue régionale, Stock, Drill-down, etc.)
lisent ces données via le BFF → une fois le pipeline exécuté, les interfaces affichent la dernière info.

1. Read documents from Azure AI Search index (fruits-quality).
2. Send each (or batch) to GPT-4o with the transformation prompt.
3. Ingest the transformed JSON into MongoDB (qfruit) in BFF-aligned schema.
4. Write last_analysis + upsert stores; checkpoint in _sync_metadata; optional Event Hub / Logic App.

Run from project root with .env set:
  MONGODB_URI, MONGODB_DB_NAME=qfruit
  Optional: BFF_BASE_URL (API Upload only; pipeline écrit last_analysis directement dans MongoDB)
  SEARCH_ENDPOINT, SEARCH_API_KEY, SEARCH_INDEX_NAME
  AZURE_OPENAI_*, MONGODB_*
  Optional: EVENT_HUB_CONNECTION_STRING, EVENT_HUB_NAME for notifications
  Optional: LOGIC_APP_INGESTION_TRIGGER_URL (HTTP trigger URL; key in query string or LOGIC_APP_INGESTION_TRIGGER_KEY in header)
  Store geo (enrichment): optional STORE_GEO_JSON_PATH or STORE_GEO_JSON; if unset, loaded from MongoDB qfruit.stores.
  Transformed docs include _logicAppRouting (qualityTier, needsAlert, storeId, regionId) for Logic App conditions.

  python pipeline_aisearch_to_mongodb.py [--limit N]
"""

import os
import sys
import json
import re
import argparse
from datetime import datetime
from typing import Optional, List

# Load .env from project root
from dotenv import load_dotenv
_config_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(_config_dir, ".env"))

# Config: prefer config.py if available
try:
    from config import (
        SEARCH_ENDPOINT,
        SEARCH_API_KEY,
        SEARCH_INDEX_NAME,
        AZURE_OPENAI_ENDPOINT,
        AZURE_OPENAI_API_KEY,
        AZURE_OPENAI_DEPLOYMENT,
        AZURE_OPENAI_API_VERSION,
    )
except ImportError:
    SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT") or os.getenv("search_endpoint")
    SEARCH_API_KEY = os.getenv("SEARCH_API_KEY") or os.getenv("search_api_key")
    SEARCH_INDEX_NAME = os.getenv("SEARCH_INDEX_NAME") or os.getenv("search_index_name", "fruits-quality")
    AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
    AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
    AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-for-fruit-quality")
    AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")

MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB = os.getenv("MONGODB_DB_NAME", "qfruit")
EVENT_HUB_CONNECTION_STRING = os.getenv("EVENT_HUB_CONNECTION_STRING", "").strip()
EVENT_HUB_NAME = os.getenv("EVENT_HUB_NAME", "fruit-quality-events").strip()

# Optional: Azure Logic App HTTP trigger (when ingestion completes — e.g. refresh Power BI, send report)
LOGIC_APP_INGESTION_TRIGGER_URL = os.getenv("LOGIC_APP_INGESTION_TRIGGER_URL", "").strip()
LOGIC_APP_INGESTION_TRIGGER_KEY = os.getenv("LOGIC_APP_INGESTION_TRIGGER_KEY", "").strip()

# Store geo: loaded dynamically from STORE_GEO_JSON_PATH, STORE_GEO_JSON, or MongoDB qfruit.stores
STORE_GEO_JSON_PATH = os.getenv("STORE_GEO_JSON_PATH", "").strip()
STORE_GEO_JSON = os.getenv("STORE_GEO_JSON", "").strip()

_STORE_GEO_CACHE: Optional[dict] = None


def _normalize_store_geo(doc: dict) -> dict:
    """Normalize a store doc to canonical shape: storeId, name, regionId, region, lat, lng, address."""
    sid = doc.get("storeId") or doc.get("store_id") or ""
    coords = doc.get("coordinates") or {}
    lat = doc.get("lat")
    if lat is None and isinstance(coords, dict):
        lat = coords.get("lat")
    lng = doc.get("lng")
    if lng is None and isinstance(coords, dict):
        lng = coords.get("lng")
    return {
        "storeId": sid,
        "name": doc.get("name") or doc.get("storeName") or doc.get("store_name") or "",
        "regionId": doc.get("regionId") or doc.get("region_id") or "",
        "region": doc.get("region") or "",
        "lat": float(lat) if lat is not None else None,
        "lng": float(lng) if lng is not None else None,
        "address": doc.get("address") or "",
    }


def _load_store_geo(db=None) -> dict:
    """
    Load store geo data dynamically. Order: STORE_GEO_JSON_PATH file → STORE_GEO_JSON env → MongoDB stores.
    Returns dict storeId -> { storeId, name, regionId, region, lat, lng, address }.
    """
    global _STORE_GEO_CACHE
    if _STORE_GEO_CACHE is not None:
        return _STORE_GEO_CACHE

    out = {}

    def _parse_store_geo_items(data):
        """Convert file/env JSON to list of store dicts (list, or dict keyed by storeId, or {stores: [...]})."""
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            if "stores" in data:
                return data["stores"] if isinstance(data["stores"], list) else []
            return [dict(item, storeId=item.get("storeId") or item.get("store_id") or k) for k, item in data.items() if isinstance(item, dict)]
        return []

    # 1) JSON file path
    if STORE_GEO_JSON_PATH and os.path.isfile(STORE_GEO_JSON_PATH):
        try:
            with open(STORE_GEO_JSON_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            for item in _parse_store_geo_items(data):
                if isinstance(item, dict):
                    norm = _normalize_store_geo(item)
                    if norm["storeId"] and (norm.get("lat") is not None or norm.get("lng") is not None):
                        out[norm["storeId"]] = norm
            _STORE_GEO_CACHE = out
            return out
        except Exception as e:
            print(f"   [store_geo] Warning: could not load {STORE_GEO_JSON_PATH}: {e}")

    # 2) Inline JSON env
    if STORE_GEO_JSON:
        try:
            data = json.loads(STORE_GEO_JSON)
            for item in _parse_store_geo_items(data):
                if isinstance(item, dict):
                    norm = _normalize_store_geo(item)
                    if norm["storeId"] and (norm.get("lat") is not None or norm.get("lng") is not None):
                        out[norm["storeId"]] = norm
            _STORE_GEO_CACHE = out
            return out
        except Exception as e:
            print(f"   [store_geo] Warning: could not parse STORE_GEO_JSON: {e}")

    # 3) MongoDB qfruit.stores
    if db is not None:
        try:
            for doc in db["stores"].find({}):
                norm = _normalize_store_geo(doc)
                if norm["storeId"] and (norm.get("lat") is not None or norm.get("lng") is not None):
                    out[norm["storeId"]] = norm
            _STORE_GEO_CACHE = out
            return out
        except Exception as e:
            print(f"   [store_geo] Warning: could not load from MongoDB stores: {e}")

    if MONGODB_URI and db is None:
        try:
            from pymongo import MongoClient
            client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
            db = client[MONGODB_DB]
            for doc in db["stores"].find({}):
                norm = _normalize_store_geo(doc)
                if norm["storeId"] and (norm.get("lat") is not None or norm.get("lng") is not None):
                    out[norm["storeId"]] = norm
            client.close()
            _STORE_GEO_CACHE = out
            return out
        except Exception as e:
            print(f"   [store_geo] Warning: could not load from MongoDB: {e}")

    _STORE_GEO_CACHE = out
    return out

# GPT system prompt: transform raw AI Search doc → target MongoDB schema (BFF-aligned, Logic App–friendly)
SYSTEM_PROMPT = (
    "You are a data transformation engine. "
    "Map the raw Azure Search document to the target MongoDB schema so that both the BFF API and Azure Logic Apps can consume it. "
    "Rules:\n"
    "  1. Use the schema field names (camelCase)\n"
    "  2. Remove null, empty string, and empty array fields\n"
    "  3. Parse date strings to ISO 8601 format\n"
    "  4. Strip all metadata_storage_* and @search.* fields\n"
    "  5. Add _source = 'azure_search'\n"
    "  6. Preserve the original document id as _searchId\n"
    "  7. Logic App routing: add an object _logicAppRouting with:\n"
    "     - qualityTier: 'critical' | 'attention' | 'ok' (infer from quality/defect/confidence: critical = defect or low quality, attention = borderline, ok = good)\n"
    "     - needsAlert: boolean true if the detection suggests an alert (defect, spoilage, empty shelf, or quality below threshold)\n"
    "     - storeId: copy of store_id/storeId for workflow branching\n"
    "     - regionId: if present in source, for regional Logic App flows\n"
    "  8. Keep quality, storeId, and any defect/confidence fields so Logic App conditions can branch on them.\n"
    "Return ONLY the transformed JSON object, nothing else."
)


def _serialize_for_gpt(obj):
    """Convert doc to JSON-friendly dict (dates, ObjectId, etc.)."""
    if hasattr(obj, "isoformat"):
        return obj.isoformat() + "Z" if not str(obj).endswith("Z") else str(obj)
    if hasattr(obj, "__iter__") and not isinstance(obj, (str, bytes, dict)):
        return list(obj)
    if isinstance(obj, dict):
        return {k: _serialize_for_gpt(v) for k, v in obj.items()}
    return obj


def fetch_from_ai_search(limit: int = 100):
    """Fetch documents from Azure AI Search (fruits-quality)."""
    from azure.core.credentials import AzureKeyCredential
    from azure.search.documents import SearchClient

    client = SearchClient(
        endpoint=SEARCH_ENDPOINT,
        index_name=SEARCH_INDEX_NAME,
        credential=AzureKeyCredential(SEARCH_API_KEY),
    )
    results = list(client.search(search_text="*", top=limit))
    docs = []
    for r in results:
        d = dict(r)
        docs.append(d)
    return docs


def transform_with_gpt(raw_doc: dict, openai_client) -> Optional[dict]:
    """Send raw doc to GPT-4o; return transformed JSON object."""
    try:
        payload = _serialize_for_gpt(raw_doc)
        user_content = json.dumps(payload, default=str, ensure_ascii=False)

        response = openai_client.chat.completions.create(
            model=AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_content},
            ],
            temperature=0,
            max_tokens=4096,
        )
        text = (response.choices[0].message.content or "").strip()
        # Extract JSON (handle markdown code blocks)
        if "```" in text:
            m = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
            if m:
                text = m.group(1).strip()
        return json.loads(text)
    except Exception as e:
        print(f"   GPT transform error: {e}")
        return None


def _enrich_with_geo(doc: dict, store_geo: dict) -> dict:
    """Add lat/lng coordinates to a detection doc based on store_id if missing."""
    sid = doc.get("storeId") or doc.get("store_id") or doc.get("_searchId", "")
    geo = store_geo.get(sid)
    if not geo:
        sname = (doc.get("storeName") or doc.get("store_name") or "").lower()
        for sg in store_geo.values():
            if (sg.get("name") or "").lower() in sname or sname in (sg.get("name") or "").lower():
                geo = sg
                break
    if geo:
        if geo.get("lat") is not None:
            doc.setdefault("store_lat", geo["lat"])
        if geo.get("lng") is not None:
            doc.setdefault("store_lng", geo["lng"])
        doc.setdefault("store_address", geo.get("address") or "")
        if geo.get("region"):
            doc.setdefault("region", geo["region"])
    return doc


def upsert_stores_collection(db, store_geo: dict) -> int:
    """Ensure MongoDB qfruit.stores collection has all stores with lat/lng from the given store_geo map."""
    coll = db["stores"]
    n = 0
    for sid, geo in store_geo.items():
        if geo.get("lat") is None and geo.get("lng") is None:
            continue
        coll.update_one(
            {"storeId": sid},
            {"$set": {
                "storeId": sid,
                "name": geo.get("name") or "",
                "regionId": geo.get("regionId") or "",
                "region": geo.get("region") or "",
                "lat": geo.get("lat"),
                "lng": geo.get("lng"),
                "address": geo.get("address") or "",
                "_source": "pipeline_seed",
                "updatedAt": datetime.utcnow(),
            }},
            upsert=True,
        )
        n += 1
    return n


def ingest_into_mongodb(docs: List[dict], collection_name: str = "detections"):
    """Insert or upsert transformed docs into MongoDB qfruit; also upserts stores with lat/lng."""
    from pymongo import MongoClient

    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=10000)
    db = client[MONGODB_DB]

    # Load store geo dynamically (file / env / MongoDB) and sync to qfruit.stores
    store_geo = _load_store_geo(db)
    stores_n = upsert_stores_collection(db, store_geo)
    if stores_n:
        print(f"   [geo] Upserted {stores_n} stores with lat/lng into qfruit.stores")
    elif store_geo:
        print(f"   [geo] Using {len(store_geo)} stores for enrichment (already in qfruit.stores)")

    coll = db[collection_name]
    inserted = 0
    for doc in docs:
        if not doc:
            continue
        doc = _enrich_with_geo(doc, store_geo)
        search_id = doc.get("_searchId") or doc.get("id")
        if search_id is not None:
            coll.update_one(
                {"_searchId": search_id},
                {"$set": {**doc, "updatedAt": datetime.utcnow()}},
                upsert=True,
            )
            inserted += 1
        else:
            doc.setdefault("_source", "azure_search")
            doc.setdefault("createdAt", datetime.utcnow())
            coll.insert_one(doc)
            inserted += 1
    client.close()
    return inserted


def upsert_last_analysis_to_mongodb(transformed: List[dict], doc_count: int) -> None:
    """
    Écrit automatiquement last_analysis dans MongoDB après ingestion (même forme que POST /api/bff/last-analysis).
    Aucun script manuel requis — le dashboard Executive lit qfruit.last_analysis dès que le pipeline a tourné.
    """
    if not MONGODB_URI or not transformed:
        return
    try:
        from pymongo import MongoClient
    except ImportError:
        return

    def _defect(q) -> bool:
        if not q:
            return False
        s = str(q).lower()
        return any(k in s for k in ("moldy", "rotten", "spoiled", "bruised", "damaged", "defect", "pourri", "moisi"))

    by_store = {}
    for d in transformed:
        if not isinstance(d, dict):
            continue
        sid = d.get("storeId") or d.get("store_id") or ""
        sname = d.get("storeName") or d.get("store_name") or sid or "Inconnu"
        key = (sid, sname)
        if key not in by_store:
            by_store[key] = {"region_id": d.get("regionId") or d.get("region_id") or "", "items": []}
        q = d.get("quality") or d.get("ml_prediction") or ""
        by_store[key]["items"].append(q)

    if not by_store:
        return
    best = max(by_store.keys(), key=lambda k: len(by_store[k]["items"]))
    sid, sname = best
    items = by_store[best]["items"]
    defects = sum(1 for q in items if _defect(q))
    total = len(items)
    if total >= 10:
        shelf_state = "FULL"
    elif total >= 3:
        shelf_state = "PARTIAL"
    elif total >= 1:
        shelf_state = "LOW"
    else:
        shelf_state = "EMPTY"

    alerts = []
    if defects:
        alerts.append(f"Qualité : {defects} occurrence(s) de défauts (Moldy/Rotten/etc.) sur {total} détection(s).")
    if not alerts:
        alerts = ["Dernière synchronisation pipeline — voir détections en base."]

    now = datetime.utcnow()
    payload = {
        "source": "upload",
        "store_id": sid,
        "store_name": sname,
        "region_id": by_store[best].get("region_id") or "",
        "total_detections": total,
        "defects_count": defects,
        "shelf_state": shelf_state,
        "alerts": alerts,
        "recommendations": [
            "Sync automatique depuis pipeline AI Search → MongoDB.",
            "Vérifier le rayon si défauts détectés.",
        ],
        "has_video": False,
        "synced_from": "pipeline_auto",
        "updatedAt": now,
    }
    try:
        client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        db = client[MONGODB_DB]
        db.last_analysis.update_one(
            {"source": "upload"},
            {"$set": payload},
            upsert=True,
        )
        client.close()
        print(f"   [last_analysis] Upsert automatique (store={sname}, détections={total}, défauts={defects}).")
    except Exception as e:
        print(f"   [last_analysis] Warning: {e}")


def upsert_stores_from_transformed(transformed: List[dict]) -> None:
    """
    Met à jour les magasins EXISTANTS dans qfruit.stores (storeId déjà connus),
    sans créer de nouveaux magasins à partir des détections.

    Best practice pour ton cas : un upload vidéo pour un seul magasin ne doit
    pas augmenter le nombre total de magasins (ex. passer de 8 → 14).
    """
    if not MONGODB_URI or not transformed:
        return
    try:
        from pymongo import MongoClient
    except ImportError:
        return

    seen: set[tuple[str, str]] = set()
    stores_to_update: list[dict] = []
    for d in transformed:
        if not isinstance(d, dict):
            continue
        sid = (d.get("storeId") or d.get("store_id") or "").strip()
        sname = (d.get("storeName") or d.get("store_name") or sid or "Magasin").strip()
        rid = d.get("regionId") or d.get("region_id") or ""
        if sid and (sid, sname) not in seen:
            seen.add((sid, sname))
            stores_to_update.append(
                {"storeId": sid, "name": sname, "storeName": sname, "regionId": rid, "region_id": rid}
            )
    if not stores_to_update:
        return

    try:
        client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        db = client[MONGODB_DB]
        now = datetime.utcnow()

        # Charger la liste des storeId déjà existants pour NE PAS créer de nouveaux magasins.
        existing_ids = {
            str(doc.get("storeId") or doc.get("store_id"))
            for doc in db.stores.find({}, {"storeId": 1, "store_id": 1})
        }

        updated = 0
        for s in stores_to_update:
            if s["storeId"] not in existing_ids:
                # Magasin inconnu : on l'ignore pour ne pas faire passer 8 → 14 magasins
                continue
            db.stores.update_one(
                {"$or": [{"storeId": s["storeId"]}, {"store_id": s["storeId"]}]},
                {
                    "$set": {
                        "updatedAt": now,
                        "name": s["name"],
                        "storeName": s["storeName"],
                        "regionId": s["regionId"],
                        "region_id": s["region_id"],
                    }
                },
                upsert=False,
            )
            updated += 1
        client.close()
        print(f"   [stores] Updated {updated} existing store(s) from pipeline (aucun nouveau magasin créé).")
    except Exception as e:
        print(f"   [stores] Warning: {e}")


def write_ingestion_checkpoint(
    source: str = "azure_search",
    collection_name: str = "detections",
    doc_count: int = 0,
    run_id: Optional[str] = None,
) -> None:
    """Write a checkpoint to MongoDB _sync_metadata so BFF/clients can know when last data was pushed."""
    if not MONGODB_URI:
        return
    import uuid
    from pymongo import MongoClient
    run_id = run_id or str(uuid.uuid4())
    now = datetime.utcnow()
    doc = {
        "source": source,
        "collection": collection_name,
        "docCount": doc_count,
        "runId": run_id,
        "lastRunAt": now,
    }
    try:
        client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        db = client[MONGODB_DB]
        db["_sync_metadata"].insert_one(doc)
        client.close()
        print(f"   [checkpoint] Written to _sync_metadata (runId={run_id[:8]}...)")
    except Exception as e:
        print(f"   [checkpoint] Warning: could not write _sync_metadata: {e}")


def send_ingestion_complete_to_event_hub(
    source: str = "azure_search",
    collection_name: str = "detections",
    doc_count: int = 0,
    run_id: Optional[str] = None,
) -> bool:
    """Notify via Azure Event Hub that ingestion from AI Search to MongoDB completed (for subscribers)."""
    if not EVENT_HUB_CONNECTION_STRING or not EVENT_HUB_NAME:
        return False
    try:
        from azure.eventhub import EventHubProducerClient, EventData
    except ImportError:
        return False
    payload = {
        "event": "IngestionComplete",
        "source": source,
        "collection": collection_name,
        "docCount": doc_count,
        "runId": run_id,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    try:
        client = EventHubProducerClient.from_connection_string(
            conn_str=EVENT_HUB_CONNECTION_STRING,
            eventhub_name=EVENT_HUB_NAME,
        )
        with client:
            batch = client.create_batch()
            batch.add(EventData(json.dumps(payload, ensure_ascii=False)))
            client.send_batch(batch)
        print(f"   [eventhub] IngestionComplete event sent (docCount={doc_count}).")
        return True
    except Exception as e:
        print(f"   [eventhub] Warning: could not send IngestionComplete: {e}")
        return False


def notify_logic_app_ingestion_complete(
    source: str = "azure_search",
    collection_name: str = "detections",
    doc_count: int = 0,
    run_id: Optional[str] = None,
) -> bool:
    """Call Azure Logic App HTTP trigger when ingestion completes (e.g. refresh Power BI, run workflows)."""
    if not LOGIC_APP_INGESTION_TRIGGER_URL:
        return False
    url = LOGIC_APP_INGESTION_TRIGGER_URL
    if LOGIC_APP_INGESTION_TRIGGER_KEY:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}code={LOGIC_APP_INGESTION_TRIGGER_KEY}"
    payload = {
        "event": "IngestionComplete",
        "source": source,
        "collection": collection_name,
        "docCount": doc_count,
        "runId": run_id,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    try:
        import urllib.request
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            if 200 <= resp.getcode() < 300:
                print(f"   [logicapp] IngestionComplete trigger called (docCount={doc_count}).")
                return True
    except Exception as e:
        print(f"   [logicapp] Warning: could not call Logic App trigger: {e}")
    return False


def main():
    parser = argparse.ArgumentParser(description="AI Search → GPT-4o transform → MongoDB (qfruit)")
    parser.add_argument("--limit", type=int, default=50, help="Max documents to pull from AI Search")
    parser.add_argument("--collection", type=str, default="detections", help="Target MongoDB collection")
    parser.add_argument("--dry-run", action="store_true", help="Only fetch and transform, do not write to MongoDB")
    args = parser.parse_args()

    if not SEARCH_API_KEY or not MONGODB_URI:
        print("❌ Set SEARCH_ENDPOINT, SEARCH_API_KEY, MONGODB_URI (and AZURE_OPENAI_*) in .env")
        sys.exit(1)

    print("1. Fetching from Azure AI Search (fruits-quality)...")
    raw_docs = fetch_from_ai_search(limit=args.limit)
    print(f"   Fetched {len(raw_docs)} documents.")

    if not raw_docs:
        print("   No documents to transform. Exiting.")
        return

    print("2. Transforming with GPT-4o (schema + data transformation)...")
    from openai import AzureOpenAI
    openai_client = AzureOpenAI(
        api_key=AZURE_OPENAI_API_KEY,
        api_version=AZURE_OPENAI_API_VERSION,
        azure_endpoint=AZURE_OPENAI_ENDPOINT.rstrip("/"),
    )

    transformed = []
    for i, raw in enumerate(raw_docs):
        out = transform_with_gpt(raw, openai_client)
        if out:
            transformed.append(out)
        if (i + 1) % 10 == 0:
            print(f"   Transformed {i + 1}/{len(raw_docs)}...")

    print(f"   Transformed {len(transformed)} documents.")

    if args.dry_run:
        print("   [DRY-RUN] Skipping MongoDB ingest.")
        if transformed:
            print("   Sample:", json.dumps(transformed[0], indent=2, default=str))
        return

    print(f"3. Ingesting into MongoDB qfruit.{args.collection}...")
    n = ingest_into_mongodb(transformed, collection_name=args.collection)
    print(f"   ✅ Ingested {n} documents into qfruit.{args.collection}")

    # Pipeline (AI Search → GPT-4o → MongoDB) : écrit detections, last_analysis, stores → met à jour tous les écrans
    upsert_last_analysis_to_mongodb(transformed, n)
    upsert_stores_from_transformed(transformed)
    print("   ✅ last_analysis + stores mis à jour → BFF et tous les écrans (dashboard, alertes, performance, régional, stock, drill-down) utilisent la dernière info.")

    # Notify: checkpoint in MongoDB + optional Event Hub + optional Logic App so consumers know "latest data" is available
    run_id = None
    try:
        import uuid
        run_id = str(uuid.uuid4())
        write_ingestion_checkpoint(
            source="azure_search",
            collection_name=args.collection,
            doc_count=n,
            run_id=run_id,
        )
        send_ingestion_complete_to_event_hub(
            source="azure_search",
            collection_name=args.collection,
            doc_count=n,
            run_id=run_id,
        )
        notify_logic_app_ingestion_complete(
            source="azure_search",
            collection_name=args.collection,
            doc_count=n,
            run_id=run_id,
        )
    except Exception as e:
        print(f"   [notify] Warning: {e}")


if __name__ == "__main__":
    main()
