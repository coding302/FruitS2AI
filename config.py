# ============================================================
# CONFIGURATION LOADER - Single source: .env (or env.txt)
# ============================================================

import os
from dotenv import load_dotenv

_CONFIG_DIR = os.path.dirname(os.path.abspath(__file__))
# Load .env (or env.txt) — override=True so file values override empty env vars
_env_file = os.path.join(_CONFIG_DIR, ".env")
_env_txt = os.path.join(_CONFIG_DIR, "env.txt")
if os.path.isfile(_env_file):
    load_dotenv(_env_file, override=True)
elif os.path.isfile(_env_txt):
    load_dotenv(_env_txt, override=True)

# ============================================================
# AZURE VISION CONFIGURATION
# .env: AZURE_VISION_ENDPOINT, AZURE_VISION_KEY
# ============================================================
AZURE_VISION_ENDPOINT = os.getenv("AZURE_VISION_ENDPOINT", "https://vision-fruits-poc-eus.cognitiveservices.azure.com/")
AZURE_VISION_KEY = os.getenv("AZURE_VISION_KEY", "")

# ============================================================
# AZURE OPENAI CONFIGURATION
# .env: AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, AZURE_OPENAI_DEPLOYMENT, AZURE_OPENAI_API_VERSION
# ============================================================
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "https://oai-fruits-poc-eus.openai.azure.com/")
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-for-fruit-quality")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")

# ============================================================
# AZURE AI SEARCH CONFIGURATION
# .env: SEARCH_ENDPOINT or search_endpoint, SEARCH_API_KEY or search_api_key, SEARCH_INDEX_NAME or search_index_name
# Service: srch-fruits-poc-eus | Index: fruits-quality
# ============================================================
SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT") or os.getenv("search_endpoint", "https://srch-fruits-poc-eus.search.windows.net")
SEARCH_API_KEY = os.getenv("SEARCH_API_KEY") or os.getenv("search_api_key", "")
SEARCH_INDEX_NAME = os.getenv("SEARCH_INDEX_NAME") or os.getenv("search_index_name", "fruits-quality")
# Profil et config de recherche vectorielle (portail Azure)
SEARCH_VECTOR_PROFILE = os.getenv("SEARCH_VECTOR_PROFILE", "vector-profile-1770676591796")
SEARCH_VECTOR_CONFIG = os.getenv("SEARCH_VECTOR_CONFIG", "vector-config-1770676594444")

# ============================================================
# AZURE BLOB STORAGE CONFIGURATION
# ============================================================
AZURE_STORAGE_CONNECTION_STRING = os.getenv("AZURE_STORAGE_CONNECTION_STRING", "")
AZURE_STORAGE_CONTAINER = os.getenv("AZURE_STORAGE_CONTAINER", "fruit-quality-frames")

# ============================================================
# AZURE OPENAI EMBEDDING CONFIGURATION
# ============================================================
AZURE_OPENAI_EMBEDDING_ENDPOINT = os.getenv("AZURE_OPENAI_EMBEDDING_ENDPOINT", "")
AZURE_OPENAI_EMBEDDING_KEY = os.getenv("AZURE_OPENAI_EMBEDDING_KEY", "")
AZURE_OPENAI_EMBEDDING_DEPLOYMENT = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-small")
AZURE_OPENAI_EMBEDDING_API_VERSION = os.getenv("AZURE_OPENAI_EMBEDDING_API_VERSION", "2024-02-01")

# ============================================================
# EVENT HUB CONFIGURATION
# ============================================================
EVENT_HUB_CONNECTION_STRING = os.getenv("EVENT_HUB_CONNECTION_STRING", "")
EVENT_HUB_NAME = os.getenv("EVENT_HUB_NAME", "fruit-quality-events")

# ============================================================
# BFF / API Upload — last_analysis automatique vers MongoDB
# .env: BFF_BASE_URL = URL du BFF (ex. https://xxx.azurewebsites.net ou http://127.0.0.1:8000)
# L'API Upload et le pipeline écrivent last_analysis en base ; l'upload peut aussi POST au BFF si joignable.
# ============================================================
BFF_BASE_URL = (os.getenv("BFF_BASE_URL") or "http://127.0.0.1:8000").rstrip("/")
UPLOAD_API_BASE_URL = (os.getenv("UPLOAD_API_BASE_URL") or "http://127.0.0.1:8502").rstrip("/")

