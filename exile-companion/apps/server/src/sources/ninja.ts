// poe.ninja Economy API: Wechselkurse für den Budget-Manager.
// Das Antwortschema ist hier als Erwartung formuliert und wird bei jedem Abruf geprüft. Passt die Antwort nicht,
// wird nichts übernommen – es gibt keine erfundenen oder geschätzten Kurse.
import { z } from 'zod';
import type { CurrencyRate } from '@exile/core';
import * as R from '../repo.ts';
import { HttpError } from '../services.ts';
import { APP_VERSION, fetchJson } from './http.ts';

const Overview = z.object({
  core: z.object({ primary: z.string(), rates: z.record(z.number()).optional() }).passthrough(),
  lines: z.array(z.object({ id: z.string(), primaryValue: z.number().positive() }).passthrough()),
  items: z.array(z.object({ id: z.string(), name: z.string() }).passthrough()).optional(),
}).passthrough();

const KNOWN: Record<string, string> = { divine: 'divine', exalted: 'exalted', chaos: 'chaos' };

export async function refreshRates(league: string, force = false): Promise<{ rates: CurrencyRate[]; fetchedAt: string; stale: boolean; fromCache: boolean; note?: string }> {
  if (!R.getSettings().ninjaEnabled) throw new HttpError(409, 'poe.ninja ist nicht aktiviert (Einstellungen → Datenquellen).');
  const url = `https://poe.ninja/poe2/api/economy/exchange/current/overview?league=${encodeURIComponent(league)}&type=Currency`;
  const r = await fetchJson<unknown>('poe-ninja', url, { headers: { 'User-Agent': `ExileCompanion/${APP_VERSION}` }, cacheKey: `poe-ninja:currency:${league}`, ttlSeconds: 1800, minIntervalMs: 10_000, force });
  const parsed = Overview.safeParse(r.data);
  if (!parsed.success) {
    R.cacheDelete(`poe-ninja:currency:${league}`);
    R.markDataSource('poe-ninja', { ok: false, status: 'schema', error: 'Antwort entspricht nicht dem erwarteten Schema – keine Kurse übernommen.' });
    throw new HttpError(502, 'poe.ninja hat in einem unerwarteten Format geantwortet. Es wurden keine Kurse übernommen; bitte Kurse von Hand eintragen.');
  }
  const { core, lines, items } = parsed.data;
  const primary = core.primary.toLowerCase();
  const ref = R.getSettings().referenceCurrency;
  const nameOf = new Map((items ?? []).map((i) => [i.id, i.name]));
  const inPrimary = new Map<string, number>([[primary, 1]]);
  for (const l of lines) inPrimary.set(l.id.toLowerCase(), l.primaryValue);
  const refValue = inPrimary.get(ref);
  if (!refValue) {
    R.markDataSource('poe-ninja', { ok: false, status: 'schema', error: `Referenzwährung „${ref}“ nicht in der Antwort gefunden.` });
    throw new HttpError(502, `Die Antwort enthält keinen Kurs für die Referenzwährung „${ref}“. Es wurden keine Kurse übernommen.`);
  }
  const rates: CurrencyRate[] = [];
  for (const [id, v] of inPrimary) {
    if (id === ref) continue;
    const rate: CurrencyRate = { currency: KNOWN[id] ?? id, ref, value: v / refValue, source: `poe.ninja${nameOf.get(id) ? ` (${nameOf.get(id)})` : ''}`, fetchedAt: r.fetchedAt };
    rates.push(rate);
    R.saveRate(league, rate);
  }
  return { rates, fetchedAt: r.fetchedAt, stale: r.stale, fromCache: r.fromCache, note: r.note };
}
