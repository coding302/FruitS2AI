import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { StorePerformanceService } from '../../core/services/store-performance.service';
import { WorkflowBarComponent } from '../../shared/components/workflow-bar/workflow-bar.component';
import { BreadcrumbComponent, BreadcrumbItem } from '../../shared/components/breadcrumb/breadcrumb.component';

@Component({
  selector: 'app-stock-breakdown',
  standalone: true,
  imports: [CommonModule, RouterModule, WorkflowBarComponent, BreadcrumbComponent],
  templateUrl: './stock-breakdown.component.html',
  styleUrls: ['./stock-breakdown.component.scss']
})
export class StockBreakdownComponent implements OnInit {
  service = inject(StorePerformanceService);

  breadcrumbs: BreadcrumbItem[] = [
    { label: 'Tableau de Bord', link: '/executive-dashboard' },
    { label: 'Stock par Magasin' }
  ];

  ngOnInit(): void {
    this.service.loadStockBreakdown();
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

  /** Color class for empty shelves count */
  getEmptyShelvesClass(count: number | undefined): string {
    if (!count || count === 0) return '';
    if (count >= 3) return 'critical';
    if (count >= 1) return 'warning';
    return '';
  }

  /** Percentage of empty shelves */
  getEmptyPercentage(): string {
    const kpis = this.service.stockKpis();
    if (!kpis?.emptyShelves?.count || !kpis.emptyShelves.totalSections) return '0';
    return ((kpis.emptyShelves.count / kpis.emptyShelves.totalSections) * 100).toFixed(1);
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
