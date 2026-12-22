import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig, type Plugin } from 'vite';
import react from '@vitejs/plugin-react';

const here = path.dirname(fileURLToPath(import.meta.url));
const shim = (name: string) => path.join(here, 'src/shims', name);
const server = (file: string) => path.resolve(here, '../server/src', file);
/** Drei Module des Servers gibt es im Browser in eigener Fassung: die Schlüsselablage (speichert hier nichts), den Zugang zu Claude (über die einbettende Seite statt über die API) und die Verbindung zu Path of Building (gibt es im Browser nicht). */
const REPLACED = new Map([[server('crypto.ts'), shim('secrets.ts')], [server('assistant/claude.ts'), shim('claude.ts')], [server('sources/pobBridge.ts'), shim('pobBridge.ts')]]);

const replaceServerModules: Plugin = {
  name: 'exile-replace-server-modules',
  enforce: 'pre',
  async resolveId(source, importer) {
    if (!importer || !source.startsWith('.') || !source.endsWith('.ts')) return null;
    return REPLACED.get(path.resolve(path.dirname(importer), source)) ?? null;
  },
};

// Baut die Browser-Ausgabe: Oberfläche und Server-Logik in einem Bündel, Node-Module durch Browser-Fassungen ersetzt.
export default defineConfig({
  base: './',
  plugins: [replaceServerModules, react()],
  define: { 'process.env': '{}' },
  resolve: {
    alias: [
      { find: 'node:sqlite', replacement: shim('sqlite.ts') },
      { find: /^(node:)?crypto$/, replacement: shim('crypto.ts') },
      { find: /^(node:)?(fs|path|url)$/, replacement: shim('node-misc.ts') },
      { find: 'express', replacement: shim('express.ts') },
      { find: '@exile/gamedata', replacement: shim('gamedata.ts') },
    ],
  },
  build: { outDir: 'dist', target: 'es2022', sourcemap: false, chunkSizeWarningLimit: 5000, assetsInlineLimit: 0 },
});
