/**
 * Executive Dashboard Page
 * 
 * Main dashboard with interactive Leaflet map and KPIs for C-level overview.
 * Shows: Store markers on Morocco map, 4 KPI cards, store status cards.
 * 
 * Data: Uses ExecutiveService for stores, KPIs, and status.
 */

import { Component, OnInit, OnDestroy, AfterViewInit, inject, effect } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterModule } from '@angular/router';
import { ExecutiveService } from '../../core/services/executive.service';
import { WorkflowBarComponent } from '../../shared/components/workflow-bar/workflow-bar.component';
import * as L from 'leaflet';
import type { components } from '../../api/types';

type StoreOverview = components['schemas']['StoreOverview'];
type StoreStatusDetail = components['schemas']['StoreStatusDetail'];

@Component({
  selector: 'app-executive-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule, WorkflowBarComponent],
  templateUrl: './executive-dashboard.component.html',
  styleUrls: ['./executive-dashboard.component.scss']
})
export class ExecutiveDashboardComponent implements OnInit, AfterViewInit, OnDestroy {
  // Inject service for API calls
  executiveService = inject(ExecutiveService);
  private router = inject(Router);

  // Leaflet map instance
  private map: L.Map | null = null;
  private markers: L.Marker[] = [];
  private refreshIntervalId: ReturnType<typeof setInterval> | null = null;

  constructor() {
    // React to store data arriving from MSW (fires when signal changes after HTTP response)
    effect(() => {
      const stores = this.executiveService.stores();
      if (stores.length > 0 && this.map) {
        this.updateMarkers();
      }
    });
  }

  ngOnInit() {
    this.executiveService.loadAll();
    this.refreshIntervalId = setInterval(() => this.executiveService.loadAll(), 45_000);
  }

  ngAfterViewInit() {
    // Initialize map after view is ready
    setTimeout(() => this.initMap(), 100);
  }

  ngOnDestroy() {
    if (this.refreshIntervalId) {
      clearInterval(this.refreshIntervalId);
      this.refreshIntervalId = null;
    }
    if (this.map) {
      this.map.remove();
      this.map = null;
    }
  }

