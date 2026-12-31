// Gemeinsamer HTTP-Zugriff für externe Datenquellen: Cache, Rate-Limits, Zeitlimit, Fehlerbehandlung.
// Es werden ausschließlich die hier registrierten, dokumentierten Endpunkte angesprochen.
import * as R from '../repo.ts';
import { HttpError } from '../services.ts';

export const APP_VERSION = '0.1.0';

interface Limiter { blockedUntil: number; lastRequest: number; minIntervalMs: number; lastHeaders?: Record<string, string> }
const limiters = new Map<string, Limiter>();
const limiter = (key: string, minIntervalMs: number): Limiter => {
  let l = limiters.get(key);
  if (!l) limiters.set(key, (l = { blockedUntil: 0, lastRequest: 0, minIntervalMs }));
  return l;
};

/** Wertet die Rate-Limit-Header der GGG-API aus („Treffer:Zeitraum:Sperre“ je Regel). */
function readRateHeaders(h: Headers, l: Limiter) {
  const out: Record<string, string> = {};
  h.forEach((v, k) => { if (/^x-rate-limit|^retry-after$/i.test(k)) out[k.toLowerCase()] = v; });
  if (!Object.keys(out).length) return undefined;
  l.lastHeaders = out;
  const retry = Number(out['retry-after']);
  if (Number.isFinite(retry) && retry > 0) l.blockedUntil = Math.max(l.blockedUntil, Date.now() + retry * 1000);
  // Vorbeugend drosseln, wenn ein Zustand das Limit erreicht hat oder bereits eine Sperre läuft
  for (const rule of (out['x-rate-limit-rules'] ?? '').split(',').map((s) => s.trim().toLowerCase()).filter(Boolean)) {
    const limits = (out[`x-rate-limit-${rule}`] ?? '').split(',');
    const states = (out[`x-rate-limit-${rule}-state`] ?? '').split(',');
    limits.forEach((lim, i) => {
      const [max, period] = lim.split(':').map(Number);
      const [hits, , restricted] = (states[i] ?? '').split(':').map(Number);
      if (restricted && restricted > 0) l.blockedUntil = Math.max(l.blockedUntil, Date.now() + restricted * 1000);
      else if (max && hits !== undefined && hits >= max && period) l.blockedUntil = Math.max(l.blockedUntil, Date.now() + period * 1000);
    });
  }
  return out;
}

export interface Fetched<T> { data: T; fetchedAt: string; fromCache: boolean; stale: boolean; note?: string }

