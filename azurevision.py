

import cv2
import numpy as np
import pandas as pd
import os
import json
import threading
from datetime import datetime, timedelta
import base64
import re
import time
import hashlib
import pickle
import glob
import random
import logging
from collections import deque
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError as FuturesTimeoutError
from typing import Callable, Optional, List, Dict, Any

# ✨ OPTIMIZATION: Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('azure_vision.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Azure Computer Vision
from azure.ai.vision.imageanalysis import ImageAnalysisClient
from azure.ai.vision.imageanalysis.models import VisualFeatures
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import HttpResponseError, ServiceRequestError
from azure.core.pipeline.transport import RequestsTransport

# Azure OpenAI
from openai import AzureOpenAI, BadRequestError
try:
    from openai import RateLimitError
except ImportError:
    RateLimitError = None  # older SDK

# AI Search Indexer
try:
    from search_indexer import upload_results
except ImportError:
    upload_results = None

# Empty shelf multi-criteria detector (grid + metal shelves)
try:
    from empty_shelf_detector import get_empty_shelf_detector
except ImportError:
    get_empty_shelf_detector = None

# ============================================================
# CONFIGURATION - Load from env.txt via config module
# ============================================================
from config import (
    AZURE_VISION_ENDPOINT,
    AZURE_VISION_KEY,
    AZURE_OPENAI_API_KEY,
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_DEPLOYMENT,
    DEFECT_QUALITIES,
    DEFECTS_HISTORY_FILE,
    SHELF_HISTORY_FILE,
    SHELF_LOW_THRESHOLD,
    SHELF_EMPTY_THRESHOLD,
    SHELF_EMPTY_DENSITY,
    SHELF_LOW_DENSITY,
    SHELF_GRID_ROWS,
    SHELF_GRID_COLS,
    SHELF_REGION_Y_MIN,
    SHELF_REGION_Y_MAX,
    VISION_CONFIDENCE_THRESHOLD,
    VISION_MIN_BOX_AREA,
    MAX_RETRIES,
    RETRY_DELAY,
)
try:
    from config import (
        MAX_DETECTIONS_PER_FRAME,
        VISION_CONFIDENCE_THRESHOLD,
        VISION_MIN_BOX_AREA,
        MAX_GPT_CROPS_PER_FRAME,
        GPT_PARALLEL_WORKERS,
        LIVE_VISION_CONFIDENCE_THRESHOLD,
        LIVE_VISION_MIN_BOX_AREA,
        LIVE_VISION_MAX_DIM,
        VISION_LIVE_LANGUAGE,
        LIVE_MAX_RETRIES,
        VISION_JPEG_QUALITY_LIVE,
        GPT_DELAY_BETWEEN_CROPS_SEC,
        GPT_RATE_LIMIT_RETRY_ATTEMPTS,
    )
except ImportError:
    MAX_DETECTIONS_PER_FRAME = 80
    VISION_CONFIDENCE_THRESHOLD = 0.15
    VISION_MIN_BOX_AREA = 100
    MAX_GPT_CROPS_PER_FRAME = 10
    GPT_PARALLEL_WORKERS = 4
    LIVE_VISION_CONFIDENCE_THRESHOLD = 0.15
    LIVE_VISION_MIN_BOX_AREA = 100
    LIVE_VISION_MAX_DIM = 1920
    VISION_LIVE_LANGUAGE = "en" or "fr"
    LIVE_MAX_RETRIES = 2
    VISION_JPEG_QUALITY_LIVE = 98
    GPT_DELAY_BETWEEN_CROPS_SEC = 1.2
    GPT_RATE_LIMIT_RETRY_ATTEMPTS = 5
try:
    from config import (
        STREAM_DENOISE,
        STREAM_FILTER_STRICT,
        STREAM_MIN_CONFIDENCE,
        STREAM_MIN_BOX_AREA,
        STREAM_NMS_IOU,
        STREAM_EXCLUDE_TAGS,
        STREAM_UPSCALE_ESRGAN,
        STREAM_FILTER_IMAGE,
        STREAM_KERNEL_SIZE,
        STREAM_USE_CLAHE,
    )
except ImportError:
    STREAM_DENOISE = False
    STREAM_FILTER_STRICT = False
    STREAM_MIN_CONFIDENCE = 0.20
    STREAM_MIN_BOX_AREA = 150
    STREAM_NMS_IOU = 0.45
    STREAM_EXCLUDE_TAGS = ["unknown"]
    STREAM_UPSCALE_ESRGAN = False
    STREAM_FILTER_IMAGE = "none"
    STREAM_KERNEL_SIZE = 5
    STREAM_USE_CLAHE = False
try:
    from config import SHELF_GRID_ROWS, SHELF_GRID_COLS
except ImportError:
    SHELF_GRID_ROWS = 3
    SHELF_GRID_COLS = 5
try:
    from precise_density_3x5 import apply_precise_density_fix
except ImportError:
    apply_precise_density_fix = None


# ============================================================
# ✨ OPTIMIZATION MODULES (Built-in)
# ============================================================

class AzureResponseCache:
    """✨ OPTIMIZATION #1: API Response Caching"""
    
    def __init__(self, cache_dir: str = "./azure_cache"):
        self.cache_dir = cache_dir
        self.vision_dir = os.path.join(cache_dir, "vision")
        self.gpt_dir = os.path.join(cache_dir, "gpt")
        os.makedirs(self.vision_dir, exist_ok=True)
        os.makedirs(self.gpt_dir, exist_ok=True)
    
    @staticmethod
    def _get_content_hash(content: bytes) -> str:
        return hashlib.md5(content).hexdigest()
    
    def get_vision_cache(self, frame_data: bytes) -> Optional[Dict]:
        content_hash = self._get_content_hash(frame_data)
        cache_file = os.path.join(self.vision_dir, f"{content_hash}.json")
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'r') as f:
                    cached = json.load(f)
                    age_seconds = datetime.utcnow().timestamp() - cached['timestamp']
                    if age_seconds < 86400 * 30:
                        logger.debug(f"Cache HIT (vision)")
                        return cached['results']
            except:
                pass
        return None
    
    def set_vision_cache(self, frame_data: bytes, results: Dict) -> None:
        content_hash = self._get_content_hash(frame_data)
        cache_file = os.path.join(self.vision_dir, f"{content_hash}.json")
        try:
            with open(cache_file, 'w') as f:
                json.dump({"timestamp": datetime.utcnow().timestamp(), "results": results}, f)
        except:
            pass
    
    def get_gpt_cache(self, crop_b64: str) -> Optional[str]:
        content_hash = self._get_content_hash(crop_b64.encode())
        cache_file = os.path.join(self.gpt_dir, f"{content_hash}.txt")
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'r') as f:
                    logger.debug(f"Cache HIT (gpt)")
                    return f.read()
            except:
                pass
        return None
    
    def set_gpt_cache(self, crop_b64: str, result: str) -> None:
        content_hash = self._get_content_hash(crop_b64.encode())
        cache_file = os.path.join(self.gpt_dir, f"{content_hash}.txt")
        try:
            with open(cache_file, 'w') as f:
                f.write(result)
        except:
            pass


class CheckpointManager:
    """✨ OPTIMIZATION #2: Crash Recovery Checkpointing"""
    
    def __init__(self, output_dir: str):
        self.checkpoint_dir = os.path.join(output_dir, ".checkpoints")
        os.makedirs(self.checkpoint_dir, exist_ok=True)
    
    def save_checkpoint(self, phase: int, frame_num: int, data: Dict) -> None:
        try:
            checkpoint = {"phase": phase, "frame": frame_num, "timestamp": datetime.utcnow().isoformat(), "data": data}
            checkpoint_file = os.path.join(self.checkpoint_dir, f"phase{phase}_frame_{frame_num:06d}.pkl")
            with open(checkpoint_file, 'wb') as f:
                pickle.dump(checkpoint, f)
            logger.debug(f"Checkpoint saved: phase {phase}, frame {frame_num}")
        except Exception as e:
            logger.warning(f"Checkpoint save failed: {e}")
    
    def load_checkpoint(self, phase: int) -> Optional[tuple]:
        try:
            pattern = os.path.join(self.checkpoint_dir, f"phase{phase}_frame_*.pkl")
            checkpoints = glob.glob(pattern)
            if not checkpoints:
                return None
            latest = max(checkpoints, key=os.path.getctime)
            with open(latest, 'rb') as f:
                checkpoint = pickle.load(f)
            logger.info(f"Checkpoint loaded: phase {phase}, frame {checkpoint['frame']}")
            return checkpoint['frame'], checkpoint['data']
        except:
            return None


def get_sample_frames(total_frames: int, num_samples: int = 7) -> List[int]:
    """✨ OPTIMIZATION #3: Dynamic Frame Sampling"""
    if total_frames <= num_samples:
        return list(range(total_frames))
    stride = total_frames / (num_samples + 1)
    frames = [int(stride * (i + 1)) for i in range(num_samples)]
    frames[-1] = min(frames[-1], total_frames - 1)
    logger.info("Dynamic sampling: %s frames -> %s samples", total_frames, num_samples)
    return frames


def exponential_backoff(attempt: int) -> float:
    """✨ OPTIMIZATION #4: Exponential Backoff (NO artificial delays)"""
    delay = min((2 ** attempt), 60.0)
    jitter = random.uniform(0, 1)
    return delay + jitter


def call_with_exponential_backoff(func, *args, max_retries: int = 5, **kwargs):
    """Call function with exponential backoff on rate limits"""
    for attempt in range(max_retries):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if attempt < max_retries - 1:
                delay = exponential_backoff(attempt)
                logger.warning(f"Retry attempt {attempt+1}, waiting {delay:.1f}s")
                time.sleep(delay)
            else:
                raise


def get_h264_fourcc():
    """✨ OPTIMIZATION #5: Direct H.264 Encoding"""
    for code in ['H264', 'avc1', 'x264', 'AVC1', 'mp4v']:
        try:
            fourcc = cv2.VideoWriter_fourcc(*code)
            logger.info(f"Using codec: {code}")
            return fourcc
        except:
            pass
    return cv2.VideoWriter_fourcc(*'MJPG')


class PerformanceMetrics:
    """✨ OPTIMIZATION #6: Performance Metrics Tracking"""
    
    def __init__(self):
        self.metrics = {
            "phase_1_time": 0.0, "phase_2_time": 0.0, "phase_3_time": 0.0,
            "api_calls_vision": 0, "api_calls_gpt": 0,
            "cache_hits": 0, "cache_misses": 0, "frames_skipped": 0, "detections_found": 0,
        }
    
    def record_phase_time(self, phase: int, duration: float) -> None:
        key = f"phase_{phase}_time"
        if key in self.metrics:
            self.metrics[key] += duration
    
    def increment_api_call(self, call_type: str, count: int = 1) -> None:
        key = f"api_calls_{call_type}"
        if key in self.metrics:
            self.metrics[key] += count
    
    def record_cache_hit(self) -> None:
        self.metrics["cache_hits"] += 1
    
    def record_cache_miss(self) -> None:
        self.metrics["cache_misses"] += 1
    
    def get_total_cost(self, vision_cost: float = 0.0025, gpt_cost: float = 0.03) -> float:
        return (self.metrics["api_calls_vision"] * vision_cost) + (self.metrics["api_calls_gpt"] * gpt_cost)
    
    def log_summary(self) -> None:
        total_time = self.metrics["phase_1_time"] + self.metrics["phase_2_time"] + self.metrics["phase_3_time"]
        total_cost = self.get_total_cost()
        cache_hit_rate = self.metrics["cache_hits"] / max(self.metrics["cache_hits"] + self.metrics["cache_misses"], 1)
        
        summary = f"""
╔════════════════════════════════════════════════════════════╗
║           OPTIMIZATION PERFORMANCE SUMMARY                 ║
╠════════════════════════════════════════════════════════════╣
║ Total Time: {total_time:6.1f}s                              ║
║   - Phase 1 (Vision): {self.metrics['phase_1_time']:6.1f}s                 ║
║   - Phase 2 (GPT):    {self.metrics['phase_2_time']:6.1f}s                 ║
║   - Phase 3 (Video):  {self.metrics['phase_3_time']:6.1f}s                 ║
║ API Calls: Vision={self.metrics['api_calls_vision']}, GPT={self.metrics['api_calls_gpt']}                  ║
║ Cache: Hits={self.metrics['cache_hits']}, Misses={self.metrics['cache_misses']}, Rate={cache_hit_rate*100:.1f}% ║
║ Cost: ${total_cost:.2f}                                      ║
╚════════════════════════════════════════════════════════════╝
        """
        logger.info(summary)



vision_client = None
openai_client = None

def _make_vision_transport():
    """Transport avec timeout pour éviter blocage Azure Vision (évite hang infini)."""
    try:
        from config import VISION_TIMEOUT_SEC as _t
    except ImportError:
        _t = 60.0
    _conn = min(20, _t * 0.3)
    _read = min(60, _t)
    return RequestsTransport(connection_timeout=_conn, read_timeout=_read)


def _create_vision_client_impl() -> Optional[ImageAnalysisClient]:
    """Create Azure Vision client (used by cache or fallback)."""
    try:
        transport = _make_vision_transport()
        return ImageAnalysisClient(
            endpoint=AZURE_VISION_ENDPOINT.rstrip("/"),
            credential=AzureKeyCredential(AZURE_VISION_KEY),
            transport=transport,
        )
    except TypeError:
        # SDK ancien : transport non supporté
        try:
            return ImageAnalysisClient(
                endpoint=AZURE_VISION_ENDPOINT.rstrip("/"),
                credential=AzureKeyCredential(AZURE_VISION_KEY),
            )
        except Exception as e:
            print(f"Azure Vision initialization failed: {type(e).__name__}: {e}")
            return None
    except Exception as e:
        print(f"Azure Vision initialization failed: {type(e).__name__}: {e}")
        return None


# Cached Vision client for Streamlit (survives reruns and importlib.reload)
try:
    import streamlit as st
    @st.cache_resource
    def _load_vision_client():
        return _create_vision_client_impl()
    _CACHED_VISION_LOADER = _load_vision_client
except Exception:
    _CACHED_VISION_LOADER = None


def get_vision_client() -> Optional[ImageAnalysisClient]:
    """Return cached Vision client when in Streamlit (avoids recreation on rerun)."""
    if _CACHED_VISION_LOADER is not None:
        return _CACHED_VISION_LOADER()
    global vision_client
    if vision_client is None:
        vision_client = _create_vision_client_impl()
    return vision_client




def get_openai_client() -> Optional[AzureOpenAI]:
    global openai_client
    if openai_client is None:
        try:
            openai_client = AzureOpenAI(
                api_key=AZURE_OPENAI_API_KEY,
                api_version="2024-02-15-preview",
                azure_endpoint=AZURE_OPENAI_ENDPOINT.rstrip("/")
            )
        except Exception as e:
            print(f"Azure OpenAI initialization failed: {type(e).__name__}: {e}")
            return None
    return openai_client


# ============================================================
# DEFECT HISTORIZATION
# ============================================================

def _ensure_defects_file(path: str) -> List[Dict]:
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return []


def record_defect(defect: Dict, output_dir: str) -> None:
    """Persist defect to historization file."""
    path = os.path.join(output_dir, DEFECTS_HISTORY_FILE)
    history = _ensure_defects_file(path)
    entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "frame": defect.get("frame"),
        "bbox": defect.get("bbox"),
        "fruit_type": defect.get("type", "Unknown"),
        "quality": defect.get("quality", "Defected"),
        "confidence": defect.get("confidence", 0),
        "crop_path": defect.get("crop", ""),
        "video_source": defect.get("video_source", ""),
    }
    history.append(entry)
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
    except IOError as e:
        print(f"Could not save defect history: {e}")


def load_defects_history(output_dir: str) -> List[Dict]:
    """Load full defect historization. Tries files_analyz/history first, then root."""
    files_analyz_history = os.path.join(output_dir, "files_analyz", "history", DEFECTS_HISTORY_FILE)
    if os.path.isfile(files_analyz_history):
        return _ensure_defects_file(files_analyz_history)
    path = os.path.join(output_dir, DEFECTS_HISTORY_FILE)
    return _ensure_defects_file(path)


