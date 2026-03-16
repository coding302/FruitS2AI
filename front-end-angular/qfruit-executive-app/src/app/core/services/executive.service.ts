import { Injectable, signal, computed, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import type { components, operations } from '../../api/types';

// Type aliases for cleaner code (BFF v3.0.0)
type StoreOverview = components['schemas']['StoreOverview'];
type ExecutiveKPIs = components['schemas']['ExecutiveKPIs'];
type StoreStatusDetail = components['schemas']['StoreStatusDetail'];
type ExecutiveDashboardResponse = operations['getExecutiveDashboard']['responses'][200]['content']['application/json'];

@Injectable({ providedIn: 'root' })
export class ExecutiveService {
  private http = inject(HttpClient);

  // State management with signals
  private _stores = signal<StoreOverview[]>([]);
  private _kpis = signal<ExecutiveKPIs | null>(null);
  private _storeDetails = signal<StoreStatusDetail[]>([]);
  private _loading = signal(false);
  private _error = signal<string | null>(null);

  // Public read-only signals
  stores = this._stores.asReadonly();
  kpis = this._kpis.asReadonly();
  storeDetails = this._storeDetails.asReadonly();
  loading = this._loading.asReadonly();
  error = this._error.asReadonly();

  // Computed values (auto-updates!)
  criticalStoreCount = computed(() =>
    this.stores().filter(s => s.status === 'critical').length
  );

  warningStoreCount = computed(() =>
    this.stores().filter(s => s.status === 'warning').length
  );

  totalStoreCount = computed(() => this.stores().length);

  // BFF: single call returns all dashboard data
  loadAll(): void {
    this._loading.set(true);
    this._error.set(null);

    this.http.get<ExecutiveDashboardResponse>('/api/bff/executive-dashboard')
      .subscribe({
        next: (data) => {
          this._stores.set(data.stores || []);
          this._kpis.set(data.kpis ?? null);
          this._storeDetails.set(data.storeStatuses || []);
          this._loading.set(false);
          console.log('✅ Loaded executive dashboard:', data.stores?.length || 0, 'stores');
        },
        error: (err) => {
          console.error('❌ Failed to load executive dashboard:', err);
          this._error.set('Failed to load executive dashboard');
          this._loading.set(false);
        }
      });
  }

  // Get specific store by ID
  getStoreById(storeId: string): StoreOverview | undefined {
    return this.stores().find(s => s.storeId === storeId);
  }
}
