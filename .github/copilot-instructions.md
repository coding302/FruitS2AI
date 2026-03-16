# QFruit AI Vision System - GitHub Copilot Instructions

**Project**: QFruit - AI-Powered Fruit Quality & Stock Management  
**Phase**: BFF Gateway + Angular Dashboard — Active Development  
**Last Updated**: March 4, 2026

---

## 🎯 Project Overview

QFruit is an Azure-powered computer vision system for real-time fruit quality detection and inventory management in retail stores (Marjane supermarket chain in Morocco). The system uses Azure AI Vision for defect detection and provides executive dashboards for operational decision-making.

### Core Capabilities
- **Computer Vision**: Azure AI Vision for fruit quality classification (fresh/good/fair/poor/spoiled)
- **Density Detection**: 3x5 grid analysis for shelf stock monitoring
- **Executive Dashboards**: Real-time operational KPIs and store performance tracking
- **Alert System**: Intelligent threshold-based notifications for critical issues

---

## 🏗️ Architecture

### Backend (Python)
- **Azure AI Vision**: Custom trained model for fruit defect detection
- **Azure Cosmos DB**: NoSQL store for detection history, alerts, trends
- **Processing Pipeline**: Image processing, hybrid detection, PDF reports
- **Alert Engine**: Threshold-based monitoring and notification system

### Frontend (Executive Suite)
- **Dashboard Type**: HTML/CSS/JavaScript prototypes (pre-Angular migration)
- **Framework Target**: Angular 18+ with TypeScript (planned migration)
- **Visualization**: Leaflet.js (maps), Apache ECharts 5.4.3 (charts)
- **Design System**: Professional slate gradients, strategic red accents, Material Symbols

### BFF Gateway (Python — Active)
- **Framework**: FastAPI 0.135.1 + Pydantic v2
- **Location**: `bff-gateway/` (root-level, separate from CV backend)
- **Models**: 49 Pydantic schemas auto-generated from OpenAPI YAML via `datamodel-codegen`
- **State**: All 16 endpoints live and returning stub data from YAML examples
- **Real impl**: Each router contains a commented `CosmosService` block ready to uncomment
- **i18n**: `?language=fr|en` on every GET; `pick_locale(doc, lang)` resolves inline locale maps before response
- **Server**: `cd bff-gateway && .venv\Scripts\uvicorn.exe app.main:app --reload --port 8000`

### API Architecture
- **Pattern**: Backend-for-Frontend (BFF)
- **Contract**: OpenAPI 3.0.3 specification — v3.0.0, 16 operations, 49 schemas
- **Source of truth**: `api-contracts/executive-bff-api.yaml` drives both Angular types AND Python models
- **Development**: Contract-first — YAML first, then generate, then implement
- **Deployment Target**: Azure (FastAPI BFF + Angular Static Web App)

---

## 📁 Project Structure

```
QFruit/
├── 🐍 CV BACKEND (Python - Azure AI Vision Processing)
│   ├── azurevision.py              # Main Azure AI Vision integration
│   ├── precise_density_3x5.py      # 3x5 grid density detection
│   ├── empty_shelf_detector.py     # Stock level monitoring
│   ├── gpt_analyzer.py             # LLM-based analysis (Azure OpenAI)
│   ├── alert_system.py             # Threshold-based alerting
│   ├── pdf_generator.py            # Executive report generation
│   ├── search_indexer.py           # Azure AI Search integration
│   ├── config.py                   # Configuration management
│   └── requirements.txt            # Python dependencies
│
├── 🔌 BFF GATEWAY (FastAPI — port 8000)
│   └── bff-gateway/
│       ├── app/
│       │   ├── main.py             # FastAPI app, CORS, router registration
│       │   ├── models/
│       │   │   └── generated.py    # 49 Pydantic v2 models — AUTO-GENERATED, never edit
│       │   ├── routers/
│       │   │   ├── executive.py    # /executive-dashboard, /regional-overview
│       │   │   ├── stores.py       # /store-drill-down, /store-performance, /stock-breakdown
│       │   │   ├── quality.py      # /quality-drill-down, /quality-breakdown
│       │   │   ├── alerts.py       # /critical-issues, /alert-management, POST mutations
│       │   │   ├── managers.py     # /manager-performance
│       │   │   └── reports.py      # /trends-forecast, /business-reports, /best-practices
│       │   ├── examples/
│       │   │   └── loader.py       # Reads YAML examples at startup → stub responses
│       │   ├── services/
│       │   │   └── cosmos.py       # CosmosService skeleton (49 methods, all NotImplementedError)
│       │   └── utils/
│       │       └── i18n.py         # pick_locale(doc, lang) — inline locale map resolver
│       ├── scripts/
│       │   └── generate_models.py  # Regenerate Pydantic models from YAML
│       ├── requirements.txt
│       └── README.md               # Backend team integration guide
│
├── 🌐 ANGULAR APP (port 4200)
│   └── front-end-angular/qfruit-executive-app/
│       ├── src/app/
│       │   ├── api/                # Generated types + mock-data (from openapi-typescript)
│       │   ├── mocks/              # MSW handlers + browser.ts
│       │   ├── services/           # Angular services (signal-based)
│       │   └── features/           # Feature components (lazy-loaded)
│       ├── src/environments/       # environment.ts (useMockData flag)
│       └── public/mockServiceWorker.js
│
├── 🎨 HTML PROTOTYPES (reference only — not production)
│   └── front-end-angular/mockups/html-prototypes/executive-suite/
│       ├── executive-dashboard.html
│       ├── critical-issues.html
│       ├── store-drill-down.html
│       ├── quality-drill-down.html
│       └── ... (13 pages total)
│
├── 📋 API CONTRACT (single source of truth)
│   └── api-contracts/
│       ├── executive-bff-api.yaml        # OpenAPI 3.0.3 — v3.0.0 (edit this first)
│       ├── types.ts                      # Generated TypeScript types (openapi-typescript)
│       └── mock-data-generator.ts        # Type-safe Angular mock data
│
├── 📊 CV OUTPUT & DATA
│   ├── hybrid_output/                    # Detection results, crops, reports
│   ├── uploads/                          # User uploaded images
│   └── processors/                       # Processing modules
│
└── 🐳 DEPLOYMENT
    ├── Dockerfile
    ├── docker-compose.yml
    └── README.md
```

