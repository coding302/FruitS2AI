"""
FastAPI app: Upload vidéo + Détection IA (qualité & rayon).
Même logique que le dashboard Streamlit : Azure Vision + GPT-4o → Excel → Azure AI Search.
Les données sont ensuite synchronisées vers MongoDB via pipeline_aisearch_to_mongodb.py.

Lancer depuis le dossier fruit/ :
  cd fruit
  uvicorn api_upload:app --host 0.0.0.0 --port 8502

Depuis la racine du projet :
  python -m uvicorn fruit.api_upload:app --host 0.0.0.0 --port 8502 --app-dir fruit
"""

from __future__ import annotations

import json
import os
import re
import threading
import uuid
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

# Ensure we can import from current package when run as __main__ or from project root
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(_SCRIPT_DIR)
if _SCRIPT_DIR not in __import__("sys").path:
    __import__("sys").path.insert(0, _SCRIPT_DIR)
os.chdir(_SCRIPT_DIR)
# Load .env from fruit/ and project root so Azure/OpenAI config is available
try:
    from dotenv import load_dotenv
    for _p in [os.path.join(_SCRIPT_DIR, ".env"), os.path.join(_PROJECT_ROOT, ".env")]:
        if os.path.isfile(_p):
            load_dotenv(_p, override=True)
            break
except ImportError:
    pass

UPLOAD_DIR = os.path.join(_SCRIPT_DIR, "uploads")
# Dossier d'analyse indépendant : tous les résultats (vidéo annotée, résumé) y sont stockés
ANALYSIS_OUTPUT_DIR = os.path.join(_SCRIPT_DIR, "analysis_output")
LAST_RESULT_JSON = os.path.join(ANALYSIS_OUTPUT_DIR, "last_result.json")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(ANALYSIS_OUTPUT_DIR, exist_ok=True)
MAX_FILE_MB = 200

