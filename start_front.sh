#!/bin/bash
# Une seule commande : lancer le front (HTML Executive Suite)
cd "$(dirname "$0")/front-end-angular/mockups/html-prototypes/executive-suite"
echo "[Front] Serveur HTML sur http://localhost:5500"
echo "Ouvrez : http://localhost:5500/upload-video.html"
python3 -m http.server 5500