# ============================================================
# SMS CONFIGURATION
# ============================================================
# Provider: "twilio" or "azure_acs"
SMS_PROVIDER = os.getenv("SMS_PROVIDER", "twilio")
# Twilio (trial/production)
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_FROM_NUMBER = os.getenv("TWILIO_FROM_NUMBER", "")
# Azure Communication Services
ACS_CONNECTION_STRING = os.getenv("ACS_CONNECTION_STRING", "")
ACS_PHONE_NUMBER = os.getenv("ACS_PHONE_NUMBER", "")
ALERT_SMS_RECIPIENT = os.getenv("ALERT_SMS_RECIPIENT", "")

# ============================================================
# EMAIL ALERT / REPORT CONFIGURATION
# ============================================================
ALERT_EMAIL_TO = os.getenv("ALERT_EMAIL_TO", "manelansari7@gmail.com")  # Comma-separated for multiple
ALERT_EMAIL_FROM = os.getenv("ALERT_EMAIL_FROM", "mlansari@strategya2ai.com")
# SMTP (Gmail app password, Outlook, or company SMTP) — utilisé si SendGrid non configuré
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT") or "587")
SMTP_USER = os.getenv("SMTP_USER", "mlansari@strategya2ai.com")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
# SendGrid (prioritaire si défini : pas de SMTP ni mot de passe requis). Set in .env or env.txt.
SENDGRID_API_KEY = (os.getenv("SENDGRID_API_KEY") or "").strip()
if not SENDGRID_API_KEY:
    _fallback_env = os.path.join(os.path.dirname(os.path.abspath(__file__)), "env.txt")
    if os.path.isfile(_fallback_env):
        load_dotenv(_fallback_env, override=True)
        SENDGRID_API_KEY = (os.getenv("SENDGRID_API_KEY") or "").strip()

