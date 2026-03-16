import { Injectable, inject, signal, computed } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import type { components, operations } from '../../api/types';
import { AnalyticsService } from './analytics.service';
import { AlertsService } from './alerts.service';

// Type aliases from OpenAPI contract (BFF v3.0.0)
type SpoilageTrends = components['schemas']['SpoilageTrends'];
type QualityDetection = components['schemas']['QualityDetection'];
type ActionRecommendation = components['schemas']['ActionRecommendation'];
type SupplierQualityMetrics = components['schemas']['SupplierQualityMetrics'];
type StoreContact = components['schemas']['StoreContact'];
type TimelineEvent = components['schemas']['TimelineEvent'];
type DetectionSummary = components['schemas']['DetectionSummary'];
type QualityDrillDownResponse = operations['getQualityDrillDown']['responses'][200]['content']['application/json'];

/** Evidence card shape used by the component template */
export interface EvidenceCard {
  imageUrl: string | null;
  severity: 'critical' | 'warning' | 'success';
  badgeIcon: string;
  badgeText: string;
  timestamp: string;
  title: string;
  description: string;
  /** Classe — quality classification label */
  classification: string;
  /** Défauts — detected defect count */
  defectLabel: string;
  /** Confiance — confidence percentage string */
  confidence: string;
}

// ─── helpers ────────────────────────────────────────────────────────────────

function classificationLabel(cls: string | undefined): string {
  const map: Record<string, string> = {
    fresh: 'Frais', good: 'Bon', fair: 'Passable', poor: 'Mauvais', spoiled: 'Pourri'
  };
  return map[cls ?? ''] ?? cls ?? '—';
}

function defectTypeLabel(dt: string | null | undefined): string {
  if (!dt) return 'Aucun';
  const map: Record<string, string> = {
    mold_spots: 'Moisissure', slight_browning: 'Brunissement',
    bruising: 'Meurtrissure', rot: 'Pourriture', insect_damage: 'Insectes'
  };
  return map[dt] ?? dt;
}

function severityOf(cls: string | undefined): EvidenceCard['severity'] {
  if (cls === 'poor' || cls === 'spoiled') return 'critical';
  if (cls === 'fair') return 'warning';
  return 'success';
}

function formatDetectionTime(iso: string | undefined): string {
  if (!iso) return '';
  const months = ['Jan','Fév','Mar','Avr','Mai','Jun','Jul','Aoû','Sep','Oct','Nov','Déc'];
  const d = new Date(iso);
  const day = d.getUTCDate().toString().padStart(2, '0');
  const mon = months[d.getUTCMonth()];
  const hh = d.getUTCHours().toString().padStart(2, '0');
  const mm = d.getUTCMinutes().toString().padStart(2, '0');
  return `${day} ${mon}, ${hh}:${mm}`;
}

// ─── service ────────────────────────────────────────────────────────────────

@Injectable({ providedIn: 'root' })
export class QualityService {
  private http = inject(HttpClient);
  private analytics = inject(AnalyticsService);
  private alertsService = inject(AlertsService);

  // ── private state ─────────────────────────────────────────────────────────
  private _spoilageTrends = signal<SpoilageTrends | null>(null);
  private _detections = signal<QualityDetection[]>([]);
  private _recommendations = signal<ActionRecommendation[]>([]);
  private _supplierMetrics = signal<SupplierQualityMetrics | null>(null);
  private _contacts = signal<StoreContact[]>([]);
  private _timeline = signal<TimelineEvent[]>([]);
  private _detectionSummary = signal<DetectionSummary | null>(null);
  private _loading = signal(false);
  private _error = signal<string | null>(null);

  // ── public read-only signals ───────────────────────────────────────────────
  readonly spoilageTrends = this._spoilageTrends.asReadonly();
  readonly detections = this._detections.asReadonly();
  readonly recommendations = this._recommendations.asReadonly();
  readonly supplierMetrics = this._supplierMetrics.asReadonly();
  readonly contacts = this._contacts.asReadonly();
  readonly timeline = this._timeline.asReadonly();
  readonly detectionSummary = this._detectionSummary.asReadonly();
  readonly loading = this._loading.asReadonly();
  readonly error = this._error.asReadonly();

