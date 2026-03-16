# QFruit BFF Gateway - Architecture Complète

## 📐 Vue d'ensemble

```
┌─────────────────────────────────────────────────────────────┐
│ FRONTEND ANGULAR (13 écrans)                               │
│ - executive-dashboard.html                                 │
│ - regional-overview.html                                   │
│ - store-drill-down.html                                    │
│ - quality-drill-down.html                                  │
│ - ... (9 autres screens)                                   │
└──────────────────┬──────────────────────────────────────────┘
                   │ HTTP/REST (GET + POST)
                   │
┌──────────────────▼──────────────────────────────────────────┐
│ BFF GATEWAY (FastAPI)                                      │
│ /api/bff/* endpoints                                        │
│ - Routers: executive, stores, quality, alerts, reports     │
│ - Services: cosmos, video, aisearch, gpt                   │
│ - Utils: i18n, validation, error handling                  │
│ - Middleware: auth, logging, rate limiting                 │
└──────────────────┬──────────────────────────────────────────┘
         ┌─────────┼─────────────────┬──────────────┐
         │         │                 │              │
┌────────▼────┐ ┌─▼──────────┐ ┌───▼──────┐ ┌───▼──────────┐
│   Cosmos DB │ │ AI Search  │ │   GPT-4  │ │ Azure Vision │
│   (NoSQL)   │ │  + Vector  │ │  (LLM)   │ │  + OCR       │
└─────────────┘ └────────────┘ └──────────┘ └──────────────┘
```

## 🗄️ Cosmos DB Container Layout

| Container | Partition Key | Purpose |
|-----------|--------------|---------|
| `stores` | `/storeId` | Store metadata + live metrics |
| `sections` | `/storeId` | Per-section inventory + quality |
| `shelf_history` | `/storeId` | Time-series density (5-min readings) |
| `quality_history` | `/storeId` | Time-series spoilage + defects |
| `detections` | `/storeId` | Individual AI vision results |
| `video_metadata` | `/videoId` | Video upload info (timestamp, location, etc.) |
| `alerts` | `/storeId` | Active + historical alerts |
| `recommendations` | `/storeId` | AI-generated action recommendations |
| `kpis` | `/type` | Aggregated snapshots (global, regional) |
| `regions` | `/regionId` | Regional overview + managers |
| `managers` | `/managerId` | Manager profile + performance |
| `suppliers` | `/supplierId` | Supplier quality metrics |
| `best_practices` | `/region` | AI-validated best practices |
| `impact_stories` | `/storyId` | Before/after intervention narratives |
| `settings` | `/settingType` | App config (notifications, thresholds) |

## 📁 Project Structure

```
bff-gateway/
├── app/
│   ├── main.py                          # FastAPI app + middleware setup
│   ├── config.py                        # Environment variables + secrets
│   │
│   ├── routers/                         # 13 BFF endpoint groups
│   │   ├── __init__.py
│   │   ├── executive.py                 # Dashboard + Regional
│   │   ├── stores.py                    # Store drill-down + performance
│   │   ├── quality.py                   # Quality drill-down + analysis
│   │   ├── alerts.py                    # Alert management + actions
│   │   ├── managers.py                  # Manager performance
│   │   ├── reports.py                   # Business reports + trends
│   │   └── mutations.py                 # POST endpoints (actions, uploads)
│   │
│   ├── services/                        # Business logic layer
│   │   ├── __init__.py
│   │   ├── cosmos.py                    # Azure Cosmos DB (NoSQL queries)
│   │   ├── video.py                     # Video upload + processing
│   │   ├── aisearch.py                  # Azure AI Search (vector + hybrid)
│   │   ├── gpt.py                       # GPT-4 data generation + analysis
│   │   └── vision.py                    # Azure Vision API (OCR)
│   │
│   ├── models/                          # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── generated.py                 # Auto-generated from YAML (49 schemas)
│   │   ├── video.py                     # Video + metadata models
│   │   ├── requests.py                  # Request DTOs
│   │   └── responses.py                 # Response DTOs
│   │
│   ├── utils/                           # Helpers
│   │   ├── __init__.py
│   │   ├── i18n.py                      # Locale extraction
│   │   ├── validation.py                # Input validation rules
│   │   ├── errors.py                    # Custom exceptions
│   │   ├── logging.py                   # Structured logging
│   │   └── cache.py                     # Redis caching decorator
│   │
│   ├── middleware/                      # HTTP middleware
│   │   ├── __init__.py
│   │   ├── auth.py                      # JWT + Azure AD
│   │   ├── logging.py                   # Request/response logging
│   │   └── rate_limit.py                # Per-user rate limiting
│   │
│   ├── examples/                        # Stub data for development
│   │   ├── loader.py
│   │   └── *.json                       # Example responses
│   │
│   └── __init__.py
│
├── tests/                               # Unit + integration tests
│   ├── conftest.py
│   ├── test_executive.py
│   ├── test_video_upload.py
│   └── ...
│
├── requirements.txt                     # Dependencies
├── .env.example                         # Environment template
├── .env.prod                           # Production secrets (git-ignored)
├── main.py                             # Entry point (uvicorn)
└── ARCHITECTURE.md                     # This file
```

