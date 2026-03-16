"""
Alert & notification routes.

GET  /api/bff/critical-issues                  → getCriticalIssues (MongoDB + last_analysis when available)
GET  /api/bff/alert-management                 → getAlertManagement
POST /api/bff/alerts/{alertId}/actions          → executeAlertAction
POST /api/bff/alerts/{alertId}/assign           → assignAlert
"""

from __future__ import annotations

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from app.examples.loader import get_example
from app.services.mongodb import MongoDBService, get_mongodb

router = APIRouter(prefix="/api/bff", tags=["Alerts"])


def _status_from_shelf(shelf_state: str | None, total_detections: int) -> str:
    """Map shelf_state to critical | attention | excellent."""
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
        return "excellent"
    return "attention"


def _parse_iso_to_naive(ts: str | None):
    """Parse ISO timestamp string to datetime for comparison; return None if invalid."""
    if not ts:
        return None
    try:
        if isinstance(ts, datetime):
            return ts.replace(tzinfo=timezone.utc) if ts.tzinfo is None else ts
        s = (ts or "").strip().replace("Z", "+00:00")
        return datetime.fromisoformat(s)
    except Exception:
        return None


def _time_ago_fr(iso_ts: str | None) -> str:
    """Format timestamp as 'Il y a X min' / 'Il y a X h' / 'Le DD/MM/YYYY HH:mm' (données MongoDB)."""
    dt = _parse_iso_to_naive(iso_ts)
    if not dt:
        return "Dernière analyse"
    now = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    delta = now - dt
    sec = int(delta.total_seconds())
    if sec < 60:
        return "À l'instant"
    if sec < 3600:
        return f"Il y a {sec // 60} min"
    if sec < 86400:
        return f"Il y a {sec // 3600} h"
    return dt.strftime("%d/%m/%Y %H:%M")


def _build_critical_issues_from_store_statuses(store_statuses: list, last_analysis: dict | None) -> dict:
    """Build getCriticalIssues-shaped payload from store statuses (and optional last_analysis). Données réelles MongoDB + timestamp."""
    la_updated = (last_analysis or {}).get("updatedAt")
    la_store_id = ((last_analysis or {}).get("store_id") or (last_analysis or {}).get("storeId") or "").strip()
    la_store_name = ((last_analysis or {}).get("store_name") or "").strip()
    alerts = []
    for i, st in enumerate(store_statuses):
        status = st.get("status", "attention")
        if status != "critical" and status != "attention":
            continue
        store_id = st.get("storeId")
        store_name = st.get("storeName") or st.get("name") or ""
        if la_store_id and (store_id == la_store_id or (la_store_name and la_store_name.lower() in (store_name or "").lower())):
            store_name = store_name or la_store_name or store_name
        manager = st.get("manager")
        if isinstance(manager, dict):
            mgr_name = manager.get("name", "")
            mgr_code = manager.get("code", "")
        else:
            mgr_name = str(manager or "")
            mgr_code = ""
        section = st.get("section") or ""
        if isinstance(section, str):
            section = section.replace("Section ", "").replace("SECTION ", "").strip()
        description = st.get("description") or ""
        metrics = st.get("metrics") or {}
        alert_type = "quality_issue" if (metrics.get("spoilageRate") or metrics.get("qualityScore") is not None) else "stock_shortage"
        severity = "critical" if status == "critical" else "high"
        slug = (store_id or "").lower().replace(" ", "-") if isinstance(store_id, str) else f"store-{i+1}"
        is_last_analysis_store = bool(
            (la_store_id and (store_id == la_store_id))
            or (la_store_name and store_name and la_store_name.lower() in (store_name or "").lower())
        )
        detected_at = la_updated if (is_last_analysis_store and la_updated) else (datetime.utcnow().isoformat() + "Z")
        detected_at_label = _time_ago_fr(detected_at) if is_last_analysis_store and la_updated else "Dernière analyse"
        alerts.append({
            "alertId": f"ALT-{datetime.utcnow().strftime('%Y%m')}-{i+1:03d}",
            "storeId": slug,
            "storeName": store_name or "Magasin",
            "region": "",
            "address": "",
            "manager": {"name": mgr_name, "code": mgr_code},
            "alertType": alert_type,
            "severity": severity,
            "section": f"{'Stock Critique' if alert_type == 'stock_shortage' else 'Qualité'} - {section or 'Rayon'}",
            "description": description or "État nécessitant une attention.",
            "detectedAtLabel": detected_at_label,
            "detectedAt": detected_at,
            "metrics": [
                {"label": "Densité Actuelle", "value": f"{metrics.get('stockDensity', '—')}%"},
                {"label": "Cible Minimale", "value": "85%"},
                {"label": "Stock / Qualité", "value": f"{metrics.get('qualityScore', metrics.get('stock', '—'))}%"},
            ],
            "financialImpact": {"amount": 20000, "currency": "MAD", "description": "Impact estimé sur ventes et qualité."},
            "status": "active",
            "drillDownUrl": f"/store/{slug}",
        })
    total_loss = 24000 * len(alerts) if alerts else 0
    return {
        "alerts": alerts,
        "count": len(alerts),
        "summary": {
            "totalFinancialLoss": total_loss,
            "clientsImpacted": 1600 * len(alerts) if alerts else 0,
            "avgDurationHours": 12,
            "urgencyLevel": "CRITIQUE" if alerts else "AUCUNE",
            "cards": [
                {"key": "financialLoss", "label": "Perte CA Estimée", "value": f"{total_loss:,} MAD".replace(",", " "), "subLabel": "par jour", "isCritical": bool(alerts)},
                {"key": "clientsImpacted", "label": "Clients Impactés", "value": f"~{1600 * len(alerts)}", "subLabel": "quotidiennement", "isCritical": False},
                {"key": "avgDuration", "label": "Durée Moyenne", "value": "12 heures", "subLabel": "non résolues", "isCritical": False},
                {"key": "urgency", "label": "Niveau Urgence", "value": "CRITIQUE" if alerts else "AUCUNE", "subLabel": "Action immédiate" if alerts else "", "isCritical": False},
            ],
        },
        "recommendations": [
            {"id": "REC-CI-001", "icon": "local_shipping", "title": "Réapprovisionnement recommandé", "description": "Vérifier les rayons concernés et planifier une livraison si nécessaire.", "priority": "urgent"},
            {"id": "REC-CI-002", "icon": "campaign", "title": "Communication managers", "description": "Informer les responsables des magasins concernés par les dernières analyses.", "priority": "high"},
        ] if alerts else [],
    }


