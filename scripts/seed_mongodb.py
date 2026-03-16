#!/usr/bin/env python3
"""
MongoDB Seed Data Script for QFruit
Fills collections with data in BFF contract shape (executive-bff-api.yaml).
Same structure: Contract ↔ MongoDB ↔ BFF ↔ Front ↔ Azure AI Search.
"""

import os
import sys
from datetime import datetime, timedelta
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import json
from bson import ObjectId
import random
import uuid

# Load environment variables (same .env as BFF)
from dotenv import load_dotenv
_config_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(_config_dir, ".env"))

MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB = os.getenv("MONGODB_DB_NAME", "qfruit")  # same DB as BFF

def get_mongo_client():
    """Get MongoDB connection"""
    try:
        client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        print("✅ Connected to MongoDB")
        return client
    except ConnectionFailure as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        sys.exit(1)

def seed_stores(db):
    """Create sample stores in BFF contract shape (StoreOverview + StoreStatusDetail)."""
    print("\n📍 Seeding stores collection (contract shape)...")
    
    # Contract-aligned: storeId, name, coordinates, status, qualityScore, manager, primaryIssue, detailPage
    stores = [
        {
            "storeId": "rabat-cv",
            "name": "Rabat - Centre Ville",
            "coordinates": {"lat": 34.02085, "lng": -6.8416},
            "status": "critical",
            "qualityScore": 62,
            "manager": {"name": "Ahmed Benani", "code": "#M2047"},
            "primaryIssue": "Banana section - Low stock (60% density)",
            "detailPage": "/store/rabat-cv",
            "regionId": "rabat-sale-kenitra",
            "storeStatusDetail": {
                "section": {"name": "Section Bananes", "icon": "🍌"},
                "metrics": [
                    {"label": "Densité Stock", "value": "60%", "icon": "inventory"},
                    {"label": "Tendance", "value": "En Baisse", "icon": "trending_down"}
                ],
                "description": "Le niveau de stock diminue continuellement depuis 4 heures sans réapprovisionnement programmé détecté.",
                "timeline": "Début: Il y a 4 heures • Dernière mise à jour: Il y a 12 minutes",
                "actionRequired": "Action de réapprovisionnement immédiate requise • Contacter le responsable de section"
            },
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow()
        },
        {
            "storeId": "casa-plage",
            "name": "Casa Blanca - Plage",
            "coordinates": {"lat": 33.5731, "lng": -7.5898},
            "status": "critical",
            "qualityScore": 58,
            "manager": {"name": "Fatima Zahra El Mansouri", "code": "#M3128"},
            "primaryIssue": "Strawberry section - High spoilage (18%)",
            "detailPage": "/store/casa-plage",
            "regionId": "casablanca-settat",
            "storeStatusDetail": {
                "section": {"name": "Section Fraises", "icon": "🍓"},
                "metrics": [
                    {"label": "Taux de Pourriture", "value": "18%", "icon": "pest_control"},
                    {"label": "Qualité", "value": "En Baisse", "icon": "trending_down"}
                ],
                "description": "La qualité des fraises se détériore depuis 2 jours. Taux de pourriture critique.",
                "timeline": "Début: Il y a 2 jours • Accélération dans les 8 dernières heures",
                "actionRequired": "Enquête qualité requise • Vérifier fournisseur AgriMaroc (#P891)"
            },
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow()
        },
        {
            "storeId": "tanger-med",
            "name": "Tanger - Médina",
            "coordinates": {"lat": 35.7595, "lng": -5.834},
            "status": "good",
            "qualityScore": 86,
            "manager": {"name": "Youssef Tazi", "code": "#M4215"},
            "primaryIssue": None,
            "detailPage": "/store/tanger-med",
            "regionId": "tanger-tetouan",
            "storeStatusDetail": None,
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow()
        },
        {
            "storeId": "marrakech-gueliz",
            "name": "Marrakech - Guéliz",
            "coordinates": {"lat": 31.6295, "lng": -8.0084},
            "status": "excellent",
            "qualityScore": 91,
            "manager": {"name": "Amina Ouahbi", "code": "#M6892"},
            "primaryIssue": None,
            "detailPage": "/store/marrakech-gueliz",
            "regionId": "marrakech-safi",
            "storeStatusDetail": None,
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow()
        },
        {
            "storeId": "fes-medina",
            "name": "Fès - Médina",
            "coordinates": {"lat": 34.0333, "lng": -5.0003},
            "status": "warning",
            "qualityScore": 74,
            "manager": {"name": "Mehdi Alaoui", "code": "#M5673"},
            "primaryIssue": "Delayed delivery affecting stock",
            "detailPage": "/store/fes-medina",
            "regionId": "fes-meknes",
            "storeStatusDetail": None,
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow()
        }
    ]
    
    db.stores.delete_many({})
    # Drop old snake_case unique index so BFF contract shape (storeId) works
    for idx_name in ["store_id_1", "region_id_1"]:
        try:
            db.stores.drop_index(idx_name)
        except Exception:
            pass
    result = db.stores.insert_many(stores)
    print(f"   ✅ Inserted {len(result.inserted_ids)} stores")
    db.stores.create_index("storeId", unique=True)
    db.stores.create_index("regionId")
    db.stores.create_index("status")
    print("   ✅ Indexes created")

