import { Component, OnInit, OnDestroy, inject, viewChild, ElementRef, effect } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { StorePerformanceService } from '../../core/services/store-performance.service';
import { EChartsService, CHART_COLORS } from '../../core/services/echarts.service';
import { WorkflowBarComponent } from '../../shared/components/workflow-bar/workflow-bar.component';

@Component({
  selector: 'app-store-performance',
  standalone: true,
  imports: [CommonModule, RouterModule, WorkflowBarComponent],
  templateUrl: './store-performance.component.html',
  styleUrls: ['./store-performance.component.scss']
})
export class StorePerformanceComponent implements OnInit, OnDestroy {
  service = inject(StorePerformanceService);
  private charts = inject(EChartsService);
  activeFilter = 'all';

  private distChartEl = viewChild<ElementRef>('distributionChart');
  private compChartEl = viewChild<ElementRef>('comparisonChart');

  constructor() {
    effect(() => {
      const el = this.distChartEl()?.nativeElement;
      const dist = this.service.distribution();
      if (el && dist) {
        this.charts.init('sp-distribution', el, {
          tooltip: this.charts.tooltip('item'),
          series: [{
            type: 'pie', radius: ['45%', '70%'],
            data: [
              { value: dist.excellent || 0, name: 'Excellent', itemStyle: { color: CHART_COLORS.excellent } },
              { value: dist.good || 0, name: 'Bon', itemStyle: { color: CHART_COLORS.good } },
              { value: dist.attention || 0, name: 'Attention', itemStyle: { color: CHART_COLORS.warning } },
              { value: dist.critical || 0, name: 'Critique', itemStyle: { color: CHART_COLORS.critical } }
            ],
            label: { show: true, formatter: '{b}: {c}' }
          }]
        });
      }
    });

    effect(() => {
      const el = this.compChartEl()?.nativeElement;
      const comp = this.service.comparison();
      if (el && comp) {
        const categories = ['Qualité', 'Stock', 'Fraîcheur', 'Réactivité'];
        this.charts.init('sp-comparison', el, {
          tooltip: this.charts.tooltip('axis'),
          legend: { data: ['Top 5', 'Bottom 5'] },
          yAxis: { type: 'category', data: categories, inverse: true },
          xAxis: { type: 'value', min: 50, max: 100 },
          grid: { left: '20%', right: '5%', top: '15%', bottom: '5%' },
          series: [
            { name: 'Top 5', type: 'bar', data: [comp.top5?.quality, comp.top5?.stock, comp.top5?.freshness, comp.top5?.reactivity], itemStyle: { color: CHART_COLORS.excellent, borderRadius: [0, 4, 4, 0] } },
            { name: 'Bottom 5', type: 'bar', data: [comp.bottom5?.quality, comp.bottom5?.stock, comp.bottom5?.freshness, comp.bottom5?.reactivity], itemStyle: { color: CHART_COLORS.critical, borderRadius: [0, 4, 4, 0] } }
          ]
        });
      }
    });
  }

  ngOnInit(): void {
    this.service.loadPerformance();
  }

  ngOnDestroy(): void {
    this.charts.destroy('sp-distribution');
    this.charts.destroy('sp-comparison');
  }

  setFilter(filter: string): void {
    this.activeFilter = filter;
  }

  get filteredRankings() {
    const all = this.service.rankings();
    if (this.activeFilter === 'top10') return all.slice(0, 10);
    if (this.activeFilter === 'critical') return all.filter(r => r.trend?.direction === 'down');
    return all;
  }

  /** Rank badge class: top1/top2/top3/normal */
  getRankClass(rank: number): string {
    if (rank === 1) return 'top1';
    if (rank === 2) return 'top2';
    if (rank === 3) return 'top3';
    return 'normal';
  }

  /** Metric color class (quality/stock/freshness): >=85 excellent, >=70 good, >=55 warning, else critical */
  getMetricClass(value: number | null | undefined): string {
    if (value == null) return '';
    if (value >= 85) return 'excellent';
    if (value >= 70) return 'good';
    if (value >= 55) return 'warning';
    return 'critical';
  }

  /** Spoilage is inverse: <=3 excellent, <=6 good, <=10 warning, else critical */
  getSpoilageClass(value: number | null | undefined): string {
    if (value == null) return '';
    if (value <= 3) return 'excellent';
    if (value <= 6) return 'good';
    if (value <= 10) return 'warning';
    return 'critical';
  }

  /** Trend delta text: ↑ +2.1% or ↓ -1.3% */
  getTrendDelta(direction: string | undefined, value: number | undefined): string {
    if (value == null) return '';
    const sign = direction === 'up' ? '+' : direction === 'down' ? '-' : '';
    return `${sign}${value}%`;
  }

  /** Spotlight badge class (top performers): gold/silver/bronze */
  getSpotlightBadgeClass(index: number): string {
    if (index === 0) return 'gold';
    if (index === 1) return 'silver';
    if (index === 2) return 'bronze';
    return 'gold';
  }

  /** Score color class for spotlight scores */
  getScoreColorClass(score: number | null | undefined): string {
    if (score == null) return '';
    if (score >= 85) return 'score-excellent';
    if (score >= 70) return 'score-good';
    if (score >= 55) return 'score-warning';
    return 'score-critical';
  }
}
