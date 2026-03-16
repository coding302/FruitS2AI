import { Injectable, inject, signal, computed } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import type { components, operations } from '../../api/types';

type ManagerPerformanceResponse = operations['getManagerPerformance']['responses'][200]['content']['application/json'];
type ManagerPerformanceKPIs = components['schemas']['ManagerPerformanceKPIs'];
type ManagerCard = components['schemas']['ManagerCard'];
type ManagerResponseTrend = components['schemas']['ManagerResponseTrend'];

@Injectable({ providedIn: 'root' })
export class ManagerPerformanceService {
  private http = inject(HttpClient);

  private _kpis = signal<ManagerPerformanceKPIs | null>(null);
  private _managers = signal<ManagerCard[]>([]);
  private _responseTrends = signal<ManagerResponseTrend[]>([]);
  private _loading = signal(false);
  private _error = signal<string | null>(null);

  readonly kpis = this._kpis.asReadonly();
  readonly managers = this._managers.asReadonly();
  readonly responseTrends = this._responseTrends.asReadonly();
  readonly loading = this._loading.asReadonly();
  readonly error = this._error.asReadonly();

  readonly topManager = computed(() => {
    const sorted = [...this.managers()].sort((a, b) => (a.rank || 999) - (b.rank || 999));
    return sorted[0] ?? null;
  });

  loadAll(): void {
    this._loading.set(true);
    this._error.set(null);

    this.http.get<ManagerPerformanceResponse>('/api/bff/manager-performance').subscribe({
      next: (data) => {
        this._kpis.set(data.kpis ?? null);
        this._managers.set(data.managers || []);
        this._responseTrends.set(data.responseTrends || []);
        this._loading.set(false);
      },
      error: (err) => {
        this._error.set(err.message);
        this._loading.set(false);
      }
    });
  }
}
