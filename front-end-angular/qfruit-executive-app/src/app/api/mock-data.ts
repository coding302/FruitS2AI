/**
 * Auto-generated mock data from OpenAPI response examples.
 * ⚠️  DO NOT EDIT — Regenerate with: npm run generate:api
 *
 * Source: api-contracts/executive-bff-api.yaml
 * Generated: 2026-03-10T14:22:46.076Z
 */
import type { operations } from './types';

// ============================================================================
// Response Type Aliases
// ============================================================================

export type GetExecutiveDashboardResponse = operations['getExecutiveDashboard']['responses']['200']['content']['application/json'];
export type GetCriticalIssuesResponse = operations['getCriticalIssues']['responses']['200']['content']['application/json'];
export type GetStoreDrillDownResponse = operations['getStoreDrillDown']['responses']['200']['content']['application/json'];
export type GetQualityDrillDownResponse = operations['getQualityDrillDown']['responses']['200']['content']['application/json'];
export type GetRegionalOverviewResponse = operations['getRegionalOverview']['responses']['200']['content']['application/json'];
export type GetStorePerformanceResponse = operations['getStorePerformance']['responses']['200']['content']['application/json'];
export type GetAlertManagementResponse = operations['getAlertManagement']['responses']['200']['content']['application/json'];
export type GetManagerPerformanceResponse = operations['getManagerPerformance']['responses']['200']['content']['application/json'];
export type GetQualityBreakdownResponse = operations['getQualityBreakdown']['responses']['200']['content']['application/json'];
export type GetStockBreakdownResponse = operations['getStockBreakdown']['responses']['200']['content']['application/json'];
export type GetTrendsForecastResponse = operations['getTrendsForecast']['responses']['200']['content']['application/json'];
export type GetBusinessReportsResponse = operations['getBusinessReports']['responses']['200']['content']['application/json'];
export type GetBestPracticesResponse = operations['getBestPractices']['responses']['200']['content']['application/json'];
export type ExecuteAlertActionResponse = operations['executeAlertAction']['responses']['200']['content']['application/json'];
export type GenerateReportResponse = operations['generateReport']['responses']['200']['content']['application/json'];
export type AssignAlertResponse = operations['assignAlert']['responses']['200']['content']['application/json'];

// ============================================================================
// Mock Data (extracted from YAML response examples)
// ============================================================================

export const mockGetExecutiveDashboard = {
  "stores": [
    {
      "storeId": "rabat-cv",
      "name": "Rabat - Centre Ville",
      "coordinates": {
        "lat": 34.0209,
        "lng": -6.8416
      },
      "status": "critical",
      "qualityScore": 62,
      "manager": {
        "name": "Ahmed Benani",
        "code": "#M2047"
      },
      "primaryIssue": "Section Bananes - Densité faible (60%)",
      "detailPage": "/store/rabat-cv"
    },
    {
      "storeId": "casa-plage",
      "name": "Casa Blanca - Plage",
      "coordinates": {
        "lat": 33.5731,
        "lng": -7.5898
      },
      "status": "critical",
      "qualityScore": 58,
      "manager": {
        "name": "Fatima Zahra",
        "code": "#M3184"
      },
      "primaryIssue": "Section Fraises - Taux de pourriture élevé (18%)",
      "detailPage": "/quality/casa-plage"
    },
    {
      "storeId": "tanger-mal",
      "name": "Tanger - Malabata",
      "coordinates": {
        "lat": 35.7595,
        "lng": -5.834
      },
      "status": "warning",
      "qualityScore": 78,
      "manager": {
        "name": "Youssef Tazi",
        "code": "#M4512"
      },
      "primaryIssue": "Section Fruits Mixtes - Score qualité sous-optimal (78%)",
      "detailPage": "/store/tanger-mal"
    },
    {
      "storeId": "marrakech-gueliz",
      "name": "Marrakech - Guéliz",
      "coordinates": {
        "lat": 31.6295,
        "lng": -7.9811
      },
      "status": "excellent",
      "qualityScore": 94,
      "manager": {
        "name": "Samira Bennani",
        "code": "#M1923"
      },
      "primaryIssue": null,
      "detailPage": "/store/marrakech-gueliz"
    },
    {
      "storeId": "agadir-marina",
      "name": "Agadir - Marina",
      "coordinates": {
        "lat": 30.4278,
        "lng": -9.5981
      },
      "status": "excellent",
      "qualityScore": 92,
      "manager": {
        "name": "Hassan Idrissi",
        "code": "#M6842"
      },
      "primaryIssue": null,
      "detailPage": "/store/agadir-marina"
    },
    {
      "storeId": "fes-medina",
      "name": "Fès - Médina",
      "coordinates": {
        "lat": 34.0331,
        "lng": -5.0003
      },
      "status": "warning",
      "qualityScore": 75,
      "manager": {
        "name": "Mehdi Alaoui",
        "code": "#M5673"
      },
      "primaryIssue": "Section Raisins - Densité stock (68%), livraison retardée",
      "detailPage": "/store/fes-medina"
    }
  ],
  "kpis": {
    "overallQuality": {
      "value": 82,
      "trend": "down",
      "trendValue": -4
    },
    "storesRequiringAttention": {
      "count": 2,
      "total": 6,
      "description": "Problèmes critiques détectés"
    },
    "stockAvailability": {
      "percentage": 82,
      "trend": "up"
    },
    "spoilageRate": {
      "percentage": 6.2,
      "trend": "up",
      "trendValue": 1.8
    },
    "lastUpdated": "2026-03-03T10:30:00Z"
  },
  "storeStatuses": [
    {
      "storeId": "rabat-cv",
      "name": "Rabat - Centre Ville",
      "status": "critical",
      "manager": {
        "name": "Ahmed Benani",
        "code": "#M2047"
      },
      "section": {
        "name": "Section Bananes",
        "icon": "🍌"
      },
      "metrics": [
        {
          "label": "Densité Stock",
          "value": "60%",
          "icon": "inventory"
        },
        {
          "label": "Tendance",
          "value": "En Baisse",
          "icon": "trending_down"
        }
      ],
      "description": "Le niveau de stock diminue continuellement depuis 09 Fév 06:30 sans réapprovisionnement programmé.",
      "timeline": "Début: 09 Fév 06:30 • Mise à jour: 09 Fév 09:48",
      "actionRequired": "Action de réapprovisionnement immédiate requise • Contacter le responsable de section"
    },
    {
      "storeId": "casa-plage",
      "name": "Casa Blanca - Plage",
      "status": "critical",
      "manager": {
        "name": "Fatima Zahra",
        "code": "#M3184"
      },
      "section": {
        "name": "Section Fraises",
        "icon": "🍓"
      },
      "metrics": [
        {
          "label": "Taux de Pourriture",
          "value": "18%",
          "icon": "pest_control"
        },
        {
          "label": "Qualité",
          "value": "En Baisse",
          "icon": "trending_down"
        }
      ],
      "description": "La qualité des fraises se détériore rapidement. Température du réfrigérateur hors plage.",
      "timeline": "Début: 08 Fév 10:00 • Accélération: 10 Fév 02:30",
      "actionRequired": "Enquête qualité requise • Vérifier fournisseur AgriMaroc (#P891)"
    },
    {
      "storeId": "tanger-mal",
      "name": "Tanger - Malabata",
      "status": "warning",
      "manager": {
        "name": "Youssef Tazi",
        "code": "#M4512"
      },
      "section": {
        "name": "Section Fruits Mixtes",
        "icon": "🍎"
      },
      "metrics": [
        {
          "label": "Score Qualité",
          "value": "78%",
          "icon": "eco"
        },
        {
          "label": "Stock",
          "value": "72%",
          "icon": "inventory"
        }
      ],
      "description": "Les scores de qualité sont légèrement tombés en dessous des cibles. Stock légèrement bas.",
      "timeline": null,
      "actionRequired": null
    },
    {
      "storeId": "marrakech-gueliz",
      "name": "Marrakech - Guéliz",
      "status": "excellent",
      "manager": {
        "name": "Samira Bennani",
        "code": "#M1923"
      },
      "section": {
        "name": "Section Pommes",
        "icon": "🍏"
      },
      "metrics": [
        {
          "label": "Score Qualité",
          "value": "94%",
          "icon": "eco"
        },
        {
          "label": "Stock",
          "value": "88%",
          "icon": "inventory"
        }
      ],
      "description": "Performance exceptionnelle. Ce magasin sert de référence pour les meilleures pratiques.",
      "timeline": null,
      "actionRequired": null
    },
    {
      "storeId": "agadir-marina",
      "name": "Agadir - Marina",
      "status": "excellent",
      "manager": {
        "name": "Hassan Idrissi",
        "code": "#M6842"
      },
      "section": {
        "name": "Section Agrumes",
        "icon": "🍋"
      },
      "metrics": [
        {
          "label": "Score Qualité",
          "value": "92%",
          "icon": "eco"
        },
        {
          "label": "Tendance",
          "value": "En Amélioration",
          "icon": "trending_up"
        }
      ],
      "description": "Excellente gestion de la qualité des agrumes. Amélioration continue observée.",
      "timeline": null,
      "actionRequired": null
    },
    {
      "storeId": "fes-medina",
      "name": "Fès - Médina",
      "status": "warning",
      "manager": {
        "name": "Mehdi Alaoui",
        "code": "#M5673"
      },
      "section": {
        "name": "Section Raisins",
        "icon": "🍇"
      },
      "metrics": [
        {
          "label": "Densité Stock",
          "value": "68%",
          "icon": "inventory"
        },
        {
          "label": "Livraison",
          "value": "Retardée",
          "icon": "local_shipping"
        }
      ],
      "description": "Les niveaux de stock approchent le seuil d'attention. Livraison GrapeNatura (#P456) retardée 3h.",
      "timeline": null,
      "actionRequired": null
    }
  ],
  "lastUpdated": "2026-03-03T10:30:00Z",
  "thresholds": {
    "quality": {
      "excellent": 90,
      "good": 80,
      "warning": 70
    },
    "stock": {
      "excellent": 90,
      "warning": 75,
      "critical": 65
    },
    "spoilage": {
      "good": 3,
      "warning": 8,
      "critical": 15
    }
  }
} as const satisfies GetExecutiveDashboardResponse;

export const mockGetCriticalIssues = {
  "alerts": [
    {
      "alertId": "ALT-2026-001",
      "storeId": "rabat-cv",
      "storeName": "Rabat - Centre Ville",
      "region": "Rabat-Salé-Kénitra",
      "address": "Avenue Mohammed V, Rabat-Salé",
      "manager": {
        "name": "Ahmed Benani",
        "code": "#M2047"
      },
      "alertType": "stock_shortage",
      "severity": "critical",
      "section": "Stock Critique - Section Bananes",
      "description": "Densité de stock critique détectée à 60%. Aucun réapprovisionnement programmé dans les 8 prochaines heures.",
      "detectedAtLabel": "Depuis 14h",
      "metrics": [
        {
          "label": "Densité Actuelle",
          "value": "60%"
        },
        {
          "label": "Cible Minimale",
          "value": "85%"
        },
        {
          "label": "Stock Restant",
          "value": "127 kg"
        },
        {
          "label": "Demande/Jour",
          "value": "340 kg"
        }
      ],
      "financialImpact": {
        "amount": 24500,
        "currency": "MAD",
        "description": "Perte de ventes + Détérioration image magasin + Risque rupture complète sous 8h"
      },
      "detectedAt": "2026-03-03T06:30:00Z",
      "status": "active",
      "drillDownUrl": "/store/rabat-cv"
    },
    {
      "alertId": "ALT-2026-002",
      "storeId": "casa-plage",
      "storeName": "Casa Blanca - Plage",
      "region": "Casablanca-Settat",
      "address": "Boulevard de la Corniche, Casa Blanca",
      "manager": {
        "name": "Fatima Zahra",
        "code": "#M3184"
      },
      "alertType": "quality_issue",
      "severity": "critical",
      "section": "Taux Pourriture Élevé - Fraises",
      "description": "Taux de pourriture élevé détecté à 18%. Température du réfrigérateur hors plage (7.2°C vs 1-4°C cible).",
      "detectedAtLabel": "Depuis 22h",
      "metrics": [
        {
          "label": "Taux Défauts",
          "value": "18%"
        },
        {
          "label": "Seuil Alerte",
          "value": "8%"
        },
        {
          "label": "Stock Affecté",
          "value": "89 kg"
        },
        {
          "label": "Temp. Frigo",
          "value": "7.2°C"
        }
      ],
      "financialImpact": {
        "amount": 23300,
        "currency": "MAD",
        "description": "Perte marchandise + Plaintes clients + Risque sanitaire + Réduction marge totale"
      },
      "detectedAt": "2026-03-01T10:30:00Z",
      "status": "active",
      "drillDownUrl": "/quality/casa-plage"
    }
  ],
  "count": 2,
  "summary": {
    "totalFinancialLoss": 47800,
    "clientsImpacted": 3200,
    "avgDurationHours": 18,
    "urgencyLevel": "CRITIQUE",
    "cards": [
      {
        "key": "financialLoss",
        "label": "Perte CA Estimée",
        "value": "47 800 MAD",
        "subLabel": "par jour",
        "isCritical": true
      },
      {
        "key": "clientsImpacted",
        "label": "Clients Impactés",
        "value": "~3 200",
        "subLabel": "quotidiennement",
        "isCritical": false
      },
      {
        "key": "avgDuration",
        "label": "Durée Moyenne",
        "value": "18 heures",
        "subLabel": "non résolues",
        "isCritical": false
      },
      {
        "key": "urgency",
        "label": "Niveau Urgence",
        "value": "CRITIQUE",
        "subLabel": "Action immédiate",
        "isCritical": false
      }
    ]
  },
  "recommendations": [
    {
      "id": "REC-CI-001",
      "icon": "local_shipping",
      "title": "Réapprovisionnement d'Urgence - Rabat",
      "description": "Déclencher livraison prioritaire 250kg bananes depuis entrepôt Salé (ETA: 2h). Coût additionnel: 450 MAD vs perte potentielle 24 500 MAD.",
      "priority": "urgent"
    },
    {
      "id": "REC-CI-002",
      "icon": "ac_unit",
      "title": "Maintenance Équipement - Casa Blanca",
      "description": "Vérifier système réfrigération (température hors norme). Contacter technicien immédiatement. Isoler stock affecté pour éviter contamination.",
      "priority": "urgent"
    },
    {
      "id": "REC-CI-003",
      "icon": "campaign",
      "title": "Communication Managers",
      "description": "Briefing urgent des 2 managers concernés. Escalade niveau Direction Régionale si non-résolution sous 4h. Protocoles d'intervention activés.",
      "priority": "high"
    }
  ]
} as const satisfies GetCriticalIssuesResponse;

