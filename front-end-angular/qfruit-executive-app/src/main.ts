import { bootstrapApplication } from '@angular/platform-browser';
import { appConfig } from './app/app.config';
import { AppComponent } from './app/app.component';
import { environment } from './environments/environment';

/**
 * MSW Configuration (Dynamic Import — zero mock code in production bundles)
 *
 * Toggle via environment.useMSW:
 *   true  → dynamically loads MSW + handlers + mock-data (dev only)
 *   false → skips import entirely, no mock code in bundle
 *
 * To use REAL BACKEND:
 *   Set useMSW: false, apiBaseUrl: 'http://localhost:5000' (or Azure URL)
 */

const startApp = async () => {
  if (environment.useMSW) {
    // Dynamic import: MSW code is tree-shaken from production builds
    const { worker } = await import('./app/mocks/browser');
    await worker.start({ onUnhandledRequest: 'warn' });
    console.log('[MSW] 🎭 Mock API enabled — auto-generated from OpenAPI examples');

    // Restore dev scenario state so it survives page reloads
    // (DevScenarioSwitcherComponent sets this key before triggering reload)
    const devScenario = sessionStorage.getItem('qfruit-dev-scenario');
    if (devScenario === 'resolved') {
      const { resolveQualityAlert } = await import('./app/mocks/mock-state');
      resolveQualityAlert();
      console.log('[DEV] 🔬 Scenario restored: Resolved (from sessionStorage)');
    } else if (devScenario === 'triggered') {
      const { triggerQualityAction } = await import('./app/mocks/mock-state');
      triggerQualityAction();
      console.log('[DEV] 🔬 Scenario restored: Triggered (from sessionStorage)');
    }
  } else {
    console.log(`[API] 🔗 Using real backend: ${environment.apiBaseUrl}`);
  }

  bootstrapApplication(AppComponent, appConfig)
    .catch((err) => console.error(err));
};

startApp();
