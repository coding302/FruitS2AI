/**
 * Demo State Machine — QFruit Scenario A (Quality Crisis → Resolution)
 *
 * State is in-memory — resets on page reload.
 *
 * Flow:
 *   1. Dashboard → Critical Issues → "Contacter Manager" on ALT-2026-002
 *      → toast notification only, NO state change
 *   2. Navigate to Quality Drill-Down (casa-plage) → click urgent action
 *      → POST /api/bff/quality-actions/resolve → state flips
 *   3. All subsequent GETs return resolved data
 *
 * Compatible design:
 *   - Angular services always call real BFF endpoints (HttpClient)
 *   - With MSW active: stateful handlers intercept and use this state
 *   - Without MSW: real BFF handles state transitions in Cosmos DB
 *
 * NOT auto-generated — safe from generate:api overwrites.
 */

import {
  mockGetExecutiveDashboard,
  mockGetCriticalIssues,
  mockGetQualityDrillDown,
  mockGetQualityDrillDownRabatCv,
  mockGetQualityDrillDownMarrakechGueliz,
  mockGetQualityDrillDownTangerMal,
  mockGetQualityDrillDownFesMedina,
  mockGetQualityDrillDownAgadirMarina,
  mockGetTrendsForecast,
  mockGetBusinessReports,
  mockGetBestPractices,
  mockGetAlertManagement,
} from '../api/mock-data';

// ============================================================================
// State
// ============================================================================

export const demoState = {
  /** Action urgente launched — AI scan not yet confirmed (intermediate step) */
  qualityActionTriggered: false,
  /** AI scan confirmed recovery — full post-intervention data */
  qualityAlertResolved: false,
};

export function triggerQualityAction(): void {
  demoState.qualityActionTriggered = true;
  console.log('🔄 DEMO STATE: Quality action TRIGGERED — intermediate state active');
}

export function resolveQualityAlert(): void {
  demoState.qualityAlertResolved = true;
  console.log('🔄 DEMO STATE: Quality crisis RESOLVED — all endpoints now return post-intervention data');
}

export function resetDemoState(): void {
  demoState.qualityActionTriggered = false;
  demoState.qualityAlertResolved = false;
  _triggeredAlertMgmt = null;
  _triggeredCriticalIssues = null;
  _triggeredQualityDrillDown = null;
  _triggeredTrends = null;
  _triggeredDashboard = null;
  _resolvedDashboard = null;
  _resolvedCriticalIssues = null;
  _resolvedQualityDrillDown = null;
  _resolvedTrends = null;
  _resolvedReports = null;
  _resolvedBestPractices = null;
  _resolvedAlertMgmt = null;
  console.log('🔄 DEMO STATE: Reset to crisis state');
}

// ============================================================================
// Resolved Executive Dashboard
// ============================================================================

function buildResolvedDashboard() {
  const data = JSON.parse(JSON.stringify(mockGetExecutiveDashboard));

  const casaStore = data.stores.find((s: any) => s.storeId === 'casa-plage');
  if (casaStore) {
    casaStore.status = 'good';
    casaStore.qualityScore = 89;
    casaStore.primaryIssue = null;
  }

  data.kpis.overallQuality.value = 91.2;
  data.kpis.overallQuality.trend = 'up';
  data.kpis.overallQuality.trendValue = 6.3;
  data.kpis.storesRequiringAttention.count = 1;
  data.kpis.storesRequiringAttention.description = '1 problème stock restant';
  data.kpis.spoilageRate.percentage = 3.8;
  data.kpis.spoilageRate.trend = 'down';
  data.kpis.spoilageRate.trendValue = -2.4;

  const casaStatus = data.storeStatuses.find((s: any) => s.storeId === 'casa-plage');
  if (casaStatus) {
    casaStatus.status = 'good';
    casaStatus.section = { name: 'Section Fraises', icon: '🍓' };
    casaStatus.metrics = [
      { label: 'Taux de Pourriture', value: '4.1%', icon: 'eco' },
      { label: 'Qualité', value: 'En Hausse', icon: 'trending_up' },
    ];
    casaStatus.description =
      'Intervention réussie. Réfrigération réparée, stock assaini. Score qualité en rétablissement rapide.';
    casaStatus.timeline = 'Résolu: 11 Fév 14:00 • Qualité en hausse continue';
    casaStatus.actionRequired = null;
  }

  return data;
}

// ============================================================================
// Resolved Critical Issues
// ============================================================================