# ============================================================
# APPLICATION CONFIGURATION
# ============================================================
# Champs canoniques (index Search / Power BI) — même nom partout
RESOURCE_FIELDS = ("id", "fruit_type", "quality", "ml_confidence", "image_path", "ml_prediction", "text", "metadata_storage_name", "metadata_storage_path")
DEFECT_QUALITIES = frozenset({"Rotten", "Moldy", "Spoiled", "Bruised", "Damaged", "Defected"})
DEFECTS_HISTORY_FILE = "defects_history.json"
SHELF_HISTORY_FILE = "shelf_history.json"
# Object-count thresholds (fallback when no grid)
SHELF_LOW_THRESHOLD = 3
SHELF_EMPTY_THRESHOLD = 1
# Density thresholds for reliable empty/half/full (grid): 0–1, used by empty_shelf_detector
# Règles: densité > 60% → Plein | 20–60% → Partiel | < 20% → Vide
SHELF_EMPTY_DENSITY = float(os.getenv("SHELF_EMPTY_DENSITY", "0.20"))   # < 20% => EMPTY
SHELF_LOW_DENSITY = float(os.getenv("SHELF_LOW_DENSITY", "0.50"))       # < 60% => LOW (partiel)
# Grille rayon type 3×5 (15 zones) pour densité = zones occupées / 15
SHELF_GRID_ROWS = int(os.getenv("SHELF_GRID_ROWS", "3"))
SHELF_GRID_COLS = int(os.getenv("SHELF_GRID_COLS", "5"))
# Zone du rayon dans l'image (0–1): ne calculer la densité que sur cette bande verticale (évite ciel/mur)
SHELF_REGION_Y_MIN = float(os.getenv("SHELF_REGION_Y_MIN", "0.0"))
SHELF_REGION_Y_MAX = float(os.getenv("SHELF_REGION_Y_MAX", "1.0"))
# ROI fixe pour les donuts (surface du rayon) — même pour toutes les frames
SHELF_WIDTH = int(os.getenv("SHELF_WIDTH", "1280"))
SHELF_HEIGHT = int(os.getenv("SHELF_HEIGHT", "720"))
MAX_RETRIES = int(os.getenv("VISION_MAX_RETRIES", "5"))
RETRY_DELAY = float(os.getenv("VISION_RETRY_DELAY", "3.0"))
# Timeout Azure Vision (s) — évite blocage si API lente
VISION_TIMEOUT_SEC = float(os.getenv("VISION_TIMEOUT_SEC", "45"))
# Détection : max objets par frame (augmenter pour rayons très remplis)
MAX_DETECTIONS_PER_FRAME = int(os.getenv("MAX_DETECTIONS_PER_FRAME", "100"))
# Seuil de confiance Azure (0–1) : garder les détections au-dessus (si l’API renvoie un score)
VISION_CONFIDENCE_THRESHOLD = float(os.getenv("VISION_CONFIDENCE_THRESHOLD", "0.10"))
# Surface minimale de la bbox (px²) pour éviter le bruit tout en gardant petits fruits (ex. fraises)
VISION_MIN_BOX_AREA = int(os.getenv("VISION_MIN_BOX_AREA", "100"))
# --- Live detection: maximise qualité / réactivité Azure Vision ---
# Seuil confiance plus permissif en live (dépannage: 0.10)
LIVE_VISION_CONFIDENCE_THRESHOLD = float(os.getenv("LIVE_VISION_CONFIDENCE_THRESHOLD", "0.10"))
# Bbox min plus petite en live (petits fruits visibles)
LIVE_VISION_MIN_BOX_AREA = int(os.getenv("LIVE_VISION_MIN_BOX_AREA", "50"))
# Redimensionner la frame pour réduire latence (longueur max du côté le plus long; 0 = pas de resize)
LIVE_VISION_MAX_DIM = int(os.getenv("LIVE_VISION_MAX_DIM", "1280"))
# Langue des libellés Azure (en, fr, etc.)
VISION_LIVE_LANGUAGE = os.getenv("VISION_LIVE_LANGUAGE", "en" or "fr")
# Réduire les retries en live pour latence
LIVE_MAX_RETRIES = int(os.getenv("LIVE_MAX_RETRIES", "3"))
# Qualité JPEG pour l’envoi en live (80–100)
VISION_JPEG_QUALITY_LIVE = int(os.getenv("VISION_JPEG_QUALITY_LIVE", "92"))
# --- Stream frame-by-frame : détection directe temps réel, latence min ---
# (Valeurs par défaut = dépannage: pas d'ESRGAN, seuils permissifs, CLAHE/débruitage OpenCV)
STREAM_DENOISE = os.getenv("STREAM_DENOISE", "1").strip() in ("1", "true", "yes", "on")
STREAM_FILTER_STRICT = False
STREAM_DENOISE = True
STREAM_USE_CLAHE = True
STREAM_MIN_CONFIDENCE = float(os.getenv("STREAM_MIN_CONFIDENCE", "0.08"))
STREAM_MIN_BOX_AREA = int(os.getenv("STREAM_MIN_BOX_AREA", "40"))
STREAM_NMS_IOU = float(os.getenv("STREAM_NMS_IOU", "0.30"))
# Ne rien exclure en dépannage (override dans .env si besoin)
STREAM_EXCLUDE_TAGS = [s.strip().lower() for s in os.getenv("STREAM_EXCLUDE_TAGS", "").split(",") if s.strip()]
# Dépannage: désactiver Real-ESRGAN (évite erreur torch)
STREAM_UPSCALE_ESRGAN = False
# Chemin vers le modèle Real-ESRGAN .pth (obligatoire si STREAM_UPSCALE_ESRGAN=1). FFmpeg = binaire système pour encodage vidéo.


# --- Filtres image optionnels (avant détection). Différences en termes image : ---
# none       = pas de filtre image (résolution et bruit inchangés).
# bilateral  = débruitage en préservant les contours (d=5, sigmaColor/Space=45). Idéal fruits/rayon.
# gaussian   = flou gaussien (kernel 5x5), réduit bruit, adoucit légèrement les bords.
# median     = filtre médian (kernel 5), bon pour bruit poivre/sel, préserve bords.
# clahe      = contraste adaptatif (LAB), améliore détails en ombre/lumière.
# realesrgan = super-résolution x2 (nécessite REALESRGAN_MODEL_PATH). Améliore netteté.
# other      = enchaîne bilateral + clahe (qualité max, plus lent).
# Dépannage: "none" pour éviter filtrage avancé / PyTorch
STREAM_FILTER_IMAGE = (os.getenv("STREAM_FILTER_IMAGE", "none").strip().lower() or "none")
# Taille du kernel pour gaussian/median (3, 5, 7). Dépannage: 3
STREAM_KERNEL_SIZE = int(os.getenv("STREAM_KERNEL_SIZE", "3"))
if STREAM_KERNEL_SIZE not in (3, 5, 7):
    STREAM_KERNEL_SIZE = 3
