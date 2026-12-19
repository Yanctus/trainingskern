// KI-Assistent über die Claude API (optional). Claude erklärt und berät; gerechnet wird ausschließlich in den Werkzeugen.
// Die Schleife läuft bewusst im eigenen Server: Charakterdaten bleiben lokal, und Änderungen an der Ausrüstung
// entstehen nur als Vorschlag, den der Benutzer in der App bestätigt.
import Anthropic from '@anthropic-ai/sdk';
import { jsonSchemaOutputFormat } from '@anthropic-ai/sdk/helpers/json-schema';
import { getSecret, hasSecret } from '../crypto.ts';
import * as R from '../repo.ts';
import { HttpError } from '../services.ts';
import { TOOLS, runTool, type Card } from './tools.ts';

export const AI_SECRET = 'anthropic.apiKey';

/**
 * Zugang aus der Umgebung des Servers: API-Schlüssel bzw. Token als Variable oder – mit EXILE_CLAUDE_LOGIN=1 –
 * die Anmeldung aus `ant auth login`, die das SDK ohne Argumente selbst findet.
 */
const envCredentials = () => Boolean(process.env.ANTHROPIC_API_KEY || process.env.ANTHROPIC_AUTH_TOKEN || process.env.ANTHROPIC_PROFILE || process.env.EXILE_CLAUDE_LOGIN === '1');

export function aiStatus(): { configured: boolean; enabled: boolean; source: 'stored' | 'environment' | 'none'; model: string } {
  const s = R.getSettings();
  const source = hasSecret(AI_SECRET) ? 'stored' : envCredentials() ? 'environment' : 'none';
  return { configured: source !== 'none', enabled: s.aiEnabled, source, model: s.aiModel };
}

function client(): Anthropic {
  const stored = getSecret(AI_SECRET);
  if (stored) return new Anthropic({ apiKey: stored });
  if (envCredentials()) return new Anthropic();
  throw new HttpError(409, 'Kein Claude-API-Schlüssel hinterlegt.');
}

const SYSTEM = `Du bist der Assistent von „Exile Companion“, einer App zur Build-, Gear-, Trade- und Endgame-Planung für Path of Exile 2.

Deine Rolle: erklären und beraten. Die Berechnungslogik der App ist die einzige Quelle für Zahlen – du erreichst sie über die Werkzeuge.

Regeln:
- Rufe für jede Frage zum Charakter die passenden Werkzeuge auf, bevor du antwortest. Nenne nur Zahlen, die ein Werkzeug geliefert hat, und übernimm deren Kennzeichnung (berechnet, geschätzt, unbekannt).
- Die App berechnet keinen Schaden. Nenne nie DPS-Werte oder prozentuale Schadensverbesserungen, auch nicht geschätzt; sag stattdessen, dass der Schaden nicht berechnet wird, und nenne die geänderten Modifikatoren.
- Es gibt keine Live-Angebote und keine Marktpreise für seltene Items. Erfinde keine Preise, Angebote oder Verfügbarkeiten. Für Käufe bereitest du mit build_trade_search einen Filter vor; gesucht und gekauft wird vom Benutzer selbst auf der offiziellen Handelsseite.
- Du änderst keine gespeicherte Ausrüstung. Wenn der Benutzer ein Item übernehmen will, nutze propose_equipment_change und weise darauf hin, dass er den Vorschlag in der App bestätigen muss.
- Die App automatisiert keine Spielaktionen und greift nicht in den Spielclient ein. Lehne entsprechende Wünsche freundlich ab.
- Spielregeln mit dem Status „Drittquelle“ oder „widersprüchlich“ gibst du mit diesem Vorbehalt weiter.
- Wenn Daten fehlen (z. B. unbekannte Werte), sag, was fehlt und wo der Benutzer es in der App ergänzt.

Stil: Antworte auf Deutsch, knapp und konkret, das Wichtigste zuerst. Item-Namen, Skill-Namen, Modifikatoren und Trade-Filter bleiben englisch, genau wie im Spiel. Die App zeigt die Ergebnisse der Werkzeuge zusätzlich als Karten unter deiner Antwort – wiederhole deshalb keine langen Listen, sondern ordne ein und begründe.`;