---

## 🎨 Design Rules & Best Practices

### Angular Architecture Principles

#### 1. **Standalone Components Pattern**
- ✅ **Always use standalone components** (no NgModules)
- ✅ **Explicit imports**: Import only what you need in component `imports` array
- ✅ **Lazy loading**: All feature routes use `loadComponent()` for code splitting

```typescript
// ✅ CORRECT: Standalone component with explicit imports
@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule],
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.scss']
})
export class DashboardComponent {
  // Component logic
}
```

#### 2. **Signal-Based State Management**
- ✅ **Use signals** for reactive state (not RxJS Observables)
- ✅ **Computed signals** for derived state
- ✅ **Effect()** for side effects, not subscriptions
- ❌ **Avoid**: `BehaviorSubject`, `.subscribe()` in components

```typescript
// ✅ CORRECT: Signal-based service
export class ExecutiveService {
  private _stores = signal<StoreOverview[]>([]);
  private _loading = signal<boolean>(false);
  
  // Public read-only signals
  stores = this._stores.asReadonly();
  loading = this._loading.asReadonly();
  
  // Computed signal (derived state)
  criticalStoreCount = computed(() => 
    this._stores().filter(s => s.status === 'critical').length
  );
}

// ✅ CORRECT: Component using signals
export class DashboardComponent {
  service = inject(ExecutiveService);
  
  // Use signals directly in template: {{ service.stores() }}
  // No subscriptions needed!
}
```

#### 3. **Dependency Injection**
- ✅ **Use `inject()`** function (modern pattern)
- ✅ **Constructor injection** only if needed for inheritance
- ✅ **Service isolation**: One service per domain (layout, theme, executive, etc.)

```typescript
// ✅ CORRECT: inject() function
export class MyComponent {
  private router = inject(Router);
  private service = inject(ExecutiveService);
}
```

---

### Responsive Design Standards

#### Breakpoints (defined in `_mixins.scss`)
```scss
$breakpoints: (
  'sm': 640px,   // Mobile landscape
  'md': 768px,   // Tablet
  'lg': 1024px,  // Desktop
  'xl': 1280px,  // Large desktop
  '2xl': 1536px  // Extra large
);
```

#### Mobile-First Approach
- ✅ **Base styles**: Design for mobile first (320px+)
- ✅ **Progressive enhancement**: Use `@include respond-to('md')` for larger screens
- ✅ **Touch targets**: Minimum 44px × 44px for buttons/links
- ✅ **Font scaling**: `clamp()` for fluid typography

```scss
// ✅ CORRECT: Mobile-first responsive design
.card {
  padding: $spacing-md;           // 16px (mobile)
  font-size: $text-sm;            // 0.875rem
  
  @include respond-to('md') {
    padding: $spacing-lg;         // 24px (tablet+)
    font-size: $text-base;        // 1rem
  }
  
  @include respond-to('xl') {
    padding: $spacing-2xl;        // 40px (desktop)
    font-size: $text-lg;          // 1.125rem
  }
}
```

#### Layout Patterns
- ✅ **Flexbox/Grid**: Use CSS Grid for page layouts, Flexbox for components
- ✅ **Sidebar**: Collapsible (260px ⇄ 70px) on desktop, overlay on mobile
- ✅ **Topbar**: Adaptive search (600px → 300px → hamburger menu)
- ✅ **Cards**: Responsive grid (1 col → 2 col → 3 col → 4 col)

---

### Modular Component Design

#### File Structure Standards
```
component-name/
├── component-name.component.ts      # TypeScript logic
├── component-name.component.html    # Template
├── component-name.component.scss    # Scoped styles
└── component-name.component.spec.ts # Unit tests (if needed)
```

#### Component Size Guidelines
- ✅ **Target**: Keep components under **100 lines** of TypeScript
- ✅ **Template**: Keep templates under **150 lines** of HTML
- ✅ **SCSS**: Keep component styles under **200 lines**
- ✅ **Refactor**: If exceeding limits, split into child components

**When to Split**:
- Component has multiple responsibilities → Create feature-specific components
- Template has repeated sections → Extract to `@for` loops or child components
- SCSS has many variants → Move to shared utility classes

```typescript
// ❌ WRONG: Monolithic component (300+ lines)
export class DashboardComponent {
  // Map logic (50 lines)
  // Chart logic (50 lines)
  // KPI logic (50 lines)
  // Store cards logic (50 lines)
  // Navigation logic (50 lines)
}

// ✅ CORRECT: Modular components
export class DashboardComponent {
  // Only coordination logic (30 lines)
}

// Child components:
// - DashboardMapComponent
// - DashboardKpiCardsComponent
// - DashboardStoreCardsComponent
```

#### Single Responsibility Principle
- ✅ **One component**: One responsibility
- ✅ **Presentational**: Components focus on UI rendering
- ✅ **Container**: Smart components coordinate child components
- ✅ **Services**: Handle business logic and data fetching

---

### SCSS Organization & Standards

#### Import Order (in component SCSS files)
```scss
// 1. Shared variables and mixins
@import '../../../styles/variables';
@import '../../../styles/mixins';

// 2. Component-specific styles
:host {
  display: block;
  // Host element styles
}

.component-root {
  // Component styles
}
```

#### Naming Conventions
- ✅ **BEM-like**: `.component-name__element--modifier`
- ✅ **Utility classes**: Use global utilities (`.flex`, `.gap-md`)
- ✅ **CSS Variables**: Use `var(--text-primary)` for theme values
- ❌ **Avoid**: Deep nesting (max 3 levels)

```scss
// ✅ CORRECT: Flat, readable structure
.kpi-card {
  padding: $spacing-lg;
  background: var(--bg-primary);
  
  &:hover {
    background: var(--bg-hover);
  }
}

.kpi-header {
  display: flex;
  gap: $spacing-sm;
}

.kpi-value {
  font-size: $text-2xl;
  font-weight: 700;
}

// ❌ WRONG: Deep nesting
.kpi-card {
  .kpi-header {
    .kpi-icon {
      .icon-wrapper {
        // Too deep!
      }
    }
  }
}
```

