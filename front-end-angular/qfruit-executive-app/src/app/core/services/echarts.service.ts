/**
 * ECharts Service
 *
 * Shared utility for initializing, theming, resizing, and destroying
 * ECharts instances across all feature components.
 */

import { Injectable, inject, NgZone } from '@angular/core';
import { ThemeService } from './theme.service';
import type { EChartsOption, ECharts } from 'echarts';

/** Palette aligned with _variables.scss status colours */
export const CHART_COLORS = {
  excellent: '#10B981',
  good: '#3B82F6',
  warning: '#F59E0B',
  critical: '#EF4444',
  primary: '#6366F1',
  secondary: '#8B5CF6',
  slate: '#64748B',
  fresh: '#10B981',
  fair: '#F59E0B',
  poor: '#EF4444',
};

@Injectable({ providedIn: 'root' })
export class EChartsService {
  private zone = inject(NgZone);
  private theme = inject(ThemeService);
  private instances = new Map<string, { chart: ECharts; observer: ResizeObserver }>();

  /**
   * Create an ECharts instance on the given DOM element.
   *
   * @param id   A unique key used to track this instance for cleanup
   * @param el   The host HTMLElement (must have explicit width/height)
   * @param opts Initial chart options
   * @returns    The echarts instance
   */
  async init(id: string, el: HTMLElement, opts: EChartsOption): Promise<ECharts> {
    // Destroy previous instance on same id (safe for re-init on theme change)
    this.destroy(id);

    const echarts = await import('echarts');
    const isDark = this.theme.theme() === 'dark';

    // Run outside Angular zone so resize observers don't trigger CD
    return this.zone.runOutsideAngular(() => {
      const chart = echarts.init(el, isDark ? 'dark' : undefined);
      chart.setOption(opts);

      const observer = new ResizeObserver(() => chart.resize());
      observer.observe(el);

      this.instances.set(id, { chart, observer });
      return chart;
    });
  }

  /** Update options on an existing instance */
  setOption(id: string, opts: EChartsOption, notMerge = false): void {
    const entry = this.instances.get(id);
    if (entry) {
      entry.chart.setOption(opts, notMerge);
    }
  }

  /** Get an existing instance by id */
  get(id: string): ECharts | undefined {
    return this.instances.get(id)?.chart;
  }

  /** Destroy one instance and disconnect its ResizeObserver */
  destroy(id: string): void {
    const entry = this.instances.get(id);
    if (entry) {
      entry.observer.disconnect();
      entry.chart.dispose();
      this.instances.delete(id);
    }
  }

  /** Destroy all tracked instances (call in root-level cleanup if needed) */
  destroyAll(): void {
    this.instances.forEach((_, id) => this.destroy(id));
  }

  /** Whether the active theme is dark */
  isDark(): boolean {
    return this.theme.theme() === 'dark';
  }

  /** Standard tooltip config */
  tooltip(trigger: 'axis' | 'item' = 'axis'): EChartsOption['tooltip'] {
    return {
      trigger,
      backgroundColor: this.isDark() ? '#1e293b' : '#ffffff',
      borderColor: this.isDark() ? '#334155' : '#e2e8f0',
      textStyle: { color: this.isDark() ? '#e2e8f0' : '#1e293b' },
    };
  }
}
