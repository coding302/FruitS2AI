# ============================================================
# MongoDB Service - Transactional Data Persistence
# Stores all frontend/backend interactions, CRUD operations.
# Schema source: api-contracts/executive-bff-api.yaml (OpenAPI).
# See OPENAPI_CONTRACT_SCHEMAS.md for schema ↔ collection mapping.
# ============================================================

import os
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from pymongo.mongo_client import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure
from contextlib import asynccontextmanager
import asyncio

# ============================================================
# MongoDB Connection Manager
# ============================================================

class MongoDBConnection:
    """Singleton MongoDB connection manager."""
    _instance = None
    _client = None
    _db = None
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = MongoDBConnection()
        return cls._instance
    
    def __init__(self):
        uri = os.getenv("MONGODB_URI", "")
        db_name = os.getenv("MONGODB_DB_NAME", "qfruit")
        timeout = int(os.getenv("MONGODB_TIMEOUT", "30000"))
        
        if not uri:
            self._client = None
            self._db = None
            print("[WARN] MONGODB_URI not set in .env - reference data will use fallbacks; configure MONGODB_URI for full data from MongoDB.")
            return
        try:
            self._client = MongoClient(uri, serverSelectionTimeoutMS=timeout)
            self._client.admin.command('ping')
            self._db = self._client[db_name]
            print(f"[OK] Connected to MongoDB database '{db_name}'")
        except ConnectionFailure as e:
            raise ConnectionFailure(f"Failed to connect to MongoDB: {e}")
    
    @property
    def db(self):
        return self._db
    
    def close(self):
        if self._client:
            self._client.close()
            print("[OK] MongoDB connection closed")


# ============================================================
# MongoDB Collections - OpenAPI contract-aligned (executive-bff-api.yaml)
# Field names = contract schemas: StoreOverview, CriticalAlert, ExecutiveKPIs, etc.
# ============================================================

