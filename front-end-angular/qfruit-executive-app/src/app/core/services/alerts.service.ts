import { Injectable, inject, signal, computed } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import type { components, operations } from '../../api/types';

// Type aliases from OpenAPI contract (BFF v3.0.0)
type CriticalAlert = components['schemas']['CriticalAlert'];
type CriticalIssuesResponse = operations['getCriticalIssues']['responses'][200]['content']['application/json'];
export type CriticalIssuesSummary = components['schemas']['CriticalIssuesSummary'];
export type SummaryCard = components['schemas']['SummaryCard'];
export type CriticalRecommendation = components['schemas']['CriticalRecommendation'];

@Injectable({
  providedIn: 'root'
})
export class AlertsService {
  private http = inject(HttpClient);
  
  // State management with signals
  private _alerts = signal<CriticalAlert[]>([]);
  private _summary = signal<CriticalIssuesSummary | null>(null);
  private _recommendations = signal<CriticalRecommendation[]>([]);
  private _loading = signal(false);
  private _error = signal<string | null>(null);
  
  // Public read-only signals
  readonly alerts = this._alerts.asReadonly();
  readonly loading = this._loading.asReadonly();
  readonly error = this._error.asReadonly();
  readonly recommendations = this._recommendations.asReadonly();
  
  // Computed values
  readonly criticalAlertsCount = computed(() => 
    this.alerts().filter(a => a.severity === 'critical').length
  );

  readonly totalFinancialImpact = computed(() =>
    this._summary()?.totalFinancialLoss
      ?? this.alerts().reduce((sum, a) => sum + (a.financialImpact?.amount || 0), 0)
  );

  readonly clientsImpacted = computed(() => this._summary()?.clientsImpacted ?? 0);

  readonly avgDurationHours = computed(() => this._summary()?.avgDurationHours ?? 0);

  /** BFF-driven display cards for the 4-box summary banner */
  readonly summaryCards = computed(() => this._summary()?.cards ?? []);

  /**
   * Load all critical alerts
   */
  loadCriticalAlerts() {
    console.log('🔔 Loading critical alerts...');
    this._loading.set(true);
    this._error.set(null);
    
    this.http.get<CriticalIssuesResponse>('/api/bff/critical-issues').subscribe({
      next: (data) => {
          this._alerts.set(data.alerts || []);
          this._summary.set(data.summary ?? null);
          this._recommendations.set(data.recommendations || []);
          this._loading.set(false);
        console.log(`✅ Loaded ${data.alerts?.length || 0} critical alerts`);
      },
      error: (error) => {
        this._error.set(error.message);
        this._loading.set(false);
        console.error('❌ Failed to load critical alerts:', error);
      }
    });
  }

  /**
   * Execute an action on an alert (acknowledge, resolve, escalate)
   */
  executeAlertAction(alertId: string, action: string) {
    console.log(`🔔 Executing action "${action}" on alert ${alertId}...`);
    
    return this.http.post(`/api/bff/alerts/${alertId}/actions`, { action }).subscribe({
      next: (response) => {
        console.log(`✅ Alert action executed:`, response);
        // Reload alerts to reflect changes
        this.loadCriticalAlerts();
      },
      error: (error) => {
        console.error('❌ Failed to execute alert action:', error);
      }
    });
  }

  /**
   * Get a specific alert by ID
   */
  getAlertById(alertId: string): CriticalAlert | undefined {
    return this.alerts().find(a => a.alertId === alertId);
  }

  /**
   * Filter alerts by severity
   */
  getAlertsBySeverity(severity: CriticalAlert['severity']): CriticalAlert[] {
    return this.alerts().filter(a => a.severity === severity);
  }

  /**
   * Filter alerts by type
   */
  getAlertsByType(alertType: CriticalAlert['alertType']): CriticalAlert[] {
    return this.alerts().filter(a => a.alertType === alertType);
  }
}
