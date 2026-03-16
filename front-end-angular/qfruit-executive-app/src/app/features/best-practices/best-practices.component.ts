import { Component, OnInit, OnDestroy, inject, viewChild, ElementRef, effect, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { AnalyticsService } from '../../core/services/analytics.service';
import { EChartsService, CHART_COLORS } from '../../core/services/echarts.service';
import { WorkflowBarComponent } from '../../shared/components/workflow-bar/workflow-bar.component';
import { BreadcrumbComponent, BreadcrumbItem } from '../../shared/components/breadcrumb/breadcrumb.component';
import type { components } from '../../api/types';

type ValidatedPractice = components['schemas']['ValidatedPractice'];
type AdoptionEntry = components['schemas']['AdoptionEntry'];

@Component({
  selector: 'app-best-practices',
  standalone: true,
  imports: [CommonModule, RouterModule, WorkflowBarComponent, BreadcrumbComponent],
  templateUrl: './best-practices.component.html',
  styleUrls: ['./best-practices.component.scss']
})
export class BestPracticesComponent implements OnInit, OnDestroy {
  service = inject(AnalyticsService);
  private charts = inject(EChartsService);

  private impactChartEl = viewChild<ElementRef>('practiceImpactChart');
  private corrChartEl = viewChild<ElementRef>('correlationChart');

  breadcrumbs: BreadcrumbItem[] = [
    { label: 'Tableau de Bord', link: '/executive-dashboard' },
    { label: 'Bonnes Pratiques' }
  ];

  summaryCards = computed(() => {
    const kpis = this.service.practiceKpis();
    if (!kpis) return [];
    const ns = kpis.estimatedNetworkSavings;
    return [
      { label: 'Pratiques Validées',       value: String(kpis.validatedPractices ?? '--'), detail: 'Impact confirmé sur ≥2 magasins, ≥4 semaines', color: 'green' },
      { label: 'En Phase Pilote',           value: String(kpis.pilotingPractices ?? '--'),  detail: 'Test en cours sur 1 à 2 magasins', color: 'blue' },
      { label: 'Corrélations Détectées',    value: String(kpis.correlationsDetected ?? '--'), detail: 'Liens action → résultat visuel identifiés par IA', color: 'amber' },
      { label: 'Économies Réseau Estimées', value: ns ? `${Math.round((ns.min ?? 0) / 1000)}–${Math.round((ns.max ?? 0) / 1000)}k` : '--', detail: `${ns?.currency ?? 'MAD'}/mois si adoption complète`, color: 'purple' },
    ];
  });

  getPracticeIcon(p: ValidatedPractice): string {
    const map: Record<string, string> = {
      'BP-001': 'autorenew', 'BP-002': 'local_shipping', 'BP-003': 'thermostat',
      'BP-004': 'compare_arrows', 'BP-005': 'event_repeat',
    };
    return map[p.practiceId ?? ''] ?? 'star';
  }

  getPracticeIconBgCls(p: ValidatedPractice): string {
    const map: Record<string, string> = {
      'BP-001': 'icon-bg-green', 'BP-002': 'icon-bg-blue', 'BP-003': 'icon-bg-amber',
      'BP-004': 'icon-bg-purple', 'BP-005': 'icon-bg-pink',
    };
    return map[p.practiceId ?? ''] ?? 'icon-bg-green';
  }

  getPracticeOriginIcon(p: ValidatedPractice): string {
    return p.origin?.manager?.includes('IA') ? 'smart_toy' : 'store';
  }

  getPracticeOriginText(p: ValidatedPractice): string {
    return [p.origin?.store, p.origin?.manager].filter(Boolean).join(' — ');
  }

  getAdoptionCls(entry: AdoptionEntry): string { return entry.status ?? 'pending'; }

  getAdoptionIcon(entry: AdoptionEntry): string {
    const map: Record<string, string> = { adopted: 'check_circle', testing: 'science', pending: 'hourglass_top' };
    return map[entry.status ?? 'pending'] ?? 'hourglass_top';
  }
  constructor() {
    // Chart 1: Practice Impact Before/After (grouped bar)
    effect(() => {
      const el = this.impactChartEl()?.nativeElement;
      const isDark = this.charts.isDark();
      if (!el) return;
      this.charts.init('bp-impact', el, {
        backgroundColor: 'transparent',
        tooltip: this.charts.tooltip('axis'),
        legend: { bottom: 0, data: ['Avant', 'Apr\u00e8s'], textStyle: { fontSize: 11 } },
        grid: { left: 60, right: 20, top: 15, bottom: 40 },
        xAxis: {
          type: 'category',
          data: [
            'Roulement 4h\n(Agadir)',
            'Roulement 4h\n(Marrakech)',
            'Livraison 11h\n(Rabat)',
            'R\u00e9appro pic\n(Casa Ma\u00e2rif)',
            'Contr\u00f4le temp.\n(Casa Plage)'
          ],
          axisLabel: { fontSize: 9, interval: 0 }
        },
        yAxis: { type: 'value', min: 50, max: 100, axisLabel: { formatter: '{value}%' } },
        series: [
          { name: 'Avant', type: 'bar', data: [81, 80, 68, 76, 83], barWidth: '30%', itemStyle: { color: CHART_COLORS.critical, borderRadius: [4, 4, 0, 0] } },
          { name: 'Apr\u00e8s', type: 'bar', data: [96, 86, 84, 88, 89], barWidth: '30%', itemStyle: { color: CHART_COLORS.excellent, borderRadius: [4, 4, 0, 0] } }
        ]
      });
    });

    // Chart 2: Correlation Heatmap
    effect(() => {
      const el = this.corrChartEl()?.nativeElement;
      const isDark = this.charts.isDark();
      if (!el) return;
      const actions = ['R\u00e9appro 4h', 'Livraison recal\u00e9e', 'Contr\u00f4le temp.', 'R\u00e9appro pic', 'Scoring fourn.'];
      const results = ['\u2191 Densit\u00e9', '\u2193 Ruptures', '\u2193 D\u00e9fauts', '\u2191 Qualit\u00e9', '\u2193 Temps r\u00e9p.'];
      const data = [
        [0, 0, 0.95], [0, 1, 0.88], [0, 2, 0.20], [0, 3, 0.42], [0, 4, 0.75],
        [1, 0, 0.82], [1, 1, 0.91], [1, 2, 0.15], [1, 3, 0.35], [1, 4, 0.30],
        [2, 0, 0.10], [2, 1, 0.12], [2, 2, 0.93], [2, 3, 0.85], [2, 4, 0.65],
        [3, 0, 0.78], [3, 1, 0.72], [3, 2, 0.18], [3, 3, 0.40], [3, 4, 0.25],
        [4, 0, 0.15], [4, 1, 0.20], [4, 2, 0.70], [4, 3, 0.68], [4, 4, 0.10]
      ];
      this.charts.init('bp-correlation', el, {
        backgroundColor: 'transparent',
        tooltip: {
          ...this.charts.tooltip('item'),
          formatter: (p: any) => actions[p.value[0]] + ' \u2192 ' + results[p.value[1]] + '<br/><strong>' + p.value[2].toFixed(2) + '</strong>'
        },
        grid: { left: 100, right: 40, top: 10, bottom: 60 },
        xAxis: {
          type: 'category', data: results,
          axisLabel: { fontSize: 9, interval: 0, rotate: 20 },
          splitArea: { show: true, areaStyle: { color: ['transparent', 'rgba(0,0,0,0.02)'] } }
        },
        yAxis: { type: 'category', data: actions, axisLabel: { fontSize: 9 } },
        visualMap: {
          min: 0, max: 1, calculable: false, orient: 'horizontal', left: 'center', bottom: 0,
          inRange: { color: ['#F1F5F9', '#BBF7D0', '#34D399', '#059669', '#065F46'] },
          text: ['Fort', 'Faible'], textStyle: { fontSize: 10 }
        },
        series: [{
          type: 'heatmap', data: data,
          label: { show: true, fontSize: 10, fontWeight: 600 },
          emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.3)' } }
        }]
      });
    });
  }

  ngOnInit(): void {
    this.service.loadBestPractices();
  }

  ngOnDestroy(): void {
    this.charts.destroy('bp-impact');
    this.charts.destroy('bp-correlation');
  }
}
