"""
Manager performance routes.

GET /api/bff/manager-performance   → getManagerPerformance
"""

from __future__ import annotations

from fastapi import APIRouter, Query

from app.examples.loader import get_example

router = APIRouter(prefix="/api/bff", tags=["Managers"])


@router.get("/manager-performance")
async def manager_performance(language: str = Query("fr", enum=["fr", "en"])):
    """
    Manager comparison dashboard: KPIs, manager cards,
    response time trends.
    """
    # ── STUB (active) ────────────────────────────────────────────────────────
    return get_example("getManagerPerformance")
    # ── END STUB ─────────────────────────────────────────────────────────────

    # ── REAL IMPLEMENTATION ───────────────────────────────────────────────────
    # from datetime import datetime
    # from fastapi import Depends
    # from app.services.cosmos import CosmosService, get_cosmos
    # from app.utils.i18n import pick_locale
    #
    # async def manager_performance(
    #     language: str = Query("fr", enum=["fr", "en"]),
    #     cosmos: CosmosService = Depends(get_cosmos),
    # ):
    #     managers       = await cosmos.query_managers()             # container: managers
    #     kpis           = await cosmos.query_manager_kpis()         # container: kpis, type="manager"
    #     response_trends = await cosmos.query_response_time_trends() # container: alert_history (aggregated)
    #     return {
    #         "kpis":           kpis,
    #         "managers":       [pick_locale(m, language) for m in managers],
    #         "responseTrends": response_trends,                     # time-series → locale-neutral
    #         "lastUpdated":    datetime.utcnow().isoformat() + "Z",
    #     }
    # ── END REAL ──────────────────────────────────────────────────────────────