export const mockGetStoreDrillDown = {
  "stockAnalysis": {
    "storeId": "rabat-cv",
    "storeName": "Rabat - Centre Ville",
    "currentDensity": 60,
    "densityTrend": [
      {
        "timestamp": "2026-03-03T08:00:00Z",
        "density": 88,
        "threshold": 65
      },
      {
        "timestamp": "2026-03-03T09:00:00Z",
        "density": 85,
        "threshold": 65
      },
      {
        "timestamp": "2026-03-03T10:00:00Z",
        "density": 82,
        "threshold": 65
      },
      {
        "timestamp": "2026-03-03T11:00:00Z",
        "density": 78,
        "threshold": 65
      },
      {
        "timestamp": "2026-03-03T12:00:00Z",
        "density": 74,
        "threshold": 65
      },
      {
        "timestamp": "2026-03-03T13:00:00Z",
        "density": 70,
        "threshold": 65
      },
      {
        "timestamp": "2026-03-03T14:00:00Z",
        "density": 66,
        "threshold": 65
      },
      {
        "timestamp": "2026-03-03T15:00:00Z",
        "density": 63,
        "threshold": 65
      },
      {
        "timestamp": "2026-03-03T16:00:00Z",
        "density": 60,
        "threshold": 65
      }
    ],
    "sectionBreakdown": [
      {
        "sectionId": "bananas",
        "name": "Bananes",
        "density": 60,
        "status": "critical"
      },
      {
        "sectionId": "apples",
        "name": "Pommes",
        "density": 85.4,
        "status": "good"
      },
      {
        "sectionId": "oranges",
        "name": "Oranges",
        "density": 78.1,
        "status": "good"
      }
    ],
    "supplyChainStatus": {
      "nextDelivery": "2026-03-03T18:30:00Z",
      "supplier": "FruitsMaroc",
      "supplierCode": "#P234",
      "quantity": 250,
      "delayReason": "Panne véhicule",
      "delayEtaMinutes": 45,
      "reliabilityScore": 87,
      "lateDeliveriesLast30d": 3,
      "qualityScore": 92,
      "alternateSupplierName": "AgriSOUK",
      "alternateSupplierCode": "#P567",
      "alternateSupplierQuantityKg": 250
    }
  },
  "sectionDetail": {
    "sectionId": "bananas",
    "name": "Section Bananes",
    "fruitType": "banana",
    "currentStock": {
      "quantity": 180,
      "unit": "kg",
      "density": 60.2
    },
    "qualityMetrics": {
      "distribution": {
        "fresh": 70,
        "good": 18,
        "fair": 8,
        "poor": 4
      },
      "spoilageRate": 4,
      "averageQualityScore": 85
    }
  },
  "thresholds": {
    "quality": {
      "excellent": 90,
      "good": 80,
      "warning": 70
    },
    "stock": {
      "excellent": 90,
      "warning": 75,
      "critical": 65
    },
    "spoilage": {
      "good": 3,
      "warning": 8,
      "critical": 15
    }
  },
  "evidenceCards": [
    {
      "imageUrl": "assets/stock-drill-down/banana_stock_level_low_improved_cropped.jpg",
      "severity": "critical",
      "badgeIcon": "inventory_2",
      "badgeText": "Stock Critique",
      "timestamp": "03 Mar 2026, 14:23 — Actuel",
      "title": "État Actuel — Seuil Critique Franchi",
      "description": "2 zones vides significatives détectées (35% du rayon). Densité tombée à 60.2% après 8h de consommation sans réapprovisionnement.",
      "metric1": {
        "label": "Densité",
        "value": "60.2%"
      },
      "metric2": {
        "label": "Zones Vides",
        "value": "2"
      },
      "metric3": {
        "label": "Baisse",
        "value": "-26.8%"
      }
    },
    {
      "imageUrl": "assets/stock-drill-down/banana_stock_level_medium_cropped.png",
      "severity": "warning",
      "badgeIcon": "trending_down",
      "badgeText": "En Baisse",
      "timestamp": "03 Mar 2026, 10:45",
      "title": "Déclin Progressif — Stock Partiel",
      "description": "Rayon à moitié rempli après les achats du matin. Quelques zones clairsemées visibles. Densité descendue à 72% — avertissement envoyé au responsable.",
      "metric1": {
        "label": "Densité",
        "value": "72%"
      },
      "metric2": {
        "label": "Zones Vides",
        "value": "1"
      },
      "metric3": {
        "label": "Baisse",
        "value": "-15%"
      }
    },
    {
      "imageUrl": "assets/stock-drill-down/banana_stock_level_full_cropped.png",
      "severity": "success",
      "badgeIcon": "check_circle",
      "badgeText": "Stock Normal",
      "timestamp": "03 Mar 2026, 06:30",
      "title": "Rayon Bananes — Plein à l'Ouverture",
      "description": "Rayon entièrement garni à l'ouverture. Stock uniforme sur toute la longueur, aucune zone vide. Densité de 87% conforme aux standards.",
      "metric1": {
        "label": "Densité",
        "value": "87%"
      },
      "metric2": {
        "label": "Zones Vides",
        "value": "0"
      },
      "metric3": {
        "label": "Statut",
        "value": "Optimal"
      }
    }
  ],
  "resolvedEvidenceCards": [
    {
      "imageUrl": null,
      "severity": "success",
      "badgeIcon": "check_circle",
      "badgeText": "Réapprovisionné",
      "timestamp": "03 Mar 2026, 15:05",
      "title": "Rayon Bananes — Stock Rétabli",
      "description": "Densité remontée à 85% après réapprovisionnement d'urgence AgriSOUK. Rayon pleinement opérationnel.",
      "metric1": {
        "label": "Densité",
        "value": "85%"
      },
      "metric2": {
        "label": "Zones Vides",
        "value": "0"
      },
      "metric3": {
        "label": "Confiance",
        "value": "96%"
      }
    },
    {
      "imageUrl": null,
      "severity": "success",
      "badgeIcon": "inventory_2",
      "badgeText": "Normal",
      "timestamp": "03 Mar 2026, 15:10",
      "title": "Étagère A3 — Normalisée",
      "description": "Toutes les étagères remplies. 45 unités disponibles. Stock suffisant pour les 4 prochaines heures.",
      "metric1": {
        "label": "Unités",
        "value": "45"
      },
      "metric2": {
        "label": "Attendu",
        "value": "45"
      },
      "metric3": {
        "label": "Écart",
        "value": "0%"
      }
    },
    {
      "imageUrl": null,
      "severity": "success",
      "badgeIcon": "trending_up",
      "badgeText": "Rétabli",
      "timestamp": "03 Mar, 14:30 → 15:05",
      "title": "Rétablissement — 60% → 85%",
      "description": "Intervention réussie en 35 minutes. Stock normalisé, seuil critique franchi à la hausse.",
      "metric1": {
        "label": "Avant",
        "value": "60%"
      },
      "metric2": {
        "label": "Maintenant",
        "value": "85%"
      },
      "metric3": {
        "label": "Hausse",
        "value": "+25%"
      }
    }
  ],
  "timeline": [
    {
      "isoTimestamp": "2026-03-03T14:18:00Z",
      "displayTime": "03 Mar 2026, 14:18",
      "title": "Seuil critique atteint",
      "description": "Densité tombée à 60.2% — seuil critique franchi. Alerte automatique déclenchée au Directeur des Opérations.",
      "critical": true
    },
    {
      "isoTimestamp": "2026-03-03T13:23:00Z",
      "displayTime": "03 Mar 2026, 13:23",
      "title": "Niveau de stock en baisse",
      "description": "Déclin continu détecté. Densité à 72%. Avertissement envoyé au responsable de section.",
      "critical": false
    },
    {
      "isoTimestamp": "2026-03-03T12:23:00Z",
      "displayTime": "03 Mar 2026, 12:23",
      "title": "Activité clients — heures de pointe",
      "description": "Trafic client accru détecté. Taux de consommation du stock accéléré de 40%.",
      "critical": false
    },
    {
      "isoTimestamp": "2026-03-03T10:23:00Z",
      "displayTime": "03 Mar 2026, 10:23",
      "title": "Livraison programmée manquée",
      "description": "Livraison attendue de FruitsMaroc (#P234) non arrivée. Fournisseur signale une panne de véhicule.",
      "critical": false
    }
  ],
  "resolvedTimeline": [
    {
      "isoTimestamp": "2026-03-03T15:05:00Z",
      "displayTime": "03 Mar 2026, 15:05",
      "title": "✅ Réapprovisionnement effectué",
      "description": "Livraison AgriSOUK (#P567) reçue — 250 kg bananes. Densité remontée à 85%. Situation normalisée.",
      "critical": false
    },
    {
      "isoTimestamp": "2026-03-03T14:50:00Z",
      "displayTime": "03 Mar 2026, 14:50",
      "title": "🚚 Livraison de secours déclenchée",
      "description": "Fournisseur de secours AgriSOUK contacté. Livraison d'urgence confirmée dans les 30 minutes.",
      "critical": false
    },
    {
      "isoTimestamp": "2026-03-03T14:23:00Z",
      "displayTime": "03 Mar 2026, 14:23",
      "title": "Seuil critique atteint",
      "description": "Densité tombée à 60.2% — action urgente lancée.",
      "critical": true
    },
    {
      "isoTimestamp": "2026-03-03T13:23:00Z",
      "displayTime": "03 Mar 2026, 13:23",
      "title": "Niveau de stock en baisse",
      "description": "Déclin continu détecté. Densité à 72%. Avertissement envoyé au responsable de section.",
      "critical": false
    },
    {
      "isoTimestamp": "2026-03-03T10:23:00Z",
      "displayTime": "03 Mar 2026, 10:23",
      "title": "Livraison programmée manquée",
      "description": "Livraison FruitsMaroc (#P234) manquée — panne de véhicule.",
      "critical": false
    }
  ],
  "contacts": [
    {
      "initials": "AB",
      "avatarBg": "linear-gradient(135deg, #3B82F6, #1D4ED8)",
      "name": "Ahmed Benani",
      "role": "Directeur Magasin",
      "code": "#M2047"
    },
    {
      "initials": "KE",
      "avatarBg": "linear-gradient(135deg, #10B981, #059669)",
      "name": "Karim El Amrani",
      "role": "Responsable Section Bananes",
      "code": "#S1234"
    }
  ],
  "recommendations": [
    {
      "icon": "local_shipping",
      "title": "Programmer Réapprovisionnement Urgent",
      "priority": "high",
      "description": "Contacter fournisseur de secours AgriSOUK (#P567) pour livraison d'urgence dans les 2 heures afin d'éviter rupture avant le rush du soir.",
      "timeline": "Dans 30 min",
      "impact": "Impact: Très Élevé"
    },
    {
      "icon": "sell",
      "title": "Démarquer les Fruits Détériorés",
      "priority": "high",
      "description": "Appliquer une réduction de 30% sur les fruits montrant des signes de détérioration pour limiter les pertes financières.",
      "timeline": "Immédiat",
      "impact": "Économie: 800 MAD"
    },
    {
      "icon": "thermostat",
      "title": "Vérifier la Chaîne du Froid",
      "priority": "medium",
      "description": "La détérioration accélérée peut indiquer un problème de réfrigération. Vérifier les températures de stockage.",
      "timeline": "Dans l'heure",
      "impact": "Impact: Moyen"
    }
  ],
  "storeKpis": {
    "crisis": {
      "timeToStockout": "~2h",
      "lastRestockDisplayTime": "03 Mar 2026, 06:30",
      "lastRestockSupplier": "FruitsMaroc #P234"
    },
    "resolved": {
      "estimatedAutonomy": "~4h",
      "lastRestockDisplayTime": "03 Mar 2026, 15:05",
      "lastRestockSupplier": "AgriSOUK #P567"
    }
  }
} as const satisfies GetStoreDrillDownResponse;

export const mockGetQualityDrillDown = {
  "spoilageTrends": {
    "storeId": "casa-plage",
    "sectionId": "strawberries",
    "currentRate": 18,
    "threshold": 8,
    "trend": [
      {
        "timestamp": "2026-02-10T08:00:00Z",
        "spoilageRate": 5.2,
        "detectionCount": 42
      },
      {
        "timestamp": "2026-02-10T10:30:00Z",
        "spoilageRate": 7.1,
        "detectionCount": 58
      },
      {
        "timestamp": "2026-02-10T13:00:00Z",
        "spoilageRate": 9.8,
        "detectionCount": 76
      },
      {
        "timestamp": "2026-02-10T18:30:00Z",
        "spoilageRate": 13.2,
        "detectionCount": 94
      },
      {
        "timestamp": "2026-02-10T20:00:00Z",
        "spoilageRate": 15.8,
        "detectionCount": 112
      },
      {
        "timestamp": "2026-02-10T22:00:00Z",
        "spoilageRate": 18,
        "detectionCount": 128
      }
    ],
    "qualityDistribution": {
      "fresh": 52,
      "good": 30,
      "fair": 18,
      "poor": 9
    }
  },
  "detections": [
    {
      "detectionId": "DET-2026-12847",
      "timestamp": "2026-02-10T22:15:00Z",
      "imageUrl": "/assets/quality-drill-down/strawberry_rotten.png",
      "title": "Fraises — Moisissure Détectée (Alerte 22h)",
      "description": "Scan d'alerte 22h : moisissure avancée et décoloration sévère. Score 23/100. Retrait immédiat déclenché.",
      "classification": "poor",
      "confidenceScore": 0.94,
      "defectCount": 3,
      "defectType": "mold_spots",
      "location": {
        "section": "Fraises",
        "shelf": "A3"
      }
    },
    {
      "detectionId": "DET-2026-12848",
      "timestamp": "2026-02-10T18:35:00Z",
      "imageUrl": "/assets/quality-drill-down/strawberry_average.png",
      "title": "Fraises — Début de Brunissement (Scan 18h30)",
      "description": "Scan lors de l'anomalie température (7.2°C) : premier brunissement visible sur 22% des lots. Score 61/100.",
      "classification": "fair",
      "confidenceScore": 0.87,
      "defectCount": 2,
      "defectType": "slight_browning",
      "location": {
        "section": "Fraises",
        "shelf": "A3"
      }
    },
    {
      "detectionId": "DET-2026-12849",
      "timestamp": "2026-02-10T08:05:00Z",
      "imageUrl": "/assets/quality-drill-down/strawberry_fresh.png",
      "title": "Fraises — Qualité Normale (Scan Matinal 08h)",
      "description": "Scan matinal de routine : aucun défaut. Température réfrigérateur 3.1°C, stable. Score 91/100.",
      "classification": "fresh",
      "confidenceScore": 0.96,
      "defectCount": 0,
      "defectType": null,
      "location": {
        "section": "Fraises",
        "shelf": "A3"
      }
    }
  ],
  "recommendations": [
    {
      "recommendationId": "REC-001",
      "priority": "urgent",
      "action": "Réparer système réfrigération",
      "description": "Intervention technicien pour diagnostiquer et réparer le système de réfrigération. Température doit être ramenée entre 1-4°C.",
      "timeline": "Immédiat",
      "impact": "Impact Critique",
      "estimatedCost": 5000
    },
    {
      "recommendationId": "REC-002",
      "priority": "urgent",
      "action": "Retirer stock affecté",
      "description": "Inspection et retrait immédiat des fraises présentant des signes de pourriture. Isoler pour éviter contamination du stock sain.",
      "timeline": "Dans 1h",
      "impact": "Impact Élevé",
      "estimatedCost": null
    },
    {
      "recommendationId": "REC-003",
      "priority": "medium",
      "action": "Contacter fournisseur",
      "description": "Discussion avec AgriMaroc Fraises sur les incidents répétés de chaîne du froid. Révision des procédures de livraison requise.",
      "timeline": "Dans 48h",
      "impact": "Impact Moyen",
      "estimatedCost": null
    }
  ],
  "supplierMetrics": {
    "supplierId": "SUP-891",
    "name": "AgriMaroc Fraises",
    "qualityScore": 76.5,
    "reliability": 82,
    "coldChainIncidents": 3,
    "deliveries": {
      "total": 24,
      "onTime": 20,
      "delayed": 4
    },
    "recentIssues": [
      {
        "date": "2026-02-09T10:30:00Z",
        "issue": "Rupture chaîne du froid (camion en panne 45min)",
        "severity": "high"
      },
      {
        "date": "2026-01-21T14:00:00Z",
        "issue": "Retard de livraison (2h)",
        "severity": "medium"
      },
      {
        "date": "2026-01-07T08:00:00Z",
        "issue": "Température hors plage pendant transport",
        "severity": "high"
      }
    ]
  },
  "contacts": [
    {
      "contactId": "CTX-001",
      "name": "Fatima Zahra El Fassi",
      "role": "Directrice Magasin",
      "code": "#M3184",
      "avatarBg": "linear-gradient(135deg, #6366f1, #818cf8)",
      "initials": "FZ"
    },
    {
      "contactId": "CTX-002",
      "name": "Youssef Benkirane",
      "role": "Responsable Qualité",
      "code": "#Q1247",
      "avatarBg": "linear-gradient(135deg, #14b8a6, #2dd4bf)",
      "initials": "YB"
    }
  ],
  "timeline": [
    {
      "time": "10 Fév — 22:00",
      "title": "Alerte Critique Déclenchée",
      "description": "Taux de défauts 18% détecté — seuil critique 8% dépassé. Notification automatique envoyée au Responsable Qualité, Directeur Magasin et Directeur des Opérations.",
      "critical": true
    },
    {
      "time": "10 Fév — 18:30",
      "title": "Anomalie Température Détectée",
      "description": "Capteur réfrigérateur section fraises : 7.2°C détecté (cible: 1-4°C). Taux défauts à 11%. Avertissement envoyé au technicien maintenance.",
      "critical": false
    },
    {
      "time": "10 Fév — 12:00",
      "title": "Réception Livraison AgriMaroc",
      "description": "Nouvelle palette de fraises (120 kg) réceptionnée. Inspection qualité initiale: 92% frais. Stockage réfrigéré effectué.",
      "critical": false
    },
    {
      "time": "10 Fév — 08:00",
      "title": "Scan Matinal Normal",
      "description": "Inspection IA matinale: taux défauts 5.2%, dans les normes. Température: 3.1°C. Tous les indicateurs normaux.",
      "critical": false
    },
    {
      "time": "09 Fév — 20:00",
      "title": "Alerte Préventive Stock Bas",
      "description": "Densité stock fraises descendue à 48%. Réapprovisionnement recommandé avant ouverture. Commande passée auprès d'AgriMaroc.",
      "critical": false
    },
    {
      "time": "09 Fév — 10:30",
      "title": "Incident Rupture Chaîne du Froid",
      "description": "Rupture chaîne du froid signalée lors de la livraison AgriMaroc (camion réfrigéré en panne 45min). Lot reçu tout de même après vérification.",
      "critical": true
    },
    {
      "time": "08 Fév — 08:00",
      "title": "Contrôle Qualité Hebdomadaire",
      "description": "Inspection complète section fraises. Score qualité 88/100. Taux défauts 4.1%. Température réfrigérateur stable à 2.8°C. Aucune anomalie.",
      "critical": false
    }
  ],
  "detectionSummary": {
    "totalAnalyzed": 1247,
    "fresh": 648,
    "freshPct": 52,
    "fair": 374,
    "fairPct": 30,
    "poor": 225,
    "poorPct": 18
  },
  "thresholds": {
    "quality": {
      "excellent": 90,
      "good": 80,
      "warning": 70
    },
    "stock": {
      "excellent": 90,
      "warning": 75,
      "critical": 65
    },
    "spoilage": {
      "good": 3,
      "warning": 8,
      "critical": 15
    }
  }
} as const satisfies GetQualityDrillDownResponse;

