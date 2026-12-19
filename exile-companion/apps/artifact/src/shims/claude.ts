// Browser-Fassung von apps/server/src/assistant/claude.ts. In der Browser-Ausgabe gibt es keinen API-Schlüssel:
// Claude wird über die Seite erreicht, in der das Artefakt läuft – auf dem Konto des Betrachters und erst nach dessen Zustimmung.
// Regeln, Werkzeuge und Antwortformat sind dieselben wie in der lokalen Installation; gerechnet wird weiter nur in den Werkzeugen.
import * as R from '../../../server/src/repo.ts';
import { HttpError } from '../../../server/src/services.ts';
import { TOOLS, runTool, type Card } from '../../../server/src/assistant/tools.ts';
import { EXTRACTION_SCHEMA, EXTRACTION_SYSTEM, STAT_KEYS, SYSTEM, type AiStatus, type AssistantReply, type ScreenshotExtraction } from '../../../server/src/assistant/prompt.ts';

export type { AiStatus, AssistantReply, ScreenshotExtraction };
export const AI_SECRET = 'anthropic.apiKey';

interface Turn { role: 'user' | 'assistant'; content: string }
interface SampleOptions { tools?: { name: string; description: string; inputSchema?: unknown; execute: (input: Record<string, unknown>) => unknown }[]; images?: Blob[]; cache?: false }
interface Sample {
  (input: string | Turn[], options?: SampleOptions): Promise<{ text: string; truncated: boolean }>;
  json<T = unknown>(input: string | Turn[], options?: SampleOptions): Promise<T>;
  limits(): Promise<{ images?: unknown; tools?: { maxCount: number } }>;
}

/** Was die einbettende Seite gerade anbietet. `changed` meldet der Oberfläche, dass sich der Status geändert hat. */
export const host = { sample: null as Sample | null, tools: 0, images: false, changed: () => {} };
const MODEL = 'über dein Claude-Konto';

/** Fragt die einbettende Seite, ob sie Claude anbietet. Das kostet nichts und fragt den Betrachter noch nichts. */
export async function connectClaude(): Promise<void> {
  try {
    const claude = (globalThis as any).claude;
    if (typeof claude?.use !== 'function') return;
    const sample: Sample | null = await claude.use('sample');
    if (!sample) return;
    const limits = await sample.limits().catch(() => null);
    host.sample = sample;
    host.tools = limits?.tools?.maxCount ?? 0;
    host.images = Boolean(limits?.images);
    host.changed();
  } catch { /* ohne Claude antwortet der lokale Assistent */ }
}

export function aiStatus(): AiStatus {
  const ok = Boolean(host.sample && host.tools > 0);
  return { configured: ok, enabled: R.getSettings().aiEnabled, source: ok ? 'host' : 'none', model: MODEL };
}

const HOST_NOTE = '\n\nHinweis zur Umgebung: Du läufst in der Browser-Ausgabe der App. Die offizielle Path-of-Exile-API und poe.ninja sind hier nicht angebunden; Wechselkurse trägt der Benutzer von Hand ein.';

export async function askClaude(characterId: string, userText: string, history: R.ChatMessage[]): Promise<AssistantReply> {
  const sample = host.sample;
  if (!sample || host.tools <= 0) throw new HttpError(409, 'Claude ist in dieser Ansicht nicht verfügbar.');
  // Es gibt hier keine eigene System-Rolle: Die Regeln stehen als erste Nachricht vor dem Gespräch.
  const turns: Turn[] = [{ role: 'user', content: SYSTEM + HOST_NOTE }];
  for (const m of history.slice(-12)) if (m.content.trim()) turns.push({ role: m.role, content: m.content });
  turns.push({ role: 'user', content: userText });
  const cards: Card[] = [];
  const toolCalls: string[] = [];
  const tools = TOOLS.slice(0, host.tools).map((t) => ({
    name: t.name,
    description: t.description,
    inputSchema: t.input_schema,
    execute: (input: Record<string, unknown>) => {
      const out = runTool(characterId, t.name, input);
      toolCalls.push(t.name);
      if (out.card) cards.push(out.card);
      const failed = typeof out.result === 'object' && out.result !== null && 'error' in out.result;
      if (failed) throw new Error(String((out.result as { error: unknown }).error));
      return out.result;
    },
  }));
  const res = await sample(turns, { tools, cache: false });
  return { text: res.text.trim() || 'Dazu habe ich keine Antwort erhalten.', cards, mode: 'claude', model: MODEL, toolCalls, notice: res.truncated ? 'Die Antwort wurde wegen der Längenbegrenzung gekürzt.' : undefined };
}