# ============================================================
# SMART SHELF HISTORIZATION
# ============================================================

def record_shelf_event(state: str, count: int, frame: int, video_source: str, output_dir: str, **kwargs) -> None:
    """Persist shelf event (refill, empty, etc) to historization file."""
    path = os.path.join(output_dir, SHELF_HISTORY_FILE)
    history = _ensure_defects_file(path)
    entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "state": state,
        "count": count,
        "frame": frame,
        "video_source": video_source,
        "screenshot": kwargs.get("screenshot", ""),
        "reason": kwargs.get("reason", ""),
        "quality_alert": kwargs.get("quality_alert", False),
        "density": kwargs.get("density", 0.0),
        "freshness": kwargs.get("freshness", "N/A"),
        "organization": kwargs.get("organization", "N/A"),
        "severity": kwargs.get("severity", "LOW")
    }
    history.append(entry)
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
    except IOError as e:
        print(f"Could not save shelf history: {e}")


def load_shelf_history(output_dir: str) -> List[Dict]:
    """Load full shelf event history. Tries files_analyz/history first, then root."""
    files_analyz_history = os.path.join(output_dir, "files_analyz", "history", SHELF_HISTORY_FILE)
    if os.path.isfile(files_analyz_history):
        return _ensure_defects_file(files_analyz_history)
    path = os.path.join(output_dir, SHELF_HISTORY_FILE)
    return _ensure_defects_file(path)


def load_hybrid_detections(output_dir: str) -> List[Dict]:
    """Load detections with frame and track_id (from last hybrid run). Tries files_analyz/results first."""
    path = os.path.join(output_dir, "files_analyz", "results", "hybrid_detections.json")
    if not os.path.isfile(path):
        path = os.path.join(output_dir, "hybrid_detections.json")
    if not os.path.isfile(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def _iou(box_a: List[float], box_b: List[float]) -> float:
    """IoU entre deux bbox [x1,y1,x2,y2]. Retourne 0 si pas d'intersection."""
    ax1, ay1, ax2, ay2 = box_a[0], box_a[1], box_a[2], box_a[3]
    bx1, by1, bx2, by2 = box_b[0], box_b[1], box_b[2], box_b[3]
    ix1 = max(ax1, bx1)
    iy1 = max(ay1, by1)
    ix2 = min(ax2, bx2)
    iy2 = min(ay2, by2)
    if ix2 <= ix1 or iy2 <= iy1:
        return 0.0
    inter = (ix2 - ix1) * (iy2 - iy1)
    area_a = (ax2 - ax1) * (ay2 - ay1)
    area_b = (bx2 - bx1) * (by2 - by1)
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0


def _nms_boxes(objs: List[Dict], iou_threshold: float = 0.45) -> List[Dict]:
    """Supprime les boîtes qui se chevauchent trop (IoU > seuil), garde les plus grandes en priorité."""
    if not objs:
        return []
    kept = []
    for o in objs:
        bbox = o.get("bbox", [0, 0, 0, 0])
        overlap = False
        for k in kept:
            if _iou(bbox, k.get("bbox", [])) >= iou_threshold:
                overlap = True
                break
        if not overlap:
            kept.append(o)
    return kept


_esrgan_upsampler = None


def upscale_frame_realesrgan(frame: np.ndarray) -> np.ndarray:
    """
    Super-résolution optionnelle avec Real-ESRGAN (x2). Retourne la frame inchangée si Real-ESRGAN non dispo.
    Améliore la qualité pour Azure Vision et YOLO en live (augmente la latence). Activer via STREAM_UPSCALE_ESRGAN=1.
    """
    global _esrgan_upsampler
    if not STREAM_UPSCALE_ESRGAN or frame is None or frame.size == 0:
        return frame
    try:
        if _esrgan_upsampler is None:
            try:
                from basicsr.archs.rrdbnet_arch import RRDBNet
                from realesrgan import RealESRGANer
                import os as _os
                _model_path = _os.environ.get("REALESRGAN_MODEL_PATH", "")
                if not _model_path or not _os.path.isfile(_model_path):
                    return frame
                model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=6, num_grow_ch=32, scale=2)
                _esrgan_upsampler = RealESRGANer(scale=2, model_path=_model_path, model=model, tile=256)
            except Exception:
                _esrgan_upsampler = False
                return frame
        if _esrgan_upsampler is False:
            return frame
        out, _ = _esrgan_upsampler.enhance(frame, outscale=2)
        return out
    except Exception:
        return frame


def _apply_image_filter(frame: np.ndarray, filter_name: str, kernel_size: int = 5) -> np.ndarray:
    """
    Applique un filtre image optionnel. Différences en termes image :
    - bilateral : débruitage en préservant les contours (idéal fruits/rayon).
    - gaussian   : flou gaussien, réduit bruit, adoucit les bords.
    - median     : filtre médian, bon pour bruit poivre/sel, préserve bords.
    - clahe      : contraste adaptatif (LAB), améliore détails ombre/lumière.
    - other     : bilateral + CLAHE (qualité max).
    """
    if frame is None or frame.size == 0:
        return frame
    k = max(3, min(7, kernel_size | 1))
    try:
        if filter_name == "bilateral":
            return cv2.bilateralFilter(frame, d=5, sigmaColor=45, sigmaSpace=45)
        if filter_name == "gaussian":
            return cv2.GaussianBlur(frame, (k, k), 0)
        if filter_name == "median":
            return cv2.medianBlur(frame, k)
        if filter_name == "clahe":
            lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            return cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)
        if filter_name == "other":
            out = cv2.bilateralFilter(frame, d=5, sigmaColor=45, sigmaSpace=45)
            lab = cv2.cvtColor(out, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            return cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)
    except Exception:
        pass
    return frame


def preprocess_frame_for_stream(frame: np.ndarray) -> np.ndarray:
    """
    Prétraitement frame pour streaming : optionnel Real-ESRGAN, puis filtre image (bilateral, gaussian, median, clahe, other).
    Conserve qualité fruits + rayon pour Azure Vision et YOLO.
    """
    out, _, _ = preprocess_frame_for_stream_with_resolution(frame)
    return out


def preprocess_frame_for_stream_with_resolution(
    frame: np.ndarray,
    filter_override: Optional[str] = None,
    kernel_size_override: Optional[int] = None,
) -> tuple:
    """
    Comme preprocess_frame_for_stream mais retourne (frame, resolution_avant, resolution_apres).
    resolution_avant/apres = (width, height) en pixels.
    filter_override: si fourni, utilisé à la place de STREAM_FILTER_IMAGE (ex. choix liste déroulante).
    kernel_size_override: si fourni, utilisé pour gaussian/median (3, 5 ou 7).
    """
    if frame is None or frame.size == 0:
        return frame, (0, 0), (0, 0)
    h, w = frame.shape[:2]
    res_before = (w, h)
    work = frame
    if STREAM_UPSCALE_ESRGAN:
        work = upscale_frame_realesrgan(work)
    h2, w2 = work.shape[:2]
    res_after = (w2, h2)
    filter_name = (filter_override or STREAM_FILTER_IMAGE or "none").strip().lower()
    if not filter_override and STREAM_DENOISE and filter_name == "none":
        filter_name = "bilateral"
    k = kernel_size_override if kernel_size_override in (3, 5, 7) else STREAM_KERNEL_SIZE
    if filter_name and filter_name not in ("none", "realesrgan"):
        work = _apply_image_filter(work, filter_name, k)
    elif filter_name == "none" and STREAM_USE_CLAHE:
        work = _apply_image_filter(work, "clahe", k)
    return work, res_before, res_after


def filter_detections_for_stream(detections: List[Dict], frame_height: int, frame_width: int) -> List[Dict]:
    """
    Filtre léger pour streaming temps réel :
    - Mode direct (STREAM_FILTER_STRICT=False) : garde toutes les détections, seulement taille min bbox + NMS (max recall, latence min).
    - Mode strict : en plus, seuil confiance et exclusion de tags (unknown, etc.).
    Azure renvoie souvent "Object" pour des détections valides — ne pas l'exclure en mode direct.
    """
    if not detections:
        return []
    out = []
    for d in detections:
        bbox = d.get("bbox", [0, 0, 0, 0])
        if len(bbox) < 4:
            continue
        x1, y1, x2, y2 = bbox[0], bbox[1], bbox[2], bbox[3]
        bw = max(0, x2 - x1)
        bh = max(0, y2 - y1)
        if bw < 8 or bh < 8:
            continue
        area = bw * bh
        if area < STREAM_MIN_BOX_AREA:
            continue
        if STREAM_FILTER_STRICT:
            conf = float(d.get("confidence", 0))
            if conf < STREAM_MIN_CONFIDENCE:
                continue
            tag = (d.get("type") or d.get("azure_tag") or "").strip().lower()
            if tag and tag in STREAM_EXCLUDE_TAGS:
                continue
            if not tag or tag in ("", "unknown"):
                continue
        out.append(d)
    out.sort(key=lambda o: (o["bbox"][2] - o["bbox"][0]) * (o["bbox"][3] - o["bbox"][1]), reverse=True)
    return _nms_boxes(out, iou_threshold=STREAM_NMS_IOU)


# ============================================================
# AZURE VISION - ROBUST OBJECT DETECTION
# ============================================================

def detect_objects_azure(frame: np.ndarray) -> List[Dict]:
    """Azure Computer Vision object detection with retries and error handling."""
    client = get_vision_client()
    if client is None:
        return []

    scale_x, scale_y = 1.0, 1.0
    orig_h, orig_w = frame.shape[:2]
    try:
        # Réduire la taille si trop grande (évite blocage / timeout sur gros frames)
        work = frame
        try:
            from config import LIVE_VISION_MAX_DIM as _max_dim
        except ImportError:
            _max_dim = 1280
        if _max_dim > 0 and max(orig_h, orig_w) > _max_dim:
            if orig_w >= orig_h:
                new_w = _max_dim
                new_h = int(orig_h * _max_dim / orig_w)
            else:
                new_h = _max_dim
                new_w = int(orig_w * _max_dim / orig_h)
            work = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_AREA)
            scale_x = orig_w / new_w
            scale_y = orig_h / new_h
        _, buffer = cv2.imencode(".jpg", work)
        if buffer is None:
            return []
        image_data = buffer.tobytes()
        if len(image_data) < 100:
            return []
    except Exception:
        return []

    for attempt in range(MAX_RETRIES):
        try:
            result = client.analyze(
                image_data=image_data,
                visual_features=[VisualFeatures.OBJECTS]
            )
            objs = []
            if result.objects and result.objects.list:
                for obj in result.objects.list:
                    if not obj.bounding_box:
                        continue
                    bw, bh = obj.bounding_box.width, obj.bounding_box.height
                    if bw < 8 or bh < 8:
                        continue
                    area = bw * bh
                    if area < VISION_MIN_BOX_AREA:
                        continue
                    tag = obj.tags[0] if obj.tags else None
                    tag_name = tag.name if tag else "Object"
                    conf = getattr(tag, "confidence", None)
                    if conf is not None and hasattr(tag, "confidence"):
                        try:
                            if float(tag.confidence) < VISION_CONFIDENCE_THRESHOLD:
                                continue
                        except (TypeError, ValueError):
                            pass
                    x1 = obj.bounding_box.x * scale_x
                    y1 = obj.bounding_box.y * scale_y
                    x2 = (obj.bounding_box.x + bw) * scale_x
                    y2 = (obj.bounding_box.y + bh) * scale_y
                    objs.append({
                        "bbox": [x1, y1, x2, y2],
                        "azure_tag": tag_name,
                        "azure_confidence": float(conf) if conf is not None else 0.5,
                    })
            # Trier par surface décroissante (plus gros objets en premier = plus visibles)
            objs.sort(key=lambda o: (o["bbox"][2] - o["bbox"][0]) * (o["bbox"][3] - o["bbox"][1]), reverse=True)
            # NMS léger : supprimer les boîtes très chevauchantes (même fruit détecté plusieurs fois)
            objs = _nms_boxes(objs, iou_threshold=0.45)
            print(f"DEBUG: detect_objects_azure - Result: {len(objs)} objects found")
            return objs
        except HttpResponseError as e:
            print(f"DEBUG: detect_objects_azure - HttpResponseError: {e}")
            if e.response and e.response.status_code == 429:
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY * (attempt + 1))
                    continue
            return []
        except (ServiceRequestError, ConnectionError, TimeoutError) as e:
            print(f"DEBUG: detect_objects_azure - Network Error: {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY * (attempt + 1))
                continue
            return []
        except Exception as e:
            print(f"DEBUG: detect_objects_azure - Unexpected Error: {type(e).__name__}: {e}")
            return []
    return []


def detect_objects_azure_live(frame: np.ndarray, tracker=None) -> List[Dict]:
    """
    Azure Computer Vision object detection optimized for live stream:
    - Same model version as standard detection for accuracy consistency.
    - No internal pre-processing (handled by dashboard) to avoid double-filtering.
    - JPEG quality 98 for detail preservation.
    """
    client = get_vision_client()
    if client is None:
        return []

    orig_h, orig_w = frame.shape[:2]
    work = frame.copy()
    scale_x, scale_y = 1.0, 1.0
    
    # Resize only if extremely large to save bandwidth, but keep resolution for accuracy
    if LIVE_VISION_MAX_DIM > 0 and max(orig_h, orig_w) > LIVE_VISION_MAX_DIM:
        if orig_w >= orig_h:
            new_w = LIVE_VISION_MAX_DIM
            new_h = int(orig_h * LIVE_VISION_MAX_DIM / orig_w)
        else:
            new_h = LIVE_VISION_MAX_DIM
            new_w = int(orig_w * LIVE_VISION_MAX_DIM / orig_h)
        work = cv2.resize(work, (new_w, new_h), interpolation=cv2.INTER_AREA)
        scale_x = orig_w / new_w
        scale_y = orig_h / new_h

    try:
        # Use high JPEG quality for detection precision
        encode_params = [cv2.IMWRITE_JPEG_QUALITY, 98]
        _, buffer = cv2.imencode(".jpg", work, encode_params)
        if buffer is None:
            return []
        image_data = buffer.tobytes()
        if len(image_data) < 100:
            return []
    except Exception:
        return []

    # Request OBJECTS + TAGS (TAGS used as fallback when 0 objects, e.g. fruits on phone screen)
    features = [VisualFeatures.OBJECTS, VisualFeatures.TAGS]
    for attempt in range(LIVE_MAX_RETRIES):
        try:
            result = client.analyze(
                image_data=image_data,
                visual_features=features,
                language=VISION_LIVE_LANGUAGE or "en",
                model_version="latest",
            )
            objs = []
            if result.objects and result.objects.list:
                for obj in result.objects.list:
                    if not obj.bounding_box:
                        continue
                    w, h = obj.bounding_box.width, obj.bounding_box.height
                    if w < 8 or h < 8:
                        continue
                    area = w * h
                    if area < LIVE_VISION_MIN_BOX_AREA:
                        continue
                        
                    tag = obj.tags[0] if obj.tags else None
                    tag_name = tag.name if tag else "Object"
                    conf = getattr(tag, "confidence", None)
                    if conf is not None and hasattr(tag, "confidence"):
                        try:
                            # Use same threshold as detect_objects_azure for consistency
                            if float(tag.confidence) < LIVE_VISION_CONFIDENCE_THRESHOLD:
                                continue
                        except (TypeError, ValueError):
                            pass
                            
                    x1 = obj.bounding_box.x
                    y1 = obj.bounding_box.y
                    x2 = x1 + w
                    y2 = y1 + h
                    if scale_x != 1.0 or scale_y != 1.0:
                        x1, x2 = x1 * scale_x, x2 * scale_x
                        y1, y2 = y1 * scale_y, y2 * scale_y
                        
                    objs.append({
                        "bbox": [x1, y1, x2, y2],
                        "azure_tag": tag_name,
                        "azure_confidence": float(conf) if conf is not None else 0.5,
                    })
            # Sort by area descending
            objs.sort(key=lambda o: (o["bbox"][2] - o["bbox"][0]) * (o["bbox"][3] - o["bbox"][1]), reverse=True)
            objs = _nms_boxes(objs, iou_threshold=STREAM_NMS_IOU)

            # Fallback: when 0 objects (e.g. fruits on phone/tablet screen), use image-level TAGS
            tag_list = getattr(result.tags, "list", result.tags) if result.tags else []
            if not objs and tag_list:
                FRUIT_TAGS = frozenset({"food", "fruit", "banana", "apple", "orange", "grape", "grapes", "mango", "lemon", "lime", "strawberry", "peach", "pear", "kiwi", "melon", "watermelon", "pineapple", "papaya", "avocado", "tomato", "vegetable"})
                for t in tag_list:
                    name = getattr(t, "name", None) or str(t)
                    if not name:
                        continue
                    tag_lower = name.strip().lower()
                    if tag_lower in FRUIT_TAGS:
                        conf = getattr(t, "confidence", 0.5)
                        if conf is not None and float(conf) >= max(0.2, LIVE_VISION_CONFIDENCE_THRESHOLD):
                            # Full-frame synthetic detection (fruits on screen often not localized)
                            objs.append({
                                "bbox": [0, 0, orig_w, orig_h],
                                "azure_tag": name if tag_lower != "food" else "Fruit",
                                "azure_confidence": float(conf) if conf is not None else 0.5,
                            })
                            break  # One fallback detection is enough

            return objs
        except HttpResponseError as e:
            if e.response and e.response.status_code == 429 and attempt < LIVE_MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY * (attempt + 1))
                continue
            return []
        except (ServiceRequestError, ConnectionError, TimeoutError):
            if attempt < LIVE_MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY * (attempt + 1))
                continue
            return []
        except Exception:
            return []
    return []