def seed_detections(db):
    """Create sample detections"""
    print("\n🍎 Seeding detections collection...")
    
    fruit_types = ["fresh", "bruised", "rotten", "moldy"]
    stores = ["store-001", "store-002", "store-003"]
    regions = ["region-north", "region-center", "region-south"]
    
    detections = []
    base_date = datetime.utcnow()
    
    # Create 50 sample detections over last 7 days
    for i in range(50):
        days_back = random.randint(0, 7)
        hours_back = random.randint(0, 23)
        timestamp = base_date - timedelta(days=days_back, hours=hours_back)
        
        detection = {
            "detection_id": str(uuid.uuid4()),
            "store_id": random.choice(stores),
            "region_id": random.choice(regions),
            "fruit_type": random.choice(fruit_types),
            "quality_score": round(random.uniform(30, 95), 1),
            "ml_confidence": round(random.uniform(0.7, 0.99), 2),
            "spoilage_rate": round(random.uniform(0, 50), 1),
            "density_state": random.choice(["FULL", "MEDIUM", "LOW"]),
            "image_path": f"/images/detection_{i}.jpg",
            "video_id": f"video-{random.randint(1, 10)}",
            "timestamp": timestamp,
            "created_at": timestamp,
            "updated_at": timestamp
        }
        detections.append(detection)
    
    # Clear existing
    db.detections.delete_many({})
    
    # Insert
    result = db.detections.insert_many(detections)
    print(f"   ✅ Inserted {len(result.inserted_ids)} detections")
    
    # Create indexes
    db.detections.create_index([("store_id", 1), ("timestamp", -1)])
    db.detections.create_index([("timestamp", -1)])
    db.detections.create_index("fruit_type")
    db.detections.create_index("quality_score")
    print("   ✅ Indexes created")

