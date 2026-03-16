# ============================================================
# EMPTY SHELF DETECTOR - Multi-Criteria Detection
# Grid Analysis (3x4 zones) + Metal Shelves Detection (Hough)
# Per-zone empty/full (e.g. full shelf next to empty shelf)
# Robust to appearance change (lighting, angle) for empty zones
# ============================================================

import cv2
import numpy as np
from typing import List, Dict, Any, Tuple, Optional


def _zone_state_from_density(d: float, empty_th: float, low_th: float) -> str:
    if d < empty_th:
        return "EMPTY"
    if d < low_th:
        return "LOW"
    return "FULL"


class EmptyShelfDetector:
    """
    Détection des rayons vides par analyse en grille (par étagère) et détection des structures métalliques.
    - ROI = bande verticale configurable (shelf_region_y) pour ne pas inclure ciel/mur → 1 étagère = 1 ROI.
    - Tous les fruits détectés (Orange, Lemon, Apple, etc.) comptent pour la densité.
    """

    def __init__(
        self,
        grid_rows: int = 3,
        grid_cols: int = 4,
        empty_threshold: float = 0.20,
        low_threshold: float = 0.60,
        shelf_region_y_min: float = 0.0,
        shelf_region_y_max: float = 1.0,
    ):
        self.grid_rows = grid_rows
        self.grid_cols = grid_cols
        self.empty_threshold = empty_threshold
        self.low_threshold = low_threshold
        self.shelf_region_y_min = max(0.0, min(1.0, shelf_region_y_min))
        self.shelf_region_y_max = max(0.0, min(1.0, shelf_region_y_max))
        if self.shelf_region_y_max <= self.shelf_region_y_min:
            self.shelf_region_y_max = 1.0
            self.shelf_region_y_min = 0.0
        self.n_zones = grid_rows * grid_cols

    def _get_zone_bounds(self, h: int, w: int) -> List[Tuple[int, int, int, int]]:
        """Zones limitées à la bande verticale 'rayon' (étagères), pas toute l'image."""
        y0 = int(h * self.shelf_region_y_min)
        y1 = int(h * self.shelf_region_y_max)
        shelf_h = max(1, y1 - y0)
        zones = []
        for row in range(self.grid_rows):
            for col in range(self.grid_cols):
                x1 = int(col * w / self.grid_cols)
                x2 = int((col + 1) * w / self.grid_cols)
                # Répartir la hauteur "étagère" en grid_rows
                zy1 = y0 + int(row * shelf_h / self.grid_rows)
                zy2 = y0 + int((row + 1) * shelf_h / self.grid_rows)
                zones.append((x1, zy1, x2, zy2))
        return zones

    def _zone_density_from_detections(
        self,
        zone: Tuple[int, int, int, int],
        detections: List[Dict],
        height: int,
        width: int,
    ) -> float:
        """Compute coverage of this zone by detection bboxes. Returns 0.0-1.0."""
        zx1, zy1, zx2, zy2 = zone
        zone_area = (zx2 - zx1) * (zy2 - zy1)
        if zone_area <= 0:
            return 0.0
        covered = 0.0
        for d in detections:
            bbox = d.get("bbox") or d.get("box") or []
            if len(bbox) < 4:
                continue
            if all(0 <= v <= 1 for v in bbox[:4]):
                x1, y1, x2, y2 = (
                    int(bbox[0] * width),
                    int(bbox[1] * height),
                    int(bbox[2] * width),
                    int(bbox[3] * height),
                )
            else:
                x1, y1, x2, y2 = [int(max(0, v)) for v in bbox[:4]]
                x2 = min(x2, width)
                y2 = min(y2, height)
            ix1 = max(x1, zx1)
            iy1 = max(y1, zy1)
            ix2 = min(x2, zx2)
            iy2 = min(y2, zy2)
            if ix2 > ix1 and iy2 > iy1:
                covered += (ix2 - ix1) * (iy2 - iy1)
        return min(1.0, covered / zone_area)

    def _zone_density_from_image(self, frame: np.ndarray, zone: Tuple[int, int, int, int]) -> float:
        """
        Heuristic density when no detections. Robust to appearance change (lighting, angle):
        - Edge density (products = more edges)
        - Variance (flat empty shelf = low variance)
        - Saturation in center (empty often dull; produce = more color)
        Returns approx 0.0-1.0. Empty shelf can "change allure" but still low density.
        """
        zx1, zy1, zx2, zy2 = zone
        roi = frame[zy1:zy2, zx1:zx2]
        if roi.size == 0:
            return 0.0
        h_z, w_z = roi.shape[:2]
        if h_z < 4 or w_z < 4:
            return 0.0
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY) if len(roi.shape) == 3 else roi
        # Edges: empty shelf = few edges (smooth surface)
        edges = cv2.Canny(gray, 50, 150)
        edge_ratio = np.count_nonzero(edges) / max(edges.size, 1)
        # Variance: empty = low variance (uniform color)
        var = float(np.var(gray))
        # Optional: saturation mean (produce often more saturated)
        if len(roi.shape) == 3:
            hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
            sat_mean = float(np.mean(hsv[:, :, 1]))
            sat_contribution = min(0.3, sat_mean / 300.0)
        else:
            sat_contribution = 0.0
        # Combined: low edges + low var + low sat => empty (robust to brightness shift)
        density = min(1.0, (edge_ratio * 10 + np.clip(var / 400.0, 0, 0.4) + sat_contribution))
        return float(density)

    def analyze_grid(
        self,
        frame: np.ndarray,
        detections: List[Dict],
    ) -> Dict[str, Any]:
        """
        Analyse par grille. Retourne densité par zone, densité globale, état, nombre de zones vides.
        """
        h, w = frame.shape[:2]
        zones_bounds = self._get_zone_bounds(h, w)
        use_detections = len(detections) > 0

        zone_densities = []
        for i, zone in enumerate(zones_bounds):
            if use_detections:
                d = self._zone_density_from_detections(zone, detections, h, w)
            else:
                d = self._zone_density_from_image(frame, zone)
            zone_densities.append(round(float(d), 3))

        global_density = sum(zone_densities) / len(zone_densities) if zone_densities else 0.0
        # Ne jamais afficher 0% quand des fruits sont détectés : seuil minimum basé sur le nombre d'objets
        if use_detections and len(detections) >= 1:
            density_from_count = min(1.0, len(detections) / 8.0)
            global_density = max(global_density, density_from_count)
        zone_states = [_zone_state_from_density(d, self.empty_threshold, self.low_threshold) for d in zone_densities]
        empty_count = sum(1 for s in zone_states if s == "EMPTY")
        low_count = sum(1 for s in zone_states if s == "LOW")
        full_count = sum(1 for s in zone_states if s == "FULL")

        if global_density < self.empty_threshold:
            state = "EMPTY"
        elif global_density < self.low_threshold:
            state = "LOW"
        else:
            state = "FULL"

        # Per-zone list for "full shelf next to empty shelf"
        zones_list = []
        for i, (zb, d, s) in enumerate(zip(zones_bounds, zone_densities, zone_states)):
            zx1, zy1, zx2, zy2 = zb
            zones_list.append({
                "zone_index": i,
                "state": s,
                "density": round(d, 3),
                "bbox": [zx1, zy1, zx2, zy2],
                "bbox_norm": [round(zx1 / w, 4), round(zy1 / h, 4), round(zx2 / w, 4), round(zy2 / h, 4)],
            })

        # Mixed: some zones empty, some full (étagère pleine à côté d'étagère vide)
        has_empty = empty_count > 0
        has_full = full_count > 0
        mixed = has_empty and has_full

        return {
            "state": state,
            "global_density": round(global_density, 4),
            "zone_densities": zone_densities,
            "zone_states": zone_states,
            "zones": zones_list,
            "empty_zones": empty_count,
            "low_zones": low_count,
            "full_zones": full_count,
            "total_zones": self.n_zones,
            "used_detections": use_detections,
            "mixed_shelves": mixed,
        }

    def detect_metal_shelves(self, frame: np.ndarray) -> float:
        """
        Détection des structures de rayon : lignes horizontales, verticales et diagonales
        (étagères, séparateurs, bords de cageots). Toutes orientations contribuent au score.
        Returns 0.0-1.0.
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if len(frame.shape) == 3 else frame
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLinesP(
            edges,
            rho=1,
            theta=np.pi / 180,
            threshold=50,
            minLineLength=min(frame.shape[:2]) // 8,
            maxLineGap=20,
        )
        if lines is None or len(lines) == 0:
            return 0.0
        horizontal = 0
        vertical = 0
        diagonal = 0
        for line in lines:
            x1, y1, x2, y2 = line[0]
            angle = np.abs(np.degrees(np.arctan2(y2 - y1, x2 - x1)))
            # Horizontal : ~0° ou ~180°
            if angle < 15 or angle > 165:
                horizontal += 1
            # Vertical : ~90°
            elif 75 <= angle <= 105:
                vertical += 1
            # Diagonales : ~45° ou ~135°
            elif (35 <= angle <= 55) or (125 <= angle <= 145):
                diagonal += 1
        # Toutes les orientations contribuent (rayons en L, casiers, étagères inclinées)
        max_lines = 40
        total = horizontal + vertical + diagonal
        score = min(1.0, total / max_lines)
        return round(score, 3)

    def analyze(
        self,
        frame: np.ndarray,
        azure_detections: List[Dict],
    ) -> Dict[str, Any]:
        """
        Analyse multi-critères. Combine grille + structures métalliques.
        Retourne is_empty, confidence, state, method, details.
        """
        grid_result = self.analyze_grid(frame, azure_detections)
        metal_score = self.detect_metal_shelves(frame)

        state = grid_result["state"]
        global_density = grid_result["global_density"]
        empty_zones = grid_result["empty_zones"]
        total_zones = grid_result["total_zones"]

        # Confiance: forte si grille et métal concordent (vide)
        if state == "EMPTY":
            confidence = 0.5 + 0.3 * (empty_zones / max(total_zones, 1)) + 0.2 * metal_score
            method = "grid_analysis"
            if metal_score > 0.5:
                confidence = min(1.0, confidence + 0.1)
                method = "grid_analysis+metal_shelves"
        elif state == "LOW":
            confidence = 0.5 + 0.2 * (empty_zones / max(total_zones, 1))
            method = "grid_analysis"
        else:
            confidence = 0.6 + 0.2 * (grid_result["full_zones"] / max(total_zones, 1))
            method = "grid_analysis"

        confidence = round(min(1.0, confidence), 2)
        is_empty = state == "EMPTY"
        mixed_shelves = grid_result.get("mixed_shelves", False)
        zones = grid_result.get("zones", [])

        return {
            "is_empty": is_empty,
            "state": state,
            "confidence": confidence,
            "method": method,
            "mixed_shelves": mixed_shelves,
            "zones": zones,
            "details": {
                "azure_objects": len(azure_detections),
                "global_density": global_density,
                "empty_zones": empty_zones,
                "full_zones": grid_result.get("full_zones", 0),
                "total_zones": total_zones,
                "metal_shelf_score": metal_score,
                "grid_state": state,
            },
            "grid": grid_result,
            "metal_shelf_score": metal_score,
        }

    def draw_grid_overlay(
        self,
        frame: np.ndarray,
        grid_result: Dict[str, Any],
        alpha: float = 0.5,
        n_detections: int = 0,
    ) -> np.ndarray:
        """Draw grid zones colored by density. When n_detections > 0, never label 'vide' (use '%' or 'partiel')."""
        out = frame.copy()
        h, w = out.shape[:2]
        zones_bounds = self._get_zone_bounds(h, w)
        zone_densities = grid_result.get("zone_densities", [])
        for i, (zx1, zy1, zx2, zy2) in enumerate(zones_bounds):
            d = zone_densities[i] if i < len(zone_densities) else 0.0
            if d < self.empty_threshold:
                color = (0, 0, 255)
            elif d < self.low_threshold:
                color = (0, 165, 255)
            else:
                color = (0, 255, 0)
            overlay = out.copy()
            cv2.rectangle(overlay, (zx1, zy1), (zx2, zy2), color, -1)
            cv2.addWeighted(overlay, alpha, out, 1 - alpha, 0, out)
            cv2.rectangle(out, (zx1, zy1), (zx2, zy2), color, 2)
            # Ne pas afficher "vide" quand il y a des détections (évite contradiction)
            if d < self.empty_threshold and n_detections > 0:
                label = "partiel" if d > 0 else f"{int(d*100)}%"
            elif d < self.empty_threshold:
                label = "vide"
            else:
                label = f"{d*100:.0f}%"
            cv2.putText(out, label, (zx1 + 5, zy1 + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        return out


# Singleton pour réutilisation (recréé si les paramètres changent)
_detector_instance: Optional[EmptyShelfDetector] = None
_detector_params: Optional[tuple] = None


def get_empty_shelf_detector(
    grid_rows: int = 3,
    grid_cols: int = 4,
    empty_threshold: float = 0.20,
    low_threshold: float = 0.60,
    shelf_region_y_min: float = 0.0,
    shelf_region_y_max: float = 1.0,
) -> EmptyShelfDetector:
    global _detector_instance, _detector_params
    params = (grid_rows, grid_cols, empty_threshold, low_threshold, shelf_region_y_min, shelf_region_y_max)
    if _detector_instance is None or _detector_params != params:
        _detector_params = params
        _detector_instance = EmptyShelfDetector(
            grid_rows=grid_rows,
            grid_cols=grid_cols,
            empty_threshold=empty_threshold,
            low_threshold=low_threshold,
            shelf_region_y_min=shelf_region_y_min,
            shelf_region_y_max=shelf_region_y_max,
        )
    return _detector_instance
