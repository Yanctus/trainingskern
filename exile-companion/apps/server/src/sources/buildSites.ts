// Holt den Path-of-Building-Code hinter einem Build-Link (poe.ninja, pobb.in, Maxroll …).
// Genutzt werden nur die Code-Adressen, die auch Path of Building abruft (siehe core/buildLinks.ts).
// Antwortet eine Seite mit einer Bot-Prüfung oder lehnt ab, wird das nicht umgangen: Der Benutzer bekommt
// die Adresse, um den Code selbst im Browser zu öffnen und einzufügen.
import * as C from '@exile/core';
import * as R from '../repo.ts';
import { APP_VERSION } from './http.ts';

export const BUILD_SITES_KEY = 'build-sites';
const MAX_BYTES = 3_000_000;
const MIN_INTERVAL_MS = 3000;
const lastRequest = new Map<string, number>();

export type BuildCodeResult =
  | { ok: true; code: string; fetchedAt: string; fromCache: boolean }
  | { ok: false; reason: string };

export async function fetchBuildCode(link: C.BuildLink): Promise<BuildCodeResult> {
  const src = R.getDataSource(BUILD_SITES_KEY);
  if (src && !src.enabled) return { ok: false, reason: 'Der Abruf von Build-Links ist in den Einstellungen deaktiviert.' };
  const cacheKey = `buildlink:${link.rawUrl}`;
  const cached = R.cacheGet<string>(cacheKey);
  if (cached?.fresh) return { ok: true, code: cached.value, fetchedAt: cached.fetchedAt, fromCache: true };

  const fail = (reason: string, status: 'error' | 'rate-limited' = 'error'): BuildCodeResult => {
    R.markDataSource(BUILD_SITES_KEY, { ok: false, error: `${link.site}: ${reason}`, status });
    return { ok: false, reason };
  };
  const wait = (lastRequest.get(link.site) ?? 0) + MIN_INTERVAL_MS - Date.now();
  if (wait > 0) await new Promise((r) => setTimeout(r, wait));
  lastRequest.set(link.site, Date.now());

  let res: Response;
  try {
    res = await fetch(link.rawUrl, { headers: { Accept: 'text/plain', 'User-Agent': `ExileCompanion/${APP_VERSION} (Build-Import)` }, signal: AbortSignal.timeout(15000), redirect: 'error' });
  } catch (e: any) {
    // In der Browser-Ausgabe (Artifact) sind Abrufe fremder Seiten grundsätzlich gesperrt.
    if (typeof (globalThis as { document?: unknown }).document !== 'undefined') return fail('Diese Browser-Ausgabe kann keine fremden Seiten abrufen – das geht nur in der lokalen Installation.');
    return fail(`${link.site} ist von hier nicht erreichbar (${e?.cause?.code ?? e?.name ?? 'Netzwerkfehler'}).`);
  }
  if (res.headers.get('cf-mitigated') || res.status === 403) return fail(`${link.site} hat den Abruf mit einer Bot-Prüfung beantwortet. Die App umgeht sie nicht.`);
  if (res.status === 429) return fail(`${link.site} begrenzt gerade die Abrufe.`, 'rate-limited');
  if (res.status === 404) return fail(`Unter diesem Link gibt es bei ${link.site} keinen Build (HTTP 404).`);
  if (!res.ok) return fail(`${link.site} antwortet mit HTTP ${res.status}.`);
  if (Number(res.headers.get('content-length') ?? 0) > MAX_BYTES) return fail('Die Antwort ist größer als erwartet.');
  const text = (await res.text()).trim();
  if (text.length > MAX_BYTES) return fail('Die Antwort ist größer als erwartet.');
  if (!C.looksLikePobCode(text) && !/^<\?xml|^<PathOfBuilding/.test(text)) return fail(`Die Antwort von ${link.site} ist kein Path-of-Building-Code.`);
  R.cacheSet(cacheKey, text, 600);
  R.markDataSource(BUILD_SITES_KEY, { ok: true });
  return { ok: true, code: text, fetchedAt: new Date().toISOString(), fromCache: false };
}
