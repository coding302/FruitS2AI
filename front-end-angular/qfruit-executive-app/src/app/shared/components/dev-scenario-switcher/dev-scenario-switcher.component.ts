/**
 * Dev Scenario Switcher — circular light toggle (DEV-only)
 *
 * Single floating circular button positioned above the theme toggle.
 * Cycles through: crisis → triggered → resolved → crisis
 *
 * State is persisted in sessionStorage so it survives page reloads.
 * The active scenario is shared via DevScenarioService so other components
 * (e.g. QualityDrillDownComponent) can update the visual without a reload.
 */

import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import {
  DevScenarioService,
  DevScenario,
  DEV_SCENARIO_KEY,
} from '../../../core/services/dev-scenario.service';

@Component({
  selector: 'app-dev-scenario-switcher',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './dev-scenario-switcher.component.html',
  styleUrls: ['./dev-scenario-switcher.component.scss']
})
export class DevScenarioSwitcherComponent {
  private devScenario = inject(DevScenarioService);

  /** Expose the shared signal for template bindings */
  readonly scenario = this.devScenario.scenario;

  /** Advance to next state in cycle: crisis → triggered → resolved → crisis */
  toggle(): void {
    const next = this.nextScenario();
    if (next === 'crisis') {
      sessionStorage.removeItem(DEV_SCENARIO_KEY);
    } else {
      sessionStorage.setItem(DEV_SCENARIO_KEY, next);
    }
    window.location.reload();
  }

  private nextScenario(): DevScenario {
    const map: Record<DevScenario, DevScenario> = {
      crisis: 'triggered',
      triggered: 'resolved',
      resolved: 'crisis',
    };
    return map[this.scenario()];
  }
}