def seed_alerts(db):
    """Create sample alerts in BFF contract shape (CriticalAlert)."""
    print("\n🚨 Seeding alerts collection (contract shape)...")
    
    store_infos = [
        ("rabat-cv", "Rabat - Centre Ville", "Rabat-Salé-Kénitra"),
        ("casa-plage", "Casa Blanca - Plage", "Casablanca-Settat"),
        ("tanger-med", "Tanger - Médina", "Tanger-Tétouan-Al Hoceïma"),
        ("marrakech-gueliz", "Marrakech - Guéliz", "Marrakech-Safi"),
        ("fes-medina", "Fès - Médina", "Fès-Meknès"),
    ]
    alert_types = ["stock_shortage", "quality_issue", "temperature", "equipment"]
    severities = ["critical", "high", "medium"]
    
    alerts = [
        {
            "alertId": "ALT-2026-001",
            "storeId": "rabat-cv",
            "storeName": "Rabat - Centre Ville",
            "region": "Rabat-Salé-Kénitra",
            "alertType": "stock_shortage",
            "severity": "critical",
            "section": "Bananes",
            "description": "Densité de stock critique détectée à 60%. Aucun réapprovisionnement programmé dans les 8 prochaines heures.",
            "financialImpact": {"amount": 45000, "currency": "MAD"},
            "detectedAt": (datetime.utcnow() - timedelta(hours=4)).isoformat() + "Z",
            "status": "active",
            "drillDownUrl": "/store/rabat-cv",
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow()
        },
        {
            "alertId": "ALT-2026-002",
            "storeId": "casa-plage",
            "storeName": "Casa Blanca - Plage",
            "region": "Casablanca-Settat",
            "alertType": "quality_issue",
            "severity": "critical",
            "section": "Fraises",
            "description": "Taux de pourriture élevé détecté à 18%. Température du réfrigérateur hors plage (7.2°C vs 1-4°C cible).",
            "financialImpact": {"amount": 23300, "currency": "MAD"},
            "detectedAt": (datetime.utcnow() - timedelta(days=2)).isoformat() + "Z",
            "status": "active",
            "drillDownUrl": "/quality/casa-plage",
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow()
        },
    ]
    for i in range(18):
        store_id, store_name, region = random.choice(store_infos)
        ts = datetime.utcnow() - timedelta(days=random.randint(0, 3))
        alerts.append({
            "alertId": f"ALT-2026-{i+3:03d}",
            "storeId": store_id,
            "storeName": store_name,
            "region": region,
            "alertType": random.choice(alert_types),
            "severity": random.choice(severities),
            "section": random.choice(["Bananes", "Fraises", "Pommes", "Agrumes"]),
            "description": f"Alert sample {i+3}: Quality or stock issue detected.",
            "financialImpact": {"amount": random.randint(5000, 50000), "currency": "MAD"},
            "detectedAt": ts.isoformat() + "Z",
            "status": random.choice(["active", "acknowledged", "resolved"]),
            "drillDownUrl": f"/store/{store_id}" if "store" in store_id else f"/quality/{store_id}",
            "createdAt": ts,
            "updatedAt": datetime.utcnow()
        })
    
    db.alerts.delete_many({})
    for idx_name in ["store_id_1"]:
        try:
            db.alerts.drop_index(idx_name)
        except Exception:
            pass
    result = db.alerts.insert_many(alerts)
    print(f"   ✅ Inserted {len(result.inserted_ids)} alerts")
    db.alerts.create_index([("storeId", 1), ("status", 1)])
    db.alerts.create_index([("severity", 1)])
    db.alerts.create_index("detectedAt")
    print("   ✅ Indexes created")

def seed_quality_history(db):
    """Create quality history (daily aggregations)"""
    print("\n📊 Seeding quality_history collection...")
    
    stores = ["store-001", "store-002", "store-003"]
    quality_history = []
    
    # Generate 30 days of history
    for store_id in stores:
        for day_offset in range(30):
            date = (datetime.utcnow() - timedelta(days=day_offset)).strftime("%Y-%m-%d")
            
            quality_record = {
                "store_id": store_id,
                "assessment_date": date,
                "fresh_percentage": round(random.uniform(60, 85), 1),
                "bruised_percentage": round(random.uniform(10, 25), 1),
                "rotten_percentage": round(random.uniform(3, 15), 1),
                "moldy_percentage": round(random.uniform(0, 5), 1),
                "overall_quality_score": round(random.uniform(70, 90), 1),
                "trend": random.choice(["improving", "stable", "declining"]),
                "timestamp": datetime.utcnow() - timedelta(days=day_offset),
                "created_at": datetime.utcnow() - timedelta(days=day_offset)
            }
            quality_history.append(quality_record)
    
    # Clear existing
    db.quality_history.delete_many({})
    
    # Insert
    result = db.quality_history.insert_many(quality_history)
    print(f"   ✅ Inserted {len(result.inserted_ids)} quality history records")
    
    # Create indexes
    db.quality_history.create_index([("store_id", 1), ("assessment_date", -1)])
    db.quality_history.create_index("assessment_date")
    print("   ✅ Indexes created")

