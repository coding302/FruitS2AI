#!/usr/bin/env bash
# Run BFF/MongoDB pipelines (for cron: ensure .env is loaded or set in crontab)
set -e
cd "$(dirname "$0")/.."
exec python scripts/run_pipelines.py "$@"
