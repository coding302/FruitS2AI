import { Injectable, inject, signal, computed } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import type { components, operations } from '../../api/types';

// Type aliases from OpenAPI contract (BFF v3.0.0)
type StockAnalysis = components['schemas']['StockAnalysis'];
type SectionDetail = components['schemas']['SectionDetail'];
type StoreDrillDownResponse = operations['getStoreDrillDown']['responses'][200]['content']['application/json'];

/** Evidence card for the stock density gallery */
export interface StockEvidenceCard {
  imageUrl: string | null;
  severity: 'critical' | 'warning' | 'success';
  badgeIcon: string;
  badgeText: string;
  timestamp: string;
  title: string;
  description: string;
  metric1: { label: string; value: string };
  metric2: { label: string; value: string };
  metric3: { label: string; value: string };
}

/** Timeline event for display */
export interface StockTimelineEvent {
  time: string;
  title: string;
  description: string;
  critical: boolean;
}

/** Contact person */
export interface StockContact {
  initials: string;
  avatarBg: string;
  name: string;
  role: string;
  code: string;
}

/** Recommended action */
export interface StockAction {
  icon: string;
  title: string;
  priority: 'high' | 'medium' | 'low';
  description: string;
  timeline: string;
  impact: string;
}

@Injectable({ providedIn: 'root' })
export class StoresService {
  private http = inject(HttpClient);

  // â”€â”€ Core BFF state â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
  private _stockAnalysis = signal<StockAnalysis | null>(null);
  private _sectionDetail = signal<SectionDetail | null>(null);
  private _loading = signal(false);
  private _error = signal<string | null>(null);

  // â”€â”€ Scenario state: crisis â†’ triggered â†’ restocked â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
  private _restockTriggered = signal(false);
  private _restocked = signal(false);

  // â”€â”€ API-driven narrative data â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
  private _crisisCards    = signal<StockEvidenceCard[]>([]);
  private _resolvedCards  = signal<StockEvidenceCard[]>([]);
  private _crisisTimeline = signal<StockTimelineEvent[]>([]);
  private _resolvedTimeline = signal<StockTimelineEvent[]>([]);
  private _contacts       = signal<StockContact[]>([]);
  private _recommendations = signal<StockAction[]>([]);
  private _storeKpis      = signal<StoreDrillDownResponse['storeKpis'] | null>(null);

  // â”€â”€ Public read-only signals â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
  readonly stockAnalysis   = this._stockAnalysis.asReadonly();
  readonly sectionDetail   = this._sectionDetail.asReadonly();
  readonly loading         = this._loading.asReadonly();
  readonly error           = this._error.asReadonly();
  readonly restockTriggered = this._restockTriggered.asReadonly();
  readonly restocked       = this._restocked.asReadonly();
  readonly contacts        = this._contacts.asReadonly();
  readonly recommendations = this._recommendations.asReadonly();

  // â”€â”€ Computed display signals â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

  /** Timeline events â€” switches between crisis and post-restock versions */
  readonly timeline = computed<StockTimelineEvent[]>(() =>
    this._restocked() ? this._resolvedTimeline() : this._crisisTimeline()
  );

  /** Evidence cards â€” switches between crisis and post-restock versions */
  readonly evidenceCards = computed<StockEvidenceCard[]>(() =>
    this._restocked() ? this._resolvedCards() : this._crisisCards()
  );

  /** Current density â€” reflects post-restock recovery */
  readonly currentDensity = computed(() =>
    this._restocked() ? 85 : (this.stockAnalysis()?.currentDensity ?? 60.2)
  );

  // â”€â”€ KPI metric computed signals â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

  /** Time until stock exhaustion (crisis state) */
  readonly timeToStockout = computed(() =>
    this._storeKpis()?.crisis?.timeToStockout ?? '~2h'
  );

  /** Estimated stock autonomy (resolved state) */
  readonly estimatedAutonomy = computed(() =>
    this._storeKpis()?.resolved?.estimatedAutonomy ?? '~4h'
  );

  /** Human-readable date of last restock (state-aware) */
  readonly lastRestockDisplay = computed(() =>
    this._restocked()
      ? (this._storeKpis()?.resolved?.lastRestockDisplayTime ?? '-')
      : (this._storeKpis()?.crisis?.lastRestockDisplayTime ?? '-')
  );

  /** Supplier code of last restock (state-aware) */
  readonly lastRestockSupplier = computed(() =>
    this._restocked()
      ? (this._storeKpis()?.resolved?.lastRestockSupplier ?? '-')
      : (this._storeKpis()?.crisis?.lastRestockSupplier ?? '-')
  );

  // â”€â”€ Data loading â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

  loadStoreDrillDown(storeId: string): void {
    this._loading.set(true);
    this._error.set(null);
    this._stockAnalysis.set(null);
    this._sectionDetail.set(null);

    this.http.get<StoreDrillDownResponse>(`/api/bff/store-drill-down/${storeId}`).subscribe({
      next: (data) => {
        this._stockAnalysis.set(data.stockAnalysis ?? null);
        this._sectionDetail.set(data.sectionDetail ?? null);

        // Narrative data â€” all from API contract
        this._crisisCards.set(
          (data.evidenceCards ?? []).map(c => c as StockEvidenceCard)
        );
        this._resolvedCards.set(
          (data.resolvedEvidenceCards ?? []).map(c => c as StockEvidenceCard)
        );
        this._crisisTimeline.set(
          (data.timeline ?? []).map(e => ({
            time: e.displayTime ?? '',
            title: e.title ?? '',
            description: e.description ?? '',
            critical: e.critical ?? false,
          }))
        );
        this._resolvedTimeline.set(
          (data.resolvedTimeline ?? []).map(e => ({
            time: e.displayTime ?? '',
            title: e.title ?? '',
            description: e.description ?? '',
            critical: e.critical ?? false,
          }))
        );
        this._contacts.set(
          (data.contacts ?? []).map(c => c as StockContact)
        );
        this._recommendations.set(
          (data.recommendations ?? []).map(r => r as StockAction)
        );
        this._storeKpis.set(data.storeKpis ?? null);

        this._loading.set(false);
      },
      error: (err) => {
        this._error.set(err.message);
        this._loading.set(false);
      }
    });
  }

  // â”€â”€ Scenario transitions â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

  /** Set restock triggered state (spinner badge in alert banner) */
  setRestockTriggered(): void {
    this._restockTriggered.set(true);
  }

  /** Complete the restock scenario (success banner, updated timeline/evidence) */
  setRestocked(): void {
    this._restocked.set(true);
    this._restockTriggered.set(false);
  }

  // â”€â”€ Utility helpers â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

  getSectionsBelowThreshold() {
    const analysis = this.stockAnalysis();
    if (!analysis?.sectionBreakdown) return [];
    return analysis.sectionBreakdown.filter(s => (s.density || 0) < 65);
  }
}