// ---------------------------------------------------------------------------
// Per-store quality drill-down mocks (one per canonical store)
// Used by the MSW handler to serve store-specific data when navigating from
// the quality-breakdown ranking table.
// ---------------------------------------------------------------------------

export const mockGetQualityDrillDownRabatCv = {
  "spoilageTrends": {
    "storeId": "rabat-cv",
    "sectionId": "bananas",
    "currentRate": 9.8,
    "threshold": 8,
    "trend": [
      { "timestamp": "2026-02-10T07:00:00Z", "spoilageRate": 4.1, "detectionCount": 33 },
      { "timestamp": "2026-02-10T10:00:00Z", "spoilageRate": 5.8, "detectionCount": 47 },
      { "timestamp": "2026-02-10T13:00:00Z", "spoilageRate": 7.3, "detectionCount": 62 },
      { "timestamp": "2026-02-10T16:30:00Z", "spoilageRate": 8.6, "detectionCount": 78 },
      { "timestamp": "2026-02-10T19:00:00Z", "spoilageRate": 9.1, "detectionCount": 89 },
      { "timestamp": "2026-02-10T22:00:00Z", "spoilageRate": 9.8, "detectionCount": 97 }
    ],
    "qualityDistribution": { "fresh": 58, "good": 22, "fair": 12, "poor": 8 }
  },
  "detections": [
    {
      "detectionId": "DET-2026-22101",
      "timestamp": "2026-02-10T22:05:00Z",
      "imageUrl": "/assets/quality-drill-down/banana_ripe.png",
      "title": "Bananes — Décoloration Avancée (Scan 22h)",
      "description": "Brunissement sévère et taches noires sur 30% des régimes. Score 38/100. Retrait partiel déclenché.",
      "classification": "poor",
      "confidenceScore": 0.91,
      "defectCount": 3,
      "defectType": "severe_browning",
      "location": { "section": "Bananes", "shelf": "B2" }
    },
    {
      "detectionId": "DET-2026-22102",
      "timestamp": "2026-02-10T14:30:00Z",
      "imageUrl": "/assets/quality-drill-down/banana_fair.png",
      "title": "Bananes — Brunissement Modéré (Scan 14h30)",
      "description": "Taches brunes sur 15% des lots, stade avancé de maturité. Score 62/100. Rotation accélérée recommandée.",
      "classification": "fair",
      "confidenceScore": 0.84,
      "defectCount": 2,
      "defectType": "slight_browning",
      "location": { "section": "Bananes", "shelf": "B2" }
    },
    {
      "detectionId": "DET-2026-22103",
      "timestamp": "2026-02-10T07:10:00Z",
      "imageUrl": "/assets/quality-drill-down/banana_fresh.png",
      "title": "Bananes — Qualité Normale (Scan Matinal)",
      "description": "Scan matinal: couleur jaune homogène, aucun défaut visible. Score 89/100. Température 13.2°C, optimale.",
      "classification": "fresh",
      "confidenceScore": 0.93,
      "defectCount": 0,
      "defectType": null,
      "location": { "section": "Bananes", "shelf": "B2" }
    }
  ],
  "recommendations": [
    {
      "recommendationId": "REC-R-001",
      "priority": "urgent",
      "action": "Accélérer la rotation des bananes",
      "description": "Placer les lots les plus mûrs en avant-rayon pour vente immédiate. Déclencher promotion 20% pour écouler avant spoilage.",
      "timeline": "Dans 2h",
      "impact": "Impact Élevé",
      "estimatedCost": null
    },
    {
      "recommendationId": "REC-R-002",
      "priority": "urgent",
      "action": "Réapprovisionner les rayons vides",
      "description": "4 sections actuellement vides. Contacter entrepôt régional pour livraison d'urgence — délai estimé 3h.",
      "timeline": "Dans 3h",
      "impact": "Impact Critique",
      "estimatedCost": null
    },
    {
      "recommendationId": "REC-R-003",
      "priority": "medium",
      "action": "Réviser fréquence de livraison BananaMaroc",
      "description": "2 incidents de maturité excessive en transit ce mois. Demander livraisons plus petites et plus fréquentes (3x/semaine).",
      "timeline": "Dans 48h",
      "impact": "Impact Moyen",
      "estimatedCost": null
    }
  ],
  "supplierMetrics": {
    "supplierId": "SUP-334",
    "name": "BananaMaroc Distribution",
    "qualityScore": 79.2,
    "reliability": 86,
    "coldChainIncidents": 2,
    "deliveries": { "total": 18, "onTime": 15, "delayed": 3 },
    "recentIssues": [
      { "date": "2026-02-08T09:00:00Z", "issue": "Lots trop mûrs à la livraison (maturité stade 6/7)", "severity": "high" },
      { "date": "2026-01-25T11:30:00Z", "issue": "Livraison incomplète — palette manquante", "severity": "medium" }
    ]
  },
  "contacts": [
    {
      "contactId": "CTX-R-001",
      "name": "Ahmed Benani",
      "role": "Directeur Magasin",
      "code": "#M2047",
      "avatarBg": "linear-gradient(135deg, #f59e0b, #fbbf24)",
      "initials": "AB"
    },
    {
      "contactId": "CTX-R-002",
      "name": "Karim Mansouri",
      "role": "Responsable Stock",
      "code": "#S4821",
      "avatarBg": "linear-gradient(135deg, #3b82f6, #60a5fa)",
      "initials": "KM"
    }
  ],
  "timeline": [
    {
      "time": "10 Fév — 22:00",
      "title": "Alerte Spoilage Bananes Déclenchée",
      "description": "Taux spoilage 9.8% dépasse seuil de 8%. Notification envoyée au responsable stock et directeur magasin.",
      "critical": true
    },
    {
      "time": "10 Fév — 18:00",
      "title": "4ème Rayon Vide Signalé",
      "description": "Section légumes exotiques : rayon vide depuis 2h. Directeur magasin Ahmed Benani alerté. Commande urgente déclenchée.",
      "critical": true
    },
    {
      "time": "10 Fév — 14:30",
      "title": "Brunissement Détecté — Rotation Accélérée",
      "description": "Scan IA détecte brunissement modéré sur bananes. Responsable stock notifié, rotation avant-rayon lancée.",
      "critical": false
    },
    {
      "time": "10 Fév — 11:00",
      "title": "Livraison BananaMaroc Réceptionnée",
      "description": "120 kg bananes réceptionnés. Qualité à la livraison: 78/100 — lots à maturité avancée signalés au fournisseur.",
      "critical": false
    },
    {
      "time": "10 Fév — 07:00",
      "title": "Scan Matinal — État Normal",
      "description": "Inspection IA matinale: spoilage 4.1%, dans les normes. Température 13.2°C. Stock à 72%. Tous indicateurs normaux.",
      "critical": false
    }
  ],
  "detectionSummary": {
    "totalAnalyzed": 843,
    "fresh": 489,
    "freshPct": 58,
    "fair": 185,
    "fairPct": 22,
    "poor": 169,
    "poorPct": 20
  },
  "thresholds": {
    "quality": { "excellent": 90, "good": 80, "warning": 70 },
    "stock": { "excellent": 90, "warning": 75, "critical": 65 },
    "spoilage": { "good": 3, "warning": 8, "critical": 15 }
  }
} as const satisfies GetQualityDrillDownResponse;

export const mockGetQualityDrillDownMarrakechGueliz = {
  "spoilageTrends": {
    "storeId": "marrakech-gueliz",
    "sectionId": "mangoes",
    "currentRate": 4.2,
    "threshold": 8,
    "trend": [
      { "timestamp": "2026-02-10T07:00:00Z", "spoilageRate": 2.8, "detectionCount": 28 },
      { "timestamp": "2026-02-10T10:00:00Z", "spoilageRate": 3.1, "detectionCount": 31 },
      { "timestamp": "2026-02-10T13:00:00Z", "spoilageRate": 3.5, "detectionCount": 35 },
      { "timestamp": "2026-02-10T16:00:00Z", "spoilageRate": 3.8, "detectionCount": 38 },
      { "timestamp": "2026-02-10T19:00:00Z", "spoilageRate": 4.0, "detectionCount": 40 },
      { "timestamp": "2026-02-10T22:00:00Z", "spoilageRate": 4.2, "detectionCount": 42 }
    ],
    "qualityDistribution": { "fresh": 65, "good": 23, "fair": 9, "poor": 3 }
  },
  "detections": [
    {
      "detectionId": "DET-2026-33201",
      "timestamp": "2026-02-10T21:45:00Z",
      "imageUrl": "/assets/quality-drill-down/mango_fair.png",
      "title": "Mangues — Léger Brunissement (Scan 21h)",
      "description": "Quelques taches de maturation sur 8% des mangues. Score 72/100. Dans les normes, surveillance accrue recommandée.",
      "classification": "fair",
      "confidenceScore": 0.88,
      "defectCount": 1,
      "defectType": "slight_browning",
      "location": { "section": "Mangues", "shelf": "C1" }
    },
    {
      "detectionId": "DET-2026-33202",
      "timestamp": "2026-02-10T13:20:00Z",
      "imageUrl": "/assets/quality-drill-down/mango_good.png",
      "title": "Mangues — Qualité Bonne (Scan 13h)",
      "description": "Couleur et texture homogènes. Score 84/100. Maturité optimale atteinte — excellente période de vente.",
      "classification": "good",
      "confidenceScore": 0.91,
      "defectCount": 0,
      "defectType": null,
      "location": { "section": "Mangues", "shelf": "C1" }
    },
    {
      "detectionId": "DET-2026-33203",
      "timestamp": "2026-02-10T07:15:00Z",
      "imageUrl": "/assets/quality-drill-down/mango_fresh.png",
      "title": "Mangues — Excellente Qualité (Scan Matinal)",
      "description": "Scan matinal: couleur vive, fermeté parfaite. Score 92/100. Température 12°C idéale. Aucun défaut détecté.",
      "classification": "fresh",
      "confidenceScore": 0.95,
      "defectCount": 0,
      "defectType": null,
      "location": { "section": "Mangues", "shelf": "C1" }
    }
  ],
  "recommendations": [
    {
      "recommendationId": "REC-M-001",
      "priority": "medium",
      "action": "Surveiller les lots proches de la maturité maximale",
      "description": "20% des mangues atteignent la maturité maximale dans 24-48h. Programmer rotation et promotion en prévision.",
      "timeline": "Dans 24h",
      "impact": "Impact Modéré",
      "estimatedCost": null
    },
    {
      "recommendationId": "REC-M-002",
      "priority": "low",
      "action": "Maintenir température de conservation à 12-13°C",
      "description": "Configuration actuelle optimale. Vérification capteurs recommandée chaque matin pour maintenir performance.",
      "timeline": "Continu",
      "impact": "Impact Préventif",
      "estimatedCost": null
    },
    {
      "recommendationId": "REC-M-003",
      "priority": "low",
      "action": "Valoriser communication qualité en rayon",
      "description": "Afficher la provenance et le score qualité IA pour valoriser les fruits auprès des clients. Impact vente estimé +5%.",
      "timeline": "Cette semaine",
      "impact": "Impact Commercial",
      "estimatedCost": 200
    }
  ],
  "supplierMetrics": {
    "supplierId": "SUP-512",
    "name": "Fruits Exotiques Souss",
    "qualityScore": 91.4,
    "reliability": 94,
    "coldChainIncidents": 0,
    "deliveries": { "total": 21, "onTime": 20, "delayed": 1 },
    "recentIssues": [
      { "date": "2026-01-15T09:00:00Z", "issue": "Léger retard de livraison (45 min) — trafic Marrakech", "severity": "low" }
    ]
  },
  "contacts": [
    {
      "contactId": "CTX-MG-001",
      "name": "Samira Bennani",
      "role": "Directrice Magasin",
      "code": "#M1923",
      "avatarBg": "linear-gradient(135deg, #8b5cf6, #a78bfa)",
      "initials": "SB"
    },
    {
      "contactId": "CTX-MG-002",
      "name": "Omar El Idrissi",
      "role": "Responsable Qualité",
      "code": "#Q0882",
      "avatarBg": "linear-gradient(135deg, #10b981, #34d399)",
      "initials": "OE"
    }
  ],
  "timeline": [
    {
      "time": "10 Fév — 21:45",
      "title": "Surveillance Mangues — Léger Brunissement",
      "description": "Scan 21h: léger brunissement sur 8% des lots. Dans les normes. Responsable qualité informé pour surveillance.",
      "critical": false
    },
    {
      "time": "10 Fév — 16:00",
      "title": "Rotation Préventive Effectuée",
      "description": "Responsable stock procède à la rotation préventive des lots les plus anciens. Maturité optimale visée pour le lendemain.",
      "critical": false
    },
    {
      "time": "10 Fév — 12:00",
      "title": "Livraison Fruits Exotiques Souss",
      "description": "Nouvelle livraison 80 kg mangues et fruits exotiques. Qualité inspection: 93/100 — excellent lot. Mise en rayon immédiate.",
      "critical": false
    },
    {
      "time": "10 Fév — 07:00",
      "title": "Scan Matinal — Excellente Qualité",
      "description": "Inspection IA: spoilage 2.8%, bien en dessous du seuil. Température 12°C. Stock à 94%. Situation exemplaire.",
      "critical": false
    },
    {
      "time": "09 Fév — 14:00",
      "title": "Rapport Hebdomadaire — Top Performer",
      "description": "Marrakech-Guéliz classé 1ère place qualité fruits exotiques au niveau régional. Score qualité 88.5% — félicitations équipe.",
      "critical": false
    }
  ],
  "detectionSummary": {
    "totalAnalyzed": 631,
    "fresh": 410,
    "freshPct": 65,
    "fair": 145,
    "fairPct": 23,
    "poor": 76,
    "poorPct": 12
  },
  "thresholds": {
    "quality": { "excellent": 90, "good": 80, "warning": 70 },
    "stock": { "excellent": 90, "warning": 75, "critical": 65 },
    "spoilage": { "good": 3, "warning": 8, "critical": 15 }
  }
} as const satisfies GetQualityDrillDownResponse;

