/**
 * Stateful MSW handlers — override auto-generated handlers for demo state changes.
 *
 * These handlers are listed BEFORE the base handlers in browser.ts.
 * MSW uses first-match, so stateful versions take priority.
 *
 * Overridden endpoints:
 *   GET  /api/bff/executive-dashboard
 *   GET  /api/bff/critical-issues
 *   GET  /api/bff/quality-drill-down/:storeId
 *   GET  /api/bff/trends-forecast
 *   GET  /api/bff/business-reports
 *   GET  /api/bff/best-practices
 *   GET  /api/bff/alert-management
 *   POST /api/bff/alerts/:alertId/actions     (notification only, NO state change)
 *   POST /api/bff/quality-actions/resolve      (triggers state change)
 *
 * All other endpoints fall through to the auto-generated handlers.
 *
 * NOT auto-generated — safe from generate:api overwrites.
 */

import { http, HttpResponse, delay } from 'msw';
import {
  getExecutiveDashboard,
  getCriticalIssues,
  getQualityDrillDown,
  getTrendsForecast,
  getBusinessReports,
  getBestPractices,
  getAlertManagement,
  getAlertActionResponse,
  getQualityActionResponse,
  triggerQualityAction,
  resolveQualityAlert,
} from './mock-state';

const LATENCY = 200;

export const statefulHandlers = [
  // ── Executive Dashboard ────────────────────────────────────────────────
  http.get('/api/bff/executive-dashboard', async () => {
    await delay(LATENCY);
    return HttpResponse.json(getExecutiveDashboard());
  }),

  // ── Critical Issues ────────────────────────────────────────────────────
  http.get('/api/bff/critical-issues', async () => {
    await delay(LATENCY);
    return HttpResponse.json(getCriticalIssues());
  }),

  // ── Quality Drill-Down ─────────────────────────────────────────────────
  http.get('/api/bff/quality-drill-down/:storeId', async ({ params }) => {
    await delay(LATENCY);
    return HttpResponse.json(getQualityDrillDown(params['storeId'] as string));
  }),

  // ── Trends & Forecast ─────────────────────────────────────────────────
  http.get('/api/bff/trends-forecast', async () => {
    await delay(LATENCY);
    return HttpResponse.json(getTrendsForecast());
  }),

  // ── Business Reports ──────────────────────────────────────────────────
  http.get('/api/bff/business-reports', async () => {
    await delay(LATENCY);
    return HttpResponse.json(getBusinessReports());
  }),

  // ── Best Practices ────────────────────────────────────────────────────
  http.get('/api/bff/best-practices', async () => {
    await delay(LATENCY);
    return HttpResponse.json(getBestPractices());
  }),

  // ── Alert Management ──────────────────────────────────────────────────
  http.get('/api/bff/alert-management', async () => {
    await delay(LATENCY);
    return HttpResponse.json(getAlertManagement());
  }),

  // ── Alert Action (notification only — NO state change) ────────────────
  http.post('/api/bff/alerts/:alertId/actions', async ({ params }) => {
    await delay(LATENCY);
    const alertId = params['alertId'] as string;
    return HttpResponse.json(getAlertActionResponse(alertId));
  }),

  // ── Quality Action — Trigger (intermediate state: action launched, AI pending) ──
  http.post('/api/bff/quality-actions/trigger', async () => {
    await delay(LATENCY);
    triggerQualityAction();
    return HttpResponse.json({
      success: true,
      message: 'Action déclenchée — retrait des lots en cours, scan IA de confirmation en attente',
      timestamp: new Date().toISOString(),
    });
  }),

  // ── Quality Action — Resolve (triggers state change) ──────────────────
  http.post('/api/bff/quality-actions/resolve', async () => {
    await delay(LATENCY);
    resolveQualityAlert();
    return HttpResponse.json(getQualityActionResponse());
  }),
];