# ── Request bodies ──

class AlertActionRequest(BaseModel):
    action: str  # acknowledge | resolve | escalate | assign
    assignee: str | None = None
    notes: str | None = None


class AssignAlertRequest(BaseModel):
    assignee: str
    notes: str | None = None


# ── GET routes ──

@router.get("/critical-issues")
async def critical_issues(
    language: str = Query("fr", enum=["fr", "en"]),
    mongodb: MongoDBService = Depends(get_mongodb),
):
    """
    Active critical alerts requiring immediate action.
    When MongoDB is configured: builds alerts from store status (Résumé Statut Magasins) and last_analysis so alerts change with upload.
    """
    if mongodb and mongodb.db is not None:
        try:
            data = await mongodb.get_executive_dashboard_from_mongodb()
            last_analysis = await mongodb.get_last_analysis(source="upload")
            if data and data.get("storeStatuses"):
                store_statuses = list(data["storeStatuses"])
                # Merge last_analysis into the matching store so alerts reflect latest upload
                if last_analysis:
                    la_store_id = (last_analysis.get("store_id") or last_analysis.get("storeId") or "").strip()
                    la_store_name = (last_analysis.get("store_name") or "").lower()
                    total_det = last_analysis.get("total_detections") or 0
                    status = _status_from_shelf(last_analysis.get("shelf_state"), total_det)
                    desc_la = last_analysis.get("description") or (
                        f"Dernière analyse : {total_det} détection(s), état {last_analysis.get('shelf_state', '')}. "
                    )
                    for st in store_statuses:
                        sid = (st.get("storeId") or "").strip()
                        sname = (st.get("storeName") or st.get("name") or "").lower()
                        if sid == la_store_id or (la_store_name and (la_store_name in sname or sname in la_store_name)):
                            st["status"] = status
                            st["description"] = desc_la
                            if status == "critical":
                                st["metrics"] = st.get("metrics") or {}
                                if "stockDensity" not in st["metrics"]:
                                    st["metrics"]["stockDensity"] = 60
                            break
                payload = _build_critical_issues_from_store_statuses(store_statuses, last_analysis)
                payload["lastUpdated"] = (
                    last_analysis.get("updatedAt") if last_analysis else data.get("lastUpdated")
                ) or datetime.utcnow().isoformat() + "Z"
                payload["fromMongoDB"] = True
                return payload
        except Exception:
            pass
    return get_example("getCriticalIssues")

    # ── REAL IMPLEMENTATION ───────────────────────────────────────────────────
    # from datetime import datetime
    # from fastapi import Depends
    # from app.services.cosmos import CosmosService, get_cosmos
    # from app.utils.i18n import pick_locale
    #
    # async def critical_issues(
    #     language: str = Query("fr", enum=["fr", "en"]),
    #     cosmos: CosmosService = Depends(get_cosmos),
    # ):
    #     alerts = await cosmos.query_alerts(severity="critical", status="active")
    #     # container: alerts  →  WHERE c.severity = "critical" AND c.status = "active"
    #     return {
    #         "summary": {
    #             "total":    len(alerts),
    #             "critical": sum(1 for a in alerts if a["severity"] == "critical"),
    #         },
    #         "alerts":      [pick_locale(a, language) for a in alerts],
    #         "lastUpdated": datetime.utcnow().isoformat() + "Z",
    #     }
    # ── END REAL ──────────────────────────────────────────────────────────────