const FALLBACK_MODELS = new Set(['claude-fable-5-2', 'claude-fable-5-1', 'claude-opus-5-5', 'claude-opus-5', 'claude-sonnet-5-5']);

export interface AssistantReply { text: string; cards: Card[]; mode: 'claude' | 'local'; model?: string; toolCalls?: string[]; notice?: string }

export async function askClaude(characterId: string, userText: string, history: R.ChatMessage[]): Promise<AssistantReply> {
  const settings = R.getSettings();
  const anthropic = client();
  const messages: Anthropic.Beta.BetaMessageParam[] = [];
  for (const m of history.slice(-12)) {
    if (!m.content.trim()) continue;
    messages.push({ role: m.role, content: m.content });
  }
  messages.push({ role: 'user', content: userText });
  const tools: Anthropic.Beta.BetaTool[] = TOOLS.map((t) => ({ name: t.name, description: t.description, input_schema: t.input_schema }));
  const cards: Card[] = [];
  const toolCalls: string[] = [];
  const useFallback = FALLBACK_MODELS.has(settings.aiModel);

  for (let i = 0; i < 8; i++) {
    const response = await anthropic.beta.messages.create({
      model: settings.aiModel,
      max_tokens: 16000,
      output_config: { effort: 'medium' },
      system: [{ type: 'text', text: SYSTEM, cache_control: { type: 'ephemeral' } }],
      tools,
      messages,
      // Lehnt ein Sicherheitsfilter die Anfrage ab, beantwortet sie serverseitig ein Ersatzmodell
      ...(useFallback ? { betas: ['server-side-fallback-2026-07-01'], fallbacks: 'default' as const } : {}),
    });
    const text = response.content.filter((b): b is Anthropic.Beta.BetaTextBlock => b.type === 'text').map((b) => b.text).join('\n').trim();
    if (response.stop_reason === 'refusal') {
      return { text: text || 'Diese Anfrage wurde vom Modell abgelehnt. Formuliere sie bitte anders oder nutze die Seiten der App direkt.', cards, mode: 'claude', model: response.model, toolCalls };
    }
    if (response.stop_reason === 'pause_turn') { messages.push({ role: 'assistant', content: response.content }); continue; }
    const uses = response.content.filter((b): b is Anthropic.Beta.BetaToolUseBlock => b.type === 'tool_use');
    if (response.stop_reason !== 'tool_use' || !uses.length) {
      return { text: text || 'Dazu habe ich keine Antwort erhalten.', cards, mode: 'claude', model: response.model, toolCalls, notice: response.stop_reason === 'max_tokens' ? 'Die Antwort wurde wegen der Längenbegrenzung gekürzt.' : undefined };
    }
    messages.push({ role: 'assistant', content: response.content });
    const results: Anthropic.Beta.BetaToolResultBlockParam[] = uses.map((u) => {
      const out = runTool(characterId, u.name, u.input);
      toolCalls.push(u.name);
      if (out.card) cards.push(out.card);
      const failed = typeof out.result === 'object' && out.result !== null && 'error' in out.result;
      return { type: 'tool_result', tool_use_id: u.id, content: JSON.stringify(out.result), ...(failed ? { is_error: true } : {}) };
    });
    messages.push({ role: 'user', content: results });
  }
  return { text: 'Ich habe mehrere Auswertungen angestoßen, bin aber zu keinem Abschluss gekommen. Die Karten unten zeigen die berechneten Ergebnisse.', cards, mode: 'claude', toolCalls };
}

/** Übersetzt SDK-Fehler in verständliche Meldungen (ohne Schlüssel oder Rohdaten preiszugeben). */
export function describeAiError(e: unknown): string {
  if (e instanceof Anthropic.AuthenticationError) return 'Der Claude-API-Schlüssel wurde abgelehnt. Bitte unter Einstellungen → KI-Assistent prüfen.';
  if (e instanceof Anthropic.PermissionDeniedError) return 'Der API-Schlüssel hat keinen Zugriff auf dieses Modell.';
  if (e instanceof Anthropic.NotFoundError) return 'Das eingestellte Modell wurde nicht gefunden. Bitte unter Einstellungen → KI-Assistent prüfen.';
  if (e instanceof Anthropic.RateLimitError) return 'Rate-Limit der Claude API erreicht. Bitte kurz warten.';
  if (e instanceof Anthropic.BadRequestError) return `Die Claude API hat die Anfrage abgelehnt (${e.message.slice(0, 160)}).`;
  if (e instanceof Anthropic.APIConnectionError) return 'Die Claude API ist nicht erreichbar.';
  if (e instanceof Anthropic.APIError) return `Fehler der Claude API (HTTP ${e.status ?? '?'}).`;
  if (e instanceof HttpError) return e.message;
  return 'Unerwarteter Fehler beim KI-Assistenten.';
}

