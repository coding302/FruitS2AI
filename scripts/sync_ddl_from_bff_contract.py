#!/usr/bin/env python3
"""
Sync MongoDB (and optionally track) from BFF contract — DDL model.

When the BFF contract (executive-bff-api.yaml) or the DDL mapping (ddl/contract_ddl.yaml)
changes, this script:
  1. Computes a digest of contract + DDL config
  2. Compares with the last applied version stored in MongoDB _ddl_metadata
  3. If different: creates/updates collections and indexes, then stores the new digest

Run from project root with .env (MONGODB_URI, MONGODB_DB_NAME):
  python scripts/sync_ddl_from_bff_contract.py
  python scripts/sync_ddl_from_bff_contract.py --dry-run

This keeps MongoDB aligned with the BFF contract intelligently: every time you change
the contract or the DDL mapping, re-run this script to apply schema changes.
"""

from __future__ import annotations

import hashlib
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Project root (parent of scripts/)
ROOT = Path(__file__).resolve().parent.parent
if (ROOT / ".env").exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env", override=True)
    except ImportError:
        pass

import yaml
from pymongo import MongoClient
from pymongo.errors import OperationFailure

MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB = os.getenv("MONGODB_DB_NAME", "qfruit")
CONTRACT_PATH = ROOT / "api-contracts" / "executive-bff-api.yaml"
DDL_PATH = ROOT / "ddl" / "contract_ddl.yaml"
DDL_METADATA_KEY = "appliedContractVersion"


def load_contract_content() -> str:
    if not CONTRACT_PATH.exists():
        raise FileNotFoundError(f"Contract not found: {CONTRACT_PATH}")
    return CONTRACT_PATH.read_text(encoding="utf-8")


def load_ddl_config() -> dict:
    if not DDL_PATH.exists():
        raise FileNotFoundError(f"DDL config not found: {DDL_PATH}")
    with open(DDL_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)


def compute_digest(contract_content: str, ddl_config: dict) -> str:
    """Stable digest of contract + DDL so we only re-apply when something changed."""
    blob = contract_content + "\n---\n" + yaml.dump(ddl_config, sort_keys=True, default_flow_style=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def apply_ddl(db, ddl_config: dict, dry_run: bool) -> None:
    """Create collections and indexes from contract_ddl.yaml."""
    collections = ddl_config.get("collections") or {}
    for coll_name, config in collections.items():
        if not isinstance(config, dict) or "indexes" not in config:
            continue
        indexes = config["indexes"]
        if dry_run:
            print(f"  [dry-run] Would ensure collection '{coll_name}' with {len(indexes)} index(es)")
            continue
        if coll_name not in db.list_collection_names():
            db.create_collection(coll_name)
            print(f"  Created collection '{coll_name}'")
        coll = db[coll_name]
        for idx_spec in indexes:
            if not isinstance(idx_spec, (list, tuple)) or len(idx_spec) != 2:
                continue
            field, direction = idx_spec[0], idx_spec[1]
            try:
                coll.create_index([(field, direction)])
            except OperationFailure as e:
                if e.code == 86 or "IndexKeySpecsConflict" in str(e) or "same name" in str(e).lower():
                    pass
                else:
                    raise


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Sync MongoDB DDL from BFF contract")
    parser.add_argument("--dry-run", action="store_true", help="Only compute digest and report; do not apply")
    args = parser.parse_args()

    if not MONGODB_URI:
        print("Set MONGODB_URI in .env")
        return 1

    print("1. Loading contract and DDL config...")
    contract_content = load_contract_content()
    ddl_config = load_ddl_config()
    new_digest = compute_digest(contract_content, ddl_config)
    print(f"   Contract: {CONTRACT_PATH.relative_to(ROOT)}")
    print(f"   DDL:      {DDL_PATH.relative_to(ROOT)}")
    print(f"   Digest:   {new_digest[:16]}...")

    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=10000)
    db = client[MONGODB_DB]

    # Ensure _ddl_metadata exists
    if "_ddl_metadata" not in db.list_collection_names():
        db.create_collection("_ddl_metadata")

    meta_coll = db["_ddl_metadata"]
    last_doc = meta_coll.find_one({"key": DDL_METADATA_KEY})
    last_digest = (last_doc or {}).get("digest")
    if last_digest == new_digest:
        print("2. No change: contract + DDL digest matches stored version. Nothing to apply.")
        client.close()
        return 0

    print("2. Contract or DDL changed. Applying MongoDB collections/indexes...")
    apply_ddl(db, ddl_config, dry_run=args.dry_run)

    if not args.dry_run:
        meta_coll.update_one(
            {"key": DDL_METADATA_KEY},
            {
                "$set": {
                    "digest": new_digest,
                    "appliedAt": datetime.now(timezone.utc).isoformat(),
                    "contractPath": str(CONTRACT_PATH.relative_to(ROOT)),
                    "ddlPath": str(DDL_PATH.relative_to(ROOT)),
                }
            },
            upsert=True,
        )
        print("3. Updated _ddl_metadata with new digest.")
    else:
        print("3. [dry-run] Skipped writing _ddl_metadata.")

    client.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