class MongoDBCollections:
    """Initialize MongoDB collections. Schemas from executive-bff-api.yaml (see OPENAPI_CONTRACT_SCHEMAS.md)."""
    
    COLLECTIONS = {
        # Detections (pipeline + BFF)
        "detections": {
            "indexes": [
                ("store_id", 1),
                ("storeId", 1),
                ("timestamp", -1),
                ("fruit_type", 1),
                ("quality_score", 1),
            ]
        },
        "quality_assessments": {
            "indexes": [
                ("store_id", 1),
                ("storeId", 1),
                ("timestamp", -1),
                ("quality_score", 1),
                ("spoilage_rate", 1),
            ]
        },
        # Alerts: schema CriticalAlert (alertId, storeId, detectedAt, status)
        "alerts": {
            "indexes": [
                ("storeId", 1),
                ("store_id", 1),
                ("severity", 1),
                ("detectedAt", -1),
                ("status", 1),
            ]
        },
        # Stores: schema StoreOverview (+ optional StoreStatusDetail as storeStatusDetail)
        "stores": {
            "indexes": [
                ("storeId", 1),
                ("store_id", 1),
                ("regionId", 1),
                ("region_id", 1),
                ("status", 1),
            ]
        },
        # Regions
        "regions": {
            "indexes": [
                ("region_id", 1),
            ]
        },
        # Managers
        "managers": {
            "indexes": [
                ("manager_id", 1),
                ("store_id", 1),
            ]
        },
        # Suppliers
        "suppliers": {
            "indexes": [
                ("supplier_id", 1),
                ("name", 1),
            ]
        },
        # Video metadata
        "videos": {
            "indexes": [
                ("video_id", 1),
                ("store_id", 1),
                ("timestamp", -1),
            ]
        },
        # Recommendations
        "recommendations": {
            "indexes": [
                ("store_id", 1),
                ("timestamp", -1),
                ("priority", 1),
            ]
        },
        # Audit logs
        "audit_logs": {
            "indexes": [
                ("timestamp", -1),
                ("user_id", 1),
                ("action", 1),
            ]
        },
        # ─── View caches: schemas ExecutiveKPIs, StockAnalysis+SectionDetail, SpoilageTrends+QualityDetection+...
        # See OPENAPI_CONTRACT_SCHEMAS.md. Filled by sync_contract_to_mongodb.py from executive-bff-api.yaml
        "kpis": {
            "indexes": [
                ("viewId", 1),
            ]
        },
        "store_drill_down": {
            "indexes": [
                ("storeId", 1),
            ]
        },
        "quality_drill_down": {
            "indexes": [
                ("storeId", 1),
            ]
        },
        "view_cache": {
            "indexes": [
                ("viewId", 1),
                ("operationId", 1),
            ]
        },
        # System: ingestion checkpoints (Azure AI Search → MongoDB pipeline)
        "_sync_metadata": {
            "indexes": [
                ("source", 1),
                ("lastRunAt", -1),
                ("runId", 1),
            ]
        },
        # System: applied DDL version (sync_ddl_from_bff_contract.py)
        "_ddl_metadata": {
            "indexes": [
                ("key", 1),
            ]
        },
        # Dernier résultat d'analyse (upload vidéo) — lié à MongoDB, même structure BFF
        "last_analysis": {
            "indexes": [
                ("updatedAt", -1),
                ("store_id", 1),
            ]
        },
    }
    
    @staticmethod
    def initialize(db):
        """Create collections and indexes. Skip index if same name exists (e.g. unique vs non-unique)."""
        if db is None:
            return
        from pymongo.errors import OperationFailure
        for collection_name, config in MongoDBCollections.COLLECTIONS.items():
            try:
                # Create collection if not exists
                if collection_name not in db.list_collection_names():
                    db.create_collection(collection_name)
                    print(f"  Created collection '{collection_name}'")
                
                # Create indexes (ignore if index already exists with different options, e.g. unique)
                collection = db[collection_name]
                for fields, direction in config["indexes"]:
                    try:
                        collection.create_index([(fields, direction)])
                    except OperationFailure as e:
                        if e.code == 86 or "IndexKeySpecsConflict" in str(e) or "same name" in str(e).lower():
                            pass  # index already exists, skip
                        else:
                            raise
            except Exception as e:
                print(f"  Warning initializing collection '{collection_name}': {e}")


# ============================================================
# MongoDB Service - CRUD Operations
# ============================================================