export async function fetchJson<T = unknown>(sourceKey: string, url: string, opts: {
  headers?: Record<string, string>; method?: 'GET' | 'POST'; body?: string; cacheKey?: string; ttlSeconds?: number; minIntervalMs?: number; force?: boolean;
} = {}): Promise<Fetched<T>> {
  const src = R.getDataSource(sourceKey);
  if (src && !src.enabled) throw new HttpError(409, `Die Datenquelle „${src.name}“ ist in den Einstellungen deaktiviert.`);
  const cacheKey = opts.cacheKey;
  const cached = cacheKey ? R.cacheGet<T>(cacheKey) : undefined;
  if (cached?.fresh && !opts.force) return { data: cached.value, fetchedAt: cached.fetchedAt, fromCache: true, stale: false };

  const l = limiter(sourceKey, opts.minIntervalMs ?? 1000);
  const fallback = (reason: string, status: number): Fetched<T> => {
    R.markDataSource(sourceKey, { ok: false, error: reason, status: status === 429 ? 'rate-limited' : 'error', rateLimit: l.lastHeaders });
    if (cached) return { data: cached.value, fetchedAt: cached.fetchedAt, fromCache: true, stale: true, note: `${reason} – gezeigt wird der zwischengespeicherte Stand.` };
    throw new HttpError(status, `${src?.name ?? 'Die Datenquelle'}: ${reason}. Es wurden keine Daten übernommen.`);
  };
  const wait = Math.max(l.blockedUntil - Date.now(), l.lastRequest + l.minIntervalMs - Date.now());
  if (wait > 0) {
    if (wait > 3000) return fallback(`Rate-Limit: nächster Abruf in ${Math.ceil(wait / 1000)} s möglich`, 429);
    await new Promise((r) => setTimeout(r, wait));
  }
  l.lastRequest = Date.now();
  let res: Response;
  try {
    res = await fetch(url, { method: opts.method ?? 'GET', headers: { Accept: 'application/json', ...(opts.headers ?? {}) }, body: opts.body, signal: AbortSignal.timeout(15000), redirect: 'error' });
  } catch (e: any) {
    return fallback(`nicht erreichbar (${e?.cause?.code ?? e?.name ?? 'Netzwerkfehler'})`, 502);
  }
  readRateHeaders(res.headers, l);
  if (res.status === 429) return fallback('Rate-Limit der Quelle erreicht', 429);
  if (!res.ok) {
    let detail = '';
    try { const j: any = await res.json(); detail = j?.error?.message ?? j?.error_description ?? j?.error ?? ''; } catch { /* kein JSON */ }
    return fallback(`HTTP ${res.status}${detail ? `: ${String(detail).slice(0, 200)}` : ''}`, res.status === 401 || res.status === 403 ? res.status : 502);
  }
  let data: T;
  try { data = (await res.json()) as T; } catch { return fallback('Antwort ist kein gültiges JSON', 502); }
  if (cacheKey) R.cacheSet(cacheKey, data, opts.ttlSeconds ?? 300);
  R.markDataSource(sourceKey, { ok: true, rateLimit: l.lastHeaders });
  return { data, fetchedAt: new Date().toISOString(), fromCache: false, stale: false };
}

