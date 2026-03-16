"""
Executive Dashboard & Regional Overview routes.

GET /api/bff/executive-dashboard      → getExecutiveDashboard
GET /api/bff/regional-overview        → getRegionalOverview
GET /api/bff/store-status-summary     → Résumé Statut Magasins depuis MongoDB (last_analysis)
"""

from __future__ import annotations

import os
from datetime import datetime
from fastapi import APIRouter, Depends, Query

from app.examples.loader import get_example
from app.services.aisearch import get_aisearch_optional
from app.services.mongodb import MongoDBService, get_mongodb
from app.services.openai_enrichment import enrich_store_statuses_from_context

router = APIRouter(prefix="/api/bff", tags=["Executive"])

# Base list of stores for Résumé Statut Magasins (aligned with executive-dashboard.html and upload store IDs)
_STORE_STATUS_BASE = [
    {"storeId": "STORE-001", "storeName": "Rabat - Centre Ville", "slug": "rabat-cv", "manager": "Ahmed Benani", "managerCode": "#M2047", "section": "Bananes", "sectionEmoji": "🍌", "defaultStatus": "critical", "defaultMetrics": {"stockDensity": 60, "trend": "down"}, "defaultDescription": "Le niveau de stock diminue continuellement depuis 4 heures sans réapprovisionnement programmé détecté. La densité actuelle de 60% est en dessous du seuil critique de 65%.", "defaultAction": "Action de réapprovisionnement immédiate requise • Contacter le responsable de section"},
    {"storeId": "STORE-002", "storeName": "Casa Blanca - Plage", "slug": "casa-plage", "manager": "Fatima Zahra El Mansouri", "managerCode": "#M3128", "section": "Fraises", "sectionEmoji": "🍓", "defaultStatus": "critical", "defaultMetrics": {"spoilageRate": 18, "qualityTrend": "down"}, "defaultDescription": "La qualité des fraises se détériore depuis 2 jours. Le taux de pourriture actuel de 18% nécessite un retrait immédiat et une enquête sur les problèmes de chaîne d'approvisionnement.", "defaultAction": "Enquête qualité requise • Vérifier fournisseur AgriMaroc (#P891)"},
    {"storeId": "STORE-005", "storeName": "Tanger - Malabata", "slug": "tanger-mal", "manager": "Youssef Tazi", "managerCode": "#M4512", "section": "Fruits Mixtes", "sectionEmoji": "🍎", "defaultStatus": "attention", "defaultMetrics": {"qualityScore": 78, "stock": 72}, "defaultDescription": "Les scores de qualité sont légèrement tombés en dessous des niveaux optimaux. Surveillance recommandée pour éviter une baisse supplémentaire.", "defaultAction": None},
    {"storeId": "STORE-003", "storeName": "Marrakech - Gueliz", "slug": "marrakech-gueliz", "manager": "Samira Bennani", "managerCode": "#M1923", "section": "Pommes", "sectionEmoji": "🍏", "defaultStatus": "excellent", "defaultMetrics": {"qualityScore": 94, "stock": 88}, "defaultDescription": "Performance exceptionnelle sur toutes les métriques. Les opérations du magasin dépassent constamment les objectifs de qualité et de stock.", "defaultAction": None},
    {"storeId": "STORE-006", "storeName": "Agadir - Marina", "slug": "agadir-marina", "manager": "Hassan Idrissi", "managerCode": "#M6842", "section": "Agrumes", "sectionEmoji": "🍋", "defaultStatus": "excellent", "defaultMetrics": {"qualityScore": 92, "trend": "up"}, "defaultDescription": "Excellente gestion de la qualité avec de fortes tendances à la hausse. La fraîcheur des agrumes est maintenue à des niveaux optimaux.", "defaultAction": None},
    {"storeId": "STORE-004", "storeName": "Fès - Médina", "slug": "fes-medina", "manager": "Mehdi Alaoui", "managerCode": "#M5673", "section": "Raisins", "sectionEmoji": "🍇", "defaultStatus": "attention", "defaultMetrics": {"stockDensity": 68, "delivery": "delayed"}, "defaultDescription": "Les niveaux de stock approchent le seuil d'attention. Livraison programmée retardée de 3 heures par le fournisseur GrapeNatura (#P456).", "defaultAction": None},
]