  /**
   * Initialize Leaflet map with Morocco bounds
   */
  private initMap(): void {
    // Initialize map with a temporary view — fitBounds will correct it after markers load
    this.map = L.map('map', {
      center: [32.5, -7.5],
      zoom: 6,
      minZoom: 5,
      maxZoom: 13
    });

    // Add OpenStreetMap tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors',
      maxZoom: 19
    }).addTo(this.map);

    // Add store markers and fit view to show all of them
    this.addStoreMarkers();
  }

  /**
   * Add markers for all stores and fit map bounds to show all markers
   */
  private addStoreMarkers(): void {
    const stores = this.executiveService.stores();
    const latlngs: L.LatLngExpression[] = [];

    stores.forEach(store => {
      if (store.coordinates?.lat && store.coordinates?.lng) {
        const marker = this.createMarker(store);
        this.markers.push(marker);
        latlngs.push([store.coordinates.lat, store.coordinates.lng]);
      }
    });

    // Fit the view to all markers with padding so none are clipped at the edge
    if (this.map && latlngs.length > 0) {
      this.map.fitBounds(L.latLngBounds(latlngs), { padding: [40, 40] });
    }
  }

  /**
   * Update markers when store data changes
   */
  private updateMarkers(): void {
    // Clear existing markers
    this.markers.forEach(m => m.remove());
    this.markers = [];

    // Add new markers
    this.addStoreMarkers();
  }

  /**
   * Create a marker for a store with color-coded icon and 🏪 emoji
   */
  private createMarker(store: StoreOverview): L.Marker {
    const color = this.getMarkerColor(store.status || 'good');
    
    // Create custom icon with 🏪 emoji (matching HTML template)
    const icon = L.divIcon({
      className: 'custom-marker',
      html: `
        <div style="
          background: ${color};
          width: 32px;
          height: 32px;
          border-radius: 50%;
          border: 3px solid white;
          box-shadow: 0 2px 8px rgba(0,0,0,0.3);
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 16px;
          cursor: pointer;
        ">🏪</div>
      `,
      iconSize: [32, 32],
      iconAnchor: [16, 16]
    });

    // Create marker (with non-null assertion since we checked in addStoreMarkers)
    const marker = L.marker([store.coordinates!.lat!, store.coordinates!.lng!], { icon });

    // Add popup
    const managerDisplay = store.manager ? `${store.manager.name} ${store.manager.code}` : 'N/A';
    marker.bindPopup(`
      <div style="min-width: 200px;">
        <h3 style="margin: 0 0 8px 0; font-size: 16px; font-weight: 600;">${store.name || 'Store'}</h3>
        <p style="margin: 4px 0; font-size: 13px;"><strong>Manager:</strong> ${managerDisplay}</p>
        <p style="margin: 4px 0; font-size: 13px;"><strong>Score Qualité:</strong> ${store.qualityScore || 'N/A'}%</p>
        <p style="margin: 4px 0; font-size: 13px;"><strong>Statut:</strong> <span style="color: ${color}; font-weight: 600; text-transform: capitalize;">${store.status || 'good'}</span></p>
        ${store.primaryIssue ? `<p style="margin: 4px 0; font-size: 13px; color: #ef4444;"><strong>⚠</strong> ${store.primaryIssue}</p>` : ''}
        <button id="popup-btn-${store.storeId}" style="
          display: inline-block;
          margin-top: 8px;
          padding: 6px 12px;
          background: #3b82f6;
          color: white;
          border: none;
          border-radius: 4px;
          font-size: 13px;
          font-weight: 500;
          cursor: pointer;
        ">Voir Détails →</button>
      </div>
    `);

    // Navigate via Angular Router to preserve MSW in-memory state (avoid full page reload)
    marker.on('popupopen', () => {
      const btn = document.getElementById(`popup-btn-${store.storeId}`);
      if (btn) {
        btn.onclick = () => {
          marker.closePopup();
          this.router.navigateByUrl(store.detailPage || '/store/' + store.storeId);
        };
      }
    });

    // Add to map
    if (this.map) {
      marker.addTo(this.map);
    }

    return marker;
  }

  /**
   * Get marker color based on store status
   */
  private getMarkerColor(status: 'critical' | 'warning' | 'good' | 'excellent' | undefined): string {
    if (!status) return '#64748b';
    const colors: Record<string, string> = {
      'excellent': '#10b981',  // green
      'good': '#3b82f6',       // blue
      'warning': '#f59e0b',    // amber
      'critical': '#ef4444'    // red
    };
    return colors[status] || '#64748b';
  }

  /**
   * Get status CSS class
   */
  getStatusClass(status?: string): string {
    return status || 'good';
  }

  /**
   * Get trend icon
   */
  getTrendIcon(trend: string | undefined): string {
    if (trend === 'up') return '↗';
    if (trend === 'down') return '↘';
    return '→';
  }

  /**
   * Get trend display text
   */
  getTrendText(trendValue: number | undefined | null, suffix: string): string {
    if (!trendValue) return 'Stable';
    const sign = trendValue > 0 ? '+' : '';
    return `${sign}${trendValue}% ${suffix}`;
  }

  getQualityCardClass(value: number | undefined): string {
    if (!value) return 'error';
    if (value >= 85) return 'success';
    if (value >= 70) return 'warning';
    return 'error';
  }

  /**
   * Get trend class
   */
  getTrendClass(trend: string | undefined): string {
    if (trend === 'up') return 'up';
    if (trend === 'down') return 'down';
    return 'neutral';
  }

  /**
   * Route quality-issue stores to /quality/:id, others to /store/:id
   */
  getStoreRoute(store: StoreStatusDetail): string[] {
    const isQuality = store.metrics?.some(m =>
      (m.label || '').toLowerCase().includes('pourriture') ||
      (m.label || '').toLowerCase().includes('qualité') ||
      (m.label || '').toLowerCase().includes('défaut')
    );
    return isQuality ? ['/quality', store.storeId ?? ''] : ['/store', store.storeId ?? ''];
  }
}

