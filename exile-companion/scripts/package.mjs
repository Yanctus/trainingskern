// Baut das Paket zum Weitergeben: ein ZIP, das nur enthält, was zum Benutzen nötig ist – Server, Rechenkern, Spieldaten,
// die fertig gebaute Oberfläche, die Path-of-Building-Anbindung und eine Startdatei. Keine Benutzerdaten, keine Schlüssel.
// Aufruf: npm run package (baut vorher die Oberfläche).
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const { zipSync } = createRequire(path.join(root, 'packages/core/package.json'))('fflate');
const pkg = JSON.parse(readFileSync(path.join(root, 'package.json'), 'utf8'));
const top = `exile-companion-${pkg.version}`;

if (!existsSync(path.join(root, 'apps/web/dist/index.html'))) { console.error('Die Oberfläche ist nicht gebaut – erst „npm run build“ ausführen.'); process.exit(1); }

/** Was ins Paket kommt. Alles andere bleibt draußen – insbesondere apps/server/data (Benutzerdaten, Schlüssel) und node_modules. */
const INCLUDE = [
  'README.md', 'package-lock.json', 'tsconfig.base.json',
  'packages/core/package.json', 'packages/core/tsconfig.json', 'packages/core/src',
  'packages/gamedata/package.json', 'packages/gamedata/index.mjs', 'packages/gamedata/index.d.mts', 'packages/gamedata/data',
  'apps/server/package.json', 'apps/server/tsconfig.json', 'apps/server/src',
  'apps/web/dist',
  'integrations/path-of-building/ExileCompanion.lua', 'integrations/path-of-building/ExileCompanion', 'integrations/path-of-building/install.ps1',
];
const FORBIDDEN = /(^|\/)(node_modules|data\.sqlite|\.env|\.git)(\/|$)|\.(sqlite|db|key|log)$/;

const files = {};
const add = (rel, bytes, mode = 0o644) => {
  if (FORBIDDEN.test(rel) && !rel.startsWith('packages/gamedata/data/')) throw new Error(`Gehört nicht ins Paket: ${rel}`);
  files[`${top}/${rel}`] = [bytes, { os: 3, attrs: (mode | 0o100000) << 16 >>> 0 }];
};
const walk = (rel) => {
  const abs = path.join(root, rel);
  if (statSync(abs).isDirectory()) for (const name of readdirSync(abs).sort()) walk(`${rel}/${name}`);
  else add(rel, readFileSync(abs));
};
for (const rel of INCLUDE) walk(rel);

// Schlankes Manifest: nur, was zum Laufen nötig ist. tsx führt den Server-Quelltext direkt aus.
const tsx = pkg.devDependencies.tsx;
add('package.json', Buffer.from(`${JSON.stringify({
  name: pkg.name, private: true, version: pkg.version, description: pkg.description, type: 'module', engines: pkg.engines,
  workspaces: ['packages/*', 'apps/server'],
  scripts: { start: 'node start.mjs' },
  dependencies: { tsx },
}, null, 2)}\n`));
const dist = path.join(root, 'distribution');
add('start.mjs', readFileSync(path.join(dist, 'start.mjs')), 0o755);
// Windows-Dateien mit CRLF, damit Editor und Eingabeaufforderung sie richtig lesen.
const crlf = (name) => Buffer.from(readFileSync(path.join(dist, name), 'utf8').replace(/\r?\n/g, '\r\n'));
add('Exile Companion starten.bat', crlf('Exile Companion starten.bat'));
add('LIESMICH.txt', crlf('LIESMICH.txt'));

const out = path.join(root, 'release');
mkdirSync(out, { recursive: true });
const target = path.join(out, `${top}.zip`);
const zip = zipSync(files, { level: 9 });
writeFileSync(target, zip);
console.log(`${path.relative(root, target)} – ${Object.keys(files).length} Dateien, ${(zip.length / 1024 / 1024).toFixed(1)} MB`);