# CLAHE activé en dépannage (OpenCV uniquement)
STREAM_USE_CLAHE = True

# ============================================================
# QUALITY ASSESSMENT & VIDEO (from new config)
# ============================================================
GPT4V_SAMPLE_RATE = int(os.getenv("GPT4V_SAMPLE_RATE", "10"))
# Limite d'appels GPT-4o par frame (réduit le temps de traitement ; 6–8 = rapide, 15–20 = plus précis)
MAX_GPT_CROPS_PER_FRAME = int(os.getenv("MAX_GPT_CROPS_PER_FRAME", "8"))
# Délai en secondes entre chaque appel GPT en live (évite 429)
GPT_DELAY_BETWEEN_CROPS_SEC = float(os.getenv("GPT_DELAY_BETWEEN_CROPS_SEC", "1.2"))
# Vidéo : workers parallèles GPT (4 = rapide, 2 = prudent pour rate limit)
GPT_PARALLEL_WORKERS = int(os.getenv("GPT_PARALLEL_WORKERS", "4"))
# Délai entre lots parallèles (s) — évite 429 si plusieurs workers
GPT_PARALLEL_BATCH_DELAY = float(os.getenv("GPT_PARALLEL_BATCH_DELAY", "0.4"))
# Nombre de tentatives en cas de rate limit 429
GPT_RATE_LIMIT_RETRY_ATTEMPTS = int(os.getenv("GPT_RATE_LIMIT_RETRY_ATTEMPTS", "5"))
# Une frame analysée tous les N frames (15 = premier retour plus rapide, 30 = encore plus rapide mais moins de frames)
VIDEO_SAMPLE_RATE = int(os.getenv("VIDEO_SAMPLE_RATE", "15"))
DEFAULT_CAMERA_SOURCE = os.getenv("DEFAULT_CAMERA_SOURCE", "0")
# Résolution du flux live (caméra) : 1920x1080 par défaut pour une meilleure qualité (sinon 1280x720)
LIVE_CAMERA_WIDTH = int(os.getenv("LIVE_CAMERA_WIDTH", "1920"))
LIVE_CAMERA_HEIGHT = int(os.getenv("LIVE_CAMERA_HEIGHT", "1080"))
# Délai entre chaque frame en live (secondes) — plus élevé = plus de temps pour Azure, détection plus fiable
LIVE_FRAME_INTERVAL_SEC = float(os.getenv("LIVE_FRAME_INTERVAL_SEC", "0.9"))
# Tracker multi-objets pour YOLO live : "botsort", "botsort-reid" ou "" (aucun)
TRACKER_TYPE = (os.getenv("TRACKER_TYPE", "") or "").strip().lower()
# Masquer les erreurs Event Hub (Flux d'alertes) quand la connexion échoue
ALERT_EVENT_HUB_HIDDEN = os.getenv("ALERT_EVENT_HUB_HIDDEN", "1").strip() in ("1", "true", "yes", "on")
OUTPUT_DIRECTORY = os.getenv("OUTPUT_DIRECTORY", "output")
# Vidéo promotionnelle (section sidebar + Réappro.) — par défaut: Système de Vision IA Supermarché Fresh.mp4
PROMO_VIDEO_PATH = (os.getenv("PROMO_VIDEO_PATH") or "").strip() or os.path.join(
    _CONFIG_DIR, "Système de Vision IA Supermarché Fresh.mp4"
)
# Réencodage H.264 (lecture navigateur) : preset ffmpeg (ultrafast=rapide, fast=équilibré, medium=qualité)
VIDEO_H264_PRESET = (os.getenv("VIDEO_H264_PRESET") or "ultrafast").strip().lower()
VIDEO_H264_CRF = int(os.getenv("VIDEO_H264_CRF", "28"))
VIDEO_H264_TIMEOUT = int(os.getenv("VIDEO_H264_TIMEOUT", "120"))
# 1 = sauter le réencodage (mp4v uniquement, lecture VLC/lecteur externe)
VIDEO_H264_SKIP = os.getenv("VIDEO_H264_SKIP", "0").strip() in ("1", "true", "yes", "on")
