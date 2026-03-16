import { Injectable, inject, signal, computed } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import type { components, operations } from '../../api/types';

type AlertManagementResponse = operations['getAlertManagement']['responses'][200]['content']['application/json'];
type AlertStats = components['schemas']['AlertStats'];
type ManagedAlert = components['schemas']['ManagedAlert'];
type NotificationSettings = components['schemas']['NotificationSettings'];

@Injectable({ providedIn: 'root' })
export class AlertManagementService {
  private http = inject(HttpClient);

  private _stats = signal<AlertStats | null>(null);
  private _alerts = signal<ManagedAlert[]>([]);
  private _notificationSettings = signal<NotificationSettings | null>(null);
  private _loading = signal(false);
  private _error = signal<string | null>(null);

  readonly stats = this._stats.asReadonly();
  readonly alerts = this._alerts.asReadonly();
  readonly notificationSettings = this._notificationSettings.asReadonly();
  readonly loading = this._loading.asReadonly();
  readonly error = this._error.asReadonly();

  readonly unresolvedCount = computed(() =>
    this.alerts().filter(a => a.status !== 'resolved').length
  );

  readonly criticalCount = computed(() =>
    this.alerts().filter(a => a.severity === 'critical').length
  );

  loadAll(): void {
    this._loading.set(true);
    this._error.set(null);

    this.http.get<AlertManagementResponse>('/api/bff/alert-management').subscribe({
      next: (data) => {
        this._stats.set(data.stats ?? null);
        this._alerts.set(data.alerts || []);
        this._notificationSettings.set(data.notificationSettings ?? null);
        this._loading.set(false);
      },
      error: (err) => {
        this._error.set(err.message);
        this._loading.set(false);
      }
    });
  }

  assignAlert(alertId: string, assignee: string) {
    return this.http.post(`/api/bff/alerts/${alertId}/assign`, { assignee }).subscribe({
      next: () => this.loadAll(),
      error: (err) => console.error('Failed to assign alert:', err)
    });
  }

  executeAction(alertId: string, action: string) {
    return this.http.post(`/api/bff/alerts/${alertId}/actions`, { action }).subscribe({
      next: () => this.loadAll(),
      error: (err) => console.error('Failed to execute action:', err)
    });
  }
}
