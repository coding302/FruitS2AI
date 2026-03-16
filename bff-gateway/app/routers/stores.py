"""
Store-related routes.
Données depuis MongoDB (pipeline upload → AI Search → MongoDB) pour que tous les écrans reçoivent la dernière info.
GET /api/bff/store-drill-down/{storeId}   → getStoreDrillDown
GET /api/bff/store-performance             → getStorePerformance
GET /api/bff/stock-breakdown               → getStockBreakdown
"""

from __future__ import annotations

import os
from datetime import datetime
from fastapi import APIRouter, Depends, Query

from app.examples.loader import get_example, get_store_example
from app.services.aisearch import get_aisearch_optional
from app.services.mongodb import MongoDBService, get_mongodb

router = APIRouter(prefix="/api/bff", tags=["Stores"])

# Section ID (upload) → libellé affiché (évite d'afficher toujours "Section Bananes" au drill-down)
SECTION_ID_TO_NAME = {
    "SEC-BANANES": "Bananes",
    "SEC-AGRU": "Agrumes",
    "SEC-POMMES": "Pommes & fruits à pépins",
    "SEC-EXOT": "Exotiques",
    "SEC-FRAISES": "Fraises",
    "SEC-RAISINS": "Raisins",
}


def _status_to_quality(status: str) -> int:
    if status == "excellent":
        return 90
    if status == "attention":
        return 75
    if status == "critical":
        return 55
    return 70


@router.get("/store-drill-down/{storeId}")
async def store_drill_down(
    storeId: str,
    language: str = Query("fr", enum=["fr", "en"]),
    mongodb: MongoDBService = Depends(get_mongodb),
):
    """
    Stock density analysis for a specific store. Données depuis MongoDB (last_analysis + store) après upload/pipeline.
    """
    if mongodb and mongodb.db is not None:
        try:
            store = await mongodb.get_store(storeId)
            if not store:
                raise ValueError("store not found")
            last_analysis = await mongodb.get_last_analysis(source="upload")
            la_store_id = (last_analysis or {}).get("store_id") or (last_analysis or {}).get("storeId") or ""
            la_store_name = ((last_analysis or {}).get("store_name") or "").lower()
            # Match si l'id ou le nom du magasin correspond à la dernière analyse
            is_match = bool(
                store
                and (
                    (la_store_id and (store.get("storeId") == la_store_id or store.get("store_id") == la_store_id))
                    or (
                        la_store_name
                        and la_store_name in ((store.get("storeName") or store.get("name") or "").lower())
                    )
                )
            )
            detail = store.get("storeStatusDetail") or {}
            metrics = detail.get("metrics") or {}
            if isinstance(metrics, list):
                metrics = {m.get("label", m) if isinstance(m, dict) else m: m.get("value", m) if isinstance(m, dict) else m for m in metrics} if all(isinstance(m, dict) for m in (metrics or [])) else {}
            density = 60
            if last_analysis and is_match:
                total = last_analysis.get("total_detections") or 0
                shelf = (last_analysis.get("shelf_state") or "").upper()
                if shelf == "FULL" or total >= 6:
                    density = 88
                elif shelf == "PARTIAL":
                    density = 72
                elif shelf in ("LOW", "EMPTY"):
                    density = 55
            store_name = (
                (last_analysis.get("store_name") or "") if (last_analysis and is_match) else ""
            ) or store.get("storeName") or store.get("name") or store.get("store_name") or storeId
            # Section : priorité dernière analyse (section_id → nom), sinon détail magasin, sinon "Rayon"
            section_name = "Rayon"
            _section_from_detail = detail.get("section")
            if isinstance(_section_from_detail, dict):
                _section_from_detail = _section_from_detail.get("name") or "Rayon"
            elif not isinstance(_section_from_detail, str):
                _section_from_detail = "Rayon"
            if last_analysis and is_match and last_analysis.get("section_id"):
                _sid = (last_analysis.get("section_id") or "").strip()
                section_name = SECTION_ID_TO_NAME.get(
                    _sid,
                    (last_analysis.get("section_name") or _section_from_detail or "Rayon"),
                )
                if not isinstance(section_name, str):
                    section_name = _section_from_detail or "Rayon"
            elif isinstance(_section_from_detail, str) and _section_from_detail.strip():
                section_name = _section_from_detail.strip()
            if isinstance(section_name, str):
                section_name = section_name.replace("Section ", "").replace("SECTION ", "").strip() or "Rayon"
            updated_at = (last_analysis.get("updatedAt") if last_analysis and is_match else None) or datetime.utcnow().isoformat() + "Z"
            return {
                "store": {"storeId": storeId, "storeName": store_name, "name": store_name, "regionId": store.get("regionId") or store.get("region_id"), "status": store.get("status", "attention")},
                "densityTrend": [{"timestamp": updated_at, "density": density}],
                "sections": [{"sectionId": (last_analysis.get("section_id") if (last_analysis and is_match) else None) or "Rayon", "name": section_name, "density": density}],
                "supplyChain": {"status": "ok", "lastDelivery": updated_at},
                "lastUpdated": updated_at,
                "fromMongoDB": True,
            }
        except Exception:
            pass
    try:
        return get_store_example("getStoreDrillDown", storeId)
    except (KeyError, ValueError):
        return get_example("getStoreDrillDown")


