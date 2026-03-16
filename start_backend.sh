#!/bin/bash
# Une seule commande : lancer tout le backend (BFF + API Upload)
ROOT="$(cd "$(dirname "$0")" && pwd)"
echo "[Backend] Démarrage BFF (8000) et API Upload (8502)..."
cd "$ROOT/bff-gateway" && python3 -m uvicorn app.main:app --reload --port 8000 &
PID1=$!
sleep 2
cd "$ROOT" && python3 -m uvicorn api_upload:app --host 127.0.0.1 --port 8502 &
PID2=$!
echo "BFF: http://127.0.0.1:8000  API Upload: http://127.0.0.1:8502"
echo "Arrêt: kill $PID1 $PID2"
wait
