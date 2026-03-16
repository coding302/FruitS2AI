#!/usr/bin/env node
/**
 * QFruit API Code Generator
 * ========================
 * Reads the OpenAPI YAML (single source of truth) and generates:
 *   1. types.ts     — TypeScript types via openapi-typescript
 *   2. mock-data.ts — Typed mock data extracted from YAML response examples
 *   3. handlers.ts  — MSW request handlers wired to mock data
 *
 * Usage:
 *   npm run generate:api
 *   node scripts/generate-api.mjs
 *
 * Output: src/app/api/types.ts, src/app/api/mock-data.ts, src/app/mocks/handlers.ts
 */

import { readFileSync, writeFileSync, mkdirSync } from 'fs';
import { parse } from 'yaml';
import { execSync } from 'child_process';
import { dirname, join, resolve } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const PROJECT_ROOT = resolve(__dirname, '..');
const YAML_PATH = join(PROJECT_ROOT, '..', '..', 'api-contracts', 'executive-bff-api.yaml');
const APP_DIR = join(PROJECT_ROOT, 'src', 'app');
const API_DIR = join(APP_DIR, 'api');
const MOCKS_DIR = join(APP_DIR, 'mocks');

const TIMESTAMP = new Date().toISOString();

// =============================================================================
// STEP 1: Generate types.ts via openapi-typescript
// =============================================================================

console.log('');
console.log('╔══════════════════════════════════════════════════╗');
console.log('║   QFruit API Generator — Single Source Pipeline  ║');
console.log('╚══════════════════════════════════════════════════╝');
console.log('');
console.log(`📄 YAML source: ${YAML_PATH}`);
console.log('');

console.log('1️⃣  Generating types.ts via openapi-typescript...');
mkdirSync(API_DIR, { recursive: true });
mkdirSync(MOCKS_DIR, { recursive: true });

const typesOutput = join(API_DIR, 'types.ts');
execSync(
  `npx openapi-typescript "${YAML_PATH}" -o "${typesOutput}"`,
  { cwd: PROJECT_ROOT, stdio: 'inherit' }
);
console.log(`   ✅ ${typesOutput}`);
console.log('');

// =============================================================================
// STEP 2: Parse YAML and extract response examples
// =============================================================================

console.log('2️⃣  Parsing OpenAPI spec and extracting examples...');

const yamlContent = readFileSync(YAML_PATH, 'utf-8');
const spec = parse(yamlContent);

/** @type {{ operationId: string, method: string, path: string, example: any }[]} */
const operations = [];

for (const [path, methods] of Object.entries(spec.paths)) {
  for (const [method, operation] of Object.entries(methods)) {
    if (method === 'parameters' || typeof operation !== 'object') continue;

    const opId = operation.operationId;
    if (!opId) continue;

    // Extract 200 response example
    const response200 = operation.responses?.['200'];
    if (!response200?.content?.['application/json']?.example) continue;

    const example = response200.content['application/json'].example;

    operations.push({
      operationId: opId,
      method: method.toUpperCase(),
      path,
      example,
    });
  }
}

console.log(`   Found ${operations.length} operations with response examples`);
console.log('');

// =============================================================================
// STEP 3: Generate mock-data.ts
// =============================================================================

console.log('3️⃣  Generating mock-data.ts...');

const mockVarName = (opId) => 'mock' + opId.charAt(0).toUpperCase() + opId.slice(1);
const typeName = (opId) => opId.charAt(0).toUpperCase() + opId.slice(1) + 'Response';

let mockData = `/**
 * Auto-generated mock data from OpenAPI response examples.
 * ⚠️  DO NOT EDIT — Regenerate with: npm run generate:api
 *
 * Source: api-contracts/executive-bff-api.yaml
 * Generated: ${TIMESTAMP}
 */
import type { operations } from './types';

// ============================================================================
// Response Type Aliases
// ============================================================================

`;

for (const op of operations) {
  mockData += `export type ${typeName(op.operationId)} = operations['${op.operationId}']['responses']['200']['content']['application/json'];\n`;
}

mockData += `\n// ============================================================================\n// Mock Data (extracted from YAML response examples)\n// ============================================================================\n\n`;

for (const op of operations) {
  const varName = mockVarName(op.operationId);
  const tName = typeName(op.operationId);
  const jsonStr = JSON.stringify(op.example, null, 2);
  mockData += `export const ${varName} = ${jsonStr} as const satisfies ${tName};\n\n`;
}

writeFileSync(join(API_DIR, 'mock-data.ts'), mockData, 'utf-8');
console.log(`   ✅ ${join(API_DIR, 'mock-data.ts')}`);
console.log('');

// =============================================================================
// STEP 4: Generate handlers.ts (MSW)
// =============================================================================

console.log('4️⃣  Generating handlers.ts (MSW)...');

let handlers = `/**
 * Auto-generated MSW request handlers.
 * ⚠️  DO NOT EDIT — Regenerate with: npm run generate:api
 *
 * Source: api-contracts/executive-bff-api.yaml
 * Generated: ${TIMESTAMP}
 */
import { http, HttpResponse, delay } from 'msw';
import {\n`;

for (const op of operations) {
  handlers += `  ${mockVarName(op.operationId)},\n`;
}

handlers += `} from '../api/mock-data';\n\n`;

handlers += `/**\n * Simulated network latency (ms). Set to 0 for instant responses.\n */\nconst LATENCY = 200;\n\nexport const handlers = [\n`;

for (const op of operations) {
  const mswPath = op.path.replace(/\{(\w+)\}/g, ':$1');
  const varName = mockVarName(op.operationId);

  handlers += `  // ${op.method} ${op.path}\n`;
  handlers += `  http.${op.method.toLowerCase()}('${mswPath}', async () => {\n`;
  handlers += `    await delay(LATENCY);\n`;
  handlers += `    return HttpResponse.json(${varName});\n`;
  handlers += `  }),\n\n`;
}

handlers += `];\n`;

writeFileSync(join(MOCKS_DIR, 'handlers.ts'), handlers, 'utf-8');
console.log(`   ✅ ${join(MOCKS_DIR, 'handlers.ts')}`);
console.log('');

// =============================================================================
// SUMMARY
// =============================================================================

console.log('═══════════════════════════════════════════════════');
console.log(`✅ Generated 3 files from ${operations.length} operations:`);
console.log(`   📘 types.ts      — TypeScript types (openapi-typescript)`);
console.log(`   📗 mock-data.ts  — ${operations.length} typed mock exports`);
console.log(`   📙 handlers.ts   — ${operations.length} MSW handlers`);
console.log('═══════════════════════════════════════════════════');
console.log('');