def _status_from_shelf_state(shelf_state: str, total_detections: int) -> str:
    """Map shelf_state from last_analysis to dashboard status (critical | attention | excellent)."""
    if not shelf_state:
        return "attention"
    s = (shelf_state or "").upper()
    if s == "FULL":
        return "excellent"
    if s == "PARTIAL":
        return "attention"
    if s in ("LOW", "EMPTY"):
        return "critical"
    if s == "UNKNOWN" and (total_detections or 0) >= 6:
        return "excellent"  # Rayon visuellement rempli
    return "attention"


@router.get("/executive-dashboard")
async def executive_dashboard(
    language: str = Query("fr", enum=["fr", "en"]),
    mongodb: MongoDBService = Depends(get_mongodb),
):
    """
    Main dashboard: map markers, KPI cards, store status cards (Résumé Statut Magasins).
    Data source order: 1) Azure AI Search (USE_REAL_DATA=1), 2) MongoDB (stores + storeStatusDetail), 3) contract example.
    """
    if os.getenv("USE_REAL_DATA") == "1":
        aisearch = get_aisearch_optional()
        if aisearch:
            try:
                stores = await aisearch.query_stores_for_executive_dashboard()
                kpis = await aisearch.query_executive_kpis()
                store_statuses = [
                    {
                        "storeId": s.get("store_id"),
                        "storeName": s.get("store_name"),
                        "qualityScore": s.get("quality_score", 0),
                        "status": "critical" if (s.get("quality_score") or 0) < 70 else "attention" if (s.get("quality_score") or 0) < 80 else "good",
                    }
                    for s in stores
                ]
                return {
                    "stores": stores,
                    "kpis": kpis,
                    "storeStatuses": store_statuses,
                    "lastUpdated": datetime.utcnow().isoformat() + "Z",
                }
            except Exception:
                pass
    # Prefer MongoDB (Résumé Statut Magasins stored in qfruit.stores + storeStatusDetail)
    if mongodb:
        try:
            data = await mongodb.get_executive_dashboard_from_mongodb()
            if data and data.get("storeStatuses"):
                return data
        except Exception:
            pass
    return get_example("getExecutiveDashboard")


