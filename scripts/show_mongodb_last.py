#!/usr/bin/env python3
"""
Affiche les dernières données en MongoDB (qfruit) pour vérification.
Usage depuis la racine du projet :
  python scripts/show_mongodb_last.py
  python scripts/show_mongodb_last.py --collection last_analysis
  python scripts/show_mongodb_last.py --detections 5

Nécessite .env avec MONGODB_URI (et optionnellement MONGODB_DB_NAME).
"""

from __future__ import annotations

import os
import sys
import json
from datetime import date, datetime

# Projet = répertoire parent de scripts/
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
if os.path.isfile(os.path.join(_ROOT, ".env")):
    try:
        from dotenv import load_dotenv
        load_dotenv(os.path.join(_ROOT, ".env"), override=True)
    except ImportError:
        pass

MONGODB_URI = os.getenv("MONGODB_URI", "").strip()
MONGODB_DB = os.getenv("MONGODB_DB_NAME", "qfruit")


def _serialize(obj):
    """Convertit récursivement tout en types JSON (datetime → str ISO, ObjectId → str)."""
    if obj is None:
        return None
    if isinstance(obj, datetime):
        return obj.isoformat() + "Z" if obj.tzinfo is None else obj.isoformat()
    if isinstance(obj, date):
        return obj.isoformat()
    try:
        from bson import ObjectId
        if isinstance(obj, ObjectId):
            return str(obj)
    except ImportError:
        pass
    if isinstance(obj, dict):
        return {str(k): _serialize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_serialize(x) for x in obj]
    if isinstance(obj, (bytes, bytearray)):
        return obj.decode("utf-8", errors="replace") if isinstance(obj, bytes) else str(obj)
    if isinstance(obj, (str, int, float, bool)):
        return obj
    return str(obj)


def _dump_json(doc: dict, indent: int = 2, max_len: int | None = None) -> str:
    safe = _serialize(doc)
    s = json.dumps(safe, ensure_ascii=False, indent=indent)
    if max_len and len(s) > max_len:
        return s[:max_len] + "\n… (tronqué)"
    return s


def main():
    if not MONGODB_URI:
        print("❌ MONGODB_URI manquant dans .env")
        sys.exit(1)
    try:
        from pymongo import MongoClient
    except ImportError:
        print("❌ Installez pymongo : pip install pymongo")
        sys.exit(1)

    args = sys.argv[1:]
    only_coll = None
    det_limit = 10
    if "--collection" in args:
        i = args.index("--collection")
        only_coll = args[i + 1] if i + 1 < len(args) else None
    if "--detections" in args:
        i = args.index("--detections")
        det_limit = int(args[i + 1]) if i + 1 < len(args) else 10

    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=10000)
    db = client[MONGODB_DB]
    print(f"=== Base: {MONGODB_DB} (URI: …{MONGODB_URI[-20:]}) ===\n")

    def dump(coll_name: str, doc=None, label: str = ""):
        if only_coll and coll_name != only_coll:
            return
        if doc is None:
            print(f"--- {coll_name} : aucun document ---\n")
            return
        doc = dict(doc)
        print(f"--- {label or coll_name} ---")
        print(_dump_json(doc))
        print()

    # 1) last_analysis (upload) — même source que GET /api/bff/last-analysis
    try:
        doc = db.last_analysis.find_one({"source": "upload"}, sort=[("updatedAt", -1)])
        dump("last_analysis", doc, "last_analysis (source=upload)")
        if doc is None:
            doc_any = db.last_analysis.find_one({}, sort=[("updatedAt", -1)])
            if doc_any:
                dump("last_analysis", doc_any, "last_analysis (dernier doc, toute source)")
    except Exception as e:
        print(f"last_analysis : erreur {e}\n")

    # 2) _sync_metadata — dernier checkpoint pipeline
    try:
        doc = db["_sync_metadata"].find_one(sort=[("lastRunAt", -1)])
        dump("_sync_metadata", doc, "_sync_metadata (dernier checkpoint ingestion)")
    except Exception as e:
        print(f"_sync_metadata : erreur {e}\n")

    # 3) Dernières détections (tri par updatedAt ou _id)
    if not only_coll or only_coll == "detections":
        try:
            cursor = db.detections.find({}).sort([("updatedAt", -1)]).limit(det_limit)
            docs = list(cursor)
            print(f"--- detections (derniers {len(docs)} docs) ---")
            for d in docs:
                d = dict(d)
                # _serialize gère _id (ObjectId) et tous les datetime imbriqués
                print(_dump_json(d, max_len=8000))
                print("---")
            if not docs:
                print("(vide)\n")
            else:
                print()
        except Exception as e:
            print(f"detections : erreur {e}\n")

    # 4) Compteurs rapides
    try:
        print("--- compteurs ---")
        for name in ["stores", "alerts", "kpis"]:
            try:
                n = db[name].count_documents({})
                print(f"  {name}: {n} document(s)")
            except Exception:
                pass
        print()
    except Exception:
        pass

    client.close()
    print("OK.")


if __name__ == "__main__":
    main()