function buildResolvedCriticalIssues() {
  const data = JSON.parse(JSON.stringify(mockGetCriticalIssues));

  // Quality alert resolved — remove from list so only 1 active alert remains
  data.alerts = data.alerts.filter((a: any) => a.alertId !== 'ALT-2026-002');

  if (data.summary) {
    data.summary.totalFinancialLoss = 24500;
    data.summary.clientsImpacted = 1800;
    data.summary.avgDurationHours = 14;
    data.summary.urgencyLevel = 'HAUTE';
    data.summary.cards = [
      { key: 'financialLoss', label: 'Perte CA Estimée', value: '24 500 MAD', subLabel: 'par jour (stock uniquement)', isCritical: true },
      { key: 'clientsImpacted', label: 'Clients Impactés', value: '~1 800', subLabel: 'quotidiennement', isCritical: false },
      { key: 'avgDuration', label: 'Durée Moyenne', value: '14 heures', subLabel: 'alerte stock restante', isCritical: false },
      { key: 'resolved', label: 'Alertes Résolues', value: '1 / 2', subLabel: '✅ Qualité Casa Plage', isCritical: false },
    ];
  }

  data.recommendations = [
    {
      id: 'REC-CI-001', icon: 'local_shipping', title: 'Réapprovisionnement d\'Urgence - Rabat',
      description: 'Déclencher livraison prioritaire 250kg bananes depuis entrepôt Salé (ETA: 2h). Coût additionnel: 450 MAD vs perte potentielle 24 500 MAD.',
      priority: 'urgent',
    },
    {
      id: 'REC-CI-002', icon: 'check_circle', title: '✅ Maintenance Réfrigération — Casa Blanca (Résolu)',
      description: 'Technicien intervenu avec succès. Température rétablie à 2.8°C. Stock affecté retiré. Score qualité en rétablissement — voir Bonnes Pratiques pour impact réseau.',
      priority: 'low',
    },
  ];

  return data;
}

// ============================================================================
// Resolved Quality Drill-Down (Casa Plage — post-intervention)
// ============================================================================