export const mockGetQualityDrillDownTangerMal = {
  "spoilageTrends": {
    "storeId": "tanger-mal",
    "sectionId": "grapes",
    "currentRate": 3.5,
    "threshold": 8,
    "trend": [
      { "timestamp": "2026-02-10T07:00:00Z", "spoilageRate": 2.1, "detectionCount": 22 },
      { "timestamp": "2026-02-10T10:00:00Z", "spoilageRate": 2.5, "detectionCount": 25 },
      { "timestamp": "2026-02-10T13:00:00Z", "spoilageRate": 2.9, "detectionCount": 29 },
      { "timestamp": "2026-02-10T16:00:00Z", "spoilageRate": 3.1, "detectionCount": 31 },
      { "timestamp": "2026-02-10T19:00:00Z", "spoilageRate": 3.3, "detectionCount": 33 },
      { "timestamp": "2026-02-10T22:00:00Z", "spoilageRate": 3.5, "detectionCount": 35 }
    ],
    "qualityDistribution": { "fresh": 68, "good": 21, "fair": 8, "poor": 3 }
  },
  "detections": [
    {
      "detectionId": "DET-2026-44301",
      "timestamp": "2026-02-10T21:30:00Z",
      "imageUrl": "/assets/quality-drill-down/grape_good.png",
      "title": "Raisins — Qualité Correcte (Scan 21h)",
      "description": "Grains fermes, légère déshydratation sur 6% des grappes. Score 79/100. Niveau acceptable, rotation normale.",
      "classification": "good",
      "confidenceScore": 0.89,
      "defectCount": 1,
      "defectType": "slight_dehydration",
      "location": { "section": "Raisins", "shelf": "D3" }
    },
    {
      "detectionId": "DET-2026-44302",
      "timestamp": "2026-02-10T11:00:00Z",
      "imageUrl": "/assets/quality-drill-down/grape_fresh.png",
      "title": "Raisins — Très Bonne Qualité (Scan 11h)",
      "description": "Grappes bien formées, couleur homogène. Score 88/100. Fraîcheur optimale après livraison de la veille.",
      "classification": "fresh",
      "confidenceScore": 0.94,
      "defectCount": 0,
      "defectType": null,
      "location": { "section": "Raisins", "shelf": "D3" }
    },
    {
      "detectionId": "DET-2026-44303",
      "timestamp": "2026-02-10T07:00:00Z",
      "imageUrl": "/assets/quality-drill-down/grape_fresh2.png",
      "title": "Raisins — Excellent (Scan Matinal)",
      "description": "Scan matinal post-livraison: qualité 91/100, aucun défaut. Température conservative 8°C maintenue. Stock à 92%.",
      "classification": "fresh",
      "confidenceScore": 0.97,
      "defectCount": 0,
      "defectType": null,
      "location": { "section": "Raisins", "shelf": "D3" }
    }
  ],
  "recommendations": [
    {
      "recommendationId": "REC-T-001",
      "priority": "low",
      "action": "Maintenir la fréquence de livraison actuelle",
      "description": "Livraisons BiRaisins 3x/semaine produisent des résultats optimaux. Continuer le protocole actuel sans modification.",
      "timeline": "Continu",
      "impact": "Impact Préventif",
      "estimatedCost": null
    },
    {
      "recommendationId": "REC-T-002",
      "priority": "low",
      "action": "Surveiller déshydratation en fin de journée",
      "description": "Légère tendance à la déshydratation détectée en soirée. Légère augmentation humidité section recommandée (72% → 75%).",
      "timeline": "Cette semaine",
      "impact": "Impact Modéré",
      "estimatedCost": 150
    },
    {
      "recommendationId": "REC-T-003",
      "priority": "low",
      "action": "Partager les bonnes pratiques avec le réseau",
      "description": "Protocole de conservation Tanger-Malabata est exemplaire. Documenter et partager avec les autres magasins en difficulté.",
      "timeline": "Ce mois",
      "impact": "Impact Réseau",
      "estimatedCost": null
    }
  ],
  "supplierMetrics": {
    "supplierId": "SUP-621",
    "name": "BiRaisins Nord Maroc",
    "qualityScore": 93.7,
    "reliability": 97,
    "coldChainIncidents": 0,
    "deliveries": { "total": 26, "onTime": 25, "delayed": 1 },
    "recentIssues": [
      { "date": "2026-01-10T07:30:00Z", "issue": "Léger retard (30min) — contrôle douanier port Tanger", "severity": "low" }
    ]
  },
  "contacts": [
    {
      "contactId": "CTX-TM-001",
      "name": "Youssef Tazi",
      "role": "Directeur Magasin",
      "code": "#M4512",
      "avatarBg": "linear-gradient(135deg, #0ea5e9, #38bdf8)",
      "initials": "YT"
    },
    {
      "contactId": "CTX-TM-002",
      "name": "Nadia Berrada",
      "role": "Responsable Fruits & Légumes",
      "code": "#FL3311",
      "avatarBg": "linear-gradient(135deg, #ec4899, #f472b6)",
      "initials": "NB"
    }
  ],
  "timeline": [
    {
      "time": "10 Fév — 21:30",
      "title": "Scan Soirée — Situation Normale",
      "description": "Légère déshydratation sur 6% des grappes raisins, dans les normes. Taux spoilage 3.5% — bien en dessous du seuil 8%.",
      "critical": false
    },
    {
      "time": "10 Fév — 09:00",
      "title": "Livraison BiRaisins — Top Qualité",
      "description": "Livraison 95 kg raisins blancs et rouges. Inspection qualité: 94/100 — lot excellent. Mise en rayon immédiate.",
      "critical": false
    },
    {
      "time": "10 Fév — 07:00",
      "title": "Scan Matinal — Qualité Exemplaire",
      "description": "Post-livraison: qualité 91/100. Stock à 92%. Température 8°C stable. Tous indicateurs dans la zone verte.",
      "critical": false
    },
    {
      "time": "09 Fév — 15:00",
      "title": "Formation Équipe — Protocole Conservation",
      "description": "Session formation du personnel sur les bonnes pratiques de conservation des raisins. 8 employés formés.",
      "critical": false
    },
    {
      "time": "09 Fév — 08:00",
      "title": "Audit Qualité Hebdomadaire",
      "description": "Audit qualité section fruits: score 89/100. Tanger-Malabata maintient sa position de référence régionale.",
      "critical": false
    }
  ],
  "detectionSummary": {
    "totalAnalyzed": 578,
    "fresh": 393,
    "freshPct": 68,
    "fair": 121,
    "fairPct": 21,
    "poor": 64,
    "poorPct": 11
  },
  "thresholds": {
    "quality": { "excellent": 90, "good": 80, "warning": 70 },
    "stock": { "excellent": 90, "warning": 75, "critical": 65 },
    "spoilage": { "good": 3, "warning": 8, "critical": 15 }
  }
} as const satisfies GetQualityDrillDownResponse;

export const mockGetQualityDrillDownFesMedina = {
  "spoilageTrends": {
    "storeId": "fes-medina",
    "sectionId": "mixed-fruits",
    "currentRate": 2.1,
    "threshold": 8,
    "trend": [
      { "timestamp": "2026-02-10T07:00:00Z", "spoilageRate": 1.4, "detectionCount": 14 },
      { "timestamp": "2026-02-10T10:00:00Z", "spoilageRate": 1.6, "detectionCount": 16 },
      { "timestamp": "2026-02-10T13:00:00Z", "spoilageRate": 1.8, "detectionCount": 18 },
      { "timestamp": "2026-02-10T16:00:00Z", "spoilageRate": 1.9, "detectionCount": 19 },
      { "timestamp": "2026-02-10T19:00:00Z", "spoilageRate": 2.0, "detectionCount": 20 },
      { "timestamp": "2026-02-10T22:00:00Z", "spoilageRate": 2.1, "detectionCount": 21 }
    ],
    "qualityDistribution": { "fresh": 74, "good": 18, "fair": 6, "poor": 2 }
  },
  "detections": [
    {
      "detectionId": "DET-2026-55401",
      "timestamp": "2026-02-10T21:00:00Z",
      "imageUrl": "/assets/quality-drill-down/fruits_excellent.png",
      "title": "Fruits Mixtes — Qualité Irréprochable (Scan 21h)",
      "description": "Ensemble de la section dans un état excellent. Score moyen 90/100. Température et humidité parfaitement maintenues.",
      "classification": "fresh",
      "confidenceScore": 0.96,
      "defectCount": 0,
      "defectType": null,
      "location": { "section": "Fruits Mixtes", "shelf": "E1" }
    },
    {
      "detectionId": "DET-2026-55402",
      "timestamp": "2026-02-10T13:00:00Z",
      "imageUrl": "/assets/quality-drill-down/fruits_good.png",
      "title": "Poires — Très Bonne Qualité (Scan 13h)",
      "description": "Poires fermes, couleur homogène, aucun défaut. Score 88/100. Maturité idéale pour vente.",
      "classification": "fresh",
      "confidenceScore": 0.94,
      "defectCount": 0,
      "defectType": null,
      "location": { "section": "Poires", "shelf": "E2" }
    },
    {
      "detectionId": "DET-2026-55403",
      "timestamp": "2026-02-10T07:05:00Z",
      "imageUrl": "/assets/quality-drill-down/pommes_fresh.png",
      "title": "Pommes — Qualité Premium (Scan Matinal)",
      "description": "Pommes import: fermeté 9.2/10, couleur uniforme. Score 94/100. Lot premium certifié. Affichage en rayon valorisé.",
      "classification": "fresh",
      "confidenceScore": 0.98,
      "defectCount": 0,
      "defectType": null,
      "location": { "section": "Pommes", "shelf": "E3" }
    }
  ],
  "recommendations": [
    {
      "recommendationId": "REC-F-001",
      "priority": "low",
      "action": "Documenter et partager les protocoles de conservation",
      "description": "Les pratiques Fès-Médina (rotation 6h, température ±0.3°C) sont les plus performantes du réseau. Créer un guide diffusable.",
      "timeline": "Ce mois",
      "impact": "Impact Réseau",
      "estimatedCost": null
    },
    {
      "recommendationId": "REC-F-002",
      "priority": "low",
      "action": "Programme de formation inter-magasins",
      "description": "Inviter les responsables qualité de Rabat-CV et Casa-Plage en visite d'observation pour partage de bonnes pratiques.",
      "timeline": "Ce mois",
      "impact": "Impact Réseau",
      "estimatedCost": 500
    },
    {
      "recommendationId": "REC-F-003",
      "priority": "low",
      "action": "Évaluer l'élargissement de la gamme fruits premium",
      "description": "Performance de vente des fruits premium +18% vs gamme standard. Étudier l'extension de cette offre à d'autres sections.",
      "timeline": "Ce trimestre",
      "impact": "Impact Commercial",
      "estimatedCost": null
    }
  ],
  "supplierMetrics": {
    "supplierId": "SUP-714",
    "name": "Coopérative Atlas Fruits",
    "qualityScore": 96.2,
    "reliability": 98,
    "coldChainIncidents": 0,
    "deliveries": { "total": 29, "onTime": 29, "delayed": 0 },
    "recentIssues": []
  },
  "contacts": [
    {
      "contactId": "CTX-FM-001",
      "name": "Mehdi Alaoui",
      "role": "Directeur Magasin",
      "code": "#M5673",
      "avatarBg": "linear-gradient(135deg, #10b981, #34d399)",
      "initials": "MA"
    },
    {
      "contactId": "CTX-FM-002",
      "name": "Leila Ouazzani",
      "role": "Chef de Rayon Fruits",
      "code": "#R2241",
      "avatarBg": "linear-gradient(135deg, #f59e0b, #fbbf24)",
      "initials": "LO"
    }
  ],
  "timeline": [
    {
      "time": "10 Fév — 21:00",
      "title": "Scan Soirée — Qualité Irréprochable",
      "description": "Fin de journée: aucune anomalie détectée. Spoilage 2.1%, température stable. Fès-Médina maintient son leadership qualité.",
      "critical": false
    },
    {
      "time": "10 Fév — 15:00",
      "title": "Livraison Coopérative Atlas — Lots Premium",
      "description": "Livraison 150 kg fruits mixtes (pommes, poires, agrumes). Qualité: 97/100 — meilleur lot du mois. Mise en rayon valorisée.",
      "critical": false
    },
    {
      "time": "10 Fév — 07:00",
      "title": "Scan Matinal — Performance Top Réseau",
      "description": "Spoilage 1.4%, le plus bas du réseau. Température ±0.3°C de la cible. Stock 96%. Indicateurs exemplaires.",
      "critical": false
    },
    {
      "time": "09 Fév — 16:00",
      "title": "Trophée Qualité — Région Fès-Meknès",
      "description": "Fès-Médina reçoit la distinction régionale qualité pour le mois de janvier 2026. Score cumulé 92.8%.",
      "critical": false
    },
    {
      "time": "09 Fév — 09:00",
      "title": "Audit Fournisseur Coopérative Atlas",
      "description": "Visite d'audit annuel fournisseur: 0 incident chaîne du froid sur 12 mois. Renouvellement contrat prioritaire confirmé.",
      "critical": false
    }
  ],
  "detectionSummary": {
    "totalAnalyzed": 421,
    "fresh": 311,
    "freshPct": 74,
    "fair": 76,
    "fairPct": 18,
    "poor": 34,
    "poorPct": 8
  },
  "thresholds": {
    "quality": { "excellent": 90, "good": 80, "warning": 70 },
    "stock": { "excellent": 90, "warning": 75, "critical": 65 },
    "spoilage": { "good": 3, "warning": 8, "critical": 15 }
  }
} as const satisfies GetQualityDrillDownResponse;

export const mockGetQualityDrillDownAgadirMarina = {
  "spoilageTrends": {
    "storeId": "agadir-marina",
    "sectionId": "citrus",
    "currentRate": 0.9,
    "threshold": 8,
    "trend": [
      { "timestamp": "2026-02-10T07:00:00Z", "spoilageRate": 0.5, "detectionCount": 5 },
      { "timestamp": "2026-02-10T10:00:00Z", "spoilageRate": 0.6, "detectionCount": 6 },
      { "timestamp": "2026-02-10T13:00:00Z", "spoilageRate": 0.7, "detectionCount": 7 },
      { "timestamp": "2026-02-10T16:00:00Z", "spoilageRate": 0.8, "detectionCount": 8 },
      { "timestamp": "2026-02-10T19:00:00Z", "spoilageRate": 0.8, "detectionCount": 8 },
      { "timestamp": "2026-02-10T22:00:00Z", "spoilageRate": 0.9, "detectionCount": 9 }
    ],
    "qualityDistribution": { "fresh": 82, "good": 12, "fair": 4, "poor": 2 }
  },
  "detections": [
    {
      "detectionId": "DET-2026-66501",
      "timestamp": "2026-02-10T21:00:00Z",
      "imageUrl": "/assets/quality-drill-down/citrus_premium.png",
      "title": "Agrumes — Qualité Exceptionnelle (Scan 21h)",
      "description": "Oranges et clémentines: fermeté 9.8/10, couleur vive uniforme. Score 97/100. Meilleure qualité du réseau ce jour.",
      "classification": "fresh",
      "confidenceScore": 0.99,
      "defectCount": 0,
      "defectType": null,
      "location": { "section": "Agrumes", "shelf": "F1" }
    },
    {
      "detectionId": "DET-2026-66502",
      "timestamp": "2026-02-10T13:00:00Z",
      "imageUrl": "/assets/quality-drill-down/citrus_excellent.png",
      "title": "Clémentines — Score Parfait (Scan 13h)",
      "description": "Lot clémentines Souss: calibre uniforme 62-68mm, taux sucre optimal 11.2 Brix. Score 96/100. Lot conseillé mise en avant.",
      "classification": "fresh",
      "confidenceScore": 0.98,
      "defectCount": 0,
      "defectType": null,
      "location": { "section": "Clémentines", "shelf": "F2" }
    },
    {
      "detectionId": "DET-2026-66503",
      "timestamp": "2026-02-10T07:00:00Z",
      "imageUrl": "/assets/quality-drill-down/citrus_fresh.png",
      "title": "Agrumes — Ouverture Jour (Scan 07h)",
      "description": "Scan d'ouverture: 100% du stock en état frais ou excellent. Score moyen 95/100. Conditions de conservation parfaites.",
      "classification": "fresh",
      "confidenceScore": 0.99,
      "defectCount": 0,
      "defectType": null,
      "location": { "section": "Agrumes", "shelf": "F1" }
    }
  ],
  "recommendations": [
    {
      "recommendationId": "REC-A-001",
      "priority": "low",
      "action": "Certifier le protocole de stockage agrumes comme standard réseau",
      "description": "Technique de stockage à humidité contrôlée 85-90% et rotation 4h est la plus efficace du réseau. Soumettre au comité qualité.",
      "timeline": "Ce mois",
      "impact": "Impact Réseau",
      "estimatedCost": null
    },
    {
      "recommendationId": "REC-A-002",
      "priority": "low",
      "action": "Étendre la gamme agrumes Souss — premium",
      "description": "Demande clients pour agrumes Souss premium +26% ce mois. Étudier augmentation des commandes auprès d'AgriSouss.",
      "timeline": "Ce mois",
      "impact": "Impact Commercial",
      "estimatedCost": null
    },
    {
      "recommendationId": "REC-A-003",
      "priority": "low",
      "action": "Proposer Agadir Marina comme site de formation national",
      "description": "Résultats IA et pratiques opérationnelles sont au niveau national. Proposer la direction comme formateurs pour le réseau Marjane.",
      "timeline": "Ce trimestre",
      "impact": "Impact Stratégique",
      "estimatedCost": null
    }
  ],
  "supplierMetrics": {
    "supplierId": "SUP-833",
    "name": "AgriSouss Premium",
    "qualityScore": 97.8,
    "reliability": 99,
    "coldChainIncidents": 0,
    "deliveries": { "total": 31, "onTime": 31, "delayed": 0 },
    "recentIssues": []
  },
  "contacts": [
    {
      "contactId": "CTX-AM-001",
      "name": "Hassan Idrissi",
      "role": "Directeur Magasin",
      "code": "#M6842",
      "avatarBg": "linear-gradient(135deg, #f97316, #fb923c)",
      "initials": "HI"
    },
    {
      "contactId": "CTX-AM-002",
      "name": "Zineb Fassi-Fihri",
      "role": "Responsable Qualité & Innovation",
      "code": "#QI7701",
      "avatarBg": "linear-gradient(135deg, #6366f1, #818cf8)",
      "initials": "ZF"
    }
  ],
  "timeline": [
    {
      "time": "10 Fév — 21:00",
      "title": "Scan Soirée — Meilleur Score Réseau",
      "description": "Score qualité temps réel: 95.8/100 — 1ère place réseau pour le 14ème jour consécutif. Spoilage 0.9%, record du mois.",
      "critical": false
    },
    {
      "time": "10 Fév — 14:00",
      "title": "Livraison AgriSouss — Lot d'Exception",
      "description": "200 kg agrumes Souss (oranges Navel + clémentines). Inspection: 98/100 — lot exceptionnellement calibré. Mise en avant VIP.",
      "critical": false
    },
    {
      "time": "10 Fév — 07:00",
      "title": "Ouverture — 100% Stock Frais",
      "description": "Scan d'ouverture: totalité du stock en état frais/excellent. Densité 96%. Température 7°C ±0.2°C. Conditions parfaites.",
      "critical": false
    },
    {
      "time": "09 Fév — 16:00",
      "title": "Visite Direction Régionale",
      "description": "Directeur régional Souss-Massa en visite. Présentation des méthodes conservation. Décision: Agadir Marina = référence nationale.",
      "critical": false
    },
    {
      "time": "09 Fév — 08:00",
      "title": "Certification ISO Qualité Fruits Renouvelée",
      "description": "Audit ISO 22000 réussi avec 0 non-conformité. 3ème renouvellement consécutif. Agadir Marina: seul magasin triple certifié réseau.",
      "critical": false
    }
  ],
  "detectionSummary": {
    "totalAnalyzed": 312,
    "fresh": 256,
    "freshPct": 82,
    "fair": 37,
    "fairPct": 12,
    "poor": 19,
    "poorPct": 6
  },
  "thresholds": {
    "quality": { "excellent": 90, "good": 80, "warning": 70 },
    "stock": { "excellent": 90, "warning": 75, "critical": 65 },
    "spoilage": { "good": 3, "warning": 8, "critical": 15 }
  }
} as const satisfies GetQualityDrillDownResponse;

