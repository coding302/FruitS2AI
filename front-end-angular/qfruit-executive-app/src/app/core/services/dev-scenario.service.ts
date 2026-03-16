/**
 * DevScenarioService — shared signal for the active dev demo scenario.
 *
 * Single source of truth for the current mock state, allowing the
 * DevScenarioSwitcherComponent and QualityDrillDownComponent (and any
 * future component) to stay in sync without a page reload.
 *
 * The signal is initialised from sessionStorage so it survives reloads.
 * Calling set() updates the in-memory signal immediately; sessionStorage
 * is managed separately by whoever triggers a page reload.
 */

import { Injectable, signal } from '@angular/core';

export const DEV_SCENARIO_KEY = 'qfruit-dev-scenario';

export type DevScenario = 'crisis' | 'triggered' | 'resolved';

@Injectable({ providedIn: 'root' })
export class DevScenarioService {
  readonly scenario = signal<DevScenario>(
    (sessionStorage.getItem(DEV_SCENARIO_KEY) as DevScenario | null) ?? 'crisis'
  );

  set(s: DevScenario): void {
    this.scenario.set(s);
  }
}