@router.get("/store-status-summary")
async def store_status_summary(mongodb: MongoDBService = Depends(get_mongodb)):
    """
    Résumé Statut Magasins pour le tableau de bord.
    Data source: 1) MongoDB stores (with storeStatusDetail), 2) fallback: _STORE_STATUS_BASE + last_analysis.
    """
    # Map storeId -> base defaults so we never return empty manager/section (évite que les infos disparaissent)
    _base_by_id = {b["storeId"]: b for b in _STORE_STATUS_BASE}

    # 1) Prefer MongoDB (stores + storeStatusDetail) — enrich with GPT from MongoDB context when fields missing
    if mongodb:
        try:
            data = await mongodb.get_executive_dashboard_from_mongodb()
            if data and data.get("storeStatuses"):
                store_statuses = data["storeStatuses"]
                last_analysis = await mongodb.get_last_analysis(source="upload")
                # Si des champs manquent (manager/section/description), GPT enrichit à partir du contexte MongoDB
                gpt_enrichment: dict = {}
                def _has_missing(st):
                    m = st.get("manager")
                    name = (m.get("name", "") if isinstance(m, dict) else str(m or "")).strip()
                    s = st.get("section")
                    sec = (s.get("name", "") if isinstance(s, dict) else str(s or "")).strip()
                    return not name or not sec or not (st.get("description") or "").strip()
                needs_enrichment = any(_has_missing(st) for st in store_statuses)
                if needs_enrichment:
                    gpt_enrichment = await enrich_store_statuses_from_context(store_statuses, last_analysis)

                out = []
                for st in store_statuses:
                    manager = st.get("manager") or {}
                    if isinstance(manager, dict):
                        name, code = manager.get("name", ""), manager.get("code", "")
                    else:
                        name, code = str(manager), ""
                    sec = st.get("section") or {}
                    section_name = sec.get("name", "") if isinstance(sec, dict) else str(sec)
                    section_icon = sec.get("icon", "🍎") if isinstance(sec, dict) else "🍎"
                    store_id = st.get("storeId")
                    base = _base_by_id.get(store_id) or {}
                    gpt = gpt_enrichment.get(store_id or "") or {}
                    if not name:
                        name = gpt.get("manager") or base.get("manager", "")
                    if not code:
                        code = gpt.get("managerCode") or base.get("managerCode", "")
                    if not section_name:
                        section_name = gpt.get("section") or base.get("section", "")
                    if isinstance(section_name, str):
                        section_name = section_name.replace("Section ", "").replace("SECTION ", "").strip()
                    if not section_icon or section_icon == "🍎":
                        section_icon = gpt.get("sectionEmoji") or base.get("sectionEmoji", "🍎")
                    desc = st.get("description") or gpt.get("description") or base.get("defaultDescription", "")
                    action = st.get("actionRequired") if st.get("actionRequired") is not None else base.get("defaultAction")
                    metrics = st.get("metrics") or []
                    if not metrics and base.get("defaultMetrics"):
                        metrics = base["defaultMetrics"]
                    display_name = st.get("storeName") or st.get("name") or ""
                    if not display_name or display_name.strip() == (store_id or ""):
                        display_name = base.get("storeName", display_name or store_id)
                    out.append({
                        "storeId": store_id,
                        "storeName": display_name,
                        "slug": st.get("slug") or base.get("slug") or (store_id or "").lower().replace(" ", "-"),
                        "manager": name,
                        "managerCode": code,
                        "section": section_name,
                        "sectionEmoji": section_icon,
                        "status": st.get("status", "attention"),
                        "metrics": metrics,
                        "description": desc,
                        "action": action,
                    })
                # Merge last_analysis so the store that was just uploaded reflects latest status/description (all interfaces change when user uploads)
                if last_analysis:
                    la_store_id = (last_analysis.get("store_id") or last_analysis.get("storeId") or "").strip()
                    la_store_name = (last_analysis.get("store_name") or "").lower()
                    total_det = last_analysis.get("total_detections") or 0
                    status = _status_from_shelf_state(last_analysis.get("shelf_state"), total_det)
                    if status == "excellent":
                        desc_la = f"Rayon rempli (dernière analyse : {total_det} détection(s)). Les opérations du magasin sont à jour."
                        action_la = None
                        metrics_la = {"qualityScore": 90, "stock": 95}
                    elif status == "attention":
                        desc_la = f"Dernière analyse : {total_det} détection(s), état partiel. Surveillance recommandée."
                        metrics_la = {"qualityScore": 75, "stock": 70}
                        action_la = None
                    else:
                        desc_la = f"Dernière analyse : niveau de stock bas ou vide ({total_det} détection(s)). Réapprovisionnement recommandé."
                        action_la = "Action de réapprovisionnement recommandée • Consulter la dernière analyse"
                        metrics_la = {"stockDensity": 60, "trend": "down"}
                    for card in out:
                        if card.get("storeId") == la_store_id or (la_store_name and (card.get("storeName") or "").lower() in la_store_name) or (la_store_name and la_store_name in (card.get("storeName") or "").lower()):
                            card["status"] = status
                            card["description"] = desc_la
                            card["action"] = action_la
                            card["metrics"] = metrics_la
                            break
                critical_count = sum(1 for s in out if s["status"] == "critical")
                attention_count = sum(1 for s in out if s["status"] == "attention")
                last_updated = (
                    (last_analysis.get("updatedAt") if last_analysis else None)
                    or data.get("lastUpdated")
                    or datetime.utcnow().isoformat() + "Z"
                )
                return {
                    "criticalCount": critical_count,
                    "storesNeedingAttention": critical_count + attention_count,
                    "storeStatuses": out,
                    "lastUpdated": last_updated,
                    "fromMongoDB": True,
                }
        except Exception:
            pass

    # 2) Fallback: base list + last_analysis (upload)
    last = await mongodb.get_last_analysis(source="upload") if mongodb else None
    store_statuses = []
    for s in _STORE_STATUS_BASE:
        status = s["defaultStatus"]
        description = s["defaultDescription"]
        action = s.get("defaultAction")
        metrics = dict(s.get("defaultMetrics", {}))
        if last and (last.get("store_id") == s["storeId"] or (last.get("store_name") and s["storeName"].lower() in (last.get("store_name") or "").lower())):
            total_det = last.get("total_detections") or 0
            status = _status_from_shelf_state(last.get("shelf_state"), total_det)
            if status == "excellent":
                description = f"Rayon rempli (dernière analyse : {total_det} détection(s)). Les opérations du magasin sont à jour."
                action = None
                metrics = {"qualityScore": 90, "stock": 95}
            elif status == "attention":
                description = f"Dernière analyse : {total_det} détection(s), état partiel. Surveillance recommandée."
                metrics = {"qualityScore": 75, "stock": 70}
            else:
                description = f"Dernière analyse : niveau de stock bas ou vide ({total_det} détection(s)). Réapprovisionnement recommandé."
                action = "Action de réapprovisionnement recommandée • Consulter la dernière analyse"
        store_statuses.append({
            "storeId": s["storeId"],
            "storeName": s["storeName"],
            "slug": s["slug"],
            "manager": s["manager"],
            "managerCode": s["managerCode"],
            "section": s["section"],
            "sectionEmoji": s["sectionEmoji"],
            "status": status,
            "metrics": metrics,
            "description": description,
            "action": action,
        })
    critical_count = sum(1 for st in store_statuses if st["status"] == "critical")
    attention_count = sum(1 for st in store_statuses if st["status"] == "attention")
    return {
        "criticalCount": critical_count,
        "storesNeedingAttention": critical_count + attention_count,
        "storeStatuses": store_statuses,
        "lastUpdated": datetime.utcnow().isoformat() + "Z",
        "fromMongoDB": False,
        "fromLastAnalysis": last is not None,
    }


