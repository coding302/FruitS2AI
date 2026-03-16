# ============================================================
# BFF Gateway - Sync / Ingestion Metadata + Last Analysis (MongoDB)
# Tout lié à MongoDB : dernier résultat = dernier enregistré en base.
# Trigger ingestion = lancer le pipeline AI Search → GPT-4o → MongoDB.
# ============================================================

import os
import sys
import subprocess
from pathlib import Path

from fastapi import APIRouter, Depends, Query, Body, BackgroundTasks
from typing import Optional, Any

from app.services.mongodb import MongoDBService, get_mongodb

router = APIRouter(
    prefix="/api/bff",
    tags=["Sync & Ingestion"],
)

# Project root (parent of bff-gateway) for running pipeline script
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_PIPELINE_SCRIPT = _PROJECT_ROOT / "pipeline_aisearch_to_mongodb.py"
_RUN_PIPELINES_SCRIPT = _PROJECT_ROOT / "scripts" / "run_pipelines.py"


@router.get("/ingestion/latest")
async def get_latest_ingestion(
    source: Optional[str] = Query("azure_search", description="Filter by source: azure_search, contract_sync, etc."),
    mongodb: MongoDBService = Depends(get_mongodb),
):
    """
    Returns the latest ingestion checkpoint: when the last batch of data was pushed
    from Azure AI Search (or other source) into MongoDB.

    Use this to:
    - Know if there is "new" data since last fetch (compare lastRunAt with your last poll).
    - Display "Data last updated at ..." in the UI.
    - Trigger cache refresh or refetch after an Event Hub notification.

    The pipeline (pipeline_aisearch_to_mongodb.py) writes a checkpoint after each run
    and can send an Event Hub event; consumers can also poll this endpoint.
    """
    doc = await mongodb.get_last_ingestion(source=source)
    if not doc:
        return {"lastRunAt": None, "source": source, "message": "No ingestion checkpoint found."}
    return {
        "lastRunAt": doc.get("lastRunAt"),
        "source": doc.get("source"),
        "docCount": doc.get("docCount"),
        "collection": doc.get("collection"),
        "runId": doc.get("runId"),
    }


# ─── Dernier résultat d'analyse (upload vidéo) — lecture/écriture MongoDB ───

@router.get("/last-analysis")
async def get_last_analysis(
    source: str = Query("upload", description="Source: upload (défaut) ou azure_search"),
    mongodb: MongoDBService = Depends(get_mongodb),
):
    """
    Dernier résultat d'analyse (upload vidéo). Données depuis MongoDB, même structure BFF.
    Utilisé par l'interface upload pour afficher « Dernière analyse » et preuve visuelle.
    """
    doc = await mongodb.get_last_analysis(source=source)
    if not doc:
        return {"has_result": False, "message": "Aucune analyse récente en base."}
    return doc


@router.post("/last-analysis")
async def save_last_analysis(
    payload: dict = Body(..., description="Résumé dernière analyse (store_id, store_name, total_detections, defects_count, shelf_state, alerts, recommendations, visual_evidence_url, etc.)"),
    mongodb: MongoDBService = Depends(get_mongodb),
):
    """
    Enregistre le dernier résultat d'analyse en MongoDB. Appelé par l'API fruit après un upload réussi.
    Tout reste lié à MongoDB.
    """
    await mongodb.save_last_analysis(payload)
    return {"ok": True, "message": "Dernière analyse enregistrée en base."}


def _run_ingestion_pipeline(limit: int = 100) -> None:
    """Run pipeline_aisearch_to_mongodb.py in subprocess (AI Search → GPT-4o enrich → MongoDB)."""
    script = _PIPELINE_SCRIPT if _PIPELINE_SCRIPT.exists() else None
    if not script:
        if _RUN_PIPELINES_SCRIPT.exists():
            subprocess.Popen(
                [sys.executable, str(_RUN_PIPELINES_SCRIPT), "--ingestion-only", "--limit", str(limit)],
                cwd=str(_PROJECT_ROOT),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        return
    subprocess.Popen(
        [sys.executable, str(script), "--limit", str(limit)],
        cwd=str(_PROJECT_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


@router.post("/admin/trigger-ingestion")
async def trigger_ingestion(
    background_tasks: BackgroundTasks,
    limit: int = Query(100, ge=1, le=500, description="Max documents to pull from AI Search"),
):
    """
    Déclenche le pipeline Azure AI Search → GPT-4o (enrichissement des champs manquants) → MongoDB.
    À appeler quand l’index AI Search a été mis à jour (nouvel upload, indexation) pour que les données
    soient enrichies par GPT-4o puis stockées en MongoDB et exposées à l’interface web via le BFF.
    Exécution en arrière-plan ; la réponse est immédiate.
    """
    if not os.getenv("MONGODB_URI") or not os.getenv("SEARCH_API_KEY"):
        return {
            "ok": False,
            "message": "MONGODB_URI and SEARCH_API_KEY required. Pipeline not started.",
        }
    background_tasks.add_task(_run_ingestion_pipeline, limit)
    return {
        "ok": True,
        "message": "Ingestion pipeline started in background (AI Search → GPT-4o → MongoDB).",
        "limit": limit,
    }