def _build_alert_management_from_store_statuses(store_statuses: list, last_analysis: dict | None) -> dict:
    """Build getAlertManagement-shaped payload (stats + alerts) from store statuses. Timestamp réel MongoDB."""
    la_updated = (last_analysis or {}).get("updatedAt")
    la_store_id = ((last_analysis or {}).get("store_id") or (last_analysis or {}).get("storeId") or "").strip()
    la_store_name = ((last_analysis or {}).get("store_name") or "").strip()
    critical_list = [s for s in store_statuses if s.get("status") == "critical"]
    attention_list = [s for s in store_statuses if s.get("status") == "attention"]
    alerts = []
    for i, st in enumerate(critical_list + attention_list):
        sev = "critical" if st.get("status") == "critical" else "high"
        store_name = st.get("storeName") or st.get("name") or ""
        store_id = st.get("storeId") or ""
        if la_store_id and (store_id == la_store_id or (la_store_name and la_store_name.lower() in (store_name or "").lower())):
            store_name = store_name or la_store_name or store_name
        slug = (store_id.lower().replace(" ", "-") if isinstance(store_id, str) else f"store-{i+1}")[:50]
        manager = st.get("manager") or {}
        mgr_name = manager.get("name", "") if isinstance(manager, dict) else str(manager)
        mgr_code = manager.get("code", "") if isinstance(manager, dict) else ""
        section = st.get("section") or "Rayon"
        if isinstance(section, str):
            section = section.replace("Section ", "").replace("SECTION ", "").strip()
        desc = st.get("description") or "État nécessitant une attention."
        metrics = st.get("metrics") or {}
        is_la_store = bool(
            (la_store_id and (store_id == la_store_id))
            or (la_store_name and store_name and la_store_name.lower() in (store_name or "").lower())
        )
        detected_at = la_updated if (is_la_store and la_updated) else (datetime.utcnow().isoformat() + "Z")
        time_ago = _time_ago_fr(detected_at) if (is_la_store and la_updated) else "Dernière analyse"
        alerts.append({
            "alertId": f"AM-{datetime.utcnow().strftime('%Y%m')}-{i+1:03d}",
            "alertType": "high_defects" if metrics.get("spoilageRate") or metrics.get("qualityScore") is not None else "empty_shelf",
            "severity": sev,
            "title": f"{'Qualité / Stock' if sev == 'critical' else 'Attention'} — {store_name or 'Magasin'}",
            "description": desc,
            "location": f"{store_name or 'Magasin'} · {section}",
            "storeId": slug,
            "storeName": store_name or "Magasin",
            "category": section,
            "impact": {"amount": 20000 if sev == "critical" else 5000, "currency": "MAD", "period": "par jour"},
            "manager": {"name": mgr_name, "code": mgr_code},
            "metrics": [
                {"label": "Densité / Qualité", "value": f"{metrics.get('stockDensity', metrics.get('qualityScore', '—'))}%", "icon": "inventory_2"},
                {"label": "Stock", "value": str(metrics.get("stock", "—")), "icon": "warehouse"},
            ],
            "detectedAt": detected_at,
            "timeAgo": time_ago,
            "read": False,
            "status": "active",
            "assignee": None,
            "actions": ["view_details", "mark_resolved", "assign_team", "notify"],
        })
    return {
        "stats": {
            "critical": len(critical_list),
            "high": len(attention_list),
            "medium": 0,
            "low": 0,
            "resolvedToday": 0,
            "total": len(alerts),
        },
        "alerts": alerts,
        "notificationSettings": {"email": True, "push": True, "sms": False},
        "lastUpdated": la_updated or datetime.utcnow().isoformat() + "Z",
    }