app = FastAPI(
    title="QFruit Upload & Detection API",
    description="Upload vidéo + détection IA qualité & rayon → Azure AI Search → MongoDB",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _build_alerts_and_recommendations(result: dict, metadata: dict) -> tuple[list[str], list[str]]:
    """Construit les alertes (défauts) et recommandations à partir du résultat d'analyse."""
    alerts = []
    recommendations = []
    defects = result.get("defects", [])
    shelf_state = (result.get("shelf_state") or "UNKNOWN").upper()
    store_name = metadata.get("store_name") or metadata.get("store_id") or "Magasin"
    # Agréger les défauts par produit/condition pour éviter une liste "faussement répétitive"
    # (même objet observé sur plusieurs frames du même upload vidéo).
    grouped: dict[tuple[str, str], set[int]] = {}
    for d in defects:
        fruit = str(d.get("fruit_type") or d.get("type") or "Produit").strip()
        cond = str(d.get("condition") or d.get("quality") or "défaut").strip()
        frame = d.get("frame") or d.get("frame_id")
        key = (fruit, cond)
        grouped.setdefault(key, set())
        if isinstance(frame, int):
            grouped[key].add(frame)
        elif isinstance(frame, str) and frame.isdigit():
            grouped[key].add(int(frame))
    for (fruit, cond), frames in sorted(grouped.items(), key=lambda kv: (-len(kv[1]), kv[0][0], kv[0][1])):
        if frames:
            frame_list = ", ".join(str(x) for x in sorted(frames)[:6])
            more = "" if len(frames) <= 6 else ", ..."
            alerts.append(f"{fruit} — {cond} ({len(frames)} image(s): {frame_list}{more})")
        else:
            alerts.append(f"{fruit} — {cond}")
    if defects:
        # Ne pas répéter le nom du magasin ici (il apparaît déjà dans les alertes stock/niveau).
        recommendations.append(f"Vérifier ce rayon : {len(grouped)} type(s) de défaut(s), {len(defects)} observation(s).")
    if shelf_state == "EMPTY":
        alerts.append(f"Rayon vide détecté — {store_name}")
        recommendations.append("Réapprovisionner le rayon en urgence.")
    elif shelf_state == "LOW":
        alerts.append(f"Niveau de stock bas — {store_name}")
        recommendations.append("Planifier un réapprovisionnement.")
    if not recommendations and not alerts:
        recommendations.append("Aucune action requise pour le moment.")
    return alerts, recommendations


def _save_last_analysis(
    result: dict,
    metadata: dict,
    video_path: str,
    output_video_path: str | None,
) -> None:
    """Enregistre le résumé de la dernière analyse dans analysis_output (pour Revoir dernière vidéo)."""
    import json
    import shutil
    alerts, recommendations = _build_alerts_and_recommendations(result, metadata)
    # Copier la vidéo annotée dans analysis_output si elle existe
    last_video_name = "last_annotated.mp4"
    last_video_path = os.path.join(ANALYSIS_OUTPUT_DIR, last_video_name)
    if output_video_path and os.path.isfile(output_video_path):
        try:
            shutil.copy2(output_video_path, last_video_path)
        except OSError:
            pass
    payload = {
        "store_id": metadata.get("store_id"),
        "store_name": metadata.get("store_name"),
        "region_id": metadata.get("region_id"),
        "supplier_id": metadata.get("supplier_id"),
        "section_id": metadata.get("section_id"),
        "total_detections": result.get("total_detections", 0),
        "defects_count": len(result.get("defects", [])),
        "shelf_state": result.get("shelf_state"),
        "alerts": alerts,
        "recommendations": recommendations,
        "has_video": os.path.isfile(last_video_path),
        "video_filename": last_video_name,
    }
    try:
        with open(LAST_RESULT_JSON, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
    except OSError:
        pass
    # Envoyer vers BFF (MongoDB) pour que tout soit lié à la même structure
    _push_last_analysis_to_bff(payload)
    # Déclencher le pipeline AI Search → GPT-4o → MongoDB pour que le dashboard reflète les détections
    _trigger_pipeline_after_upload()


def _push_last_analysis_to_bff(payload: dict) -> None:
    """Envoie le dernier résultat au BFF pour enregistrement en MongoDB."""
    import urllib.request
    try:
        from config import BFF_BASE_URL
        bff_base = BFF_BASE_URL.rstrip("/")
    except ImportError:
        bff_base = os.getenv("BFF_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
    upload_api_base = os.getenv("UPLOAD_API_BASE_URL", "http://127.0.0.1:8502").rstrip("/")
    payload_send = dict(payload)
    if payload_send.get("has_video"):
        payload_send["visual_evidence_url"] = f"{upload_api_base}/analysis-output/video"
    payload_send["source"] = "upload"
    if "updatedAt" in payload_send:
        del payload_send["updatedAt"]
    try:
        req = urllib.request.Request(
            f"{bff_base}/api/bff/last-analysis",
            data=json.dumps(payload_send).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            if resp.status not in (200, 201):
                pass  # ignore
    except Exception:
        pass  # BFF optionnel


def _trigger_pipeline_after_upload() -> None:
    """Après upload, déclencher le pipeline AI Search → MongoDB (BFF) pour que le dashboard se mette à jour."""
    try:
        from config import BFF_BASE_URL
        bff_base = BFF_BASE_URL.rstrip("/")
    except ImportError:
        bff_base = os.getenv("BFF_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
    def _call():
        try:
            import time
            import urllib.request
            time.sleep(8)
            req = urllib.request.Request(
                f"{bff_base}/api/bff/admin/trigger-ingestion?limit=150",
                method="POST",
            )
            urllib.request.urlopen(req, timeout=30)
        except Exception:
            pass
    threading.Thread(target=_call, daemon=True).start()


def _save_upload(file: UploadFile) -> str:
    """Save uploaded file to UPLOAD_DIR; return absolute path."""
    ext = os.path.splitext(file.filename or "video")[1] or ".mp4"
    safe_name = re.sub(r"[^\w\-.]", "_", (file.filename or "video")[:80]).strip("_") or "video"
    base = f"{safe_name}_{uuid.uuid4().hex[:8]}"
    if not base.lower().endswith(ext.lower()):
        base += ext
    path = os.path.join(UPLOAD_DIR, base)
    with open(path, "wb") as f:
        while True:
            chunk = file.file.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)
    return os.path.abspath(path)


@app.post("/upload-video")
async def upload_video(
    file: UploadFile = File(...),
    store_id: str = Form(""),
    region_id: str = Form(""),
    supplier_id: str = Form(""),
    store_name: Optional[str] = Form(None),
    region_name: Optional[str] = Form(None),
    supplier_name: Optional[str] = Form(None),
    section_id: Optional[str] = Form(None),
):
    """
    Upload une vidéo et lance la détection IA (qualité fruits + état rayon).
    Résultats indexés dans Azure AI Search ; synchronisation MongoDB via pipeline.
    """
    if not file.filename or not file.filename.lower().endswith((".mp4", ".avi", ".mov", ".mpeg4", ".m4v")):
        raise HTTPException(status_code=400, detail="Format vidéo requis : MP4, AVI, MOV, MPEG4.")
    # Taille : vérifier après lecture si besoin (Streamlit limite 200 MB)
    video_path = None
    try:
        video_path = _save_upload(file)
        size_mb = os.path.getsize(video_path) / (1024 * 1024)
        if size_mb > MAX_FILE_MB:
            os.remove(video_path)
            raise HTTPException(status_code=400, detail=f"Fichier trop volumineux (max {MAX_FILE_MB} MB).")
        metadata = {
            "store_id": store_id or "",
            "region_id": region_id or "",
            "supplier_id": supplier_id or "",
            "store_name": store_name or store_id or "",
            "region_name": region_name or region_id or "",
            "supplier_name": supplier_name or supplier_id or "",
            "section_id": section_id or "",
        }
        from azurevision import process_video_hybrid
        result = process_video_hybrid(
            video_path,
            output_dir=os.path.join(_SCRIPT_DIR, "hybrid_output"),
            metadata=metadata,
        )
        if result.get("success"):
            alerts, recommendations = _build_alerts_and_recommendations(result, metadata)
            out_video = result.get("video_path")
            # Si dernier frame bien rempli (nombreuses détections) mais shelf_state inconnu, considérer FULL
            shelf_state = (result.get("shelf_state") or "").strip().upper() or "UNKNOWN"
            total_det = result.get("total_detections") or 0
            if shelf_state == "UNKNOWN" and total_det >= 6:
                shelf_state = "FULL"
            result_for_save = {**result, "shelf_state": shelf_state}
            _save_last_analysis(result_for_save, metadata, video_path, out_video)
            last_video = os.path.join(ANALYSIS_OUTPUT_DIR, "last_annotated.mp4")
            has_video = os.path.isfile(last_video) and os.path.getsize(last_video) > 0
            return {
                "success": True,
                "detail": f"{result.get('total_detections', 0)} détections, {len(result.get('defects', []))} défauts. Les données mettent à jour la carte, les KPIs et les alertes.",
                "total_detections": result.get("total_detections"),
                "defects_count": len(result.get("defects", [])),
                "output_dir": result.get("output_dir"),
                "stock_level": shelf_state,
                "shelf_state": shelf_state,
                "alerts": alerts,
                "recommendations": recommendations,
                "visual_evidence_url": "/analysis-output/video" if has_video else None,
                "has_video": has_video,
            }
        return {
            "success": False,
            "detail": result.get("error", "Échec de l'analyse."),
            "error": result.get("error"),
        }
    except HTTPException:
        raise
    except Exception as e:
        if video_path and os.path.isfile(video_path):
            try:
                os.remove(video_path)
            except OSError:
                pass
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/last-analysis")
def last_analysis():
    """Dernière analyse (pour Revoir la dernière vidéo / preuve visuelle)."""
    import json
    if not os.path.isfile(LAST_RESULT_JSON):
        return {"has_result": False, "message": "Aucune analyse récente."}
    try:
        with open(LAST_RESULT_JSON, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {"has_result": False, "message": "Résultat indisponible."}
    data["has_result"] = True
    video_path = os.path.join(ANALYSIS_OUTPUT_DIR, data.get("video_filename", "last_annotated.mp4"))
    data["visual_evidence_url"] = "/analysis-output/video" if os.path.isfile(video_path) else None
    return data


@app.get("/analysis-output/video")
def serve_last_video():
    """Vidéo annotée de la dernière analyse (preuve visuelle)."""
    path = os.path.join(ANALYSIS_OUTPUT_DIR, "last_annotated.mp4")
    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="Vidéo non disponible.")
    response = FileResponse(path, media_type="video/mp4", filename="last_annotated.mp4")
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    return response


@app.get("/health")
def health():
    """Health check for monitoring and tests."""
    return {"status": "ok", "service": "upload-video"}


# Swagger UI: http://127.0.0.1:8502/docs  (test POST /upload-video from browser)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8502)
