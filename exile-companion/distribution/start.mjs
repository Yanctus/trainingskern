#!/usr/bin/env node
// Startet Exile Companion aus dem entpackten Paket: prüft Node.js, richtet beim ersten Start ein,
// startet den lokalen Server und öffnet die Oberfläche im Browser. Läuft nur auf diesem Rechner (127.0.0.1).
import { spawn, spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const port = Number(process.env.PORT) || 4317;
const url = `http://127.0.0.1:${port}`;
const fail = (text) => { console.error(`\n${text}\n`); process.exit(1); };

const [major, minor] = process.versions.node.split('.').map(Number);
if (major < 22 || (major === 22 && minor < 13)) fail(`Exile Companion braucht Node.js 22.13 oder neuer – installiert ist ${process.versions.node}.\nAktuelle Version: https://nodejs.org (die LTS-Version genügt).`);
if (!existsSync(path.join(root, 'apps/server/src/main.ts'))) fail('Die Programmdateien fehlen. Bitte das ZIP vollständig entpacken und die Startdatei aus dem entpackten Ordner aufrufen.');

/** Antwortet auf diesem Port schon ein Exile Companion? */
const running = async () => {
  try { const r = await fetch(`${url}/api/bootstrap`, { signal: AbortSignal.timeout(1500) }); return r.ok && typeof (await r.json()).appVersion === 'string'; } catch { return false; }
};
const openBrowser = () => {
  if (process.env.EXILE_NO_BROWSER) return;
  const [cmd, args] = process.platform === 'win32' ? ['cmd', ['/c', 'start', '', url]] : process.platform === 'darwin' ? ['open', [url]] : ['xdg-open', [url]];
  try { spawn(cmd, args, { stdio: 'ignore', detached: true }).on('error', () => {}).unref(); } catch { /* dann eben von Hand öffnen */ }
};

if (await running()) {
  console.log(`Exile Companion läuft bereits: ${url}`);
  openBrowser();
  process.exit(0);
}

if (!existsSync(path.join(root, 'node_modules/express')) || !existsSync(path.join(root, 'node_modules/tsx'))) {
  console.log('Erste Einrichtung: Die benötigten Programmteile werden einmalig geladen (Internet nötig, dauert etwa eine Minute) …\n');
  const r = spawnSync('npm install --omit=dev --no-audit --no-fund', { cwd: root, stdio: 'inherit', shell: true });
  if (r.status !== 0) fail('Die Einrichtung ist fehlgeschlagen. Prüfe die Internetverbindung und starte erneut. Die Meldung oben nennt den Grund.');
}

console.log('\nExile Companion startet …');
const server = spawn(process.execPath, ['--disable-warning=ExperimentalWarning', '--import', 'tsx', 'apps/server/src/main.ts'], { cwd: root, stdio: 'inherit', env: { ...process.env, PORT: String(port) } });
let stopping = false;
server.on('exit', (code) => { if (!stopping) fail(`Der Server wurde beendet (Code ${code ?? 'unbekannt'}). Die Meldung oben nennt den Grund.`); process.exit(0); });
for (const sig of ['SIGINT', 'SIGTERM']) process.on(sig, () => { stopping = true; server.kill(); });

for (let i = 0; i < 120 && !(await running()); i++) await new Promise((r) => setTimeout(r, 500));
if (await running()) {
  console.log(`\nBereit: ${url}\nDieses Fenster offen lassen – wer es schließt, beendet die App. Deine Daten bleiben im Ordner „apps/server/data“.\n`);
  openBrowser();
} else console.log(`\nDer Server antwortet noch nicht. Öffne ${url} gleich von Hand im Browser.`);
