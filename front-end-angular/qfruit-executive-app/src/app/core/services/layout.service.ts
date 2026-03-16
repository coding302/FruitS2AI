/**
 * Layout Service
 * 
 * Manages responsive layout state including:
 * - Sidebar collapse/expand (desktop)
 * - Sidebar overlay (mobile)
 * - Device type detection (mobile/tablet/desktop)
 * - Window resize handling
 */

import { Injectable, signal, computed } from '@angular/core';
import { fromEvent } from 'rxjs';
import { debounceTime } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class LayoutService {
  // Window width signal
  private windowWidth = signal(window.innerWidth);

  // Device type computed signals
  isMobile = computed(() => this.windowWidth() < 768);
  isTablet = computed(() => this.windowWidth() >= 768 && this.windowWidth() < 1024);
  isDesktop = computed(() => this.windowWidth() >= 1024);

  // Sidebar state signals
  sidebarCollapsed = signal(false);
  mobileSidebarOpen = signal(false);

  constructor() {
    // Listen to window resize events (debounced)
    fromEvent(window, 'resize')
      .pipe(debounceTime(150))
      .subscribe(() => {
        this.windowWidth.set(window.innerWidth);
        this.handleResize();
      });
  }

  /**
   * Toggle sidebar state based on device type
   */
  toggleSidebar(): void {
    if (this.isMobile()) {
      // Mobile: toggle overlay sidebar
      this.mobileSidebarOpen.update(v => !v);
    } else {
      // Desktop: toggle collapsed state
      this.sidebarCollapsed.update(v => !v);
    }
  }

  /**
   * Close mobile sidebar (used when clicking backdrop or nav link)
   */
  closeMobileSidebar(): void {
    this.mobileSidebarOpen.set(false);
  }

  /**
   * Handle window resize
   */
  private handleResize(): void {
    // Close mobile sidebar when switching to desktop
    if (this.isDesktop() && this.mobileSidebarOpen()) {
      this.mobileSidebarOpen.set(false);
    }

    // Reset collapsed state when switching to mobile
    if (this.isMobile() && this.sidebarCollapsed()) {
      this.sidebarCollapsed.set(false);
    }
  }
}