# ============================================================
# GPT-4o QUALITY CLASSIFICATION
# ============================================================

# Circuit breaker global pour GPT-4o (évite 429 en boucle)
_gpt_circuit_breaker_active_until = 0.0

def classify_crop_gpt4o(crop: np.ndarray) -> Dict[str, Any]:
    """Classify fruit quality via Azure OpenAI with robust error handling."""
    global _gpt_circuit_breaker_active_until
    client = get_openai_client()
    default = {"type": "Unknown", "quality": "Unknown", "confidence": 0.0}
    
    # Check circuit breaker
    if time.time() < _gpt_circuit_breaker_active_until:
        return default

    if client is None:
        return default

    try:
        # Upscale tiny crops so GPT-4o can see details (min 224px on shortest side)
        _MIN_DIM = 224
        _ch, _cw = crop.shape[:2]
        if _ch < _MIN_DIM or _cw < _MIN_DIM:
            _scale = max(_MIN_DIM / max(_ch, 1), _MIN_DIM / max(_cw, 1))
            crop = cv2.resize(crop, (int(_cw * _scale), int(_ch * _scale)), interpolation=cv2.INTER_CUBIC)
        # Also cap maximum size to avoid excessive token usage (max 640px)
        _MAX_DIM = 640
        _ch2, _cw2 = crop.shape[:2]
        if max(_ch2, _cw2) > _MAX_DIM:
            _sc2 = _MAX_DIM / max(_ch2, _cw2)
            crop = cv2.resize(crop, (int(_cw2 * _sc2), int(_ch2 * _sc2)), interpolation=cv2.INTER_AREA)
        _, buffer = cv2.imencode(".jpg", crop, [cv2.IMWRITE_JPEG_QUALITY, 90])
        if buffer is None or buffer.size < 50:
            return default
        img_base64 = base64.b64encode(buffer.tobytes()).decode("utf-8")
    except Exception:
        return default

    prompt = """You are an expert produce quality inspector specializing in retail fruit assessment.

TASK: Analyze THIS specific fruit crop/item and determine its type and quality condition.

1. FRUIT TYPE IDENTIFICATION:
Common Categories to Consider:
- Apples (Red, Green, Golden, Gala, Granny Smith)
- Citrus (Orange, Lemon, Lime, Grapefruit, Mandarin)
- Tropical (Banana, Mango, Pineapple, Papaya, Dragon Fruit)
- Berries (Strawberry, Blueberry, Raspberry, Blackberry)
- Stone Fruits (Peach, Plum, Apricot, Cherry, Nectarine)
- Melons (Watermelon, Cantaloupe, Honeydew)
- Other (Grapes, Kiwi, Pomegranate, Avocado, Pear, etc )

Use specific color/variety descriptors when visible (e.g., "Red Apple" not just "Apple")
Identify both small fruits (Strawberry, Grape, Blueberry, Raspberry) and large ones (Pineapple, Watermelon, Melon) when they are clearly visible in the crop.
Focus on THE MOST PROMINENT fruit in this image crop.
If multiple types are equally visible, identify the one in best focus.

VISUAL DISCRIMINATION GUIDE - Critical for Similar Fruits:
When uncertain between similar fruits, use these specific visual markers:

APPLES vs PEACHES (Common Confusion):
- Apple: SMOOTH GLOSSY skin (shiny/reflective), spherical or slightly flattened shape, visible small dark spot at top (stem cavity), firm appearance
- Peach: FUZZY VELVET skin texture (matte/dull), visible vertical crease/seam running top to bottom, softer rounder appearance, orange-pink tones

ORANGES vs MANDARINS/TANGERINES:
- Orange: Thick dimpled/pebbled skin, larger size (tennis ball), tight skin adhering to fruit
- Mandarin/Tangerine: Thin smooth skin, smaller (golf ball), loose puffy skin that peels easily

PLUMS vs LARGE GRAPES:
- Plum: 4-7cm diameter, single fruit, visible white dusty bloom coating, oval/round with slight point
- Grape: 1-2cm, grows in clusters, translucent appearance when backlit

LEMONS vs LIMES:
- Lemon: Bright yellow, larger, oval/elliptical with nipples at ends
- Lime: Green (or yellow-green when ripe), smaller, rounder shape

NECTARINES vs PEACHES:
- Nectarine: SMOOTH glossy skin like apple, no fuzz, deeper red-orange colors
- Peach: FUZZY skin, softer pastel colors

Decision Process When Uncertain:
1. Check TEXTURE first (smooth/glossy vs fuzzy/matte vs dimpled)
2. Look for DISTINCTIVE FEATURES (seam, stem cavity, bloom, fuzz)
3. Consider SIZE and SHAPE proportions
4. If still ambiguous, select the more COMMON retail variety
5. Lower confidence score (0.60-0.75) for borderline cases

2. QUALITY ASSESSMENT (select ONE primary condition):
Standard Categories:
- Fresh: Perfect condition, optimal color, firm, no defects
- Good: Ripe, minor natural variations, suitable for sale
- Slightly Overripe: Past peak, very soft, some darkening
- Underripe: Not ready, very firm, greenish tint
- Bruised: Noticeable soft spots or discoloration
- Damaged: Physical cuts, cracks, punctures
- Rotten: Advanced decay, dark/mushy areas, foul appearance
- Moldy: Visible mold growth (fuzzy, unusual colors)

You may combine if truly both apply: "Bruised and Moldy", "Overripe with Soft Spots"

3. CONFIDENCE SCORING:
- 0.90-1.00: Crystal clear view, all identifying features visible
- 0.75-0.89: Good visibility, minor angle/lighting issues
- 0.60-0.74: Partial obstruction, some uncertainty
- 0.40-0.59: Poor quality image, significant ambiguity
- 0.00-0.39: Cannot reliably identify (use "Unknown")

CRITICAL RULES:
- Return ONLY valid JSON: {{"type": "Fruit Name", "quality": "Condition", "confidence": 0.XX}}
- NO markdown, NO backticks, NO extra text
- Be conservative with confidence scores for ambiguous cases
- If completely unclear: {{"type": "Unknown", "quality": "Unknown", "confidence": 0.0}}

Valid Example Outputs:
{{"type": "Banana", "quality": "Rotten", "confidence": 0.92}}
{{"type": "Red Apple", "quality": "Fresh", "confidence": 0.95}}
{{"type": "Mango", "quality": "Bruised and Moldy", "confidence": 0.78}}
{{"type": "Strawberry", "quality": "Slightly Overripe", "confidence": 0.85}}"""

    def _parse_retry_after(err: Exception) -> float:
        """Parse 'retry after N seconds' from Azure/OpenAI rate limit error. Returns seconds to wait (min 6, max 60)."""
        s = str(err)
        m = re.search(r"retry after (\d+)\s*second", s, re.I)
        if m:
            return min(60, max(6, float(m.group(1))))
        return 7.0

    max_attempts = max(MAX_RETRIES, GPT_RATE_LIMIT_RETRY_ATTEMPTS)
    for attempt in range(max_attempts):
        try:
            response = client.chat.completions.create(
                model=AZURE_OPENAI_DEPLOYMENT,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are a world-class fruit quality expert capable of identifying any fruit variety and accurately assessing its condition. Always respond with valid JSON only, no additional formatting or text."
                    },
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url", 
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{img_base64}",
                                    "detail": "high"
                                }
                            },
                        ],
                    },
                ],
                temperature=0.1,  # Très bas pour cohérence maximale
                max_tokens=200,   # Un peu plus pour descriptions détaillées
                response_format={"type": "json_object"}  # Force le format JSON
            )
                
            txt = (response.choices[0].message.content or "").strip()
            if "```json" in txt:
                txt = txt.split("```json")[1].split("```")[0].strip()
            elif "```" in txt:
                txt = txt.split("```")[1].split("```")[0].strip()
            data = json.loads(txt)
            if isinstance(data, dict):
                data.setdefault("type", "Unknown")
                data.setdefault("quality", "Unknown")
                data.setdefault("confidence", 0.0)
                return data
            return default
        except json.JSONDecodeError as e:
            print(f"DEBUG: classify_crop_gpt4o - JSON Error: {e} | Content: {txt}")
            return default
        except BadRequestError as e:
            err_str = str(e).lower()
            if "content_filter" in err_str or "responsibleaipolicyviolation" in err_str:
                # Image or prompt blocked by Azure content policy (e.g. violence filter); use fallback silently
                return default
            print(f"DEBUG: classify_crop_gpt4o - API BadRequest: {e}")
            return default
        except (HttpResponseError, Exception) as e:
            print(f"DEBUG: classify_crop_gpt4o - API Error: {type(e).__name__}: {e}")
            is_rate_limit = (
                (RateLimitError is not None and type(e).__name__ == "RateLimitError")
                or "rate limit" in str(e).lower()
            )
            if is_rate_limit:
                # Activate circuit breaker — respect Retry-After header if present, else 10s
                _wait = _parse_retry_after(e)
                _cb_until = time.time() + min(_wait, 12.0)
                _gpt_circuit_breaker_active_until = _cb_until
                print(f"DEBUG: classify_crop_gpt4o - Rate limit 429, Circuit Breaker ON for {_wait:.0f}s")
                time.sleep(min(1.0, _wait))
                return default
            # If not a rate limit error or max attempts reached, return default
            return default
    return default


# Tags Azure considérés comme génériques : on les remplace par le nom du fruit + qualité réelle via GPT-4o en live
LIVE_GENERIC_TAGS = frozenset({"food", "object", "unknown", ""})


def enrich_live_detections_with_gpt4o(
    frame: np.ndarray,
    detections: List[Dict],
    max_crops: int = 5,
    refine_quality_only: bool = False,
) -> None:
    """
    Enrichit les détections live avec GPT-4o : nom du fruit et qualité réelle (Rotten, Fresh, Good, etc.).
    - Si type Azure est générique (Food, Object) → remplace par le type + qualité retournés par GPT.
    - Si refine_quality_only=False (défaut), on appelle GPT aussi pour les détections déjà nommées afin de corriger la qualité (ex. fruit pourri étiqueté Good → Rotten).
    Modifie detections en place.
    """
    if not detections:
        return
    client = get_openai_client()
    if client is None:
        return
    h, w = frame.shape[:2]
    n_calls = 0
    for det in detections:
        if n_calls >= max_crops:
            break
        tag = (det.get("type") or det.get("azure_tag") or "").strip().lower()
        # Appeler GPT si tag générique (pour nom + qualité) ou si on veut toujours la vraie qualité
        if not refine_quality_only and tag not in LIVE_GENERIC_TAGS:
            continue
        if refine_quality_only and tag in LIVE_GENERIC_TAGS:
            continue
        bbox = det.get("bbox", [0, 0, 0, 0])
        if len(bbox) < 4:
            continue
        x1 = max(0, int(bbox[0]))
        y1 = max(0, int(bbox[1]))
        x2 = min(w, int(bbox[2]))
        y2 = min(h, int(bbox[3]))
        if x2 <= x1 or y2 <= y1 or (x2 - x1) < 10 or (y2 - y1) < 10:
            continue
        crop = frame[y1:y2, x1:x2]
        if crop.size < 100:
            continue
        n_calls += 1
        if n_calls > 1:
            time.sleep(GPT_DELAY_BETWEEN_CROPS_SEC)
        analysis = classify_crop_gpt4o(crop)
        gpt_type = (analysis.get("type") or "").strip()
        gpt_quality = (analysis.get("quality") or "").strip()
        if gpt_type and gpt_type.lower() not in LIVE_GENERIC_TAGS:
            det["type"] = gpt_type
        if gpt_quality and gpt_quality.lower() not in ("unknown", "n/a", ""):
            det["quality"] = gpt_quality
        if analysis.get("confidence") is not None:
            try:
                det["confidence"] = float(analysis["confidence"])
            except (TypeError, ValueError):
                pass


def enrich_live_detections_with_gpt4o_all_quality(
    frame: np.ndarray,
    detections: List[Dict],
    max_crops: int = 5,
) -> None:
    """
    Enrichit toutes les détections (jusqu'à max_crops) avec la qualité réelle GPT-4o,
    et le nom du fruit si le tag Azure est générique (Food, Object). Corrige les faux "Good" sur fruits pourris.
    """
    if not detections or get_openai_client() is None:
        return
    h, w = frame.shape[:2]
    n_calls = 0
    for det in detections:
        if n_calls >= max_crops:
            break
        bbox = det.get("bbox", [0, 0, 0, 0])
        if len(bbox) < 4:
            continue
        x1, y1 = max(0, int(bbox[0])), max(0, int(bbox[1]))
        x2, y2 = min(w, int(bbox[2])), min(h, int(bbox[3]))
        if x2 <= x1 or y2 <= y1 or (x2 - x1) < 10 or (y2 - y1) < 10:
            continue
        crop = frame[y1:y2, x1:x2]
        if crop.size < 100:
            continue
        n_calls += 1
        if n_calls > 1:
            time.sleep(GPT_DELAY_BETWEEN_CROPS_SEC)
        analysis = classify_crop_gpt4o(crop)
        gpt_type = (analysis.get("type") or "").strip()
        gpt_quality = (analysis.get("quality") or "").strip()
        tag = (det.get("type") or det.get("azure_tag") or "").strip().lower()
        if gpt_type and gpt_type.lower() not in LIVE_GENERIC_TAGS:
            det["type"] = gpt_type
        elif tag in LIVE_GENERIC_TAGS and gpt_type:
            det["type"] = gpt_type
        if gpt_quality and gpt_quality.lower() not in ("unknown", "n/a", ""):
            det["quality"] = gpt_quality
        if analysis.get("confidence") is not None:
            try:
                det["confidence"] = float(analysis["confidence"])
            except (TypeError, ValueError):
                pass


