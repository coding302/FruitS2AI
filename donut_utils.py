# ============================================================
# Donut charts: Remplissage (surface) + Qualité (4 macro-classes)
# Donut 1 = density / état du rayon (Full, Partial, Empty)
# Donut 2 = qualité globale (Fresh, Good, Mixed, Rotten)
# ============================================================

import ast
from typing import Dict, List, Any, Optional, Tuple

try:
    from config import SHELF_WIDTH, SHELF_HEIGHT
except Exception:
    SHELF_WIDTH = 1280
    SHELF_HEIGHT = 720

SHELF_AREA = SHELF_WIDTH * SHELF_HEIGHT

FILL_WEIGHTS = {
    "full": 1.0,
    "partially_filled": 0.5,
    "empty": 0.0,
}

# État shelf (FULL/LOW/EMPTY) -> fill_state pour le donut
STATE_TO_FILL = {
    "FULL": "full",
    "LOW": "partially_filled",
    "EMPTY": "empty",
    "": "partially_filled",
}

# Toutes les qualités GPT -> 4 macro-classes (Donut 2)
QUALITY_MAP = {
    "Fresh": "Fresh",
    "Fresh/Excellent": "Fresh",
    "Good": "Good",
    "Good/Ripe": "Good",
    "Slightly Bruised": "Good",
    "Good with Minor Bruising": "Good",
    "Good with Minor Brown Spots": "Good",
    "Good with Minor Bruises": "Good",
    "Fresh with Minor Bruising": "Good",
    "Fresh and Slightly Bruised": "Good",
    "Fresh with Slight Bruising": "Good",
    "Slightly Overripe": "Good",
    "Mixed: Fresh and Rotten": "Mixed",
    "Mixed: Fresh and Moldy": "Mixed",
    "Mixed (Fresh and Rotten)": "Mixed",
    "Rotten": "Rotten",
    "Moldy": "Rotten",
    "Rotten with Advanced Decay": "Rotten",
    "Rotten and Moldy": "Rotten",
    "Rotten with Mold and Decay": "Rotten",
    "Rotten with Mold and Severe Decay": "Rotten",
    "Rotten with Mold": "Rotten",
    "Rotten with Moldy Spots": "Rotten",
    "Rotten with visible decay and discoloration": "Rotten",
    "Rotten with Advanced Decay and Dark Spots": "Rotten",
    "Rotten with Severe Decay": "Rotten",
    "Bruised": "Rotten",
    "Bruised and Moldy": "Rotten",
    "Bruised and Slightly Overripe": "Rotten",
    "Overripe with Darkened and Bruised Spots": "Rotten",
    "Empty shelf": "Mixed",  # pas de qualité
    "Unknown": "Mixed",
    "Detected": "Mixed",  # pas une classe de qualité, seulement un statut → on mappe en Mixed
    "Spoiled": "Rotten",
}


def expand_quality_filter(selected: List[str]) -> List[str]:
    """Expand sidebar quality selections to exact index values so the search filter matches data.
    E.g. user selects 'Rotten' -> include all QUALITY_MAP keys that map to Rotten."""
    if not selected:
        return []
    four_classes = {"Fresh", "Good", "Mixed", "Rotten"}
    out = set()
    for s in (str(x).strip() for x in selected if x):
        out.add(s)
        if s in four_classes:
            out |= {k for k, v in QUALITY_MAP.items() if v == s}
    return list(out)


def _parse_bbox(bbox: Any) -> Tuple[int, int]:
    """Convert bbox to (w, h). Bbox can be [x1,y1,x2,y2] or list/str."""
    if bbox is None:
        return 0, 0
    if isinstance(bbox, str):
        try:
            bbox = ast.literal_eval(bbox)
        except (ValueError, SyntaxError):
            return 0, 0
    if not isinstance(bbox, (list, tuple)) or len(bbox) < 4:
        return 0, 0
    x1, y1, x2, y2 = float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3])
    w = max(0, x2 - x1)
    h = max(0, y2 - y1)
    return int(w), int(h)


def map_quality_to_four(raw: Any) -> str:
    """Map raw quality label to one of the 4 classes: Fresh, Good, Mixed, Rotten. Use for display (e.g. Quality Distribution). 'Detected' is not a quality class and is mapped to Mixed."""
    return _normalize_quality(raw)


def _normalize_quality(raw: Any) -> str:
    """Map raw quality label to one of Fresh, Good, Mixed, Rotten."""
    if raw is None:
        return "Mixed"
    if isinstance(raw, float):
        try:
            if raw != raw:  # NaN
                return "Mixed"
        except TypeError:
            pass
    s = str(raw).strip()
    if s in QUALITY_MAP:
        return QUALITY_MAP[s]
    # Case-insensitive / substring
    s_lower = s.lower()
    for k, v in QUALITY_MAP.items():
        if k.lower() in s_lower or s_lower in k.lower():
            return v
    return "Mixed"


