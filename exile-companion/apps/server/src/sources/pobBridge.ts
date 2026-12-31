// Lokale Verbindung zu Path of Building (PoE2) über die Brücke des Open-Source-Projekts „poe2-pob-mcp“.
//
// Die Brücke läuft im Fenster von Path of Building und lauscht nur auf diesem Rechner (127.0.0.1), geschützt durch
// ein Kennwort in einer Datei im Benutzerordner. Exile Companion nutzt darüber zwei Dinge:
//   • die Trefferlisten, die Path of Building nach einer von dir ausgelösten Suche („Trade for these items“) anzeigt
//     – gelesen über das Zusatzmodul aus integrations/path-of-building,
//   • die Rechnung „was wäre, wenn ich diese Items anlege“ (build_simulate) für echte Vorher/Nachher-Werte.
// Die App startet keine Suche und spricht selbst nie mit der Handelsseite.
import { createConnection } from 'node:net';
import { existsSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { z } from 'zod';
import * as R from '../repo.ts';
import { HttpError } from '../services.ts';

export const POB_KEY = 'pob-bridge';
/** In der Browser-Ausgabe (Artefakt) gibt es diese Verbindung nicht – dort ersetzt eine eigene Fassung dieses Modul. */
export const AVAILABLE = true;
export const UNAVAILABLE = 'Path of Building lässt sich nur in der lokalen Installation anbinden.';
const MAX_REPLY_BYTES = 8_000_000;

const port = () => Number(process.env.POB_MCP_PORT) || 49100;
const tokenFile = () => process.env.EXILE_POB_TOKEN_FILE || path.join(process.env.APPDATA || '.', 'pob-mcp', 'token');

function fail(status: number, message: string): never {
  R.markDataSource(POB_KEY, { ok: false, error: message });
  throw new HttpError(status, message);
}

function readToken(): string {
  const src = R.getDataSource(POB_KEY);
  if (src && !src.enabled) throw new HttpError(409, 'Die Verbindung zu Path of Building ist deaktiviert (Einstellungen → Datenquellen).');
  const file = tokenFile();
  const token = existsSync(file) ? readFileSync(file, 'utf8').trim() : '';
  if (!token) fail(409, 'Die Brücke zu Path of Building ist auf diesem Rechner nicht eingerichtet (kein Kennwort gefunden). Die Einrichtung steht in der README unter „Path of Building anbinden“.');
  return token;
}

/** Schickt ein Kommando an die Brücke und wartet auf die Antwort mit derselben Kennung. */
async function call(cmd: string, args: Record<string, unknown>, timeoutMs = 60_000): Promise<unknown> {
  const token = readToken();
  const id = `ec-${Date.now()}-${Math.round(Math.random() * 1e6)}`;
  const reply = await new Promise<any>((resolve, reject) => {
    const sock = createConnection({ host: '127.0.0.1', port: port() });
    let buf = '';
    let done = false;
    const finish = (fn: () => void) => { if (!done) { done = true; clearTimeout(timer); sock.destroy(); fn(); } };
    const timer = setTimeout(() => finish(() => reject(new HttpError(504, 'Path of Building hat nicht rechtzeitig geantwortet.'))), timeoutMs);
    sock.setEncoding('utf8');
    sock.on('connect', () => sock.write(`${JSON.stringify({ id, token, cmd, args })}\n`));
    sock.on('data', (chunk: string) => {
      buf += chunk;
      if (buf.length > MAX_REPLY_BYTES) return finish(() => reject(new HttpError(502, 'Die Antwort von Path of Building ist unerwartet groß.')));
      let nl: number;
      while ((nl = buf.indexOf('\n')) >= 0) {
        const line = buf.slice(0, nl); buf = buf.slice(nl + 1);
        try { const msg = JSON.parse(line); if (msg && msg.id === id) return finish(() => resolve(msg)); } catch { /* keine vollständige JSON-Zeile – ignorieren */ }
      }
    });
    sock.on('error', (e: NodeJS.ErrnoException) => finish(() => reject(new HttpError(503, e.code === 'ECONNREFUSED'
      ? 'Path of Building ist nicht erreichbar. Starte es über die Verknüpfung „Path of Building (PoE2) + Exile Companion“ und versuche es erneut.'
      : `Verbindung zu Path of Building fehlgeschlagen (${e.code ?? e.message}).`))));
    sock.on('close', () => finish(() => reject(new HttpError(502, 'Path of Building hat die Verbindung geschlossen. Passt das Kennwort der Brücke nicht, hilft ein erneutes Ausführen ihrer Einrichtung.'))));
  }).catch((e) => { R.markDataSource(POB_KEY, { ok: false, error: e?.message ?? String(e) }); throw e; });

  if (!reply.ok) {
    const code = String(reply.code ?? '');
    if (code === 'UNKNOWN_COMMAND') fail(409, cmd === 'exile_trade_results'
      ? 'Path of Building läuft, aber ohne das Zusatzmodul von Exile Companion. Starte es über die Verknüpfung „Path of Building (PoE2) + Exile Companion“.'
      : `Die Brücke kennt das Kommando „${cmd}“ nicht – ihre Version passt vermutlich nicht.`);
    if (code === 'NO_BUILD') fail(409, 'In Path of Building ist kein Build geöffnet.');
    fail(502, `Path of Building meldet: ${String(reply.error ?? code).slice(0, 300)}`);
  }
  R.markDataSource(POB_KEY, { ok: true });
  return reply.result;
}

const TradeResult = z.object({
  rank: z.number().int().optional(), selected: z.boolean().optional(),
  amount: z.number().nonnegative().finite().nullish(), currency: z.string().max(40).nullish(), priceType: z.string().max(40).nullish(),
  item: z.string().min(1).max(8000), whisper: z.string().max(2000).nullish(), trader: z.string().max(100).nullish(),
  weight: z.number().finite().nullish(), id: z.string().max(200).nullish(),
});
// Lua unterscheidet nicht zwischen leerer Liste und leerem Objekt – beides gilt hier als leere Liste.
const luaList = <T extends z.ZodTypeAny>(item: T, max: number) => z.union([z.array(item).max(max), z.object({}).strict().transform((): z.infer<T>[] => [])]);
const TradeRows = z.object({
  league: z.string().max(100).nullish(), realm: z.string().max(40).nullish(),
  rows: luaList(z.object({
    row: z.number().int(), slot: z.string().min(1).max(100), label: z.string().max(100).nullish(), unique: z.boolean().optional(), total: z.number().int().nonnegative().optional(),
    results: luaList(TradeResult, 100),
  }), 80),
});
export type PobTradeResult = z.infer<typeof TradeResult>;
export interface PobTradeRows { league: string | null; rows: { row: number; slot: string; label: string; unique: boolean; total: number; results: PobTradeResult[] }[] }

/** Was Path of Building unter „Trade for these items“ gerade an Treffern hält. */
export async function tradeResults(limit = 20): Promise<PobTradeRows> {
  const parsed = TradeRows.safeParse(await call('exile_trade_results', { limit }));
  if (!parsed.success) fail(502, 'Path of Building hat die Trefferlisten in einem unerwarteten Format geliefert – es wurde nichts übernommen.');
  return { league: parsed.data.league ?? null, rows: parsed.data.rows.map((r) => ({ row: r.row, slot: r.slot, label: r.label ?? r.slot, unique: !!r.unique, total: r.total ?? r.results.length, results: r.results })) };
}

const Change = z.object({ before: z.number().finite().nullish(), after: z.number().finite().nullish(), pct: z.number().finite().nullish() });
const Simulation = z.object({
  stats: z.record(Change).optional(),
  applied: z.object({ equip: z.array(z.object({ slot: z.string(), item: z.string() })).optional() }).passthrough().optional(),
  unsupportedLines: z.array(z.object({ slot: z.string(), lines: z.array(z.string()) })).optional(),
}).passthrough();
export const POB_STATS = ['FullDPS', 'CombinedDPS', 'TotalEHP', 'Life', 'EnergyShield', 'FireResist', 'ColdResist', 'LightningResist', 'ChaosResist'] as const;
export interface PobSimulation { stats: Record<string, { before: number | null; after: number | null; pct: number | null }>; placed: { slot: string; item: string }[]; unsupported: { slot: string; lines: string[] }[] }

/** Rechnet in Path of Building durch, was sich mit diesen Items ändert. Der Build dort bleibt unverändert. */
export async function simulate(items: { text: string; slot?: string }[]): Promise<PobSimulation> {
  const slots: Record<string, string> = {};
  items.forEach((it, i) => { if (it.slot) slots[String(i + 1)] = it.slot; });
  const parsed = Simulation.safeParse(await call('build_simulate', { equip: items.map((i) => i.text.trim()).join('\n'), slots, stats: [...POB_STATS] }, 120_000));
  if (!parsed.success) fail(502, 'Path of Building hat das Rechenergebnis in einem unerwarteten Format geliefert.');
  const stats: PobSimulation['stats'] = {};
  for (const [k, v] of Object.entries(parsed.data.stats ?? {})) stats[k] = { before: v.before ?? null, after: v.after ?? null, pct: v.pct ?? null };
  return { stats, placed: parsed.data.applied?.equip ?? [], unsupported: parsed.data.unsupportedLines ?? [] };
}

export interface PobStatus { reachable: true; version: string | null; build: { name: string; className: string | null; ascendancy: string | null; level: number | null } | null }
const text = (v: unknown, max = 120) => (typeof v === 'string' && v.trim() ? v.trim().slice(0, max) : null);

/** Ob die Brücke erreichbar ist und welcher Build in Path of Building offen ist. */
export async function status(): Promise<PobStatus> {
  const s = (await call('state', {}, 10_000)) as { pob?: { version?: unknown }; build?: Record<string, unknown> | null } | null;
  const b = s && typeof s === 'object' && s.build && typeof s.build === 'object' ? s.build : null;
  return {
    reachable: true, version: text(s?.pob?.version, 40),
    build: b ? { name: text(b.name) ?? 'Unbenannter Build', className: text(b.class, 60), ascendancy: text(b.ascendancy, 60), level: typeof b.level === 'number' && Number.isFinite(b.level) ? b.level : null } : null,
  };
}
