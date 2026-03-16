import type { components, operations } from './types';

/**
 * Mock Data Generator for QFruit Executive BFF API
 * Use with MSW (Mock Service Worker) or json-server
 */

// Type aliases for easier usage
type StoreOverview = components['schemas']['StoreOverview'];
type ExecutiveKPIs = components['schemas']['ExecutiveKPIs'];
type StoreStatusDetail = components['schemas']['StoreStatusDetail'];
type CriticalAlert = components['schemas']['CriticalAlert'];
type StockAnalysis = components['schemas']['StockAnalysis'];
type SectionDetail = components['schemas']['SectionDetail'];
type SpoilageTrends = components['schemas']['SpoilageTrends'];
type QualityDetection = components['schemas']['QualityDetection'];
type ActionRecommendation = components['schemas']['ActionRecommendation'];
type SupplierQualityMetrics = components['schemas']['SupplierQualityMetrics'];

// Response types from operations
type StoresOverviewResponse = operations['getStoresOverview']['responses'][200]['content']['application/json'];
type ExecutiveKPIsResponse = operations['getExecutiveKPIs']['responses'][200]['content']['application/json'];
type StoreStatusResponse = operations['getStoresStatus']['responses'][200]['content']['application/json'];
type CriticalAlertsResponse = operations['getCriticalAlerts']['responses'][200]['content']['application/json'];
type StockAnalysisResponse = operations['getStockAnalysis']['responses'][200]['content']['application/json'];
type SpoilageTrendsResponse = operations['getSpoilageTrends']['responses'][200]['content']['application/json'];
type QualityDetectionsResponse = operations['getQualityDetections']['responses'][200]['content']['application/json'];
type QualityRecommendationsResponse = operations['getQualityRecommendations']['responses'][200]['content']['application/json'];
type SupplierQualityResponse = operations['getSupplierQualityMetrics']['responses'][200]['content']['application/json'];

// =============================================================================
// EXECUTIVE DASHBOARD MOCKS
// =============================================================================

export const mockStoresOverview: StoresOverviewResponse = {
  stores: [
    {
      storeId: "rabat-cv",
      name: "Rabat - Centre Ville",
      coordinates: { lat: 34.02085, lng: -6.8416 },
      status: "critical",
      qualityScore: 62,
      manager: {
        name: "Ahmed Benani",
        code: "#M2047"
      },
      primaryIssue: "Banana section - Low stock (60% density)",
      detailPage: "store-drill-down.html"
    },
    {
      storeId: "casa-plage",
      name: "Casa Blanca - Plage",
      coordinates: { lat: 33.5731, lng: -7.5898 },
      status: "critical",
      qualityScore: 58,
      manager: {
        name: "Fatima Zahra El Mansouri",
        code: "#M3128"
      },
      primaryIssue: "Strawberry section - High spoilage (18%)",
      detailPage: "quality-drill-down.html"
    },
    {
      storeId: "tanger-mal",
      name: "Tanger - Malabata",
      coordinates: { lat: 35.7595, lng: -5.8337 },
      status: "warning",
      qualityScore: 78,
      manager: {
        name: "Youssef Tazi",
        code: "#M4512"
      },
      primaryIssue: "Mixed fruits - Quality below optimal",
      detailPage: "store-drill-down.html"
    },
    {
      storeId: "marrakech-gueliz",
      name: "Marrakech - Gueliz",
      coordinates: { lat: 31.6295, lng: -7.9811 },
      status: "excellent",
      qualityScore: 94,
      manager: {
        name: "Samira Bennani",
        code: "#M1923"
      },
      primaryIssue: "All sections performing excellently",
      detailPage: "store-drill-down.html"
    },
    {
      storeId: "agadir-marina",
      name: "Agadir - Marina",
      coordinates: { lat: 30.4278, lng: -9.5981 },
      status: "excellent",
      qualityScore: 92,
      manager: {
        name: "Hassan Idrissi",
        code: "#M6842"
      },
      primaryIssue: "Strong performance trends",
      detailPage: "store-drill-down.html"
    },
    {
      storeId: "fes-medina",
      name: "Fès - Médina",
      coordinates: { lat: 34.0333, lng: -5.0003 },
      status: "warning",
      qualityScore: 74,
      manager: {
        name: "Mehdi Alaoui",
        code: "#M5673"
      },
      primaryIssue: "Delayed delivery affecting stock",
      detailPage: "store-drill-down.html"
    }
  ],
  lastUpdated: new Date().toISOString()
};

