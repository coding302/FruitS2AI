import { setupWorker } from 'msw/browser';
import { statefulHandlers } from './stateful-handlers';
import { handlers as baseHandlers } from './handlers';

// Stateful handlers first (demo state changes), then auto-generated fallbacks
export const worker = setupWorker(...statefulHandlers, ...baseHandlers);
