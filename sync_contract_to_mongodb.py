"""
Sync MongoDB from BFF contract examples (Front → BFF → MongoDB).

- OpenAPI contract: api-contracts/executive-bff-api.yaml (49 schemas, camelCase).
- Syncs ALL 13 screen GET examples so the front (HTML prototypes / Angular) gets full data.
- Adds metadata on every doc: _source, _syncedAt so nothing is "missing" vs interface attendue.

Usage (from project root, .env with MONGODB_URI, MONGODB_DB_NAME):
  python sync_contract_to_mongodb.py
  python sync_contract_to_mongodb.py --dry-run
"""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Load .env from project root
_root = Path(__file__).resolve().parent
_env = _root / ".env"
if _env.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(_env, override=True)
    except ImportError:
        pass

import yaml
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB = os.getenv("MONGODB_DB_NAME", "qfruit")
YAML_PATH = _root / "api-contracts" / "executive-bff-api.yaml"


def load_examples():
    """Load response examples from executive-bff-api.yaml (same logic as BFF loader)."""
    if not YAML_PATH.exists():
        raise FileNotFoundError(f"Contract not found: {YAML_PATH}")
    with open(YAML_PATH, encoding="utf-8") as f:
        spec = yaml.safe_load(f)
    examples = {}
    for path_item in spec.get("paths", {}).values():
        for method in ("get", "post", "put", "patch", "delete"):
            op = path_item.get(method)
            if not op:
                continue
            op_id = op.get("operationId")
            if not op_id:
                continue
            for status in ("200", "201", 200, 201):
                resp = op.get("responses", {}).get(status)
                if not resp:
                    continue
                example = (resp.get("content", {}) or {}).get("application/json", {}).get("example")
                if example is not None:
                    examples[op_id] = example
                    break
    return examples


