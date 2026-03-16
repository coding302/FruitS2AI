import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { AnalyticsService } from '../../core/services/analytics.service';
import { WorkflowBarComponent } from '../../shared/components/workflow-bar/workflow-bar.component';
import { BreadcrumbComponent, BreadcrumbItem } from '../../shared/components/breadcrumb/breadcrumb.component';

@Component({
  selector: 'app-quality-breakdown',
  standalone: true,
  imports: [CommonModule, RouterModule, WorkflowBarComponent, BreadcrumbComponent],
  templateUrl: './quality-breakdown.component.html',
  styleUrls: ['./quality-breakdown.component.scss']
})
export class QualityBreakdownComponent implements OnInit {
  service = inject(AnalyticsService);

  breadcrumbs: BreadcrumbItem[] = [
    { label: 'Tableau de Bord', link: '/executive-dashboard' },
    { label: 'Qualité par Magasin' }
  ];

  ngOnInit(): void {
    this.service.loadQualityBreakdown();
  }

  /** Row-level status class for border-left color */
  getRowStatusClass(status: string): string {
    return status || '';
  }

  /** Status badge label (French) */
  getStatusLabel(status: string): string {
    const labels: Record<string, string> = {
      critical: 'Critique',
      warning: 'Attention',
      good: 'Bon',
      excellent: 'Excellent'
    };
    return labels[status] || status;
  }

  /** Number of stores needing attention (total - aboveThreshold) */
  getStoresNeedingAttention(): number {
    const kpis = this.service.qualityKpis();
    if (!kpis?.storesAboveThreshold) return 0;
    return (kpis.storesAboveThreshold.total || 0) - (kpis.storesAboveThreshold.count || 0);
  }

  /** Insight icon color based on type */
  getInsightIconColor(type: string): string {
    switch (type) {
      case 'risk': return 'var(--error-500, #DC2626)';
      case 'success': return 'var(--success-500, #10B981)';
      case 'info': return 'var(--primary-500, #3B82F6)';
      default: return 'var(--text-secondary)';
    }
  }
}