// ------------------------------------------------------------------ Screenshot-Auswertung
const STAT_KEYS = ['level', 'life', 'mana', 'energyShield', 'armour', 'evasion', 'spirit', 'str', 'dex', 'int', 'fireRes', 'coldRes', 'lightningRes', 'chaosRes'] as const;
const EXTRACTION_SCHEMA = {
  type: 'object',
  properties: {
    kind: { type: 'string', enum: ['item', 'character_sheet', 'skills', 'other'], description: 'Was der Screenshot zeigt' },
    item_text: { type: ['string', 'null'], description: 'Falls ein Item-Tooltip zu sehen ist: das Item im Format der Spiel-Zwischenablage (Item Class, Rarity, Name, Basis, Abschnitte mit --------, Requirements, Item Level, Modifikatoren – implizite mit „(implicit)“). Nur sicher lesbare Zeilen.' },
    stats: {
      type: 'object',
      description: 'Falls ein Charakterbogen zu sehen ist: die ablesbaren Werte, sonst null je Feld.',
      properties: Object.fromEntries(STAT_KEYS.map((k) => [k, { type: ['number', 'null'] as const }])),
      required: STAT_KEYS,
      additionalProperties: false,
    },
    skills: { type: 'array', description: 'Falls Skills zu sehen sind', items: { type: 'object', properties: { name: { type: 'string' }, level: { type: ['number', 'null'] }, supports: { type: 'array', items: { type: 'string' } } }, required: ['name', 'level', 'supports'], additionalProperties: false } },
    unreadable: { type: 'array', items: { type: 'string' }, description: 'Stellen, die nicht sicher lesbar waren' },
    summary: { type: 'string', description: 'Ein Satz auf Deutsch: was erkannt wurde' },
  },
  required: ['kind', 'item_text', 'stats', 'skills', 'unreadable', 'summary'],
  additionalProperties: false,
} as const;

export interface ScreenshotExtraction { kind: 'item' | 'character_sheet' | 'skills' | 'other'; item_text: string | null; stats: Record<string, number | null>; skills: { name: string; level: number | null; supports: string[] }[]; unreadable: string[]; summary: string }

export async function extractScreenshot(data: Uint8Array, mime: string): Promise<{ extraction: ScreenshotExtraction; model: string }> {
  const media = (['image/png', 'image/jpeg', 'image/webp', 'image/gif'] as const).find((m) => m === mime);
  if (!media) throw new HttpError(415, 'Für die Auswertung werden PNG, JPEG, WebP oder GIF unterstützt.');
  const response = await client().messages.parse({
    model: R.getSettings().aiModel,
    max_tokens: 16000,
    output_config: { effort: 'medium', format: jsonSchemaOutputFormat(EXTRACTION_SCHEMA) },
    system: 'Du liest Screenshots aus Path of Exile 2 aus. Übertrage nur, was eindeutig lesbar ist, in englischer Originalschreibweise. Rate keine Zahlen: Unsicheres kommt in „unreadable“, nicht in die Werte. Resistenzen als ungedeckelten Gesamtwert, falls angezeigt, sonst den angezeigten Wert.',
    messages: [{ role: 'user', content: [{ type: 'image', source: { type: 'base64', media_type: media, data: Buffer.from(data).toString('base64') } }, { type: 'text', text: 'Lies diesen Screenshot aus.' }] }],
  });
  if (response.stop_reason === 'refusal' || !response.parsed_output) throw new HttpError(502, 'Der Screenshot konnte nicht ausgewertet werden.');
  return { extraction: response.parsed_output as unknown as ScreenshotExtraction, model: response.model };
}
