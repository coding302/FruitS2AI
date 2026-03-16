#!/usr/bin/env python3
"""
Single entry point to run BFF/MongoDB pipelines (for cron, Task Scheduler, or manual runs).

Usage (from project root):
  python scripts/run_pipelines.py              # Run DDL sync then ingestion
  python scripts/run_pipelines.py --ddl-only   # Only sync DDL from contract
  python scripts/run_pipelines.py --ingestion-only  # Only AI Search → MongoDB
  python scripts/run_pipelines.py --ingestion-only --limit 200

Requires .env with MONGODB_URI (and for ingestion: SEARCH_*, AZURE_OPENAI_*).
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)


def run_ddl_sync() -> int:
    script = ROOT / "scripts" / "sync_ddl_from_bff_contract.py"
    if not script.exists():
        print("sync_ddl_from_bff_contract.py not found")
        return 1
    return subprocess.call([sys.executable, str(script)], cwd=str(ROOT))


def run_ingestion(limit: int = 100) -> int:
    script = ROOT / "pipeline_aisearch_to_mongodb.py"
    if not script.exists():
        print("pipeline_aisearch_to_mongodb.py not found")
        return 1
    return subprocess.call(
        [sys.executable, str(script), "--limit", str(limit)],
        cwd=str(ROOT),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Run BFF/MongoDB pipelines")
    ap.add_argument("--ddl-only", action="store_true", help="Only run DDL sync (contract → MongoDB)")
    ap.add_argument("--ingestion-only", action="store_true", help="Only run AI Search → MongoDB pipeline")
    ap.add_argument("--limit", type=int, default=100, help="Max docs to ingest (default 100)")
    args = ap.parse_args()

    if args.ddl_only:
        return run_ddl_sync()
    if args.ingestion_only:
        return run_ingestion(limit=args.limit)

    # Default: DDL then ingestion
    code = run_ddl_sync()
    if code != 0:
        return code
    return run_ingestion(limit=args.limit)


if __name__ == "__main__":
    sys.exit(main())