def analyze_shelf_gpt4o(frame: np.ndarray, detections: List[Dict]) -> Dict[str, Any]:
    """
    Enhanced shelf analysis with mandatory zone detection and robust validation.
    """
    client = get_openai_client()
    n = len(detections)
    if client is None:
        return {"stock": {"state": "UNKNOWN", "density": 0.0}, "reason": "No client"}

    try:
        _, buffer = cv2.imencode(".jpg", frame)
        img_base64 = base64.b64encode(buffer.tobytes()).decode("utf-8")
    except Exception:
        return {"stock": {"state": "UNKNOWN", "density": 0.0}, "reason": "Encoding error"}

    prompt = f"""You are an EXPERT retail shelf auditor (auditeur rayon fruits & légumes) with 15+ years of experience in supermarket operations, quality control, and merchandising standards. Your analysis drives restocking decisions, loss prevention, and customer experience.

CONTEXT: {n} fruit/produce items detected by Azure AI Vision in this frame.

{"CRITICAL MIXED-SHELF RULE: Objects are detected, but there may also be VISUALLY EMPTY bins/trays in the same frame. You MUST generate a separate zone labeled 'Rayon partiellement vide' for each visually empty basket, bin, or tray you can see — even if other bins nearby contain fruit. This is a MIXED SHELF situation. DO NOT suppress partially empty zones just because some fruits are present." if n > 0 else ""}

EXPERT INSTRUCTION - REAL SHELF DETECTION:
You MUST identify the ACTUAL physical shelves/bins/trays visible in the image.
DO NOT create an arbitrary grid (2x2, 3x3, etc).
LOOK for real shelf structure in ALL orientations: horizontal dividers, VERTICAL dividers (between bins), and DIAGONAL edges (angled shelves, basket corners, tray boundaries).
For EACH visually empty bin/basket/tray you see, create a zone labeled 'Rayon partiellement vide' with bbox covering that area, severity='high', and shelf_level indicating its position.

EXPERT ANALYSIS FRAMEWORK (méthodologie auditeur rayon):

1. ÉTAT GLOBAL DU RAYON (shelf state):
Évaluez la zone visible comme un expert merchandising:
- FULL (Rayon plein): ≥70% de l'espace occupé, niveau de stock conforme aux standards
- LOW (Rayon à réapprovisionner): 30-70% occupé, réapprovisionnement recommandé
- PARTIAL (Rayon mixte): zones remplies ET zones vides côte à côte — signaler les deux
- EMPTY (Rayon vide): <30% occupé, action immédiate requise
- DENSITY: Ratio précis 0.0-1.0 (espace occupé / total)
- DISTRIBUTION: UNIFORM (répartition homogène), CLUSTERED (zones concentrées), SPARSE (dispersé)

2. DÉTECTION RÉELLE DES RAYONS (CRITIQUE — pas de grille arbitraire):

ÉTAPE 1 - IDENTIFIER LES STRUCTURES PHYSIQUES:
Look for these visual cues in ALL orientations (horizontal, vertical, diagonal):
- Horizontal: metal bars or dividers (lines across the image), stacked shelf levels
- Vertical: dividers between bins side-by-side, basket/tray vertical edges
- Diagonal: angled shelves, basket corners, tray boundaries, perspective edges
- Clear separation between levels or between adjacent bins
- Different background colors or textures between shelves
- Shadow lines indicating depth changes

ÉTAPE 2 - COMPTER LES NIVEAUX ET BACS:
Comptez les niveaux horizontaux ET les bacs côte à côte (vertical), typiquement 2-4 rangées et 1-4 colonnes

ÉTAPE 3 - CRÉER UNE ZONE PAR RAYON RÉEL:
For EACH physical shelf level you identified:
- Measure its ACTUAL vertical position in the image
- Set bbox to match the REAL shelf boundaries
- Label based on what you see IN THAT SPECIFIC SHELF

ZONE CLASSIFICATIONS (apply to each REAL shelf):
- EMPTY ZONE ("Rayon vide"): No product visible in this shelf
- FULL ZONE ("Rayon plein"): Well-stocked shelf, >80% capacity
- PARTIAL ZONE: Use labels like:
  * "Rayon partiellement vide" (partially empty)
  * "Rayon à remplir" (needs filling)

BBOX COORDINATES - MATCH REAL SHELVES:
- x1, y1, x2, y2 are normalized 0.0-1.0
- x1 = left edge of the shelf (usually 0.0 for full width)
- y1 = TOP edge of THIS shelf (measure carefully!)
- x2 = right edge of the shelf (usually 1.0 for full width)
- y2 = BOTTOM edge of THIS shelf (measure carefully!)

REAL SHELF BBOX EXAMPLES:
If you see 3 horizontal shelves stacked:
- Top shelf:    [0.0, 0.0, 1.0, 0.33]    ← First third of image
- Middle shelf: [0.0, 0.33, 1.0, 0.67]   ← Middle third
- Bottom shelf: [0.0, 0.67, 1.0, 1.0]    ← Bottom third

If you see 2 shelves with different heights:
- Top shelf (smaller):    [0.0, 0.0, 1.0, 0.25]
- Bottom shelf (larger):  [0.0, 0.25, 1.0, 1.0]

If you see baskets side by side on ONE shelf:
- Left basket:  [0.0, 0.4, 0.5, 0.8]
- Right basket: [0.5, 0.4, 1.0, 0.8]

3. INDICATEURS QUALITÉ (expert fruits & légumes):
- FRESH: Couleur vive, texture ferme, aucun défaut visible
- ACCEPTABLE: Légères altérations, maturité optimale approchante
- DEGRADED: Pourriture visible, décoloration, flétrissement
- Termes qualité: "pourri", "moisi", "abîmé", "meurtrissure", "avarié"

CRITICAL RULES:
- You MUST provide AT LEAST ONE zone with valid bbox coordinates
- DO NOT create arbitrary 2x2 or 3x3 grids
- MATCH zones to the ACTUAL physical shelf structure you see
- If you cannot clearly identify individual shelves, create ONE zone covering the entire visible area [0.0, 0.0, 1.0, 1.0]
- If a shelf has spoiled produce, mark quality issue even if state is FULL
- Use normalized bbox coordinates [x1, y1, x2, y2] where all values are 0.0-1.0

NIVEAUX DE SÉVÉRITÉ (priorité opérationnelle):
- critical: Rayon vide OU produit pourri détecté — action immédiate
- high: Rayon partiellement rempli OU dégradation qualité — réapprovisionnement prioritaire
- medium: Désorganisation mineure, stock acceptable
- low: Rayon bien approvisionné, bon état

OUTPUT FORMAT (valid JSON only):
{{
    "stock": {{
        "state": "FULL|LOW|EMPTY",
        "density": 0.XX,
        "distribution": "UNIFORM|CLUSTERED|SPARSE",
        "item_count": {n}
    }},
    "quality": {{
        "freshness": "FRESH|ACCEPTABLE|DEGRADED|N/A",
        "visual_condition": "PRISTINE|GOOD|DAMAGED",
        "spoilage_detected": true|false,
        "expiry_concerns": true|false
    }},
    "shelf_health": {{
        "organization": "ORGANIZED|DISORGANIZED|CHAOTIC",
        "cleanliness": "CLEAN|DUSTY|DIRTY",
        "facing_compliance": true|false
    }},
    "alerts": {{
        "restock_needed": true|false,
        "quality_issue": true|false,
        "immediate_action": true|false,
        "priority_level": "NONE|LOW|MEDIUM|HIGH|CRITICAL"
    }},
    "zones": [
        {{
            "label": "Rayon vide|Rayon plein|Rayon partiellement vide|Fruits pourris",
            "bbox": [x1, y1, x2, y2],
            "severity": "critical|high|medium|low",
            "quality_notes": "pourri|moisi|abime|<empty>",
            "shelf_level": "top|middle|bottom|<position description>"
        }}
    ],
    "timestamp_analysis": {{
        "detected_at": "{datetime.utcnow().isoformat()}Z",
        "transition_detected": "FILL|DEPLETE|STABLE|UNKNOWN"
    }},
    "reason": "<1-2 phrase d'évaluation professionnelle, en français uniquement (ex: Le rayon contient des produits avariés et des zones partiellement vides, réapprovisionnement et contrôle qualité requis.)>"
}}

EXAMPLE - REAL SHELF DETECTION:
If image shows 3 horizontal shelves:
{{
    "zones": [
        {{"label": "Rayon plein", "bbox": [0.0, 0.0, 1.0, 0.3], "severity": "low", "shelf_level": "top"}},
        {{"label": "Rayon partiellement vide", "bbox": [0.0, 0.3, 1.0, 0.65], "severity": "high", "shelf_level": "middle"}},
        {{"label": "Rayon vide", "bbox": [0.0, 0.65, 1.0, 1.0], "severity": "critical", "shelf_level": "bottom"}}
    ]
}}

IMPORTANT: Return ONLY the JSON object, no markdown formatting, no backticks, no explanatory text."""

    try:
        response = client.chat.completions.create(
            model=AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {
                    "role": "system", 
                    "content": """You are an EXPERT retail shelf auditor (auditeur rayon fruits & légumes) with deep knowledge of merchandising standards, restocking protocols, and quality control. Your assessments drive operational decisions.

RULES:
- Provide at least one zone with valid normalized bbox [x1, y1, x2, y2] (0.0-1.0).
- The "reason" field MUST be in French: 1-2 sentences, professional, actionable (e.g. "Rayon partiellement vide au niveau inférieur — réapprovisionnement recommandé avant rupture.").
- Use expert terminology: rayon, réapprovisionnement, densité, qualité, conformité.
- Respond ONLY with valid JSON, no markdown, no backticks."""
                },
                {
                    "role": "user", 
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url", 
                            "image_url": {"url": f"data:image/jpeg;base64,{img_base64}"}
                        }
                    ]
                }
            ],
            temperature=0.0,
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content.strip()
        
        # Nettoyage agressif du JSON
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join([l for l in lines if not l.strip().startswith("```")])
        content = content.replace("```json", "").replace("```", "").strip()
        
        out = json.loads(content)
        
        # VALIDATION STRICTE DES ZONES
        if not isinstance(out.get("zones"), list):
            out["zones"] = []
        
        if len(out["zones"]) == 0:
            # Forcer au moins une zone basée sur l'état détecté
            severity = "critical" if n < 3 else "high" if n < 8 else "low"
            label = "Rayon vide" if n < 3 else "Rayon partiellement vide" if n < 8 else "Rayon plein"
            out["zones"] = [{
                "label": label,
                "bbox": [0.0, 0.0, 1.0, 1.0],
                "severity": severity,
                "quality_notes": ""
            }]
        
        # Validation et correction des bboxes
        for zone in out["zones"]:
            bbox = zone.get("bbox", [])
            
            # Vérifier que bbox existe et a 4 valeurs
            if not isinstance(bbox, list) or len(bbox) != 4:
                zone["bbox"] = [0.0, 0.0, 0.5, 0.5]
                continue
            
            # Convertir en float et clipper entre 0 et 1
            try:
                x1 = max(0.0, min(1.0, float(bbox[0])))
                y1 = max(0.0, min(1.0, float(bbox[1])))
                x2 = max(0.0, min(1.0, float(bbox[2])))
                y2 = max(0.0, min(1.0, float(bbox[3])))
                
                # Assurer que x2 > x1 et y2 > y1
                if x2 <= x1:
                    x2 = min(1.0, x1 + 0.2)
                if y2 <= y1:
                    y2 = min(1.0, y1 + 0.2)
                
                zone["bbox"] = [x1, y1, x2, y2]
            except (ValueError, TypeError):
                zone["bbox"] = [0.0, 0.0, 0.5, 0.5]
            
            # Assurer que quality_notes existe
            if "quality_notes" not in zone:
                zone["quality_notes"] = ""
        
        return out
        
    except json.JSONDecodeError as e:
        print(f"DEBUG: JSON parse error: {e}")
        print(f"DEBUG: Raw content: {content[:200]}...")
        return _fallback_response(n)
    except Exception as e:
        print(f"DEBUG: analyze_shelf_gpt4o failed: {e}")
        return _fallback_response(n)


def _fallback_response(n: int) -> Dict[str, Any]:
    """Generate fallback response when GPT-4o fails."""
    # Seuils basés sur count
    if n == 0:
        state, priority, severity = "EMPTY", "CRITICAL", "critical"
        label = "Rayon vide"
    elif n <= 2:
        state, priority, severity = "EMPTY", "HIGH", "critical"
        label = "Rayon vide"
    elif n <= 7:
        state, priority, severity = "LOW", "MEDIUM", "high"
        label = "Rayon partiellement vide"
    else:
        state, priority, severity = "FULL", "LOW", "low"
        label = "Rayon plein"
    
    return {
        "stock": {
            "state": state,
            "density": min(1.0, n / 10.0),
            "distribution": "UNKNOWN",
            "item_count": n
        },
        "quality": {
            "freshness": "N/A",
            "visual_condition": "GOOD",
            "spoilage_detected": False,
            "expiry_concerns": False
        },
        "shelf_health": {
            "organization": "ORGANIZED",
            "cleanliness": "CLEAN",
            "facing_compliance": True
        },
        "alerts": {
            "restock_needed": n < 8,
            "quality_issue": False,
            "immediate_action": n < 3,
            "priority_level": priority
        },
        "zones": [{
            "label": label,
            "bbox": [0.0, 0.0, 1.0, 1.0],
            "severity": severity,
            "quality_notes": ""
        }],
        "timestamp_analysis": {
            "detected_at": f"{datetime.utcnow().isoformat()}Z",
            "transition_detected": "UNKNOWN"
        },
        "reason": f"Fallback: {n} items detected, AI analysis unavailable"
    }

# ============================================================
# PURE LOCAL GRID PRELIM — Phase 3 replacement for detector.analyze()
# Replicates empty_shelf_detector grid logic using already-cached detections.
# NO Azure Vision call. NO network. Pure geometry.
# ============================================================

def _compute_prelim_from_detections(
    detections: List[Dict],
    frame_height: int,
    frame_width: int,
    rows: int = None,
    cols: int = None,
    y_min: float = None,
    y_max: float = None,
    empty_threshold: float = None,
    low_threshold: float = None,
) -> Dict[str, Any]:
    """
    Compute a prelim dict equivalent to empty_shelf_detector.analyze() output,
    using ONLY the pre-computed detections — zero Azure / network calls.

    Compatible output keys used downstream:
      prelim["state"]          : "EMPTY" | "LOW" | "FULL"
      prelim["is_empty"]       : bool
      prelim["confidence"]     : float 0-1
      prelim["zones"]          : list of zone dicts (label, bbox, fill_ratio)
      prelim["grid"]           : 2-D list of cell dicts (for draw_grid_overlay)
      prelim["mixed_shelves"]  : bool
      prelim["details"]        : {global_density, empty_zones, full_zones, low_zones}
    """
    # Pull config defaults
    _rows = rows if rows is not None else SHELF_GRID_ROWS
    _cols = cols if cols is not None else SHELF_GRID_COLS
    _y_min = y_min if y_min is not None else SHELF_REGION_Y_MIN
    _y_max = y_max if y_max is not None else SHELF_REGION_Y_MAX
    _empty_thr = empty_threshold if empty_threshold is not None else SHELF_EMPTY_DENSITY
    _low_thr   = low_threshold   if low_threshold   is not None else SHELF_LOW_DENSITY

    n_cells = _rows * _cols
    h, w = frame_height, frame_width

    # Shelf region in pixels
    shelf_y1 = int(_y_min * h)
    shelf_y2 = int(_y_max * h)
    shelf_h  = max(1, shelf_y2 - shelf_y1)

    cell_h = shelf_h / _rows
    cell_w = w       / _cols

    # Build grid: 2D array of {row, col, occupied, centroid_count, fill_ratio, state}
    grid: List[List[Dict]] = []
    for r in range(_rows):
        row_cells = []
        for c in range(_cols):
            row_cells.append({
                "row": r, "col": c,
                "x1": int(c * cell_w),
                "y1": int(shelf_y1 + r * cell_h),
                "x2": int((c + 1) * cell_w),
                "y2": int(shelf_y1 + (r + 1) * cell_h),
                "centroid_count": 0,
                "fill_ratio": 0.0,
                "occupied": False,
                "state": "empty",
            })
        grid.append(row_cells)

    # Map each detection bbox centroid → grid cell
    for det in detections:
        bbox = det.get("bbox", [0, 0, 0, 0])
        if len(bbox) < 4:
            continue
        cx = (bbox[0] + bbox[2]) / 2.0
        cy = (bbox[1] + bbox[3]) / 2.0
        # Only count centroids inside the shelf region
        if cy < shelf_y1 or cy > shelf_y2:
            continue
        c_idx = min(_cols - 1, int(cx / max(1, cell_w)))
        r_idx = min(_rows - 1, int((cy - shelf_y1) / max(1, cell_h)))
        if 0 <= r_idx < _rows and 0 <= c_idx < _cols:
            grid[r_idx][c_idx]["centroid_count"] += 1
            grid[r_idx][c_idx]["occupied"] = True

    # Compute fill_ratio and state per cell
    max_per_cell = max(1, len(detections) / max(1, n_cells))
    for r in range(_rows):
        for c in range(_cols):
            cell = grid[r][c]
            ratio = min(1.0, cell["centroid_count"] / max_per_cell)
            cell["fill_ratio"] = round(ratio, 3)
            if cell["centroid_count"] == 0:
                cell["state"] = "empty"
            elif ratio < _empty_thr:
                cell["state"] = "low"
            elif ratio < _low_thr:
                cell["state"] = "partial"
            else:
                cell["state"] = "full"

    # Global metrics
    occupied_cells  = sum(1 for r in grid for c in r if c["occupied"])
    empty_cells     = n_cells - occupied_cells
    full_cells      = sum(1 for r in grid for c in r if c["state"] == "full")
    low_cells       = sum(1 for r in grid for c in r if c["state"] in ("low", "partial"))
    global_density  = occupied_cells / max(1, n_cells)

    # State
    if occupied_cells == 0:
        state, confidence = "EMPTY", 0.95
    elif global_density >= _low_thr:
        state, confidence = "FULL",  0.85
    elif global_density >= _empty_thr:
        state, confidence = "LOW",   0.80
    else:
        state, confidence = "EMPTY", 0.75

    is_empty = state == "EMPTY"
    mixed    = (empty_cells > 0) and (occupied_cells > 0)

    # Build zone list (one per grid row — mirrors empty_shelf_detector convention)
    zones: List[Dict] = []
    for r in range(_rows):
        row = grid[r]
        occ = sum(1 for c in row if c["occupied"])
        row_density = occ / max(1, _cols)
        if row_density == 0:
            label, sev = "Rayon vide", "critical"
        elif row_density < _empty_thr:
            label, sev = "Rayon partiellement vide", "high"
        elif row_density < _low_thr:
            label, sev = "Rayon à remplir", "medium"
        else:
            label, sev = "Rayon plein", "low"
        zones.append({
            "label": label,
            "severity": sev,
            "fill_ratio": round(row_density, 3),
            "bbox": [
                0.0,
                round((_y_min + r * (_y_max - _y_min) / _rows), 3),
                1.0,
                round((_y_min + (r + 1) * (_y_max - _y_min) / _rows), 3),
            ],
        })

    n_occ  = occupied_cells
    n_tot  = n_cells
    print(f"ZONE Frame ?: {len(detections)} items -> {n_occ}/{n_tot} zones = {global_density*100:.0f}% -> {state} | cached_grid (no Azure)")

    return {
        "state":         state,
        "is_empty":      is_empty,
        "confidence":    round(confidence, 3),
        "global_density": round(global_density, 4),
        "zones":         zones,
        "grid":          grid,
        "mixed_shelves": mixed,
        "details": {
            "global_density": round(global_density, 4),
            "occupied_zones": occupied_cells,
            "empty_zones":    empty_cells,
            "full_zones":     full_cells,
            "low_zones":      low_cells,
            "total_zones":    n_cells,
        },
    }


