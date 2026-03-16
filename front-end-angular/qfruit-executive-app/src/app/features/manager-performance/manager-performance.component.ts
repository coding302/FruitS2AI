import { Component, OnInit, OnDestroy, inject, viewChild, ElementRef, effect } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ManagerPerformanceService } from '../../core/services/manager-performance.service';
import { EChartsService } from '../../core/services/echarts.service';
import { WorkflowBarComponent } from '../../shared/components/workflow-bar/workflow-bar.component';
import { BreadcrumbComponent, BreadcrumbItem } from '../../shared/components/breadcrumb/breadcrumb.component';

@Component({
  selector: 'app-manager-performance',
  standalone: true,
  imports: [CommonModule, WorkflowBarComponent, BreadcrumbComponent],
  templateUrl: './manager-performance.component.html',
  styleUrls: ['./manager-performance.component.scss']
})
export class ManagerPerformanceComponent implements OnInit, OnDestroy {
  service = inject(ManagerPerformanceService);
  private charts = inject(EChartsService);

  private responseEl = viewChild<ElementRef>('responseChart');

  breadcrumbs: BreadcrumbItem[] = [
    { label: 'Tableau de Bord', link: '/executive-dashboard' },
    { label: 'Performance Managers' }
  ];

  /** Methodology ranking weights */
  methodologyItems = [
    { label: 'Temps de réponse', weight: '25%' },
    { label: 'Δ Qualité magasin', weight: '25%' },
    { label: 'Δ Densité stock', weight: '20%' },
    { label: 'Ratio proactif', weight: '20%' },
    { label: 'Bonnes pratiques', weight: '10%' }
  ];

  constructor() {
    effect(() => {
      const el = this.responseEl()?.nativeElement;
      const trends = this.service.responseTrends();
      if (el && trends.length) {
        const weeks = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8'];
        this.charts.init('mgr-response', el, {
          tooltip: this.charts.tooltip('axis'),
          legend: { data: trends.map(t => t.name || ''), bottom: 0 },
          xAxis: { type: 'category', data: weeks },
          yAxis: { type: 'value', name: 'min', min: 0, max: 80 },
          series: trends.map(t => ({
            name: t.name || '', type: 'line' as const, smooth: true,
            data: t.data || [],
            lineStyle: { color: t.color || '' },
            itemStyle: { color: t.color || '' }
          }))
        });
      }
    });
  }

  ngOnInit(): void {
    this.service.loadAll();
  }

  ngOnDestroy(): void {
    this.charts.destroy('mgr-response');
  }

  /** Extract initials from full name (e.g. "Rachid Amine" → "RA") */
  getInitials(name: string): string {
    return name.split(' ').map(w => w.charAt(0)).join('').toUpperCase().slice(0, 2);
  }

  /** Gradient background based on rank */
  getAvatarGradient(rank: number): string {
    const gradients: Record<number, string> = {
      1: 'linear-gradient(135deg, #10B981, #059669)',
      2: 'linear-gradient(135deg, #3B82F6, #2563EB)',
      3: 'linear-gradient(135deg, #F59E0B, #D97706)',
      4: 'linear-gradient(135deg, #8B5CF6, #7C3AED)',
      5: 'linear-gradient(135deg, #94A3B8, #64748B)'
    };
    return gradients[rank] || 'linear-gradient(135deg, #94A3B8, #64748B)';
  }

  /** Rank badge CSS class */
  getRankClass(rank: number): string {
    if (rank === 1) return 'rank-gold';
    if (rank === 2) return 'rank-silver';
    if (rank === 3) return 'rank-bronze';
    return 'rank-default';
  }

  /** Rank badge icon name */
  getRankIcon(rank: number): string {
    const icons: Record<number, string> = {
      1: 'emoji_events',
      2: 'workspace_premium',
      3: 'military_tech',
      4: 'looks_4',
      5: 'looks_5'
    };
    return icons[rank] || 'tag';
  }

  /** KPI value color class based on metric type and value */
  getKpiClass(metric: string, value: number | undefined | null): string {
    if (value == null) return '';
    if (metric === 'responseTime') {
      if (value <= 30) return 'excellent';
      if (value <= 45) return 'good';
      if (value <= 60) return 'average';
      return 'poor';
    }
    if (metric === 'quality' || metric === 'density') {
      if (value >= 90) return 'excellent';
      if (value >= 85) return 'good';
      if (value >= 80) return 'average';
      return 'poor';
    }
    if (metric === 'emptyAlerts') {
      if (value <= 0.5) return 'excellent';
      if (value <= 1) return 'good';
      if (value <= 1.5) return 'average';
      return 'poor';
    }
    if (metric === 'proactive') {
      if (value >= 80) return 'excellent';
      if (value >= 60) return 'good';
      if (value >= 50) return 'average';
      return 'poor';
    }
    return '';
  }

  /** Change indicator direction class */
  getChangeClass(change: number): string {
    if (change > 2) return 'up';
    if (change < -2) return 'down';
    return 'flat';
  }

  /** Format change value with sign */
  formatChange(change: number): string {
    if (change > 0) return `+${change}`;
    return `${change}`;
  }

  /** Format KPI change text for summary cards */
  formatChangeText(change: number | undefined, period: string): string {
    if (change == null) return '';
    const dir = change < 0 ? '↓' : '↑';
    const abs = Math.abs(change);
    return `${dir} ${abs} min vs ${period || 'mois dernier'} — réseau complet`;
  }

  /** Determine badge category class from badge text */
  getBadgeClass(badge: string): string {
    const lower = badge.toLowerCase();
    if (lower.includes('attention') || lower.includes('améliorer') || lower.includes('formation') || lower.includes('aucun')) {
      return 'attention';
    }
    if (lower.includes('adopti') || lower.includes('partag') || lower.includes('collabor') || lower.includes('processus') || lower.includes('instauré')) {
      return 'practice';
    }
    return 'achievement';
  }

  /** Map badge text to icon */
  getBadgeIcon(badge: string): string {
    const lower = badge.toLowerCase();
    if (lower.includes('progression')) return 'star';
    if (lower.includes('partagé') || lower.includes('adopté')) return 'share';
    if (lower.includes('rupture') || lower.includes('zéro')) return 'verified';
    if (lower.includes('livraison') || lower.includes('planning')) return 'local_shipping';
    if (lower.includes('collabor')) return 'handshake';
    if (lower.includes('crise') || lower.includes('urgence')) return 'emergency';
    if (lower.includes('temp') || lower.includes('contrôle')) return 'thermostat';
    if (lower.includes('formation')) return 'school';
    if (lower.includes('attention') || lower.includes('aucun')) return 'warning';
    if (lower.includes('roulement') || lower.includes('adoption')) return 'sync';
    if (lower.includes('améliorer')) return 'schedule';
    return 'star';
  }
}
