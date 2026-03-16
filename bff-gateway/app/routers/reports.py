"""
Reports, trends, and best practices routes.

GET  /api/bff/trends-forecast     → getTrendsForecast
GET  /api/bff/business-reports    → getBusinessReports
GET  /api/bff/best-practices      → getBestPractices
POST /api/bff/reports/generate    → generateReport
"""

from __future__ import annotations

from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.examples.loader import get_example

router = APIRouter(prefix="/api/bff", tags=["Reports"])


# ── Request body ──

class GenerateReportRequest(BaseModel):
    reportType: str  # daily | weekly | monthly | custom
    storeId: str | None = None
    dateRange: dict | None = None  # { start: str, end: str }


# ── GET routes ──

@router.get("/trends-forecast")
async def trends_forecast(language: str = Query("fr", enum=["fr", "en"])):
    """
    Quality trends with intervention markers, hourly demand curve,
    stock comparison (before/after optimization).
    """
    # ── STUB (active) ────────────────────────────────────────────────────────
    return get_example("getTrendsForecast")
    # ── END STUB ─────────────────────────────────────────────────────────────

    # ── REAL IMPLEMENTATION ───────────────────────────────────────────────────
    # from datetime import datetime
    # from fastapi import Depends
    # from app.services.cosmos import CosmosService, get_cosmos
    # from app.utils.i18n import pick_locale
    #
    # async def trends_forecast(
    #     language: str = Query("fr", enum=["fr", "en"]),
    #     cosmos: CosmosService = Depends(get_cosmos),
    # ):
    #     trends       = await cosmos.query_quality_trends()       # container: quality_history (all stores, 90d)
    #     interventions = await cosmos.query_interventions()       # container: interventions (action markers)
    #     demand       = await cosmos.query_hourly_demand()        # container: demand_history (aggregated)
    #     stock_comp   = await cosmos.query_stock_optimization()   # container: stock_before_after
    #     return {
    #         "trends":        trends,                             # numeric series → locale-neutral
    #         "interventions": [pick_locale(i, language) for i in interventions],
    #         "demandCurve":   demand,
    #         "stockComparison": stock_comp,
    #         "lastUpdated":   datetime.utcnow().isoformat() + "Z",
    #     }
    # ── END REAL ──────────────────────────────────────────────────────────────


@router.get("/business-reports")
async def business_reports(language: str = Query("fr", enum=["fr", "en"])):
    """
    Impact measurement: KPIs, intervention stories (before/after),
    weekly metrics table, and savings estimates.
    """
    # ── STUB (active) ────────────────────────────────────────────────────────
    return get_example("getBusinessReports")
    # ── END STUB ─────────────────────────────────────────────────────────────

    # ── REAL IMPLEMENTATION ───────────────────────────────────────────────────
    # from datetime import datetime
    # from fastapi import Depends
    # from app.services.cosmos import CosmosService, get_cosmos
    # from app.utils.i18n import pick_locale
    #
    # async def business_reports(
    #     language: str = Query("fr", enum=["fr", "en"]),
    #     cosmos: CosmosService = Depends(get_cosmos),
    # ):
    #     kpis     = await cosmos.query_business_kpis()         # container: kpis, type="business"
    #     stories  = await cosmos.query_impact_stories()        # container: impact_stories (AI-authored)
    #     weekly   = await cosmos.query_weekly_metrics()        # container: weekly_metrics
    #     return {
    #         "kpis":      kpis,
    #         "stories":   [pick_locale(s, language) for s in stories],  # AI text → localized
    #         "weekly":    weekly,
    #         "lastUpdated": datetime.utcnow().isoformat() + "Z",
    #     }
    # ── END REAL ──────────────────────────────────────────────────────────────


@router.get("/best-practices")
async def best_practices(language: str = Query("fr", enum=["fr", "en"])):
    """
    AI-detected best practices: KPIs, validated practice cards
    with adoption tracking, correlation matrix, and impact chart.
    """
    # ── STUB (active) ────────────────────────────────────────────────────────
    return get_example("getBestPractices")
    # ── END STUB ─────────────────────────────────────────────────────────────

    # ── REAL IMPLEMENTATION ───────────────────────────────────────────────────
    # from datetime import datetime
    # from fastapi import Depends
    # from app.services.cosmos import CosmosService, get_cosmos
    # from app.utils.i18n import pick_locale
    #
    # async def best_practices(
    #     language: str = Query("fr", enum=["fr", "en"]),
    #     cosmos: CosmosService = Depends(get_cosmos),
    # ):
    #     kpis      = await cosmos.query_best_practice_kpis()     # container: kpis, type="best_practices"
    #     practices = await cosmos.query_validated_practices()    # container: best_practices (AI-detected)
    #     adoption  = await cosmos.query_adoption_trends()        # container: adoption_history
    #     return {
    #         "kpis":      kpis,
    #         "practices": [pick_locale(p, language) for p in practices],  # title/description → localized
    #         "adoption":  adoption,                               # numeric trends → locale-neutral
    #         "lastUpdated": datetime.utcnow().isoformat() + "Z",
    #     }
    # ── END REAL ──────────────────────────────────────────────────────────────


# ── POST (mutation) route ──

@router.post("/reports/generate")
async def generate_report(body: GenerateReportRequest):
    """
    Trigger report generation (PDF). Returns a download URL when ready.
    """
    return {
        "success": True,
        "reportId": "RPT-20260303-001",
        "reportType": body.reportType,
        "downloadUrl": f"/api/bff/reports/RPT-20260303-001/download",
        "generatedAt": "2026-03-03T12:00:00Z",
    }