# ============================================================
# RENDERING
# ============================================================

def draw_professional_hud(img, frame_num, total_frames, fps, detections, q_stats, shelf_state=None, shelf_density=None, shelf_debug=None, scale=1.0):
    """HUD avec détections (optionnel: X/Y zones), qualité et état rayon."""
    h, w = img.shape[:2]
    overlay = img.copy()
    hud_h = int(max(80, h // 10) * scale)
    cv2.rectangle(overlay, (0, 0), (w, hud_h), (30, 30, 30), -1)
    cv2.addWeighted(overlay, 0.7, img, 0.3, 0, img)
    font = cv2.FONT_HERSHEY_DUPLEX
    base_scale = max(0.6, h / 1000) * scale
    cv2.putText(img, f"AZURE VISION | FRAME {frame_num}/{total_frames}", (20, int(35 * scale)), font, base_scale, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(img, f"TIME: {frame_num / max(fps, 1):.2f}s", (20, int(60 * scale)), font, base_scale * 0.8, (200, 200, 200), 1, cv2.LINE_AA)
    if shelf_debug and "occupied" in shelf_debug and "zones" in shelf_debug:
        count_txt = f"DETECTIONS: {len(detections)} ({shelf_debug['occupied']}/{shelf_debug['zones']} zones)"
    else:
        count_txt = f"DETECTIONS: {len(detections)}"
    (tw, _), _ = cv2.getTextSize(count_txt, font, base_scale * 0.85, 1)
    cv2.putText(img, count_txt, (w // 2 - tw // 2, int(45 * scale)), font, base_scale * 0.85, (255, 255, 255), 1, cv2.LINE_AA)
    if shelf_state is not None:
        # Color-code by state: PARTIAL = amber, LOW = orange, EMPTY = red, FULL = green
        _s = (shelf_state or "").upper()
        if _s == "PARTIAL":
            color = (0, 200, 255)    # amber (BGR)
            ray_txt = "RAYON: PARTIEL"
        elif _s == "EMPTY":
            color = (80, 80, 255)    # red-ish
            ray_txt = "RAYON: VIDE"
        elif _s == "FULL":
            color = (80, 220, 80)    # green
            ray_txt = "RAYON: PLEIN"
        else:
            color = (255, 200, 80)   # orange for LOW
            ray_txt = "RAYON: A REMPLIR"
        cv2.putText(img, ray_txt, (w // 2 - int(120 * scale), int(65 * scale)), font, base_scale * 0.75, color, 1, cv2.LINE_AA)
    breakdown = f"F:{q_stats.get('Fresh', 0)} R:{q_stats.get('Rotten', 0)} M:{q_stats.get('Moldy', 0)}"
    (tw, th_br), _ = cv2.getTextSize(breakdown, font, base_scale * 0.8, 1)
    cv2.putText(img, breakdown, (w - tw - 20, int(45 * scale)), font, base_scale * 0.8, (255, 255, 255), 1, cv2.LINE_AA)


# ============================================================
# CRITICAL FIX: Shelf state and zone filtering (density fix)
# ============================================================

# ============================================================
# YOLO MODEL (COCO) - LOCAL DETECTION
# ============================================================
_yolo_model = None

def get_yolo_model():
    """Lazy load YOLO model to avoid heavy startup if not used."""
    global _yolo_model
    if _yolo_model is None:
        try:
            from ultralytics import YOLO
            # Try both possible locations
            paths = ["yolo26n.pt", "Object-Detection-main/yolo26n.pt"]
            model_path = None
            for p in paths:
                if os.path.exists(p):
                    model_path = p
                    break
            
            if model_path:
                _yolo_model = YOLO(model_path)
            else:
                # If local file missing, try downloading or fail gracefully
                try:
                    _yolo_model = YOLO("yolo11n.pt") 
                except:
                    pass
        except ImportError:
            pass
    return _yolo_model

def detect_objects_yolo_live(frame, tracker=None):
    """Detect objects using local YOLO model (faster, offline)."""
    model = get_yolo_model()
    if model is None:
        return []
    
    try:
        results = model(frame, conf=0.25, verbose=False)
        objs = []
        for r in results:
            boxes = r.boxes
            for box in boxes:
                # xyxy format
                b = box.xyxy[0].tolist()
                cls_id = int(box.cls[0])
                label = model.names[cls_id]
                conf = float(box.conf[0])
                
                objs.append({
                    "azure_tag": label.capitalize(),
                    "azure_confidence": conf,
                    "bbox": b # [x1, y1, x2, y2]
                })
        return objs
    except Exception as e:
        print(f"YOLO Error: {e}")
        return []

# ============================================================
# SHELF STATE LOGIC
# ============================================================
def determine_shelf_state_fixed(
    n_items: int,
    density: float,
    prelim: Optional[Dict] = None,
    shelf_ai: Optional[Dict] = None,
) -> tuple:
    """
    Single source of truth for shelf state.
    1. If any objects detected (n_items > 0): NEVER declare EMPTY.
    2. Use object count + density for FULL/LOW/EMPTY.
    3. Grid/GPT only validate empty when n_items == 0.
    Returns: (state, final_density, source).
    """
    if n_items > 0:
        capacity = 25.0
        calculated_density = min(1.0, n_items / capacity)

        # Check if prelim grid reports mixed shelf (some empty zones, some occupied)
        mixed = False
        if prelim:
            mixed = prelim.get("mixed_shelves", False)
            if not mixed:
                det = prelim.get("details") or {}
                empty_z = det.get("empty_zones", 0)
                occ_z = det.get("occupied_zones", 0)
                mixed = (empty_z > 0 and occ_z > 0)

        if calculated_density >= 0.8:
            state = "FULL"
        elif mixed and calculated_density < 0.55:
            # Clearly mixed: fruits in some zones, visible empty areas in others
            state = "PARTIAL"
        elif calculated_density <= 0.2:
            state = "LOW"
        else:
            state = "LOW"

        return state, calculated_density, "object_count"

    if prelim and prelim.get("is_empty") and prelim.get("confidence", 0) >= 0.6:
        return "EMPTY", 0.0, "grid_confirmed"
    if shelf_ai and (shelf_ai.get("stock") or {}).get("state") == "EMPTY":
        return "EMPTY", 0.0, "gpt_confirmed"
    return "EMPTY", 0.0, "default"


def filter_empty_zones_when_objects_exist(zones: List[Dict], n_items: int) -> List[Dict]:
    """
    When objects are detected:
    - Keep 'partiellement vide' / 'partially empty' zones AS-IS (they are valid partial alerts).
    - Only convert purely 'vide'/'empty' zones (no 'partial' qualifier) when density is clearly
      high (n_items >= 15) — otherwise they may correctly represent gaps on a mixed shelf.
    """
    if n_items == 0 or not zones:
        return zones
    # Keywords that denote TOTAL emptiness (no product at all in zone)
    fully_empty_kw = ("rayon vide", "empty shelf", "empty bin", "zone vide", "shelf empty", "completely empty", "void")
    # Keywords that PRESERVE the zone (partial emptiness is a genuine finding)
    partial_kw = ("partiellement", "partially", "partiel", "à remplir", "low stock")
    filtered = []
    for z in zones:
        zone = dict(z)
        label = (zone.get("label") or "").lower().strip()
        is_partial = any(kw in label for kw in partial_kw)
        is_fully_empty = any(kw in label for kw in fully_empty_kw) and not is_partial
        if is_fully_empty:
            # Only relabel if shelf is fairly full; keep as warning zone if density is low/mixed
            if n_items >= 15:
                zone["label"] = "Rayon partiellement rempli"
                zone["severity"] = "medium"
            else:
                # Mixed shelf: relabel clearly but keep as a low-severity alert
                zone["label"] = "Zone partiellement vide"
                zone["severity"] = "medium"
        # Partial zones: keep original label and severity unchanged
        filtered.append(zone)
    return filtered


def apply_fixes_to_shelf_analysis(
    frame_num: int,
    n_items: int,
    shelf_ai: Dict,
    prelim: Optional[Dict],
    new_detections: List[Dict],
) -> Dict:
    """Apply density fix: correct state + density, filter empty zones when items exist."""
    gpt_density = (shelf_ai.get("stock") or {}).get("density", 0.0)
    state, density, source = determine_shelf_state_fixed(
        n_items=n_items,
        density=gpt_density,
        prelim=prelim,
        shelf_ai=shelf_ai,
    )
    if shelf_ai.get("stock") is None:
        shelf_ai["stock"] = {}
    shelf_ai["stock"]["state"] = state
    shelf_ai["stock"]["density"] = density
    shelf_ai["stock"]["item_count"] = n_items
    shelf_ai["stock"]["source"] = source
    if shelf_ai.get("zones"):
        shelf_ai["zones"] = filter_empty_zones_when_objects_exist(shelf_ai["zones"], n_items)
    print(f"FIXED Frame {frame_num}: State={state}, Density={density:.2%}, Items={n_items}, Source={source}")
    return shelf_ai


def draw_shelf_zones(
    img: np.ndarray,
    zones: List[Dict],
    height: int,
    width: int,
    n_detections: int = 0,
    current_state: str = "UNKNOWN",
) -> None:
    """Draw zone boxes from GPT-4o / prelim grid.
    Rules:
    - 'Rayon partiellement vide' / 'Zone partiellement vide' / 'à remplir' → always draw in amber.
    - Purely 'Rayon vide' → draw only when state is EMPTY or n_detections == 0.
    - Other zones → draw normally.
    """
    if not zones or not isinstance(zones, list):
        return
    font = cv2.FONT_HERSHEY_DUPLEX
    scale = max(0.45, min(height, width) / 1200)
    # Pure empty: suppress when fruits present at high density
    fully_empty_kw = ("rayon vide", "empty shelf", "empty bin", "zone vide", "shelf empty", "completely empty", "void")
    partial_kw = ("partiellement", "partially", "partiel", "à remplir", "low stock", "zone partiellement")
    for z in zones:
        if not isinstance(z, dict):
            continue
        bbox = z.get("bbox") or z.get("box")
        label = (z.get("label") or z.get("text") or "Zone").strip()
        lbl_lower = label.lower().strip()
        is_partial = any(kw in lbl_lower for kw in partial_kw)
        is_fully_empty = any(kw in lbl_lower for kw in fully_empty_kw) and not is_partial
        # Skip purely empty zones when there are plenty of fruits (clearly not empty)
        if is_fully_empty and n_detections >= 6 and current_state not in ("EMPTY", "PARTIAL"):
            continue
        if not bbox or len(bbox) < 4:
            continue
        x1 = int(bbox[0] * width)
        y1 = int(bbox[1] * height)
        x2 = int(bbox[2] * width)
        y2 = int(bbox[3] * height)
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(width, x2), min(height, y2)
        if x2 <= x1 or y2 <= y1:
            continue
        severity = (z.get("severity") or "medium").lower()
        if is_partial:
            # Amber/orange for partial zones — visible but distinct from critical red
            color = (0, 165, 255)  # BGR orange
        elif is_fully_empty:
            color = (0, 0, 220)    # dark red
            label = "Vide"
        elif severity == "critical":
            color = (0, 0, 255)
        elif severity == "high":
            color = (0, 100, 255)
        else:
            color = (0, 165, 255)
        cv2.rectangle(img, (x1, y1), (x2, y2), color, 3)
        (lw, lh), _ = cv2.getTextSize(label, font, scale, 1)
        lbl_y = y1 if y1 - lh - 8 > 0 else y2 + lh + 8
        lbl_y = max(lh + 8, min(lbl_y, height - 4))
        cv2.rectangle(img, (x1, lbl_y - lh - 8), (x1 + lw + 10, lbl_y + 4), color, -1)
        cv2.putText(img, label[:40], (x1 + 5, lbl_y - 4), font, scale, (255, 255, 255), 1, cv2.LINE_AA)


def draw_expert_box(img, det, idx, scale=1.0):
    """Draw a clean, readable detection box.
    Line 1 (large): Quality label  e.g. "Fresh" / "Average" / "Rotten"
    Line 2 (small): Fruit type + confidence %   e.g. "Apple  95%"
    Color = green (Fresh/Good), orange (Average/Bruised), red (Rotten/Moldy)
    """
    h, w = img.shape[:2]
    bbox = det.get("bbox", [0, 0, 10, 10])
    x1, y1, x2, y2 = [int(max(0, v)) for v in bbox[:4]]
    x1, y1 = min(x1, w - 1), min(y1, h - 1)
    x2, y2 = min(max(x2, x1 + 1), w), min(max(y2, y1 + 1), h)

    raw_type = (det.get("type") or "").strip()
    raw_quality = (det.get("quality") or "").strip()

    # Fruit type: title-case, fallback to "Fruit"
    fruit_type_raw = (raw_type or "Fruit")
    fruit_type_display = fruit_type_raw.title() if fruit_type_raw.upper() not in ("UNKNOWN", "N/A", "") else "Fruit"

    # Quality: map to human-readable label
    q_upper = raw_quality.upper() if raw_quality else ""
    _quality_map = {
        "FRESH":    "Fresh",
        "GOOD":     "Fresh",
        "AVERAGE":  "Average",
        "FAIR":     "Average",
        "BRUISED":  "Average",
        "DAMAGED":  "Average",
        "SLIGHTLY OVERRIPE": "Average",
        "OVERRIPE": "Average",
        "UNDERRIPE": "Average",
        "ROTTEN":   "Rotten / Overripe",
        "MOLDY":    "Rotten / Overripe",
        "SPOILED":  "Rotten / Overripe",
        "DEFECTED": "Rotten / Overripe",
        "BRUISED AND MOLDY": "Rotten / Overripe",
    }
    quality_label = _quality_map.get(q_upper, "")
    if not quality_label:
        for k, v in _quality_map.items():
            if k in q_upper or q_upper in k:
                quality_label = v
                break
    if not quality_label:
        quality_label = raw_quality.title() if raw_quality else "Fresh"

    # Confidence %: prefer azure_confidence (Azure Vision), then ml confidence
    az_conf = det.get("azure_confidence")
    ml_conf = det.get("confidence", 0)
    try:
        conf_pct = int(float(az_conf) * 100) if az_conf is not None else int(float(ml_conf) * 100)
    except (TypeError, ValueError):
        conf_pct = 0
    conf_str = f"{conf_pct}%" if conf_pct > 0 else "?"

    # Box color
    _color_map = {
        "Fresh":               (0, 220, 0),
        "Average":             (0, 165, 255),
        "Rotten / Overripe":   (0, 0, 240),
    }
    color = _color_map.get(quality_label, (255, 220, 0))

    line_thick = int(max(2, 3 * scale))
    cv2.rectangle(img, (x1, y1), (x2, y2), color, line_thick)

    # Label lines
    line1 = quality_label          # e.g. "Fresh"
    line2 = f"{fruit_type_display}  {conf_str}"   # e.g. "Apple  95%"

    font = cv2.FONT_HERSHEY_DUPLEX
    l1_scale = max(0.55, h / 1200) * scale       # larger for quality
    l2_scale = max(0.4,  h / 1600) * scale       # smaller for detail

    (l1w, l1h), _ = cv2.getTextSize(line1, font, l1_scale, 1)
    (l2w, l2h), _ = cv2.getTextSize(line2, font, l2_scale, 1)
    pad_x, pad_y, gap = int(8 * scale), int(6 * scale), int(4 * scale)
    box_w = max(l1w, l2w) + 2 * pad_x
    box_h = l1h + l2h + 2 * pad_y + gap

    # Position: above the bbox if space, below otherwise
    lbl_y_top = y1 - box_h if y1 - box_h >= 0 else y2
    lbl_y_top = max(0, min(lbl_y_top, h - box_h))

    # Background rectangle
    cv2.rectangle(img, (x1, lbl_y_top), (x1 + box_w, lbl_y_top + box_h), color, -1)
    cv2.rectangle(img, (x1, lbl_y_top), (x1 + box_w, lbl_y_top + box_h), (0, 0, 0), 1)

    # Line 1: quality (large, bold-ish)
    cv2.putText(img, line1, (x1 + pad_x, lbl_y_top + pad_y + l1h),
                font, l1_scale, (255, 255, 255), 1, cv2.LINE_AA)
    # Line 2: fruit + confidence (smaller)
    cv2.putText(img, line2, (x1 + pad_x, lbl_y_top + pad_y + l1h + gap + l2h),
                font, l2_scale, (230, 230, 230), 1, cv2.LINE_AA)


# ============================================================
# RELIABLE SHELF STATE FROM IMAGE (empty / half / full)
# ============================================================

def get_shelf_state_from_image(
    image_input: Any,
    use_gpt: bool = True,
) -> Dict[str, Any]:
    """
    Détection fiable EMPTY / LOW (half) / FULL à partir d'une image (pas seulement démo).
    - image_input: chemin (str) ou image numpy (BGR).
    - use_gpt: si True, fusionne avec GPT-4o pour plus de robustesse.
    Retourne: state (EMPTY|LOW|FULL), confidence, density, source (grid|gpt|fusion), grid_result, detections_count.
    """
    frame = None
    if isinstance(image_input, np.ndarray):
        frame = image_input
    elif isinstance(image_input, str) and os.path.isfile(image_input):
        frame = cv2.imread(image_input)
    if frame is None:
        return {"state": "UNKNOWN", "confidence": 0.0, "density": 0.0, "source": "error", "error": "Invalid image"}

    h, w = frame.shape[:2]
    azure_objs = detect_objects_azure(frame)
    detections = []
    for obj in azure_objs[:MAX_DETECTIONS_PER_FRAME]:
        x1, y1, x2, y2 = obj["bbox"]
        x1, y1 = max(0, int(x1)), max(0, int(y1))
        x2, y2 = min(w, int(x2)), min(h, int(y2))
        if x2 > x1 and y2 > y1:
            detections.append({"bbox": [x1, y1, x2, y2], "type": obj.get("name", "Fruit")})

    n_items = len(detections)
    state, confidence, density, source = "UNKNOWN", 0.0, 0.0, "none"

    # 1) Grid (reliable empty/half/full from density) — pure local, no Azure call
    prelim = None
    try:
        prelim = _compute_prelim_from_detections(
            detections=detections,
            frame_height=h,
            frame_width=w,
            rows=SHELF_GRID_ROWS,
            cols=SHELF_GRID_COLS,
            y_min=SHELF_REGION_Y_MIN,
            y_max=SHELF_REGION_Y_MAX,
            empty_threshold=SHELF_EMPTY_DENSITY,
            low_threshold=SHELF_LOW_DENSITY,
        )
        state = prelim.get("state", "UNKNOWN")
        confidence = prelim.get("confidence", 0.5)
        density = prelim.get("details", {}).get("global_density", 0.0)
        source = "grid"
    except Exception:
        pass

    # 2) Optional GPT fusion (reinforce or override when grid is uncertain)
    if use_gpt:
        try:
            shelf_ai = analyze_shelf_gpt4o(frame, detections)
            gpt_state = (shelf_ai.get("stock") or {}).get("state", "UNKNOWN")
            gpt_density = (shelf_ai.get("stock") or {}).get("density", 0.0)
            if prelim is not None and confidence >= 0.6:
                # Keep grid when confident
                source = "fusion"
            else:
                # Prefer GPT when grid uncertain
                state = gpt_state
                density = gpt_density
                confidence = max(confidence, 0.5)
                source = "gpt" if source != "fusion" else "fusion"
        except Exception:
            pass

    return {
        "state": state.upper() if isinstance(state, str) else "UNKNOWN",
        "confidence": round(confidence, 3),
        "density": round(density, 4),
        "source": source,
        "detections_count": n_items,
        "grid": (prelim.get("grid") if prelim else None),
    }


# ============================================================
# ============================================================
# FLAT PARALLEL BATCH PIPELINE (no nested pools)
# Stage 1: Azure Vision detection (sequential per frame, staggered)
# Stage 2: GPT-4o crop classification (flat pool, rate-aware)
# Stage 3: GPT-4o shelf analysis (flat pool, rate-aware)
# ============================================================

_PIPELINE_TIMEOUT = 60


def _azure_detect_one(frame_num: int, frame: np.ndarray) -> tuple:
    """Stage 1: Azure Vision for one frame. Returns (frame_num, objects_list)."""
    try:
        objs = detect_objects_azure(frame)
        return frame_num, objs
    except Exception as e:
        print(f"Pipeline Azure error frame {frame_num}: {e}")
        return frame_num, []


def _gpt_classify_one(job: tuple) -> tuple:
    """Stage 2: GPT-4o for one crop. Returns (frame_num, crop_idx, analysis)."""
    frame_num, crop_idx, crop = job
    try:
        result = classify_crop_gpt4o(crop)
        return frame_num, crop_idx, result
    except Exception:
        return frame_num, crop_idx, {"type": "Unknown", "quality": "Unknown", "confidence": 0.0}


def _shelf_analyze_one(job: tuple) -> tuple:
    """Stage 3: shelf analysis for one frame. Returns (frame_num, shelf_ai)."""
    frame_num, frame, detections = job
    try:
        return frame_num, analyze_shelf_gpt4o(frame, detections)
    except Exception:
        return frame_num, {}


def parallel_detect_batch(
    frames_dict: Dict[int, np.ndarray],
    width: int,
    height: int,
    max_crops: int = 10,
    max_det: int = 80,
    reporter: Optional[Callable] = None,
) -> tuple:
    """
    Flat 3-stage parallel pipeline (NO nested ThreadPools).

    Stage 1: Azure Vision - one frame at a time (sequential to respect rate limits)
    Stage 2: GPT-4o crops - 2 concurrent workers, all crops from all frames
    Stage 3: GPT-4o shelf - 2 concurrent workers, all frames

    Returns: (detection_cache, shelf_cache)
      detection_cache: {frame_num: (detections_list, quality_stats)}
      shelf_cache:     {frame_num: shelf_ai_dict}
    """
    empty_stats = {"Fresh": 0, "Rotten": 0, "Moldy": 0, "Bruised": 0}
    detection_cache: Dict[int, tuple] = {}
    shelf_cache: Dict[int, Dict] = {}

    if not frames_dict:
        return detection_cache, shelf_cache

    sorted_fns = sorted(frames_dict.keys())
    print(f"PIPELINE: Starting Stage 1 - Azure Vision for {len(sorted_fns)} frames: {sorted_fns}", flush=True)

    # ── STAGE 1: Azure Vision detection (sequential, with timeout to avoid blocking) ──
    try:
        from config import VISION_TIMEOUT_SEC as _vision_timeout
    except ImportError:
        _vision_timeout = 60
    azure_results: Dict[int, List[Dict]] = {}
    for fi, fn in enumerate(sorted_fns):
        print(f"PIPELINE: Azure Vision frame {fn} ({fi+1}/{len(sorted_fns)})...", flush=True)
        t0 = time.time()
        _pool = ThreadPoolExecutor(max_workers=1)
        try:
            _fut = _pool.submit(_azure_detect_one, fn, frames_dict[fn])
            _, objs = _fut.result(timeout=_vision_timeout)
        except FuturesTimeoutError:
            print(f"PIPELINE: Azure frame {fn} TIMEOUT after {_vision_timeout}s — skipping", flush=True)
            objs = []
        except Exception as e:
            print(f"PIPELINE: Azure frame {fn} error: {e}", flush=True)
            objs = []
        finally:
            _pool.shutdown(wait=False)  # Ne pas bloquer si le thread Azure est coincé
        dt = time.time() - t0
        azure_results[fn] = objs
        print(f"PIPELINE: Azure frame {fn} -> {len(objs)} objects in {dt:.1f}s", flush=True)
        if reporter:
            try:
                reporter(f"  Azure frame {fn}: {len(objs)} objects ({dt:.1f}s)")
            except Exception:
                pass

    # ── Prepare all crop jobs across all frames ──
    crop_jobs = []
    frame_crop_info: Dict[int, List[tuple]] = {}

    for fn in sorted_fns:
        objs = azure_results.get(fn, [])
        valid_crops = []
        for idx, obj in enumerate(objs[:max_det]):
            x1, y1, x2, y2 = obj["bbox"]
            x1, y1 = max(0, int(x1)), max(0, int(y1))
            x2, y2 = min(width, int(x2)), min(height, int(y2))
            if x2 <= x1 or y2 <= y1 or (x2 - x1) < 10 or (y2 - y1) < 10:
                continue
            crop = frames_dict[fn][y1:y2, x1:x2]
            if crop.size == 0:
                continue
            valid_crops.append((idx, obj, crop, [x1, y1, x2, y2]))

        frame_crop_info[fn] = valid_crops

        for ci, (idx, obj, crop, bbox) in enumerate(valid_crops):
            if ci < max_crops:
                crop_jobs.append((fn, ci, crop))

    total_gpt_jobs = len(crop_jobs)
    if reporter and total_gpt_jobs > 0:
        try:
            reporter(f"  GPT-4o: {total_gpt_jobs} crops to classify...")
        except Exception:
            pass

    # ── STAGE 2: GPT-4o crop classification (flat pool, configurable workers) ──
    try:
        from config import GPT_PARALLEL_WORKERS as gpt_workers
    except ImportError:
        gpt_workers = 4
    gpt_workers = max(2, min(gpt_workers, 8))
    print(f"PIPELINE: Starting Stage 2 - GPT-4o classification for {total_gpt_jobs} crops ({gpt_workers} workers)", flush=True)
    gpt_results: Dict[tuple, Dict] = {}

    if crop_jobs:
        with ThreadPoolExecutor(max_workers=gpt_workers) as pool:
            futures = {pool.submit(_gpt_classify_one, job): job for job in crop_jobs}
            done_count = 0
            for fut in as_completed(futures):
                done_count += 1
                try:
                    fn, ci, analysis = fut.result(timeout=_PIPELINE_TIMEOUT)
                    gpt_results[(fn, ci)] = analysis
                    print(f"PIPELINE: GPT crop {done_count}/{total_gpt_jobs} (f{fn},c{ci}) -> {analysis.get('type')}/{analysis.get('quality')}", flush=True)
                    if reporter and done_count % 4 == 0:
                        try:
                            reporter(f"  GPT-4o: {done_count}/{total_gpt_jobs} crops...", progress=0.2 + 0.25 * done_count / max(total_gpt_jobs, 1))
                        except Exception:
                            pass
                except Exception as e:
                    job = futures[fut]
                    gpt_results[(job[0], job[1])] = {"type": "Unknown", "quality": "Unknown", "confidence": 0.0}
                    print(f"PIPELINE: GPT crop {done_count}/{total_gpt_jobs} FAILED: {e}", flush=True)

    # ── Reassemble detections per frame (ordered) ──
    for fn in sorted_fns:
        valid_crops = frame_crop_info.get(fn, [])
        if not valid_crops:
            detection_cache[fn] = ([], dict(empty_stats))
            continue

        detections = []
        temp_stats = dict(empty_stats)
        for ci, (idx, obj, crop, bbox) in enumerate(valid_crops):
            if ci < max_crops:
                analysis = gpt_results.get((fn, ci), {"type": "Unknown", "quality": "Unknown", "confidence": 0.0})
            else:
                analysis = {
                    "type": obj.get("azure_tag", "Object"),
                    "quality": "Detected",
                    "confidence": float(obj.get("azure_confidence", 0.5)),
                }
            # Smart fallback: when GPT-4o returned Unknown (rate-limit/error), use Azure Vision tag
            _gpt_type = analysis.get("type", "").strip().upper()
            _gpt_qual = analysis.get("quality", "").strip().upper()
            if _gpt_type in ("UNKNOWN", "", "N/A") or _gpt_qual in ("UNKNOWN", ""):
                azure_tag = (obj.get("azure_tag") or "").strip()
                # Use Azure Vision tag if it's a real fruit/food label (not generic "Object")
                _generic = {"object", "thing", "item", "product", "unknown", "food item"}
                if azure_tag and azure_tag.lower() not in _generic:
                    analysis = {
                        "type": azure_tag.title(),
                        "quality": "Detected",
                        "confidence": float(obj.get("azure_confidence", 0.5)),
                    }
                else:
                    # Ultimate fallback: show as "Fruit / Detected"
                    analysis = {
                        "type": "Fruit",
                        "quality": "Detected",
                        "confidence": float(obj.get("azure_confidence", 0.5)),
                    }
            det = {**obj, **analysis, "bbox": bbox, "frame": fn}
            detections.append(det)
            q = analysis.get("quality", "Other")
            if q in temp_stats:
                temp_stats[q] += 1

        detection_cache[fn] = (detections, temp_stats)

    # ── STAGE 3: GPT-4o shelf analysis (flat pool, same workers) ──
    print(f"PIPELINE: Starting Stage 3 - Shelf analysis for {len(sorted_fns)} frames", flush=True)
    shelf_jobs = []
    for fn in sorted_fns:
        dets, _ = detection_cache.get(fn, ([], empty_stats))
        shelf_jobs.append((fn, frames_dict[fn], dets))

    if shelf_jobs:
        with ThreadPoolExecutor(max_workers=gpt_workers) as pool:
            futures = {pool.submit(_shelf_analyze_one, job): job[0] for job in shelf_jobs}
            shelf_done = 0
            for fut in as_completed(futures):
                fn = futures[fut]
                shelf_done += 1
                try:
                    _, shelf_ai = fut.result(timeout=_PIPELINE_TIMEOUT)
                    shelf_cache[fn] = shelf_ai
                    state = shelf_ai.get("stock", {}).get("state", "?")
                    print(f"PIPELINE: Shelf {shelf_done}/{len(shelf_jobs)} frame {fn} -> state={state}", flush=True)
                except Exception as e:
                    shelf_cache[fn] = {}
                    print(f"PIPELINE: Shelf {shelf_done}/{len(shelf_jobs)} frame {fn} FAILED: {e}", flush=True)
                if reporter and shelf_done % 2 == 0:
                    try:
                        reporter(f"  Shelf: {shelf_done}/{len(shelf_jobs)} frames...", progress=0.5 + 0.05 * shelf_done / max(len(shelf_jobs), 1))
                    except Exception:
                        pass

    print(f"PIPELINE: All 3 stages complete.", flush=True)
    return detection_cache, shelf_cache


# ============================================================
# MAIN PROCESSING - REAL-TIME FRUIT DETECTION
# ============================================================

def process_video_hybrid(
    video_path: str,
    output_dir: str = "./hybrid_output",
    sample_rate: int = 30,
    reporter: Optional[Callable] = None,
    on_defect_alert: Optional[Callable[[Dict], None]] = None,
    slowdown_factor: float = 1.0,
    metadata: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """
    Process video with Azure Vision + GPT-4o.
    - Real-time fruit detection
    - Defect alerts + historization
    - slowdown_factor: >1 = slower output (e.g. 3.0 = 3x slower playback).
    - metadata: optional dict (store_id, region_id, supplier_id, store_name, region_name, supplier_name from upload/MongoDB).
    - Returns summary with defects list.
    """
    meta = (metadata or {}).copy()
    for k in ("store_id", "region_id", "supplier_id", "store_name", "region_name", "supplier_name"):
        meta.setdefault(k, "")
    if not video_path or not os.path.isfile(video_path):
        err = "Invalid or missing video file."
        if reporter:
            reporter(err)
        return {"success": False, "error": err, "defects": []}

    output_dir = os.path.abspath(output_dir)
    os.makedirs(output_dir, exist_ok=True)
    # Structure files_analyz : reports, shelf_status, crops, history, results, videos
    files_analyz = os.path.join(output_dir, "files_analyz")
    for sub in ("reports", "shelf_status", "crops", "history", "results", "videos"):
        os.makedirs(os.path.join(files_analyz, sub), exist_ok=True)
    crops_dir = os.path.join(files_analyz, "crops")
    shelf_status_dir = os.path.join(files_analyz, "shelf_status")
    history_dir = os.path.join(files_analyz, "history")
    results_dir = os.path.join(files_analyz, "results")
    videos_dir = os.path.join(files_analyz, "videos")
    # Réinitialiser l'historique shelf pour cette vidéo (évite mélange avec analyses précédentes)
    shelf_history_path = os.path.join(history_dir, SHELF_HISTORY_FILE)
    try:
        with open(shelf_history_path, "w", encoding="utf-8") as f:
            json.dump([], f)
    except IOError:
        pass
    # Fallback: keep writing to root crops for backward compat if caller expects it
    os.makedirs(os.path.join(output_dir, "crops"), exist_ok=True)

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        err = "Could not open video file."
        if reporter:
            reporter(err)
        return {"success": False, "error": err, "defects": []}

    fps = max(1, int(cap.get(cv2.CAP_PROP_FPS)))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    video_name = os.path.basename(video_path)
    base_name, _ = os.path.splitext(video_name)
    safe_base = re.sub(r"[^\w\-.]", "_", base_name)[:50].strip("_") or "video"
    output_basename = f"{safe_base}_annotated.mp4"
    output_basename_sbs = f"{safe_base}_annotated_sbs.mp4"

    # Slowdown: reduce output FPS so playback is slower (same frames, lower rate)
    sf = max(1.0, float(slowdown_factor))
    out_fps = max(1, int(round(fps / sf)))
    if sf > 1.0 and reporter:
        reporter(f"Ralenti x{sf:.1f} : {fps} fps -> {out_fps} fps en sortie")

    # Vidéo enregistrée dans files_analyz/videos — nom lié à l'entrée (ex: vid.mp4 -> vid_annotated.mp4)
    out_path = os.path.join(videos_dir, output_basename)
    out_path_sbs = os.path.join(videos_dir, output_basename_sbs)

    out_video = None
    out_video_sbs = None

    # On Windows, OpenCV may write an "avc1"-tagged MP4 with MPEG-4 bitstream (unreadable by browsers).
    # Strategy: always write a genuine MJPG/XVID AVI temp file, then re-encode to H264 MP4 with ffmpeg.
    # On Linux/Mac, use avc1 directly (standard OpenCV build has H264 support).
    if os.name == "nt":
        codecs_to_try_main = ["MJPG"]   # Write to AVI — always works on Windows
        codecs_to_try_sbs  = ["MJPG"]
        # Temp files written as .avi, converted to .mp4 by ffmpeg after processing
        _out_path_tmp     = out_path.replace(".mp4", "_tmp.avi")
        _out_path_sbs_tmp = out_path_sbs.replace(".mp4", "_tmp.avi")
        _use_tmp_avi = True
    else:
        codecs_to_try_main = ["avc1", "H264", "X264", "mp4v"]
        codecs_to_try_sbs  = ["avc1", "H264", "X264", "mp4v"]
        _out_path_tmp     = out_path
        _out_path_sbs_tmp = out_path_sbs
        _use_tmp_avi = False

    # Init main annotated video writer
    out_video = None
    for codec in codecs_to_try_main:
        try:
            fourcc = cv2.VideoWriter_fourcc(*codec)
            _wpath = _out_path_tmp
            out_video = cv2.VideoWriter(_wpath, fourcc, out_fps, (width, height))
            if out_video is not None and out_video.isOpened():
                break
        except Exception:
            pass
        out_video = None
    if out_video is None or not out_video.isOpened():
        try:
            out_video = cv2.VideoWriter(_out_path_tmp, cv2.VideoWriter_fourcc(*"MJPG"), out_fps, (width, height))
        except Exception:
            out_video = None

    # SBS dimensions: header bar + frames side-by-side + separator
    _sbs_bar_h = max(32, height // 14)
    _sbs_sep_w = 2
    sbs_w = width * 2 + _sbs_sep_w
    sbs_h = _sbs_bar_h + height

    # Init SBS video writer
    out_video_sbs = None
    for codec in codecs_to_try_sbs:
        try:
            fourcc = cv2.VideoWriter_fourcc(*codec)
            out_video_sbs = cv2.VideoWriter(_out_path_sbs_tmp, fourcc, out_fps, (sbs_w, sbs_h))
            if out_video_sbs is not None and out_video_sbs.isOpened():
                break
        except Exception:
            pass
        out_video_sbs = None
    if out_video_sbs is None or not out_video_sbs.isOpened():
        try:
            out_video_sbs = cv2.VideoWriter(_out_path_sbs_tmp, cv2.VideoWriter_fourcc(*"MJPG"), out_fps, (sbs_w, sbs_h))
        except Exception:
            out_video_sbs = None

    video_writer_ok = out_video is not None and out_video.isOpened()
    video_sbs_ok = out_video_sbs is not None and out_video_sbs.isOpened()

    if (not video_writer_ok or not video_sbs_ok) and reporter:
        reporter(f"Video writers status: Normal={video_writer_ok}, SBS={video_sbs_ok}")

    current_detections = []
    current_debug = None
    q_stats = {"Fresh": 0, "Rotten": 0, "Moldy": 0, "Bruised": 0}
    results_data = []
    defects_found: List[Dict] = []

    def report(msg: str, progress: Optional[float] = None, live: Optional[Dict] = None):
        if reporter:
            try:
                reporter(msg, progress=progress, live=live)
            except TypeError:
                reporter(msg, progress=progress)

    report(f"Starting detection: {video_name}")

    # ================================================================
    # PHASE 1 / 3 : PRE-READ ALL FRAMES
    # ================================================================
    report("Phase 1/3 : Reading frames...", progress=0.02)
    all_frames_list: List[tuple] = []
    _fn = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        _fn += 1
        all_frames_list.append((_fn, frame))
    cap.release()
    total_frames = len(all_frames_list)

    if total_frames == 0:
        report("No frames in video.")
        if out_video is not None:
            out_video.release()
        if out_video_sbs is not None:
            out_video_sbs.release()
        return {"success": False, "error": "Empty video", "defects": []}

    try:
        from config import PIPELINE_NUM_SAMPLES as _num_samples
    except ImportError:
        _num_samples = 3
    sampled_fns = get_sample_frames(total_frames, num_samples=_num_samples)
    sampled_set = set(sampled_fns) | {1}  # Toujours inclure la frame 1
    sampled_frames_dict = {fn: fr for fn, fr in all_frames_list if fn in sampled_set}
    sampled_sorted = sorted(sampled_set)

    report(f"{total_frames} frames, {len(sampled_sorted)} to analyze", progress=0.05)

    # ================================================================
    # PHASE 2 / 3 : FLAT PARALLEL PIPELINE (no nested pools)
    # Stage 1: Azure Vision (sequential, rate-safe)
    # Stage 2: GPT-4o crops (flat pool, 2 workers)
    # Stage 3: GPT-4o shelf (flat pool, 2 workers)
    # ================================================================
    report(f"Phase 2/3 : Detection parallele ({len(sampled_sorted)} frames)...", progress=0.06)

    _detection_cache, _shelf_ai_cache = parallel_detect_batch(
        sampled_frames_dict,
        width,
        height,
        max_crops=MAX_GPT_CROPS_PER_FRAME,
        max_det=MAX_DETECTIONS_PER_FRAME,
        reporter=lambda msg, **kw: report(msg, **kw),
    )

    report("Phase 2 done.", progress=0.55)

    # ================================================================
    # PHASE 3 / 3 : ORDERED REASSEMBLY + WRITING
    # Sequential pass preserving frame order, using pre-computed results
    # ================================================================
    report("Phase 3/3 : Ordered assembly + writing...", progress=0.56)

    frame_num = 0
    n_items = 0
    current_detections: List[Dict] = []
    current_debug = None
    q_stats: Dict[str, int] = {"Fresh": 0, "Rotten": 0, "Moldy": 0, "Bruised": 0}
    current_state = "UNKNOWN"
    current_density = 0.0
    prelim = None

    last_shelf_state = "UNKNOWN"
    last_quality_alert = False
    shelf_ai: Dict = {}
    state_history: deque = deque(maxlen=3)

    for fn, frame in all_frames_list:
        frame_num = fn

        # ── Sampled frame: use pre-computed parallel results ──
        if fn in sampled_set:
            new_detections, temp_stats = _detection_cache.get(fn, ([], {"Fresh": 0, "Rotten": 0, "Moldy": 0, "Bruised": 0}))

            report(
                f"Frame {fn}/{total_frames}: Assembling ({len(new_detections)} det)...",
                progress=0.56 + 0.38 * fn / max(total_frames, 1),
            )

            # ── Crop saving + defect recording (fast disk I/O) ──
            for idx, det in enumerate(new_detections):
                bbox = det.get("bbox", [0, 0, 0, 0])
                x1, y1, x2, y2 = int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3])
                crop = frame[y1:y2, x1:x2] if (y2 > y1 and x2 > x1) else np.zeros((1, 1, 3), dtype=np.uint8)

                q = det.get("quality", "Other")
                crop_name = f"f{fn:04d}_{idx}_{det.get('type', 'Fruit')}_{q}.jpg"
                crop_path = os.path.join(crops_dir, crop_name)
                try:
                    cv2.imwrite(crop_path, crop)
                except Exception:
                    crop_name = ""

                det["crop"] = crop_name
                det["video_source"] = video_name
                fruit_type = det.get("type", "Fruit")
                det["fruit_type"] = fruit_type
                results_data.append({**det, "frame": fn, "crop": crop_name, "fruit_type": fruit_type})

                q_clean = str(q).lower().strip()
                DEFECT_KEYWORDS = set(DEFECT_QUALITIES) | {"pourri", "pourrie", "avarié", "avariée", "pourriture", "rotten"}
                is_defect = any(dq.lower() in q_clean for dq in DEFECT_KEYWORDS)

                if is_defect:
                    record_defect(det, history_dir)
                    defects_found.append(det)
                    if on_defect_alert:
                        on_defect_alert(det)
                    report(f"ALERT: Defect detected - {q} {det.get('type', 'Fruit')} @ frame {fn}")
                    print(f"DEBUG: Alert Triggered for quality='{q}' fruit_family={fruit_type}")
                else:
                    print(f"DEBUG: No alert for quality='{q}' (not in DEFECT_QUALITIES) fruit_family={fruit_type}")

            # ── Shelf logic (local computation, fast) ──
            # Phase 3: use pre-computed detections directly — NO Azure call.
            # _compute_prelim_from_detections() replicates the grid analysis of
            # empty_shelf_detector.analyze() using only bbox geometry (pure local).
            n_items = len(new_detections)
            try:
                prelim = _compute_prelim_from_detections(
                    detections=new_detections,
                    frame_height=height,
                    frame_width=width,
                    rows=SHELF_GRID_ROWS,
                    cols=SHELF_GRID_COLS,
                    y_min=SHELF_REGION_Y_MIN,
                    y_max=SHELF_REGION_Y_MAX,
                    empty_threshold=SHELF_EMPTY_DENSITY,
                    low_threshold=SHELF_LOW_DENSITY,
                )
                # Inject zone count into stock debug info for HUD display
                prelim["_debug"] = {
                    "occupied": prelim["details"]["occupied_zones"],
                    "zones":    prelim["details"]["total_zones"],
                }
            except Exception as e:
                print(f"DEBUG: _compute_prelim_from_detections failed: {e}")
                prelim = None

            shelf_ai = _shelf_ai_cache.get(fn, {})

            shelf_ai = apply_fixes_to_shelf_analysis(
                frame_num=fn,
                n_items=n_items,
                shelf_ai=shelf_ai,
                prelim=prelim,
                new_detections=new_detections,
            )
            if apply_precise_density_fix is not None and n_items > 0:
                try:
                    shelf_ai = apply_precise_density_fix(
                        frame=frame,
                        frame_num=fn,
                        new_detections=new_detections,
                        shelf_ai=shelf_ai,
                        prelim=prelim,
                        rows=SHELF_GRID_ROWS,
                        cols=SHELF_GRID_COLS,
                    )
                except Exception as e:
                    print(f"DEBUG: apply_precise_density_fix failed: {e}")

            current_stock = shelf_ai.get("stock", {})
            current_state = (current_stock.get("state") or "UNKNOWN").upper()
            current_density = float(current_stock.get("density", 0.0))
            # Use pre-computed zone debug from prelim for HUD (occupied/total zones display)
            current_debug = (prelim or {}).get("_debug") or current_stock.get("debug")
            current_freshness = shelf_ai.get("quality", {}).get("freshness", "N/A")
            priority = shelf_ai.get("alerts", {}).get("priority_level", "LOW")

            if prelim is not None and n_items > 0:
                shelf_ai["zone_states"] = prelim.get("zones", [])
                shelf_ai["mixed_shelves"] = prelim.get("mixed_shelves", False)
                details = prelim.get("details", {})
                n_empty_z = details.get("empty_zones", 0)
                n_full_z = details.get("full_zones", 0)
                if prelim.get("mixed_shelves") and (n_empty_z and n_full_z):
                    report(f"Etageres mixtes Frame {fn}: {n_empty_z} zone(s) vide(s), {n_full_z} pleine(s).")
                if current_state == "FULL" and n_empty_z > 0:
                    current_state = "LOW"
                    current_density = min(current_density, 0.6)
                    if shelf_ai.get("stock"):
                        shelf_ai["stock"]["state"] = "LOW"
                        shelf_ai["stock"]["density"] = current_density

            state_history.append(current_state)
            if len(state_history) >= 3:
                from collections import Counter
                smoothed = Counter(state_history).most_common(1)[0][0]
                current_state = smoothed
                if shelf_ai.get("stock"):
                    shelf_ai["stock"]["state"] = current_state

            if n_items >= 1:
                if current_state == "EMPTY":
                    current_state = "LOW"
                    if shelf_ai.get("stock"):
                        shelf_ai["stock"]["state"] = "LOW"
                current_density = max(current_density, min(1.0, n_items / 15.0))
                if shelf_ai.get("stock"):
                    shelf_ai["stock"]["density"] = current_density

            report(
                f"Frame {fn}/{total_frames}: {current_state} {current_density*100:.0f}%",
                progress=0.56 + 0.38 * fn / max(total_frames, 1),
                live={"frame": fn, "state": current_state, "density": current_density, "count": n_items, "total_frames": total_frames},
            )

            if n_items == 0 and prelim is not None and not prelim.get("is_empty"):
                vide_keywords = ("rayon vide", "empty", "partiellement vide")
                shelf_ai["zones"] = [z for z in shelf_ai.get("zones", [])
                                    if not any(kw in str(z.get("label", "")).lower() for kw in vide_keywords)]

            _defect_kw = set(DEFECT_QUALITIES) | {"pourri", "pourrie", "avarié", "avariée", "pourriture", "rotten"}
            has_defect_now = any(d for d in new_detections if any(dq.lower() in str(d.get("quality")).lower() for dq in _defect_kw))
            quality_transition = has_defect_now and not last_quality_alert

            is_restock = (last_shelf_state == "EMPTY" and current_state in ["LOW", "FULL"])
            is_depletion = (current_state == "EMPTY" and last_shelf_state in ["LOW", "FULL"])
            is_freshness_drop = (current_freshness in ["ACCEPTABLE", "DEGRADED"])

            if current_state != last_shelf_state or quality_transition or is_freshness_drop:
                event_reason = shelf_ai.get("reason", "Shelf Update")

                screenshot_name = ""
                if current_state == "EMPTY" or quality_transition or is_freshness_drop:
                    msg = f"🚨 {priority}: "
                    if current_state == "EMPTY": msg += "SHELF IS EMPTY!"
                    elif quality_transition: msg += "NEW DEFECT DETECTED!"
                    elif is_freshness_drop: msg += f"QUALITY ALERT: {current_freshness}"

                    report(msg)

                    screenshot_name = f"shelf_f{fn}_{current_state.lower()}.jpg"
                    ss_path = os.path.join(shelf_status_dir, screenshot_name)

                    frame_ts = frame.copy()
                    ts_text = f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | {current_state} | {priority}"
                    cv2.putText(frame_ts, ts_text, (20, height - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                    cv2.imwrite(ss_path, frame_ts)

                elif is_restock:
                    report("📦 REFILL: Shelf successfully replenished.")
                elif current_state == "LOW":
                    report("⚠️ WARNING: Stock levels are LOW.")

                record_shelf_event(current_state, n_items, fn, video_name, history_dir,
                                   screenshot=screenshot_name,
                                   reason=event_reason,
                                   quality_alert=has_defect_now or is_freshness_drop,
                                   density=current_density,
                                   freshness=current_freshness,
                                   organization=shelf_ai.get("shelf_health", {}).get("organization", "N/A"),
                                   severity=priority)

                last_shelf_state = current_state
                last_quality_alert = has_defect_now

            if fn % (fps or 30) == 0:
                record_shelf_event(current_state, n_items, fn, video_name, history_dir,
                                   reason=shelf_ai.get("reason", ""),
                                   quality_alert=has_defect_now,
                                   density=current_density,
                                   freshness=current_freshness,
                                   organization=shelf_ai.get("shelf_health", {}).get("organization", "N/A"),
                                   severity=priority)

            if not new_detections and current_state == "EMPTY":
                record_shelf_event("EMPTY", 0, fn, video_name, history_dir,
                                   reason="Rayon vide (0 objet detecte)",
                                   quality_alert=False, density=0.0, freshness="N/A",
                                   organization="N/A", severity="CRITICAL",
                                   screenshot=screenshot_name if (screenshot_name and "empty" in screenshot_name.lower()) else "")

            if not new_detections and current_state == "EMPTY":
                results_data.append({
                    "frame": fn,
                    "type": "Empty shelf",
                    "fruit_type": "Empty shelf",
                    "quality": "Empty shelf",
                    "crop": "",
                    "video_source": video_name,
                    "bbox": [0, 0, 0, 0],
                    "confidence": 0,
                })

            current_detections = new_detections
            q_stats = temp_stats

        # ── Annotation + Video Writing (every frame, in order) ──
        annotated = frame.copy()
        # draw_grid_overlay uses the pre-computed grid from prelim — no Azure call needed here
        if len(current_detections) == 0 and prelim is not None and prelim.get("grid"):
            if get_empty_shelf_detector is not None:
                try:
                    detector = get_empty_shelf_detector(
                        grid_rows=SHELF_GRID_ROWS, grid_cols=SHELF_GRID_COLS,
                        empty_threshold=SHELF_EMPTY_DENSITY, low_threshold=SHELF_LOW_DENSITY,
                        shelf_region_y_min=SHELF_REGION_Y_MIN, shelf_region_y_max=SHELF_REGION_Y_MAX,
                    )
                    annotated = detector.draw_grid_overlay(
                        annotated, prelim["grid"], alpha=0.35, n_detections=0
                    )
                except Exception:
                    pass
            else:
                # Fallback: draw grid cells directly without empty_shelf_detector
                _grid = prelim["grid"]
                for row in _grid:
                    for cell in row:
                        col = (0, 200, 0) if cell.get("occupied") else (0, 0, 200)
                        cv2.rectangle(annotated, (cell["x1"], cell["y1"]), (cell["x2"], cell["y2"]), col, 1)
        if len(current_detections) == 0 and current_state == "EMPTY":
            draw_shelf_zones(
                annotated,
                shelf_ai.get("zones", []) if shelf_ai else [],
                height,
                width,
                n_detections=0,
                current_state=current_state,
            )
        should_draw_empty_border = (
            len(current_detections) == 0
            and current_state == "EMPTY"
            and fn in sampled_set
        )
        if should_draw_empty_border:
            h, w = annotated.shape[:2]
            margin = int(min(w, h) * 0.08)
            cv2.rectangle(annotated, (margin, margin), (w - margin, h - margin), (0, 0, 255), 4)
            label = "RAYON VIDE"
            font = cv2.FONT_HERSHEY_DUPLEX
            (lw, lh), _ = cv2.getTextSize(label, font, 1.2, 2)
            tx, ty = (w - lw) // 2, margin + lh + 20
            cv2.rectangle(annotated, (tx - 10, ty - lh - 10), (tx + lw + 10, ty + 10), (0, 0, 255), -1)
            cv2.putText(annotated, label, (tx, ty), font, 1.2, (255, 255, 255), 2, cv2.LINE_AA)
        for idx, det in enumerate(current_detections):
            draw_expert_box(annotated, det, idx)
        draw_professional_hud(annotated, fn, total_frames, fps, current_detections, q_stats, shelf_state=current_state, shelf_density=current_density, shelf_debug=current_debug)
        if video_writer_ok:
            out_video.write(annotated)
        if video_sbs_ok:
            try:
                h_a, w_a = annotated.shape[:2]
                h_f, w_f = frame.shape[:2]
                frame_resized = frame if (h_f == h_a and w_f == w_a) else cv2.resize(frame, (w_a, h_a))

                _sep = 2
                _bar = max(32, h_a // 14)
                _cw = w_a * 2 + _sep
                sbs_frame = np.zeros((_bar + h_a, _cw, 3), dtype=np.uint8)
                sbs_frame[0:_bar, 0:w_a] = (35, 35, 35)
                sbs_frame[0:_bar, w_a:w_a + _sep] = (0, 180, 255)
                sbs_frame[0:_bar, w_a + _sep:] = (25, 25, 40)
                sbs_frame[_bar - 2:_bar, 0:w_a] = (70, 70, 70)
                sbs_frame[_bar - 2:_bar, w_a + _sep:] = (0, 160, 240)
                sbs_frame[_bar:, 0:w_a] = frame_resized
                sbs_frame[_bar:, w_a + _sep:] = annotated
                sbs_frame[_bar:, w_a:w_a + _sep] = (0, 180, 255)

                _font = cv2.FONT_HERSHEY_SIMPLEX
                _fs = max(0.4, h_a / 1100)
                _th = max(1, int(_fs + 0.3))
                _ty = int(_bar * 0.7)
                cv2.putText(sbs_frame, "INPUT", (10, _ty), _font, _fs, (200, 200, 200), _th, cv2.LINE_AA)
                _rl = f"OUTPUT  |  {n_items} fruits  |  {current_state}"
                cv2.putText(sbs_frame, _rl, (w_a + _sep + 10, _ty), _font, _fs, (0, 220, 255), _th, cv2.LINE_AA)

                out_video_sbs.write(sbs_frame)

                if reporter:
                    try:
                        sbs_rgb = cv2.cvtColor(sbs_frame, cv2.COLOR_BGR2RGB)
                        reporter(
                            f"Frame {fn}/{total_frames}: {current_state} {current_density*100:.0f}%",
                            progress=0.56 + 0.38 * fn / max(total_frames, 1),
                            live={
                                "frame": fn,
                                "state": current_state,
                                "density": current_density,
                                "count": n_items,
                                "total_frames": total_frames,
                                "frame_image": sbs_rgb,
                            },
                        )
                    except Exception as e:
                        print(f"Live View Error: {e}")

            except Exception as e:
                print(f"SBS Write Error: {e}")

    # cap already released in Phase 1
    if out_video is not None and out_video.isOpened():
        out_video.release()
    if out_video_sbs is not None and out_video_sbs.isOpened():
        out_video_sbs.release()

    # Re-encoder en H.264/yuv420p pour lecture navigateur
    # Sur Windows : convertit le AVI MJPG temporaire → MP4 H264/yuv420p
    import subprocess as _subp
    for _src, _dst in [(_out_path_tmp, out_path), (_out_path_sbs_tmp, out_path_sbs)]:
        if not os.path.isfile(_src) or os.path.getsize(_src) < 5000:
            continue
        try:
            _tmp_h264 = _dst + ".tmp_h264.mp4"
            _r = _subp.run(
                [
                    "ffmpeg", "-loglevel", "error", "-y", "-i", _src,
                    "-c:v", "libx264", "-preset", "fast", "-crf", "22",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    _tmp_h264
                ],
                capture_output=True,
                timeout=300,
                cwd=output_dir,
            )
            if _r.returncode == 0 and os.path.isfile(_tmp_h264) and os.path.getsize(_tmp_h264) > 5000:
                os.replace(_tmp_h264, _dst)
                # Clean up temp AVI if used
                if _use_tmp_avi and _src != _dst and os.path.isfile(_src):
                    try:
                        os.remove(_src)
                    except OSError:
                        pass
            else:
                # ffmpeg failed: keep the temp file as fallback output
                if _use_tmp_avi and os.path.isfile(_src):
                    import shutil
                    shutil.copy2(_src, _dst)
        except FileNotFoundError:
            print("DEBUG: ffmpeg non installé — vidéo brute conservée (peut ne pas lire dans le navigateur). Installez ffmpeg pour H.264.")
            if _use_tmp_avi and os.path.isfile(_src) and _src != _dst:
                import shutil
                shutil.copy2(_src, _dst)
        except (_subp.TimeoutExpired, Exception) as _exc:
            print(f"DEBUG: re-encodage échoué ({_exc})")
            if _use_tmp_avi and os.path.isfile(_src) and _src != _dst:
                import shutil
                shutil.copy2(_src, _dst)

    # Assign track_id across frames (same object in consecutive frames → same track_id)
    def _iou(b1: List[float], b2: List[float]) -> float:
        if len(b1) < 4 or len(b2) < 4:
            return 0.0
        x1 = max(b1[0], b2[0])
        y1 = max(b1[1], b2[1])
        x2 = min(b1[2], b2[2])
        y2 = min(b1[3], b2[3])
        if x2 <= x1 or y2 <= y1:
            return 0.0
        inter = (x2 - x1) * (y2 - y1)
        a1 = (b1[2] - b1[0]) * (b1[3] - b1[1])
        a2 = (b2[2] - b2[0]) * (b2[3] - b2[1])
        union = max(1e-6, a1 + a2 - inter)
        return inter / union

    frames_order = sorted(set(d.get("frame") for d in results_data if d.get("frame")))
    next_track_id = 1
    track_by_key: Dict[tuple, int] = {}
    for i, fn in enumerate(frames_order):
        dets_cur = [d for d in results_data if d.get("frame") == fn]
        if i == 0:
            for idx, _ in enumerate(dets_cur):
                track_by_key[(fn, idx)] = next_track_id
                next_track_id += 1
            continue
        fn_prev = frames_order[i - 1]
        dets_prev = [d for d in results_data if d.get("frame") == fn_prev]
        used_prev = set()
        for idx_cur, d_cur in enumerate(dets_cur):
            bcur = d_cur.get("bbox") or [0, 0, 0, 0]
            best_j, best_iou = -1, 0.2
            for j, d_prev in enumerate(dets_prev):
                if j in used_prev:
                    continue
                iou = _iou(bcur, d_prev.get("bbox") or [0, 0, 0, 0])
                if iou > best_iou:
                    best_iou, best_j = iou, j
            if best_j >= 0:
                track_by_key[(fn, idx_cur)] = track_by_key.get((fn_prev, best_j), next_track_id)
                used_prev.add(best_j)
            else:
                track_by_key[(fn, idx_cur)] = next_track_id
                next_track_id += 1
    for fn in frames_order:
        dets = [d for d in results_data if d.get("frame") == fn]
        for idx, d in enumerate(dets):
            d["track_id"] = track_by_key.get((fn, idx), 0)

    if results_data:
        # Une seule région/magasin/fournisseur pour toute la vidéo : on écrase pour chaque détection avec les métadonnées de l'upload
        for d in results_data:
            for key in ("store_id", "region_id", "supplier_id", "store_name", "region_name", "supplier_name"):
                d[key] = meta.get(key) or ""
        xlsx_path = os.path.join(results_dir, "hybrid_results.xlsx")
        try:
            pd.DataFrame(results_data).to_excel(xlsx_path, index=False)
        except Exception as e:
            report(f"Could not save Excel: {e}")

        detections_json_path = os.path.join(results_dir, "hybrid_detections.json")
        try:
            with open(detections_json_path, "w", encoding="utf-8") as f:
                json.dump(results_data, f, ensure_ascii=False, indent=0)
        except Exception as e:
            report(f"Could not save detections JSON: {e}")

        if upload_results and os.path.exists(xlsx_path):
            def _upload_background():
                try:
                    upload_results(xlsx_path)
                except Exception as e:
                    print(f"Search index update skipped: {e}", flush=True)

            threading.Thread(target=_upload_background, daemon=True).start()
            report("Indexation Azure Search lancée en arrière-plan.")

    fruit_count = sum(1 for d in results_data if d.get("fruit_type") != "Empty shelf" and d.get("type") != "Empty shelf")
    report(f"Detection complete. Found {len(results_data)} total items and {len(defects_found)} defects.")
    print(f"DEBUG: process_video_hybrid - Total detections: {len(results_data)}, Fruit detections: {fruit_count}, Defects: {len(defects_found)}")
    return {
        "success": True,
        "video_path": out_path,
        "defects": defects_found,
        "total_detections": len(results_data),
        "fruit_detections_count": fruit_count,
        "detections_by_frame": results_data,
        "output_dir": output_dir,
        "shelf_state": last_shelf_state,
    }


if __name__ == "__main__":
    import sys
    try:
        from tkinter import Tk
        from tkinter.filedialog import askopenfilename
    except ImportError:
        print("tkinter not installed. Install it or run via dashboard.")
        sys.exit(1)

    # Hide root window
    root = Tk()
    root.withdraw()
    
    print("Please select a video file...")
    video_path = askopenfilename(
        title="Select Video to Process",
        filetypes=[("Video files", "*.mp4 *.avi *.mov")]
    )
    
    if video_path and os.path.isfile(video_path):
        print(f"Selected: {video_path}")
        # Use current directory as output base if not specified
        out_dir = os.path.join(os.path.dirname(video_path), "hybrid_output")
        process_video_hybrid(video_path, output_dir=out_dir)
    else:
        print("No file selected.")