class MongoDBService:
    """Handle all MongoDB CRUD operations for persistent data."""
    
    def __init__(self):
        self.mongo = MongoDBConnection.get_instance()
        self.db = self.mongo.db
        # Initialize collections on first use
        if not hasattr(self, '_initialized'):
            MongoDBCollections.initialize(self.db)
            MongoDBService._initialized = True
    
    # ============================================================
    # DETECTION OPERATIONS (Video Upload Results)
    # ============================================================
    
    async def save_detection(self, detection: Dict[str, Any]) -> str:
        """Save detection from video upload to MongoDB."""
        try:
            detection["created_at"] = datetime.utcnow()
            detection["updated_at"] = datetime.utcnow()
            result = self.db.detections.insert_one(detection)
            return str(result.inserted_id)
        except Exception as e:
            raise Exception(f"Error saving detection: {e}")
    
    async def get_detection(self, detection_id: str) -> Optional[Dict]:
        """Get detection by ID."""
        try:
            from bson.objectid import ObjectId
            detection = self.db.detections.find_one({"_id": ObjectId(detection_id)})
            if detection:
                detection["_id"] = str(detection["_id"])
            return detection
        except Exception as e:
            raise Exception(f"Error retrieving detection: {e}")
    
    async def list_detections_by_store(self, store_id: str, limit: int = 50) -> List[Dict]:
        """List all detections for a store."""
        try:
            detections = list(
                self.db.detections.find(
                    {"store_id": store_id}
                ).sort("timestamp", -1).limit(limit)
            )
            for d in detections:
                d["_id"] = str(d["_id"])
            return detections
        except Exception as e:
            raise Exception(f"Error listing detections: {e}")
    
    # ============================================================
    # QUALITY ASSESSMENT OPERATIONS
    # ============================================================
    
    async def save_quality_assessment(self, assessment: Dict[str, Any]) -> str:
        """Save quality assessment results."""
        try:
            assessment["created_at"] = datetime.utcnow()
            assessment["updated_at"] = datetime.utcnow()
            result = self.db.quality_assessments.insert_one(assessment)
            return str(result.inserted_id)
        except Exception as e:
            raise Exception(f"Error saving quality assessment: {e}")
    
    async def get_quality_trend(self, store_id: str, days: int = 30) -> List[Dict]:
        """Get quality trend for store over last N days."""
        try:
            from datetime import timedelta
            start_date = datetime.utcnow() - timedelta(days=days)
            trends = list(
                self.db.quality_assessments.find({
                    "store_id": store_id,
                    "timestamp": {"$gte": start_date}
                }).sort("timestamp", 1)
            )
            for t in trends:
                t["_id"] = str(t["_id"])
            return trends
        except Exception as e:
            raise Exception(f"Error retrieving quality trend: {e}")
    
    # ============================================================
    # ALERT OPERATIONS
    # ============================================================
    
    async def create_alert(self, alert: Dict[str, Any]) -> str:
        """Create a new alert. Normalizes to BFF contract shape (alertId, storeId, detectedAt)."""
        try:
            ts = alert.get("timestamp") or datetime.utcnow()
            detected_at = alert.get("detectedAt")
            if not detected_at and hasattr(ts, "isoformat"):
                detected_at = ts.isoformat() + "Z"
            elif not detected_at:
                detected_at = datetime.utcnow().isoformat() + "Z"
            doc = {
                "alertId": alert.get("alertId") or alert.get("alert_id", ""),
                "storeId": alert.get("storeId") or alert.get("store_id", ""),
                "storeName": alert.get("storeName", ""),
                "region": alert.get("region", ""),
                "alertType": alert.get("alertType") or alert.get("alert_type", ""),
                "severity": alert.get("severity", "medium"),
                "section": alert.get("section", ""),
                "description": alert.get("description") or alert.get("message", ""),
                "financialImpact": alert.get("financialImpact") or {"amount": 0, "currency": "MAD"},
                "detectedAt": detected_at,
                "status": alert.get("status", "active"),
                "drillDownUrl": alert.get("drillDownUrl", ""),
                "createdAt": datetime.utcnow(),
                "updatedAt": datetime.utcnow(),
            }
            result = self.db.alerts.insert_one(doc)
            return str(result.inserted_id)
        except Exception as e:
            raise Exception(f"Error creating alert: {e}")
    
    async def get_alerts(self, store_id: str, status: Optional[str] = None) -> List[Dict]:
        """Get alerts for a store. Queries by storeId (BFF contract)."""
        try:
            query = {"$or": [{"storeId": store_id}, {"store_id": store_id}]}
            if status:
                query["status"] = status
            alerts = list(
                self.db.alerts.find(query).sort("detectedAt", -1)
            )
            for a in alerts:
                a["_id"] = str(a["_id"])
            return alerts
        except Exception as e:
            raise Exception(f"Error retrieving alerts: {e}")
    
    async def update_alert_status(self, alert_id: str, status: str) -> bool:
        """Update alert status. Queries by alertId (BFF contract)."""
        try:
            from bson.objectid import ObjectId
            updated = datetime.utcnow()
            result = self.db.alerts.update_one(
                {"alertId": alert_id},
                {"$set": {"status": status, "updatedAt": updated}}
            )
            if result.matched_count == 0:
                result = self.db.alerts.update_one(
                    {"_id": ObjectId(alert_id)},
                    {"$set": {"status": status, "updatedAt": updated}}
            )
            return result.modified_count > 0
        except Exception as e:
            raise Exception(f"Error updating alert: {e}")
    
    # ============================================================
    # STORE OPERATIONS
    # ============================================================
    
    async def save_store(self, store: Dict[str, Any]) -> str:
        """Save or update store. Normalizes to BFF contract shape (storeId, regionId, qualityScore, etc.)."""
        try:
            store_id = store.get("storeId") or store.get("store_id")
            if not store_id:
                raise ValueError("store must have storeId or store_id")
            doc = {**store, "storeId": store_id, "regionId": store.get("regionId") or store.get("region_id"), "updatedAt": datetime.utcnow()}
            for k in list(doc.keys()):
                if k in ("store_id", "region_id", "updated_at", "created_at") and k not in ("updatedAt", "createdAt"):
                    del doc[k]
            result = self.db.stores.update_one(
                {"$or": [{"storeId": store_id}, {"store_id": store_id}]},
                {"$set": doc},
                upsert=True
            )
            return store_id
        except Exception as e:
            raise Exception(f"Error saving store: {e}")
    
    async def get_store(self, store_id: str) -> Optional[Dict]:
        """Get store by ID or slug. Queries by storeId, store_id, or slug (e.g. rabat-cv, marrakech-gueliz)."""
        try:
            store = self.db.stores.find_one({
                "$or": [
                    {"storeId": store_id},
                    {"store_id": store_id},
                    {"slug": store_id},
                ]
            })
            if store:
                store["_id"] = str(store["_id"])
            return store
        except Exception as e:
            raise Exception(f"Error retrieving store: {e}")
    
    async def list_stores_by_region(self, region_id: str) -> List[Dict]:
        """List all stores in a region. Queries by regionId (BFF contract)."""
        try:
            stores = list(self.db.stores.find({"$or": [{"regionId": region_id}, {"region_id": region_id}]}))
            for s in stores:
                s["_id"] = str(s["_id"])
            return stores
        except Exception as e:
            raise Exception(f"Error listing stores: {e}")
    
    async def list_all_stores(self) -> List[Dict]:
        """List all stores in BFF contract shape (storeId, coordinates, qualityScore, manager, etc.). Données provenant de MongoDB."""
        if self.db is None:
            return []
        try:
            stores = list(self.db.stores.find({}))
            # Filtrer certains stores purement techniques / seeds si nécessaire
            stores = [s for s in stores if s.get("storeId") not in ("STORE-002", "STORE-003")]
            for s in stores:
                s["_id"] = str(s["_id"])
            return stores
        except Exception as e:
            raise Exception(f"Error listing stores: {e}")

    async def get_executive_dashboard_from_mongodb(self) -> Optional[Dict[str, Any]]:
        """
        Build executive dashboard payload (Résumé Statut Magasins) from MongoDB:
        stores (StoreOverview) + storeStatuses (StoreStatusDetail from storeStatusDetail).
        Returns None if no stores in DB (caller should fallback to example).
        """
        if self.db is None:
            return None
        try:
            stores = list(self.db.stores.find({}).sort("storeId", 1))
            if not stores:
                return None
            for s in stores:
                s["_id"] = str(s["_id"])
            # Build storeStatuses for dashboard cards (Résumé Statut Magasins)
            store_statuses = []
            for s in stores:
                detail = s.get("storeStatusDetail") or {}
                manager = s.get("manager")
                if isinstance(manager, dict):
                    pass
                else:
                    manager = {"name": str(manager or ""), "code": ""}
                display_name = s.get("storeName") or s.get("name") or s.get("storeId") or ""
                section_val = detail.get("section")
                if isinstance(section_val, dict) and section_val.get("name"):
                    section_val = section_val.get("name")
                if isinstance(section_val, str):
                    section_val = section_val.replace("Section ", "").replace("SECTION ", "").strip()
                card = {
                    "storeId": s.get("storeId"),
                    "storeName": display_name,
                    "name": display_name,
                    "slug": s.get("slug") or (str(s.get("storeId") or "").lower().replace(" ", "-")),
                    "regionId": s.get("regionId") or s.get("region_id"),
                    "status": s.get("status", "attention"),
                    "manager": manager,
                    "section": section_val,
                    "metrics": detail.get("metrics") or [],
                    "description": detail.get("description"),
                    "timeline": detail.get("timeline"),
                    "actionRequired": detail.get("actionRequired"),
                }
                store_statuses.append(card)
            # KPIs from kpis collection (synced by sync_contract_to_mongodb / seed)
            kpis = None
            kpi_doc = self.db.kpis.find_one({"_id": "executive"})
            if kpi_doc:
                kpis = {k: v for k, v in kpi_doc.items() if k not in ("_id", "_source", "_syncedAt", "viewId")}
                if "lastUpdated" in kpi_doc:
                    kpis["lastUpdated"] = kpi_doc["lastUpdated"]
            if not kpis:
                kpis = {
                    "overallQuality": {"value": 0, "trend": "neutral"},
                    "stockAvailability": {"value": 0, "trend": "neutral"},
                    "criticalStores": {"count": sum(1 for st in store_statuses if st.get("status") == "critical")},
                    "spoilageRate": {"value": 0, "trend": "neutral"},
                }
            return {
                "stores": stores,
                "kpis": kpis,
                "storeStatuses": store_statuses,
                "lastUpdated": datetime.utcnow().isoformat() + "Z",
            }
        except Exception as e:
            raise Exception(f"Error getting executive dashboard from MongoDB: {e}")

    # ============================================================
    # REGION OPERATIONS
    # ============================================================
    
    async def save_region(self, region: Dict[str, Any]) -> str:
        """Save region."""
        try:
            region["updated_at"] = datetime.utcnow()
            result = self.db.regions.update_one(
                {"region_id": region["region_id"]},
                {"$set": region},
                upsert=True
            )
            return region["region_id"]
        except Exception as e:
            raise Exception(f"Error saving region: {e}")
    
    async def get_region(self, region_id: str) -> Optional[Dict]:
        """Get region by ID."""
        try:
            region = self.db.regions.find_one({"region_id": region_id})
            if region:
                region["_id"] = str(region["_id"])
            return region
        except Exception as e:
            raise Exception(f"Error retrieving region: {e}")

    async def list_all_regions(self) -> List[Dict]:
        """List all regions for dropdowns.

        Best practice: si la collection `regions` est vide, dériver la liste des régions
        à partir des magasins existants (stores.regionId/region_id + regionName).
        """
        if self.db is None:
            return []
        try:
            regions = list(self.db.regions.find({}).sort("name", 1))
            for r in regions:
                r["_id"] = str(r["_id"])
            if regions:
                return regions

            # Fallback dynamique : extraire les régions uniques depuis la collection stores
            stores = list(self.db.stores.find({}, {"regionId": 1, "region_id": 1, "regionName": 1, "region_name": 1}))
            seen = set()
            dyn_regions: List[Dict[str, Any]] = []
            for s in stores:
                rid = s.get("regionId") or s.get("region_id")
                if not rid:
                    continue
                name = s.get("regionName") or s.get("region_name") or rid
                if rid in seen:
                    continue
                seen.add(rid)
                dyn_regions.append({"region_id": rid, "name": name})
            return dyn_regions
        except Exception as e:
            raise Exception(f"Error listing regions: {e}")

    async def list_all_suppliers(self) -> List[Dict]:
        """List all suppliers for dropdowns.

        Best practice: si la collection `suppliers` est vide, dériver la liste
        à partir des détections (detections.supplier_id / supplierName) ou des magasins.
        """
        if self.db is None:
            return []
        try:
            suppliers = list(self.db.suppliers.find({}).sort("name", 1))
            for s in suppliers:
                s["_id"] = str(s["_id"])
            if suppliers:
                return suppliers

            # Fallback dynamique 1 : depuis detections
            dyn_suppliers: List[Dict[str, Any]] = []
            seen = set()
            cursor = self.db.detections.find({}, {"supplier_id": 1, "supplierId": 1, "supplier_name": 1, "supplierName": 1})
            for d in cursor:
                sid = d.get("supplierId") or d.get("supplier_id")
                if not sid:
                    continue
                name = d.get("supplierName") or d.get("supplier_name") or sid
                if sid in seen:
                    continue
                seen.add(sid)
                dyn_suppliers.append({"supplier_id": sid, "name": name})

            # Fallback dynamique 2 : si aucune détection n'a de supplier, regarder stores
            if not dyn_suppliers:
                stores = list(self.db.stores.find({}, {"supplier_id": 1, "supplierId": 1, "supplier_name": 1, "supplierName": 1}))
                for s in stores:
                    sid = s.get("supplierId") or s.get("supplier_id")
                    if not sid or sid in seen:
                        continue
                    name = s.get("supplierName") or s.get("supplier_name") or sid
                    seen.add(sid)
                    dyn_suppliers.append({"supplier_id": sid, "name": name})

            return dyn_suppliers
        except Exception as e:
            raise Exception(f"Error listing suppliers: {e}")

    # ============================================================
    # RECOMMENDATION OPERATIONS
    # ============================================================
    
    async def save_recommendation(self, recommendation: Dict[str, Any]) -> str:
        """Save AI-generated recommendation."""
        try:
            recommendation["created_at"] = datetime.utcnow()
            recommendation["status"] = "pending"  # pending, implemented, archived
            result = self.db.recommendations.insert_one(recommendation)
            return str(result.inserted_id)
        except Exception as e:
            raise Exception(f"Error saving recommendation: {e}")
    
    async def get_recommendations(self, store_id: str, status: Optional[str] = None) -> List[Dict]:
        """Get recommendations for a store."""
        try:
            query = {"store_id": store_id}
            if status:
                query["status"] = status
            recs = list(
                self.db.recommendations.find(query).sort("timestamp", -1)
            )
            for r in recs:
                r["_id"] = str(r["_id"])
            return recs
        except Exception as e:
            raise Exception(f"Error retrieving recommendations: {e}")
    
    # ============================================================
    # AUDIT LOG OPERATIONS
    # ============================================================
    
    async def log_action(self, user_id: str, action: str, entity_type: str, 
                        entity_id: str, details: Dict[str, Any]) -> str:
        """Log user action for audit trail."""
        try:
            log_entry = {
                "user_id": user_id,
                "action": action,  # create, update, delete, view, etc.
                "entity_type": entity_type,  # detection, alert, store, etc.
                "entity_id": entity_id,
                "details": details,
                "timestamp": datetime.utcnow(),
                "ip_address": details.get("ip_address"),
            }
            result = self.db.audit_logs.insert_one(log_entry)
            return str(result.inserted_id)
        except Exception as e:
            raise Exception(f"Error logging action: {e}")
    
    # ============================================================
    # BATCH OPERATIONS
    # ============================================================
    
    async def bulk_insert(self, collection_name: str, documents: List[Dict]) -> int:
        """Bulk insert multiple documents."""
        try:
            for doc in documents:
                doc["created_at"] = datetime.utcnow()
            result = self.db[collection_name].insert_many(documents)
            return len(result.inserted_ids)
        except Exception as e:
            raise Exception(f"Error bulk inserting to {collection_name}: {e}")
    
    async def get_collection_stats(self, collection_name: str) -> Dict[str, Any]:
        """Get statistics for a collection."""
        try:
            collection = self.db[collection_name]
            return {
                "count": collection.count_documents({}),
                "indexes": collection.list_indexes(),
            }
        except Exception as e:
            raise Exception(f"Error retrieving collection stats: {e}")
    
    # ============================================================
    # SYNC METADATA (Azure AI Search → MongoDB ingestion notifications)
    # ============================================================
    
    async def get_last_ingestion(self, source: Optional[str] = "azure_search") -> Optional[Dict[str, Any]]:
        """Get the latest ingestion checkpoint (when last data was pushed from Azure AI Search to MongoDB).
        Returns doc with lastRunAt, docCount, collection, runId, or None if no checkpoint."""
        try:
            coll = self.db["_sync_metadata"]
            if not coll:
                return None
            query = {"source": source} if source else {}
            doc = coll.find_one(query, sort=[("lastRunAt", -1)])
            if not doc:
                return None
            doc["_id"] = str(doc["_id"])
            if "lastRunAt" in doc and hasattr(doc["lastRunAt"], "isoformat"):
                doc["lastRunAt"] = doc["lastRunAt"].isoformat() + "Z"
            return doc
        except Exception as e:
            raise Exception(f"Error retrieving last ingestion: {e}")
    
    async def get_latest_detections(self, limit: int = 20, since: Optional[datetime] = None) -> List[Dict]:
        """Fetch the most recent detections (e.g. after last ingestion). Use since=lastRunAt to get only new data."""
        try:
            query = {}
            if since is not None:
                query["updatedAt"] = {"$gte": since}
            cursor = self.db.detections.find(query).sort("updatedAt", -1).limit(limit)
            items = list(cursor)
            for d in items:
                d["_id"] = str(d["_id"])
            return items
        except Exception as e:
            raise Exception(f"Error listing latest detections: {e}")

    # ============================================================
    # LAST ANALYSIS (résultat dernier upload — tout lié MongoDB)
    # ============================================================

    async def save_last_analysis(self, payload: Dict[str, Any]) -> None:
        """Enregistre le dernier résultat d'analyse (upload vidéo) dans MongoDB."""
        if self.db is None:
            return
        try:
            payload["updatedAt"] = datetime.utcnow()
            payload["source"] = payload.get("source", "upload")
            self.db.last_analysis.update_one(
                {"source": payload["source"]},
                {"$set": payload},
                upsert=True,
            )
        except Exception as e:
            raise Exception(f"Error saving last analysis: {e}")

    async def get_last_analysis(self, source: str = "upload") -> Optional[Dict[str, Any]]:
        """Retourne le dernier résultat d'analyse depuis MongoDB."""
        if self.db is None:
            return None
        try:
            doc = self.db.last_analysis.find_one({"source": source}, sort=[("updatedAt", -1)])
            if not doc:
                return None
            doc["_id"] = str(doc["_id"])
            if "updatedAt" in doc and hasattr(doc["updatedAt"], "isoformat"):
                doc["updatedAt"] = doc["updatedAt"].isoformat() + "Z"
            doc["has_result"] = True
            return doc
        except Exception as e:
            raise Exception(f"Error retrieving last analysis: {e}")


# ============================================================
# Dependency Injection for FastAPI
# ============================================================

def get_mongodb() -> MongoDBService:
    """FastAPI dependency to inject MongoDB service."""
    return MongoDBService()


# ============================================================
# Initialize on Module Load
# ============================================================

def initialize_mongodb():
    """Initialize MongoDB connection and collections."""
    try:
        mongo = MongoDBService()
        print("[OK] MongoDB service initialized successfully")
        return mongo
    except Exception as e:
        print(f"[ERR] Failed to initialize MongoDB: {e}")
        raise


if __name__ == "__main__":
    # Test connection
    try:
        mongo = initialize_mongodb()
        print("[OK] MongoDB connection test passed")
    except Exception as e:
        print(f"[ERR] MongoDB connection test failed: {e}")
