import { Component, OnInit, OnDestroy, inject, viewChild, ElementRef, effect, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { AnalyticsService } from '../../core/services/analytics.service';
import { EChartsService, CHART_COLORS } from '../../core/services/echarts.service';
import { WorkflowBarComponent } from '../../shared/components/workflow-bar/workflow-bar.component';
import { BreadcrumbComponent, BreadcrumbItem } from '../../shared/components/breadcrumb/breadcrumb.component';
import type { components } from '../../api/types';

type ComparisonStore = components['schemas']['ComparisonStore'];
type ForecastItem    = components['schemas']['ForecastItem'];

@Component({
  selector: 'app-trends-forecast',
  standalone: true,
  imports: [CommonModule, RouterModule, WorkflowBarComponent, BreadcrumbComponent],
  templateUrl: './trends-forecast.component.html',
  styleUrls: ['./trends-forecast.component.scss']
})
export class TrendsForecastComponent implements OnInit, OnDestroy {
  service = inject(AnalyticsService);
  private charts = inject(EChartsService);

  private trendEl = viewChild<ElementRef>('qualityTrendChart');
  private hourlyEl = viewChild<ElementRef>('hourlyDemandChart');
  private stockEl = viewChild<ElementRef>('stockDensityChart');
  private crossStoreEl = viewChild<ElementRef>('crossStoreChart');

  breadcrumbs: BreadcrumbItem[] = [
    { label: 'Tableau de Bord', link: '/executive-dashboard' },
    { label: 'Tendances & Prévisions' }
  ];

  comparisonStores = computed(() => this.service.trendsData()?.comparisonStores ?? []);
  forecastItems    = computed(() => this.service.trendsData()?.forecastItems    ?? []);

  /** Chart-only series data — visual comparison (will come from API in Phase 2) */
  private readonly crossStoreData = [
    { name: 'Agadir Founty',       data: [6.2, 4.8, 3.1, 2.1], color: '#10B981' },
    { name: 'Rabat Centre Ville',  data: [5.4, 4.1, 3.5, 3.2], color: '#3B82F6' },
    { name: 'Casa Blanca Plage',   data: [4.2, 7.8, 4.5, 3.9], color: '#F59E0B' },
    { name: 'F\u00e8s Ville Nouvelle', data: [3.8, 3.9, 3.7, 3.8], color: '#94A3B8' },
    { name: 'Marrakech Gu\u00e9liz',   data: [4.0, 3.6, 3.4, 3.2], color: '#8B5CF6' }
  ];

  constructor() {
    // Chart 1: Quality trend — actual data, AI "no-action" counterfactual (red dashed),
    // and post-intervention projection (green dashed, post-action state only).
    // All three series come directly from the API — no client-side forecast computation.
    effect(() => {
      const el = this.trendEl()?.nativeElement;
      const data = this.service.trendsData();
      if (el && data) {
        const trend        = data.qualityTrend       || [];
        const noAction     = (data as any).noActionForecast         as { date?: string; qualityScore?: number }[] | null || null;
        const postAction   = (data as any).postInterventionForecast as { date?: string; qualityScore?: number }[] | null || null;
        const crisisDate   = (data as any).crisisDate as string | null || null;
        const interventions = data.interventions || [];

        // Build unified sorted x-axis (deduplication via Set)
        const dateSet = new Set<string>([
          ...trend.map(p => p.date || ''),
          ...(noAction  || []).map(p => p.date || ''),
          ...(postAction || []).map(p => p.date || ''),
        ]);
        const allDates = Array.from(dateSet).filter(Boolean).sort();
        const xLabels  = allDates.map(d => d.slice(5));
        const dIdx     = new Map(allDates.map((d, i) => [d, i]));

        // Map date → score for lookup
        const trendMap    = new Map(trend.map(p => [p.date || '', p.qualityScore ?? null]));
        const noActionMap = new Map((noAction || []).map(p => [p.date || '', p.qualityScore ?? null]));
        const postMap     = new Map((postAction || []).map(p => [p.date || '', p.qualityScore ?? null]));

        // Actual series (solid blue) — real observed data only
        const actualSeries: (number | null)[] = allDates.map(d => trendMap.get(d) ?? null);

        // No-action series (red dashed) — AI counterfactual starting from crisisDate
        // Bridge: repeat actual value at crisisDate so the line diverges visually from the actual line
        const noActionSeries: (number | null)[] = allDates.map(d => {
          if (noActionMap.has(d)) return noActionMap.get(d)!;
          if (crisisDate && d === crisisDate && trendMap.has(d)) return trendMap.get(d)!;
          return null;
        });

        // Post-intervention series (green dashed) — AI recovery projection beyond last actual point
        const lastActual = trend.length > 0 ? trend[trend.length - 1] : null;
        const postSeries: (number | null)[] = postAction
          ? allDates.map(d => {
              if (postMap.has(d)) return postMap.get(d)!;
              // Bridge: connect green to the last actual point
              if (lastActual && d === lastActual.date) return lastActual.qualityScore ?? null;
              return null;
            })
          : allDates.map(() => null);

        // Intervention markPoints
        const markPoints: any[] = interventions.map(iv => {
          const xIdx = dIdx.get(iv.date || '') ?? 0;
          const yVal = trendMap.get(iv.date || '') ?? noActionMap.get(iv.date || '') ?? 0;
          const isIncident   = iv.type === 'incident';
          const isResolution = iv.type === 'resolution';
          // ECharts has no built-in 'star' — use a custom SVG 5-pointed star path
          const starPath   = 'path://M50,5 L61.8,38.2 L97.6,38.2 L68.8,58.8 L80.6,92 L50,71.4 L19.4,92 L31.2,58.8 L2.4,38.2 L38.2,38.2 Z';
          const symbol     = isIncident ? 'triangle' : isResolution ? starPath : 'diamond';
          const symbolSize = isResolution ? 18 : 14;
          const color      = isIncident ? CHART_COLORS.critical : isResolution ? '#10B981' : '#F59E0B';
          return {
            coord: [xIdx, yVal] as [number, number],
            name: iv.label || '',
            symbol, symbolSize,
            itemStyle: { color },
          };
        });

        // Build intervention lookup by date index (used by tooltip formatter)
        const ivByIdx = new Map<number, typeof interventions[0][]>();
        interventions.forEach(iv => {
          const idx = dIdx.get(iv.date || '');
          if (idx !== undefined) {
            if (!ivByIdx.has(idx)) ivByIdx.set(idx, []);
            ivByIdx.get(idx)!.push(iv);
          }
        });

        // Custom tooltip: show series values + any intervention/pin at that date
        const tooltipFormatter = (params: any) => {
          const arr: any[] = Array.isArray(params) ? params : [params];
          if (!arr.length) return '';
          const idx = arr[0].dataIndex as number;
          const label = xLabels[idx];
          let html = `<div style="font-weight:600;margin-bottom:5px;font-size:12px">${label}</div>`;
          arr.forEach(p => {
            if (p.value == null || p.value === '-') return;
            html += `<div style="display:flex;align-items:center;gap:6px;margin:2px 0;font-size:12px">`
              + `<span style="display:inline-block;width:12px;height:2px;background:${p.color}"></span>`
              + `<span>${p.seriesName}: <b>${p.value}%</b></span></div>`;
          });
          const ivsHere = ivByIdx.get(idx) || [];
          ivsHere.forEach(iv => {
            const isPos = iv.impact && iv.impact > 0;
            const sign  = isPos ? '+' : '';
            html += `<div style="margin-top:6px;padding-top:5px;border-top:1px solid #e5e7eb;font-size:11px">`
              + `<div style="font-weight:600;color:#374151">${isPos ? '🔧' : '⚠️'} ${iv.label}</div>`
              + `<div style="color:${isPos ? '#F59E0B' : '#EF4444'};margin-top:2px">Impact : ${sign}${iv.impact}% qualité</div>`
              + (iv.type ? `<div style="color:#9CA3AF">${iv.type}</div>` : '')
              + `</div>`;
          });
          // Pin label at last actual
          if (lastActual && idx === (dIdx.get(lastActual.date || '') ?? -1)) {
            html += `<div style="margin-top:6px;padding-top:5px;border-top:1px solid #e5e7eb;font-size:11px;color:#3B82F6;font-weight:600">📍 Aujourd'hui : ${lastActual.qualityScore}%</div>`;
          }
          return `<div style="min-width:190px">${html}</div>`;
        };

        // Pin at last actual data point — shows current global quality (single source of truth with exec dashboard)
        if (lastActual) {
          const lastIdx   = dIdx.get(lastActual.date || '') ?? 0;
          const lastScore = lastActual.qualityScore ?? 0;
          markPoints.push({
            coord: [lastIdx, lastScore] as [number, number],
            name: `Aujourd'hui : ${lastScore}%`,
            symbol: 'pin',
            symbolSize: 22,
            itemStyle: { color: '#3B82F6' },
          });
        }

        this.charts.init('tf-quality', el, {
          tooltip: { trigger: 'axis', formatter: tooltipFormatter },
          grid: { left: 50, right: 30, top: 40, bottom: 40 },
          xAxis: {
            type: 'category', data: xLabels, boundaryGap: false,
            axisLabel: { fontSize: 10, interval: 3 },
          },
          yAxis: {
            type: 'value', min: 74, max: 95,
            axisLabel: { fontSize: 10, formatter: '{value}%' },
            splitLine: { lineStyle: { type: 'dashed' } },
          },
          series: [
            {
              name: 'Qualité réseau',
              type: 'line', smooth: true, data: actualSeries, connectNulls: false,
              lineStyle: { color: '#3B82F6', width: 2.5 },
              itemStyle: { color: '#3B82F6' },
              symbol: 'circle', symbolSize: 4,
              areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [
                { offset: 0, color: 'rgba(59,130,246,0.15)' },
                { offset: 1, color: 'rgba(59,130,246,0)' },
              ]}},
              markLine: { silent: true, symbol: 'none', data: [{ yAxis: data.thresholds?.quality?.good ?? 85, lineStyle: { color: CHART_COLORS.excellent, type: 'dashed', width: 1.5 }, label: { formatter: 'Seuil 85%', color: CHART_COLORS.excellent, fontSize: 10, position: 'end' } }] },
              markPoint: { data: markPoints, label: { show: false } },
            },
            {
              name: 'Sans intervention (IA)',
              type: 'line', smooth: true, data: noActionSeries, connectNulls: false,
              lineStyle: { color: '#EF4444', width: 2, type: 'dashed' },
              itemStyle: { color: '#EF4444' }, symbol: 'none',
              areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [
                { offset: 0, color: 'rgba(239,68,68,0.08)' },
                { offset: 1, color: 'rgba(239,68,68,0)' },
              ]}},
            },
            {
              name: 'Avec intervention (IA)',
              type: 'line', smooth: true, data: postSeries, connectNulls: false,
              lineStyle: { color: '#10B981', width: 2, type: 'dashed' },
              itemStyle: { color: '#10B981' }, symbol: 'none',
              areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [
                { offset: 0, color: 'rgba(16,185,129,0.08)' },
                { offset: 1, color: 'rgba(16,185,129,0)' },
              ]}},
            },
          ],
        });
      }
    });

    // Chart 2: Hourly demand pattern (before/after delivery reschedule)
    effect(() => {
      const el = this.hourlyEl()?.nativeElement;
      const data = this.service.trendsData();
      if (el && data?.hourlyDemand?.length) {
        const hd = data.hourlyDemand;
        const hours = hd.map(p => p.hour || '');
        const before = hd.map(p => p.before);
        const after = hd.map(p => p.after);
        this.charts.init('tf-hourly', el, {
          tooltip: this.charts.tooltip('axis'),
          legend: {
            bottom: 0,
            data: ['Avant (livraison 08h)', 'Apr\u00e8s (livraison 11h)']
          },
          grid: { left: 45, right: 15, top: 20, bottom: 40 },
          xAxis: { type: 'category', data: hours, boundaryGap: false, axisLabel: { fontSize: 10 } },
          yAxis: { type: 'value', min: 55, max: 100, axisLabel: { fontSize: 10, formatter: '{value}%' }, splitLine: { lineStyle: { type: 'dashed' } } },
          series: [
            {
              name: 'Avant (livraison 08h)',
              type: 'line', data: before, smooth: true,
              lineStyle: { color: '#94A3B8', width: 2, type: 'dashed' },
              itemStyle: { color: '#94A3B8' },
              areaStyle: { color: 'rgba(148,163,184,0.06)' }
            },
            {
              name: 'Apr\u00e8s (livraison 11h)',
              type: 'line', data: after, smooth: true,
              lineStyle: { color: CHART_COLORS.excellent, width: 2.5 },
              itemStyle: { color: CHART_COLORS.excellent },
              areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: 'rgba(16,185,129,0.12)' }, { offset: 1, color: 'rgba(16,185,129,0)' }] } }
            }
          ]
        });
      }
    });

    // Chart 3: Stock density Rabat before/after
    effect(() => {
      const el = this.stockEl()?.nativeElement;
      const data = this.service.trendsData();
      if (el && data?.stockComparison) {
        const sc = data.stockComparison;
        const weeks = sc.weeks || [];
        const midpoint = Math.floor(weeks.length / 2);
        // Split before/after with nulls
        const densityBefore = (sc.densityBefore || []).map((v, i) => i < midpoint ? v : null);
        const densityAfter = (sc.densityAfter || []).map((v, i) => i >= midpoint ? v : null);
        this.charts.init('tf-stock', el, {
          tooltip: this.charts.tooltip('axis'),
          legend: {
            bottom: 0,
            data: ['Avant changement', 'Apr\u00e8s changement', 'Trajectoire projet\u00e9e (sans action)']
          },
          grid: { left: 45, right: 15, top: 20, bottom: 45 },
          xAxis: { type: 'category', data: weeks, axisLabel: { fontSize: 10 } },
          yAxis: { type: 'value', min: 50, max: 100, axisLabel: { fontSize: 10, formatter: '{value}%' }, splitLine: { lineStyle: { type: 'dashed' } } },
          series: [
            {
              name: 'Avant changement',
              type: 'line', data: densityBefore, connectNulls: false,
              lineStyle: { color: CHART_COLORS.critical, width: 2 },
              itemStyle: { color: CHART_COLORS.critical }
            },
            {
              name: 'Apr\u00e8s changement',
              type: 'line', data: densityAfter, connectNulls: false,
              lineStyle: { color: CHART_COLORS.excellent, width: 2.5 },
              itemStyle: { color: CHART_COLORS.excellent },
              areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: 'rgba(16,185,129,0.12)' }, { offset: 1, color: 'rgba(16,185,129,0)' }] } },
              markPoint: {
                symbol: 'arrow', symbolSize: 16, symbolRotate: -90,
                data: [{ coord: [midpoint, densityAfter[midpoint] ?? 78], itemStyle: { color: CHART_COLORS.excellent }, name: 'Changement planning' }],
                label: { show: true, formatter: 'Changement\nplanning', fontSize: 9, color: CHART_COLORS.excellent, position: 'right' }
              }
            },
            {
              name: 'Trajectoire projet\u00e9e (sans action)',
              type: 'line', data: sc.projectedDecline || [],
              lineStyle: { color: '#94A3B8', width: 1.5, type: 'dotted' },
              itemStyle: { color: '#94A3B8', opacity: 0.5 },
              symbol: 'none'
            }
          ]
        });
      }
    });

    // Chart 4: Cross-store spoilage comparison
    effect(() => {
      const el = this.crossStoreEl()?.nativeElement;
      const data = this.service.trendsData();
      if (el && data) {
        const wks = ['Sem. 5', 'Sem. 6', 'Sem. 7', 'Sem. 8'];
        this.charts.init('tf-cross', el, {
          tooltip: this.charts.tooltip('axis'),
          legend: {
            bottom: 0,
            data: this.crossStoreData.map(s => s.name)
          },
          grid: { left: 50, right: 30, top: 20, bottom: 45 },
          xAxis: { type: 'category', data: wks, axisLabel: { fontSize: 11 } },
          yAxis: { type: 'value', min: 0, max: 10, axisLabel: { fontSize: 10, formatter: '{value}%' }, splitLine: { lineStyle: { type: 'dashed' } } },
          series: this.crossStoreData.map(s => ({
            name: s.name, type: 'line' as const, data: s.data, smooth: true,
            lineStyle: { color: s.color, width: 2 },
            itemStyle: { color: s.color },
            symbol: 'circle', symbolSize: 6
          }))
        });
      }
    });
  }

  getTrendClass(delta: number): string {
    if (delta > 1) return 'up';
    if (delta < 0) return 'down';
    return 'flat';
  }

  ngOnInit(): void {
    this.service.loadTrendsForecast();
  }

  ngOnDestroy(): void {
    this.charts.destroy('tf-quality');
    this.charts.destroy('tf-hourly');
    this.charts.destroy('tf-stock');
    this.charts.destroy('tf-cross');
  }
}