export const mockExecutiveKPIs: ExecutiveKPIsResponse = {
  overallQuality: {
    value: 82.4,
    trend: "up",
    trendValue: 2.4
  },
  storesRequiringAttention: {
    count: 2,
    description: "Critical issues detected"
  },
  stockAvailability: {
    percentage: 87.2,
    trend: "stable"
  },
  spoilageRate: {
    percentage: 4.8,
    trend: "up",
    trendValue: 1.8
  },
  lastUpdated: new Date().toISOString()
};

export const mockStoreStatusDetails: StoreStatusResponse = {
  stores: [
    {
      storeId: "rabat-cv",
      name: "Rabat - Centre Ville",
      status: "critical",
      manager: {
        name: "Ahmed Benani",
        code: "#M2047"
      },
      section: {
        name: "Section Bananes",
        icon: "🍌"
      },
      metrics: [
        {
          label: "Densité Stock",
          value: "60%",
          icon: "inventory"
        },
        {
          label: "Tendance",
          value: "En Baisse",
          icon: "trending_down"
        }
      ],
      description: "Le niveau de stock diminue continuellement depuis 4 heures sans réapprovisionnement programmé détecté.",
      timeline: "Début: Il y a 4 heures • Dernière mise à jour: Il y a 12 minutes",
      actionRequired: "Action de réapprovisionnement immédiate requise • Contacter le responsable de section"
    },
    {
      storeId: "casa-plage",
      name: "Casa Blanca - Plage",
      status: "critical",
      manager: {
        name: "Fatima Zahra El Mansouri",
        code: "#M3128"
      },
      section: {
        name: "Section Fraises",
        icon: "🍓"
      },
      metrics: [
        {
          label: "Taux de Pourriture",
          value: "18%",
          icon: "pest_control"
        },
        {
          label: "Qualité",
          value: "En Baisse",
          icon: "trending_down"
        }
      ],
      description: "La qualité des fraises se détériore depuis 2 jours. Taux de pourriture critique nécessitant action immédiate.",
      timeline: "Début: Il y a 2 jours • Accélération dans les 8 dernières heures",
      actionRequired: "Enquête qualité requise • Vérifier fournisseur AgriMaroc (#P891)"
    }
  ],
  total: 6
};

// =============================================================================
// CRITICAL ALERTS MOCKS
// =============================================================================

export const mockCriticalAlerts: CriticalAlertsResponse = {
  alerts: [
    {
      alertId: "ALT-2026-001",
      storeId: "rabat-cv",
      storeName: "Rabat - Centre Ville",
      region: "Rabat-Salé-Kénitra",
      alertType: "stock_shortage",
      severity: "critical",
      section: "Bananes",
      description: "Densité de stock critique détectée à 60%. Aucun réapprovisionnement programmé dans les 8 prochaines heures.",
      financialImpact: {
        amount: 45000,
        currency: "MAD"
      },
      detectedAt: new Date(Date.now() - 4 * 60 * 60 * 1000).toISOString(), // 4 hours ago
      status: "active",
      drillDownUrl: "/stores/rabat-cv/drill-down"
    },
    {
      alertId: "ALT-2026-002",
      storeId: "casa-plage",
      storeName: "Casa Blanca - Plage",
      region: "Casablanca-Settat",
      alertType: "quality_issue",
      severity: "critical",
      section: "Fraises",
      description: "Taux de pourriture élevé détecté à 18%. Température du réfrigérateur hors plage (7.2°C vs 1-4°C cible).",
      financialImpact: {
        amount: 23300,
        currency: "MAD"
      },
      detectedAt: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(), // 2 days ago
      status: "active",
      drillDownUrl: "/quality/casa-plage/drill-down"
    }
  ],
  count: 2
};

