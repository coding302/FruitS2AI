import { Component, OnInit, inject, signal, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { AlertManagementService } from '../../core/services/alert-management.service';
import { WorkflowBarComponent } from '../../shared/components/workflow-bar/workflow-bar.component';
import { BreadcrumbComponent, BreadcrumbItem } from '../../shared/components/breadcrumb/breadcrumb.component';
import type { components } from '../../api/types';

type FinancialImpact = components['schemas']['FinancialImpact'];
type ManagedAlert = components['schemas']['ManagedAlert'];

@Component({
  selector: 'app-alert-management',
  standalone: true,
  imports: [CommonModule, RouterModule, WorkflowBarComponent, BreadcrumbComponent],
  templateUrl: './alert-management.component.html',
  styleUrls: ['./alert-management.component.scss']
})
export class AlertManagementComponent implements OnInit {
  service = inject(AlertManagementService);
  activeTab = signal<'all' | 'unread' | 'resolved'>('all');
  severityFilter = signal<string>('all');
  locationFilter = signal<string>('all');
  typeFilter = signal<string>('all');
  assigningAlertId = signal<string | null>(null);

  readonly ASSIGNEE_OPTIONS = [
    { label: 'Responsable Magasin' },
    { label: 'Équipe Qualité' },
    { label: 'Équipe Logistique' },
    { label: 'Moi-même' },
  ];

  breadcrumbs: BreadcrumbItem[] = [
    { label: 'Tableau de Bord', link: '/executive-dashboard' },
    { label: 'Gestion des Alertes' }
  ];

  ngOnInit(): void {
    this.service.loadAll();
  }

  /** Unique location values for the filter dropdown */
  get uniqueLocations(): string[] {
    const locations = this.service.alerts()
      .map(a => a.location)
      .filter((loc): loc is string => !!loc);
    return [...new Set(locations)];
  }

  setTab(tab: 'all' | 'unread' | 'resolved'): void {
    this.activeTab.set(tab);
  }

  get filteredAlerts(): ManagedAlert[] {
    let alerts = this.service.alerts();
    const tab = this.activeTab();
    if (tab === 'unread') alerts = alerts.filter(a => a.status !== 'resolved');
    if (tab === 'resolved') alerts = alerts.filter(a => a.status === 'resolved');
    const sev = this.severityFilter();
    if (sev !== 'all') alerts = alerts.filter(a => a.severity === sev);
    const loc = this.locationFilter();
    if (loc !== 'all') alerts = alerts.filter(a => a.location === loc);
    const type = this.typeFilter();
    if (type !== 'all') alerts = alerts.filter(a => a.alertType === type);
    return alerts;
  }

  getResolvedCount(): number {
    return this.service.alerts().filter(a => a.status === 'resolved').length;
  }

  getInProgressCount(): number {
    return this.service.alerts().filter(a => a.status === 'in_progress').length;
  }

  /** Drill-down route based on alertType — must match registered paths in app.routes.ts */
  getAlertRoute(alert: ManagedAlert): string[] | null {
    if (!alert.storeId) return null;
    const qualityTypes = ['quality_degradation', 'high_defects', 'ai_confidence', 'temperature'];
    const stockTypes = ['empty_shelf'];
    if (alert.alertType && qualityTypes.includes(alert.alertType)) {
      return ['/quality', alert.storeId];
    }
    if (alert.alertType && stockTypes.includes(alert.alertType)) {
      return ['/store', alert.storeId];
    }
    return null;
  }

  /** Map severity to Material icon name */
  getSeverityIcon(severity: string): string {
    const map: Record<string, string> = {
      critical: 'dangerous',
      high: 'warning',
      medium: 'psychology',
      low: 'trending_up'
    };
    return map[severity] || 'notifications';
  }

  /** Map severity to French label */
  getSeverityLabel(severity: string): string {
    const map: Record<string, string> = {
      critical: 'Critique',
      high: 'Haute',
      medium: 'Moyenne',
      low: 'Basse'
    };
    return map[severity] || severity;
  }

  /** Map alertType to French label */
  getTypeLabel(alertType: string | undefined): string {
    const map: Record<string, string> = {
      quality_degradation: 'Qualité',
      empty_shelf: 'Stock',
      high_defects: 'Défauts',
      temperature: 'Température',
      ai_confidence: 'IA',
      improvement: 'Amélioration'
    };
    return alertType ? (map[alertType] || alertType) : '';
  }

  /** Label for the impact box based on severity */
  getImpactLabel(severity: string): string {
    if (severity === 'low') return 'Économie potentielle :';
    return 'Impact financier :';
  }

  /** Whether the impact is a positive (savings) value */
  isPositiveImpact(impact: FinancialImpact | null | undefined): boolean {
    if (!impact) return false;
    return (impact.amount ?? 0) > 0 && (impact.period === 'économie' || impact.period === 'par mois');
  }

  /** Format impact for display */
  formatImpact(impact: FinancialImpact | null | undefined): string {
    if (!impact) return '';
    const amount = impact.amount ?? 0;
    const currency = impact.currency || 'MAD';
    const period = impact.period ? ` ${impact.period}` : '';
    return `${amount.toLocaleString('fr-FR')} ${currency}${period}`;
  }

  onAction(alertId: string, action: string): void {
    this.service.executeAction(alertId, action);
  }

  toggleAssignPanel(alertId: string): void {
    this.assigningAlertId.set(
      this.assigningAlertId() === alertId ? null : alertId
    );
  }

  doAssign(alertId: string, assignee: string): void {
    this.service.assignAlert(alertId, assignee);
    this.assigningAlertId.set(null);
  }
}
