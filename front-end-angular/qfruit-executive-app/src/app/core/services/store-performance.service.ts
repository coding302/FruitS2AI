import { Injectable, inject, signal, computed } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import type { components, operations } from '../../api/types';

type StorePerformanceResponse = operations['getStorePerformance']['responses'][200]['content']['application/json'];
type StockBreakdownResponse = operations['getStockBreakdown']['responses'][200]['content']['application/json'];
type StorePerformanceKPIs = components['schemas']['StorePerformanceKPIs'];
type StoreRankingEntry = components['schemas']['StoreRankingEntry'];
type PerformanceDistribution = components['schemas']['PerformanceDistribution'];
type PerformanceComparison = components['schemas']['PerformanceComparison'];
type StoreSpotlight = components['schemas']['StoreSpotlight'];
type StockBreakdownKPIs = components['schemas']['StockBreakdownKPIs'];
type StoreStockEntry = components['schemas']['StoreStockEntry'];
type AIInsight = components['schemas']['AIInsight'];

@Injectable({ providedIn: 'root' })
export class StorePerformanceService {
  private http = inject(HttpClient);

  // --- Store Performance ---
  private _perfKpis = signal<StorePerformanceKPIs | null>(null);
  private _rankings = signal<StoreRankingEntry[]>([]);
  private _distribution = signal<PerformanceDistribution | null>(null);
  private _comparison = signal<PerformanceComparison | null>(null);
  private _topSpotlights = signal<StoreSpotlight[]>([]);
  private _bottomSpotlights = signal<StoreSpotlight[]>([]);
  private _perfLoading = signal(false);
  private _perfError = signal<string | null>(null);

  readonly perfKpis = this._perfKpis.asReadonly();
  readonly rankings = this._rankings.asReadonly();
  readonly distribution = this._distribution.asReadonly();
  readonly comparison = this._comparison.asReadonly();
  readonly topSpotlights = this._topSpotlights.asReadonly();
  readonly bottomSpotlights = this._bottomSpotlights.asReadonly();
  readonly perfLoading = this._perfLoading.asReadonly();
  readonly perfError = this._perfError.asReadonly();

  readonly criticalStoreCount = computed(() =>
    this.rankings().filter(r => (r.trend?.direction === 'down')).length
  );

  loadPerformance(): void {
    this._perfLoading.set(true);
    this._perfError.set(null);

    this.http.get<StorePerformanceResponse>('/api/bff/store-performance').subscribe({
      next: (data) => {
        this._perfKpis.set(data.kpis ?? null);
        this._rankings.set(data.stores || []);
        this._distribution.set(data.distribution ?? null);
        this._comparison.set(data.comparison ?? null);
        this._topSpotlights.set(data.topPerformers || []);
        this._bottomSpotlights.set(data.bottomPerformers || []);
        this._perfLoading.set(false);
      },
      error: (err) => {
        this._perfError.set(err.message);
        this._perfLoading.set(false);
      }
    });
  }

  // --- Stock Breakdown ---
  private _stockKpis = signal<StockBreakdownKPIs | null>(null);
  private _stockEntries = signal<StoreStockEntry[]>([]);
  private _stockInsights = signal<AIInsight[]>([]);
  private _stockLoading = signal(false);
  private _stockError = signal<string | null>(null);

  readonly stockKpis = this._stockKpis.asReadonly();
  readonly stockEntries = this._stockEntries.asReadonly();
  readonly stockInsights = this._stockInsights.asReadonly();
  readonly stockLoading = this._stockLoading.asReadonly();
  readonly stockError = this._stockError.asReadonly();

  loadStockBreakdown(): void {
    this._stockLoading.set(true);
    this._stockError.set(null);

    this.http.get<StockBreakdownResponse>('/api/bff/stock-breakdown').subscribe({
      next: (data) => {
        this._stockKpis.set(data.kpis ?? null);
        this._stockEntries.set(data.stores || []);
        this._stockInsights.set(data.insights || []);
        this._stockLoading.set(false);
      },
      error: (err) => {
        this._stockError.set(err.message);
        this._stockLoading.set(false);
      }
    });
  }
}