// =============================================================================
// STORE PERFORMANCE MOCKS
// =============================================================================

export const mockStockAnalysis: StockAnalysisResponse = {
  storeId: "rabat-cv",
  storeName: "Rabat - Centre Ville",
  currentDensity: 60.2,
  densityTrend: [
    { timestamp: new Date(Date.now() - 10 * 60 * 60 * 1000).toISOString(), density: 82.5, threshold: 65 },
    { timestamp: new Date(Date.now() - 8 * 60 * 60 * 1000).toISOString(), density: 78.3, threshold: 65 },
    { timestamp: new Date(Date.now() - 6 * 60 * 60 * 1000).toISOString(), density: 72.1, threshold: 65 },
    { timestamp: new Date(Date.now() - 4 * 60 * 60 * 1000).toISOString(), density: 68.5, threshold: 65 },
    { timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(), density: 64.2, threshold: 65 },
    { timestamp: new Date().toISOString(), density: 60.2, threshold: 65 }
  ],
  sectionBreakdown: [
    {
      sectionId: "bananas",
      name: "Bananes",
      density: 60.2,
      status: "critical"
    },
    {
      sectionId: "apples",
      name: "Pommes",
      density: 85.4,
      status: "good"
    },
    {
      sectionId: "oranges",
      name: "Oranges",
      density: 78.1,
      status: "good"
    }
  ],
  supplyChainStatus: {
    nextDelivery: new Date(Date.now() + 6 * 60 * 60 * 1000).toISOString(), // in 6 hours
    supplier: "FruitDistrib Maroc (#S456)",
    quantity: 250
  }
};

export const mockSectionDetail: SectionDetail = {
  sectionId: "bananas",
  name: "Section Bananes",
  fruitType: "banana",
  currentStock: {
    quantity: 180,
    unit: "kg",
    density: 60.2
  },
  qualityMetrics: {
    distribution: {
      fresh: 70,
      good: 18,
      fair: 8,
      poor: 4
    },
    spoilageRate: 4.0,
    averageQualityScore: 85
  }
};

// =============================================================================
// QUALITY DETECTION MOCKS
// =============================================================================

export const mockSpoilageTrends: SpoilageTrendsResponse = {
  storeId: "casa-plage",
  sectionId: "strawberries",
  currentRate: 18.0,
  threshold: 8.0,
  trend: [
    { timestamp: new Date(Date.now() - 10 * 60 * 60 * 1000).toISOString(), spoilageRate: 5.2, detectionCount: 42 },
    { timestamp: new Date(Date.now() - 8 * 60 * 60 * 1000).toISOString(), spoilageRate: 7.1, detectionCount: 58 },
    { timestamp: new Date(Date.now() - 6 * 60 * 60 * 1000).toISOString(), spoilageRate: 9.8, detectionCount: 76 },
    { timestamp: new Date(Date.now() - 4 * 60 * 60 * 1000).toISOString(), spoilageRate: 13.2, detectionCount: 94 },
    { timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(), spoilageRate: 15.8, detectionCount: 112 },
    { timestamp: new Date().toISOString(), spoilageRate: 18.0, detectionCount: 128 }
  ],
  qualityDistribution: {
    fresh: 52,
    good: 30,
    fair: 18,
    poor: 9
  }
};