/** Übersetzt die Fehlercodes der einbettenden Seite in verständliche Meldungen. Dauerhafte Absagen blenden Claude für diese Ansicht aus. */
export function describeAiError(e: unknown): string {
  if (e instanceof HttpError) return e.message;
  const err = (e ?? {}) as { code?: string; reason?: string };
  switch (err.code) {
    case 'not_granted': case 'sampling_disabled': case 'not_declared': case 'capability_disabled': case 'capability_removed':
      host.sample = null; host.changed();
      return 'Claude ist für diese Seite nicht freigegeben.';
    case 'tools_unavailable':
      host.tools = 0; host.changed();
      return 'Claude kann in dieser Ansicht nicht auf die Berechnungen der App zugreifen.';
    case 'images_unavailable':
      host.images = false; host.changed();
      return 'In dieser Ansicht können keine Bilder an Claude gesendet werden.';
    case 'rate_limited': return err.reason === 'usage_limit' ? 'Das Nutzungslimit deines Claude-Kontos ist erreicht.' : 'Zu viele Anfragen an Claude. Bitte kurz warten.';
    case 'session_expired': return 'Deine Anmeldung bei Claude ist abgelaufen. Bitte melde dich neu an.';
    case 'refused': return 'Claude hat diese Anfrage abgelehnt. Formuliere sie bitte anders.';
    case 'prompt_too_large': return 'Die Anfrage war für Claude zu umfangreich.';
    case 'image_rejected': return 'Claude konnte dieses Bild nicht annehmen (Format oder Größe).';
    case 'invalid_json': case 'empty_completion': return 'Claude hat keine verwertbare Antwort geliefert. Bitte versuche es erneut.';
    case 'cancelled': return 'Die Anfrage wurde abgebrochen.';
    default: return 'Claude ist gerade nicht erreichbar.';
  }
}

// ------------------------------------------------------------------ Screenshot-Auswertung
const KINDS = ['item', 'character_sheet', 'skills', 'other'] as const;
const strings = (v: unknown): string[] => (Array.isArray(v) ? v.filter((x): x is string => typeof x === 'string') : []);
const num = (v: unknown): number | null => (typeof v === 'number' && Number.isFinite(v) ? v : null);

/** Die Antwort wird hier nicht vom Dienst gegen das Schema geprüft – deshalb übernimmt die App nur Felder im erwarteten Typ. */
function normalize(v: unknown): ScreenshotExtraction {
  const o = (v && typeof v === 'object' ? v : {}) as Record<string, unknown>;
  const stats = (o.stats && typeof o.stats === 'object' ? o.stats : {}) as Record<string, unknown>;
  return {
    kind: KINDS.find((k) => k === o.kind) ?? 'other',
    item_text: typeof o.item_text === 'string' && o.item_text.trim() ? o.item_text : null,
    stats: Object.fromEntries(STAT_KEYS.map((k) => [k, num(stats[k])])),
    skills: (Array.isArray(o.skills) ? o.skills : []).filter((s): s is Record<string, unknown> => Boolean(s) && typeof s === 'object' && typeof (s as any).name === 'string')
      .map((s) => ({ name: String(s.name), level: num(s.level), supports: strings(s.supports) })),
    unreadable: strings(o.unreadable),
    summary: typeof o.summary === 'string' ? o.summary : 'Screenshot ausgelesen.',
  };
}

export async function extractScreenshot(data: Uint8Array, mime: string): Promise<{ extraction: ScreenshotExtraction; model: string }> {
  const sample = host.sample;
  if (!sample || !host.images) throw new HttpError(409, 'Screenshots lassen sich in dieser Ansicht nicht automatisch auslesen. Der Screenshot bleibt als Referenz gespeichert.');
  if (!['image/png', 'image/jpeg', 'image/webp', 'image/gif'].includes(mime)) throw new HttpError(415, 'Für die Auswertung werden PNG, JPEG, WebP oder GIF unterstützt.');
  const prompt = `${EXTRACTION_SYSTEM}\n\nLies den angehängten Screenshot aus. Antworte nur mit einem JSON-Objekt, das diesem JSON-Schema entspricht (alle Felder angeben, keine weiteren):\n${JSON.stringify(EXTRACTION_SCHEMA)}`;
  const value = await sample.json(prompt, { images: [new Blob([data as BlobPart], { type: mime })], cache: false });
  return { extraction: normalize(value), model: MODEL };
}