function buildResolvedQualityDrillDown() {
  return {
    spoilageTrends: {
      storeId: 'casa-plage', sectionId: 'strawberries', currentRate: 4.1, threshold: 8,
      trend: [
        // Resolved: "Aujourd'hui" = Feb 11.
        // Fridge broken overnight → rate keeps rising until tech arrives at 12:30.
        // Sharp drop at 14:00 = simultaneous fridge repair + stock removal.
        { timestamp: '2026-02-11T00:30:00Z', spoilageRate: 18.0, detectionCount: 128 },
        { timestamp: '2026-02-11T08:00:00Z', spoilageRate: 19.2, detectionCount: 136 }, // still rising — fridge still broken
        { timestamp: '2026-02-11T12:30:00Z', spoilageRate: 19.8, detectionCount: 142 }, // tech arrives — peak
        { timestamp: '2026-02-11T14:00:00Z', spoilageRate: 7.8,  detectionCount: 64  }, // fridge repaired + stock removed → sharp drop
        { timestamp: '2026-02-11T16:00:00Z', spoilageRate: 5.5,  detectionCount: 48  },
        { timestamp: '2026-02-11T18:00:00Z', spoilageRate: 4.1,  detectionCount: 38  },
      ],
      qualityDistribution: { fresh: 78, good: 14, fair: 6, poor: 2 },
    },
    detections: [
      {
        // Final validation scan at 18:00 — 4h after stock removal, fridge fully stabilised
        detectionId: 'DET-2026-12860', timestamp: '2026-02-11T18:00:00Z',
        imageUrl: '/assets/quality-drill-down/strawberry_fresh.png',
        title: 'Fraises — Qualité Rétablie (Scan 18h)',
        description: 'Validation finale 4h après intervention : aucun défaut détecté. Couleur vibrante, température stable à 2.8°C. Lot approuvé pour vente.',
        classification: 'fresh', confidenceScore: 0.97, defectCount: 0, defectType: null,
        location: { section: 'Fraises', shelf: 'A3' },
      },
      {
        // First post-repair scan at 15:00 — 1h after stock removal, slight residual browning still present
        detectionId: 'DET-2026-12861', timestamp: '2026-02-11T15:00:00Z',
        imageUrl: '/assets/quality-drill-down/strawberry_average.png',
        title: 'Fraises — Rétablissement en Cours (Scan 15h)',
        description: 'Premier scan post-retrait stock : légère décoloration résiduelle sur 3% des lots. Réfrigération rétablie à 2.8°C. Amélioration confirmée.',
        classification: 'fair', confidenceScore: 0.91, defectCount: 2, defectType: null,
        location: { section: 'Fraises', shelf: 'A3' },
      },
      {
        // Pre-intervention scan at time of alert — rotten lot that triggered the crisis
        detectionId: 'DET-2026-12847', timestamp: '2026-02-10T22:15:00Z',
        imageUrl: '/assets/quality-drill-down/strawberry_rotten.png',
        title: 'Fraises — Moisissure Détectée (Alerte 22h)',
        description: 'Scan déclencheur : moisissure avancée et décoloration sévère. Ce lot a été retiré lors de l\'intervention du 11 fév.',
        classification: 'poor', confidenceScore: 0.94, defectCount: 3, defectType: 'mold_spots',
        location: { section: 'Fraises', shelf: 'A3' },
      },
    ],
    recommendations: [
      {
        recommendationId: 'REC-001', priority: 'completed',
        action: '✅ Système réfrigération réparé',
        description: 'Technicien intervenu à 12h30. Compresseur remplacé, température rétablie à 2.8°C en 45 minutes. Coût intervention: 4 200 MAD.',
        timeline: 'Terminé — 11 Fév 13:15', impact: 'Critique — Résolu', estimatedCost: 4200,
      },
      {
        recommendationId: 'REC-002', priority: 'completed',
        action: '✅ Stock affecté retiré et isolé',
        description: 'Inspection complète: 89 kg de fraises affectées retirées. 31 kg récupérables, 58 kg détruits. Espace nettoyé et désinfecté.',
        timeline: 'Terminé — 11 Fév 14:00', impact: 'Élevé — Résolu', estimatedCost: null,
      },
      {
        recommendationId: 'REC-003', priority: 'medium',
        action: 'Contacter fournisseur AgriMaroc',
        description: 'Audit fournisseur programmé le 8 mars. Discussion chaîne du froid et révision des procédures de livraison.',
        timeline: 'Planifié — 08 Mar', impact: 'Impact Moyen', estimatedCost: null,
      },
    ],
    supplierMetrics: {
      supplierId: 'SUP-891', name: 'AgriMaroc Fraises', qualityScore: 76.5,
      reliability: 82, coldChainIncidents: 3,
      deliveries: { total: 24, onTime: 20, delayed: 4 },
      recentIssues: [
        { date: '2026-02-09T10:30:00Z', issue: 'Rupture chaîne du froid pendant transport (camion 45 min hors plage)', severity: 'high' },
        { date: '2026-01-21T14:00:00Z', issue: 'Retard de livraison (2h)', severity: 'medium' },
        { date: '2026-01-07T08:00:00Z', issue: 'Température hors plage détectée à réception', severity: 'high' },
      ],
    },
    contacts: [
      { contactId: 'CTX-001', name: 'Fatima Zahra El Fassi', role: 'Directrice Magasin', code: '#M3184', avatarBg: 'linear-gradient(135deg, #6366f1, #818cf8)', initials: 'FZ' },
      { contactId: 'CTX-002', name: 'Youssef Benkirane', role: 'Responsable Qualité', code: '#Q1247', avatarBg: 'linear-gradient(135deg, #14b8a6, #2dd4bf)', initials: 'YB' },
    ],
    timeline: [
      { time: '11 Fév — 18:00', title: '✅ Score Qualité Rétabli — 4.1%', description: 'Taux de défauts redescendu sous le seuil d\'alerte (8%). Score qualité section fraises: 89/100.', critical: false },
      { time: '11 Fév — 14:00', title: '🧹 Stock Affecté Retiré', description: '89 kg inspectées. 31 kg récupérables, 58 kg détruits. Section nettoyée.', critical: false },
      { time: '11 Fév — 13:15', title: '🔧 Réfrigération Réparée — 2.8°C', description: 'Compresseur remplacé. Température rétablie à 2.8°C. Capteur IoT confirmé stable.', critical: false },
      { time: '11 Fév — 12:30', title: '📞 Technicien Mobilisé', description: 'Suite à l\'alerte, technicien réfrigération dépêché en urgence. Arrivée en 25 min.', critical: false },
      { time: '10 Fév — 22:00', title: '🚨 Alerte Critique Déclenchée', description: 'Taux de défauts 18% — seuil critique 8% dépassé. Notification envoyée.', critical: true },
      { time: '10 Fév — 18:30', title: 'Anomalie Température Détectée', description: 'Capteur: 7.2°C (cible: 1-4°C). Taux défauts à 11%.', critical: false },
      { time: '10 Fév — 08:00', title: 'Scan Matinal Normal', description: 'Taux défauts 5.2%, dans les normes. Température: 3.1°C.', critical: false },
    ],
    detectionSummary: { totalAnalyzed: 1247, fresh: 973, freshPct: 78, fair: 175, fairPct: 14, poor: 99, poorPct: 8 },
  };
}