def build_detections_for_donuts(
    display_df,
    shelf_history: List[Dict],
) -> List[Dict[str, Any]]:
    """
    Build list of detections with label, bbox {x,y,w,h}, fill_state, quality.
    display_df: DataFrame with columns frame, bbox, quality, and fruit_type or type.
    shelf_history: list of {frame, state, ...}; state = FULL | LOW | EMPTY.
    """
    import pandas as pd

    if display_df is None or (isinstance(display_df, pd.DataFrame) and display_df.empty):
        return []

    df = display_df
    if "frame" not in df.columns or "bbox" not in df.columns:
        return []

    # frame -> state (dernier état connu pour ce frame)
    frame_to_state: Dict[int, str] = {}
    for e in shelf_history:
        f = e.get("frame")
        if f is not None:
            frame_to_state[int(f)] = str(e.get("state", "")).upper().strip() or "LOW"

    label_col = "fruit_type" if "fruit_type" in df.columns else ("type" if "type" in df.columns else None)
    detections = []
    for _, row in df.iterrows():
        frame = row.get("frame")
        if frame is None and "frame" in df.columns:
            continue
        frame = int(frame) if frame is not None else 0
        bbox_raw = row.get("bbox")
        w, h = _parse_bbox(bbox_raw)
        # skip empty-shelf rows (no area) for quality; still we could count them as "empty" in donut1
        state = frame_to_state.get(frame, "LOW")
        fill_state = STATE_TO_FILL.get(state, "partially_filled")
        raw_quality = row.get("quality", "Unknown")
        quality = _normalize_quality(raw_quality)

        # bbox as dict x,y,w,h (x,y = top-left from x1,y1)
        x1, y1 = 0, 0
        if isinstance(bbox_raw, (list, tuple)) and len(bbox_raw) >= 4:
            x1, y1 = float(bbox_raw[0]), float(bbox_raw[1])
        elif isinstance(bbox_raw, str):
            try:
                arr = ast.literal_eval(bbox_raw)
                if len(arr) >= 4:
                    x1, y1 = float(arr[0]), float(arr[1])
            except (ValueError, SyntaxError):
                pass

        det = {
            "label": str(row.get(label_col, "Unknown")) if label_col else "Unknown",
            "bbox": {"x": int(x1), "y": int(y1), "w": w, "h": h},
            "fill_state": fill_state,
            "quality": quality,
        }
        detections.append(det)
    return detections


def compute_donut1_fill(detections: List[Dict]) -> Dict[str, float]:
    """
    Donut 1 — Remplissage du rayon (surface).
    Full / Partial / Empty en % de la surface du rayon.
    """
    state_stats = {"Full": 0.0, "Partial": 0.0, "Empty": 0.0}
    occupied_area = 0.0

    for det in detections:
        bbox = det.get("bbox") or {}
        w = bbox.get("w") or 0
        h = bbox.get("h") or 0
        area = w * h
        weight = FILL_WEIGHTS.get(det.get("fill_state", "partially_filled"), 0.5)
        occupied_area += area * weight

        fs = det.get("fill_state", "partially_filled")
        if fs == "full":
            state_stats["Full"] += area
        elif fs == "partially_filled":
            state_stats["Partial"] += area
        else:
            state_stats["Empty"] += area

    if SHELF_AREA <= 0:
        return {"Full": 0.0, "Partial": 0.0, "Empty": 100.0}

    full_pct = round(state_stats["Full"] / SHELF_AREA * 100, 1)
    partial_pct = round(state_stats["Partial"] / SHELF_AREA * 100, 1)
    empty_pct = round((SHELF_AREA - occupied_area) / SHELF_AREA * 100, 1)
    # Clamp so sum ≈ 100
    empty_pct = max(0.0, min(100.0, empty_pct))
    total = full_pct + partial_pct + empty_pct
    if total > 100.1 or total < 99.9:
        empty_pct = round(100.0 - full_pct - partial_pct, 1)
    return {"Full": full_pct, "Partial": partial_pct, "Empty": max(0.0, empty_pct)}


def compute_donut2_quality(detections: List[Dict]) -> Dict[str, float]:
    """
    Donut 2 — Qualité globale (4 macro-classes), pondéré par surface.
    """
    quality_stats = {"Fresh": 0.0, "Good": 0.0, "Mixed": 0.0, "Rotten": 0.0}
    for det in detections:
        bbox = det.get("bbox") or {}
        area = (bbox.get("w") or 0) * (bbox.get("h") or 0)
        q = det.get("quality", "Mixed")
        if q not in quality_stats:
            q = "Mixed"
        quality_stats[q] += area

    total = sum(quality_stats.values())
    if total <= 0:
        return {"Fresh": 0.0, "Good": 0.0, "Mixed": 0.0, "Rotten": 0.0}
    return {k: round(v / total * 100, 1) for k, v in quality_stats.items()}


def get_donut_data(
    display_df,
    shelf_history: List[Dict],
) -> Tuple[Optional[Dict[str, float]], Optional[Dict[str, float]]]:
    """
    Returns (donut1_fill, donut2_quality) or (None, None) if data insufficient.
    """
    detections = build_detections_for_donuts(display_df, shelf_history)
    if not detections:
        return None, None
    donut1 = compute_donut1_fill(detections)
    donut2 = compute_donut2_quality(detections)
    return donut1, donut2
