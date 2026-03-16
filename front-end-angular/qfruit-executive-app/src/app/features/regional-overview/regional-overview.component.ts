import { Component, OnInit, OnDestroy, inject, viewChild, ElementRef, effect } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { RegionalService } from '../../core/services/regional.service';
import { EChartsService, CHART_COLORS } from '../../core/services/echarts.service';
import { WorkflowBarComponent } from '../../shared/components/workflow-bar/workflow-bar.component';

@Component({
  selector: 'app-regional-overview',
  standalone: true,
  imports: [CommonModule, RouterModule, WorkflowBarComponent],
  templateUrl: './regional-overview.component.html',
  styleUrls: ['./regional-overview.component.scss']
})
export class RegionalOverviewComponent implements OnInit, OnDestroy {
  service = inject(RegionalService);
  private charts = inject(EChartsService);

  private radarEl = viewChild<ElementRef>('radarChart');
  private trendEl = viewChild<ElementRef>('trendChart');

  private regionEmojis: Record<string, string> = {
    'Grand Casablanca-Settat': '🏙️',
    'Rabat-Salé-Kénitra': '🏛️',
    'Tanger-Tétouan-Al Hoceïma': '🌊',
    'Marrakech-Safi': '🏜️',
    'Fès-Meknès': '🌿',
    'Souss-Massa': '☀️'
  };

  getTotalStores(): number {
    return this.service.regions().reduce((sum, r) => sum + (r.storeCount || 0), 0);
  }

  getKpiTrendText(value: number | undefined | null): string {
    if (value == null) return '';
    return (value > 0 ? '+' : '') + value + '%';
  }

  getRegionEmoji(name: string | undefined): string {
    if (!name) return '';
    for (const [key, emoji] of Object.entries(this.regionEmojis)) {
      if (name.includes(key) || key.includes(name)) return emoji;
    }
    return '📍';
  }

  getStatusLabel(status: string | undefined): string {
    switch (status) {
      case 'excellent': return 'Excellent';
      case 'good': return 'Bon';
      case 'attention': return 'Attention';
      case 'critical': return 'Critique';
      default: return status || '';
    }
  }

  getRankClass(rank: number): string {
    switch (rank) {
      case 1: return 'gold';
      case 2: return 'silver';
      case 3: return 'bronze';
      default: return 'default';
    }
  }

  getScoreClass(score: number | undefined): string {
    if (!score) return '';
    if (score >= 88) return 'excellent';
    if (score >= 82) return 'good';
    return 'attention';
  }

  getAlertIcon(severity: string | undefined): string {
    switch (severity) {
      case 'critical': return 'error';
      case 'warning': return 'warning';
      default: return 'info';
    }
  }

  constructor() {
    // Radar chart — one series per region
    effect(() => {
      const el = this.radarEl()?.nativeElement;
      const regions = this.service.regions();
      if (el && regions.length) {
        const indicators = [
          { name: 'Qualité', max: 100 }, { name: 'Stock', max: 100 },
          { name: 'Réactivité', max: 100 }, { name: 'Tendance', max: 100 },
          { name: 'Fraîcheur', max: 100 }
        ];
        const palette = [CHART_COLORS.excellent, CHART_COLORS.warning, CHART_COLORS.good, CHART_COLORS.secondary, CHART_COLORS.primary, CHART_COLORS.slate];
        this.charts.init('reg-radar', el, {
          tooltip: this.charts.tooltip('item'),
          legend: { data: regions.map(r => r.name || ''), bottom: 0, type: 'scroll' },
          radar: { indicator: indicators, radius: '60%' },
          series: [{
            type: 'radar',
            data: regions.map((r, i) => ({
              name: r.name || '',
              value: [r.radarMetrics?.quality, r.radarMetrics?.stock, r.radarMetrics?.reactivity, r.radarMetrics?.trend, r.radarMetrics?.freshness],
              lineStyle: { color: palette[i % palette.length] },
              itemStyle: { color: palette[i % palette.length] }
            }))
          }]
        });
      }
    });

    // Quality trend line chart
    effect(() => {
      const el = this.trendEl()?.nativeElement;
      const trends = this.service.qualityTrends();
      if (el && trends.length) {
        const months = trends[0]?.data?.map(d => d.month?.slice(5) || '') || [];
        this.charts.init('reg-trend', el, {
          tooltip: this.charts.tooltip('axis'),
          legend: { data: trends.map(t => t.regionName || ''), bottom: 0, type: 'scroll' },
          xAxis: { type: 'category', data: months },
          yAxis: { type: 'value', min: 70, max: 95 },
          series: trends.map(t => ({
            name: t.regionName || '', type: 'line' as const, smooth: true,
            data: t.data?.map(d => d.qualityScore) || [],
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
    this.charts.destroy('reg-radar');
    this.charts.destroy('reg-trend');
  }
}
