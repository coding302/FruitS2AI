import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { environment } from '../../../environments/environment';
import { I18nService } from '../services/i18n.service';

/**
 * HTTP Interceptor to:
 * 1. Add API base URL when MSW is disabled
 * 2. Append ?language= to all /api/bff/ requests
 */
export const apiBaseUrlInterceptor: HttpInterceptorFn = (req, next) => {
  let url = req.url;

  // Prepend base URL for real backend
  if (!environment.useMSW && environment.apiBaseUrl && !url.startsWith('http')) {
    url = `${environment.apiBaseUrl}${url}`;
  }

  // Append language param to BFF requests
  if (url.includes('/api/bff/')) {
    const i18n = inject(I18nService);
    const lang = i18n.currentLanguage();
    const separator = url.includes('?') ? '&' : '?';
    url = `${url}${separator}language=${lang}`;
  }

  if (url !== req.url) {
    return next(req.clone({ url }));
  }
  return next(req);
};