// ============================================================================
// Resolved Trends & Forecast — shows crisis-then-recovery narrative
// ============================================================================

function buildResolvedTrends() {
  const data = JSON.parse(JSON.stringify(mockGetTrendsForecast));

  // Quality trend: show FULL arc from Feb 1 through Mar 3 (crisis → repair → recovery)
  data.qualityTrend = [
    ...data.qualityTrend.slice(0, 5),   // Feb 1-5: stable ~86-87
    { date: '2026-02-06', qualityScore: 85.5 },
    { date: '2026-02-07', qualityScore: 84.2 },
    { date: '2026-02-08', qualityScore: 83.2 },  // crisis detected
    { date: '2026-02-09', qualityScore: 82.5 },
    { date: '2026-02-10', qualityScore: 81.8 },
    { date: '2026-02-11', qualityScore: 83.5 },  // repair intervention
    { date: '2026-02-12', qualityScore: 85.0 },
    { date: '2026-02-13', qualityScore: 86.2 },
    { date: '2026-02-14', qualityScore: 86.8 },
    { date: '2026-02-15', qualityScore: 87.5 },
    { date: '2026-02-16', qualityScore: 87.0 },
    { date: '2026-02-17', qualityScore: 86.5 },
    { date: '2026-02-18', qualityScore: 87.2 },
    { date: '2026-02-19', qualityScore: 87.8 },
    { date: '2026-02-20', qualityScore: 88.0 },
    { date: '2026-02-21', qualityScore: 88.3 },
    { date: '2026-02-22', qualityScore: 88.5 },
    { date: '2026-02-23', qualityScore: 88.2 },
    { date: '2026-02-24', qualityScore: 88.8 },
    { date: '2026-02-25', qualityScore: 89.0 },
    { date: '2026-02-26', qualityScore: 89.5 },
    { date: '2026-02-27', qualityScore: 90.2 },
    { date: '2026-02-28', qualityScore: 90.8 },
    // Post-intervention recovery continues into March (end value matches resolved dashboard KPI)
    { date: '2026-03-01', qualityScore: 91.0 },
    { date: '2026-03-02', qualityScore: 91.1 },
    { date: '2026-03-03', qualityScore: 91.2 },
  ];

  // crisisDate: cold chain incident on Feb 9 = root cause of the crisis
  data.crisisDate = '2026-02-09';

  // noActionForecast: same counterfactual — shows what was avoided (still rendered as red dashed reference)
  data.noActionForecast = [
    { date: '2026-02-09', qualityScore: 82.0 },
    { date: '2026-02-10', qualityScore: 80.8 },
    { date: '2026-02-11', qualityScore: 79.5 },
    { date: '2026-02-12', qualityScore: 78.5 },
    { date: '2026-02-13', qualityScore: 77.8 },
    { date: '2026-02-14', qualityScore: 77.2 },
    { date: '2026-02-15', qualityScore: 76.9 },
    { date: '2026-02-16', qualityScore: 76.6 },
    { date: '2026-02-17', qualityScore: 76.4 },
    { date: '2026-02-18', qualityScore: 76.2 },
    { date: '2026-02-19', qualityScore: 76.1 },
    { date: '2026-02-20', qualityScore: 76.0 },
    { date: '2026-02-21', qualityScore: 75.9 },
    { date: '2026-02-22', qualityScore: 75.9 },
    { date: '2026-02-23', qualityScore: 75.8 },
    { date: '2026-02-24', qualityScore: 75.8 },
    { date: '2026-02-25', qualityScore: 75.7 },
    { date: '2026-02-26', qualityScore: 75.7 },
    { date: '2026-02-27', qualityScore: 75.6 },
    { date: '2026-02-28', qualityScore: 75.6 },
    { date: '2026-03-01', qualityScore: 75.5 },
    { date: '2026-03-02', qualityScore: 75.5 },
    { date: '2026-03-03', qualityScore: 75.4 },
  ];

  // postInterventionForecast: AI projection beyond Mar 3 (green dashed upward line)
  data.postInterventionForecast = [
    { date: '2026-03-04', qualityScore: 91.5 },
    { date: '2026-03-05', qualityScore: 91.8 },
    { date: '2026-03-06', qualityScore: 92.0 },
    { date: '2026-03-07', qualityScore: 92.2 },
    { date: '2026-03-08', qualityScore: 92.4 },
    { date: '2026-03-09', qualityScore: 92.5 },
    { date: '2026-03-10', qualityScore: 92.7 },
    { date: '2026-03-11', qualityScore: 92.8 },
    { date: '2026-03-12', qualityScore: 92.9 },
    { date: '2026-03-13', qualityScore: 93.0 },
    { date: '2026-03-14', qualityScore: 93.0 },
  ];

  // Add a new intervention for today's resolution
  data.interventions = [
    { date: '2026-02-09', type: 'incident', label: 'Incident réfrigération Casa Plage', impact: -3.2 },
    { date: '2026-02-10', type: 'repair', label: 'Réparation + protocole température', impact: 2.5 },
    { date: '2026-02-14', type: 'optimization', label: 'Rotation 4h déployée Agadir', impact: 1.2 },
    { date: '2026-02-11', type: 'resolution', label: '✅ Crise Casa Plage résolue — réfrigération + stock', impact: 3.8 },
  ];

  return data;
}

