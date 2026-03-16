import { Component, OnInit, OnDestroy, inject, input, viewChild, ElementRef, effect, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { StoresService } from '../../core/services/stores.service';
import { NotificationService } from '../../core/services/notification.service';
import { EChartsService, CHART_COLORS } from '../../core/services/echarts.service';
import { WorkflowBarComponent } from '../../shared/components/workflow-bar/workflow-bar.component';
import { BreadcrumbComponent } from '../../shared/components/breadcrumb/breadcrumb.component';

@Component({
  selector: 'app-store-drill-down',
  standalone: true,
  imports: [CommonModule, RouterModule, WorkflowBarComponent, BreadcrumbComponent],
  templateUrl: './store-drill-down.component.html',
  styleUrls: ['./store-drill-down.component.scss']
})
export class StoreDrillDownComponent implements OnInit, OnDestroy {
  storeId = input.required<string>();
  service = inject(StoresService);
  private charts = inject(EChartsService);
  private notify = inject(NotificationService);
  private router = inject(Router);
  readonly breadcrumbs = [
    { label: 'Dashboard Exécutif', link: '/' },
    { label: 'Analyse Stock Magasin', link: undefined },
  ];

  private stockTrendEl = viewChild<ElementRef>('stockTrendChart');
  private qualityDistEl = viewChild<ElementRef>('qualityDistChart');

  constructor() {
    // Stock density trend line chart — visualMap colours below/above threshold
    effect(() => {
      const el = this.stockTrendEl()?.nativeElement;
      const analysis = this.service.stockAnalysis();
      const restocked = this.service.restocked();
      if (!el || !analysis?.densityTrend?.length) return;
      const basePoints = analysis.densityTrend;
      const displayPoints = restocked
        ? [...basePoints, { timestamp: '16:30', density: 85, threshold: 65 }]
        : basePoints;
      const times = displayPoints.map(p => {
        const ts = p.timestamp || '';
        return ts.length > 5 ? ts.slice(11, 16) : ts;
      });
      const densities = displayPoints.map(p => p.density);
      const threshold = displayPoints[0]?.threshold ?? 65;
      const lineColor = restocked ? CHART_COLORS.fresh : CHART_COLORS.primary;
      this.charts.init('sd-stockTrend', el, {
        tooltip: this.charts.tooltip('axis'),
        grid: { left: 50, right: 30, top: 40, bottom: 35, containLabel: true },
        xAxis: { type: 'category', data: times, boundaryGap: false, axisLabel: { fontSize: 11 } },
        yAxis: { type: 'value', min: 40, max: 100, name: '%', nameLocation: 'middle', nameGap: 35 },
        series: [{
          type: 'line', smooth: false, data: densities,
          lineStyle: { width: 3, color: lineColor },
          // Colour each dot red when below threshold, lineColor when above
          itemStyle: {
            color: (params: { dataIndex: number }) =>
              (densities[params.dataIndex] ?? 0) <= threshold
                ? CHART_COLORS.critical
                : lineColor
          },
          symbolSize: 8,
          markLine: {
            silent: true,
            data: [{
              yAxis: threshold,
              label: { formatter: `Seuil ${threshold}%`, position: 'insideEndTop', fontSize: 11 },
              lineStyle: { color: CHART_COLORS.critical, type: 'dashed', width: 2 }
            }]
          },
          markArea: {
            silent: true,
            itemStyle: { color: 'rgba(239,68,68,0.07)' },
            data: [[{ yAxis: 40 }, { yAxis: threshold }]]
          },
          markPoint: {
            data: restocked
              ? [{ type: 'max', name: 'Max', symbolSize: 50, label: { formatter: '{c}%' } }]
              : [{ type: 'min', name: 'Min', symbolSize: 50, label: { formatter: '{c}%' }, itemStyle: { color: CHART_COLORS.critical } }]
          }
        }]
      });
    });

    // Quality distribution donut chart
    effect(() => {
      const el = this.qualityDistEl()?.nativeElement;
      const section = this.service.sectionDetail();
      if (el && section?.qualityMetrics?.distribution) {
        const d = section.qualityMetrics.distribution;
        this.charts.init('sd-qualityDist', el, {
          tooltip: { trigger: 'item', formatter: '{b}: {c}% ({d}%)' },
          legend: { bottom: '5%', left: 'center' },
          series: [{
            name: 'Qualité',
            type: 'pie', radius: ['45%', '70%'],
            avoidLabelOverlap: false,
            itemStyle: { borderRadius: 8, borderColor: '#fff', borderWidth: 2 },
            data: [
              { value: d.fresh || 0, name: 'Frais',    itemStyle: { color: CHART_COLORS.fresh } },
              { value: d.good  || 0, name: 'Bon',      itemStyle: { color: CHART_COLORS.good } },
              { value: d.fair  || 0, name: 'Passable', itemStyle: { color: CHART_COLORS.fair } },
              { value: d.poor  || 0, name: 'Mauvais',  itemStyle: { color: CHART_COLORS.poor } }
            ],
            label: { show: true, formatter: '{b}\n{d}%', fontSize: 12, fontWeight: 'bold' },
            emphasis: {
              label: { show: true, fontSize: 14, fontWeight: 'bold' },
              itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0,0,0,0.2)' }
            }
          }]
        });
      }
    });
  }

  ngOnInit(): void {
    this.service.loadStoreDrillDown(this.storeId());
  }

  ngOnDestroy(): void {
    this.charts.destroy('sd-stockTrend');
    this.charts.destroy('sd-qualityDist');
  }

  // ── Resolved-state indicators ──────────────────────────────────────────────

  /** True once the restock is confirmed (post-action success banner) */
  readonly isRestocked = computed(() => this.service.restocked());

  /** True while restock is in-flight (spinner badge in alert banner) */
  readonly isRestockTriggered = computed(() => this.service.restockTriggered());

  /** CSS class for the Stock Actuel KPI box */
  readonly densityStatus = computed(() => this.isRestocked() ? 'success' : 'critical');

  /** Stock level subtitle for the trend chart */
  readonly stockChartSubtitle = computed(() =>
    this.isRestocked()
      ? 'Crise → Rétablissement · Réapprovisionnement réussi (+25% en 35 min)'
      : 'Dernières 8 heures · Données en temps réel du système de vision IA'
  );

  /** Subtitle for the timeline card */
  readonly timelineSubtitle = computed(() =>
    this.isRestocked()
      ? 'Chronologie complète — de la détection de la rupture à la résolution'
      : 'Séquence chronologique des événements détectés'
  );

  /** Arrow icon on density change row */
  readonly densityTrendIcon = computed(() =>
    this.isRestocked() ? 'trending_up' : 'trending_down'
  );

  /** Sub-label under density value */
  readonly densityChangeLabel = computed(() =>
    this.isRestocked() ? '+25% en 35 min' : '-18% en 4h'
  );

  /** Priority CSS class helper */
  actionPriorityClass(priority: string): string {
    return 'priority-' + priority;
  }

  /** Icon colour for a priority level */
  actionIconColor(priority: string): string {
    return (priority === 'high') ? 'var(--error-500, #DC2626)' : 'var(--warning-500, #D97706)';
  }

  /** French badge label for a priority */
  priorityLabel(priority: string): string {
    const map: Record<string, string> = { high: 'Priorité Haute', medium: 'Priorité Moyenne', low: 'Priorité Basse' };
    return map[priority] ?? priority;
  }

  // ── Action handlers ────────────────────────────────────────────────────────

  /** Launch urgent restock — triggers intermediate then resolved state */
  onRestockAction(): void {
    this.service.setRestockTriggered();
    this.notify.warning('Réapprovisionnement urgence déclenché — AgriSOUK (#P567) contacté, livraison 30 min...');
    window.setTimeout(() => {
      this.service.setRestocked();
      this.notify.success('Réapprovisionnement confirmé — 250 kg bananes livrés. Densité rétablie à 85%.');
    }, 3000);
  }

  /** Contact manager action */
  onContactManager(): void {
    const mgr = this.service.contacts().find(c => c.role.includes('Directeur'));
    this.notify.success(`Responsable Magasin notifi\u00e9 \u2014 ${mgr?.name ?? 'Manager'} (${mgr?.code ?? ''})`);
  }

  /** Contact section manager from alert banner */
  onContactSection(): void {
    const sec = this.service.contacts().find(c => c.role.includes('Section'));
    this.notify.info(`Responsable Section Bananes contact\u00e9 \u2014 ${sec?.name ?? 'Responsable'} (${sec?.code ?? ''})`);
  }

  /** Person card contact button */
  onContactPerson(name: string, method: string): void {
    this.notify.info(`${method === 'call' ? 'Appel initié' : 'Email envoyé'} — ${name}`);
  }

  /** Execute a recommended action */
  onExecuteAction(title: string): void {
    this.notify.success(`Action lancée : ${title}`);
  }

  /** Navigate to Trends & Forecast */
  goToTrends(): void {
    this.router.navigate(['/trends']);
  }
}
