/**
 * Auto-generated MSW request handlers.
 * ⚠️  DO NOT EDIT — Regenerate with: npm run generate:api
 *
 * Source: api-contracts/executive-bff-api.yaml
 * Generated: 2026-03-10T14:22:46.076Z
 */
import { http, HttpResponse, delay } from 'msw';
import {
  mockGetExecutiveDashboard,
  mockGetCriticalIssues,
  mockGetStoreDrillDown,
  mockGetQualityDrillDown,
  mockGetQualityDrillDownRabatCv,
  mockGetQualityDrillDownMarrakechGueliz,
  mockGetQualityDrillDownTangerMal,
  mockGetQualityDrillDownFesMedina,
  mockGetQualityDrillDownAgadirMarina,
  mockGetRegionalOverview,
  mockGetStorePerformance,
  mockGetAlertManagement,
  mockGetManagerPerformance,
  mockGetQualityBreakdown,
  mockGetStockBreakdown,
  mockGetTrendsForecast,
  mockGetBusinessReports,
  mockGetBestPractices,
  mockExecuteAlertAction,
  mockGenerateReport,
  mockAssignAlert,
} from '../api/mock-data';

/**
 * Simulated network latency (ms). Set to 0 for instant responses.
 */
const LATENCY = 200;

export const handlers = [
  // GET /api/bff/executive-dashboard
  http.get('/api/bff/executive-dashboard', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockGetExecutiveDashboard);
  }),

  // GET /api/bff/critical-issues
  http.get('/api/bff/critical-issues', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockGetCriticalIssues);
  }),

  // GET /api/bff/store-drill-down/{storeId}
  http.get('/api/bff/store-drill-down/:storeId', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockGetStoreDrillDown);
  }),

  // GET /api/bff/quality-drill-down/{storeId}
  http.get('/api/bff/quality-drill-down/:storeId', async ({ params }) => {
    await delay(LATENCY);
    const storeId = params['storeId'] as string;
    const perStore: Record<string, unknown> = {
      'rabat-cv':          mockGetQualityDrillDownRabatCv,
      'marrakech-gueliz':  mockGetQualityDrillDownMarrakechGueliz,
      'tanger-mal':        mockGetQualityDrillDownTangerMal,
      'fes-medina':        mockGetQualityDrillDownFesMedina,
      'agadir-marina':     mockGetQualityDrillDownAgadirMarina,
    };
    return HttpResponse.json(perStore[storeId] ?? mockGetQualityDrillDown);
  }),

  // GET /api/bff/regional-overview
  http.get('/api/bff/regional-overview', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockGetRegionalOverview);
  }),

  // GET /api/bff/store-performance
  http.get('/api/bff/store-performance', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockGetStorePerformance);
  }),

  // GET /api/bff/alert-management
  http.get('/api/bff/alert-management', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockGetAlertManagement);
  }),

  // GET /api/bff/manager-performance
  http.get('/api/bff/manager-performance', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockGetManagerPerformance);
  }),

  // GET /api/bff/quality-breakdown
  http.get('/api/bff/quality-breakdown', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockGetQualityBreakdown);
  }),

  // GET /api/bff/stock-breakdown
  http.get('/api/bff/stock-breakdown', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockGetStockBreakdown);
  }),

  // GET /api/bff/trends-forecast
  http.get('/api/bff/trends-forecast', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockGetTrendsForecast);
  }),

  // GET /api/bff/business-reports
  http.get('/api/bff/business-reports', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockGetBusinessReports);
  }),

  // GET /api/bff/best-practices
  http.get('/api/bff/best-practices', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockGetBestPractices);
  }),

  // POST /api/bff/alerts/{alertId}/actions
  http.post('/api/bff/alerts/:alertId/actions', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockExecuteAlertAction);
  }),

  // POST /api/bff/reports/generate
  http.post('/api/bff/reports/generate', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockGenerateReport);
  }),

  // POST /api/bff/alerts/{alertId}/assign
  http.post('/api/bff/alerts/:alertId/assign', async () => {
    await delay(LATENCY);
    return HttpResponse.json(mockAssignAlert);
  }),

];
