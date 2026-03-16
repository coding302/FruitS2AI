"""
Quality-related routes.

GET /api/bff/quality-drill-down/{storeId}   → getQualityDrillDown
GET /api/bff/quality-breakdown               → getQualityBreakdown
"""

from __future__ import annotations

from fastapi import APIRouter, Query

from app.examples.loader import get_example, get_store_example

router = APIRouter(prefix="/api/bff", tags=["Quality"])


@router.get("/quality-drill-down/{storeId}")
async def quality_drill_down(storeId: str, language: str = Query("fr", enum=["fr", "en"])):
    """
    Quality defect analysis for a specific store: spoilage trends,
    AI detections, recommendations, supplier quality metrics.
    """
    # ── STUB (active) ────────────────────────────────────────────────────────
    return get_store_example("getQualityDrillDown", storeId)
    # ── END STUB ─────────────────────────────────────────────────────────────

    # ── REAL IMPLEMENTATION ───────────────────────────────────────────────────
    # from datetime import datetime
    # from fastapi import Depends
    # from app.services.cosmos import CosmosService, get_cosmos
    # from app.utils.i18n import pick_locale
    #
    # async def quality_drill_down(
    #     storeId: str,
    #     language: str = Query("fr", enum=["fr", "en"]),
    #     cosmos: CosmosService = Depends(get_cosmos),
    # ):
    #     spoilage      = await cosmos.query_spoilage_trends(storeId)    # container: quality_history
    #     detections    = await cosmos.query_ai_detections(storeId)      # container: detections (from azurevision.py)
    #     recs          = await cosmos.query_recommendations(storeId)    # container: recommendations
    #     suppliers     = await cosmos.query_supplier_metrics(storeId)   # container: suppliers
    #     return {
    #         "spoilageTrends":  spoilage,                               # numeric series → locale-neutral
    #         "detections":      detections,                             # confidence scores → locale-neutral
    #         "recommendations": [pick_locale(r, language) for r in recs],
    #         "suppliers":       [pick_locale(s, language) for s in suppliers],
    #         "lastUpdated":     datetime.utcnow().isoformat() + "Z",
    #     }
    # ── END REAL ──────────────────────────────────────────────────────────────


@router.get("/quality-breakdown")
async def quality_breakdown(language: str = Query("fr", enum=["fr", "en"])):
    """
    Quality ranking across all stores: KPIs, quality rankings,
    distribution analysis, and AI insights.
    """
    # ── STUB (active) ────────────────────────────────────────────────────────
    return get_example("getQualityBreakdown")
    # ── END STUB ─────────────────────────────────────────────────────────────

    # ── REAL IMPLEMENTATION ───────────────────────────────────────────────────
    # from datetime import datetime
    # from fastapi import Depends
    # from app.services.cosmos import CosmosService, get_cosmos
    # from app.utils.i18n import pick_locale
    #
    # async def quality_breakdown(
    #     language: str = Query("fr", enum=["fr", "en"]),
    #     cosmos: CosmosService = Depends(get_cosmos),
    # ):
    #     kpis      = await cosmos.query_quality_kpis()        # container: kpis, type="quality"
    #     rankings  = await cosmos.query_quality_rankings()    # container: stores, ORDER BY qualityScore DESC
    #     insights  = await cosmos.query_ai_quality_insights() # container: ai_insights, type="quality"
    #     return {
    #         "kpis":       kpis,
    #         "rankings":   rankings,                          # scores → locale-neutral
    #         "insights":   [pick_locale(i, language) for i in insights],
    #         "lastUpdated": datetime.utcnow().isoformat() + "Z",
    #     }
    # ── END REAL ──────────────────────────────────────────────────────────────