export const mockGetRegionalOverview = {
  "kpis": {
    "avgQuality": {
      "value": 84.6,
      "trend": "up",
      "trendValue": 1.8
    },
    "avgStock": {
      "value": 87.2,
      "trend": "up",
      "trendValue": 0.5
    },
    "openAlerts": {
      "count": 12,
      "trend": "down",
      "trendValue": -3
    },
    "spoilageRate": {
      "value": 4.1,
      "trend": "down",
      "trendValue": -0.7
    }
  },
  "regions": [
    {
      "regionId": "casablanca-settat",
      "name": "Grand Casablanca-Settat",
      "status": "excellent",
      "storeCount": 7,
      "metrics": {
        "quality": 91.2,
        "stock": 92.5,
        "spoilage": 2.1
      },
      "radarMetrics": {
        "quality": 91,
        "stock": 92,
        "reactivity": 88,
        "trend": 85,
        "freshness": 90
      }
    },
    {
      "regionId": "rabat-sale-kenitra",
      "name": "Rabat-Salé-Kénitra",
      "status": "attention",
      "storeCount": 5,
      "metrics": {
        "quality": 78.4,
        "stock": 81,
        "spoilage": 6.2
      },
      "radarMetrics": {
        "quality": 78,
        "stock": 81,
        "reactivity": 70,
        "trend": 72,
        "freshness": 76
      }
    },
    {
      "regionId": "tanger-tetouan",
      "name": "Tanger-Tétouan-Al Hoceïma",
      "status": "good",
      "storeCount": 4,
      "metrics": {
        "quality": 85.7,
        "stock": 88.3,
        "spoilage": 3.9
      },
      "radarMetrics": {
        "quality": 86,
        "stock": 88,
        "reactivity": 82,
        "trend": 84,
        "freshness": 85
      }
    },
    {
      "regionId": "marrakech-safi",
      "name": "Marrakech-Safi",
      "status": "excellent",
      "storeCount": 3,
      "metrics": {
        "quality": 89.3,
        "stock": 90.1,
        "spoilage": 2.8
      },
      "radarMetrics": {
        "quality": 89,
        "stock": 90,
        "reactivity": 86,
        "trend": 88,
        "freshness": 88
      }
    },
    {
      "regionId": "fes-meknes",
      "name": "Fès-Meknès",
      "status": "good",
      "storeCount": 3,
      "metrics": {
        "quality": 83.1,
        "stock": 85.8,
        "spoilage": 4.5
      },
      "radarMetrics": {
        "quality": 83,
        "stock": 86,
        "reactivity": 78,
        "trend": 80,
        "freshness": 82
      }
    },
    {
      "regionId": "souss-massa",
      "name": "Souss-Massa (Agadir)",
      "status": "good",
      "storeCount": 2,
      "metrics": {
        "quality": 86.9,
        "stock": 89.4,
        "spoilage": 3.4
      },
      "radarMetrics": {
        "quality": 87,
        "stock": 89,
        "reactivity": 84,
        "trend": 86,
        "freshness": 87
      }
    }
  ],
  "ranking": [
    {
      "regionId": "casablanca-settat",
      "name": "Grand Casablanca-Settat",
      "rank": 1,
      "qualityScore": 91.2,
      "storeCount": 7,
      "spoilage": 2.1
    },
    {
      "regionId": "marrakech-safi",
      "name": "Marrakech-Safi",
      "rank": 2,
      "qualityScore": 89.3,
      "storeCount": 3,
      "spoilage": 2.8
    },
    {
      "regionId": "souss-massa",
      "name": "Souss-Massa",
      "rank": 3,
      "qualityScore": 86.9,
      "storeCount": 2,
      "spoilage": 3.4
    },
    {
      "regionId": "tanger-tetouan",
      "name": "Tanger-Tétouan",
      "rank": 4,
      "qualityScore": 85.7,
      "storeCount": 4,
      "spoilage": 3.9
    },
    {
      "regionId": "fes-meknes",
      "name": "Fès-Meknès",
      "rank": 5,
      "qualityScore": 83.1,
      "storeCount": 3,
      "spoilage": 4.5
    },
    {
      "regionId": "rabat-sale-kenitra",
      "name": "Rabat-Salé-Kénitra",
      "rank": 6,
      "qualityScore": 78.4,
      "storeCount": 5,
      "spoilage": 6.2
    }
  ],
  "qualityTrends": [
    {
      "regionId": "casablanca-settat",
      "regionName": "Casablanca",
      "color": "#0891B2",
      "data": [
        {
          "month": "2025-09",
          "qualityScore": 88
        },
        {
          "month": "2025-10",
          "qualityScore": 89
        },
        {
          "month": "2025-11",
          "qualityScore": 89.5
        },
        {
          "month": "2025-12",
          "qualityScore": 90
        },
        {
          "month": "2026-01",
          "qualityScore": 90.8
        },
        {
          "month": "2026-02",
          "qualityScore": 91.2
        }
      ]
    },
    {
      "regionId": "rabat-sale-kenitra",
      "regionName": "Rabat",
      "color": "#F59E0B",
      "data": [
        {
          "month": "2025-09",
          "qualityScore": 82
        },
        {
          "month": "2025-10",
          "qualityScore": 81
        },
        {
          "month": "2025-11",
          "qualityScore": 80
        },
        {
          "month": "2025-12",
          "qualityScore": 79
        },
        {
          "month": "2026-01",
          "qualityScore": 78.5
        },
        {
          "month": "2026-02",
          "qualityScore": 78.4
        }
      ]
    },
    {
      "regionId": "tanger-tetouan",
      "regionName": "Tanger",
      "color": "#10B981",
      "data": [
        {
          "month": "2025-09",
          "qualityScore": 83
        },
        {
          "month": "2025-10",
          "qualityScore": 83.5
        },
        {
          "month": "2025-11",
          "qualityScore": 84
        },
        {
          "month": "2025-12",
          "qualityScore": 85
        },
        {
          "month": "2026-01",
          "qualityScore": 85.5
        },
        {
          "month": "2026-02",
          "qualityScore": 85.7
        }
      ]
    },
    {
      "regionId": "marrakech-safi",
      "regionName": "Marrakech",
      "color": "#8B5CF6",
      "data": [
        {
          "month": "2025-09",
          "qualityScore": 86
        },
        {
          "month": "2025-10",
          "qualityScore": 87
        },
        {
          "month": "2025-11",
          "qualityScore": 87.5
        },
        {
          "month": "2025-12",
          "qualityScore": 88
        },
        {
          "month": "2026-01",
          "qualityScore": 88.8
        },
        {
          "month": "2026-02",
          "qualityScore": 89.3
        }
      ]
    }
  ],
  "recentAlerts": [
    {
      "alertId": "RA-001",
      "severity": "critical",
      "storeName": "Rabat Centre-ville",
      "region": "Rabat-Salé-Kénitra",
      "title": "Stock critique bananes",
      "detail": "Densité 58% · Sous le seuil critique 65%",
      "timeAgo": "12min"
    },
    {
      "alertId": "RA-002",
      "severity": "critical",
      "storeName": "Casablanca Plage",
      "region": "Grand Casablanca-Settat",
      "title": "Détérioration fraises 18%",
      "detail": "Taux en accélération · Enquête fournisseur requise",
      "timeAgo": "45min"
    },
    {
      "alertId": "RA-003",
      "severity": "warning",
      "storeName": "Tanger",
      "region": "Tanger-Tétouan",
      "title": "Qualité mangues en baisse",
      "detail": "Score passé de 88% à 79% en 48h",
      "timeAgo": "2h"
    },
    {
      "alertId": "RA-004",
      "severity": "info",
      "storeName": "Agadir",
      "region": "Souss-Massa",
      "title": "Livraison retardée agrumes",
      "detail": "Fournisseur CitrusPlus · Retard 3h estimé",
      "timeAgo": "4h"
    },
    {
      "alertId": "RA-005",
      "severity": "info",
      "storeName": "Fès",
      "region": "Fès-Meknès",
      "title": "Nouveau fournisseur pommes activé",
      "detail": "FruitNord (#P789) · Première livraison demain",
      "timeAgo": "6h"
    }
  ],
  "lastUpdated": "2026-03-03T10:30:00Z"
} as const satisfies GetRegionalOverviewResponse;

export const mockGetStorePerformance = {
  "kpis": {
    "avgScore": 86.1,
    "aboveTarget": {
      "count": 16,
      "total": 24
    },
    "avgReactivity": {
      "value": 14,
      "unit": "min"
    },
    "declining": 3,
    "improving": 9
  },
  "stores": [
    {
      "rank": 1,
      "storeId": "casa-ain-diab",
      "name": "Marjane Aïn Diab",
      "region": "Casablanca",
      "metrics": {
        "quality": 94.2,
        "stock": 96.1,
        "freshness": 93.8,
        "spoilage": 1.4
      },
      "trend": {
        "direction": "up",
        "value": 2.1
      }
    },
    {
      "rank": 2,
      "storeId": "marrakech-menara",
      "name": "Marjane Ménara",
      "region": "Marrakech",
      "metrics": {
        "quality": 92.8,
        "stock": 91.5,
        "freshness": 91.2,
        "spoilage": 1.9
      },
      "trend": {
        "direction": "up",
        "value": 1.5
      }
    },
    {
      "rank": 3,
      "storeId": "casa-derb-sultan",
      "name": "Marjane Derb Sultan",
      "region": "Casablanca",
      "metrics": {
        "quality": 91.5,
        "stock": 89.2,
        "freshness": 90.8,
        "spoilage": 2.2
      },
      "trend": {
        "direction": "up",
        "value": 0.8
      }
    },
    {
      "rank": 4,
      "storeId": "marrakech-gueliz",
      "name": "Marjane Guéliz",
      "region": "Marrakech",
      "metrics": {
        "quality": 88.4,
        "stock": 91.8,
        "freshness": 87.6,
        "spoilage": 2.8
      },
      "trend": {
        "direction": "up",
        "value": 1.2
      }
    },
    {
      "rank": 5,
      "storeId": "tanger-city-mall",
      "name": "Marjane Tanger City Mall",
      "region": "Tanger",
      "metrics": {
        "quality": 87.1,
        "stock": 88.9,
        "freshness": 86.5,
        "spoilage": 3.1
      },
      "trend": {
        "direction": "flat",
        "value": 0
      }
    },
    {
      "rank": 6,
      "storeId": "agadir-founty",
      "name": "Marjane Founty",
      "region": "Agadir",
      "metrics": {
        "quality": 86.3,
        "stock": 90.2,
        "freshness": 85.9,
        "spoilage": 3.4
      },
      "trend": {
        "direction": "up",
        "value": 0.4
      }
    },
    {
      "rank": 7,
      "storeId": "fes-saiss",
      "name": "Marjane Fès Saïss",
      "region": "Fès",
      "metrics": {
        "quality": 84.6,
        "stock": 86.1,
        "freshness": 83.8,
        "spoilage": 4.2
      },
      "trend": {
        "direction": "down",
        "value": -0.5
      }
    },
    {
      "rank": 8,
      "storeId": "rabat-hay-riad",
      "name": "Marjane Hay Riad",
      "region": "Rabat",
      "metrics": {
        "quality": 83.9,
        "stock": 85.4,
        "freshness": 82.7,
        "spoilage": 5.1
      },
      "trend": {
        "direction": "down",
        "value": -1.2
      }
    },
    {
      "rank": 9,
      "storeId": "rabat-centre",
      "name": "Marjane Rabat Centre",
      "region": "Rabat",
      "metrics": {
        "quality": 76.8,
        "stock": 78.2,
        "freshness": 74.5,
        "spoilage": 7.3
      },
      "trend": {
        "direction": "down",
        "value": -2.8
      }
    },
    {
      "rank": 10,
      "storeId": "kenitra",
      "name": "Marjane Kénitra",
      "region": "Kénitra",
      "metrics": {
        "quality": 74.2,
        "stock": 76.9,
        "freshness": 71.8,
        "spoilage": 8.1
      },
      "trend": {
        "direction": "down",
        "value": -3.4
      }
    }
  ],
  "distribution": {
    "excellent": 5,
    "good": 11,
    "attention": 6,
    "critical": 2
  },
  "comparison": {
    "top5": {
      "quality": 92.4,
      "stock": 93.5,
      "freshness": 92.1,
      "reactivity": 91
    },
    "bottom5": {
      "quality": 75.2,
      "stock": 77.1,
      "freshness": 73.8,
      "reactivity": 68
    }
  },
  "topPerformers": [
    {
      "rank": 1,
      "storeId": "casa-ain-diab",
      "name": "Marjane Aïn Diab",
      "region": "Casablanca",
      "score": 94.2,
      "detail": "+2.1% ce mois · Meilleur score stock"
    },
    {
      "rank": 2,
      "storeId": "marrakech-menara",
      "name": "Marjane Ménara",
      "region": "Marrakech",
      "score": 92.8,
      "detail": "+1.5% ce mois · Réactivité 8 min"
    },
    {
      "rank": 3,
      "storeId": "casa-derb-sultan",
      "name": "Marjane Derb Sultan",
      "region": "Casablanca",
      "score": 91.5,
      "detail": "Progression constante 3 mois"
    }
  ],
  "bottomPerformers": [
    {
      "rank": 24,
      "storeId": "kenitra",
      "name": "Marjane Kénitra",
      "region": "Kénitra",
      "score": 74.2,
      "detail": "−3.4% ce mois · Spoilage 8.1% critique"
    },
    {
      "rank": 23,
      "storeId": "rabat-centre",
      "name": "Marjane Rabat Centre",
      "region": "Rabat",
      "score": 76.8,
      "detail": "−2.8% ce mois · Stock en chute"
    },
    {
      "rank": 22,
      "storeId": "rabat-hay-riad",
      "name": "Marjane Hay Riad",
      "region": "Rabat",
      "score": 83.9,
      "detail": "−1.2% ce mois · Réactivité lente 28 min"
    }
  ],
  "lastUpdated": "2026-03-03T10:30:00Z"
} as const satisfies GetStorePerformanceResponse;