// ============================================================================
// Resolved Business Reports — impact stories show real outcome
// ============================================================================

function buildResolvedReports() {
  const data = JSON.parse(JSON.stringify(mockGetBusinessReports));

  // KPIs: reflect better response time and higher recovery rate
  data.kpis.avgResponseTime.value = 38;
  data.kpis.avgResponseTime.change = -21;
  data.kpis.avgResponseTime.changePercent = -36;
  data.kpis.recoveryRate = 94;
  data.kpis.interventionsTriggered.critical = 15;

  // Impact story IS-001 (Casa Plage): update to show live resolution
  const casaStory = data.impactStories.find((s: any) => s.storyId === 'IS-001');
  if (casaStory) {
    casaStory.title = '✅ Incident Réfrigération — Résolu Aujourd\'hui';
    casaStory.dateRange = '10-11 Fév 2026';
    casaStory.outcome = 'resolved';
    casaStory.resolvedAt = '2026-02-11T13:15:00Z';
    casaStory.narrative =
      'Détection IA à 22h (J-1). Alerte critique déclenchée. Manager contacté via dashboard. ' +
      'Technicien mobilisé à 12h30. Compresseur remplacé, température rétablie en 45min. ' +
      'Stock affecté retiré (89kg). Taux défauts: 18% → 4.1% en 6h. Récupération validée par scan IA.';
    casaStory.savings = { min: 18000, max: 23300, currency: 'MAD' };
    casaStory.after = {
      label: 'Après rétablissement (11 Fév 18h)',
      metrics: [
        { label: 'Taux de défauts', value: '4.1%', cls: 'good' },
        { label: 'Température frigo', value: '2.8°C', cls: 'good' },
        { label: 'Stock préservé (nouvel arrivage)', value: '~62 kg', cls: 'good' },
      ],
    };
    casaStory.footer = {
      actionIcon: 'build',
      actionText: '<strong>Action :</strong> Réparation compresseur + recalibrage thermostat',
      savingsText: '~600 – 930 MAD évités (coût produit)',
    };
  }

  // Add weekly metrics entry for current week
  data.weeklyMetrics.push({
    week: 'S1 (1-3 Mar)',
    interventions: 4,
    responseTime: 38,
    qualityAvg: 91.2,
    densityAvg: 88.5,
    alertsResolved: 12,
  });

  return data;
}

// ============================================================================
// Resolved Best Practices — BP-003 shows live outcome
// ============================================================================