# ── REAL IMPLEMENTATION (uncomment when Cosmos is ready)
    # async def executive_dashboard(
    #     language: str = Query("fr", enum=["fr", "en"]),
    #     cosmos: CosmosService = Depends(get_cosmos),
    # ):
    #     stores   = await cosmos.query_stores_overview()   # container: stores
    #     kpis     = await cosmos.query_executive_kpis()    # container: kpis,  id="global"
    #     statuses = await cosmos.query_store_statuses()    # lightweight projection only
    #     return {
    #         "stores":       [pick_locale(s, language) for s in stores],
    #         "kpis":          kpis,                        # numbers → locale-neutral
    #         "storeStatuses": [pick_locale(s, language) for s in statuses],
    #         "lastUpdated":   datetime.utcnow().isoformat() + "Z",
    #     }
    # ── END REAL ──────────────────────────────────────────────────────────────


@router.get("/regional-overview")
async def regional_overview(
    language: str = Query("fr", enum=["fr", "en"]),
    mongodb: MongoDBService = Depends(get_mongodb),
):
    """
    Aggregated regional performance. Données depuis MongoDB (stores + last_analysis) après upload/pipeline — tous les écrans reçoivent la dernière info.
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
                by_region = {}
                for st in statuses:
                    rid = st.get("regionId") or st.get("region_id") or "default"
                    if rid not in by_region:
                        by_region[rid] = {"storeCount": 0, "qualitySum": 0, "critical": 0, "attention": 0, "excellent": 0}
                    by_region[rid]["storeCount"] += 1
                    s = st.get("status", "attention")
                    if s == "critical":
                        by_region[rid]["critical"] += 1
                        by_region[rid]["qualitySum"] += 55
                    elif s == "excellent":
                        by_region[rid]["excellent"] += 1
                        by_region[rid]["qualitySum"] += 90
                    else:
                        by_region[rid]["attention"] += 1
                        by_region[rid]["qualitySum"] += 75
                regions_list = []
                for rid, agg in by_region.items():
                    count = agg["storeCount"]
                    q = round(agg["qualitySum"] / count, 1) if count else 0
                    regions_list.append({
                        "regionId": rid,
                        "name": rid or "Région",
                        "status": "excellent" if q >= 88 else "good" if q >= 80 else "attention",
                        "storeCount": count,
                        "metrics": {"quality": q, "stock": 75, "spoilage": 100 - q},
                    })
                ranking = sorted(regions_list, key=lambda r: r["metrics"]["quality"], reverse=True)
                ranking = [{"regionId": r["regionId"], "name": r["name"], "rank": i + 1, "qualityScore": r["metrics"]["quality"], "storeCount": r["storeCount"], "spoilage": r["metrics"]["spoilage"]} for i, r in enumerate(ranking)]
                last_updated = (last_analysis.get("updatedAt") if last_analysis else None) or data.get("lastUpdated") or datetime.utcnow().isoformat() + "Z"
                kpis = {"avgQuality": {"value": round(sum(r["metrics"]["quality"] for r in regions_list) / len(regions_list), 1) if regions_list else 0, "trend": "up", "trendValue": 0}, "avgStock": {"value": 75, "trend": "up", "trendValue": 0}, "openAlerts": {"count": sum(agg["critical"] for agg in by_region.values()), "trend": "down", "trendValue": 0}, "spoilageRate": {"value": round(sum(100 - r["metrics"]["quality"] for r in regions_list) / len(regions_list), 1) if regions_list else 0, "trend": "down", "trendValue": 0}}
                return {"kpis": kpis, "regions": regions_list, "ranking": ranking, "qualityTrends": [], "recentAlerts": [], "lastUpdated": last_updated, "fromMongoDB": True}
        except Exception:
            pass
    if os.getenv("USE_REAL_DATA") == "1":
        aisearch = get_aisearch_optional()
        if aisearch:
            try:
                regions_map = await aisearch.query_regional_aggregates()
                regions_list = [
                    {
                        "regionId": rid,
                        "name": data.get("region_name", rid),
                        "status": "excellent" if (data.get("quality_score") or 0) >= 88 else "good" if (data.get("quality_score") or 0) >= 80 else "attention",
                        "storeCount": data.get("document_count", 0),
                        "metrics": {
                            "quality": round(data.get("quality_score", 0), 1),
                            "stock": round(data.get("density_pct", 0), 1),
                            "spoilage": round(100 - (data.get("density_pct") or 0), 1),
                        },
                    }
                    for rid, data in regions_map.items()
                ]
                # Ranking by quality (Regional Ranking By overall quality score)
                sorted_regions = sorted(regions_list, key=lambda r: r["metrics"]["quality"], reverse=True)
                ranking = [
                    {
                        "regionId": r["regionId"],
                        "name": r["name"],
                        "rank": i + 1,
                        "qualityScore": r["metrics"]["quality"],
                        "storeCount": r["storeCount"],
                        "spoilage": r["metrics"]["spoilage"],
                    }
                    for i, r in enumerate(sorted_regions)
                ]
                kpis = {
                    "avgQuality": {"value": round(sum(r["metrics"]["quality"] for r in regions_list) / len(regions_list), 1) if regions_list else 0, "trend": "up", "trendValue": 0},
                    "avgStock": {"value": round(sum(r["metrics"]["stock"] for r in regions_list) / len(regions_list), 1) if regions_list else 0, "trend": "up", "trendValue": 0},
                    "openAlerts": {"count": sum(regions_map.get(rid, {}).get("critical_alerts", 0) for rid in regions_map), "trend": "down", "trendValue": 0},
                    "spoilageRate": {"value": round(sum(r["metrics"]["spoilage"] for r in regions_list) / len(regions_list), 1) if regions_list else 0, "trend": "down", "trendValue": 0},
                }
                return {
                    "kpis": kpis,
                    "regions": regions_list,
                    "ranking": ranking,
                    "qualityTrends": [],
                    "recentAlerts": [],
                    "lastUpdated": datetime.utcnow().isoformat() + "Z",
                }
            except Exception:
                pass
    return get_example("getRegionalOverview")
    # ── END STUB ─────────────────────────────────────────────────────────────

    # ── REAL IMPLEMENTATION ───────────────────────────────────────────────────
    # from datetime import datetime
    # from fastapi import Depends
    # from app.services.cosmos import CosmosService, get_cosmos
    # from app.utils.i18n import pick_locale
    #
    # async def regional_overview(
    #     language: str = Query("fr", enum=["fr", "en"]),
    #     cosmos: CosmosService = Depends(get_cosmos),
    # ):
    #     regions        = await cosmos.query_regions()               # container: regions
    #     kpis           = await cosmos.query_regional_kpis()         # container: kpis, type="regional"
    #     quality_trends = await cosmos.query_regional_quality_trends() # container: quality_history
    #     alerts         = await cosmos.query_regional_alerts()       # container: alerts, scope="region"
    #     return {
    #         "kpis":          kpis,
    #         "regions":       [pick_locale(r, language) for r in regions],
    #         "qualityTrends": quality_trends,                        # time-series → locale-neutral
    #         "alerts":        [pick_locale(a, language) for a in alerts],
    #         "lastUpdated":   datetime.utcnow().isoformat() + "Z",
    #     }
    # ── END REAL ──────────────────────────────────────────────────────────────