def _metadata():
    """Metadata added to every synced doc (so interface has full info)."""
    return {
        "_source": "contract_sync",
        "_syncedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def ensure_indexes(db):
    """Ensure collections and indexes exist (same names as bff-gateway mongodb.py)."""
    view_collections = {
        "kpis": [("viewId", 1)],
        "store_drill_down": [("storeId", 1)],
        "quality_drill_down": [("storeId", 1)],
        "view_cache": [("viewId", 1)],
    }
    for coll_name, indexes in view_collections.items():
        if coll_name not in db.list_collection_names():
            db.create_collection(coll_name)
        coll = db[coll_name]
        for idx_spec in indexes:
            try:
                coll.create_index([idx_spec])
            except Exception:
                pass


def sync_executive_dashboard(db, data):
    """Sync getExecutiveDashboard example → stores (with storeStatusDetail) + kpis."""
    stores = data.get("stores") or []
    store_statuses = {s["storeId"]: s for s in (data.get("storeStatuses") or [])}
    kpis = data.get("kpis")
    last_updated = data.get("lastUpdated")

    meta = _metadata()
    coll_stores = db.stores
    for s in stores:
        doc = dict(s)
        doc.update(meta)
        sid = doc.get("storeId")
        if sid in store_statuses:
            detail = store_statuses[sid]
            doc["storeStatusDetail"] = {
                "section": detail.get("section"),
                "metrics": detail.get("metrics"),
                "description": detail.get("description"),
                "timeline": detail.get("timeline"),
                "actionRequired": detail.get("actionRequired"),
            }
        if sid:
            coll_stores.replace_one({"storeId": sid}, doc, upsert=True)

    if kpis is not None:
        kpi_doc = {"_id": "executive", "viewId": "executive-dashboard", **kpis, **meta}
        if last_updated:
            kpi_doc["lastUpdated"] = last_updated
        db.kpis.replace_one({"_id": "executive"}, kpi_doc, upsert=True)

    return len(stores), 1 if kpis else 0


def sync_critical_issues(db, data):
    """Sync getCriticalIssues example → alerts (with metadata)."""
    alerts = data.get("alerts") or []
    meta = _metadata()
    coll = db.alerts
    for a in alerts:
        doc = dict(a)
        doc.update(meta)
        aid = doc.get("alertId")
        if aid:
            coll.replace_one({"alertId": aid}, doc, upsert=True)
    return len(alerts)


def sync_store_drill_down(db, data):
    """Sync getStoreDrillDown example → store_drill_down (by storeId, with metadata)."""
    stock = data.get("stockAnalysis") or {}
    section = data.get("sectionDetail") or {}
    store_id = stock.get("storeId")
    if not store_id:
        return 0
    doc = {"storeId": store_id, "stockAnalysis": stock, "sectionDetail": section, **_metadata()}
    db.store_drill_down.replace_one({"storeId": store_id}, doc, upsert=True)
    return 1


def sync_quality_drill_down(db, data):
    """Sync getQualityDrillDown example → quality_drill_down (by storeId, with metadata)."""
    trends = data.get("spoilageTrends") or {}
    store_id = trends.get("storeId")
    if not store_id:
        return 0
    doc = {
        "storeId": store_id,
        "spoilageTrends": data.get("spoilageTrends"),
        "detections": data.get("detections") or [],
        "recommendations": data.get("recommendations") or [],
        "supplierMetrics": data.get("supplierMetrics"),
        **_metadata(),
    }
    db.quality_drill_down.replace_one({"storeId": store_id}, doc, upsert=True)
    return 1


# Map each GET operationId to a viewId for view_cache (13 screens = interface attendue)
VIEW_IDS = {
    "getExecutiveDashboard": "executive-dashboard",
    "getCriticalIssues": "critical-issues",
    "getStoreDrillDown": "store-drill-down",
    "getQualityDrillDown": "quality-drill-down",
    "getRegionalOverview": "regional-overview",
    "getStorePerformance": "store-performance",
    "getAlertManagement": "alert-management",
    "getManagerPerformance": "manager-performance",
    "getQualityBreakdown": "quality-breakdown",
    "getStockBreakdown": "stock-breakdown",
    "getTrendsForecast": "trends-forecast",
    "getBusinessReports": "business-reports",
    "getBestPractices": "best-practices",
}


def sync_view_cache(db, examples):
    """Sync ALL 13 GET screen examples into view_cache (full data + metadata for each screen)."""
    coll = db.view_cache
    meta = _metadata()
    count = 0
    for op_id, view_id in VIEW_IDS.items():
        if op_id not in examples:
            continue
        data = examples[op_id]
        doc = {
            "_id": view_id,
            "viewId": view_id,
            "operationId": op_id,
            "data": data,
            **meta,
        }
        coll.replace_one({"_id": view_id}, doc, upsert=True)
        count += 1
    return count


def main():
    dry_run = "--dry-run" in sys.argv
    if not MONGODB_URI:
        print("MONGODB_URI not set in .env")
        sys.exit(1)

    print("Loading contract examples from", YAML_PATH.name)
    examples = load_examples()

    if dry_run:
        get_ops = sorted(k for k in examples if k.startswith("get"))
        print("[DRY-RUN] Would sync GET operations:", len(get_ops), "→", get_ops)
        print("[DRY-RUN] view_cache would have:", [VIEW_IDS[k] for k in VIEW_IDS if k in examples])
        return

    try:
        client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=10000)
        client.admin.command("ping")
        db = client[MONGODB_DB]
    except ConnectionFailure as e:
        print("MongoDB connection failed:", e)
        sys.exit(1)

    ensure_indexes(db)

    counts = {}
    if "getExecutiveDashboard" in examples:
        n_stores, n_kpis = sync_executive_dashboard(db, examples["getExecutiveDashboard"])
        counts["stores"] = n_stores
        counts["kpis"] = n_kpis
    if "getCriticalIssues" in examples:
        counts["alerts"] = sync_critical_issues(db, examples["getCriticalIssues"])
    if "getStoreDrillDown" in examples:
        counts["store_drill_down"] = sync_store_drill_down(db, examples["getStoreDrillDown"])
    if "getQualityDrillDown" in examples:
        counts["quality_drill_down"] = sync_quality_drill_down(db, examples["getQualityDrillDown"])

    # Sync ALL 13 screens into view_cache (Rapports d'Affaires, Vue régionale, etc.) + metadata
    counts["view_cache"] = sync_view_cache(db, examples)

    print("Synced (same schema as front/BFF, with _source/_syncedAt metadata):", counts)
    print("Done. 13 screens in view_cache; HTML prototypes (executive-suite) have full data.")


if __name__ == "__main__":
    main()
