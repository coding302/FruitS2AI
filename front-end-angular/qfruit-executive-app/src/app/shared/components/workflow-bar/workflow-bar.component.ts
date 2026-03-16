import { Component, input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';

/**
 * 8-step executive decision pipeline bar.
 *
 * Usage:
 *   <app-workflow-bar [activeStep]="3" [doneSteps]="[1, 2]" />
 *
 * Steps: Détecter → Trier → Diagnostiquer → Agir → Mesurer → Prédire → Responsabiliser → Propager
 */

export interface WorkflowStep {
  index: number;
  label: string;
  icon: string;
  route: string;
  tooltip: string;
}

const STEPS: WorkflowStep[] = [
  { index: 1, label: 'Détecter',        icon: 'visibility',   route: '/dashboard',        tooltip: "Vue d'ensemble temps réel" },
  { index: 2, label: 'Trier',           icon: 'filter_list',  route: '/alerts',            tooltip: 'Trier les alertes par priorité' },
  { index: 3, label: 'Diagnostiquer',   icon: 'troubleshoot', route: '/quality/store-001', tooltip: 'Analyser les causes racines' },
  { index: 4, label: 'Agir',            icon: 'bolt',         route: '/alert-management',  tooltip: 'Exécuter les actions correctives' },
  { index: 5, label: 'Mesurer',         icon: 'assessment',   route: '/reports',           tooltip: "Mesurer l'impact des interventions" },
  { index: 6, label: 'Prédire',         icon: 'trending_up',  route: '/trends',            tooltip: 'Anticiper les tendances futures' },
  { index: 7, label: 'Responsabiliser', icon: 'groups',       route: '/managers',          tooltip: 'Évaluer la performance des managers' },
  { index: 8, label: 'Propager',        icon: 'share',        route: '/best-practices',    tooltip: 'Diffuser les pratiques gagnantes' },
];

@Component({
  selector: 'app-workflow-bar',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './workflow-bar.component.html',
  styleUrls: ['./workflow-bar.component.scss'],
})
export class WorkflowBarComponent {
  /** 1-based index of the currently active step (0 = none active) */
  activeStep = input<number>(0);

  /** Array of 1-based indices for completed steps */
  doneSteps = input<number[]>([]);

  readonly steps = STEPS;

  getState(step: WorkflowStep): 'done' | 'active' | '' {
    if (this.doneSteps().includes(step.index)) return 'done';
    if (this.activeStep() === step.index) return 'active';
    return '';
  }
}
