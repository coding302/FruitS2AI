import { Component, OnInit, OnDestroy, inject, input, viewChild, ElementRef, effect, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { QualityService } from '../../core/services/quality.service';
import { NotificationService } from '../../core/services/notification.service';
import { EChartsService, CHART_COLORS } from '../../core/services/echarts.service';
import { DevScenarioService } from '../../core/services/dev-scenario.service';
import { WorkflowBarComponent } from '../../shared/components/workflow-bar/workflow-bar.component';
import { BreadcrumbComponent, BreadcrumbItem } from '../../shared/components/breadcrumb/breadcrumb.component';

@Component({
  selector: 'app-quality-drill-down',
  standalone: true,
  imports: [CommonModule, RouterModule, WorkflowBarComponent, BreadcrumbComponent],
  templateUrl: './quality-drill-down.component.html',
  styleUrls: ['./quality-drill-down.component.scss']
})
export class QualityDrillDownComponent implements OnInit, OnDestroy {
  storeId = input.required<string>();
  service = inject(QualityService);
  private charts = inject(EChartsService);
  private notify = inject(NotificationService);
  private router = inject(Router);
  private devScenario = inject(DevScenarioService);

  private defectTrendEl = viewChild<ElementRef>('defectTrendChart');
  private qualityPieEl = viewChild<ElementRef>('qualityPieChart');

  /** Breadcrumbs */
  breadcrumbs: BreadcrumbItem[] = [
    { label: 'Tableau de Bord', link: '/executive-dashboard' },
    { label: 'Magasins', link: '/store-performance' },
    { label: 'Qualité Magasin' }
  ];

  constructor() {
    // Defect trend line chart — single line with visualMap color zones
    effect(() => {
      const el = this.defectTrendEl()?.nativeElement;
      const trends = this.service.spoilageTrends();
      if (el && trends?.trend?.length) {
        const points = trends.trend;
        const months = ['Jan','Fév','Mar','Avr','Mai','Jun','Jul','Aoû','Sep','Oct','Nov','Déc'];
        const times = points.map(p => {
          const ts = p.timestamp || '';
          if (!ts) return '';
          const d = new Date(ts);
          return `${d.getUTCDate().toString().padStart(2,'0')} ${months[d.getUTCMonth()]} ${ts.slice(11,16)}`;
        });
        const rates = points.map(p => p.spoilageRate);
        const threshold = trends.threshold || 8;
        this.charts.init('qd-defectTrend', el, {
          tooltip: this.charts.tooltip('axis'),
          grid: { top: 40, right: 30, bottom: 40, left: 50 },
          xAxis: { type: 'category', data: times, boundaryGap: false },
          yAxis: { type: 'value', name: 'Taux Défauts (%)', min: 0 },
          visualMap: {
            show: false, pieces: [
              { lte: threshold, color: CHART_COLORS.fresh },
              { gt: threshold, lte: 15, color: CHART_COLORS.fair },
              { gt: 15, color: CHART_COLORS.critical }
            ]
          },
          series: [{
            type: 'line', smooth: true, data: rates, symbol: 'circle', symbolSize: 6,
            areaStyle: { opacity: 0.08 },
            markLine: {
              silent: true,
              data: [{ yAxis: threshold, label: { formatter: 'Seuil {c}%', position: 'end' }, lineStyle: { color: CHART_COLORS.warning, type: 'dashed', width: 2 } }]
            },
            markPoint: {
              data: [{ type: 'max', name: 'Max', symbolSize: 50, label: { formatter: '{c}%' } }]
            }
          }]
        });
      }
    });

    // Quality distribution donut — clean segments, no border separation
    effect(() => {
      const el = this.qualityPieEl()?.nativeElement;
      const trends = this.service.spoilageTrends();
      if (el && trends?.qualityDistribution) {
        const d = trends.qualityDistribution;
        this.charts.init('qd-qualityPie', el, {
          tooltip: this.charts.tooltip('item'),
          legend: { bottom: 10, left: 'center', orient: 'horizontal', itemGap: 20, textStyle: { fontSize: 12 } },
          series: [{
            type: 'pie', radius: ['40%', '65%'], center: ['50%', '45%'],
            itemStyle: {},
            data: [
              { value: d.fresh || 0, name: 'Frais', itemStyle: { color: CHART_COLORS.fresh } },
              { value: d.good || 0, name: 'Bon', itemStyle: { color: CHART_COLORS.good } },
              { value: d.fair || 0, name: 'Passable', itemStyle: { color: CHART_COLORS.fair } },
              { value: d.poor || 0, name: 'Mauvais', itemStyle: { color: CHART_COLORS.poor } }
            ],
            label: { show: true, formatter: '{b}\n{d}%', fontSize: 11 },
            emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0, 0, 0, 0.2)' } }
          }]
        });
      }
    });
  }

  ngOnInit(): void {
    this.service.loadAllForStore(this.storeId());
  }

  ngOnDestroy(): void {
    this.charts.destroy('qd-defectTrend');
    this.charts.destroy('qd-qualityPie');
  }

  // ── Resolved-state indicators ─────────────────────────────────────────────

  /** True once currentRate drops at or below threshold (post-action) */
  readonly isResolved = computed(() => {
    const t = this.service.spoilageTrends();
    return t !== null && (t.currentRate ?? 0) <= (t.threshold ?? 8);
  });

  /**
   * True when an urgent action has been launched but AI scan has not yet confirmed
   * recovery. Detected via the shared DevScenarioService signal (updated immediately
   * on button click) AND the sentinel timeline entry from the triggered mock builder.
   */
  readonly isTriggered = computed(() => {
    if (this.isResolved()) return false;
    // DevScenarioService signal updates instantly on button click (no HTTP round-trip).
    if (this.devScenario.scenario() === 'triggered') return true;
    return this.service.timeline().some(e => (e.title ?? '').startsWith('⚡'));
  });

  /** CSS class for the Taux-Défauts KPI box */
  readonly defectRateStatus = computed(() =>
    this.isResolved() ? 'success' : 'critical'
  );

  /** CSS class for the Detections KPI box */
  readonly criticalCountStatus = computed(() => {
    if (this.service.spoilageTrends() === null) return 'warning';
    return this.isResolved() ? 'success' : 'critical';
  });

  /** Trending icon for defect rate */
  readonly defectTrendIcon = computed(() =>
    this.isResolved() ? 'trending_down' : 'trending_up'
  );

  /** Sub-label under defect rate value */
  readonly defectRateChangeLabel = computed(() => {
    const t = this.service.spoilageTrends();
    return this.isResolved()
      ? `✓ Sous seuil ${t?.threshold ?? 8}%`
      : `Seuil ${t?.threshold ?? 8}%`;
  });

  /** Count and label for the second KPI box */
  readonly positiveScansCount = computed(() =>
    this.service.detections().filter(
      d => d.classification === 'fresh' || d.classification === 'good'
    ).length
  );

  /** Subtitle for the defect trend chart */
  readonly defectChartSubtitle = computed(() =>
    this.isResolved()
      ? 'Crise → Rétablissement : 00:30 – 18:00 · ✅ Action corrective réussie'
      : 'Dernières 10 heures · Détection IA en temps réel'
  );

  /** Sub-title for the timeline card */
  readonly timelineSubtitle = computed(() =>
    this.isResolved()
      ? 'Chronologie complète intervention — de la détection à la résolution'
      : 'Historique détaillé de la dégradation qualité'
  );

  /** Priority CSS class for recommended action cards */
  actionPriorityClass(priority: string | undefined): string {
    return 'priority-' + (priority || 'medium');
  }

  /** Icon colour for a priority level */
  actionIconColor(priority: string | undefined): string {
    if (priority === 'completed') return 'var(--success-500, #10B981)';
    return (priority === 'urgent' || priority === 'high')
      ? 'var(--error-500, #DC2626)'
      : 'var(--warning-500, #D97706)';
  }

  /** French label for a priority value */
  priorityLabel(priority: string | undefined): string {
    const map: Record<string, string> = {
      urgent: 'Priorité Urgente', high: 'Priorité Haute',
      medium: 'Priorité Moyenne', low: 'Priorité Basse',
      completed: '✅ Complété'
    };
    return map[priority ?? ''] ?? priority ?? '';
  }

  /** Urgent action button handler — triggers intermediate crisis response state */
  onUrgentAction(): void {
    // Update dev scenario signal immediately so the switcher circle and badge
    // reflect the new state without waiting for the HTTP response.
    this.devScenario.set('triggered');
    this.notify.warning('🚨 Action urgente déclenchée — retrait des lots affectés en cours, scan IA en attente');
    this.service.triggerQualityAction(this.storeId());
  }

  /** Contact quality manager handler (alert banner) */
  onContactManager(): void {
    this.notify.success('📞 Responsable Qualité notifié — Youssef Benali (M-CP-03)');
  }

  /** Contact icon button handler */
  onContactPerson(name: string, method: string): void {
    this.notify.info(`${method === 'call' ? '📞' : '📧'} ${method === 'call' ? 'Appel' : 'Email'} envoyé à ${name}`);
  }

  /** Execute a recommended action */
  onExecuteRecommendation(action: string): void {
    if (action.startsWith('✅')) {
      this.notify.info('ℹ️ Action déjà complétée');
      return;
    }
    this.notify.success(`✅ Action lancée : ${action}`);
  }

  /** Navigate to Trends & Forecast page */
  goToTrends(): void {
    this.router.navigate(['/trends']);
  }
}