export const mockGetAlertManagement = {
  "stats": {
    "critical": 2,
    "high": 2,
    "medium": 1,
    "low": 1,
    "resolvedToday": 1,
    "total": 6
  },
  "alerts": [
    {
      "alertId": "AM-001",
      "alertType": "quality_degradation",
      "severity": "critical",
      "title": "Taux de Pourriture Fraises 18%",
      "description": "Détection IA : taux de défauts 18% sur lot fraises. Seuil critique (8%) dépassé. Réfrigération défaillante détectée.",
      "location": "Casa Blanca Plage · Section Fraises A3",
      "storeId": "casa-plage",
      "category": "Fraises",
      "impact": {
        "amount": 2800,
        "currency": "MAD",
        "period": "par jour"
      },
      "manager": {
        "name": "Fatima Zahra El Fassi",
        "code": "#M3184"
      },
      "metrics": [
        {
          "label": "Taux Défauts",
          "value": "18%",
          "icon": "bug_report"
        },
        {
          "label": "Score Qualité",
          "value": "62/100",
          "icon": "grade"
        },
        {
          "label": "Confiance IA",
          "value": "94.2%",
          "icon": "psychology"
        },
        {
          "label": "Lot Concerné",
          "value": "LOT-0226-A",
          "icon": "inventory_2"
        }
      ],
      "detectedAt": "2026-03-03T04:15:00Z",
      "timeAgo": "il y a 6h15",
      "read": false,
      "status": "active",
      "assignee": null,
      "actions": [
        "view_details",
        "mark_resolved",
        "assign_team",
        "notify"
      ]
    },
    {
      "alertId": "AM-002",
      "alertType": "empty_shelf",
      "severity": "critical",
      "title": "Rayons Vides Bananes — Densité 60%",
      "description": "Section bananes : densité 60% (seuil critique 40%). 5 sous-sections vides. Réapprovisionnement en cours.",
      "location": "Rabat Centre Ville · Section Bananes B3",
      "storeId": "rabat-cv",
      "category": "Bananes",
      "impact": {
        "amount": 4500,
        "currency": "MAD",
        "period": "par jour"
      },
      "manager": {
        "name": "Ahmed Benani",
        "code": "#M2047"
      },
      "metrics": [
        {
          "label": "Densité Stock",
          "value": "60%",
          "icon": "inventory_2"
        },
        {
          "label": "Sections Vides",
          "value": "5 / 12",
          "icon": "shelves"
        },
        {
          "label": "ETA Réappro",
          "value": "2h",
          "icon": "local_shipping"
        },
        {
          "label": "Ventes Perdues",
          "value": "~150 MAD/h",
          "icon": "trending_down"
        }
      ],
      "detectedAt": "2026-03-03T05:30:00Z",
      "timeAgo": "il y a 5h",
      "read": false,
      "status": "in_progress",
      "assignee": "Ahmed Benani",
      "actions": [
        "view_details",
        "mark_resolved"
      ]
    },
    {
      "alertId": "AM-003",
      "alertType": "high_defects",
      "severity": "high",
      "title": "Taux Défauts Élevé — Fruits Mixtes",
      "description": "Taux de défauts 12.3% sur fruits mixtes lot LOT-0226-B. Seuil warning (10%) dépassé.",
      "location": "Tanger Mall · Section Fruits Mixtes",
      "storeId": "tanger-mal",
      "category": "Fruits Mixtes",
      "impact": {
        "amount": 1200,
        "currency": "MAD",
        "period": "par jour"
      },
      "manager": {
        "name": "Youssef Tazi",
        "code": "#M4512"
      },
      "metrics": [
        {
          "label": "Taux Défauts",
          "value": "12.3%",
          "icon": "bug_report"
        },
        {
          "label": "Unités Affectées",
          "value": "87",
          "icon": "inventory_2"
        },
        {
          "label": "Confiance IA",
          "value": "91.4%",
          "icon": "psychology"
        },
        {
          "label": "Durée Alerte",
          "value": "8h",
          "icon": "schedule"
        }
      ],
      "detectedAt": "2026-03-03T02:00:00Z",
      "timeAgo": "il y a 8h30",
      "read": true,
      "status": "acknowledged",
      "assignee": "Équipe Qualité",
      "actions": [
        "view_details",
        "mark_resolved",
        "escalate"
      ]
    },
    {
      "alertId": "AM-004",
      "alertType": "empty_shelf",
      "severity": "high",
      "title": "Stock Raisins Critique — Densité 35%",
      "description": "Densité section raisins à 35%, sous le seuil d'alerte (40%). Commande fournisseur non reçue.",
      "location": "Fès Médina · Section Raisins",
      "storeId": "fes-medina",
      "category": "Raisins",
      "impact": {
        "amount": 900,
        "currency": "MAD",
        "period": "par jour"
      },
      "manager": {
        "name": "Mehdi Alaoui",
        "code": "#M5673"
      },
      "metrics": [
        {
          "label": "Densité Stock",
          "value": "35%",
          "icon": "inventory_2"
        },
        {
          "label": "Sections Vides",
          "value": "3 / 8",
          "icon": "shelves"
        },
        {
          "label": "Commande",
          "value": "En retard",
          "icon": "local_shipping"
        },
        {
          "label": "Rupture dans",
          "value": "~4h",
          "icon": "trending_down"
        }
      ],
      "detectedAt": "2026-03-03T07:00:00Z",
      "timeAgo": "il y a 3h30",
      "read": false,
      "status": "active",
      "assignee": null,
      "actions": [
        "view_details",
        "mark_resolved",
        "assign_team",
        "notify"
      ]
    },
    {
      "alertId": "AM-005",
      "alertType": "ai_confidence",
      "severity": "medium",
      "title": "Confiance IA 78.4% — Section Fraises",
      "description": "Score confiance caméra section fraises : 78.4% (seuil 85%). Calibration recommandée pour maintenir la fiabilité de détection.",
      "location": "Casa Blanca Plage · Caméra Section Fraises",
      "storeId": "casa-plage",
      "category": "Système IA",
      "manager": {
        "name": "Fatima Zahra El Fassi",
        "code": "#M3184"
      },
      "metrics": [
        {
          "label": "Confiance IA",
          "value": "78.4%",
          "icon": "psychology"
        },
        {
          "label": "Seuil Cible",
          "value": "85%",
          "icon": "adjust"
        },
        {
          "label": "Caméras Affectées",
          "value": "1 / 4",
          "icon": "videocam"
        },
        {
          "label": "Dernière calib.",
          "value": "15 jours",
          "icon": "schedule"
        }
      ],
      "detectedAt": "2026-03-03T08:00:00Z",
      "timeAgo": "il y a 2h30",
      "read": true,
      "status": "active",
      "assignee": null,
      "actions": [
        "view_details",
        "mark_resolved"
      ]
    },
    {
      "alertId": "AM-006",
      "alertType": "improvement",
      "severity": "low",
      "title": "Amélioration Qualité Agrumes +12%",
      "description": "Section agrumes : amélioration +12% suite au protocole de rotation 4h. Résultat des bonnes pratiques déployées.",
      "location": "Agadir Marina · Section Agrumes",
      "storeId": "agadir-marina",
      "category": "Agrumes",
      "impact": {
        "amount": 1200,
        "currency": "MAD",
        "period": "par semaine"
      },
      "manager": {
        "name": "Hassan Idrissi",
        "code": "#M6842"
      },
      "metrics": [
        {
          "label": "Amélioration",
          "value": "+12%",
          "icon": "trending_up"
        },
        {
          "label": "Score Qualité",
          "value": "94/100",
          "icon": "grade"
        },
        {
          "label": "Stock Sain",
          "value": "97.8%",
          "icon": "check_circle"
        },
        {
          "label": "Économies",
          "value": "+1 200 MAD",
          "icon": "savings"
        }
      ],
      "detectedAt": "2026-03-03T09:00:00Z",
      "timeAgo": "il y a 1h30",
      "read": false,
      "status": "resolved",
      "assignee": null,
      "actions": [
        "view_details",
        "share"
      ]
    }
  ],
  "notificationSettings": {
    "email": {
      "critical": true,
      "high": true,
      "dailySummary": true
    },
    "sms": {
      "critical": true,
      "afterHours": true
    },
    "push": {
      "all": true,
      "sound": true
    }
  }
} as const satisfies GetAlertManagementResponse;

export const mockGetManagerPerformance = {
  "kpis": {
    "avgResponseTime": {
      "value": 47,
      "unit": "min",
      "change": -12,
      "changePeriod": "vs Jan"
    },
    "proactiveRatio": {
      "proactive": 62,
      "reactive": 38
    },
    "aiAdoption": {
      "adopted": 4,
      "total": 8
    },
    "bestPracticesShared": 2
  },
  "managers": [
    {
      "rank": 1,
      "managerId": "M4521",
      "name": "Rachid Amine",
      "store": "Agadir Founty",
      "code": "#M4521",
      "metrics": {
        "responseTime": {
          "value": 22,
          "unit": "min",
          "badge": "⚡ Plus rapide"
        },
        "quality": {
          "value": 91.8,
          "change": 3.2
        },
        "density": {
          "value": 96,
          "change": 15
        },
        "emptyAlerts": {
          "value": 0,
          "period": "par semaine"
        },
        "proactive": {
          "value": 91,
          "unit": "%"
        }
      },
      "evidence": "Mise en place du protocole de rotation 4h qui a transformé la gestion des stocks. Zéro alerte rayon vide depuis 6 semaines.",
      "badges": [
        "🏆 Meilleur score",
        "⚡ Plus rapide",
        "📊 Best practice"
      ]
    },
    {
      "rank": 2,
      "managerId": "M2287",
      "name": "Fatima Zahra El Idrissi",
      "store": "Rabat Centre",
      "code": "#M2287",
      "metrics": {
        "responseTime": {
          "value": 34,
          "unit": "min",
          "badge": null
        },
        "quality": {
          "value": 89.4,
          "change": 2.1
        },
        "density": {
          "value": 84,
          "change": 4
        },
        "emptyAlerts": {
          "value": 0.5,
          "period": "par semaine"
        },
        "proactive": {
          "value": 78,
          "unit": "%"
        }
      },
      "evidence": "Optimisation des horaires de livraison livraison décalée de 08h à 11h. Réduction significative des ruptures.",
      "badges": [
        "📦 Meilleure logistique"
      ]
    },
    {
      "rank": 3,
      "managerId": "M1135",
      "name": "Youssef Benali",
      "store": "Casa Plage",
      "code": "#M1135",
      "metrics": {
        "responseTime": {
          "value": 41,
          "unit": "min",
          "badge": null
        },
        "quality": {
          "value": 88.2,
          "change": 1.8
        },
        "density": {
          "value": 85,
          "change": 3
        },
        "emptyAlerts": {
          "value": 0.8,
          "period": "par semaine"
        },
        "proactive": {
          "value": 65,
          "unit": "%"
        }
      },
      "evidence": "Protocole de contrôle température quotidien initié suite à l'incident fraises. Détection précoce améliorée.",
      "badges": [
        "🌡️ Protocole température"
      ]
    },
    {
      "rank": 4,
      "managerId": "M3390",
      "name": "Nadia Chraibi",
      "store": "Marrakech Guéliz",
      "code": "#M3390",
      "metrics": {
        "responseTime": {
          "value": 58,
          "unit": "min",
          "badge": null
        },
        "quality": {
          "value": 88.1,
          "change": 0.5
        },
        "density": {
          "value": 82,
          "change": 1
        },
        "emptyAlerts": {
          "value": 1.4,
          "period": "par semaine"
        },
        "proactive": {
          "value": 52,
          "unit": "%"
        }
      },
      "evidence": "Bonne gestion globale mais temps de réponse à améliorer. Équipe en formation sur les outils IA.",
      "badges": []
    },
    {
      "rank": 5,
      "managerId": "M5501",
      "name": "Karim Tazi",
      "store": "Fès Ville Nouvelle",
      "code": "#M5501",
      "metrics": {
        "responseTime": {
          "value": 72,
          "unit": "min",
          "badge": null
        },
        "quality": {
          "value": 85.6,
          "change": -0.8
        },
        "density": {
          "value": 82,
          "change": -2
        },
        "emptyAlerts": {
          "value": 1.8,
          "period": "par semaine"
        },
        "proactive": {
          "value": 38,
          "unit": "%"
        }
      },
      "evidence": "Temps de réponse le plus long du réseau. Plan d'accompagnement recommandé.",
      "badges": []
    }
  ],
  "responseTrends": [
    {
      "managerId": "M4521",
      "name": "Rachid",
      "color": "#10B981",
      "data": [
        68,
        62,
        55,
        48,
        38,
        30,
        25,
        22
      ]
    },
    {
      "managerId": "M2287",
      "name": "Fatima",
      "color": "#3B82F6",
      "data": [
        52,
        50,
        48,
        45,
        42,
        38,
        36,
        34
      ]
    },
    {
      "managerId": "M1135",
      "name": "Youssef",
      "color": "#8B5CF6",
      "data": [
        56,
        54,
        52,
        50,
        48,
        45,
        43,
        41
      ]
    },
    {
      "managerId": "M3390",
      "name": "Nadia",
      "color": "#F59E0B",
      "data": [
        66,
        64,
        63,
        62,
        61,
        60,
        59,
        58
      ]
    },
    {
      "managerId": "M5501",
      "name": "Karim",
      "color": "#EF4444",
      "data": [
        75,
        74,
        74,
        73,
        73,
        72,
        72,
        72
      ]
    }
  ],
  "methodology": {
    "responseTime": 25,
    "qualityDelta": 25,
    "densityDelta": 20,
    "proactiveRatio": 20,
    "bestPractices": 10
  }
} as const satisfies GetManagerPerformanceResponse;

export const mockGetQualityBreakdown = {
  "kpis": {
    "avgQuality": {
      "value": 86.2,
      "change": 1.8,
      "changePeriod": "vs semaine dernière"
    },
    "avgSpoilage": {
      "value": 6.5,
      "change": 1.3,
      "target": 3
    },
    "aiDetections24h": {
      "total": 892,
      "defects": 247
    },
    "storesAboveThreshold": {
      "count": 4,
      "total": 6
    }
  },
  "stores": [
    {
      "rank": 1,
      "storeId": "casa-plage",
      "name": "Casa Blanca - Plage",
      "region": "Casablanca-Settat",
      "quality": 72.1,
      "spoilage": 18.2,
      "defects": 89,
      "status": "critical",
      "drillDownUrl": "/quality/casa-plage"
    },
    {
      "rank": 2,
      "storeId": "rabat-cv",
      "name": "Rabat - Centre Ville",
      "region": "Rabat-Salé-Kénitra",
      "quality": 79.5,
      "spoilage": 9.8,
      "defects": 67,
      "status": "warning",
      "drillDownUrl": "/quality/rabat-cv"
    },
    {
      "rank": 3,
      "storeId": "marrakech-gueliz",
      "name": "Marrakech - Guéliz",
      "region": "Marrakech-Safi",
      "quality": 88.3,
      "spoilage": 4.2,
      "defects": 38,
      "status": "good",
      "drillDownUrl": "/quality/marrakech-gueliz"
    },
    {
      "rank": 4,
      "storeId": "tanger-mal",
      "name": "Tanger - Malabata",
      "region": "Tanger-Tétouan",
      "quality": 89.7,
      "spoilage": 3.5,
      "defects": 31,
      "status": "good",
      "drillDownUrl": "/quality/tanger-mal"
    },
    {
      "rank": 5,
      "storeId": "fes-medina",
      "name": "Fès - Médina",
      "region": "Fès-Meknès",
      "quality": 92.4,
      "spoilage": 2.1,
      "defects": 18,
      "status": "excellent",
      "drillDownUrl": "/quality/fes-medina"
    },
    {
      "rank": 6,
      "storeId": "agadir-marina",
      "name": "Agadir - Marina",
      "region": "Souss-Massa",
      "quality": 95.2,
      "spoilage": 0.9,
      "defects": 8,
      "status": "excellent",
      "drillDownUrl": "/quality/agadir-marina"
    }
  ],
  "insights": [
    {
      "type": "risk",
      "title": "Risque Principal",
      "storeName": "Casa Blanca - Plage",
      "description": "Taux de spoilage fraises à 18.2%, bien au-dessus du seuil de 3%. Action corrective urgente sur la chaîne du froid.",
      "icon": "warning"
    },
    {
      "type": "success",
      "title": "Meilleur Performeur",
      "storeName": "Agadir - Marina",
      "description": "Score qualité exemplaire de 95.2% avec seulement 0.9% de spoilage. Modèle à suivre pour le réseau.",
      "icon": "emoji_events"
    }
  ],
  "thresholds": {
    "quality": {
      "excellent": 90,
      "good": 80,
      "warning": 70
    },
    "stock": {
      "excellent": 90,
      "warning": 75,
      "critical": 65
    },
    "spoilage": {
      "good": 3,
      "warning": 8,
      "critical": 15
    }
  }
} as const satisfies GetQualityBreakdownResponse;

