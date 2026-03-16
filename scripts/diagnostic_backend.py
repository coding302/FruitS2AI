"""
Diagnostic : BFF (8000), API Upload (8502), et logs.
Lancer depuis la racine du projet : python scripts/diagnostic_backend.py
"""
import socket
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOGS_DIR = ROOT / "logs"
BFF_PORT = 8000
UPLOAD_PORT = 8502
HOST = "127.0.0.1"


def port_listening(host: str, port: int, timeout: float = 2.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except (socket.error, OSError):
        return False


def http_get(host: str, port: int, path: str = "/health", timeout: float = 3.0):
    # returns (success: bool, message: str)
    try:
        import urllib.request
        url = f"http://{host}:{port}{path}"
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status == 200, f"HTTP {resp.status}"
    except Exception as e:
        return False, str(e)


def tail_log(path: Path, lines: int = 25) -> list[str]:
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            all_lines = f.readlines()
        return all_lines[-lines:] if len(all_lines) > lines else all_lines
    except Exception:
        return []


def main():
    print("=" * 60)
    print("DIAGNOSTIC QFruit — BFF (8000) & API Upload (8502)")
    print("=" * 60)
    print()

    # 1. Ports
    print("[1] PORTS TCP")
    bff_port_ok = port_listening(HOST, BFF_PORT)
    upload_port_ok = port_listening(HOST, UPLOAD_PORT)
    print(f"  BFF (8000)        : {'OK (ecoute)' if bff_port_ok else 'FERME ou inaccessible'}")
    print(f"  API Upload (8502) : {'OK (ecoute)' if upload_port_ok else 'FERME ou inaccessible'}")
    print()

    # 2. Health HTTP
    print("[2] HEALTH HTTP (GET /health)")
    if bff_port_ok:
        ok, msg = http_get(HOST, BFF_PORT)
        print(f"  BFF        : {'OK' if ok else 'Erreur: ' + msg}")
    else:
        print("  BFF        : (port ferme, skip)")
    if upload_port_ok:
        ok, msg = http_get(HOST, UPLOAD_PORT)
        print(f"  API Upload : {'OK' if ok else 'Erreur: ' + msg}")
    else:
        print("  API Upload : (port ferme, skip)")
    print()

    # 3. Logs
    print("[3] DERNIERES LIGNES DES LOGS (si presents)")
    for name, logfile in [("BFF", "bff.log"), ("Upload", "upload.log")]:
        path = LOGS_DIR / logfile
        if not path.exists():
            print(f"  {name}: fichier absent ({path})")
            continue
        lines = tail_log(path)
        if not lines:
            print(f"  {name}: fichier vide")
            continue
        print(f"  --- {name} ({path}) ---")
        for line in lines:
            print("  " + line.rstrip())
        print()
    print()

    # 4. Résumé et recommandations
    print("[4] RESUME")
    if bff_port_ok and upload_port_ok:
        print("  Backend demarre. Si la page affiche encore 'Serveur indisponible',")
        print("  verifiez que vous ouvrez http://localhost:5500/upload-video.html (pas file://).")
        print("  Cliquez sur 'Reessayer' sur la page.")
    else:
        print("  Au moins un service backend n'est pas demarre.")
        if not bff_port_ok:
            print("  - BFF (8000) : lancer start_backend.bat OU consulter logs/bff.log")
        if not upload_port_ok:
            print("  - API Upload (8502) : idem ou consulter logs/upload.log")
        print("  Puis relancer start_backend.bat.")
    print()
    return 0 if (bff_port_ok and upload_port_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
