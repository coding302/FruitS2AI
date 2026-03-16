/**
 * Layout Component
 * 
 * Main application layout wrapper combining:
 * - Sidebar (collapsible/overlay)
 * - Topbar (responsive)
 * - Main content area (router-outlet)
 * - Footer
 */

import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { SidebarComponent } from '../sidebar/sidebar.component';
import { TopbarComponent } from '../topbar/topbar.component';
import { FooterComponent } from '../footer/footer.component';
import { ToastComponent } from '../toast/toast.component';
import { DevScenarioSwitcherComponent } from '../dev-scenario-switcher/dev-scenario-switcher.component';
import { LayoutService } from '../../../core/services/layout.service';
import { ThemeService } from '../../../core/services/theme.service';
import { environment } from '../../../../environments/environment';

@Component({
  selector: 'app-layout',
  standalone: true,
  imports: [
    CommonModule, 
    RouterModule, 
    SidebarComponent, 
    TopbarComponent, 
    FooterComponent,
    ToastComponent,
    DevScenarioSwitcherComponent
  ],
  templateUrl: './layout.component.html',
  styleUrls: ['./layout.component.scss']
})
export class LayoutComponent {
  layoutService = inject(LayoutService);
  themeService = inject(ThemeService);
  readonly isMSW = environment.useMSW;

  toggleTheme(): void {
    this.themeService.toggleTheme();
  }
}