function buildResolvedBestPractices() {
  const data = JSON.parse(JSON.stringify(mockGetBestPractices));

  // BP-003: Move from pilotingPractices to validatedPractices with live outcome
  const bp003Idx = data.pilotingPractices.findIndex((p: any) => p.practiceId === 'BP-003');
  if (bp003Idx !== -1) {
    const bp003 = data.pilotingPractices.splice(bp003Idx, 1)[0];
    bp003.title = '✅ Protocole Qualité Déclenché Température — Validé Aujourd\'hui';
    bp003.status = 'validated';
    bp003.evidence =
      'Incident Casa Plage (10 Fév): détection IA → alerte critique → intervention technicien → ' +
      'réparation compresseur → retrait stock → scan validation. Taux 18% → 4.1% en 6h. ' +
      'Ce protocole a permis d\'éviter une perte estimée de 23 300 MAD. Déploiement réseau recommandé.';
    bp003.after = {
      label: 'Après (mar. 2026 — validé)',
      metrics: [
        { label: 'Contrôle temp.', value: 'Quotidien 07h', cls: 'good' },
        { label: 'Taux défaut moyen', value: '4.1%', cls: 'good' },
        { label: 'Délai détection', value: '< 30 min (IA)', cls: 'good' },
      ],
    };
    bp003.footer = {
      actionIcon: 'verified',
      actionText: '<strong>Validé aujourd\'hui :</strong> Protocole température Casa Plage — déploiement réseau recommandé',
      savingsText: '~600–930 MAD évités par incident — modèle documenté',
    };

    const casaAdoption = bp003.adoption.find((a: any) => a.store === 'Casa Plage');
    if (casaAdoption) {
      casaAdoption.status = 'adopted';
      casaAdoption.delta = '-14.1% (validé aujourd\'hui)';
    }

    data.validatedPractices.push(bp003);
  }

  // KPIs updated
  data.kpis.validatedPractices = 3;
  data.kpis.pilotingPractices = 2;
  data.kpis.correlationsDetected = 14;
  data.kpis.estimatedNetworkSavings.min = 52000;
  data.kpis.estimatedNetworkSavings.max = 85000;

  // Impact chart: update BP-003
  const bp003Chart = data.impactChart.find((c: any) => c.practiceId === 'BP-003');
  if (bp003Chart) {
    bp003Chart.label = '✅ Contrôle temp.';
    bp003Chart.after = 96;
  }

  return data;
}

// ============================================================================
// Resolved Alert Management
// ============================================================================

function buildResolvedAlertMgmt() {
  const data = JSON.parse(JSON.stringify(mockGetAlertManagement));

  data.stats.critical = 1;  // only rabat-cv stock remains critical (in_progress)
  data.stats.resolvedToday = 2;  // casa-plage quality + original resolved

  // Mark casa-plage quality-related alerts as resolved
  for (const alert of data.alerts) {
    if (alert.storeId === 'casa-plage' && alert.alertType === 'quality_degradation') {
      alert.status = 'resolved';
      alert.severity = 'low';
    }
    if (alert.storeId === 'casa-plage' && alert.alertType === 'ai_confidence') {
      alert.status = 'resolved';
    }
  }

  return data;
}

// ============================================================================
// Triggered Alert Management — action launched, AI scan pending
// ============================================================================

function buildTriggeredAlertMgmt() {
  const data = JSON.parse(JSON.stringify(mockGetAlertManagement));

  for (const alert of data.alerts) {
    if (alert.storeId === 'casa-plage' && alert.alertType === 'quality_degradation') {
      alert.status = 'in_progress';
    }
  }

  return data;
}

// ============================================================================
// Triggered Critical Issues — alert card shows in_progress
// ============================================================================

function buildTriggeredCriticalIssues() {
  const data = JSON.parse(JSON.stringify(mockGetCriticalIssues));

  for (const alert of data.alerts) {
    if (alert.alertId === 'ALT-2026-002') {
      alert.status = 'in_progress';
    }
  }

  return data;
}

// ============================================================================
// Triggered Quality Drill-Down — crisis data + action marker
// ============================================================================

function buildTriggeredQualityDrillDown() {
  const data = JSON.parse(JSON.stringify(mockGetQualityDrillDown));

  // Prepend TWO action-trigger timeline entries (both corrections launched simultaneously)
  // unshift(a, b) inserts [a, b] at position 0 → newest entries appear first
  (data.timeline as any[]).unshift(
    {
      time: '10 Fév — 22:05',
      title: '⚡ Action 1 — Retrait du Stock Affecté Lancé',
      description: 'Inspection et retrait des fraises présentant des signes de détérioration en cours. Stock sain isolé. Scan IA de validation en attente — résultat estimé sous 15 min.',
      critical: false,
    },
    {
      time: '10 Fév — 22:05',
      title: '🔧 Action 2 — Technicien Réfrigération Convoqué',
      description: 'Technicien maintenance contacté. Intervention planifiée pour 08:30 le 11 fév — premier créneau disponible. Surveillance manuelle de la température activée par le responsable de nuit jusqu\'à l\'arrivée.',
      critical: false,
    },
  );

  // Mark BOTH corrective recommendations as in progress
  if (data.recommendations?.length >= 2) {
    // REC-001: Réparer système réfrigération
    data.recommendations[0] = {
      ...data.recommendations[0],
      action: '🔧 En cours — Réparation Réfrigération (Planifiée 11 Fév)',
      description: 'Technicien maintenance convoqué pour 08:30 le 11 fév. Surveillance manuelle de la température activée. Température cible au rétablissement : 1–4 °C.',
      timeline: 'Planifié — 11 Fév 08:30',
    };
    // REC-002: Retirer stock affecté
    data.recommendations[1] = {
      ...data.recommendations[1],
      action: '⏳ En cours — Retrait des Lots Affectés (Lancé 10 Fév)',
      description: 'Retrait immédiat des fraises détériorées en cours. Stock sain isolé pour éviter contamination. Scan IA de validation en attente.',
      timeline: 'Lancé — 10 Fév 22:05',
    };
  }

  return data;
}