## 🔄 Data Flow - Upload Vidéo avec Métadonnées

### 1️⃣ Frontend (Angular)
```typescript
// Video upload avec métadonnées
const formData = new FormData();
formData.append('file', videoFile);
formData.append('storeId', 'rabat-cv');
formData.append('location', 'Rayon 5 - Fruits');
formData.append('timestamp', new Date().toISOString());

POST /api/bff/uploads/video → 201 Created {videoId, processedAt}
```

### 2️⃣ BFF Gateway (routers/mutations.py)
```
POST /api/bff/uploads/video
  │
  ├─→ VideoService.validate()
  │   ├─ Vérifier format (MP4, .avi, etc.)
  │   ├─ Vérifier taille (<500MB)
  │   └─ Vérifier storeId + location
  │
  ├─→ VideoService.upload_to_azure_blob()
  │   └─ Sauver vidéo dans Azure Blob Storage
  │
  ├─→ VideoService.extract_frames()
  │   ├─ Décoder vidéo
  │   ├─ Extraire frames chaque 5s
  │   └─ Envoyer à Azure Vision API
  │
  ├─→ VisionService.detect_objects()
  │   ├─ Détecter fruits + inventory
  │   ├─ Calculer density (%)
  │   └─ Détecter defects/spoilage
  │
  ├─→ CosmosService.save_video_metadata()
  │   └─ Cosmos DB container: video_metadata
  │       {
  │           id: "vid-2026-0304-001",
  │           videoId: <guid>,
  │           storeId: "rabat-cv",
  │           location: {
  │               zone: "Rayon 5",
  │               section: "Fruits",
  │               coordinates: {lat, lng}
  │           },
  │           uploadedAt: "2026-03-04T...",
  │           duration: 300,
  │           processingStatus: "completed",
  │           insights: {
  │               avgDensity: 78.5,
  │               defectCount: 3,
  │               keyFrameIndex: [0, 5, 10, ...],
  │               AI_confidence: 0.92
  │           }
  │       }
  │
  ├─→ GPTService.generate_insights()
  │   ├─ Analyser frames + détections
  │   ├─ Générer recommendations
  │   └─ Évaluer qualité
  │
  ├─→ AISearchService.index_video()
  │   ├─ Insérer métadonnées + vector embedding
  │   └─ Rendre searchable par location, store, time
  │
  └─→ Response 201
      {
          "videoId": "vid-2026-0304-001",
          "processedAt": "2026-03-04T...",
          "detectionsSummary": {
              "totalItems": 145,
              "defectsFound": 3,
              "avgDensity": 78.5
          },
          "nextReview": "2026-03-04T15:30:00Z"
      }
```

### 3️⃣ Cosmos DB + AI Search (Pendant traitement)
- **Cosmos**: Métadonnées video + détections sauvegardées
- **AI Search**: Indexation vectorielle pour recherche semantic

### 4️⃣ Frontend - Accès aux données
```
GET /api/bff/store-drill-down/rabat-cv?period=24h
  │
  ├─→ CosmosService.query_density_history()
  │   └─ Inclure lecture depuis shelf_history + video_metadata
  │
  └─→ Response
      {
          "densityTrend": [
              {ts, density: 78.5, source: "video", videoId: "..."},
              {ts, density: 82.1, source: "sensor"},
              ...
          ]
      }
```

## 🎯 Core Services

### A. CosmosService (`services/cosmos.py`)
```python
class CosmosService:
    async def query_stores_overview() → list[StoreOverview]
    async def query_store_statuses() → list[StoreStatusDetail]
    async def get_store(store_id) → StoreDetail
    async def query_density_history(store_id, period="24h") → list[DensityPoint]
    async def query_quality_history(store_id, period="30d") → list[QualityTrendPoint]
    async def query_video_metadata(store_id, location=None) → list[VideoMetadata]
    async def save_video_metadata(video: VideoMetadata) → VideoMetadata
    async def query_detections(store_id, filter_type="all") → list[Detection]
    async def insert_alert(alert: Alert) → Alert
    async def query_regional_kpis() → RegionalKPIs
    # ... 20+ query methods
```

