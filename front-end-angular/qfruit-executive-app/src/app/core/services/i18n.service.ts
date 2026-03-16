/**
 * i18n Service
 * 
 * Manages internationalization with French as default language.
 * Uses signals for reactive language state.
 */

import { Injectable, signal, computed } from '@angular/core';
import { HttpClient } from '@angular/common/http';

export type SupportedLanguage = 'fr' | 'en';

@Injectable({
  providedIn: 'root'
})
export class I18nService {
  // Reactive state using signals
  private _currentLanguage = signal<SupportedLanguage>('fr');
  private _translations = signal<Record<string, any>>({});
  private _isLoading = signal<boolean>(false);
  
  // Public read-only signals
  currentLanguage = this._currentLanguage.asReadonly();
  translations = this._translations.asReadonly();
  isLoading = this._isLoading.asReadonly();

  constructor(private http: HttpClient) {
    this.initLanguage();
  }

  /**
   * Initialize language from localStorage or use French as default
   */
  private initLanguage(): void {
    const savedLang = localStorage.getItem('preferredLanguage') as SupportedLanguage;
    const lang = savedLang || 'fr'; // Default to French
    this._currentLanguage.set(lang);
    this.loadTranslations(lang);
  }

  /**
   * Load translation file for a language
   */
  private loadTranslations(lang: SupportedLanguage): void {
    this._isLoading.set(true);
    
    this.http.get<Record<string, any>>(`/assets/i18n/${lang}.json`).subscribe({
      next: (translations) => {
        this._translations.set(translations);
        this._isLoading.set(false);
      },
      error: (error) => {
        console.error(`Failed to load translations for ${lang}:`, error);
        this._isLoading.set(false);
        // Fallback to empty translations
        this._translations.set({});
      }
    });
  }

  /**
   * Switch to a new language
   */
  switchLanguage(lang: SupportedLanguage): void {
    if (lang === this._currentLanguage()) return;
    
    localStorage.setItem('preferredLanguage', lang);
    this._currentLanguage.set(lang);
    this.loadTranslations(lang);
  }

  /**
   * Get a translated string by key (supports nested keys like 'nav.dashboard')
   */
  translate(key: string, fallback?: string): string {
    const keys = key.split('.');
    let value: any = this._translations();
    
    for (const k of keys) {
      if (value && typeof value === 'object' && k in value) {
        value = value[k];
      } else {
        return fallback || key;
      }
    }
    
    return typeof value === 'string' ? value : (fallback || key);
  }

  /**
   * Get computed translation signal for reactive templates
   */
  t(key: string, fallback?: string) {
    return computed(() => this.translate(key, fallback));
  }
}
