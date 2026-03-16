/**
 * Sidebar Component
 * 
 * Responsive navigation sidebar with:
 * - Collapsible state (desktop: 260px ⇄ 70px)
 * - Overlay mode (mobile/tablet)
 * - Active route highlighting
 * - Marjane logo + FruitMaster branding
 */

import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { LayoutService } from '../../../core/services/layout.service';
import { environment } from '../../../../environments/environment';

@Component({
  selector: 'app-sidebar',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './sidebar.component.html',
  styleUrls: ['./sidebar.component.scss']
})
export class SidebarComponent {
  // Inject services
  layoutService = inject(LayoutService);
  router = inject(Router);

  // Navigation items - matching HTML template exactly
  navItems = [
    {
      section: 'overview',
      sectionTitle: 'Vue d\'ensemble',
      i18nKey: 'nav.overview',
      items: [
        { icon: 'dashboard', label: 'Tableau de Bord', route: '/dashboard', i18nKey: 'nav.dashboard' },
        { icon: 'public', label: 'Vue Régionale', route: '/regional', i18nKey: 'nav.regional' }
      ]
    },
    {
      section: 'operations',
      sectionTitle: 'Opérations',
      i18nKey: 'nav.operations',
      items: [
        { icon: 'store', label: 'Performance Magasins', route: '/stores', i18nKey: 'nav.stores' },
        { icon: 'inventory_2', label: 'Stock par Magasin', route: '/stock-breakdown', i18nKey: 'nav.stockBreakdown' },
        { icon: 'notifications_active', label: 'Alertes Critiques', route: '/alerts', i18nKey: 'nav.alerts' },
        { icon: 'assignment', label: 'Gestion des Alertes', route: '/alert-management', i18nKey: 'nav.alertManagement' },
        { icon: 'groups', label: 'Performance Managers', route: '/managers', i18nKey: 'nav.managers' }
      ]
    },
    {
      section: 'insights',
      sectionTitle: 'Analyses',
      i18nKey: 'nav.insights',
      items: [
        { icon: 'lab_profile', label: 'Qualité par Magasin', route: '/quality-breakdown', i18nKey: 'nav.qualityBreakdown' },
        { icon: 'assessment', label: 'Rapports d\'Affaires', route: '/reports', i18nKey: 'nav.reports' },
        { icon: 'trending_up', label: 'Tendances & Prévisions', route: '/trends', i18nKey: 'nav.trends' },
        { icon: 'verified', label: 'Bonnes Pratiques', route: '/best-practices', i18nKey: 'nav.bestPractices' }
      ]
    },
    {
      section: 'system',
      sectionTitle: 'Système',
      i18nKey: 'nav.system',
      items: [
        { icon: 'settings', label: 'Paramètres', route: '/settings', i18nKey: 'nav.settings' }
      ]
    },
    ...(environment.useMSW ? [{
      section: 'dev',
      sectionTitle: 'Dev Tools',
      i18nKey: 'nav.dev',
      items: [
        { icon: 'videocam', label: 'Simulateur IA', route: '/dev/simulate', i18nKey: 'nav.devSimulate' }
      ]
    }] : [])
  ];

  /**
   * Check if route is active
   */
  isActive(route: string): boolean {
    return this.router.url.startsWith(route);
  }

  /**
   * Handle navigation click (close mobile sidebar)
   */
  onNavClick(): void {
    if (this.layoutService.isMobile()) {
      this.layoutService.closeMobileSidebar();
    }
  }

  /**
   * Close sidebar on backdrop click
   */
  onBackdropClick(): void {
    this.layoutService.closeMobileSidebar();
  }
}