@router.get("/alert-management")
async def alert_management(
    language: str = Query("fr", enum=["fr", "en"]),
    severity: str | None = Query(None, enum=["critical", "high", "medium", "low"]),
    status: str | None = Query(None, enum=["active", "acknowledged", "resolved"]),
    category: str | None = Query(None),
    storeId: str | None = Query(None),
    mongodb: MongoDBService = Depends(get_mongodb),
):
    """
    Full alert management: stats, filterable alert list.
    When MongoDB is configured: builds from store status + last_analysis (same source as critical-issues).
    """
    if mongodb and mongodb.db is not None:
        try:
            data = await mongodb.get_executive_dashboard_from_mongodb()
            last_analysis = await mongodb.get_last_analysis(source="upload")
            if data and data.get("storeStatuses"):
                store_statuses = list(data["storeStatuses"])
                if last_analysis:
                    la_store_id = (last_analysis.get("store_id") or last_analysis.get("storeId") or "").strip()
                    la_store_name = (last_analysis.get("store_name") or "").lower()
                    total_det = last_analysis.get("total_detections") or 0
                    status_val = _status_from_shelf(last_analysis.get("shelf_state"), total_det)
                    desc_la = last_analysis.get("description") or f"Dernière analyse : {total_det} détection(s)."
                    for st in store_statuses:
                        sid = (st.get("storeId") or "").strip()
                        sname = (st.get("storeName") or st.get("name") or "").lower()
                        if sid == la_store_id or (la_store_name and (la_store_name in sname or sname in la_store_name)):
                            st["status"] = status_val
                            st["description"] = desc_la
                            break
                payload = _build_alert_management_from_store_statuses(store_statuses, last_analysis)
                payload["fromMongoDB"] = True
                if last_analysis and last_analysis.get("updatedAt"):
                    payload["lastUpdated"] = last_analysis["updatedAt"]
                return payload
        except Exception:
            pass
    return get_example("getAlertManagement")

    # ── REAL IMPLEMENTATION ───────────────────────────────────────────────────
    # from datetime import datetime
    # from fastapi import Depends
    # from app.services.cosmos import CosmosService, get_cosmos
    # from app.utils.i18n import pick_locale
    #
    # async def alert_management(
    #     language, severity, status, category, storeId,
    #     cosmos: CosmosService = Depends(get_cosmos),
    # ):
    #     filters = {k: v for k, v in {    # build filter dict from non-None query params
    #         "severity": severity, "status": status,
    #         "category": category, "storeId": storeId,
    #     }.items() if v is not None}
    #     alerts   = await cosmos.query_alerts(**filters)      # container: alerts (dynamic WHERE clause)
    #     settings = await cosmos.get_notification_settings()  # container: settings, id="notifications"
    #     return {
    #         "alerts":      [pick_locale(a, language) for a in alerts],
    #         "settings":    settings,
    #         "lastUpdated": datetime.utcnow().isoformat() + "Z",
    #     }
    # ── END REAL ──────────────────────────────────────────────────────────────


# ── POST (mutation) routes ──

@router.post("/alerts/{alertId}/actions")
async def execute_alert_action(alertId: str, body: AlertActionRequest):
    """
    Execute an action on an alert: acknowledge, resolve, escalate, or assign.
    """
    return {
        "success": True,
        "alertId": alertId,
        "action": body.action,
        "updatedStatus": "acknowledged" if body.action == "acknowledge" else "resolved",
        "timestamp": "2026-03-03T12:00:00Z",
    }


@router.post("/alerts/{alertId}/assign")
async def assign_alert(alertId: str, body: AssignAlertRequest):
    """
    Assign an alert to a team member.
    """
    return {
        "success": True,
        "alertId": alertId,
        "assignee": body.assignee,
        "timestamp": "2026-03-03T12:00:00Z",
    }