def seed_kpis(db):
    """Create KPI summary records"""
    print("\n📈 Seeding kpis collection...")
    
    stores = ["store-001", "store-002", "store-003"]
    kpis = []
    
    for store_id in stores:
        kpi = {
            "store_id": store_id,
            "date": datetime.utcnow().strftime("%Y-%m-%d"),
            "total_detections": random.randint(50, 200),
            "average_quality_score": round(random.uniform(75, 90), 1),
            "critical_alerts": random.randint(0, 5),
            "quality_trend": random.choice(["improving", "stable", "declining"]),
            "inventory_level_pct": round(random.uniform(60, 95), 1),
            "last_updated": datetime.utcnow(),
            "created_at": datetime.utcnow()
        }
        kpis.append(kpi)
    
    # Clear existing
    db.kpis.delete_many({})
    
    # Insert
    result = db.kpis.insert_many(kpis)
    print(f"   ✅ Inserted {len(result.inserted_ids)} KPI records")
    
    # Create index
    db.kpis.create_index([("store_id", 1), ("date", -1)])
    print("   ✅ Indexes created")

def seed_video_metadata(db):
    """Create video metadata"""
    print("\n🎥 Seeding video_metadata collection...")
    
    stores = ["store-001", "store-002", "store-003"]
    video_metadata = []
    
    for i in range(15):
        video = {
            "video_id": f"video-{i+1}",
            "store_id": random.choice(stores),
            "filename": f"surveillance_{i+1}.mp4",
            "file_size_mb": round(random.uniform(100, 500), 1),
            "duration_seconds": random.randint(300, 3600),
            "frame_count": random.randint(7500, 90000),
            "resolution": random.choice(["1920x1080", "1280x720", "3840x2160"]),
            "fps": random.choice([24, 30, 60]),
            "upload_timestamp": datetime.utcnow() - timedelta(days=random.randint(0, 30)),
            "processing_status": random.choice(["completed", "in_progress", "pending"]),
            "detection_count": random.randint(10, 100),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        video_metadata.append(video)
    
    # Clear existing
    db.video_metadata.delete_many({})
    
    # Insert
    result = db.video_metadata.insert_many(video_metadata)
    print(f"   ✅ Inserted {len(result.inserted_ids)} video metadata records")
    
    # Create indexes
    db.video_metadata.create_index("video_id", unique=True)
    db.video_metadata.create_index("store_id")
    db.video_metadata.create_index("processing_status")
    print("   ✅ Indexes created")

def main():
    """Main seeding function"""
    print("=" * 60)
    print("🌱 MongoDB QFruit Seed Data Script")
    print("=" * 60)
    
    # Connect to MongoDB
    client = get_mongo_client()
    db = client[MONGODB_DB]
    
    print(f"\n📦 Using database: {MONGODB_DB}")
    
    try:
        # Seed all collections
        seed_stores(db)
        seed_detections(db)
        seed_alerts(db)
        seed_quality_history(db)
        seed_kpis(db)
        seed_video_metadata(db)
        
        print("\n" + "=" * 60)
        print("✅ ALL COLLECTIONS SEEDED SUCCESSFULLY!")
        print("=" * 60)
        
        # Show summary
        print("\n📊 Summary:")
        print(f"   stores: {db.stores.count_documents({})}")
        print(f"   detections: {db.detections.count_documents({})}")
        print(f"   alerts: {db.alerts.count_documents({})}")
        print(f"   quality_history: {db.quality_history.count_documents({})}")
        print(f"   kpis: {db.kpis.count_documents({})}")
        print(f"   video_metadata: {db.video_metadata.count_documents({})}")
        
    except Exception as e:
        print(f"\n❌ Error during seeding: {e}")
        sys.exit(1)
    finally:
        client.close()

if __name__ == "__main__":
    main()
