/**
 * Critical Issues Page
 * 
 * Alert management interface for executive action.
 * Shows: Critical alert cards with severity, financial impact, and actions.
 * 
 * Data: Uses AlertsService for alert list and action execution.
 */

import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { AlertsService } from '../../core/services/alerts.service';
import { NotificationService } from '../../core/services/notification.service';
import { WorkflowBarComponent } from '../../shared/components/workflow-bar/workflow-bar.component';
import { BreadcrumbComponent } from '../../shared/components/breadcrumb/breadcrumb.component';

@Component({
  selector: 'app-critical-issues',
  standalone: true,
  imports: [CommonModule, RouterModule, WorkflowBarComponent, BreadcrumbComponent],
  templateUrl: './critical-issues.component.html',
  styleUrls: ['./critical-issues.component.scss']
})
export class CriticalIssuesComponent implements OnInit {
  service = inject(AlertsService);
  private notify = inject(NotificationService);

  ngOnInit() {
    this.service.loadCriticalAlerts();
  }

  onAction(alertId: string, action: string): void {
    const alert = this.service.getAlertById(alertId);
    const storeName = alert?.storeName ?? alertId;
    this.notify.success(`✅ Manager de ${storeName} contacté — action "${action}" enregistrée`);
  }
}
