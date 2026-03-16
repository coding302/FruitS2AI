"""
Load response examples from the OpenAPI YAML contract.

At import time this module reads the YAML once and exposes:
  - EXAMPLES[operationId]               → default example (from `example:`)
  - STORE_EXAMPLES[operationId][storeId] → per-store example (from `x-store-examples:`)

Usage in routers:
    from app.examples.loader import get_example, get_store_example
    return get_example("getExecutiveDashboard")
    return get_store_example("getQualityDrillDown", storeId)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

# ── Locate the YAML contract (relative to this file) ──
_YAML_PATH = Path(__file__).resolve().parents[3] / "api-contracts" / "executive-bff-api.yaml"

if not _YAML_PATH.exists():
    raise FileNotFoundError(
        f"OpenAPI contract not found at {_YAML_PATH}.\n"
        "Make sure api-contracts/executive-bff-api.yaml exists."
    )


def _load_examples() -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    """Parse the YAML and extract response examples keyed by operationId."""
    with open(_YAML_PATH, encoding="utf-8") as f:
        spec = yaml.safe_load(f)

    examples: dict[str, Any] = {}
    store_examples: dict[str, dict[str, Any]] = {}

    for path, path_item in spec.get("paths", {}).items():
        for method in ("get", "post", "put", "patch", "delete"):
            operation = path_item.get(method)
            if not operation:
                continue

            op_id = operation.get("operationId")
            if not op_id:
                continue

            # Navigate: responses → 200/201 → content → application/json
            for status_code in ("200", "201", 200, 201):
                resp = operation.get("responses", {}).get(status_code)
                if not resp:
                    continue

                json_content = resp.get("content", {}).get("application/json", {})

                # Extract singular `example:` (default)
                example = json_content.get("example")
                if example is not None:
                    examples[op_id] = example

                # Extract `x-store-examples:` map (per-store overrides)
                x_store = json_content.get("x-store-examples")
                if isinstance(x_store, dict):
                    store_examples[op_id] = x_store

                if op_id in examples or op_id in store_examples:
                    break

    return examples, store_examples


EXAMPLES: dict[str, Any]
STORE_EXAMPLES: dict[str, dict[str, Any]]
EXAMPLES, STORE_EXAMPLES = _load_examples()


def get_example(operation_id: str) -> Any:
    """Return the default example for a given operationId, or raise KeyError."""
    if operation_id not in EXAMPLES:
        raise KeyError(
            f"No example found for operationId '{operation_id}'. "
            f"Available: {sorted(EXAMPLES.keys())}"
        )
    return EXAMPLES[operation_id]


def get_store_example(operation_id: str, store_id: str) -> Any:
    """Return the per-store example for a given operationId + storeId.

    Falls back to the default `example:` block when no per-store override exists.
    """
    per_store = STORE_EXAMPLES.get(operation_id, {})
    if store_id in per_store:
        return per_store[store_id]
    # Fallback: return default example (casa-plage baseline)
    return get_example(operation_id)


def get_example_json(operation_id: str) -> str:
    """Return the example as a pretty-printed JSON string."""
    return json.dumps(get_example(operation_id), indent=2, ensure_ascii=False, default=str)