export const mockGetStockBreakdown = {
  "kpis": {
    "avgDensity": {
      "value": 82.5,
      "target": 75
    },
    "emptyShelves": {
      "count": 6,
      "totalSections": 72,
      "percentage": 8.3
    },
    "storesBelowThreshold": {
      "count": 2,
      "total": 6
    },
    "avgCoverage": 85.2
  },
  "stores": [
    {
      "rank": 1,
      "storeId": "rabat-cv",
      "name": "Rabat - Centre Ville",
      "region": "Rabat-Salé-Kénitra",
      "density": 60,
      "coverage": 67,
      "emptyShelves": 4,
      "status": "critical",
      "drillDownUrl": "/store/rabat-cv"
    },
    {
      "rank": 2,
      "storeId": "casa-plage",
      "name": "Casa Blanca - Plage",
      "region": "Casablanca-Settat",
      "density": 71,
      "coverage": 75,
      "emptyShelves": 2,
      "status": "warning",
      "drillDownUrl": "/store/casa-plage"
    },
    {
      "rank": 3,
      "storeId": "marrakech-gueliz",
      "name": "Marrakech - Guéliz",
      "region": "Marrakech-Safi",
      "density": 83,
      "coverage": 92,
      "emptyShelves": 1,
      "status": "good",
      "drillDownUrl": "/store/marrakech-gueliz"
    },
    {
      "rank": 4,
      "storeId": "tanger-mal",
      "name": "Tanger - Malabata",
      "region": "Tanger-Tétouan",
      "density": 85,
      "coverage": 92,
      "emptyShelves": 0,
      "status": "good",
      "drillDownUrl": "/store/tanger-mal"
    },
    {
      "rank": 5,
      "storeId": "fes-medina",
      "name": "Fès - Médina",
      "region": "Fès-Meknès",
      "density": 91,
      "coverage": 96,
      "emptyShelves": 0,
      "status": "excellent",
      "drillDownUrl": "/store/fes-medina"
    },
    {
      "rank": 6,
      "storeId": "agadir-marina",
      "name": "Agadir - Marina",
      "region": "Souss-Massa",
      "density": 96,
      "coverage": 100,
      "emptyShelves": 0,
      "status": "excellent",
      "drillDownUrl": "/store/agadir-marina"
    }
  ],
  "insights": [
    {
      "type": "risk",
      "title": "Risque Stock Principal",
      "storeName": "Rabat - Centre Ville",
      "description": "Densité à 60% avec 4 rayons vides. Réapprovisionnement critique nécessaire dans les 2 prochaines heures.",
      "icon": "warning"
    },
    {
      "type": "success",
      "title": "Meilleure Disponibilité",
      "storeName": "Agadir - Marina",
      "description": "Couverture à 100% avec densité de 96%. Protocole de rotation 4h utilisé comme modèle pour le réseau.",
      "icon": "emoji_events"
    }
  ],
  "thresholds": {
    "quality": {
      "excellent": 90,
      "good": 80,
      "warning": 70
    },
    "stock": {
      "excellent": 90,
      "warning": 75,
      "critical": 65
    },
    "spoilage": {
      "good": 3,
      "warning": 8,
      "critical": 15
    }
  }
} as const satisfies GetStockBreakdownResponse;

export const mockGetTrendsForecast = {
  "qualityTrend": [
    {
      "date": "2026-02-01",
      "qualityScore": 86
    },
    {
      "date": "2026-02-02",
      "qualityScore": 87
    },
    {
      "date": "2026-02-03",
      "qualityScore": 86.5
    },
    {
      "date": "2026-02-04",
      "qualityScore": 87.2
    },
    {
      "date": "2026-02-05",
      "qualityScore": 86.8
    },
    {
      "date": "2026-02-06",
      "qualityScore": 85.5
    },
    {
      "date": "2026-02-07",
      "qualityScore": 84.2
    },
    {
      "date": "2026-02-08",
      "qualityScore": 83.2
    },
    {
      "date": "2026-02-09",
      "qualityScore": 82
    }
  ],
  "crisisDate": "2026-02-09",
  "noActionForecast": [
    {
      "date": "2026-02-09",
      "qualityScore": 82
    },
    {
      "date": "2026-02-10",
      "qualityScore": 80.8
    },
    {
      "date": "2026-02-11",
      "qualityScore": 79.5
    },
    {
      "date": "2026-02-12",
      "qualityScore": 78.5
    },
    {
      "date": "2026-02-13",
      "qualityScore": 77.8
    },
    {
      "date": "2026-02-14",
      "qualityScore": 77.2
    },
    {
      "date": "2026-02-15",
      "qualityScore": 76.9
    },
    {
      "date": "2026-02-16",
      "qualityScore": 76.6
    },
    {
      "date": "2026-02-17",
      "qualityScore": 76.4
    },
    {
      "date": "2026-02-18",
      "qualityScore": 76.2
    },
    {
      "date": "2026-02-19",
      "qualityScore": 76.1
    },
    {
      "date": "2026-02-20",
      "qualityScore": 76
    },
    {
      "date": "2026-02-21",
      "qualityScore": 75.9
    },
    {
      "date": "2026-02-22",
      "qualityScore": 75.9
    },
    {
      "date": "2026-02-23",
      "qualityScore": 75.8
    },
    {
      "date": "2026-02-24",
      "qualityScore": 75.8
    },
    {
      "date": "2026-02-25",
      "qualityScore": 75.7
    },
    {
      "date": "2026-02-26",
      "qualityScore": 75.7
    },
    {
      "date": "2026-02-27",
      "qualityScore": 75.6
    },
    {
      "date": "2026-02-28",
      "qualityScore": 75.6
    },
    {
      "date": "2026-03-01",
      "qualityScore": 75.5
    },
    {
      "date": "2026-03-02",
      "qualityScore": 75.5
    },
    {
      "date": "2026-03-03",
      "qualityScore": 75.4
    }
  ],
  "postInterventionForecast": null,
  "interventions": [
    {
      "date": "2026-02-09",
      "type": "incident",
      "label": "Incident réfrigération Casa Plage",
      "impact": -3.2
    }
  ],
  "hourlyDemand": [
    {
      "hour": "06h",
      "before": 92,
      "after": 92
    },
    {
      "hour": "07h",
      "before": 90,
      "after": 91
    },
    {
      "hour": "08h",
      "before": 88,
      "after": 90
    },
    {
      "hour": "09h",
      "before": 85,
      "after": 88
    },
    {
      "hour": "10h",
      "before": 80,
      "after": 85
    },
    {
      "hour": "11h",
      "before": 74,
      "after": 82
    },
    {
      "hour": "12h",
      "before": 68,
      "after": 80
    },
    {
      "hour": "13h",
      "before": 63,
      "after": 78
    },
    {
      "hour": "14h",
      "before": 60,
      "after": 84
    },
    {
      "hour": "15h",
      "before": 62,
      "after": 82
    },
    {
      "hour": "16h",
      "before": 72,
      "after": 80
    },
    {
      "hour": "17h",
      "before": 78,
      "after": 85
    },
    {
      "hour": "18h",
      "before": 85,
      "after": 88
    },
    {
      "hour": "19h",
      "before": 88,
      "after": 90
    },
    {
      "hour": "20h",
      "before": 90,
      "after": 92
    }
  ],
  "stockComparison": {
    "weeks": [
      "S1",
      "S2",
      "S3",
      "S4",
      "S5",
      "S6",
      "S7",
      "S8"
    ],
    "densityBefore": [
      81,
      80,
      79,
      78,
      77,
      77,
      76,
      76
    ],
    "densityAfter": [
      82,
      84,
      86,
      88,
      90,
      92,
      94,
      96
    ],
    "projectedDecline": [
      81,
      80,
      79,
      78,
      77,
      76,
      75,
      74
    ]
  },
  "thresholds": {
    "quality": {
      "excellent": 90,
      "good": 80,
      "warning": 70
    },
    "stock": {
      "excellent": 90,
      "warning": 75,
      "critical": 65
    },
    "spoilage": {
      "good": 3,
      "warning": 8,
      "critical": 15
    }
  },
  "comparisonStores": [
    {
      "name": "Agadir Founty",
      "qualityStart": 83.2,
      "qualityEnd": 91.8,
      "qualityDelta": 8.6,
      "densityStart": 81,
      "densityEnd": 96,
      "densityDelta": 15,
      "keyFactor": "Roulement 4h adopté",
      "highlight": true
    },
    {
      "name": "Rabat Centre Ville",
      "qualityStart": 85.1,
      "qualityEnd": 89.4,
      "qualityDelta": 4.3,
      "densityStart": 72,
      "densityEnd": 84,
      "densityDelta": 12,
      "keyFactor": "Livraison recalée 11h",
      "highlight": false
    },
    {
      "name": "Casa Blanca Plage",
      "qualityStart": 87.5,
      "qualityEnd": 88.2,
      "qualityDelta": 0.7,
      "densityStart": 83,
      "densityEnd": 85,
      "densityDelta": 2,
      "keyFactor": "Incident frigo résolu",
      "highlight": false
    },
    {
      "name": "Marrakech Guéliz",
      "qualityStart": 86.8,
      "qualityEnd": 88.1,
      "qualityDelta": 1.3,
      "densityStart": 80,
      "densityEnd": 82,
      "densityDelta": 2,
      "keyFactor": "Stable",
      "highlight": false
    },
    {
      "name": "Tanger Centre",
      "qualityStart": 82.4,
      "qualityEnd": 84.9,
      "qualityDelta": 2.5,
      "densityStart": 77,
      "densityEnd": 80,
      "densityDelta": 3,
      "keyFactor": "Adoption roulement en cours",
      "highlight": false
    },
    {
      "name": "Casa Maârif",
      "qualityStart": 84.1,
      "qualityEnd": 85.7,
      "qualityDelta": 1.6,
      "densityStart": 79,
      "densityEnd": 81,
      "densityDelta": 2,
      "keyFactor": "Adoption roulement en cours",
      "highlight": false
    },
    {
      "name": "Fès Ville Nouvelle",
      "qualityStart": 85.3,
      "qualityEnd": 85.6,
      "qualityDelta": 0.3,
      "densityStart": 82,
      "densityEnd": 82,
      "densityDelta": 0,
      "keyFactor": "Pas de changement processus",
      "highlight": false
    },
    {
      "name": "Casa Aïn Diab",
      "qualityStart": 86,
      "qualityEnd": 87.3,
      "qualityDelta": 1.3,
      "densityStart": 81,
      "densityEnd": 83,
      "densityDelta": 2,
      "keyFactor": "Stable",
      "highlight": false
    }
  ],
  "forecastItems": [
    {
      "label": "Score Qualité Projeté",
      "value": "89 – 91%",
      "colorClass": "good",
      "detail": "Si adoption roulement continue (+3 magasins)"
    },
    {
      "label": "Densité Stock Projetée",
      "value": "85 – 88%",
      "colorClass": "good",
      "detail": "En hausse si Tanger et Casa Maârif adoptent"
    },
    {
      "label": "Alertes Critiques Projetées",
      "value": "3 – 5 / sem.",
      "colorClass": "amber",
      "detail": "En baisse vs 8/sem. début février"
    }
  ]
} as const satisfies GetTrendsForecastResponse;

export const mockGetBusinessReports = {
  "kpis": {
    "interventionsTriggered": {
      "total": 38,
      "critical": 14,
      "preventive": 24
    },
    "avgResponseTime": {
      "value": 47,
      "unit": "min",
      "change": -12,
      "changePercent": -20,
      "changePeriod": "vs Jan"
    },
    "recoveryRate": 89,
    "costsAvoided": {
      "min": 18000,
      "max": 24000,
      "currency": "MAD"
    }
  },
  "impactStories": [
    {
      "storyId": "IS-001",
      "title": "Incident Réfrigération — Casa Blanca Plage",
      "store": "Casa Plage",
      "section": "Fraises",
      "dateRange": "Depuis le 10 Fév 2026",
      "category": "refrigeration",
      "outcome": "active",
      "detectedAt": "2026-02-10T22:00:00Z",
      "resolvedAt": null,
      "before": {
        "label": "Avant intervention (10 Fév 22h)",
        "metrics": [
          {
            "label": "Taux de défauts",
            "value": "18.2%",
            "cls": "bad"
          },
          {
            "label": "Température frigo",
            "value": "7.2°C",
            "cls": "bad"
          },
          {
            "label": "Stock affecté",
            "value": "~89 kg",
            "cls": "bad"
          }
        ]
      },
      "after": {
        "label": "⚠️ Situation actuelle (en cours)",
        "metrics": [
          {
            "label": "Taux de défauts",
            "value": "18.2% ↑",
            "cls": "bad"
          },
          {
            "label": "Température frigo",
            "value": "7.2°C (hors norme)",
            "cls": "bad"
          },
          {
            "label": "Action requise",
            "value": "Intervention non déclenchée",
            "cls": "bad"
          }
        ]
      },
      "narrative": "Anomalie température détectée à 18h30. Taux de défauts monté à 18.2%. Alerte critique déclenchée. En attente d'intervention technicien et retrait stock affecté.",
      "footer": {
        "actionIcon": "warning",
        "actionText": "<strong>Action requise :</strong> Appeler technicien — compresseur en panne",
        "savingsText": "⚠️ ~600 – 930 MAD à risque si non traité maintenant"
      },
      "savings": null
    },
    {
      "storyId": "IS-002",
      "title": "Rupture Stock Évitée — Rabat Centre Ville",
      "store": "Rabat Centre",
      "section": "Bananes",
      "dateRange": "15-17 Fév 2026",
      "category": "stock",
      "outcome": "resolved",
      "detectedAt": "2026-02-15T11:15:00Z",
      "resolvedAt": "2026-02-15T14:00:00Z",
      "before": {
        "label": "Alerte prédictive (26 Fév 11h15)",
        "metrics": [
          {
            "label": "Densité rayon",
            "value": "68%",
            "cls": "bad"
          },
          {
            "label": "Rythme de déclin",
            "value": "-4.5% / heure",
            "cls": "bad"
          },
          {
            "label": "Rupture projetée",
            "value": "~13h00 (rush déjeuner)",
            "cls": "bad"
          }
        ]
      },
      "after": {
        "label": "Après réappro d'urgence (26 Fév 14h)",
        "metrics": [
          {
            "label": "Densité rayon",
            "value": "88%",
            "cls": "good"
          },
          {
            "label": "Rupture visible client",
            "value": "Aucune",
            "cls": "good"
          },
          {
            "label": "Couverture pic 12h–14h",
            "value": "Maintenue > 70%",
            "cls": "good"
          }
        ]
      },
      "narrative": "Alerte IA 6h avant rupture. Réapprovisionnement d'urgence commandé. Stock restauré dans les délais.",
      "footer": {
        "actionIcon": "local_shipping",
        "actionText": "<strong>Action :</strong> Réappro urgence (700 MAD) + planning livraison recalé",
        "savingsText": "~2h de rupture évitées (est. 3 000 – 6 000 MAD)"
      },
      "savings": {
        "min": 3000,
        "max": 6000,
        "currency": "MAD"
      }
    },
    {
      "storyId": "IS-003",
      "title": "Tendance Fournisseur AgriMaroc",
      "store": "3 magasins",
      "section": "Multi-fruits",
      "dateRange": "Fév 2026",
      "category": "supplier",
      "outcome": "improving",
      "detectedAt": "2026-02-10T09:00:00Z",
      "resolvedAt": null,
      "before": {
        "label": "Jan 15 – Fév 10 (avant partage données)",
        "metrics": [
          {
            "label": "Qualité initiale à réception",
            "value": "78% moy.",
            "cls": "bad"
          },
          {
            "label": "Incidents chaîne du froid",
            "value": "3 en 4 semaines",
            "cls": "bad"
          },
          {
            "label": "Pertes attribuées (est.)",
            "value": "~4 000 MAD / trim.",
            "cls": "bad"
          }
        ]
      },
      "after": {
        "label": "Fév 10 – 28 (après partage données IA)",
        "metrics": [
          {
            "label": "Qualité initiale à réception",
            "value": "86% moy.",
            "cls": "good"
          },
          {
            "label": "Incidents chaîne du froid",
            "value": "0 en 3 semaines",
            "cls": "good"
          },
          {
            "label": "Note",
            "value": "Suivi 8 sem. requis",
            "cls": "neutral"
          }
        ]
      },
      "narrative": "Cross-analyse 3 magasins a révélé pattern récurrent. Discussion avec fournisseur et révision procédures transport.",
      "footer": {
        "actionIcon": "handshake",
        "actionText": "<strong>Action :</strong> Partage dossier preuves IA + SLA qualité renégocié",
        "savingsText": "Tendance positive — évaluation à 8 semaines"
      },
      "savings": null
    },
    {
      "storyId": "IS-004",
      "title": "Adoption Processus — Agadir Founty",
      "store": "Agadir Founty",
      "section": "Tous rayons",
      "dateRange": "Jan-Fév 2026",
      "category": "process",
      "outcome": "resolved",
      "detectedAt": "2026-01-06T08:00:00Z",
      "resolvedAt": "2026-02-17T08:00:00Z",
      "before": {
        "label": "Décembre 2025 (avant adoption)",
        "metrics": [
          {
            "label": "Densité moyenne",
            "value": "81%",
            "cls": "neutral"
          },
          {
            "label": "Alertes rayons vides / sem.",
            "value": "2.3",
            "cls": "bad"
          },
          {
            "label": "Temps de réaction moyen",
            "value": "68 min",
            "cls": "neutral"
          }
        ]
      },
      "after": {
        "label": "Février 2026 (après 6 semaines)",
        "metrics": [
          {
            "label": "Densité moyenne",
            "value": "96%",
            "cls": "good"
          },
          {
            "label": "Alertes rayons vides / sem.",
            "value": "0",
            "cls": "good"
          },
          {
            "label": "Temps de réaction moyen",
            "value": "22 min",
            "cls": "good"
          }
        ]
      },
      "narrative": "Protocole rotation 4h adopté par Rachid Amine. 0 rupture de stock depuis 6 semaines. Modèle en cours de déploiement réseau.",
      "footer": {
        "actionIcon": "share",
        "actionText": "<strong>Action :</strong> Processus documenté & partagé (3 magasins en adoption)",
        "savingsText": "0 rupture en 6 sem. — meilleure perf. du réseau"
      },
      "savings": {
        "min": 3000,
        "max": 5000,
        "currency": "MAD"
      }
    }
  ],
  "weeklyMetrics": [
    {
      "week": "S1 (3-9 Fév)",
      "interventions": 12,
      "responseTime": 52,
      "qualityAvg": 85.2,
      "densityAvg": 83.5,
      "alertsResolved": 38
    },
    {
      "week": "S2 (10-16 Fév)",
      "interventions": 9,
      "responseTime": 48,
      "qualityAvg": 86.1,
      "densityAvg": 84.8,
      "alertsResolved": 35
    },
    {
      "week": "S3 (17-23 Fév)",
      "interventions": 10,
      "responseTime": 45,
      "qualityAvg": 87.3,
      "densityAvg": 86.2,
      "alertsResolved": 41
    },
    {
      "week": "S4 (24-28 Fév)",
      "interventions": 7,
      "responseTime": 42,
      "qualityAvg": 88.5,
      "densityAvg": 87.9,
      "alertsResolved": 28
    }
  ],
  "savingsEstimates": [
    {
      "category": "Prévention Ruptures Stock",
      "min": 8000,
      "max": 12000,
      "currency": "MAD"
    },
    {
      "category": "Réduction Pertes Produits",
      "min": 4000,
      "max": 6000,
      "currency": "MAD"
    },
    {
      "category": "Gains Process (Agadir)",
      "min": 3000,
      "max": 5000,
      "currency": "MAD"
    }
  ],
  "period": {
    "from": "2026-02-01",
    "to": "2026-02-28"
  }
} as const satisfies GetBusinessReportsResponse;