// ============================================================================
// Triggered Trends — adds intervention marker on today
// ============================================================================

function buildTriggeredTrends() {
  const data = JSON.parse(JSON.stringify(mockGetTrendsForecast));

  // Extend qualityTrend to Feb 10 — this moves `lastActual` (and the blue pin) to Feb 10.
  // Quality followed the no-action path until the moment the action was triggered.
  if (Array.isArray(data.qualityTrend)) {
    data.qualityTrend.push(
      { date: '2026-02-09', qualityScore: 82.0 }, // declining toward crisis
      { date: '2026-02-10', qualityScore: 80.8 }, // ← action triggered at this value
    );
  }

  // Amber diamond at Feb 10: the moment the urgent corrective action was triggered.
  // Feb 10 is coherent with the resolved state where the repair also happens on Feb 10.
  if (Array.isArray(data.interventions)) {
    data.interventions.push({
      date: '2026-02-10',
      type: 'intervention',
      label: '⚡ Action urgente déclenchée — Casa Plage (scan IA en cours)',
      impact: 0,
    });
  }

  // Post-intervention recovery projection (green dashed line).
  // Starts at Feb 10 = 80.8 to connect seamlessly from the new lastActual point.
  // Green diverges above the red no-action line immediately from Feb 12 onward.
  data.postInterventionForecast = [
    { date: '2026-02-10', qualityScore: 80.8 }, // same as lastActual — seamless connection
    { date: '2026-02-12', qualityScore: 82.0 }, // recovery begins
    { date: '2026-02-14', qualityScore: 83.5 },
    { date: '2026-02-16', qualityScore: 84.8 },
    { date: '2026-02-18', qualityScore: 85.5 },
    { date: '2026-02-20', qualityScore: 86.5 },
  ];

  return data;
}

// ============================================================================
// Triggered Executive Dashboard — intermediate KPIs (action launched, scan pending)
// ============================================================================

function buildTriggeredDashboard() {
  const data = JSON.parse(JSON.stringify(mockGetExecutiveDashboard));

  // Quality has reached 80.8% at the moment the action is triggered (Feb 10 value)
  data.kpis.overallQuality.value = 80.8;
  data.kpis.overallQuality.trend = 'down';
  data.kpis.overallQuality.trendValue = -2.4;

  // Spoilage improving — stock removal started
  data.kpis.spoilageRate.percentage = 5.8;
  data.kpis.spoilageRate.trend = 'down';
  data.kpis.spoilageRate.trendValue = -0.4;

  // Still 2 stores requiring attention, but 1 now has corrective action in progress
  data.kpis.storesRequiringAttention.description = '1 action corrective en cours, 1 sous surveillance';

  // Casa Plage map marker: critical → warning (action triggered)
  const casaStore = data.stores.find((s: any) => s.storeId === 'casa-plage');
  if (casaStore) {
    casaStore.status = 'warning';
    casaStore.primaryIssue = 'Action corrective lancée — réparation réfrigération + retrait stock en cours';
  }

  // Casa Plage status card update
  const casaStatus = data.storeStatuses.find((s: any) => s.storeId === 'casa-plage');
  if (casaStatus) {
    casaStatus.status = 'warning';
    casaStatus.metrics = [
      { label: 'Taux de Pourriture', value: '15%', icon: 'pest_control' },
      { label: 'Réfrigération', value: 'Réparation en cours', icon: 'build' },
    ];
    casaStatus.description =
      'Deux actions correctives déclenchées : retrait du stock affecté en cours et technicien réfrigération en route (ETA 20 min).';
    casaStatus.timeline = "Action lancée: 10 Fév 22:05 • Scan IA de confirmation en attente (≤15 min)";
    casaStatus.actionRequired = null;
  }

  return data;
}