#### Reusability
- ✅ **Shared variables**: Use `$spacing-*`, `$text-*`, `$radius-*` from `_variables.scss`
- ✅ **Mixins**: Use `@include respond-to()`, `@include elevation()` from `_mixins.scss`
- ✅ **CSS Custom Properties**: Use `var(--bg-primary)` for theme switching
- ✅ **Global utilities**: Import `_utilities.scss` for common patterns

---

### Type Safety & Contract-First Development

#### TypeScript Strict Mode
- ✅ **Enable strict mode** in `tsconfig.json`
- ✅ **No implicit any**: Always type function parameters and return values
- ✅ **Null safety**: Use optional chaining (`?.`) and nullish coalescing (`??`)
- ✅ **Type imports**: `import type { ... }` for type-only imports

```typescript
// ✅ CORRECT: Fully typed
export class StoreService {
  private _stores = signal<StoreOverview[]>([]);
  
  loadStores(): void {
    this.http.get<StoresOverviewResponse>('/api/stores')
      .subscribe({
        next: (response) => this._stores.set(response.stores),
        error: (err) => console.error('Failed to load stores', err)
      });
  }
  
  getStoreById(id: string): StoreOverview | undefined {
    return this._stores().find(s => s.storeId === id);
  }
}

// ❌ WRONG: Implicit any
export class StoreService {
  loadStores() {  // Return type missing
    this.http.get('/api/stores')  // Response type missing
      .subscribe((response) => {   // Parameter type missing
        this._stores.set(response.stores);
      });
  }
}
```

#### OpenAPI Contract Alignment
- ✅ **Generate types**: Use `openapi-typescript` to generate `types.ts` from OpenAPI spec
- ✅ **Import schemas**: `import type { components } from './types'`
- ✅ **Type aliases**: Create convenient aliases for complex types
- ✅ **Mock data**: Ensure MSW handlers return correctly typed responses

```typescript
// ✅ CORRECT: Contract-aligned types
import type { components, operations } from '../api-contracts/types';

type StoreOverview = components['schemas']['StoreOverview'];
type ExecutiveKPIs = components['schemas']['ExecutiveKPIs'];
type StoresOverviewResponse = operations['getStoresOverview']['responses'][200]['content']['application/json'];

export const mockStoresOverview: StoresOverviewResponse = {
  stores: [
    {
      storeId: 'store-001',
      name: 'Marjane Rabat',
      coordinates: { lat: 33.9716, lng: -6.8498 },
      status: 'excellent',
      qualityScore: 92,
      manager: { name: 'Ahmed Bennani', code: 'M001' },
      primaryIssue: null,
      detailPage: '/store/store-001'
    }
  ],
  lastUpdated: new Date().toISOString()
};
```

---

### MSW (Mock Service Worker) Patterns

#### Service Structure
Create separate handler files per API domain:

```
src/app/mocks/
├── browser.ts                    # MSW initialization
├── handlers/
│   ├── executive.handlers.ts    # Executive endpoints
│   ├── alerts.handlers.ts       # Alert endpoints
│   ├── stores.handlers.ts       # Store endpoints
│   └── quality.handlers.ts      # Quality endpoints
└── data/
    └── mock-data.ts             # Centralized mock data
```

#### Handler Best Practices
```typescript
// ✅ CORRECT: Type-safe MSW handlers
import { http, HttpResponse, delay } from 'msw';
import type { StoresOverviewResponse } from '../../api-contracts/types';
import { mockStoresOverview } from '../data/mock-data';

export const executiveHandlers = [
  // GET /executive/stores/overview
  http.get('/api/executive/stores/overview', async () => {
    await delay(300); // Simulate network latency
    
    return HttpResponse.json<StoresOverviewResponse>(
      mockStoresOverview,
      { status: 200 }
    );
  }),
  
  // GET /executive/kpis
  http.get('/api/executive/kpis', async () => {
    await delay(200);
    return HttpResponse.json(mockExecutiveKPIs);
  })
];
```

#### Environment-Based Toggle
```typescript
// ✅ CORRECT: Conditional MSW initialization
export function initMockServiceWorker(): Promise<ServiceWorker | undefined> {
  if (environment.useMockData) {
    return worker.start({
      onUnhandledRequest: 'warn',
      serviceWorker: {
        url: '/mockServiceWorker.js'
      }
    }).then(() => worker);
  }
  return Promise.resolve(undefined);
}

// In main.ts:
initMockServiceWorker().then(() => {
  bootstrapApplication(AppComponent, appConfig);
});
```

#### Mock Data Guidelines
- ✅ **Realistic data**: Use authentic Moroccan store names, locations
- ✅ **Edge cases**: Include critical/warning/good/excellent statuses
- ✅ **Timestamps**: Use ISO 8601 format
- ✅ **IDs**: Use descriptive prefixes (`store-001`, `alert-critical-001`)
- ✅ **Null handling**: Include `null` values where schema allows

---

### Component Development Standards

#### Component Template Pattern
```typescript
import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';

@Component({
  selector: 'app-feature',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './feature.component.html',
  styleUrls: ['./feature.component.scss']
})
export class FeatureComponent implements OnInit {
  // 1. Dependency injection
  private router = inject(Router);
  public service = inject(FeatureService);
  
  // 2. Component state (use signals)
  selectedTab = signal<string>('overview');
  isLoading = signal<boolean>(false);
  
  // 3. Computed values
  hasData = computed(() => this.service.items().length > 0);
  
  // 4. Lifecycle hooks
  ngOnInit(): void {
    this.loadData();
  }
  
  // 5. Public methods (template calls)
  loadData(): void {
    this.isLoading.set(true);
    this.service.loadItems().finally(() => this.isLoading.set(false));
  }
  
  navigateToDetail(id: string): void {
    this.router.navigate(['/detail', id]);
  }
  
  // 6. Private helper methods
  private formatDate(date: string): string {
    return new Date(date).toLocaleDateString('fr-FR');
  }
}
```

