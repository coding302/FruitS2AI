/**
 * Topbar Component
 * 
 * Responsive top navigation bar with:
 * - Hamburger menu for sidebar toggle
 * - Dynamic page title
 * - Adaptive AI search bar (600px → 300px → 100% width)
 * - Icon badges (notifications, mail, tasks)
 * - Language selector (FR/EN)
 * - Theme toggle (light/dark)
 * - User profile
 */

import { Component, inject, computed, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, NavigationEnd } from '@angular/router';
import { filter } from 'rxjs/operators';
import { LayoutService } from '../../../core/services/layout.service';
import { ThemeService } from '../../../core/services/theme.service';
import { I18nService, SupportedLanguage } from '../../../core/services/i18n.service';

@Component({
  selector: 'app-topbar',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './topbar.component.html',
  styleUrls: ['./topbar.component.scss']
})
export class TopbarComponent {
  // Inject services
  layoutService = inject(LayoutService);
  themeService = inject(ThemeService);
  router = inject(Router);
  i18n = inject(I18nService);

  // Reactive URL signal — updated on every NavigationEnd
  private currentUrl = signal(this.router.url);

  // Per-route metadata map
  private readonly routeMeta: Array<{
    prefix: string;
    title: string;
    subtitle: string;
    icon: string;
    iconColor?: string;
  }> = [
    { prefix: '/dashboard',       title: 'Tableau de Bord Exécutif',  subtitle: 'Aperçu en temps réel de vos opérations de qualité fruits à travers le Maroc', icon: 'dashboard' },
    { prefix: '/alerts',          title: 'Alertes Critiques',          subtitle: 'Actions immédiates requises',                                                  icon: 'priority_high', iconColor: 'var(--error-500)' },
    { prefix: '/quality-breakdown', title: 'Qualité par Magasin',      subtitle: 'Analyse comparative des défauts',                                              icon: 'bar_chart' },
    { prefix: '/quality',         title: 'Analyse Qualité',            subtitle: 'Diagnostic défauts & dégradation produits',                                   icon: 'troubleshoot' },
    { prefix: '/store',           title: 'Analyse Stock Magasin',       subtitle: 'Densité de rayon & historique de stock',                                      icon: 'store' },
    { prefix: '/regional',        title: 'Vue Régionale',               subtitle: 'Performance et tendances par région',                                          icon: 'map' },
    { prefix: '/stores',          title: 'Performance Magasins',        subtitle: 'Classement et comparatif des magasins',                                        icon: 'leaderboard' },
    { prefix: '/alert-management', title: 'Gestion des Alertes',        subtitle: 'Suivi, escalade et résolution',                                                icon: 'checklist' },
    { prefix: '/managers',        title: 'Performance Managers',        subtitle: 'Classement et responsabilité opérationnelle',                                  icon: 'people' },
    { prefix: '/stock-breakdown', title: 'Densité de Stock',            subtitle: 'Analyse par rayonnage et magasin',                                             icon: 'inventory_2' },
    { prefix: '/trends',          title: 'Tendances & Prévisions',      subtitle: 'Analyse prédictive et planification',                                          icon: 'trending_up' },
    { prefix: '/reports',         title: 'Rapports Business',           subtitle: 'Impact financier et ROI des interventions',                                    icon: 'summarize' },
    { prefix: '/best-practices',  title: 'Meilleures Pratiques',        subtitle: 'Pratiques validées et recommandations terrain',                                icon: 'verified' },
    { prefix: '/settings',        title: 'Paramètres',                  subtitle: 'Configuration et préférences',                                                 icon: 'settings' },
  ];

  private get pageMeta() {
    const url = this.currentUrl();
    return this.routeMeta.find(r => url.startsWith(r.prefix))
      ?? { title: 'QFruit Executive', subtitle: '', icon: 'home', iconColor: undefined };
  }

  pageTitle     = computed(() => this.pageMeta.title);
  pageSubtitle  = computed(() => this.pageMeta.subtitle);
  pageIcon      = computed(() => this.pageMeta.icon);
  pageIconColor = computed(() => this.pageMeta.iconColor ?? null);

  // Badge counts (mock data, replace with real service)
  notificationCount = 3;
  mailCount = 7;
  taskCount = 0;

  // Current language (bound to i18n service)
  get currentLanguage(): SupportedLanguage {
    return this.i18n.currentLanguage();
  }

  // Search state
  searchQuery = '';

  // Search placeholder (reactive)
  searchPlaceholder = computed(() => 
    this.i18n.translate('search.placeholder', 'Rechercher magasins, produits, alertes...')
  );

  constructor() {
    // Keep currentUrl signal in sync with router navigation
    this.router.events
      .pipe(filter(event => event instanceof NavigationEnd))
      .subscribe(() => this.currentUrl.set(this.router.url));
  }

  /**
   * Toggle sidebar
   */
  toggleSidebar(): void {
    this.layoutService.toggleSidebar();
  }

  /**
   * Toggle theme
   */
  toggleTheme(): void {
    this.themeService.toggleTheme();
  }

  /**
   * Switch language using i18n service
   */
  switchLanguage(lang: SupportedLanguage): void {
    this.i18n.switchLanguage(lang);
  }

  /**
   * Toggle language
   */
  toggleLanguage(): void {
    this.switchLanguage(this.currentLanguage === 'fr' ? 'en' : 'fr');
  }

  /**
   * Handle search submit
   */
  onSearchSubmit(): void {
    if (this.searchQuery.trim()) {
      console.log('Search query:', this.searchQuery);
      // TODO: Implement search functionality
    }
  }

  /**
   * Clear search
   */
  clearSearch(): void {
    this.searchQuery = '';
  }
}