// ============================================================================
// Lazily-built data (built once on first access)
// ============================================================================

// Triggered state caches
let _triggeredDashboard: any = null;
let _triggeredAlertMgmt: any = null;
let _triggeredCriticalIssues: any = null;
let _triggeredQualityDrillDown: any = null;
let _triggeredTrends: any = null;

// Resolved state caches
let _resolvedDashboard: any = null;
let _resolvedCriticalIssues: any = null;
let _resolvedQualityDrillDown: any = null;
let _resolvedTrends: any = null;
let _resolvedReports: any = null;
let _resolvedBestPractices: any = null;
let _resolvedAlertMgmt: any = null;

function triggeredDashboard() { return (_triggeredDashboard ??= buildTriggeredDashboard()); }
function triggeredAlertMgmt() { return (_triggeredAlertMgmt ??= buildTriggeredAlertMgmt()); }
function triggeredCriticalIssues() { return (_triggeredCriticalIssues ??= buildTriggeredCriticalIssues()); }
function triggeredQualityDrillDown() { return (_triggeredQualityDrillDown ??= buildTriggeredQualityDrillDown()); }
function triggeredTrends() { return (_triggeredTrends ??= buildTriggeredTrends()); }

function resolvedDashboard() { return (_resolvedDashboard ??= buildResolvedDashboard()); }
function resolvedCriticalIssues() { return (_resolvedCriticalIssues ??= buildResolvedCriticalIssues()); }
function resolvedQualityDrillDown() { return (_resolvedQualityDrillDown ??= buildResolvedQualityDrillDown()); }
function resolvedTrends() { return (_resolvedTrends ??= buildResolvedTrends()); }
function resolvedReports() { return (_resolvedReports ??= buildResolvedReports()); }
function resolvedBestPractices() { return (_resolvedBestPractices ??= buildResolvedBestPractices()); }
function resolvedAlertMgmt() { return (_resolvedAlertMgmt ??= buildResolvedAlertMgmt()); }

// ============================================================================
// State-aware data accessors (called by stateful handlers)
// ============================================================================

export function getExecutiveDashboard() {
  if (demoState.qualityAlertResolved) return resolvedDashboard();
  if (demoState.qualityActionTriggered) return triggeredDashboard();
  return mockGetExecutiveDashboard;
}

export function getCriticalIssues() {
  if (demoState.qualityAlertResolved) return resolvedCriticalIssues();
  if (demoState.qualityActionTriggered) return triggeredCriticalIssues();
  return mockGetCriticalIssues;
}

const QUALITY_DRILL_DOWN_BY_STORE: Record<string, unknown> = {
  'rabat-cv':         mockGetQualityDrillDownRabatCv,
  'marrakech-gueliz': mockGetQualityDrillDownMarrakechGueliz,
  'tanger-mal':       mockGetQualityDrillDownTangerMal,
  'fes-medina':       mockGetQualityDrillDownFesMedina,
  'agadir-marina':    mockGetQualityDrillDownAgadirMarina,
};

export function getQualityDrillDown(storeId: string) {
  if (storeId === 'casa-plage') {
    if (demoState.qualityAlertResolved) return resolvedQualityDrillDown();
    if (demoState.qualityActionTriggered) return triggeredQualityDrillDown();
    return mockGetQualityDrillDown;
  }
  return QUALITY_DRILL_DOWN_BY_STORE[storeId] ?? mockGetQualityDrillDown;
}

export function getTrendsForecast() {
  if (demoState.qualityAlertResolved) return resolvedTrends();
  if (demoState.qualityActionTriggered) return triggeredTrends();
  return mockGetTrendsForecast;
}

export function getBusinessReports() {
  return demoState.qualityAlertResolved ? resolvedReports() : mockGetBusinessReports;
}

export function getBestPractices() {
  return demoState.qualityAlertResolved ? resolvedBestPractices() : mockGetBestPractices;
}

export function getAlertManagement() {
  if (demoState.qualityAlertResolved) return resolvedAlertMgmt();
  if (demoState.qualityActionTriggered) return triggeredAlertMgmt();
  return mockGetAlertManagement;
}

export function getAlertActionResponse(alertId: string) {
  return {
    success: true,
    alertId,
    action: 'acknowledge',
    message: `Action enregistrée pour alerte ${alertId}`,
    timestamp: new Date().toISOString(),
  };
}

export function getQualityActionResponse() {
  return {
    success: true,
    message: 'Intervention enregistrée — état qualité mis à jour',
    timestamp: new Date().toISOString(),
  };
}
