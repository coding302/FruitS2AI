# QFruit BFF Gateway

**Backend-for-Frontend** API serving the QFruit Executive Dashboard Suite.  
Built with **FastAPI** + **Pydantic v2**, with models auto-generated from the OpenAPI contract.

---

## Backend Team Integration Guide

### Context

The YAML contract (`api-contracts/executive-bff-api.yaml`) is the **single source of truth** shared with the Angular frontend team. Before writing any business logic, understand the current state:

- All 16 endpoints exist and return **stub data** directly from the YAML examples
- Pydantic models are **auto-generated** from the YAML schemas � never edit them by hand
- The Angular app uses the same YAML to generate its TypeScript types and MSW mocks � frontend and backend stay in sync automatically

---

### Day 1 � Get running

```powershell
cd bff-gateway
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/generate_models.py    # generate Pydantic models from YAML
uvicorn app.main:app --reload --port 8000
```

Verify: open http://localhost:8000/docs � all 16 endpoints are listed and testable.

---

### When the YAML contract changes

```powershell
# Regenerate Pydantic models (new schemas -> new Python classes)
python scripts/generate_models.py

# The server picks up updated example data automatically on next restart
# (--reload handles this during development)
```

If a **new endpoint** was added to the YAML, also add a stub in the matching router file:

```python
# e.g. in app/routers/stores.py
@router.get("/new-screen")
async def new_screen():
    return get_example("getNewScreen")   # operationId from YAML
```

---

### Replacing a stub with real logic

Replace stubs endpoint by endpoint as real services are ready � the rest keep working independently:

```python
# Before (stub)
@router.get("/executive-dashboard")
async def executive_dashboard():
    return get_example("getExecutiveDashboard")

# After (real)
@router.get("/executive-dashboard")
async def executive_dashboard(cosmos: CosmosService = Depends(get_cosmos)):
    stores   = await cosmos.get_stores_overview()
    kpis     = await cosmos.get_executive_kpis()
    statuses = await cosmos.get_store_statuses()
    return {"stores": stores, "kpis": kpis, "storeStatuses": statuses,
            "lastUpdated": datetime.utcnow().isoformat()}
```

The Pydantic models in `app/models/generated.py` are ready as type hints and for response validation.

---

## Available Endpoints

| Method | Path | OperationId | Description |
|--------|------|-------------|-------------|
| GET | `/api/bff/executive-dashboard` | `getExecutiveDashboard` | Main dashboard (map, KPIs, cards) |
| GET | `/api/bff/critical-issues` | `getCriticalIssues` | Active critical alerts |
| GET | `/api/bff/store-drill-down/{storeId}` | `getStoreDrillDown` | Store stock analysis |
| GET | `/api/bff/quality-drill-down/{storeId}` | `getQualityDrillDown` | Store quality analysis |
| GET | `/api/bff/regional-overview` | `getRegionalOverview` | Regional performance |
| GET | `/api/bff/store-performance` | `getStorePerformance` | Store ranking table |
| GET | `/api/bff/alert-management` | `getAlertManagement` | Full alert management |
| GET | `/api/bff/manager-performance` | `getManagerPerformance` | Manager comparison |
| GET | `/api/bff/quality-breakdown` | `getQualityBreakdown` | Quality rankings |
| GET | `/api/bff/stock-breakdown` | `getStockBreakdown` | Stock density rankings |
| GET | `/api/bff/trends-forecast` | `getTrendsForecast` | Trends & demand forecast |
| GET | `/api/bff/business-reports` | `getBusinessReports` | Impact stories & savings |
| GET | `/api/bff/best-practices` | `getBestPractices` | AI-detected best practices |
| POST | `/api/bff/alerts/{alertId}/actions` | `executeAlertAction` | Execute alert action |
| POST | `/api/bff/alerts/{alertId}/assign` | `assignAlert` | Assign alert to user |
| POST | `/api/bff/reports/generate` | `generateReport` | Generate PDF report |
| GET | `/health` | - | Health check |

---

## API Documentation (auto-generated)

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

---

## Project Structure

```
bff-gateway/
    app/
        main.py                # FastAPI app, CORS config, router registration
        models/
            generated.py       # Auto-generated Pydantic v2 models (49 schemas) -- DO NOT EDIT
        routers/
            executive.py       # Dashboard + Regional overview
            stores.py          # Store drill-down, performance, stock breakdown
            quality.py         # Quality drill-down, quality breakdown
            alerts.py          # Critical issues, alert management, mutations
            managers.py        # Manager performance
            reports.py         # Trends, business reports, best practices, generate
        examples/
            loader.py          # Reads YAML examples at startup, serves as stub responses
    scripts/
        generate_models.py     # Regenerate Pydantic models from YAML
    requirements.txt
    README.md
```

---

## Connecting to the Angular Frontend

The BFF Gateway runs on port **8000**. To connect from the Angular dev server (port 4200):

**Option A - Angular proxy** (recommended for dev): create `proxy.conf.json` in the Angular project:

```json
{
  "/api/bff": {
    "target": "http://localhost:8000",
    "secure": false,
    "changeOrigin": true
  }
}
```

Then: `ng serve --proxy-config proxy.conf.json`

**Option B - Direct CORS**: already configured. Update Angular `environment.ts` to point to `http://localhost:8000`.

---

## Key Commands

| Command | Purpose |
|---------|---------|
| `uvicorn app.main:app --reload --port 8000` | Start dev server with hot reload |
| `python scripts/generate_models.py` | Regenerate Pydantic models from YAML |
| `pip install -r requirements.txt` | Install/update dependencies |
| `Invoke-RestMethod http://localhost:8000/health` | Health check (PowerShell) |