export function registerDataSources(gamedataMeta: any) {
  const S = R.upsertDataSource;
  S({ key: 'gamedata', name: 'Spieldaten (Path of Building PoE2)', kind: 'lokal', status: 'ok', docsUrl: `https://github.com/${gamedataMeta?.source?.repo ?? 'PathOfBuildingCommunity/PathOfBuilding-PoE2'}`,
    description: `Modifikatoren mit Stufen, Basis-Items, Gems und Trade-Stat-IDs. Lokal eingebunden (Stand ${gamedataMeta?.source?.commitDate ?? '?'}, PoB ${gamedataMeta?.source?.pobVersion ?? '?'}), MIT-Lizenz. Aktualisierung über „npm run gamedata:build“.`,
    verification: 'Aus dem Quellcode erzeugt und in Tests geprüft.' });
  S({ key: 'manual', name: 'Manuell importierte Daten', kind: 'lokal', status: 'ok', description: 'Item-Text aus dem Spiel, PoB-Exporte, JSON-Dateien, Screenshots und Handeingaben. Funktioniert ohne jede Online-Quelle.', verification: 'Immer verfügbar.' });
  S({ key: 'poe-api', name: 'Offizielle Path of Exile API (OAuth)', kind: 'online', docsUrl: 'https://www.pathofexile.com/developer/docs',
    description: 'Charakterliste und Charakterdaten (Ausrüstung, Skills, Passivknoten) nach Anmeldung mit deinem PoE-Konto. Benötigt eine eigene, bei Grinding Gear Games registrierte OAuth-Anwendung (Client-ID).',
    verification: 'Endpunkte und OAuth-Ablauf (PKCE) stammen aus dem Quellcode von Path of Building PoE2. Nicht live geprüft – dafür ist eine eigene, bei GGG registrierte Client-ID nötig.' });
  S({ key: 'poe-ninja', name: 'poe.ninja Economy API', kind: 'online', docsUrl: 'https://poe.ninja/docs/api',
    description: 'Wechselkurse der Currency für die Seite „Budget“. Abruf höchstens alle 30 Minuten, Ergebnis wird zwischengespeichert. In den Einstellungen aktivierbar.',
    verification: 'Abruf und Antwortformat der Currency-Übersicht wurden am 19.12.2026 für die Liga „Conquerors of Wraeclast“ live geprüft. Jede Antwort wird weiterhin validiert; passt sie nicht zum erwarteten Format, werden keine Kurse übernommen.' });
  S({ key: 'build-sites', name: 'Build-Links (poe.ninja, pobb.in, Maxroll …)', kind: 'online', docsUrl: 'https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/blob/dev/src/Modules/BuildSiteTools.lua',
    description: 'Fügst du einen Build-Link ein, holt die App den Path-of-Building-Code unter der Adresse, die auch Path of Building bei „Import from website“ nutzt. Ein Abruf je Link, zehn Minuten zwischengespeichert. Guide-Seiten ohne solche Adresse (z. B. Mobalytics) werden nie abgerufen.',
    verification: 'Die Adressen stammen aus dem Quellcode von Path of Building PoE2. Ein Live-Abruf bei poe.ninja wurde am 19.12.2026 mit einer Bot-Prüfung beantwortet und nicht umgangen; die App bietet dann an, den Code selbst im Browser zu öffnen. Die übrigen Seiten sind nicht live geprüft.' });
  S({ key: 'pob-bridge', name: 'Path of Building (lokale Verbindung)', kind: 'lokal', docsUrl: 'https://github.com/zediir/poe2-pob-mcp',
    description: 'Optional, nur in der lokalen Installation unter Windows. Übernimmt die Trefferlisten, die Path of Building nach einer von dir ausgelösten Suche („Trade for these items“) anzeigt, und lässt Path of Building Vorher/Nachher-Werte rechnen. Die App startet keine Suche, fragt die Handelsseite nicht ab und fasst die Anmeldung von Path of Building nicht an. Die Verbindung läuft nur auf diesem Rechner und nutzt die Brücke des Open-Source-Projekts „poe2-pob-mcp“ mit einem kleinen Zusatzmodul.',
    verification: 'Das Zusatzmodul wurde mit nachgestellten Daten geprüft, die Verbindung gegen eine nachgebaute Gegenstelle. Gegen ein echtes Path of Building ist nichts davon geprüft – das geht nur auf deinem Rechner. Jede Antwort wird validiert; passt sie nicht zum erwarteten Format, wird nichts übernommen.' });
  S({ key: 'trade-site', name: 'Offizielle Handelsseite (Deep-Link)', kind: 'browser', status: 'ok', docsUrl: 'https://www.pathofexile.com/trade2',
    description: 'Die App ruft keine Angebote ab. Sie bereitet Filter vor und öffnet auf Wunsch die Handelsseite in deinem Browser.',
    verification: 'Für vorbefüllte Links gibt es kein offiziell dokumentiertes Format; sie wurden nicht live geprüft. Zwei Formate aus Open-Source-Werkzeugen sind wählbar und standardmäßig ausgeschaltet; die Filter werden immer vollständig zum manuellen Übertragen angezeigt.' });
  S({ key: 'patch-notes', name: 'Offizielle Patch Notes', kind: 'manuell', status: 'ok', docsUrl: 'https://www.pathofexile.com/forum/view-forum/2212',
    description: 'Grundlage der versionsbezogenen Spielregeln (Resistenz-Caps, Charm-Slots, Tablets …). Die Regeln sind je Spielversion gespeichert und in den Einstellungen änderbar.',
    verification: 'Jede Regel trägt einen Beleg-Status: bestätigt, Drittquelle oder widersprüchlich.' });
  S({ key: 'anthropic', name: 'Claude API (KI-Assistent)', kind: 'online', docsUrl: 'https://platform.claude.com/docs',
    description: 'Optional. Mit hinterlegtem API-Schlüssel formuliert Claude die Antworten des Assistenten und liest Screenshots aus. Alle Zahlen kommen weiterhin aus der Berechnungslogik der App. Ohne Schlüssel arbeitet ein lokaler, regelbasierter Assistent.',
    verification: 'Nur aktiv, wenn ein Schlüssel hinterlegt ist. Dabei werden Charakterdaten an Anthropic gesendet.' });
}