export const mockQualityDetections: QualityDetectionsResponse = {
  detections: [
    {
      detectionId: "DET-2026-12847",
      timestamp: new Date(Date.now() - 15 * 60 * 1000).toISOString(),
      imageUrl: "/hybrid_output/crops/strawberry_001.jpg",
      classification: "poor",
      confidenceScore: 0.94,
      defectType: "mold_spots",
      location: {
        section: "Fraises",
        shelf: "A3"
      }
    },
    {
      detectionId: "DET-2026-12848",
      timestamp: new Date(Date.now() - 10 * 60 * 1000).toISOString(),
      imageUrl: "/hybrid_output/crops/strawberry_002.jpg",
      classification: "fair",
      confidenceScore: 0.87,
      defectType: "slight_browning",
      location: {
        section: "Fraises",
        shelf: "A3"
      }
    },
    {
      detectionId: "DET-2026-12849",
      timestamp: new Date(Date.now() - 5 * 60 * 1000).toISOString(),
      imageUrl: "/hybrid_output/crops/strawberry_003.jpg",
      classification: "fresh",
      confidenceScore: 0.96,
      defectType: null,
      location: {
        section: "Fraises",
        shelf: "B1"
      }
    }
  ]
};

export const mockQualityRecommendations: QualityRecommendationsResponse = {
  recommendations: [
    {
      recommendationId: "REC-001",
      priority: "urgent",
      action: "Réparer système réfrigération",
      description: "Intervention technicien pour diagnostiquer et réparer le système de réfrigération. Température doit être ramenée entre 1-4°C.",
      timeline: "Immédiat",
      impact: "Impact Critique",
      estimatedCost: 5000
    },
    {
      recommendationId: "REC-002",
      priority: "urgent",
      action: "Retirer stock affecté",
      description: "Inspection et retrait immédiat des fraises présentant des signes de pourriture. Isoler pour éviter contamination du stock sain.",
      timeline: "Dans 1h",
      impact: "Impact Élevé",
      estimatedCost: null
    },
    {
      recommendationId: "REC-003",
      priority: "medium",
      action: "Contacter fournisseur",
      description: "Discussion avec AgriMaroc Fraises sur les incidents répétés de chaîne du froid. Révision des procédures de livraison requise.",
      timeline: "Dans 48h",
      impact: "Impact Moyen",
      estimatedCost: null
    }
  ]
};

// =============================================================================
// SUPPLIER MOCKS
// =============================================================================

export const mockSupplierQualityMetrics: SupplierQualityResponse = {
  supplierId: "SUP-891",
  name: "AgriMaroc Fraises",
  qualityScore: 76.5,
  reliability: 82.0,
  coldChainIncidents: 3,
  deliveries: {
    total: 24,
    onTime: 20,
    delayed: 4
  },
  recentIssues: [
    {
      date: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
      issue: "Température hors plage pendant transport",
      severity: "high"
    },
    {
      date: new Date(Date.now() - 8 * 24 * 60 * 60 * 1000).toISOString(),
      issue: "Retard de livraison (2h)",
      severity: "medium"
    },
    {
      date: new Date(Date.now() - 15 * 24 * 60 * 60 * 1000).toISOString(),
      issue: "Rupture chaîne du froid détectée",
      severity: "high"
    }
  ]
};

// =============================================================================
// MSW HANDLERS (for frontend mock server)
// =============================================================================

/**
 * Example MSW setup (to be used in Angular app)
 * 
 * Install: npm install msw@latest --save-dev
 * 
 * Usage in Angular:
 * 1. Create src/app/mocks/browser.ts
 * 2. Import and setup handlers
 * 3. Start worker in main.ts for development
 */

export const getMswHandlers = () => {
  // This would be used with MSW's http object
  // Example:
  // import { http, HttpResponse } from 'msw';
  // 
  // export const handlers = [
  //   http.get('*/api/executive/stores/overview', () => {
  //     return HttpResponse.json(mockStoresOverview);
  //   }),
  //   
  //   http.get('*/api/executive/kpis', () => {
  //     return HttpResponse.json(mockExecutiveKPIs);
  //   }),
  //   
  //   http.get('*/api/alerts/critical', () => {
  //     return HttpResponse.json(mockCriticalAlerts);
  //   }),
  //   
  //   // ... more handlers
  // ];
};

// =============================================================================
// HELPER FUNCTIONS
// =============================================================================

export const generateRandomDelay = (min = 100, max = 500) => {
  return Math.floor(Math.random() * (max - min + 1)) + min;
};

export const simulateNetworkDelay = (ms = 200) => {
  return new Promise(resolve => setTimeout(resolve, ms));
};
