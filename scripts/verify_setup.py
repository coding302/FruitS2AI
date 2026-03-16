#!/usr/bin/env python3
"""
Vérification rapide que le projet charge correctement (BFF, API Upload, pipeline).
À lancer depuis la racine du projet : python scripts/verify_setup.py
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)

errors = []


def ok(msg: str) -> None:
    print(f"  [OK] {msg}")


def fail(msg: str) -> None:
    print(f"  [FAIL] {msg}")
    errors.append(msg)


# 1. BFF
print("1. BFF Gateway (bff-gateway/app/main.py)...")
try:
    os.chdir(os.path.join(ROOT, "bff-gateway"))
    sys.path.insert(0, os.getcwd())
    from app.main import app
    routes = [r.path for r in app.routes if hasattr(r, "path") and r.path.startswith("/api/bff")]
    os.chdir(ROOT)
    sys.path.insert(0, ROOT)
    ok(f"App loaded, {len(routes)} BFF routes")
except Exception as e:
    os.chdir(ROOT)
    fail(f"BFF: {e}")

# 2. API Upload (fruit)
print("2. API Upload (fruit/api_upload.py)...")
try:
    fruit_dir = os.path.join(ROOT, "fruit")
    os.chdir(fruit_dir)
    if fruit_dir not in sys.path:
        sys.path.insert(0, fruit_dir)
    from api_upload import app as upload_app
    os.chdir(ROOT)
    ok("App loaded")
except Exception as e:
    os.chdir(ROOT)
    fail(f"API Upload: {e}")

# 3. Pipeline script (parse only)
print("3. Pipeline (pipeline_aisearch_to_mongodb.py)...")
try:
    import ast
    path = os.path.join(ROOT, "pipeline_aisearch_to_mongodb.py")
    with open(path, "r", encoding="utf-8") as f:
        ast.parse(f.read())
    ok("Script parses OK")
except Exception as e:
    fail(f"Pipeline: {e}")

# 4. Sync contract (parse only)
print("4. Sync contract (sync_contract_to_mongodb.py)...")
try:
    import ast
    path = os.path.join(ROOT, "sync_contract_to_mongodb.py")
    with open(path, "r", encoding="utf-8") as f:
        ast.parse(f.read())
    ok("Script parses OK")
except Exception as e:
    fail(f"Sync contract: {e}")

# 5. Front folder
print("5. Front (executive-suite)...")
front_dir = os.path.join(ROOT, "front-end-angular", "mockups", "html-prototypes", "executive-suite")
upload_html = os.path.join(front_dir, "upload-video.html")
if os.path.isfile(upload_html):
    ok("upload-video.html found")
else:
    fail(f"Missing {upload_html}")

# 6. Start scripts
print("6. Start scripts...")
for name in ["start_backend.bat", "start_front.bat", "_run_bff.bat", "_run_upload.bat"]:
    p = os.path.join(ROOT, name)
    if os.path.isfile(p):
        ok(name)
    else:
        fail(f"Missing {name}")

print()
if errors:
    print("VERIFICATION FAILED:")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
print("All checks passed. You can run start_backend.bat then start_front.bat.")
sys.exit(0)
