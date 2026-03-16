"""
services/aisearch.py — Azure AI Search integration for BFF API
Queries the shared fruit-quality index to support 13 BFF screens
"""
import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import QueryType, VectorizedQuery

from app.utils.logging import structured_log
from app.utils.errors import AIServiceError


# ─── Singleton instance ───────────────────────────────────────────────────────
_aisearch_client = None


def get_aisearch() -> "AISearchService":
    """FastAPI dependency: returns singleton AISearchService instance."""
    global _aisearch_client
    if _aisearch_client is None:
        _aisearch_client = AISearchService()
    return _aisearch_client


def get_aisearch_optional() -> Optional["AISearchService"]:
    """Returns AISearchService if configured, else None (for optional real-data mode)."""
    if not os.getenv("AZURE_SEARCH_ENDPOINT") or not os.getenv("AZURE_SEARCH_API_KEY"):
        return None
    try:
        return get_aisearch()
    except Exception:
        return None


class AISearchService:
    """Access fruit-quality index for all 13 BFF screens."""
    
    def __init__(self):
        """Initialize search client from env variables."""
        endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
        api_key = os.getenv("AZURE_SEARCH_API_KEY")
        index_name = os.getenv("AZURE_SEARCH_INDEX_NAME", "fruits-quality")
        
        if not endpoint or not api_key:
            raise AIServiceError(
                "AZURE_SEARCH_ENDPOINT and AZURE_SEARCH_API_KEY must be set in .env",
                "AI_SEARCH_CONFIG_MISSING"
            )
        
        self.client = SearchClient(
            endpoint=endpoint,
            index_name=index_name,
            credential=AzureKeyCredential(api_key)
        )
        self.index_name = index_name
    
    # ═══════════════════════════════════════════════════════════════════════════
    # EXECUTIVE DASHBOARD (screen 1)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def query_stores_for_executive_dashboard(self) -> List[Dict[str, Any]]:
        """
        Returns store overviews with coordinates for map + KPI summary.
        Aggregates by store_id, includes quality_score, density_pct, alert count.
        """
        try:
            # Group by store_id
            filter_expr = "store_id ne null"
            results = self.client.search(
                search_text="*",
                filter=filter_expr,
                facets=["store_id"],
                top=1000
            )
            
            stores = {}
            for doc in results:
                store_id = doc.get("store_id")
                if store_id not in stores:
                    stores[store_id] = {
                        "store_id": store_id,
                        "store_name": doc.get("store_name", f"Store {store_id}"),
                        "region_id": doc.get("region_id", ""),
                        "region_name": doc.get("region_name", ""),
                        "quality_score": 0,
                        "density_pct": 0,
                        "alert_count": 0,
                        "lat": 31.789 + (hash(store_id) % 1000) / 30000,  # Morocco coords
                        "lng": -7.109 + (hash(store_id) % 1000) / 10000,
                    }
                
                if doc.get("quality_score"):
                    stores[store_id]["quality_score"] = doc["quality_score"]
                if doc.get("density_pct"):
                    stores[store_id]["density_pct"] = doc["density_pct"]
                if doc.get("alert_id"):
                    stores[store_id]["alert_count"] += 1
            
            structured_log(
                logger="AISearch",
                level="info",
                event="query_stores_dashboard",
                details={
                    "store_count": len(stores),
                    "index": self.index_name
                }
            )
            
            return list(stores.values())
        
        except Exception as e:
            structured_log(
                logger="AISearch",
                level="error",
                event="query_stores_dashboard_error",
                details={"error": str(e)}
            )
            raise AIServiceError(f"Failed to query stores: {e}", "AI_SEARCH_QUERY_FAILED")
    
    async def query_executive_kpis(self) -> Dict[str, Any]:
        """
        Returns 4 executive KPI cards: overall quality, stock density, critical alerts, stores critical.
        Aggregates across all stores.
        """
        try:
            results = self.client.search(
                search_text="*",
                top=10000
            )
            
            total_quality = 0
            total_density = 0
            critical_count = 0
            affected_stores = set()
            count = 0
            
            for doc in results:
                count += 1
                if doc.get("quality_score"):
                    total_quality += doc["quality_score"]
                if doc.get("density_pct"):
                    total_density += doc["density_pct"]
                if doc.get("alert_severity") == "critical":
                    critical_count += 1
                    if doc.get("store_id"):
                        affected_stores.add(doc["store_id"])
            
            kpis = {
                "overall_quality": round(total_quality / max(count, 1), 1),
                "stock_density_avg": round(total_density / max(count, 1), 1),
                "critical_alerts_count": critical_count,
                "stores_affected": len(affected_stores),
            }
            
            structured_log(
                logger="AISearch",
                level="info",
                event="query_executive_kpis",
                details=kpis
            )
            return kpis
        
        except Exception as e:
            structured_log(
                logger="AISearch",
                level="error",
                event="query_executive_kpis_error",
                details={"error": str(e)}
            )
            raise AIServiceError(f"Failed to query KPIs: {e}", "AI_SEARCH_QUERY_FAILED")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # CRITICAL ISSUES (screen 2)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def query_critical_alerts(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Returns critical alerts requiring executive attention.
        Sorted by timestamp descending.
        """
        try:
            results = self.client.search(
                search_text="*",
                filter="alert_severity eq 'critical'",
                order_by=["timestamp desc"],
                top=limit
            )
            
            alerts = []
            for doc in results:
                alerts.append({
                    "alert_id": doc.get("alert_id"),
                    "severity": doc.get("alert_severity"),
                    "type": doc.get("alert_type"),
                    "store_id": doc.get("store_id"),
                    "store_name": doc.get("store_name"),
                    "timestamp": doc.get("timestamp"),
                    "message": f"{doc.get('alert_type')} at {doc.get('store_name')}",
                })
            
            structured_log(
                logger="AISearch",
                level="info",
                event="query_critical_alerts",
                details={
                    "alert_count": len(alerts),
                    "index": self.index_name
                }
            )
            
            return alerts
        
        except Exception as e:
            structured_log(
                logger="AISearch",
                level="error",
                event="query_critical_alerts_error",
                details={"error": str(e)}
            )
            raise AIServiceError(f"Failed to query critical alerts: {e}", "AI_SEARCH_QUERY_FAILED")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # REGIONAL OVERVIEW (screen 5)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def query_regional_aggregates(self) -> Dict[str, Dict[str, Any]]:
        """
        Returns aggregated KPIs for all 6 regions.
        Includes quality, density, alert count per region.
        """
        try:
            results = self.client.search(
                search_text="*",
                facets=["region_id"],
                top=10000
            )
            
            regions = {}
            for doc in results:
                region_id = doc.get("region_id", "unknown")
                if region_id not in regions:
                    regions[region_id] = {
                        "region_id": region_id,
                        "region_name": doc.get("region_name", f"Region {region_id}"),
                        "quality_score": 0,
                        "density_pct": 0,
                        "critical_alerts": 0,
                        "document_count": 0,
                    }
                
                regions[region_id]["document_count"] += 1
                if doc.get("quality_score"):
                    regions[region_id]["quality_score"] = max(
                        regions[region_id]["quality_score"],
                        doc["quality_score"]
                    )
                if doc.get("density_pct"):
                    regions[region_id]["density_pct"] = max(
                        regions[region_id]["density_pct"],
                        doc["density_pct"]
                    )
                if doc.get("alert_severity") == "critical":
                    regions[region_id]["critical_alerts"] += 1
            
            structured_log(
                logger="AISearch",
                level="info",
                event="query_regional_aggregates",
                details={
                    "region_count": len(regions),
                    "index": self.index_name
                }
            )
            
            return regions
        
        except Exception as e:
            structured_log(
                logger="AISearch",
                level="error",
                event="query_regional_aggregates_error",
                details={"error": str(e)}
            )
            raise AIServiceError(f"Failed to query regional data: {e}", "AI_SEARCH_QUERY_FAILED")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # QUALITY BREAKDOWN (screen 9)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def query_quality_breakdown(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Returns ranked list of stores by quality score.
        Includes quality distribution percentages.
        """
        try:
            results = self.client.search(
                search_text="*",
                order_by=["quality_score desc"],
                top=limit
            )
            
            stores = {}
            for doc in results:
                store_id = doc.get("store_id", "unknown")
                if store_id not in stores:
                    stores[store_id] = {
                        "rank": len(stores) + 1,
                        "store_id": store_id,
                        "store_name": doc.get("store_name"),
                        "region_id": doc.get("region_id"),
                        "quality_score": doc.get("quality_score", 0),
                        "quality_distribution": {
                            "fresh": doc.get("quality_distribution_fresh_pct", 70),
                            "bruised": doc.get("quality_distribution_bruised_pct", 15),
                            "rotten": doc.get("quality_distribution_rotten_pct", 10),
                            "moldy": doc.get("quality_distribution_moldy_pct", 5),
                        },
                        "spoilage_rate": doc.get("spoilage_rate", 0),
                    }
            
            structured_log(
                logger="AISearch",
                level="info",
                event="query_quality_breakdown",
                details={
                    "store_count": len(stores),
                    "index": self.index_name
                }
            )
            
            return list(stores.values())
        
        except Exception as e:
            structured_log(
                logger="AISearch",
                level="error",
                event="query_quality_breakdown_error",
                details={"error": str(e)}
            )
            raise AIServiceError(f"Failed to query quality breakdown: {e}", "AI_SEARCH_QUERY_FAILED")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STOCK BREAKDOWN (screen 10)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def query_stock_breakdown(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Returns ranked list of stores by stock density.
        Includes density state (FULL|LOW|EMPTY).
        """
        try:
            results = self.client.search(
                search_text="*",
                order_by=["density_pct desc"],
                top=limit
            )
            
            stores = {}
            for doc in results:
                store_id = doc.get("store_id", "unknown")
                if store_id not in stores:
                    stores[store_id] = {
                        "rank": len(stores) + 1,
                        "store_id": store_id,
                        "store_name": doc.get("store_name"),
                        "region_id": doc.get("region_id"),
                        "density_pct": doc.get("density_pct", 0),
                        "density_state": doc.get("density_state", "UNKNOWN"),
                        "empty_zones": doc.get("empty_zones_count", 0),
                    }
            
            structured_log(
                logger="AISearch",
                level="info",
                event="query_stock_breakdown",
                details={
                    "store_count": len(stores),
                    "index": self.index_name
                }
            )
            
            return list(stores.values())
        
        except Exception as e:
            structured_log(
                logger="AISearch",
                level="error",
                event="query_stock_breakdown_error",
                details={"error": str(e)}
            )
            raise AIServiceError(f"Failed to query stock breakdown: {e}", "AI_SEARCH_QUERY_FAILED")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TRENDS & FORECAST (screen 11)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def query_quality_trends(self, store_id: str, days: int = 30) -> List[Dict[str, Any]]:
        """
        Returns quality trend data aggregated by date for store.
        Supports line chart visualization.
        """
        try:
            start_date = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")
            results = self.client.search(
                search_text="*",
                filter=f"store_id eq '{store_id}' and date ge '{start_date}'",
                order_by=["date asc"],
                top=10000
            )
            
            daily_trends = {}
            for doc in results:
                date = doc.get("date", "unknown")
                if date not in daily_trends:
                    daily_trends[date] = {
                        "date": date,
                        "quality_score": 0,
                        "count": 0,
                    }
                
                if doc.get("quality_score"):
                    daily_trends[date]["quality_score"] += doc["quality_score"]
                    daily_trends[date]["count"] += 1
            
            # Average
            for date in daily_trends:
                if daily_trends[date]["count"] > 0:
                    daily_trends[date]["quality_score"] /= daily_trends[date]["count"]
            
            structured_log(
                logger="AISearch",
                level="info",
                event="query_quality_trends",
                details={
                    "store_id": store_id,
                    "days": days,
                    "data_points": len(daily_trends)
                }
            )
            
            return sorted(daily_trends.values(), key=lambda x: x["date"])
        
        except Exception as e:
            structured_log(
                logger="AISearch",
                level="error",
                event="query_quality_trends_error",
                details={
                    "store_id": store_id,
                    "error": str(e)
                }
            )
            raise AIServiceError(f"Failed to query trends: {e}", "AI_SEARCH_QUERY_FAILED")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # SUPPLIERS & QUALITY (screen 4: Quality Drill-Down)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def query_supplier_quality(self, store_id: str) -> List[Dict[str, Any]]:
        """
        Returns supplier performance metrics for store.
        Aggregated by supplier_id.
        """
        try:
            results = self.client.search(
                search_text="*",
                filter=f"store_id eq '{store_id}' and supplier_id ne null",
                top=10000
            )
            
            suppliers = {}
            for doc in results:
                supplier_id = doc.get("supplier_id", "unknown")
                if supplier_id not in suppliers:
                    suppliers[supplier_id] = {
                        "supplier_id": supplier_id,
                        "supplier_name": doc.get("supplier_name"),
                        "quality_rating": 0,
                        "detection_count": 0,
                        "spoilage_rate": 0,
                    }
                
                suppliers[supplier_id]["detection_count"] += 1
                if doc.get("supplier_quality_rating"):
                    suppliers[supplier_id]["quality_rating"] = doc["supplier_quality_rating"]
                if doc.get("spoilage_rate"):
                    suppliers[supplier_id]["spoilage_rate"] = doc["spoilage_rate"]
            
            structured_log(
                logger="AISearch",
                level="info",
                event="query_supplier_quality",
                details={
                    "store_id": store_id,
                    "supplier_count": len(suppliers)
                }
            )
            
            return list(suppliers.values())
        
        except Exception as e:
            structured_log(
                logger="AISearch",
                level="error",
                event="query_supplier_quality_error",
                details={
                    "store_id": store_id,
                    "error": str(e)
                }
            )
            raise AIServiceError(f"Failed to query supplier data: {e}", "AI_SEARCH_QUERY_FAILED")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # VIDEO SEARCH (for video upload integration)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def search_videos_by_store(self, store_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Returns videos indexed for a specific store.
        Sorted by timestamp descending (most recent first).
        """
        try:
            results = self.client.search(
                search_text="*",
                filter=f"store_id eq '{store_id}' and video_path ne null",
                order_by=["timestamp desc"],
                top=limit
            )
            
            videos = []
            for doc in results:
                videos.append({
                    "detection_id": doc.get("detection_id"),
                    "video_path": doc.get("video_path"),
                    "timestamp": doc.get("timestamp"),
                    "quality_score": doc.get("quality_score"),
                    "detection_count": doc.get("detection_count"),
                    "ai_insight_type": doc.get("ai_insight_type"),
                })
            
            structured_log(
                logger="AISearch",
                level="info",
                event="search_videos_by_store",
                details={
                    "store_id": store_id,
                    "video_count": len(videos)
                }
            )
            
            return videos
        
        except Exception as e:
            structured_log(
                logger="AISearch",
                level="error",
                event="search_videos_by_store_error",
                details={
                    "store_id": store_id,
                    "error": str(e)
                }
            )
            raise AIServiceError(f"Failed to search videos: {e}", "AI_SEARCH_QUERY_FAILED")
    
    async def index_detection(self, document: Dict[str, Any]) -> bool:
        """
        Indexes a detection/video document to AI Search.
        Used when video is uploaded and processed.
        Returns True on success.
        """
        try:
            # Ensure id is present
            if "id" not in document:
                document["id"] = str(datetime.utcnow().timestamp())
            
            result = self.client.upload_documents(documents=[document])
            
            structured_log(
                logger="AISearch",
                level="info",
                event="index_detection_success",
                details={
                    "detection_id": document.get("detection_id"),
                    "store_id": document.get("store_id"),
                }
            )
            
            return True
        
        except Exception as e:
            structured_log(
                logger="AISearch",
                level="error",
                event="index_detection_error",
                details={
                    "detection_id": document.get("detection_id"),
                    "error": str(e)
                }
            )
            raise AIServiceError(f"Failed to index detection: {e}", "AI_SEARCH_INDEX_FAILED")