@router.get("/store-performance")
async def store_performance(
    language: str = Query("fr", enum=["fr", "en"]),
    limit: int = Query(24, ge=1, le=100),
    sortBy: str = Query("quality", enum=["quality", "stock", "freshness", "spoilage", "trend"]),
    mongodb: MongoDBService = Depends(get_mongodb),
):
    """
    Store ranking league table. Données depuis MongoDB (store-status + last_analysis) après upload/pipeline — tous les écrans reçoivent la dernière info.
    """
    if mongodb and mongodb.db is not None:
        try:
            data = await mongodb.get_executive_dashboard_from_mongodb()
            last_analysis = await mongodb.get_last_analysis(source="upload")
            if data and data.get("storeStatuses"):
                statuses = list(data["storeStatuses"])
                if last_analysis:
                    la_id = (last_analysis.get("store_id") or last_analysis.get("storeId") or "").strip()
                    la_name = (last_analysis.get("store_name") or "").lower()
                    total = last_analysis.get("total_detections") or 0
                    shelf = (last_analysis.get("shelf_state") or "").upper()
                    status = "excellent" if shelf == "FULL" or (shelf == "UNKNOWN" and total >= 6) else "attention" if shelf == "PARTIAL" else "critical" if shelf in ("LOW", "EMPTY") else "attention"
                    for st in statuses:
                        sid = (st.get("storeId") or "").strip()
                        sname = (st.get("storeName") or st.get("name") or "").lower()
                        if sid == la_id or (la_name and (la_name in sname or sname in la_name)):
                            st["status"] = status
                            break
                stores = []
                for st in statuses[: int(limit)]:
                    s = st.get("status", "attention")
                    q = _status_to_quality(s)
                    metrics = st.get("metrics") or {}
                    if isinstance(metrics, list):
                        metrics = {}
                    density = metrics.get("stockDensity") or metrics.get("stock") or (75 if s == "excellent" else 60 if s == "critical" else 72)
                    stores.append({
                        "storeId": st.get("storeId"),
                        "storeName": st.get("storeName") or st.get("name"),
                        "regionId": st.get("regionId", ""),
                        "qualityScore": metrics.get("qualityScore") or q,
                        "spoilageRate": metrics.get("spoilageRate") or (10 if s == "critical" else 5),
                        "densityPct": density if isinstance(density, (int, float)) else 70,
                        "status": "good" if s == "excellent" else "critical" if s == "critical" else "attention",
                    })
                last_updated = (last_analysis.get("updatedAt") if last_analysis else None) or data.get("lastUpdated") or datetime.utcnow().isoformat() + "Z"
                kpis = {"avgQuality": {"value": round(sum(s.get("qualityScore", 0) for s in stores) / len(stores), 1) if stores else 0}, "storesCritical": {"count": sum(1 for s in stores if s.get("status") == "critical")}, "storesGood": {"count": sum(1 for s in stores if s.get("status") == "good")}}
                return {"kpis": kpis, "stores": stores, "distribution": {}, "comparison": {}, "topPerformers": stores[:3], "bottomPerformers": stores[-3:] if len(stores) >= 3 else [], "lastUpdated": last_updated, "fromMongoDB": True}
        except Exception:
            pass
    if os.getenv("USE_REAL_DATA") == "1":
        aisearch = get_aisearch_optional()
        if aisearch:
            try:
                if sortBy == "stock":
                    stores_raw = await aisearch.query_stock_breakdown(limit=limit)
                    stores = [
                        {"storeId": s.get("store_id"), "storeName": s.get("store_name"), "regionId": s.get("region_id"),
                         "qualityScore": 0, "spoilageRate": 0, "densityPct": s.get("density_pct", 0),
                         "status": "critical" if (s.get("density_pct") or 0) < 65 else "attention" if (s.get("density_pct") or 0) < 80 else "good"}
                        for s in stores_raw
                    ]
                else:
                    stores_raw = await aisearch.query_quality_breakdown(limit=limit)
                    stores = [
                        {"storeId": s.get("store_id"), "storeName": s.get("store_name"), "regionId": s.get("region_id"),
                         "qualityScore": s.get("quality_score", 0), "spoilageRate": s.get("spoilage_rate", 0), "densityPct": 0,
                         "status": "critical" if (s.get("quality_score") or 0) < 70 else "attention" if (s.get("quality_score") or 0) < 80 else "good"}
                        for s in stores_raw
                    ]
                kpis = {"avgQuality": {"value": round(sum(s.get("qualityScore", 0) for s in stores) / len(stores), 1) if stores else 0}, "storesCritical": {"count": sum(1 for s in stores if s.get("status") == "critical")}, "storesGood": {"count": sum(1 for s in stores if s.get("status") == "good")}}
                return {"kpis": kpis, "stores": stores, "distribution": {}, "comparison": {}, "topPerformers": stores[:3] if len(stores) >= 3 else stores, "bottomPerformers": stores[-3:] if len(stores) >= 3 else [], "lastUpdated": datetime.utcnow().isoformat() + "Z"}
            except Exception:
                pass
    return get_example("getStorePerformance")

    # ── REAL IMPLEMENTATION ───────────────────────────────────────────────────
    # from datetime import datetime
    # from fastapi import Depends
    # from app.services.cosmos import CosmosService, get_cosmos
    # from app.utils.i18n import pick_locale
    #
    # async def store_performance(
    #     language: str = Query("fr", enum=["fr", "en"]),
    #     cosmos: CosmosService = Depends(get_cosmos),
    # ):
    #     rankings    = await cosmos.query_store_rankings()   # container: stores, ORDER BY qualityScore DESC
    #     kpis        = await cosmos.query_performance_kpis() # container: kpis, type="store_performance"
    #     spotlights  = await cosmos.query_spotlights()       # container: spotlights (AI-generated insights)
    #     return {
    #         "kpis":       kpis,
    #         "rankings":   [pick_locale(r, language) for r in rankings],
    #         "spotlights": [pick_locale(s, language) for s in spotlights],
    #         "lastUpdated": datetime.utcnow().isoformat() + "Z",
    #     }
    # ── END REAL ──────────────────────────────────────────────────────────────


