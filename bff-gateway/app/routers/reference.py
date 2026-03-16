# ============================================================
# BFF Gateway - Données de référence pour listes déroulantes
# Source = MongoDB (le BFF expose ces données, même principe que le projet fruit).
# Sans MONGODB_URI : listes vides ou valeurs par défaut (sections).
# ============================================================

from __future__ import annotations

from fastapi import APIRouter, Depends
from typing import List, Dict, Any

from app.services.mongodb import MongoDBService, get_mongodb

router = APIRouter(prefix="/api/bff", tags=["Reference"])

# Sections rayon par défaut si pas en base
DEFAULT_SECTIONS = [
    {"section_id": "SEC-BANANES", "name": "Bananes"},
    {"section_id": "SEC-AGRU", "name": "Agrumes"},
    {"section_id": "SEC-POMMES", "name": "Pommes & fruits à pépins"},
    {"section_id": "SEC-EXOT", "name": "Exotiques"},
]

# Régions et fournisseurs par défaut si la base MongoDB est vide
DEFAULT_REGIONS = [
    {"region_id": "REG-001", "name": "Rabat"},
    {"region_id": "REG-002", "name": "Casablanca"},
    {"region_id": "REG-003", "name": "Marrakech"},
    {"region_id": "REG-004", "name": "Fès"},
    {"region_id": "REG-005", "name": "Tanger"},
]

DEFAULT_SUPPLIERS = [
    {"supplier_id": "SUP-01", "name": "Fournisseur Agrumes"},
    {"supplier_id": "SUP-02", "name": "Fournisseur Tropicaux"},
]


def _store_to_option(s: Dict[str, Any]) -> Dict[str, str]:
    sid = s.get("storeId") or s.get("store_id") or ""
    name = s.get("storeName") or s.get("name") or s.get("store_name") or sid
    return {"value": sid, "label": name}


def _region_to_option(r: Dict[str, Any]) -> Dict[str, str]:
    rid = r.get("region_id") or r.get("regionId") or ""
    name = r.get("name") or r.get("region_name") or rid
    return {"value": rid, "label": name}


def _supplier_to_option(s: Dict[str, Any]) -> Dict[str, str]:
    sid = s.get("supplier_id") or s.get("supplierId") or ""
    name = s.get("name") or s.get("supplier_name") or sid
    return {"value": sid, "label": name}


@router.get("/reference/stores")
async def get_reference_stores(mongodb: MongoDBService = Depends(get_mongodb)):
    """Liste des magasins (données depuis MongoDB)."""
    try:
        stores = await mongodb.list_all_stores()
        return {"items": [_store_to_option(s) for s in stores], "source": "mongodb"}
    except Exception as e:
        return {"items": [], "source": "error", "message": str(e)}


@router.get("/reference/regions")
async def get_reference_regions(mongodb: MongoDBService = Depends(get_mongodb)):
    """Liste des régions (données depuis MongoDB)."""
    try:
        regions = await mongodb.list_all_regions()
        if regions:
            return {"items": [_region_to_option(r) for r in regions], "source": "mongodb"}
        # Fallback si la collection est vide (mais la BDD est bien connectée)
        return {
            "items": [{"value": r["region_id"], "label": r["name"]} for r in DEFAULT_REGIONS],
            "source": "default",
        }
    except Exception as e:
        return {"items": [], "source": "error", "message": str(e)}


@router.get("/reference/suppliers")
async def get_reference_suppliers(mongodb: MongoDBService = Depends(get_mongodb)):
    """Liste des fournisseurs (données depuis MongoDB)."""
    try:
        suppliers = await mongodb.list_all_suppliers()
        if suppliers:
            return {"items": [_supplier_to_option(s) for s in suppliers], "source": "mongodb"}
        # Fallback si la collection est vide
        return {
            "items": [{"value": s["supplier_id"], "label": s["name"]} for s in DEFAULT_SUPPLIERS],
            "source": "default",
        }
    except Exception as e:
        return {"items": [], "source": "error", "message": str(e)}


@router.get("/reference/sections")
async def get_reference_sections(mongodb: MongoDBService = Depends(get_mongodb)):
    """Liste des sections rayon (données depuis MongoDB si configuré, sinon valeurs par défaut)."""
    try:
        if mongodb.db and "sections" in mongodb.db.list_collection_names():
            sections = list(mongodb.db.sections.find({}).sort("name", 1))
            if sections:
                items = [{"value": s.get("section_id") or str(s.get("_id", "")), "label": s.get("name", "")} for s in sections]
                return {"items": items, "source": "mongodb"}
    except Exception:
        pass
    return {"items": [{"value": s["section_id"], "label": s["name"]} for s in DEFAULT_SECTIONS], "source": "default"}