  // ── computed values ────────────────────────────────────────────────────────

  readonly criticalDetectionsCount = computed(() =>
    this.detections().filter(d => d.classification === 'spoiled' || d.classification === 'poor').length
  );

  readonly highPriorityRecommendations = computed(() =>
    this.recommendations()
      .filter(r => r.priority === 'high' || r.priority === 'urgent')
  );

  readonly averageConfidenceScore = computed(() => {
    const dets = this.detections();
    if (!dets.length) return 0;
    return Math.round(dets.reduce((s, d) => s + (d.confidenceScore || 0), 0) / dets.length * 100);
  });

  /** Maps raw QualityDetection records to display-ready EvidenceCard objects */
  readonly evidenceCards = computed<EvidenceCard[]>(() =>
    this.detections().map(det => {
      const sev = severityOf(det.classification);
      return {
        imageUrl: det.imageUrl ?? null,
        severity: sev,
        badgeIcon: sev === 'critical' ? 'warning' : sev === 'warning' ? 'info' : 'check_circle',
        badgeText: classificationLabel(det.classification),
        timestamp: formatDetectionTime(det.timestamp),
        title: det.title ?? classificationLabel(det.classification),
        description: det.description ?? '',
        classification: classificationLabel(det.classification),
        defectLabel: String(det.defectCount ?? 0),
        confidence: Math.round((det.confidenceScore || 0) * 100) + '%'
      };
    })
  );

  /**
   * BFF: single call returns all quality data for a store
   */
  loadAllForStore(storeId: string): void {
    this._loading.set(true);
    this._error.set(null);

    this.http.get<QualityDrillDownResponse>(`/api/bff/quality-drill-down/${storeId}`).subscribe({
      next: (data) => {
        this._spoilageTrends.set(data.spoilageTrends ?? null);
        this._detections.set(data.detections || []);
        this._recommendations.set(data.recommendations || []);
        this._supplierMetrics.set(data.supplierMetrics ?? null);
        this._contacts.set(data.contacts || []);
        this._timeline.set(data.timeline || []);
        this._detectionSummary.set(data.detectionSummary ?? null);
        this._loading.set(false);
      },
      error: (err) => {
        this._error.set(err.message);
        this._loading.set(false);
      }
    });
  }

  /** Get spoilage trend data points formatted for charts */
  getSpoilageTrendChartData(): Array<{ date: string; rate: number }> {
    const trends = this.spoilageTrends();
    if (!trends?.trend) return [];
    return trends.trend.map(p => ({ date: p.timestamp || '', rate: p.spoilageRate || 0 }));
  }

  /**
   * Trigger the urgent quality action via BFF POST (intermediate state),
   * then reload store data AND the trends forecast so all charts update.
   */
  triggerQualityAction(storeId: string): void {
    this.http.post('/api/bff/quality-actions/trigger', { storeId }).subscribe({
      next: () => {
        console.log('⚡ Quality action triggered — reloading data (intermediate state)');
        this.loadAllForStore(storeId);
        // Reload trends so the green recovery line appears on Tendances & Prévisions.
        this.analytics.loadTrendsForecast();
        // Reload critical alerts so the in_progress badge appears on the Critical Issues page
        // even if the user is already there when the trigger fires.
        this.alertsService.loadCriticalAlerts();
      },
      error: (err) => {
        console.error('❌ Failed to trigger quality action:', err);
      }
    });
  }

  /**
   * Trigger quality crisis resolution via BFF POST, then reload store data.
   */
  resolveQualityAction(storeId: string): void {
    this.http.post('/api/bff/quality-actions/resolve', { storeId }).subscribe({
      next: () => {
        console.log('✅ Quality crisis resolved — reloading data');
        this.loadAllForStore(storeId);
      },
      error: (err) => {
        console.error('❌ Failed to resolve quality action:', err);
      }
    });
  }
}
