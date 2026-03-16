/**
 * Production Environment Configuration
 * 
 * This configuration is used for production builds (ng build --configuration production).
 * You can toggle between MSW (mocks) and real backend here too if needed.
 */
export const environment = {
  production: true,
  
  // Toggle MSW: true = mock data (useful for testing), false = real backend (typical)
  useMSW: false,
  
  // Real backend URL (update with your actual Azure API URL)
  apiBaseUrl: 'https://your-api-domain.azurewebsites.net'
};
