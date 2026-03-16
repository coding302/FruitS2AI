import { Component, signal, computed, inject, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { DevScenarioService } from '../../core/services/dev-scenario.service';

interface StoreOption {
  id: string;
  label: string;
  emoji: string;
  scenario: string;
  scenarioDescription: string;
  isPlaceholder?: boolean;
}

@Component({
  selector: 'app-dev-simulate',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './dev-simulate.component.html',
  styleUrls: ['./dev-simulate.component.scss']
})
export class DevSimulateComponent implements OnDestroy {
  private devScenario = inject(DevScenarioService);

  readonly currentScenario = this.devScenario.scenario;

  // Store selection
  selectedStoreId = signal<string>('casa-plage');

  // Video upload state
  uploadedFile = signal<File | null>(null);
  videoObjectUrl = signal<string | null>(null);
  isDragging = signal<boolean>(false);

  readonly stores: StoreOption[] = [
    {
      id: 'casa-plage',
      label: 'Casablanca Plage',
      emoji: '🍓',
      scenario: 'Qualité — Fraises',
      scenarioDescription: 'Simule la détérioration critique de fraises : taux de défauts passant de 5% → 18%, anomalie réfrigérateur détectée, alerte critique déclenchée.',
    },
    {
      id: 'rabat-cv',
      label: 'Rabat Centre-Ville',
      emoji: '🍌',
      scenario: 'Stock — Bananes',
      scenarioDescription: 'Scénario de niveau de stock en cours de définition. Placeholder — transitions d\'état non encore implémentées.',
      isPlaceholder: true
    }
  ];

  readonly selectedStore = computed(() =>
    this.stores.find(s => s.id === this.selectedStoreId()) ?? this.stores[0]
  );

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    if (input.files?.[0]) {
      this.loadFile(input.files[0]);
    }
  }

  onDrop(event: DragEvent): void {
    event.preventDefault();
    this.isDragging.set(false);
    const file = event.dataTransfer?.files?.[0];
    if (file && file.type.startsWith('video/')) {
      this.loadFile(file);
    }
  }

  onDragOver(event: DragEvent): void {
    event.preventDefault();
    this.isDragging.set(true);
  }

  onDragLeave(): void {
    this.isDragging.set(false);
  }

  clearVideo(): void {
    const url = this.videoObjectUrl();
    if (url) URL.revokeObjectURL(url);
    this.uploadedFile.set(null);
    this.videoObjectUrl.set(null);
  }

  private loadFile(file: File): void {
    const prev = this.videoObjectUrl();
    if (prev) URL.revokeObjectURL(prev);
    this.uploadedFile.set(file);
    this.videoObjectUrl.set(URL.createObjectURL(file));
  }

  ngOnDestroy(): void {
    const url = this.videoObjectUrl();
    if (url) URL.revokeObjectURL(url);
  }
}