@router.get("/stock-breakdown")
async def stock_breakdown(
    language: str = Query("fr", enum=["fr", "en"]),
    mongodb: MongoDBService = Depends(get_mongodb),
):
    """
    Stock density ranking. Données depuis MongoDB (store-status + last_analysis) après upload/pipeline.
    """
    if mongodb and mongodb.db is not None:
        try:
            data = await mongodb.get_executive_dashboard_from_mongodb()
            last_analysis = await mongodb.get_last_analysis(source="upload")
            if data and data.get("storeStatuses"):
                statuses = list(data["storeStatuses"])
                if last_analysis:
                    la_id = (last_analysis.get("store_id") or last_analysis.get("storeId") or "").strip()
                    la_name = (last_analysis.get("store_name") or "").lower()
                    total = last_analysis.get("total_detections") or 0
                    shelf = (last_analysis.get("shelf_state") or "").upper()
                    status = "excellent" if shelf == "FULL" or (shelf == "UNKNOWN" and total >= 6) else "attention" if shelf == "PARTIAL" else "critical"
                    for st in statuses:
                        sid = (st.get("storeId") or "").strip()
                        sname = (st.get("storeName") or st.get("name") or "").lower()
                        if sid == la_id or (la_name and (la_name in sname or sname in la_name)):
                            st["status"] = status
                            break
                rankings = []
                for st in statuses:
                    s = st.get("status", "attention")
                    metrics = st.get("metrics") or {}
                    if isinstance(metrics, list):
                        metrics = {}
                    density = metrics.get("stockDensity") or metrics.get("stock") or (88 if s == "excellent" else 60 if s == "critical" else 72)
                    rankings.append({"storeId": st.get("storeId"), "storeName": st.get("storeName") or st.get("name"), "densityPct": density if isinstance(density, (int, float)) else 70, "status": s})
                last_updated = (last_analysis.get("updatedAt") if last_analysis else None) or data.get("lastUpdated") or datetime.utcnow().isoformat() + "Z"
                kpis = {"avgDensity": {"value": round(sum(r.get("densityPct", 70) for r in rankings) / len(rankings), 1) if rankings else 0}, "emptyAlerts": {"count": sum(1 for r in rankings if r.get("status") == "critical")}}
                return {"kpis": kpis, "rankings": rankings, "emptyAlerts": [], "insights": [], "lastUpdated": last_updated, "fromMongoDB": True}
        except Exception:
            pass
    return get_example("getStockBreakdown")
