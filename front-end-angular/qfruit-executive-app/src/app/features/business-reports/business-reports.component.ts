import { Component, OnInit, inject, signal, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { AnalyticsService } from '../../core/services/analytics.service';
import { WorkflowBarComponent } from '../../shared/components/workflow-bar/workflow-bar.component';
import { BreadcrumbComponent, BreadcrumbItem } from '../../shared/components/breadcrumb/breadcrumb.component';
import { outcomeToDisplay, categoryToIcon } from '../../shared/utils/outcome-display';
import type { components } from '../../api/types';

type ImpactStory = components['schemas']['ImpactStory'];
type SavingsEstimate = components['schemas']['SavingsEstimate'];

@Component({
  selector: 'app-business-reports',
  standalone: true,
  imports: [CommonModule, RouterModule, WorkflowBarComponent, BreadcrumbComponent],
  templateUrl: './business-reports.component.html',
  styleUrls: ['./business-reports.component.scss']
})
export class BusinessReportsComponent implements OnInit {
  service = inject(AnalyticsService);
  activePeriod = signal<'week' | 'month' | 'quarter'>('month');
  generatingReport = signal(false);

  breadcrumbs: BreadcrumbItem[] = [
    { label: 'Tableau de Bord', link: '/executive-dashboard' },
    { label: 'Rapports d\'Affaires' }
  ];

  summaryCards = computed(() => {
    const kpis = this.service.reportKpis();
    if (!kpis) return [];
    const it = kpis.interventionsTriggered;
    const rt = kpis.avgResponseTime;
    const ca = kpis.costsAvoided;
    return [
      { label: 'Interventions Déclenchées',  value: String(it?.total ?? '--'),    detail: `dont ${it?.critical ?? 0} critiques, ${it?.preventive ?? 0} préventives`, color: 'green' },
      { label: 'Temps de Réponse Moyen',     value: `${rt?.value ?? '--'} min`,   detail: `${rt?.change ?? 0} min vs ${rt?.changePeriod ?? 'période préc.'}`, color: 'blue' },
      { label: 'Taux de Rétablissement',     value: `${kpis.recoveryRate ?? '--'}%`, detail: 'Métriques revenues au seuil acceptable après action', color: 'amber' },
      { label: 'Coûts Évités (estimation)',  value: `${Math.round((ca?.min ?? 0) / 1000)} – ${Math.round((ca?.max ?? 0) / 1000)}k`, detail: `${ca?.currency ?? 'MAD'} — basé sur détections caméra + benchmark retail`, color: 'teal' },
    ];
  });

  weeklyRows = computed(() =>
    this.service.weeklyMetrics().map((m, i, arr) => {
      const prev = arr[i - 1];
      const rtUp = prev ? m.responseTime! < prev.responseTime! : false;
      const qUp  = prev ? m.qualityAvg!  > prev.qualityAvg!   : false;
      const dUp  = prev ? m.densityAvg!  > prev.densityAvg!   : false;
      const intUp = prev ? m.interventions! < prev.interventions! : false;
      return {
        period:        m.week,
        interventions: prev ? `${m.interventions} <span class="table-trend ${intUp ? 'up' : 'down'}">${intUp ? '↓' : '↑'}</span>` : String(m.interventions),
        responseTime:  prev ? `${m.responseTime} min <span class="table-trend ${rtUp ? 'up' : 'down'}">${rtUp ? '↓' : '↑'}</span>` : `${m.responseTime} min`,
        quality:       prev ? `${m.qualityAvg}% <span class="table-trend ${qUp ? 'up' : 'down'}">↗</span>` : `${m.qualityAvg}%`,
        density:       `${m.densityAvg}%`,
        resolved:      String(m.alertsResolved),
        highlight:     i === this.service.weeklyMetrics().length - 1,
      };
    })
  );

  savingsItems = computed(() =>
    this.service.savings().map(s => ({
      label: s.category ?? '',
      value: s.min! >= 1000
        ? `${Math.round(s.min! / 1000)} 000 – ${Math.round(s.max! / 1000)} 000 ${s.currency ?? 'MAD'}`
        : `${s.min} – ${s.max} ${s.currency ?? 'MAD'}`,
      note: '',
    }))
  );

  // Utility helpers exposed to the template
  getStoryBadge(story: ImpactStory) { return outcomeToDisplay(story.outcome); }
  getStoryIcon(story: ImpactStory)  { return categoryToIcon(story.category); }

  getStoryMeta(story: ImpactStory) {
    return [
      { icon: 'calendar_today', text: story.dateRange ?? '' },
      { icon: 'store',          text: story.store ?? '' },
      { icon: 'inventory_2',    text: story.section ?? '' },
    ];
  }

  getAfterDotCls(story: ImpactStory): string {
    return story.outcome === 'active' || story.outcome === 'monitoring' ? 'red' : 'green';
  }

  ngOnInit(): void {
    this.service.loadBusinessReports();
  }

  generateReport(type: string): void {
    this.generatingReport.set(true);
    this.service.generateReport(type).subscribe({
      next: (res) => {
        this.generatingReport.set(false);
        if (res.downloadUrl) window.open(res.downloadUrl, '_blank');
      },
      error: () => this.generatingReport.set(false)
    });
  }
}
