import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-settings',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="settings-page">
      <div class="coming-soon">
        <span class="material-symbols-outlined icon">settings</span>
        <h2>Paramètres</h2>
        <p>Cette page sera bientôt disponible.</p>
        <div class="features-preview">
          <div class="feature">
            <span class="material-symbols-outlined">notifications</span>
            <span>Configuration des alertes</span>
          </div>
          <div class="feature">
            <span class="material-symbols-outlined">tune</span>
            <span>Seuils de qualité</span>
          </div>
          <div class="feature">
            <span class="material-symbols-outlined">group</span>
            <span>Gestion des utilisateurs</span>
          </div>
          <div class="feature">
            <span class="material-symbols-outlined">language</span>
            <span>Préférences linguistiques</span>
          </div>
        </div>
      </div>
    </div>
  `,
  styles: [`
    @import '../../../styles/variables';

    .settings-page { padding: 24px; display: flex; justify-content: center; align-items: center; min-height: 60vh; }
    .coming-soon { text-align: center; max-width: 480px; }
    .icon { font-size: 64px; color: var(--text-tertiary); margin-bottom: 16px; display: block; }
    h2 { margin-bottom: 8px; }
    p { color: var(--text-secondary); margin-bottom: 32px; }
    .features-preview { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; text-align: left; }
    .feature {
      display: flex; align-items: center; gap: 12px; padding: 16px;
      background: var(--bg-secondary); border-radius: 8px; font-size: 14px;
      .material-symbols-outlined { font-size: 20px; color: var(--primary); }
    }
  `]
})
export class SettingsComponent {}
