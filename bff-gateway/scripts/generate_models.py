#!/usr/bin/env python
"""
generate_models.py — Regenerate Pydantic models from the OpenAPI contract.

Usage:
    python scripts/generate_models.py

This runs datamodel-codegen to produce app/models/generated.py from
api-contracts/executive-bff-api.yaml. Re-run whenever the YAML changes.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

# ── Paths ──
PROJECT_ROOT = Path(__file__).resolve().parents[1]
YAML_PATH = PROJECT_ROOT.parent / "api-contracts" / "executive-bff-api.yaml"
OUTPUT_PATH = PROJECT_ROOT / "app" / "models" / "generated.py"

VENV_BIN = PROJECT_ROOT / ".venv" / ("Scripts" if sys.platform == "win32" else "bin")
CODEGEN = VENV_BIN / "datamodel-codegen"


def main() -> None:
    print("=" * 60)
    print("  QFruit BFF Gateway — Model Generation")
    print("=" * 60)
    print()

    if not YAML_PATH.exists():
        print(f"ERROR: YAML not found at {YAML_PATH}")
        sys.exit(1)

    codegen_cmd = str(CODEGEN) if CODEGEN.exists() else "datamodel-codegen"

    cmd = [
        codegen_cmd,
        "--input", str(YAML_PATH),
        "--input-file-type", "openapi",
        "--output", str(OUTPUT_PATH),
        "--output-model-type", "pydantic_v2.BaseModel",
        "--target-python-version", "3.11",
        "--use-double-quotes",
        "--use-standard-collections",
        "--use-union-operator",
    ]

    print(f"  Input:  {YAML_PATH.relative_to(PROJECT_ROOT.parent)}")
    print(f"  Output: {OUTPUT_PATH.relative_to(PROJECT_ROOT)}")
    print()
    print(f"  Running: {' '.join(cmd[-6:])}")
    print()

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        # datamodel-codegen emits FutureWarnings on stderr — ignore warnings
        stderr_lines = [
            line for line in result.stderr.splitlines()
            if "FutureWarning" not in line and "code_formatter" not in line
        ]
        if stderr_lines:
            print("STDERR:")
            for line in stderr_lines:
                print(f"  {line}")
            sys.exit(1)

    # Count generated models
    output_text = OUTPUT_PATH.read_text(encoding="utf-8")
    model_count = output_text.count("class ") - output_text.count("class Meta")
    line_count = len(output_text.splitlines())

    print(f"  Generated {model_count} Pydantic models ({line_count} lines)")
    print(f"  Written to: {OUTPUT_PATH.relative_to(PROJECT_ROOT)}")
    print()
    print("  Done.")


if __name__ == "__main__":
    main()
