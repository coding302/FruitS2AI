/**
 * Development Environment Configuration
 * 
 * This configuration is used during local development (ng serve).
 * You can toggle between MSW (mocks) and real backend here.
 */
export const environment = {
  production: false,
  
  // Toggle MSW: true = mock data, false = real backend
  useMSW: true,
  
  // Real backend URL (only used when useMSW = false)
  // Examples: '', 'http://localhost:8000', 'https://dev-api.azure.com'
  apiBaseUrl: ''
};
