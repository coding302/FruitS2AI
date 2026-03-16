import { Injectable, inject, signal, computed } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import type { components, operations } from '../../api/types';

type RegionalOverviewResponse = operations['getRegionalOverview']['responses'][200]['content']['application/json'];
type RegionOverview = components['schemas']['RegionOverview'];
type RegionalKPIs = components['schemas']['RegionalKPIs'];
type RegionRanking = components['schemas']['RegionRanking'];
type RegionalQualityTrend = components['schemas']['RegionalQualityTrend'];
type RegionalAlert = components['schemas']['RegionalAlert'];

@Injectable({ providedIn: 'root' })
export class RegionalService {
  private http = inject(HttpClient);

  private _kpis = signal<RegionalKPIs | null>(null);
  private _regions = signal<RegionOverview[]>([]);
  private _rankings = signal<RegionRanking[]>([]);
  private _qualityTrends = signal<RegionalQualityTrend[]>([]);
  private _alerts = signal<RegionalAlert[]>([]);
  private _loading = signal(false);
  private _error = signal<string | null>(null);

  readonly kpis = this._kpis.asReadonly();
  readonly regions = this._regions.asReadonly();
  readonly rankings = this._rankings.asReadonly();
  readonly qualityTrends = this._qualityTrends.asReadonly();
  readonly alerts = this._alerts.asReadonly();
  readonly loading = this._loading.asReadonly();
  readonly error = this._error.asReadonly();

  readonly criticalRegionCount = computed(() =>
    this.regions().filter(r => r.status === 'critical').length
  );

  loadAll(): void {
    this._loading.set(true);
    this._error.set(null);

    this.http.get<RegionalOverviewResponse>('/api/bff/regional-overview').subscribe({
      next: (data) => {
        this._kpis.set(data.kpis ?? null);
        this._regions.set(data.regions || []);
        this._rankings.set(data.ranking || []);
        this._qualityTrends.set(data.qualityTrends || []);
        this._alerts.set(data.recentAlerts || []);
        this._loading.set(false);
      },
      error: (err) => {
        this._error.set(err.message);
        this._loading.set(false);
      }
    });
  }
}
