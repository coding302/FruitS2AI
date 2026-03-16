import os
import pandas as pd
import uuid
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import SearchIndex, SearchField, SearchFieldDataType
from config import (
    SEARCH_ENDPOINT,
    SEARCH_API_KEY,
    SEARCH_INDEX_NAME
)

# ============================================================
# INDEX SCHEMA — must match document fields (API 2025-09-01: use fruit_type, not 'type')
# ============================================================

def _index_client():
    return SearchIndexClient(
        endpoint=SEARCH_ENDPOINT,
        credential=AzureKeyCredential(SEARCH_API_KEY)
    )


def delete_index():
    """Delete the index if it exists (required when schema must change)."""
    client = _index_client()
    try:
        client.delete_index(SEARCH_INDEX_NAME)
        print(f"Deleted index '{SEARCH_INDEX_NAME}'.")
        return True
    except Exception as e:
        if "404" in str(e) or "not found" in str(e).lower():
            print(f"Index '{SEARCH_INDEX_NAME}' did not exist.")
            return True
        print(f"Error deleting index: {e}")
        return False


def ensure_index(force_create=False):
    """Create the index with extended schema for BFF API constraint (13 screens)."""
    index_client = _index_client()
    if not force_create:
        try:
            index_client.get_index(SEARCH_INDEX_NAME)
            print(f"Index '{SEARCH_INDEX_NAME}' already exists.")
            return
        except Exception:
            pass
    
    fields = [
        # ═══════════════════════════════════════════════════════════════════════
        # CORE DETECTION FIELDS (from vision API)
        # ═══════════════════════════════════════════════════════════════════════
        SearchField(name="id", type=SearchFieldDataType.String, key=True),
        SearchField(name="detection_id", type=SearchFieldDataType.String, sortable=True, filterable=True),
        SearchField(name="timestamp", type=SearchFieldDataType.DateTimeOffset, sortable=True, filterable=True),
        SearchField(name="fruit_type", type=SearchFieldDataType.String, filterable=True, facetable=True, sortable=True),
        SearchField(name="quality", type=SearchFieldDataType.String, filterable=True, facetable=True, sortable=True),
        SearchField(name="ml_confidence", type=SearchFieldDataType.Double, filterable=True, sortable=True),
        SearchField(name="ml_prediction", type=SearchFieldDataType.String, searchable=True),
        
        # ═══════════════════════════════════════════════════════════════════════
        # LOCATION/STORE CONTEXT (screens: executive, drill-down, store-performance, regional)
        # ═══════════════════════════════════════════════════════════════════════
        SearchField(name="store_id", type=SearchFieldDataType.String, filterable=True, facetable=True, sortable=True),
        SearchField(name="store_name", type=SearchFieldDataType.String, searchable=True, filterable=True),
        SearchField(name="region_id", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SearchField(name="region_name", type=SearchFieldDataType.String, searchable=True, filterable=True),
        SearchField(name="section_id", type=SearchFieldDataType.String, filterable=True, sortable=True),
        SearchField(name="section_name", type=SearchFieldDataType.String, searchable=True),
        
        # ═══════════════════════════════════════════════════════════════════════
        # TEMPORAL AGGREGATION (for trends, forecasts, reporting)
        # ═══════════════════════════════════════════════════════════════════════
        SearchField(name="date", type=SearchFieldDataType.String, filterable=True, sortable=True),  # YYYY-MM-DD
        SearchField(name="hour", type=SearchFieldDataType.Int32, filterable=True, sortable=True),    # 0-23
        SearchField(name="week", type=SearchFieldDataType.Int32, filterable=True, sortable=True),    # week number
        SearchField(name="month", type=SearchFieldDataType.String, filterable=True, sortable=True),  # YYYY-MM
        
        # ═══════════════════════════════════════════════════════════════════════
        # QUALITY METRICS (quality breakdown, spoilage trends, drill-down)
        # ═══════════════════════════════════════════════════════════════════════
        SearchField(name="quality_distribution_fresh_pct", type=SearchFieldDataType.Double, filterable=True, sortable=True),
        SearchField(name="quality_distribution_bruised_pct", type=SearchFieldDataType.Double, filterable=True, sortable=True),
        SearchField(name="quality_distribution_rotten_pct", type=SearchFieldDataType.Double, filterable=True, sortable=True),
        SearchField(name="quality_distribution_moldy_pct", type=SearchFieldDataType.Double, filterable=True, sortable=True),
        SearchField(name="spoilage_rate", type=SearchFieldDataType.Double, filterable=True, sortable=True),
        SearchField(name="quality_score", type=SearchFieldDataType.Double, filterable=True, sortable=True),  # 0-100
        
        # ═══════════════════════════════════════════════════════════════════════
        # STOCK DENSITY (stock breakdown, trends, store drill-down)
        # ═══════════════════════════════════════════════════════════════════════
        SearchField(name="density_pct", type=SearchFieldDataType.Double, filterable=True, sortable=True),
        SearchField(name="density_state", type=SearchFieldDataType.String, filterable=True, facetable=True),  # FULL|LOW|EMPTY
        SearchField(name="empty_zones_count", type=SearchFieldDataType.Int32, filterable=True, sortable=True),
        
        # ═══════════════════════════════════════════════════════════════════════
        # ALERT & MANAGEMENT (alert management, critical issues, manager performance)
        # ═══════════════════════════════════════════════════════════════════════
        SearchField(name="alert_id", type=SearchFieldDataType.String, filterable=True, sortable=True),
        SearchField(name="alert_severity", type=SearchFieldDataType.String, filterable=True, facetable=True),  # critical|warning|info
        SearchField(name="alert_type", type=SearchFieldDataType.String, filterable=True, facetable=True),      # quality|shelf_empty|shelf_low
        SearchField(name="manager_id", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SearchField(name="manager_name", type=SearchFieldDataType.String, searchable=True, filterable=True),
        SearchField(name="response_time_minutes", type=SearchFieldDataType.Double, filterable=True, sortable=True),
        
        # ═══════════════════════════════════════════════════════════════════════
        # SUPPLY & PERFORMANCE (quality drill-down, best practices)
        # ═══════════════════════════════════════════════════════════════════════
        SearchField(name="supplier_id", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SearchField(name="supplier_name", type=SearchFieldDataType.String, searchable=True, filterable=True),
        SearchField(name="supplier_quality_rating", type=SearchFieldDataType.Double, filterable=True, sortable=True),
        
        # ═══════════════════════════════════════════════════════════════════════
        # INTERVENTION & IMPACT (business reports, best practices, trends)
        # ═══════════════════════════════════════════════════════════════════════
        SearchField(name="intervention_type", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SearchField(name="intervention_id", type=SearchFieldDataType.String, filterable=True),
        SearchField(name="financial_impact_amount", type=SearchFieldDataType.Double, filterable=True, sortable=True),  # MAD
        SearchField(name="financial_impact_type", type=SearchFieldDataType.String, filterable=True, facetable=True),   # savings|cost
        SearchField(name="correlation_score", type=SearchFieldDataType.Double, filterable=True, sortable=True),        # 0-1
        
        # ═══════════════════════════════════════════════════════════════════════
        # DETECTIONS & PREDICTIONS (AI insights, analysis)
        # ═══════════════════════════════════════════════════════════════════════
        SearchField(name="detection_count", type=SearchFieldDataType.Int32, filterable=True, sortable=True),
        SearchField(name="ai_insight_type", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SearchField(name="recommendation_confidence", type=SearchFieldDataType.Double, filterable=True, sortable=True),
        
        # ═══════════════════════════════════════════════════════════════════════
        # STORAGE & TRACKING (all)
        # ═══════════════════════════════════════════════════════════════════════
        SearchField(name="image_path", type=SearchFieldDataType.String),
        SearchField(name="video_path", type=SearchFieldDataType.String),
        SearchField(name="metadata_storage_name", type=SearchFieldDataType.String),
        SearchField(name="metadata_storage_path", type=SearchFieldDataType.String),
        
        # ═══════════════════════════════════════════════════════════════════════
        # FULL-TEXT SEARCH (all screens)
        # ═══════════════════════════════════════════════════════════════════════
        SearchField(name="text", type=SearchFieldDataType.String, searchable=True),  # combined text for search
    ]
    
    index = SearchIndex(name=SEARCH_INDEX_NAME, fields=fields)
    index_client.create_index(index)
    print(f"✅ Created index '{SEARCH_INDEX_NAME}' with {len(fields)} fields.")
    print(f"   Supports: 13 BFF screens + AI Search integration")


def recreate_index():
    """Delete existing index and create it again with fruit_type schema. Use when schema is outdated."""
    delete_index()
    ensure_index(force_create=True)

# ============================================================
# DATA UPLOAD
# ============================================================

def _to_azure_datetime(dt):
    """Convert datetime to ISO 8601 string with Z suffix for Azure AI Search Edm.DateTimeOffset."""
    if dt is None:
        return None
    s = dt.isoformat()
    if s.endswith("Z") or "+" in s or (len(s) > 10 and s[-3] == ":"):
        return s
    return s + "Z"


def upload_results(xlsx_path):
    if not os.path.exists(xlsx_path):
        print(f"❌ Results file not found: {xlsx_path}")
        return
        
    df = pd.read_excel(xlsx_path)
    ensure_index(force_create=False)
    search_client = SearchClient(endpoint=SEARCH_ENDPOINT, index_name=SEARCH_INDEX_NAME, credential=AzureKeyCredential(SEARCH_API_KEY))
    
    documents = []
    print(f"Mapping {len(df)} rows to expanded BFF index schema...")
    
    from datetime import datetime
    now = datetime.utcnow()
    
    # Use 'fruit_type' (API 2025-09-01 rejects reserved property name 'type')
    # store_name / region_name from Excel (metadata upload) so Azure AI Search shows magasin name, not "001"/"003"
    for idx, row in df.iterrows():
        fruit = str(row.get("type", row.get("fruit_type", "Unknown")))
        quality = str(row.get("quality", "Unknown"))
        store_id = str(row.get("store_id", f"STORE-{idx % 6 + 1:02d}"))
        region_id = str(row.get("region_id", f"REGION-{(idx % 3) + 1:02d}"))
        store_name = (row.get("store_name") or row.get("storeName") or "")
        if hasattr(store_name, "strip"):
            store_name = str(store_name).strip()
        else:
            store_name = str(store_name) if store_name else ""
        if not store_name:
            store_name = f"Store {store_id.split('-')[-1]}"
        region_name = (row.get("region_name") or row.get("regionName") or "")
        if hasattr(region_name, "strip"):
            region_name = str(region_name).strip()
        else:
            region_name = str(region_name) if region_name else ""
        if not region_name:
            region_name = f"Region {region_id.split('-')[-1]}"
        section_id = str(row.get("section_id", "")).strip() or f"SECTION-{(idx % 5) + 1:02d}"
        section_name = (row.get("section_name") or row.get("sectionName") or "")
        if hasattr(section_name, "strip"):
            section_name = str(section_name).strip()
        if not section_name:
            section_name = ["Fresh Produce", "Organic", "Premium", "Discount", "Self-Service"][idx % 5]
        
        # Calculate quality distribution (example: based on quality value)
        quality_dist = {
            "fresh": 70.0 if "Fresh" in quality else 30.0,
            "bruised": 15.0 if "Bruised" in quality else 5.0,
            "rotten": 10.0 if "Rotten" in quality else 2.0,
            "moldy": 5.0 if "Moldy" in quality else 3.0,
        }
        
        # Normalize to sum to 100
        total = sum(quality_dist.values())
        quality_dist = {k: (v / total) * 100 for k, v in quality_dist.items()}
        
        doc = {
            # Core detection fields
            "id": str(uuid.uuid4()),
            "detection_id": f"DET-{idx:06d}",
            "timestamp": _to_azure_datetime(now),
            "fruit_type": fruit,
            "quality": quality,
            "ml_confidence": float(row.get("confidence", row.get("ml_confidence", 0.75))),
            "ml_prediction": f"{fruit} - {quality}",
            
            # Location context (nom du magasin / région depuis upload, pas "001"/"003")
            "store_id": store_id,
            "store_name": store_name,
            "region_id": region_id,
            "region_name": region_name,
            "section_id": section_id,
            "section_name": section_name,
            
            # Temporal
            "date": now.strftime("%Y-%m-%d"),
            "hour": now.hour,
            "week": now.isocalendar()[1],
            "month": now.strftime("%Y-%m"),
            
            # Quality metrics
            "quality_distribution_fresh_pct": quality_dist["fresh"],
            "quality_distribution_bruised_pct": quality_dist["bruised"],
            "quality_distribution_rotten_pct": quality_dist["rotten"],
            "quality_distribution_moldy_pct": quality_dist["moldy"],
            "spoilage_rate": quality_dist["rotten"] + quality_dist["moldy"],
            "quality_score": float(row.get("confidence", 75.0)),
            
            # Stock density
            "density_pct": float(row.get("density", 75.5)),
            "density_state": "FULL" if float(row.get("density", 75.5)) > 0.65 else ("LOW" if float(row.get("density", 75.5)) > 0.3 else "EMPTY"),
            "empty_zones_count": int(3 if float(row.get("density", 75.5)) < 0.65 else 1),
            
            # Alert & management (conditional)
            "alert_id": f"ALERT-{idx:06d}" if idx % 5 == 0 else None,
            "alert_severity": ["critical", "warning", "info"][idx % 3] if idx % 5 == 0 else None,
            "alert_type": ["quality", "shelf_empty", "shelf_low"][idx % 3] if idx % 5 == 0 else None,
            "manager_id": f"MGR-{(idx % 3) + 1:02d}",
            "manager_name": ["Alice Martin", "Bob Dupont", "Claire Leclerc"][idx % 3],
            "response_time_minutes": float(idx % 60) if idx % 5 == 0 else None,
            
            # Supply chain
            "supplier_id": f"SUP-{(idx % 8) + 1:02d}",
            "supplier_name": ["FreshFruit Inc", "AgroPro", "EcoFarms", "MoroccoBest", "QualityFirst", "NaturalChoice", "ProducePro", "EthicalGrow"][idx % 8],
            "supplier_quality_rating": float(row.get("confidence", 75.0)),
            
            # Interventions & impact
            "intervention_type": "restock" if idx % 4 == 0 else None,
            "intervention_id": f"INT-{idx:06d}" if idx % 4 == 0 else None,
            "financial_impact_amount": float(idx * 50) if idx % 4 == 0 else None,
            "financial_impact_type": "savings" if idx % 4 == 0 else None,
            "correlation_score": float((idx % 100) / 100),
            
            # Detections
            "detection_count": int(idx % 10) + 1,
            "ai_insight_type": ["trend", "anomaly", "best_practice", "recommendation"][idx % 4],
            "recommendation_confidence": float(row.get("confidence", 0.75)),
            
            # Storage
            "image_path": str(row.get("crop", f"detection-{idx:06d}.jpg")),
            "video_path": f"https://fruitstorage.blob.core.windows.net/videos/video-{idx % 10:02d}.mp4",
            "metadata_storage_name": str(row.get("crop", f"detection-{idx:06d}.jpg")),
            "metadata_storage_path": f"https://fruitstorage.blob.core.windows.net/crops/{row.get('crop', '')}",
            
            # Full-text search (nom du magasin pour recherche)
            "text": f"{fruit} detection in {store_name} ({store_id}) at {region_name}: {quality} quality with {row.get('confidence', 0.75):.1%} confidence",
        }
        
        # Remove None values
        doc = {k: v for k, v in doc.items() if v is not None}
        documents.append(doc)
        
    print(f"Uploading {len(documents)} documents to index '{SEARCH_INDEX_NAME}'...")
    try:
        result = search_client.upload_documents(documents=documents)
        print(f"✅ Successfully uploaded {len(result)} documents with BFF-aligned schema.")
    except Exception as e:
        print(f"❌ Error uploading documents: {e}")
        print("\nFix: recreate the index with correct schema, then upload:")
        print("   python search_indexer.py recreate-index")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "create-index":
        ensure_index(force_create=False)
        print("Done. Run without arguments to upload documents.")
    elif len(sys.argv) > 1 and sys.argv[1] == "recreate-index":
        print("Recreating index (delete + create with fruit_type)...")
        recreate_index()
        print("Index ready. Uploading documents...")
        upload_results("hybrid_output/hybrid_results.xlsx")
    else:
        upload_results("hybrid_output/hybrid_results.xlsx")