#### Template Best Practices
```html
<!-- ✅ CORRECT: Clean, readable template -->

<!-- Loading state -->
<div *ngIf="service.loading()" class="loading-state">
  <div class="spinner"></div>
  <p>Chargement...</p>
</div>

<!-- Content state -->
<ng-container *ngIf="!service.loading() && service.items() as items">
  <!-- Empty state -->
  <div *ngIf="items.length === 0" class="empty-state">
    <span class="material-symbols-outlined">inbox</span>
    <p>Aucune donnée disponible</p>
  </div>
  
  <!-- Data grid -->
  <div *ngIf="items.length > 0" class="data-grid">
    <div *ngFor="let item of items" class="card">
      <h3>{{ item.name }}</h3>
      <p>{{ item.description }}</p>
      <button (click)="navigateToDetail(item.id)">
        Voir détails →
      </button>
    </div>
  </div>
</ng-container>

<!-- Error state -->
<div *ngIf="service.error()" class="error-state">
  <span class="material-symbols-outlined">error</span>
  <p>{{ service.error() }}</p>
  <button (click)="loadData()">Réessayer</button>
</div>
```

---

### Performance Optimization

#### Lazy Loading Strategy
- ✅ **Route-based**: Each feature route loads its own component bundle
- ✅ **Preloading**: Use `PreloadAllModules` for instant navigation after initial load
- ✅ **Bundle size**: Keep main bundle < 250KB, lazy chunks < 100KB

#### Change Detection Optimization
- ✅ **OnPush strategy**: Use for presentational components
- ✅ **Signals**: Automatic granular change detection
- ✅ **TrackBy**: Use `trackBy` in `*ngFor` loops with large lists
- ✅ **Pure pipes**: Create pure pipes for transformations

```typescript
// ✅ CORRECT: OnPush with signals
@Component({
  selector: 'app-list',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <div *ngFor="let item of items(); trackBy: trackById">
      {{ item.name }}
    </div>
  `
})
export class ListComponent {
  items = input.required<Item[]>();
  
  trackById(index: number, item: Item): string {
    return item.id;
  }
}
```

#### Asset Optimization
- ✅ **Icons**: Use Material Symbols (web font, 1 request)
- ✅ **Images**: Use WebP format with fallbacks
- ✅ **Lazy images**: Use `loading="lazy"` attribute
- ✅ **SCSS**: Minimize nesting, use utility classes

---

### Code Quality Standards

#### File Organization
```typescript
// 1. Imports (grouped)
import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';

import { FeatureService } from './services/feature.service';
import type { FeatureData } from './types/feature.types';

// 2. Component decorator
@Component({
  selector: 'app-feature',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './feature.component.html',
  styleUrls: ['./feature.component.scss']
})

// 3. Component class
export class FeatureComponent implements OnInit {
  // Properties → Methods → Lifecycle hooks
}
```

#### Naming Conventions
- ✅ **Components**: PascalCase + `Component` suffix (`DashboardComponent`)
- ✅ **Services**: PascalCase + `Service` suffix (`ExecutiveService`)
- ✅ **Interfaces**: PascalCase (`StoreOverview`, `ExecutiveKPIs`)
- ✅ **Variables**: camelCase (`criticalStoreCount`, `isLoading`)
- ✅ **Constants**: UPPER_SNAKE_CASE (`API_BASE_URL`, `MAX_RETRY_ATTEMPTS`)
- ✅ **Files**: kebab-case (`executive-dashboard.component.ts`)

#### Comments & Documentation
- ✅ **JSDoc**: Document public methods and complex logic
- ✅ **Inline comments**: Explain "why", not "what"
- ✅ **Section headers**: Use comment blocks to separate logical sections
- ❌ **Avoid**: Obvious comments (`// Set loading to true`)

```typescript
/**
 * Initializes Leaflet map with Morocco bounds
 * 
 * @remarks
 * Map is created after view initialization to ensure DOM element exists.
 * Uses setTimeout to avoid ExpressionChangedAfterItHasBeenCheckedError.
 */
private initMap(): void {
  // Morocco center coordinates (Rabat)
  const moroccoCenter: L.LatLngExpression = [31.7917, -7.0926];
  
  this.map = L.map('map', {
    center: moroccoCenter,
    zoom: 6,
    minZoom: 5,
    maxZoom: 13
  });
}
```

---

### Testing Standards (Future)

#### Unit Tests
- ✅ **Test services**: Mock dependencies, test business logic
- ✅ **Test components**: Test user interactions, not implementation details
- ✅ **Coverage target**: 70%+ for critical business logic
- ✅ **MSW in tests**: Use same mock handlers for integration tests

#### E2E Tests (Playwright/Cypress)
- ✅ **User flows**: Test critical paths (dashboard → store detail → action)
- ✅ **Responsive**: Test on mobile/tablet/desktop viewports
- ✅ **Accessibility**: Test keyboard navigation, screen reader compatibility

---

## 🎨 Executive Dashboard Suite

### Pages & Functionality

#### 1. **Executive Dashboard** (`executive-dashboard.html`)
- **Purpose**: C-level overview of all stores
- **Features**:
  - Interactive Leaflet map (Morocco) with color-coded store markers
  - 4 KPI cards: Overall Quality (82.4%), Critical Stores (2), Stock (87.2%), Spoilage (4.8%)
  - Store status cards with drill-down links
  - Real-time monitoring indicators
- **Data Sources**: 
  - `/executive/stores/overview` (map markers)
  - `/executive/kpis` (KPI cards)
  - `/executive/stores/status` (status cards)

#### 2. **Critical Issues** (`critical-issues.html`)
- **Purpose**: Alert management and action tracking
- **Features**:
  - Critical alert cards with severity badges
  - Financial impact tracking (MAD)
  - Timeline tracking (detection → acknowledgement → resolution)
  - Action button workflows
- **Data Sources**:
  - `/alerts/critical` (alert list)
  - `/alerts/{alertId}/actions` (action execution)

#### 3. **Store Drill-Down** (`store-drill-down.html`)
- **Purpose**: Stock analysis for specific store
- **Features**:
  - Stock density trend chart (ECharts line chart with threshold)
  - Quality distribution donut chart (4-tier: fresh/good/fair/poor)
  - Section-level breakdown
  - Supply chain status
- **Data Sources**:
  - `/stores/{storeId}/stock-analysis`
  - `/stores/{storeId}/sections/{sectionId}`

#### 4. **Quality Drill-Down** (`quality-drill-down.html`)
- **Purpose**: Quality defect analysis for specific store
- **Features**:
  - Spoilage rate trends over time
  - AI detection result gallery with confidence scores
  - Actionable recommendations
  - Supplier quality metrics
- **Data Sources**:
  - `/quality/{storeId}/spoilage-trends`
  - `/quality/{storeId}/detections`
  - `/quality/{storeId}/recommendations`
  - `/suppliers/{supplierId}/quality-metrics`

