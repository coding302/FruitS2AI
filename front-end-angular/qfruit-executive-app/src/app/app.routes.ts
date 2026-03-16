/**
 * Application Routes
 * 
 * Lazy-loaded routes for performance optimization.
 * Each feature module is loaded only when accessed.
 */

import { Routes } from '@angular/router';

export const routes: Routes = [
  // Default route - redirect to dashboard
  {
    path: '',
    redirectTo: 'dashboard',
    pathMatch: 'full'
  },

  // Executive Dashboard - Main overview page
  {
    path: 'dashboard',
    loadComponent: () => import('./features/executive-dashboard/executive-dashboard.component')
      .then(m => m.ExecutiveDashboardComponent),
    title: 'Executive Dashboard - QFruit'
  },

  // Critical Issues - Alert management
  {
    path: 'alerts',
    loadComponent: () => import('./features/critical-issues/critical-issues.component')
      .then(m => m.CriticalIssuesComponent),
    title: 'Critical Issues - QFruit'
  },

  // Store Drill-Down - Stock analysis for specific store
  {
    path: 'store/:storeId',
    loadComponent: () => import('./features/store-drill-down/store-drill-down.component')
      .then(m => m.StoreDrillDownComponent),
    title: 'Store Analysis - QFruit'
  },

  // Quality Drill-Down - Quality metrics for specific store
  {
    path: 'quality/:storeId',
    loadComponent: () => import('./features/quality-drill-down/quality-drill-down.component')
      .then(m => m.QualityDrillDownComponent),
    title: 'Quality Analysis - QFruit'
  },

  // Regional Overview
  {
    path: 'regional',
    loadComponent: () => import('./features/regional-overview/regional-overview.component')
      .then(m => m.RegionalOverviewComponent),
    title: 'Regional Overview - QFruit'
  },

  // Store Performance
  {
    path: 'stores',
    loadComponent: () => import('./features/store-performance/store-performance.component')
      .then(m => m.StorePerformanceComponent),
    title: 'Store Performance - QFruit'
  },

  // Alert Management (full)
  {
    path: 'alert-management',
    loadComponent: () => import('./features/alert-management/alert-management.component')
      .then(m => m.AlertManagementComponent),
    title: 'Alert Management - QFruit'
  },

  // Manager Performance
  {
    path: 'managers',
    loadComponent: () => import('./features/manager-performance/manager-performance.component')
      .then(m => m.ManagerPerformanceComponent),
    title: 'Manager Performance - QFruit'
  },

  // Quality Breakdown
  {
    path: 'quality-breakdown',
    loadComponent: () => import('./features/quality-breakdown/quality-breakdown.component')
      .then(m => m.QualityBreakdownComponent),
    title: 'Quality Breakdown - QFruit'
  },

  // Stock Breakdown
  {
    path: 'stock-breakdown',
    loadComponent: () => import('./features/stock-breakdown/stock-breakdown.component')
      .then(m => m.StockBreakdownComponent),
    title: 'Stock Breakdown - QFruit'
  },

  // Trends & Forecast
  {
    path: 'trends',
    loadComponent: () => import('./features/trends-forecast/trends-forecast.component')
      .then(m => m.TrendsForecastComponent),
    title: 'Trends & Forecast - QFruit'
  },

  // Business Reports
  {
    path: 'reports',
    loadComponent: () => import('./features/business-reports/business-reports.component')
      .then(m => m.BusinessReportsComponent),
    title: 'Business Reports - QFruit'
  },

  // Best Practices
  {
    path: 'best-practices',
    loadComponent: () => import('./features/best-practices/best-practices.component')
      .then(m => m.BestPracticesComponent),
    title: 'Best Practices - QFruit'
  },

  // Settings (placeholder)
  {
    path: 'settings',
    loadComponent: () => import('./features/settings/settings.component')
      .then(m => m.SettingsComponent),
    title: 'Settings - QFruit'
  },

  // Dev Simulate — dev-only illustration screen (MSW mode)
  {
    path: 'dev/simulate',
    loadComponent: () => import('./features/dev-simulate/dev-simulate.component')
      .then(m => m.DevSimulateComponent),
    title: 'Simulateur IA - DEV'
  },

  // 404 fallback - redirect to dashboard
  {
    path: '**',
    redirectTo: 'dashboard'
  }
];