export const mockGetBestPractices = {
  "kpis": {
    "validatedPractices": 2,
    "pilotingPractices": 3,
    "correlationsDetected": 12,
    "estimatedNetworkSavings": {
      "min": 45000,
      "max": 72000,
      "currency": "MAD"
    }
  },
  "validatedPractices": [
    {
      "practiceId": "BP-001",
      "title": "Roulement de Réapprovisionnement 4h",
      "status": "validated",
      "origin": {
        "store": "Agadir Founty",
        "manager": "Rachid Amine",
        "code": "#M4521"
      },
      "before": {
        "label": "Avant (déc. 2025)",
        "metrics": [
          {
            "label": "Densité moyenne",
            "value": "81%",
            "cls": "neutral"
          },
          {
            "label": "Alertes vides / sem.",
            "value": "2.3",
            "cls": "bad"
          },
          {
            "label": "Temps réponse",
            "value": "68 min",
            "cls": "neutral"
          }
        ]
      },
      "after": {
        "label": "Après (fév. 2026)",
        "metrics": [
          {
            "label": "Densité moyenne",
            "value": "96%",
            "cls": "good"
          },
          {
            "label": "Alertes vides / sem.",
            "value": "0",
            "cls": "good"
          },
          {
            "label": "Temps réponse",
            "value": "22 min",
            "cls": "good"
          }
        ]
      },
      "evidence": "Corrélation forte entre fréquence de remplissage et densité maintenue. Zéro alerte rayon vide depuis 6 semaines.",
      "correlationDetails": [
        {
          "icon": "schedule",
          "label": "Fréquence réappro.",
          "value": "4h fixe"
        },
        {
          "icon": "sensors",
          "label": "Seuil IA",
          "value": "< 85%"
        },
        {
          "icon": "groups",
          "label": "Équipe formée",
          "value": "2 pers."
        },
        {
          "icon": "savings",
          "label": "Ruptures évitées",
          "value": "~12/mois"
        }
      ],
      "footer": {
        "actionIcon": "share",
        "actionText": "<strong>Action :</strong> Processus documenté & partagé (3 magasins en adoption)",
        "savingsText": "0 rupture en 6 sem. — meilleure perf. du réseau"
      },
      "adoption": [
        {
          "store": "Agadir Founty",
          "status": "adopted",
          "delta": "+15%"
        },
        {
          "store": "Marrakech Guéliz",
          "status": "testing",
          "delta": "+8%"
        },
        {
          "store": "Rabat Centre",
          "status": "pending",
          "delta": null
        },
        {
          "store": "Fès Ville Nouvelle",
          "status": "pending",
          "delta": null
        }
      ]
    },
    {
      "practiceId": "BP-002",
      "title": "Décalage Horaire Livraisons",
      "status": "validated",
      "origin": {
        "store": "Rabat Centre",
        "manager": "Fatima Zahra El Idrissi",
        "code": "#M2287"
      },
      "before": {
        "label": "Avant (déc. 2025)",
        "metrics": [
          {
            "label": "Densité 13h",
            "value": "68%",
            "cls": "bad"
          },
          {
            "label": "Heure livraison",
            "value": "08h00",
            "cls": "neutral"
          },
          {
            "label": "Ruptures/sem.",
            "value": "3.1",
            "cls": "bad"
          }
        ]
      },
      "after": {
        "label": "Après (fév. 2026)",
        "metrics": [
          {
            "label": "Densité 13h",
            "value": "84%",
            "cls": "good"
          },
          {
            "label": "Heure livraison",
            "value": "11h00",
            "cls": "good"
          },
          {
            "label": "Ruptures/sem.",
            "value": "0.5",
            "cls": "good"
          }
        ]
      },
      "evidence": "Décalage de la livraison principale de 08h à 11h aligne le réapprovisionnement sur le pic de consommation.",
      "correlationDetails": [
        {
          "icon": "query_stats",
          "label": "Creux identifié",
          "value": "12h30–14h"
        },
        {
          "icon": "local_shipping",
          "label": "Décalage livraison",
          "value": "+3h"
        },
        {
          "icon": "inventory",
          "label": "Fournisseur",
          "value": "AgriMaroc"
        },
        {
          "icon": "savings",
          "label": "Impact estimé",
          "value": "3–6k MAD/mois"
        }
      ],
      "footer": {
        "actionIcon": "local_shipping",
        "actionText": "<strong>Action :</strong> Réappro urgence (700 MAD) + planning livraison recalé",
        "savingsText": "~2h de rupture évitées (est. 3 000 – 6 000 MAD)"
      },
      "adoption": [
        {
          "store": "Rabat Centre",
          "status": "adopted",
          "delta": "+16%"
        },
        {
          "store": "Casa Plage",
          "status": "testing",
          "delta": "+6%"
        },
        {
          "store": "Tanger Centre",
          "status": "pending",
          "delta": null
        }
      ]
    }
  ],
  "pilotingPractices": [
    {
      "practiceId": "BP-003",
      "title": "Protocole Qualité Déclenché Température — Validation en cours",
      "status": "piloting",
      "origin": {
        "store": "Casa Plage",
        "manager": "Youssef Benali",
        "code": "#M1135"
      },
      "before": {
        "label": "Avant (jan. 2026)",
        "metrics": [
          {
            "label": "Contrôle temp.",
            "value": "Aucun",
            "cls": "bad"
          },
          {
            "label": "Taux défaut post-incident",
            "value": "18.2%",
            "cls": "bad"
          },
          {
            "label": "Délai détection",
            "value": "4–6h",
            "cls": "bad"
          }
        ]
      },
      "after": {
        "label": "Après (fév. 2026)",
        "metrics": [
          {
            "label": "Contrôle temp.",
            "value": "Quotidien 07h",
            "cls": "good"
          },
          {
            "label": "Taux défaut moyen",
            "value": "en attente",
            "cls": "neutral"
          },
          {
            "label": "Délai détection",
            "value": "< 30 min (IA)",
            "cls": "good"
          }
        ]
      },
      "evidence": "Incident en cours à Casa Plage: taux défauts 18.2%. Le contrôle quotidien de température à 07h permettrait une détection précoce. Ce protocole sera validé après résolution de la crise.",
      "correlationDetails": [
        {
          "icon": "thermostat",
          "label": "Corrélation temp.",
          "value": "+1°C = +2.3% défaut"
        },
        {
          "icon": "timer",
          "label": "Délai détection",
          "value": "4–6h → <30 min"
        },
        {
          "icon": "build",
          "label": "Vérification",
          "value": "Humain + IA"
        },
        {
          "icon": "savings",
          "label": "Perte évitée",
          "value": "~60 kg/incident"
        }
      ],
      "footer": {
        "actionIcon": "thermostat",
        "actionText": "<strong>Action :</strong> Validation en cours après résolution crise Casa Plage",
        "savingsText": "~600–930 MAD évités par incident si protocole validé"
      },
      "adoption": [
        {
          "store": "Casa Plage",
          "status": "testing",
          "delta": "en attente"
        },
        {
          "store": "Rabat Centre",
          "status": "testing",
          "delta": "-3.2%"
        },
        {
          "store": "Fès Ville Nouvelle",
          "status": "pending",
          "delta": null
        }
      ]
    },
    {
      "practiceId": "BP-004",
      "title": "Scoring Qualité Fournisseurs Cross-Magasin",
      "status": "piloting",
      "origin": {
        "store": "Multi-magasin",
        "manager": "Équipe Data",
        "code": null
      },
      "before": {
        "label": "Avant analyse (jan. 2026)",
        "metrics": [
          {
            "label": "Défaut AgriMaroc moy.",
            "value": "9.2%",
            "cls": "bad"
          }
        ]
      },
      "after": {
        "label": "Meilleur magasin comparé",
        "metrics": [
          {
            "label": "Défaut AgriMaroc (Rabat)",
            "value": "3.8%",
            "cls": "good"
          }
        ]
      },
      "evidence": "Comparaison des taux de défauts AgriMaroc entre 3 magasins a révélé un écart de 3.8% vs 9.2%. Investigation en cours.",
      "correlationDetails": [
        {
          "icon": "factory",
          "label": "Fournisseur testé",
          "value": "AgriMaroc"
        },
        {
          "icon": "ac_unit",
          "label": "Facteur clé",
          "value": "Délai mise en froid"
        },
        {
          "icon": "difference",
          "label": "Delta défaut",
          "value": "3.8% vs 9.2%"
        },
        {
          "icon": "store",
          "label": "Magasins comparés",
          "value": "3"
        }
      ],
      "footer": {
        "actionIcon": "compare_arrows",
        "actionText": "<strong>Analyse :</strong> Score qualité fournisseur normalisé en développement",
        "savingsText": "Réduction défauts fournisseur — investigation en cours"
      },
      "adoption": [
        {
          "store": "3 magasins",
          "status": "testing",
          "delta": "−5.4%"
        }
      ]
    },
    {
      "practiceId": "BP-005",
      "title": "Réapprovisionnement Aligné Pics",
      "status": "piloting",
      "origin": {
        "store": "Casa Maârif",
        "manager": "Équipe Logistique",
        "code": null
      },
      "before": {
        "label": "Avant (jan. 2026)",
        "metrics": [
          {
            "label": "Densité au pic",
            "value": "76%",
            "cls": "bad"
          }
        ]
      },
      "after": {
        "label": "Après (fév. 2026)",
        "metrics": [
          {
            "label": "Densité au pic",
            "value": "88%",
            "cls": "good"
          }
        ]
      },
      "evidence": "Pilote en cours : alignement des créneaux de réapprovisionnement sur les pics de fréquentation analysés par IA.",
      "correlationDetails": [
        {
          "icon": "schedule",
          "label": "Pics identifiés",
          "value": "Par magasin"
        },
        {
          "icon": "timer",
          "label": "Anticipation",
          "value": "30–60 min avant pic"
        },
        {
          "icon": "trending_up",
          "label": "Pilote Casa Maârif",
          "value": "+12 pts densité pic"
        },
        {
          "icon": "hourglass_top",
          "label": "Durée validation",
          "value": "2 sem. restantes"
        }
      ],
      "footer": {
        "actionIcon": "event_repeat",
        "actionText": "<strong>Pilote :</strong> Créneaux réappro calés sur pics IA — Casa Maârif",
        "savingsText": "+12 pts densité au pic en 2 semaines"
      },
      "adoption": [
        {
          "store": "Casa Maârif",
          "status": "testing",
          "delta": "+12%"
        }
      ]
    }
  ],
  "impactChart": [
    {
      "practiceId": "BP-001",
      "label": "Rotation 4h",
      "before": 81,
      "after": 96
    },
    {
      "practiceId": "BP-002",
      "label": "Décalage livraison",
      "before": 80,
      "after": 86
    },
    {
      "practiceId": "BP-003",
      "label": "Contrôle temp.",
      "before": 68,
      "after": 84
    },
    {
      "practiceId": "BP-004",
      "label": "Score fournisseur",
      "before": 76,
      "after": 88
    },
    {
      "practiceId": "BP-005",
      "label": "Restock pics",
      "before": 83,
      "after": 89
    }
  ],
  "correlationMatrix": [
    {
      "action": "Rotation 4h",
      "result": "↑ Densité",
      "strength": 0.92
    },
    {
      "action": "Rotation 4h",
      "result": "↓ Ruptures",
      "strength": 0.88
    },
    {
      "action": "Rotation 4h",
      "result": "↓ Défauts",
      "strength": 0.35
    },
    {
      "action": "Rotation 4h",
      "result": "↑ Qualité",
      "strength": 0.45
    },
    {
      "action": "Rotation 4h",
      "result": "↓ Réponse",
      "strength": 0.72
    },
    {
      "action": "Décalage livr.",
      "result": "↑ Densité",
      "strength": 0.85
    },
    {
      "action": "Décalage livr.",
      "result": "↓ Ruptures",
      "strength": 0.91
    },
    {
      "action": "Décalage livr.",
      "result": "↓ Défauts",
      "strength": 0.22
    },
    {
      "action": "Décalage livr.",
      "result": "↑ Qualité",
      "strength": 0.3
    },
    {
      "action": "Décalage livr.",
      "result": "↓ Réponse",
      "strength": 0.4
    },
    {
      "action": "Contrôle temp.",
      "result": "↑ Densité",
      "strength": 0.25
    },
    {
      "action": "Contrôle temp.",
      "result": "↓ Ruptures",
      "strength": 0.18
    },
    {
      "action": "Contrôle temp.",
      "result": "↓ Défauts",
      "strength": 0.95
    },
    {
      "action": "Contrôle temp.",
      "result": "↑ Qualité",
      "strength": 0.9
    },
    {
      "action": "Contrôle temp.",
      "result": "↓ Réponse",
      "strength": 0.55
    },
    {
      "action": "Restock pics",
      "result": "↑ Densité",
      "strength": 0.82
    },
    {
      "action": "Restock pics",
      "result": "↓ Ruptures",
      "strength": 0.78
    },
    {
      "action": "Restock pics",
      "result": "↓ Défauts",
      "strength": 0.15
    },
    {
      "action": "Restock pics",
      "result": "↑ Qualité",
      "strength": 0.28
    },
    {
      "action": "Restock pics",
      "result": "↓ Réponse",
      "strength": 0.32
    },
    {
      "action": "Score fourn.",
      "result": "↑ Densité",
      "strength": 0.2
    },
    {
      "action": "Score fourn.",
      "result": "↓ Ruptures",
      "strength": 0.15
    },
    {
      "action": "Score fourn.",
      "result": "↓ Défauts",
      "strength": 0.88
    },
    {
      "action": "Score fourn.",
      "result": "↑ Qualité",
      "strength": 0.85
    },
    {
      "action": "Score fourn.",
      "result": "↓ Réponse",
      "strength": 0.1
    }
  ]
} as const satisfies GetBestPracticesResponse;

export const mockExecuteAlertAction = {
  "success": true,
  "alertId": "ALT-2026-001",
  "message": "Action executed successfully"
} as const satisfies ExecuteAlertActionResponse;

export const mockGenerateReport = {
  "reportId": "RPT-2026-0303-001",
  "status": "generating",
  "downloadUrl": null
} as const satisfies GenerateReportResponse;

export const mockAssignAlert = {
  "success": true,
  "alertId": "AM-001",
  "message": "Alert assigned to Équipe Qualité"
} as const satisfies AssignAlertResponse;

