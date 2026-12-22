// Offizielle Path of Exile API: OAuth 2.1 mit PKCE (öffentlicher Client) und Charakter-Endpunkte für PoE2.
// Es werden nur dokumentierte Endpunkte genutzt; Tokens liegen verschlüsselt in der Datenbank.
import { createHash, randomBytes } from 'node:crypto';
import { deleteSecret, getSecret, setSecret } from '../crypto.ts';
import * as R from '../repo.ts';
import { HttpError } from '../services.ts';
import { APP_VERSION, fetchJson } from './http.ts';

const AUTH_URL = 'https://www.pathofexile.com/oauth/authorize';
const TOKEN_URL = 'https://www.pathofexile.com/oauth/token';
const API = 'https://api.pathofexile.com';
const SCOPES = 'account:profile account:characters';
const SECRET = 'poe.oauth';

interface TokenSet { accessToken: string; refreshToken?: string; expiresAt: number; scope: string; username?: string }
const pending = new Map<string, { verifier: string; redirectUri: string; createdAt: number }>();
const b64url = (b: Buffer) => b.toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');

function userAgent(): string {
  const s = R.getSettings();
  if (!s.poeClientId) throw new HttpError(409, 'Keine OAuth-Client-ID hinterlegt. Trage unter Einstellungen → Offizielle API die Client-ID deiner bei Grinding Gear Games registrierten Anwendung ein.');
  if (!s.poeContact) throw new HttpError(409, 'Die API-Richtlinien verlangen eine Kontaktangabe im User-Agent. Trage sie unter Einstellungen → Offizielle API ein.');
  return `OAuth ${s.poeClientId}/${APP_VERSION} (contact: ${s.poeContact})`;
}

export function redirectUri(port: number) { return `http://127.0.0.1:${port}/api/oauth/poe/callback`; }

export function startAuth(port: number): { url: string } {
  userAgent();
  const s = R.getSettings();
  const verifier = b64url(randomBytes(32));
  const state = b64url(randomBytes(16));
  for (const [k, v] of pending) if (Date.now() - v.createdAt > 10 * 60_000) pending.delete(k);
  pending.set(state, { verifier, redirectUri: redirectUri(port), createdAt: Date.now() });
  const q = new URLSearchParams({
    client_id: s.poeClientId, response_type: 'code', scope: SCOPES, state, redirect_uri: redirectUri(port),
    code_challenge: b64url(createHash('sha256').update(verifier).digest()), code_challenge_method: 'S256',
  });
  return { url: `${AUTH_URL}?${q}` };
}

async function tokenRequest(params: Record<string, string>): Promise<TokenSet> {
  const s = R.getSettings();
  const body = new URLSearchParams({ client_id: s.poeClientId, ...params }).toString();
  const { data } = await fetchJson<any>('poe-api', TOKEN_URL, { method: 'POST', body, headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'User-Agent': userAgent() } });
  if (typeof data?.access_token !== 'string') throw new HttpError(502, 'Die Token-Antwort enthält kein Zugriffstoken.');
  const t: TokenSet = { accessToken: data.access_token, refreshToken: typeof data.refresh_token === 'string' ? data.refresh_token : undefined, expiresAt: Date.now() + (Number(data.expires_in) || 3600) * 1000, scope: String(data.scope ?? SCOPES), username: typeof data.username === 'string' ? data.username : undefined };
  setSecret(SECRET, JSON.stringify(t));
  return t;
}

export async function finishAuth(code: string, state: string): Promise<{ username?: string }> {
  const p = pending.get(state);
  if (!p) throw new HttpError(400, 'Unbekannter oder abgelaufener Anmeldevorgang. Bitte die Anmeldung neu starten.');
  pending.delete(state);
  const t = await tokenRequest({ grant_type: 'authorization_code', code, redirect_uri: p.redirectUri, scope: SCOPES, code_verifier: p.verifier });
  return { username: t.username };
}

async function token(): Promise<string> {
  const raw = getSecret(SECRET);
  if (!raw) throw new HttpError(401, 'Nicht mit dem PoE-Konto verbunden.');
  let t = JSON.parse(raw) as TokenSet;
  if (t.expiresAt - 60_000 < Date.now()) {
    if (!t.refreshToken) { deleteSecret(SECRET); throw new HttpError(401, 'Die Anmeldung ist abgelaufen. Bitte neu verbinden.'); }
    t = await tokenRequest({ grant_type: 'refresh_token', refresh_token: t.refreshToken });
  }
  return t.accessToken;
}

export function status(): { connected: boolean; username?: string; expiresAt?: string; scope?: string } {
  const raw = getSecret(SECRET);
  if (!raw) return { connected: false };
  try {
    const t = JSON.parse(raw) as TokenSet;
    return { connected: true, username: t.username, expiresAt: new Date(t.expiresAt).toISOString(), scope: t.scope };
  } catch { return { connected: false }; }
}
export function disconnect() { deleteSecret(SECRET); R.cacheDelete('poe-api:'); }

const authHeaders = async () => ({ Authorization: `Bearer ${await token()}`, 'User-Agent': userAgent() });

export async function listCharacters(force = false) {
  const r = await fetchJson<any>('poe-api', `${API}/character/poe2`, { headers: await authHeaders(), cacheKey: 'poe-api:characters', ttlSeconds: 120, force });
  if (!Array.isArray(r.data?.characters)) throw new HttpError(502, 'Unerwartete Antwort der API: Feld „characters“ fehlt.');
  return { ...r, data: (r.data.characters as any[]).map((c) => ({ name: String(c.name), className: String(c.class ?? ''), level: Number(c.level) || 0, league: String(c.league ?? '') })) };
}

export async function getCharacter(name: string, force = false) {
  const r = await fetchJson<any>('poe-api', `${API}/character/poe2/${encodeURIComponent(name)}`, { headers: await authHeaders(), cacheKey: `poe-api:character:${name}`, ttlSeconds: 60, force });
  if (!r.data?.character) throw new HttpError(502, 'Unerwartete Antwort der API: Feld „character“ fehlt.');
  return r;
}
