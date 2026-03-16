#!/usr/bin/env python3
"""
Seed / update MongoDB qfruit.stores with lat/lng coordinates.
Run from project root:
    python seed_stores_geo.py
"""
import os
import sys
from datetime import datetime
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
MONGODB_URI = os.getenv("MONGODB_URI", "").strip()
MONGODB_DB  = os.getenv("MONGODB_DB_NAME", "qfruit")

STORES = [
    {"storeId": "STORE-001", "name": "Magasin Rabat Centre",    "regionId": "REG-001", "region": "Rabat",      "lat": 34.0134, "lng": -6.8326, "address": "Avenue Mohammed V, Rabat"},
    {"storeId": "STORE-002", "name": "Magasin Casa Plage",       "regionId": "REG-002", "region": "Casablanca", "lat": 33.5731, "lng": -7.5898, "address": "Boulevard de la Corniche, Casablanca"},
    {"storeId": "STORE-003", "name": "Magasin Marrakech Médina", "regionId": "REG-003", "region": "Marrakech",  "lat": 31.6295, "lng": -7.9811, "address": "Place Djemaa el-Fna, Marrakech"},
    {"storeId": "STORE-004", "name": "Magasin Fès Ville",        "regionId": "REG-004", "region": "Fès",        "lat": 34.0181, "lng": -5.0078, "address": "Boulevard Hassan II, Fès"},
    {"storeId": "STORE-005", "name": "Magasin Tanger Centre",    "regionId": "REG-005", "region": "Tanger",     "lat": 35.7595, "lng": -5.8340, "address": "Avenue Mohamed VI, Tanger"},
    {"storeId": "STORE-006", "name": "Magasin Agadir Souss",     "regionId": "REG-003", "region": "Agadir",     "lat": 30.4278, "lng": -9.5981, "address": "Avenue Hassan II, Agadir"},
    {"storeId": "STORE-007", "name": "Magasin Meknès Centre",    "regionId": "REG-004", "region": "Meknès",     "lat": 33.8935, "lng": -5.5547, "address": "Avenue des Forces Armées Royales, Meknès"},
]

REGIONS = [
    {"regionId": "REG-001", "name": "Rabat",      "lat": 34.0209, "lng": -6.8416},
    {"regionId": "REG-002", "name": "Casablanca", "lat": 33.5731, "lng": -7.5898},
    {"regionId": "REG-003", "name": "Marrakech",  "lat": 31.6295, "lng": -7.9811},
    {"regionId": "REG-004", "name": "Fès",        "lat": 34.0181, "lng": -5.0078},
    {"regionId": "REG-005", "name": "Tanger",     "lat": 35.7595, "lng": -5.8340},
]

SUPPLIERS = [
    {"supplierId": "SUP-01", "name": "Fournisseur Agrumes"},
    {"supplierId": "SUP-02", "name": "Fournisseur Tropicaux"},
    {"supplierId": "SUP-03", "name": "FreshFruit Inc"},
    {"supplierId": "SUP-04", "name": "AgroPro"},
]


def main():
    if not MONGODB_URI:
        print("❌ MONGODB_URI not set in .env")
        sys.exit(1)
    try:
        from pymongo import MongoClient
    except ImportError:
        print("❌ pymongo not installed. Run: pip install pymongo")
        sys.exit(1)

    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=10000)
    db = client[MONGODB_DB]

    for s in STORES:
        db.stores.update_one(
            {"storeId": s["storeId"]},
            {"$set": {**s, "_source": "seed", "updatedAt": datetime.utcnow()}},
            upsert=True,
        )
    print(f"✅ {len(STORES)} stores upserted into qfruit.stores")

    for r in REGIONS:
        db.regions.update_one(
            {"regionId": r["regionId"]},
            {"$set": {**r, "_source": "seed", "updatedAt": datetime.utcnow()}},
            upsert=True,
        )
    print(f"✅ {len(REGIONS)} regions upserted into qfruit.regions")

    for s in SUPPLIERS:
        db.suppliers.update_one(
            {"supplierId": s["supplierId"]},
            {"$set": {**s, "_source": "seed", "updatedAt": datetime.utcnow()}},
            upsert=True,
        )
    print(f"✅ {len(SUPPLIERS)} suppliers upserted into qfruit.suppliers")
    client.close()
    print("\n🗺️  All stores now have lat/lng — run the pipeline or dashboard to see them on the map.")


if __name__ == "__main__":
    main()
