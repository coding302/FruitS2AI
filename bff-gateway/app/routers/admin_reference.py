from __future__ import annotations

from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException

from app.services.mongodb import MongoDBService, get_mongodb

router = APIRouter(prefix="/api/bff/admin", tags=["Admin Reference"])


# ───────────────────────────── STORES CRUD ─────────────────────────────

@router.get("/stores")
async def list_stores(mongodb: MongoDBService = Depends(get_mongodb)) -> List[Dict[str, Any]]:
    stores = await mongodb.list_all_stores()
    return stores


@router.get("/stores/{store_id}")
async def get_store(store_id: str, mongodb: MongoDBService = Depends(get_mongodb)) -> Dict[str, Any]:
    store = await mongodb.get_store(store_id)
    if not store:
        raise HTTPException(status_code=404, detail=f"Store '{store_id}' not found")
    return store


@router.post("/stores")
async def create_or_update_store(payload: Dict[str, Any], mongodb: MongoDBService = Depends(get_mongodb)) -> Dict[str, Any]:
    """
    Crée ou met à jour un magasin.
    Body JSON: au minimum {\"storeId\": \"STORE-001\", \"storeName\": \"Magasin Rabat Centre\", \"regionId\": \"REG-001\"}
    """
    store_id = await mongodb.save_store(payload)
    store = await mongodb.get_store(store_id)
    return {"storeId": store_id, "store": store}


@router.delete("/stores/{store_id}")
async def delete_store(store_id: str, mongodb: MongoDBService = Depends(get_mongodb)) -> Dict[str, Any]:
    """Supprime un magasin par storeId (ou slug)."""
    if mongodb.db is None:
        raise HTTPException(status_code=500, detail="MongoDB not configured")
    result = mongodb.db.stores.delete_one(
        {"$or": [{"storeId": store_id}, {"store_id": store_id}, {"slug": store_id}]}
    )
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail=f"Store '{store_id}' not found")
    return {"deleted": True, "storeId": store_id}


# ───────────────────────────── REGIONS CRUD ─────────────────────────────

@router.get("/regions")
async def list_regions(mongodb: MongoDBService = Depends(get_mongodb)) -> List[Dict[str, Any]]:
    return await mongodb.list_all_regions()


@router.get("/regions/{region_id}")
async def get_region(region_id: str, mongodb: MongoDBService = Depends(get_mongodb)) -> Dict[str, Any]:
    region = await mongodb.get_region(region_id)
    if not region:
        raise HTTPException(status_code=404, detail=f"Region '{region_id}' not found")
    return region


@router.post("/regions")
async def create_or_update_region(payload: Dict[str, Any], mongodb: MongoDBService = Depends(get_mongodb)) -> Dict[str, Any]:
    """
    Crée ou met à jour une région.
    Body JSON: au minimum {\"region_id\": \"REG-001\", \"name\": \"Rabat\"}
    """
    region_id = await mongodb.save_region(payload)
    region = await mongodb.get_region(region_id)
    return {"region_id": region_id, "region": region}


@router.delete("/regions/{region_id}")
async def delete_region(region_id: str, mongodb: MongoDBService = Depends(get_mongodb)) -> Dict[str, Any]:
    """Supprime une région par region_id."""
    if mongodb.db is None:
        raise HTTPException(status_code=500, detail="MongoDB not configured")
    result = mongodb.db.regions.delete_one({"region_id": region_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail=f"Region '{region_id}' not found")
    return {"deleted": True, "region_id": region_id}


# ───────────────────────────── SUPPLIERS CRUD ─────────────────────────────

@router.get("/suppliers")
async def list_suppliers(mongodb: MongoDBService = Depends(get_mongodb)) -> List[Dict[str, Any]]:
    return await mongodb.list_all_suppliers()


@router.get("/suppliers/{supplier_id}")
async def get_supplier(supplier_id: str, mongodb: MongoDBService = Depends(get_mongodb)) -> Dict[str, Any]:
    if mongodb.db is None:
        raise HTTPException(status_code=500, detail="MongoDB not configured")
    supplier = mongodb.db.suppliers.find_one(
        {"$or": [{"supplier_id": supplier_id}, {"supplierId": supplier_id}]}
    )
    if not supplier:
        raise HTTPException(status_code=404, detail=f"Supplier '{supplier_id}' not found")
    supplier["_id"] = str(supplier["_id"])
    return supplier


@router.post("/suppliers")
async def create_or_update_supplier(payload: Dict[str, Any], mongodb: MongoDBService = Depends(get_mongodb)) -> Dict[str, Any]:
    """
    Crée ou met à jour un fournisseur.
    Body JSON: au minimum {\"supplier_id\": \"SUP-01\", \"name\": \"FreshFruit Inc\"}
    """
    if mongodb.db is None:
        raise HTTPException(status_code=500, detail="MongoDB not configured")
    sid = payload.get("supplier_id") or payload.get("supplierId")
    if not sid:
        raise HTTPException(status_code=400, detail="supplier_id is required")
    doc = {**payload, "supplier_id": sid}
    mongodb.db.suppliers.update_one(
        {"$or": [{"supplier_id": sid}, {"supplierId": sid}]},
        {"$set": doc},
        upsert=True,
    )
    supplier = mongodb.db.suppliers.find_one({"supplier_id": sid})
    if supplier:
        supplier["_id"] = str(supplier["_id"])
    return {"supplier_id": sid, "supplier": supplier}


@router.delete("/suppliers/{supplier_id}")
async def delete_supplier(supplier_id: str, mongodb: MongoDBService = Depends(get_mongodb)) -> Dict[str, Any]:
    """Supprime un fournisseur par supplier_id."""
    if mongodb.db is None:
        raise HTTPException(status_code=500, detail="MongoDB not configured")
    result = mongodb.db.suppliers.delete_one(
        {"$or": [{"supplier_id": supplier_id}, {"supplierId": supplier_id}]}
    )
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail=f"Supplier '{supplier_id}' not found")
    return {"deleted": True, "supplier_id": supplier_id}

