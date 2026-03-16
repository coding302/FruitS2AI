#!/usr/bin/env python3
"""
Reconstruit last_analysis dans MongoDB à partir des détections (qfruit.detections)
lorsque le POST /api/bff/last-analysis n'a jamais été appelé (ex. analyse lancée
depuis Streamlit sur Azure sans BFF joignable).

- Agrège par storeName / storeId (ex. Magasin Marrakech Médina).
- Compte les défauts (quality contient Moldy, Rotten, etc.).
- Génère alerts / recommendations si moisissure.
- Upsert dans last_analysis (source=upload) pour que le dashboard Executive
  et GET /api/bff/last-analysis aient des données.

Usage (racine du projet, .env avec MONGODB_URI) :
  python scripts/sync_last_analysis_from_detections.py
  python scripts/sync_last_analysis_from_detections.py --store-id STORE-003
"""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.isfile(os.path.join(_ROOT, ".env")):
    try:
        from dotenv import load_dotenv
        load_dotenv(os.path.join(_ROOT, ".env"), override=True)
    except ImportError:
        pass

MONGODB_URI = os.getenv("MONGODB_URI", "").strip()
MONGODB_DB = os.getenv("MONGODB_DB_NAME", "qfruit")

DEFECT_KEYWORDS = ("moldy", "rotten", "spoiled", "bruised", "damaged", "defect", "pourri", "moisi")


def _quality_is_defect(q: str) -> bool:
    if not q:
        return False
    s = str(q).lower()
    return any(k in s for k in DEFECT_KEYWORDS)


def main():
    if not MONGODB_URI:
        print("❌ MONGODB_URI manquant dans .env")
        sys.exit(1)
    try:
        from pymongo import MongoClient
    except ImportError:
        print("❌ pip install pymongo")
        sys.exit(1)

    store_filter = None
    if "--store-id" in sys.argv:
        i = sys.argv.index("--store-id")
        if i + 1 < len(sys.argv):
            store_filter = sys.argv[i + 1].strip()

    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=15000)
    db = client[MONGODB_DB]
    coll = db.detections

    query = {}
    if store_filter:
        query = {"$or": [{"storeId": store_filter}, {"store_id": store_filter}]}

    # Derniers docs par date (updatedAt ou uploadedAt)
    cursor = coll.find(query).sort([("updatedAt", -1)]).limit(500)
    docs = list(cursor)
    if not docs:
        print("Aucune détection trouvée. Lancez le pipeline ou l'upload avec indexation.")
        client.close()
        return

    # Grouper par magasin (storeName prioritaire)
    by_store = {}
    for d in docs:
        sid = d.get("storeId") or d.get("store_id") or ""
        sname = d.get("storeName") or d.get("store_name") or sid or "Inconnu"
        key = (sid, sname)
        if key not in by_store:
            by_store[key] = {"docs": [], "regionId": d.get("regionId") or d.get("region_id"), "region": d.get("region") or d.get("regionName")}
        by_store[key]["docs"].append(d)

    # Choisir le magasin le plus récent (plus de docs = dernier batch)
    best_key = max(by_store.keys(), key=lambda k: len(by_store[k]["docs"]))
    batch = by_store[best_key]["docs"]
    store_id, store_name = best_key

    total = len(batch)
    defects = 0
    moldy_alerts = []
    for d in batch:
        q = d.get("quality") or d.get("ml_prediction") or ""
        if _quality_is_defect(q):
            defects += 1
            fruit = d.get("fruitType") or d.get("fruit_type") or "Fruit"
            if "mold" in str(q).lower() or "moisi" in str(q).lower():
                moldy_alerts.append(f"{fruit} — {q}")

    # shelf_state heuristique: beaucoup de détections => rayon rempli
    if total >= 10:
        shelf_state = "FULL"
    elif total >= 3:
        shelf_state = "PARTIAL"
    elif total >= 1:
        shelf_state = "LOW"
    else:
        shelf_state = "EMPTY"

    alerts = list(dict.fromkeys(moldy_alerts))[:20]
    if not alerts and defects:
        alerts = [f"{defects} défaut(s) qualité détecté(s) sur {total} détection(s)."]
    if defects and not any("moisi" in a.lower() or "mold" in a.lower() for a in alerts):
        alerts.insert(0, f"Alerte qualité : {defects} occurrence(s) de défauts (Moldy/Rotten/etc.).")

    recommendations = []
    if defects:
        recommendations.append(f"Vérifier le rayon {store_name} : défauts détectés sur l'analyse agrégée.")
    if shelf_state in ("LOW", "EMPTY"):
        recommendations.append("Réapprovisionnement recommandé.")
    if not recommendations:
        recommendations.append("Surveillance normale ; données synchronisées depuis MongoDB detections.")

    manager_name = ""
    manager_code = ""
    try:
        store_doc = db.stores.find_one({"$or": [{"storeId": store_id}, {"store_id": store_id}, {"name": store_name}]})
        if store_doc:
            m = store_doc.get("manager") or {}
            if isinstance(m, dict):
                manager_name = m.get("name") or ""
                manager_code = m.get("code") or ""
    except Exception:
        pass

    payload = {
        "source": "upload",
        "store_id": store_id,
        "store_name": store_name,
        "region_id": by_store[best_key].get("regionId") or "",
        "manager_name": manager_name,
        "manager_code": manager_code,
        "total_detections": total,
        "defects_count": defects,
        "shelf_state": shelf_state,
        "alerts": alerts if alerts else ["Aucune alerte critique sur le dernier lot indexé."],
        "recommendations": recommendations,
        "has_video": False,
        "synced_from": "detections_aggregate",
        "updatedAt": datetime.now(timezone.utc),
    }
    db.last_analysis.update_one(
        {"source": "upload"},
        {"$set": payload},
        upsert=True,
    )
    print("✅ last_analysis mis à jour depuis detections :")
    print(f"   store: {store_name} ({store_id})")
    print(f"   total_detections={total}, defects_count={defects}, shelf_state={shelf_state}")
    print(f"   alerts: {len(alerts)}")
    client.close()


if __name__ == "__main__":
    main()