### B. VideoService (`services/video.py`)
```python
class VideoService:
    async def validate(file: UploadFile, metadata: VideoMetadata)
    async def upload_to_blob(file: UploadFile, storeId: str) → str (url)
    async def extract_frames(video_path: str) → list[numpy.ndarray]
    async def process_video_async(videoId: str, frames: list)
    # Envoie frames à VisionService + GPTService en background
```

### C. AISearchService (`services/aisearch.py`)
```python
class AISearchService:
    async def index_video_metadata(metadata: VideoMetadata)
    async def search_by_location(storeId, zone) → list[VideoMetadata]
    async def semantic_search(query: str) → list[SearchResult]
    async def vector_search(embedding: list[float]) → list[VideoMetadata]
    # Hybrid search: metadata filters + vector similarity
```

### D. GPTService (`services/gpt.py`)
```python
class GPTService:
    async def analyze_detections(frames, detections) → Insights
    async def generate_recommendations(store_data) → list[Recommendation]
    async def assess_quality(detections) → QualityScore
    async def summarize_trend(time_series) → str (per locale)
    # Uses GPT-4 vision + text APIs
```

## 🛡️ Validation + Error Handling

### Input Validation (utils/validation.py)
```python
# Pydantic + custom validators
class VideoUploadRequest(BaseModel):
    storeId: str = Field(..., min_length=3, max_length=20)
    location: str = Field(..., min_length=5)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    @field_validator('storeId')
    def storeId_must_exist(cls, v):
        # Check Cosmos DB existence
        pass
```

### Error Handling (utils/errors.py)
```python
class QFruitException(Exception):
    status_code: int
    detail: str
    
class VideoProcessingError(QFruitException):
    status_code = 422

class CosmosQueryError(QFruitException):
    status_code = 503
    # Auto-log + metrics increment
```

## 🌐 API Response Format

**Tous les endpoints:**
```json
{
    "success": true,
    "data": {...},
    "timestamp": "2026-03-04T...",
    "language": "fr",
    "version": "3.0.0"
}
```

**Erreurs:**
```json
{
    "success": false,
    "error": {
        "code": "COSMOS_QUERY_TIMEOUT",
        "message": "La requête a dépassé le délai d'attente",
        "details": {...}
    },
    "timestamp": "2026-03-04T..."
}
```

## 🔐 Security

- **Auth**: Azure AD + JWT via middleware/auth.py
- **Validation**: Pydantic models + custom rules
- **Logging**: Structured logging (type, user_id, store_id, timestamp)
- **Rate Limiting**: Per-user limits (Redis-backed)
- **CORS**: Frontend domain whitelist only

## 📊 Monitoring + Metrics

- **Request/Response**: Middleware log timing + status
- **Video Processing**: Async task queue monitoring
- **Cosmos Latency**: Per-container metrics
- **AI Search**: Query performance + recall metrics
- **GPT Cost**: Token usage tracking per endpoint

## 🧪 Testing Strategy

```
tests/
├── unit/
│   ├── test_validation.py
│   ├── test_i18n.py
│   └── test_errors.py
├── integration/
│   ├── test_cosmos_queries.py
│   ├── test_video_upload.py
│   └── test_aisearch.py
└── e2e/
    └── test_executive_dashboard.py
```

## 🚀 Deployment

```bash
# Local dev
uvicorn app.main:app --reload --port 8000

# Azure Container Instances
az container create \
    --resource-group mygroup \
    --image qfruit-bff:latest \
    --environment-variables COSMOS_ENDPOINT="..." \
    --ports 8000

# Scaling: Azure Container Apps with auto-scaling on CPU/memory
```

## 📝 Next Steps

1. ✅ Implémenter CosmosService (database queries)
2. ✅ Implémenter VideoService (upload + processing)
3. ✅ Implémenter AISearchService (indexing + search)
4. ✅ Implémenter GPTService (analysis + generation)
5. ✅ Compléter tous les routers (13 screens)
6. ✅ Ajouter middleware (auth, logging, rate limit)
7. ✅ Ajouter tests (unit + integration)
8. ✅ Déployer sur Azure
