# ============================================================
# PRECISE DENSITY - 3×5 shelf (15 zones)
# Densité = zones occupées / 15 (pas n_items/10)
# Seuils: 80%+ = FULL, 33-80% = LOW, <33% = LOW (jamais EMPTY si n_items > 0)
# ============================================================

import numpy as np
from typing import List, Dict, Tuple, Optional

# Structure type: 3 étages × 5 bacs = 15 zones
SHELF_ROWS = 3
SHELF_COLS = 5
TOTAL_ZONES = SHELF_ROWS * SHELF_COLS  # 15


def _bbox_center(bbox: List, width: int, height: int) -> Tuple[float, float]:
    """Retourne (cx, cy) en pixels. bbox peut être [x1,y1,x2,y2] en pixels ou 0-1."""
    if len(bbox) < 4:
        return 0.0, 0.0
    x1, y1, x2, y2 = bbox[0], bbox[1], bbox[2], bbox[3]
    if all(0 <= v <= 1 for v in [x1, y1, x2, y2]):
        x1, y1 = x1 * width, y1 * height
        x2, y2 = x2 * width, y2 * height
    cx = (x1 + x2) / 2
    cy = (y1 + y2) / 2
    return float(cx), float(cy)


def map_detections_to_zones(
    detections: List[Dict],
    height: int,
    width: int,
    rows: int = SHELF_ROWS,
    cols: int = SHELF_COLS,
) -> Tuple[int, int]:
    """
    Assigne chaque détection à une zone (row, col). Retourne (occupied_zones_count, total_zones).
    """
    if not detections:
        return 0, rows * cols
    zone_h = height / rows
    zone_w = width / cols
    occupied = set()
    for det in detections:
        bbox = det.get("bbox") or det.get("box") or []
        cx, cy = _bbox_center(bbox, width, height)
        row = int(cy / zone_h)
        col = int(cx / zone_w)
        row = max(0, min(rows - 1, row))
        col = max(0, min(cols - 1, col))
        occupied.add((row, col))
    return len(occupied), rows * cols


def calculate_zone_density(
    frame_shape: Tuple[int, int],
    detections: List[Dict],
    prelim: Optional[Dict] = None,
    rows: int = SHELF_ROWS,
    cols: int = SHELF_COLS,
) -> Tuple[float, str, Dict]:
    """
    Densité = zones_occupées / total_zones (ex: 12/15 = 80%).
    Returns: (density, method, debug_info).
    """
    total_zones = rows * cols
    if not detections:
        return 0.0, "empty", {"zones": total_zones, "occupied": 0, "items": 0}

    h, w = frame_shape[:2]
    occupied, total = map_detections_to_zones(detections, h, w, rows, cols)
    density = occupied / total if total > 0 else 0.0
    debug = {
        "zones": total,
        "occupied": occupied,
        "items": len(detections),
        "structure": f"{rows}x{cols}",
        "method": "zone_based",
    }
    return density, "zone_based", debug


def get_corrected_shelf_state(
    frame_shape: Tuple[int, int],
    n_items: int,
    detections: List[Dict],
    prelim: Optional[Dict] = None,
    frame_num: int = 0,
    rows: int = SHELF_ROWS,
    cols: int = SHELF_COLS,
) -> Tuple[str, float, str, Dict]:
    """
    État et densité basés sur 15 zones. Seuils: 80%+ FULL, 33-80% LOW.
    Returns: (state, density, method, debug_info).
    """
    total_zones = rows * cols
    if n_items == 0:
        return "EMPTY", 0.0, "no_objects", {"zones": total_zones, "occupied": 0}

    density, method, debug = calculate_zone_density(
        frame_shape, detections, prelim, rows=rows, cols=cols
    )
    if density >= 0.80:
        state = "FULL"
    elif density >= 0.33:
        state = "LOW"
    else:
        state = "LOW"
    if n_items <= 2:
        state = "LOW"
        density = min(density, 0.2)
    print(
        f"ZONE Frame {frame_num}: {n_items} items -> {debug['occupied']}/{debug['zones']} zones "
        f"= {density:.0%} -> {state} | {method}"
    )
    return state, density, method, debug


def apply_precise_density_fix(
    frame: np.ndarray,
    frame_num: int,
    new_detections: List[Dict],
    shelf_ai: Dict,
    prelim: Optional[Dict],
    rows: int = SHELF_ROWS,
    cols: int = SHELF_COLS,
) -> Dict:
    """
    Remplace state/density par le calcul 3×5 (zones occupées / 15).
    Filtre les zones "vide" quand il y a des objets et aligne les libellés sur la densité.
    """
    n_items = len(new_detections)
    h, w = frame.shape[:2]
    state, density, method, debug = get_corrected_shelf_state(
        (h, w), n_items, new_detections, prelim, frame_num, rows=rows, cols=cols
    )
    if not shelf_ai.get("stock"):
        shelf_ai["stock"] = {}
    shelf_ai["stock"]["state"] = state
    shelf_ai["stock"]["density"] = density
    shelf_ai["stock"]["item_count"] = n_items
    shelf_ai["stock"]["density_method"] = method
    shelf_ai["stock"]["debug"] = debug

    if n_items > 0 and shelf_ai.get("zones"):
        empty_kw = ("rayon vide", "empty", "vide", "void", "zone vide")
        filtered = []
        for z in shelf_ai["zones"]:
            label = str(z.get("label", "")).lower()
            if any(kw in label for kw in empty_kw) and "partiellement" not in label:
                continue
            if density >= 0.80:
                z["label"] = "Rayon plein"
                z["severity"] = "low"
            elif density >= 0.50:
                z["label"] = "Rayon partiellement rempli"
                z["severity"] = "medium"
            elif density >= 0.33:
                z["label"] = "Rayon partiellement vide"
                z["severity"] = "high"
            else:
                z["label"] = "Rayon à remplir"
                z["severity"] = "high"
            filtered.append(z)
        shelf_ai["zones"] = filtered
    return shelf_ai
