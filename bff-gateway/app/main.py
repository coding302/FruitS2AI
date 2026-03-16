"""
QFruit BFF Gateway — FastAPI Application

Single entry point serving 13 screen GET endpoints + 3 mutation POST endpoints.
Données de référence (magasins, régions, fournisseurs, sections) : source = MongoDB (le BFF les expose).
Au démarrage : synchronisation automatique des données statiques (contrat OpenAPI) vers MongoDB si MONGODB_URI est défini.
Run:
    uvicorn app.main:app --reload --port 8000
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# Charger .env depuis bff-gateway/ ou la racine du projet
for _path in (os.path.join(os.path.dirname(__file__), "..", ".env"), os.path.join(os.path.dirname(__file__), "..", "..", ".env")):
    _f = os.path.abspath(_path)
    if os.path.isfile(_f):
        try:
            from dotenv import load_dotenv
            load_dotenv(_f)
        except ImportError:
            pass
        break

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import executive, stores, quality, alerts, managers, reports, reference, sync, admin_reference


def _ensure_static_data_in_mongodb() -> None:
    """Run sync_contract_to_mongodb so all static data (contract examples, store status) is stored in MongoDB."""
    root = Path(__file__).resolve().parents[2]
    sync_script = root / "sync_contract_to_mongodb.py"
    if not sync_script.exists() or not os.getenv("MONGODB_URI"):
        return
    try:
        import subprocess
        r = subprocess.run(
            [sys.executable, str(sync_script)],
            cwd=str(root),
            capture_output=True,
            timeout=120,
        )
        if r.returncode == 0:
            print("[BFF] Static data synced to MongoDB (contract → stores, kpis, view_cache).")
        else:
            print("[BFF] Static sync warning:", r.stderr.decode("utf-8", errors="replace")[:500])
    except Exception as e:
        print("[BFF] Static sync skip:", e)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """On startup: auto-store static data in MongoDB. On shutdown: nothing."""
    if os.getenv("MONGODB_URI"):
        import asyncio
        await asyncio.to_thread(_ensure_static_data_in_mongodb)
    yield


# ── App creation ──

app = FastAPI(
    lifespan=lifespan,
    title="QFruit BFF Gateway",
    description=(
        "Backend-for-Frontend API serving the QFruit Executive Dashboard Suite.\n\n"
        "• 13 screen endpoints (GET) — one call per Angular screen\n"
        "• 3 mutation endpoints (POST) — alert actions, assignments, report generation\n\n"
        "In **stub mode** (default), all GET endpoints return the example data "
        "defined in the OpenAPI contract (`api-contracts/executive-bff-api.yaml`)."
    ),
    version="3.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS — allow the Angular dev server ──

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",    # Angular dev
        "http://localhost:5173",    # Vite dev (if used)
        "http://127.0.0.1:4200",
        "http://localhost:5500",    # Live Server / HTML mockups
        "http://127.0.0.1:5500",
        "null",                     # file:// HTML mockups
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register routers ──

app.include_router(executive.router)
app.include_router(stores.router)
app.include_router(quality.router)
app.include_router(alerts.router)
app.include_router(managers.router)
app.include_router(reports.router)
app.include_router(reference.router)
app.include_router(sync.router)
app.include_router(admin_reference.router)


# ── Health check ──

@app.get("/health", tags=["System"])
async def health_check():
    import os
    mode = "real" if os.getenv("USE_REAL_DATA") == "1" else "stub"
    return {"status": "ok", "mode": mode, "version": "3.0.0"}
