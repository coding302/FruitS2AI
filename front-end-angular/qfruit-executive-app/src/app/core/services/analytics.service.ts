import { Injectable, inject, signal, computed } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import type { components, operations } from '../../api/types';

// Quality Breakdown
type QualityBreakdownResponse = operations['getQualityBreakdown']['responses'][200]['content']['application/json'];
type QualityBreakdownKPIs = components['schemas']['QualityBreakdownKPIs'];
type StoreQualityEntry = components['schemas']['StoreQualityEntry'];
type AIInsight = components['schemas']['AIInsight'];

// Trends & Forecast
type TrendsForecastResponse = operations['getTrendsForecast']['responses'][200]['content']['application/json'];

// Business Reports
type BusinessReportsResponse = operations['getBusinessReports']['responses'][200]['content']['application/json'];
type BusinessReportKPIs = components['schemas']['BusinessReportKPIs'];
type ImpactStory = components['schemas']['ImpactStory'];
type WeeklyMetrics = components['schemas']['WeeklyMetrics'];
type SavingsEstimate = components['schemas']['SavingsEstimate'];

// Best Practices
type BestPracticesResponse = operations['getBestPractices']['responses'][200]['content']['application/json'];
type BestPracticeKPIs = components['schemas']['BestPracticeKPIs'];
type ValidatedPractice = components['schemas']['ValidatedPractice'];

@Injectable({ providedIn: 'root' })
export class AnalyticsService {
  private http = inject(HttpClient);

  // ── Quality Breakdown ─────────────────────────────────
  private _qualityKpis = signal<QualityBreakdownKPIs | null>(null);
  private _qualityEntries = signal<StoreQualityEntry[]>([]);
  private _qualityInsights = signal<AIInsight[]>([]);
  private _qualityLoading = signal(false);
  private _qualityError = signal<string | null>(null);

  readonly qualityKpis = this._qualityKpis.asReadonly();
  readonly qualityEntries = this._qualityEntries.asReadonly();
  readonly qualityInsights = this._qualityInsights.asReadonly();
  readonly qualityLoading = this._qualityLoading.asReadonly();
  readonly qualityError = this._qualityError.asReadonly();

  readonly criticalQualityCount = computed(() =>
    this.qualityEntries().filter(e => e.status === 'critical').length
  );

  loadQualityBreakdown(): void {
    this._qualityLoading.set(true);
    this._qualityError.set(null);

    this.http.get<QualityBreakdownResponse>('/api/bff/quality-breakdown').subscribe({
      next: (data) => {
        this._qualityKpis.set(data.kpis ?? null);
        this._qualityEntries.set(data.stores || []);
        this._qualityInsights.set(data.insights || []);
        this._qualityLoading.set(false);
      },
      error: (err) => {
        this._qualityError.set(err.message);
        this._qualityLoading.set(false);
      }
    });
  }

  // ── Trends & Forecast ─────────────────────────────────
  private _trendsData = signal<TrendsForecastResponse | null>(null);
  private _trendsLoading = signal(false);
  private _trendsError = signal<string | null>(null);

  readonly trendsData = this._trendsData.asReadonly();
  readonly trendsLoading = this._trendsLoading.asReadonly();
  readonly trendsError = this._trendsError.asReadonly();

  loadTrendsForecast(): void {
    this._trendsLoading.set(true);
    this._trendsError.set(null);

    this.http.get<TrendsForecastResponse>('/api/bff/trends-forecast').subscribe({
      next: (data) => {
        this._trendsData.set(data);
        this._trendsLoading.set(false);
      },
      error: (err) => {
        this._trendsError.set(err.message);
        this._trendsLoading.set(false);
      }
    });
  }

  // ── Business Reports ──────────────────────────────────
  private _reportKpis = signal<BusinessReportKPIs | null>(null);
  private _stories = signal<ImpactStory[]>([]);
  private _weeklyMetrics = signal<WeeklyMetrics[]>([]);
  private _savings = signal<SavingsEstimate[]>([]);
  private _reportsLoading = signal(false);
  private _reportsError = signal<string | null>(null);

  readonly reportKpis = this._reportKpis.asReadonly();
  readonly stories = this._stories.asReadonly();
  readonly weeklyMetrics = this._weeklyMetrics.asReadonly();
  readonly savings = this._savings.asReadonly();
  readonly reportsLoading = this._reportsLoading.asReadonly();
  readonly reportsError = this._reportsError.asReadonly();

  readonly totalSavings = computed(() =>
    this.savings().reduce((sum, s) => sum + (s.min || 0), 0)
  );

  loadBusinessReports(): void {
    this._reportsLoading.set(true);
    this._reportsError.set(null);

    this.http.get<BusinessReportsResponse>('/api/bff/business-reports').subscribe({
      next: (data) => {
        this._reportKpis.set(data.kpis ?? null);
        this._stories.set(data.impactStories || []);
        this._weeklyMetrics.set(data.weeklyMetrics || []);
        this._savings.set(data.savingsEstimates || []);
        this._reportsLoading.set(false);
      },
      error: (err) => {
        this._reportsError.set(err.message);
        this._reportsLoading.set(false);
      }
    });
  }

  generateReport(type: string) {
    return this.http.post<{ reportId: string; downloadUrl: string }>(
      '/api/bff/reports/generate', { reportType: type }
    );
  }

  // ── Best Practices ────────────────────────────────────
  private _practiceKpis = signal<BestPracticeKPIs | null>(null);
  private _validatedPractices = signal<ValidatedPractice[]>([]);
  private _pilotPractices = signal<ValidatedPractice[]>([]);
  private _practicesLoading = signal(false);
  private _practicesError = signal<string | null>(null);

  readonly practiceKpis = this._practiceKpis.asReadonly();
  readonly validatedPractices = this._validatedPractices.asReadonly();
  readonly pilotPractices = this._pilotPractices.asReadonly();
  readonly practicesLoading = this._practicesLoading.asReadonly();
  readonly practicesError = this._practicesError.asReadonly();

  loadBestPractices(): void {
    this._practicesLoading.set(true);
    this._practicesError.set(null);

    this.http.get<BestPracticesResponse>('/api/bff/best-practices').subscribe({
      next: (data) => {
        this._practiceKpis.set(data.kpis ?? null);
        this._validatedPractices.set(data.validatedPractices || []);
        this._pilotPractices.set(data.pilotingPractices || []);
        this._practicesLoading.set(false);
      },
      error: (err) => {
        this._practicesError.set(err.message);
        this._practicesLoading.set(false);
      }
    });
  }
}