### Design System

#### Color Palette
- **Primary**: Slate gradients (#0F172A → #1E293B)
- **Accents**: Strategic red (#DC2626, #EF4444) for critical states
- **Status Colors**:
  - Critical: `#EF4444` (red)
  - Warning: `#F59E0B` (amber)
  - Good: `#3B82F6` (blue)
  - Excellent: `#10B981` (green)

#### Components
- **Logo**: Marjane logo (50px height, auto width)
- **Buttons**: `.icon-button` (40px, bordered, hover effects)
- **Badges**: `.notification-badge` (red gradient, white border)
- **Cards**: White background, subtle shadows, rounded corners
- **Charts**: ECharts 5.4.3 with custom themes

#### Typography
- **Font**: System fonts (Segoe UI, Inter, -apple-system)
- **Icons**: Material Symbols Outlined

### Multilingual Support
- **Languages**: French (FR) primary, English (EN) secondary
- **Implementation**: i18n translation objects in each HTML file
- **Storage**: `localStorage.getItem('preferredLanguage')`
- **Pattern**: `data-i18n` attributes with dynamic content replacement

---

## 🔗 Contract-First Development Workflow

### ✅ Current Status: **100% SYNCED**

The OpenAPI contract is the **single source of truth** for API development.

### Type Generation Workflow

```bash
# 1. Edit OpenAPI contract
vim api-contracts/executive-bff-api.yaml

# 2. Generate TypeScript types
cd api-contracts
npx openapi-typescript ./executive-bff-api.yaml -o types.ts

# 3. Update mock data (use generated types)
# Edit mock-data-generator.ts with type imports

# 4. Verify TypeScript compilation
npx tsc --noEmit mock-data-generator.ts
```

### Type Usage Pattern

```typescript
// Import type definitions
import type { components, operations } from './types';

// Create convenient type aliases
type StoreOverview = components['schemas']['StoreOverview'];
type StoresOverviewResponse = operations['getStoresOverview']['responses'][200]['content']['application/json'];

// Use in mock data exports
export const mockStoresOverview: StoresOverviewResponse = {
  stores: [
    // Type-safe data...
  ],
  lastUpdated: new Date().toISOString()
};
```

### Mock Data Structure

All mock data in `mock-data-generator.ts` is fully typed and aligned with the YAML contract.
The YAML contract also drives the BFF stub responses via `bff-gateway/app/examples/loader.py` —
both Angular mocks and Python stubs serve the same example payload from the same source.

**Angular mock data key exports** (`api-contracts/mock-data-generator.ts`):
- `mockExecutiveDashboard` — full executive dashboard response (BFF v3.0.0 shape)
- `mockCriticalIssues` — critical alerts response
- `mockStoreDrillDown` — store stock analysis
- `mockQualityDrillDown` — quality analysis + AI detections
- `mockRegionalOverview` — regional KPIs and region cards
- `mockStorePerformance` — store ranking table
- `mockAlertManagement` — full alert management response
- `mockManagerPerformance` — manager comparison
- `mockQualityBreakdown` — quality rankings
- `mockStockBreakdown` — stock density rankings
- `mockTrendsForecast` — quality trends + interventions
- `mockBusinessReports` — impact stories + savings
- `mockBestPractices` — validated best practices

---

## 🔌 BFF Gateway — Architecture & Patterns

### Starting the Server

```powershell
cd C:\Users\sofiane\work\learn-cv\QFruit\bff-gateway
.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
# IMPORTANT: must use .venv\Scripts\uvicorn.exe, NOT system uvicorn
# IMPORTANT: must run from bff-gateway\ directory (not QFruit\)
```

Verify: http://localhost:8000/docs — all 16 endpoints listed and testable.

### All 16 Endpoints

| Method | Path | OperationId |
|--------|------|-------------|
| GET | `/api/bff/executive-dashboard` | `getExecutiveDashboard` |
| GET | `/api/bff/regional-overview` | `getRegionalOverview` |
| GET | `/api/bff/store-drill-down/{storeId}` | `getStoreDrillDown` |
| GET | `/api/bff/store-performance` | `getStorePerformance` |
| GET | `/api/bff/stock-breakdown` | `getStockBreakdown` |
| GET | `/api/bff/quality-drill-down/{storeId}` | `getQualityDrillDown` |
| GET | `/api/bff/quality-breakdown` | `getQualityBreakdown` |
| GET | `/api/bff/critical-issues` | `getCriticalIssues` |
| GET | `/api/bff/alert-management` | `getAlertManagement` |
| GET | `/api/bff/manager-performance` | `getManagerPerformance` |
| GET | `/api/bff/trends-forecast` | `getTrendsForecast` |
| GET | `/api/bff/business-reports` | `getBusinessReports` |
| GET | `/api/bff/best-practices` | `getBestPractices` |
| POST | `/api/bff/alerts/{alertId}/actions` | `executeAlertAction` |
| POST | `/api/bff/alerts/{alertId}/assign` | `assignAlert` |
| POST | `/api/bff/reports/generate` | `generateReport` |

All GET routes accept `?language=fr` (default) or `?language=en`.

### Router Stub Pattern

Every route follows the same layout: active stub on top, commented real implementation below.
To go live: delete the STUB block, uncomment the REAL block.

```python
@router.get("/executive-dashboard")
async def executive_dashboard(language: str = Query("fr", enum=["fr", "en"])):
    # -- STUB (active) -------------------------------------------------------
    return get_example("getExecutiveDashboard")
    # -- END STUB ------------------------------------------------------------

    # -- REAL IMPLEMENTATION (uncomment when Cosmos is ready) ----------------
    # from datetime import datetime
    # from fastapi import Depends
    # from app.services.cosmos import CosmosService, get_cosmos
    # from app.utils.i18n import pick_locale
    #
    # async def executive_dashboard(
    #     language: str = Query("fr", enum=["fr", "en"]),
    #     cosmos: CosmosService = Depends(get_cosmos),
    # ):
    #     stores   = await cosmos.query_stores_overview()
    #     kpis     = await cosmos.query_executive_kpis()
    #     statuses = await cosmos.query_store_statuses()
    #     return {
    #         "stores":       [pick_locale(s, language) for s in stores],
    #         "kpis":          kpis,
    #         "storeStatuses": [pick_locale(s, language) for s in statuses],
    #         "lastUpdated":   datetime.utcnow().isoformat() + "Z",
    #     }
    # -- END REAL ------------------------------------------------------------
```

### CosmosService Skeleton (`app/services/cosmos.py`)

Contains 49 async method stubs — one per Cosmos query the app needs.
All raise `NotImplementedError`. Backend team fills them in one-by-one.

```python
class CosmosService:
    async def query_stores_overview(self) -> list[dict]: ...  # container: stores
    async def query_executive_kpis(self) -> dict: ...         # container: kpis, id="global"
    async def query_alerts(self, severity=None, ...) -> list[dict]: ...
    # ... 46 more methods
```

**Cosmos container layout** (planned):

| Container | Partition key | Written by |
|-----------|--------------|------------|
| `stores` | `/storeId` | Admin onboarding |
| `kpis` | `/type` | Aggregation jobs |
| `shelf_history` | `/storeId` | `precise_density_3x5.py` |
| `quality_history` | `/storeId` | `azurevision.py` |
| `detections` | `/storeId` | `azurevision.py` |
| `alerts` | `/storeId` | `alert_system.py` |
| `recommendations` | `/storeId` | `gpt_analyzer.py` |
| `impact_stories` | `/storeId` | `gpt_analyzer.py` |
| `best_practices` | `/region` | `gpt_analyzer.py` |
| `managers` | `/managerId` | Admin onboarding |
| `settings` | `/settingType` | Admin |

### i18n Strategy — Inline Locale Maps

**Rule**: Store ONE document. Locale-sensitive fields are dicts, not separate documents.

```json
{
  "id": "store-001",
  "qualityScore": 87.3,
  "primaryIssue": {
    "fr": "Rupture de stock critique",
    "en": "Critical stock shortage"
  }
}
```

**At read time**: BFF calls `pick_locale(doc, language)` → Angular receives a flat document, the `{fr, en}` map is gone.

**Who writes locale text**:
- Free-text fields (alert messages, recommendations, AI summaries): written in both `fr` + `en` at creation time
- `gpt_analyzer.py` prompts GPT once asking for both languages in the same call
- `alert_system.py` uses template strings with both locale variants
- Numbers, IDs, enums, timestamps, coordinates: stored once (locale-neutral)
- UI labels (button text, badges, column headers): Angular `assets/i18n/fr.json` / `en.json` — never in DB

**`pick_locale` utility** (`app/utils/i18n.py`):
```python
def pick_locale(obj: Any, lang: str, fallback: str = "fr") -> Any:
    # Recursively walks doc, replaces {"fr": ..., "en": ...} maps
    # with the resolved scalar for the requested language.
    # Lists, nested dicts, and scalars all handled automatically.
```

### Angular Client-Side Caching

Angular services cache by language to avoid redundant BFF calls on navigation:

```typescript
@Injectable({ providedIn: 'root' })
export class ExecutiveService {
  private _cache = new Map<string, { data: ExecutiveDashboard; fetchedAt: number }>();
  private TTL_MS = 60_000; // 60 seconds

  getDashboard(language: string): Signal<ExecutiveDashboard | null> {
    const cached = this._cache.get(language);
    const fresh = cached && (Date.now() - cached.fetchedAt) < this.TTL_MS;
    if (!fresh) { /* fetch and update cache */ }
    return toSignal(/* cached data */);
  }

  invalidate(): void { this._cache.clear(); } // call after POST mutations
}
```

- `fr → en → fr` = 2 HTTP calls total (third hit is cache)
- Cache lives for the Angular app lifetime (`providedIn: 'root'`)
- No Redis needed at current scale (single-digit concurrent executives)

### When the YAML Contract Changes

```powershell
# 1. Edit the YAML
notepad api-contracts\executive-bff-api.yaml

# 2. Regenerate Angular TypeScript types
cd front-end-angular\qfruit-executive-app
npm run generate:api          # runs openapi-typescript, outputs api/types.ts
npx tsc --noEmit              # verify 0 errors

# 3. Regenerate Python Pydantic models
cd ..\..\..\bff-gateway
python scripts\generate_models.py

# 4. If a new endpoint was added, add stub in the matching router:
# app/routers/<domain>.py
@router.get("/new-screen")
async def new_screen(language: str = Query("fr", enum=["fr", "en"])):
    return get_example("getNewScreen")   # operationId from YAML
```

---

## 🎯 Important Implementation Patterns

### 1. **Chart Initialization Pattern**

**CORRECT** (used in all drill-down pages):
```javascript
function initCharts(currentLang) {
  const chart = echarts.init(document.getElementById('chartId'));
  chart.setOption(getChartOption(currentLang));
  
  window.addEventListener('resize', () => {
    if (chart) chart.resize();
  });
}

document.addEventListener('DOMContentLoaded', () => {
  const currentLang = localStorage.getItem('preferredLanguage') || 'fr';
  initCharts(currentLang);
});
```

**WRONG** (causes scoping issues):
```javascript
// ❌ Don't declare charts with const in separate script blocks
const chart = echarts.init(...);  // Not accessible in switchLanguage()
```

### 2. **Language Switching Pattern**

```javascript
function switchLanguage(lang) {
  localStorage.setItem('preferredLanguage', lang);
  
  // Update UI text
  document.querySelectorAll('[data-i18n]').forEach(element => {
    const key = element.getAttribute('data-i18n');
    if (translations[lang][key]) {
      element.textContent = translations[lang][key];
    }
  });
  
  // Recreate charts with new language
  initCharts(lang);
}
```

### 3. **Quality Distribution Schema**

**CRITICAL**: Quality data uses 4-tier breakdown (not single percentage):

```typescript
qualityMetrics: {
  distribution: {
    fresh: 70,    // %
    good: 18,     // %
    fair: 8,      // %
    poor: 4       // %
  },
  spoilageRate: 4.0,
  averageQualityScore: 85
}
```

This powers the donut charts in both drill-down pages.

---

## 🛠️ Development Guidelines

### When Editing HTML Dashboards

1. **Design Consistency**: All pages must match the established design system
   - Marjane logo: 50px height
   - Icon buttons: 40px with borders
   - Color palette: Slate + strategic red
   - Consistent padding/spacing

2. **Chart Implementation**: Always use `initCharts(lang)` function pattern
   - Recreate charts on language change
   - Don't try to update chart data in place
   - Handle window resize events

3. **Multilingual Support**: 
   - Use `data-i18n` attributes for all user-facing text
   - Add translations to both `fr` and `en` objects
   - Test language switching for charts and text

4. **Data Alignment**: Check that hardcoded data matches OpenAPI contract
   - Verify field names match schema
   - Ensure enum values are correct
   - Check data types (string vs number vs object)

### When Editing OpenAPI Contract

1. **Schema Changes**: Always regenerate types after editing
   ```bash
   npx openapi-typescript ./executive-bff-api.yaml -o types.ts
   ```

2. **Mock Data Sync**: Update `mock-data-generator.ts` to match schema changes
   - TypeScript will catch type errors
   - Run `npx tsc --noEmit` to verify

3. **Documentation**: Update CONTRACT-SYNC-ANALYSIS.md if schemas change significantly

4. **Breaking Changes**: If you change existing schemas, check:
   - HTML dashboards still work with new structure
   - Mock data reflects new schema
   - Types compile without errors

### When Adding New Features

1. **Contract First**: Define endpoint in OpenAPI YAML first
2. **Generate Types**: Run type generation
3. **Create Mocks**: Add typed mock data
4. **Build UI**: Create HTML with mock data
5. **Verify Sync**: Ensure contract matches UI requirements

---

## 🔍 Common Context Needs

### "What data does page X use?"

Check the OpenAPI contract:
- **Executive Dashboard**: `/executive/stores/overview`, `/executive/kpis`, `/executive/stores/status`
- **Critical Issues**: `/alerts/critical`, `/alerts/{alertId}/actions`
- **Store Drill-Down**: `/stores/{storeId}/stock-analysis`, `/stores/{storeId}/sections/{sectionId}`
- **Quality Drill-Down**: `/quality/{storeId}/spoilage-trends`, `/quality/{storeId}/detections`, `/quality/{storeId}/recommendations`

### "What's the data structure for X?"

1. Check OpenAPI schema: `api-contracts/executive-bff-api.yaml` → `components.schemas`
2. Check generated types: `api-contracts/types.ts` → `components['schemas']['X']`
3. Check mock data: `api-contracts/mock-data-generator.ts` → `mockX`

### "How do I add a new chart?"

1. Use the `initCharts(lang)` pattern
2. Create `getChartOption(lang)` function with translation support
3. Call chart resize on window resize event
4. Test language switching thoroughly

### "Why are charts not updating on language change?"

Check if charts are initialized with the `initCharts(lang)` pattern. Charts should be **recreated** on language change, not just have their data updated.

---

## 📊 API Endpoints Reference (BFF v3.0.0)

All endpoints are under `/api/bff/` and accept `?language=fr|en`.
Base URL in dev: `http://localhost:8000`

| Method | Path | OperationId | Pydantic Response Model |
|--------|------|-------------|------------------------|
| GET | `/api/bff/executive-dashboard` | `getExecutiveDashboard` | `ExecutiveDashboardResponse` |
| GET | `/api/bff/regional-overview` | `getRegionalOverview` | `RegionalOverviewResponse` |
| GET | `/api/bff/store-drill-down/{storeId}` | `getStoreDrillDown` | `StoreDrillDownResponse` |
| GET | `/api/bff/store-performance` | `getStorePerformance` | `StorePerformanceResponse` |
| GET | `/api/bff/stock-breakdown` | `getStockBreakdown` | `StockBreakdownResponse` |
| GET | `/api/bff/quality-drill-down/{storeId}` | `getQualityDrillDown` | `QualityDrillDownResponse` |
| GET | `/api/bff/quality-breakdown` | `getQualityBreakdown` | `QualityBreakdownResponse` |
| GET | `/api/bff/critical-issues` | `getCriticalIssues` | `CriticalIssuesResponse` |
| GET | `/api/bff/alert-management` | `getAlertManagement` | `AlertManagementResponse` |
| GET | `/api/bff/manager-performance` | `getManagerPerformance` | `ManagerPerformanceResponse` |
| GET | `/api/bff/trends-forecast` | `getTrendsForecast` | `TrendsForecastResponse` |
| GET | `/api/bff/business-reports` | `getBusinessReports` | `BusinessReportsResponse` |
| GET | `/api/bff/best-practices` | `getBestPractices` | `BestPracticesResponse` |
| POST | `/api/bff/alerts/{alertId}/actions` | `executeAlertAction` | action result |
| POST | `/api/bff/alerts/{alertId}/assign` | `assignAlert` | assign result |
| POST | `/api/bff/reports/generate` | `generateReport` | `{reportId, downloadUrl}` |
| GET | `/health` | — | `{status, mode, version}` |

---

## �️ Backlog Maintenance

`BACKLOG.md` (root of the repo) is a **living document** — update it automatically as you work, without waiting to be asked.

**Update it when you:**
- Complete a feature → move the item to **✅ Done**, add a short outcome note
- Start something new → add or move to **🔄 In Progress**
- Discover a missing feature, technical debt, or improvement → add to **📋 Planned** or **💡 Recommended**
- Find a new concern about mock-to-real data migration → add to **🔌 BFF Wiring**

**Writing rules for backlog items:**
- Plain language — no acronyms without a brief explanation
- One-line description max
- Include the "why" if it's not obvious from the title
- Use the existing ID prefixes: `D-`, `WIP-`, `TH-`, `P-`, `R-`, `FS-`, `DM-`

**Do NOT:**
- Wait to be asked before updating the backlog
- Duplicate items — scan the file before adding
- Put implementation details in the backlog (those belong in code comments or separate docs)

---

## 🚀 Quick Start for New Sessions

### Understand the Current State
1. Read this file
2. Check `BACKLOG.md` for current In Progress items
3. Contract: `api-contracts/executive-bff-api.yaml` — v3.0.0, 16 ops, 49 schemas
4. TypeScript compiles clean: `npx tsc --noEmit` = 0 errors
5. BFF stubs all return HTTP 200 (verified)

### Start the BFF Gateway
```powershell
cd C:\Users\sofiane\work\learn-cv\QFruit\bff-gateway
.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

### Start the Angular App
```powershell
cd front-end-angular\qfruit-executive-app
npm start
```

### Make Changes — Decision Tree

| What you need to change | Where to start |
|-------------------------|----------------|
| API shape / new field | `api-contracts/executive-bff-api.yaml` → regenerate both Angular + Python |
| Angular UI / component | `front-end-angular/qfruit-executive-app/src/app/` |
| BFF real Cosmos query | `bff-gateway/app/routers/<domain>.py` → uncomment real block |
| Angular mock data (static) | `api-contracts/mock-data-generator.ts` (auto-typed from YAML) |
| Angular mock data (flows) | `src/app/mocks/mock-state.ts` — hand-crafted, not auto-generated |
| HTML prototype | `front-end-angular/mockups/html-prototypes/executive-suite/` |
| i18n text (DB) | Add `{"fr": ..., "en": ...}` to the Cosmos document field |
| i18n text (UI labels) | `front-end-angular/qfruit-executive-app/src/assets/i18n/` |
| Feature backlog | `BACKLOG.md` — add, update, or complete items |

### Verify Work
```powershell
# Angular types clean
cd front-end-angular\qfruit-executive-app ; npx tsc --noEmit

# BFF models clean
cd bff-gateway ; python scripts\generate_models.py

# BFF all endpoints live
for ($i=1; $i -le 1; $i++) { Invoke-RestMethod http://localhost:8000/health }
```

---

## ⚠️ Known Issues & Gotchas

### BFF Gateway

1. **Run location**: Must start uvicorn from `bff-gateway\` directory using `.venv\Scripts\uvicorn.exe` — system uvicorn will fail with `ModuleNotFoundError: No module named 'app'`
2. **Stub is above real block**: The `return get_example(...)` line must be deleted (not just commented) when enabling the real implementation — otherwise Python executes the return before reaching the commented block
3. **examples/loader.py**: `EXAMPLES` dict is populated at module import time (server startup). A server restart is required when YAML example data changes.

### HTML Prototype Issues

1. **Chart Scoping**: Always use `initCharts(lang)` pattern — charts must be recreated on language change (FIXED in all pages)
2. **Manager Data**: HTML uses `"Name #Code"` string; contract expects `{name, code}` object — Angular service parses on read
3. **Time Format**: HTML uses simple strings (`'8:00'`); contract uses ISO timestamps — BFF formats for display

### Contract / TypeScript

1. **Optional vs null**: Schema fields marked `nullable: true` become `T | null` in TypeScript. Fields marked `required: false` become `T | undefined`. Never assign `null` to an `| undefined` field in mock data.
2. **YAML examples**: Currently AI-approximated — not yet verified field-by-field against HTML prototype data. Verify before production.

### Future Considerations

1. **Error schemas**: Add 400/404/500 response schemas to YAML
2. **Pagination**: Large alert/detection lists may need `page`/`pageSize` params
3. **Redis cache**: Not needed now; revisit when concurrent users > 50 or BFF is horizontally scaled
4. **Arabic locale**: Add `"ar"` keys to inline locale maps and add `"ar"` to router `?language` enum — Angular changes nothing

---

## 📚 Key Documentation

- **Feature Backlog**: `BACKLOG.md` — planned, in-progress, done, and recommended features
- **Main README**: `README.md` - Project overview and setup
- **Contract Analysis**: `api-contracts/CONTRACT-SYNC-ANALYSIS.md` - Detailed sync report
- **Contract Status**: `api-contracts/CONTRACT-SYNC-COMPLETION.md` - Implementation readiness
- **Frontend README**: `front-end-angular/mockups/README.md` - Dashboard development guide

---

## 🎓 Learning Resources

### Azure Services Used
- **Azure AI Vision**: Custom model training, image analysis
- **Azure Cosmos DB**: NoSQL document store
- **Azure OpenAI**: GPT-based analysis (gpt_analyzer.py)
- **Azure AI Search**: Semantic search capabilities

### Libraries & Frameworks
- **Angular 18+**: Standalone components, signals, modern patterns
- **TypeScript 5+**: Strict mode, type safety, contract alignment
- **Leaflet.js 1.9.4**: Interactive maps
- **ECharts 5.4.3**: Data visualization
- **MSW (Mock Service Worker)**: Type-safe API mocks
- **OpenAPI TypeScript**: Type generation from OpenAPI specs
- **Material Symbols**: Icon system
- **SCSS**: Modular design system with responsive mixins

---

## 📋 Quick Reference

### Design Principles
- ✅ **Standalone Components** (no NgModules)
- ✅ **Signal-Based State** (no RxJS subscriptions in components)
- ✅ **Mobile-First Responsive** (320px → 1536px)
- ✅ **Modular Architecture** (< 100 lines per component)
- ✅ **Type Safety** (OpenAPI contract → TypeScript types)
- ✅ **MSW Mocks** (environment-based toggle)
- ✅ **Lazy Loading** (route-based code splitting)
- ✅ **SCSS Organization** (variables, mixins, utilities)

### File Size Targets
- **TypeScript Components**: < 100 lines
- **HTML Templates**: < 150 lines
- **SCSS Styles**: < 200 lines
- **Main Bundle**: < 250KB
- **Lazy Chunks**: < 100KB

### Key Commands

**BFF Gateway**
```powershell
# Start dev server (from bff-gateway\ directory)
.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000

# Regenerate Pydantic models from YAML
python scripts\generate_models.py

# Health check
Invoke-RestMethod http://localhost:8000/health

# Install / update deps
pip install -r requirements.txt
```

**Angular App**
```powershell
# Start dev server (MSW active by default)
npm start

# Build production
npm run build

# Regenerate TypeScript types from YAML (runs openapi-typescript)
npm run generate:api

# Type check
npx tsc --noEmit
```

**Contract (run from api-contracts\)**
```bash
# Regenerate TypeScript types manually
npx openapi-typescript ./executive-bff-api.yaml -o types.ts

# Type check mock data
npx tsc --noEmit mock-data-generator.ts
```

---

**Last Context Rebuild**: March 4, 2026  
**BFF Gateway**: ✅ Running — 16 endpoints, all stubs verified HTTP 200  
**TypeScript**: ✅ 0 compile errors  
**Contract-UI Sync**: ✅ 100% Aligned (v3.0.0)  
**i18n Strategy**: ✅ Inline locale maps + `pick_locale()` at BFF layer  
**Ready For**: Real Cosmos DB wiring (uncomment router real blocks one by one)
