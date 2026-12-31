// KI-Assistent über die Claude API (optional). Claude erklärt und berät; gerechnet wird ausschließlich in den Werkzeugen.
// Die Schleife läuft bewusst im eigenen Server: Charakterdaten bleiben lokal, und Änderungen an der Ausrüstung
// entstehen nur als Vorschlag, den der Benutzer in der App bestätigt.
import Anthropic from '@anthropic-ai/sdk';
import { jsonSchemaOutputFormat } from '@anthropic-ai/sdk/helpers/json-schema';
import { getSecret, hasSecret } from '../crypto.ts';
import * as R from '../repo.ts';
import { HttpError } from '../services.ts';
import { TOOLS, runTool, type Card } from './tools.ts';
import { EXTRACTION_SCHEMA, EXTRACTION_SYSTEM, GUIDE_SCHEMA, GUIDE_SYSTEM, SYSTEM, guideRequest, type AiStatus, type AssistantReply, type GuideExtraction, type GuideImage, type ScreenshotExtraction } from './prompt.ts';

export type { AiStatus, AssistantReply, GuideExtraction, GuideImage, ScreenshotExtraction };

export const AI_SECRET = 'anthropic.apiKey';

/**
 * Zugang aus der Umgebung des Servers: API-Schlüssel bzw. Token als Variable oder – mit EXILE_CLAUDE_LOGIN=1 –
 * die Anmeldung aus `ant auth login`, die das SDK ohne Argumente selbst findet.
 */
const envCredentials = () => Boolean(process.env.ANTHROPIC_API_KEY || process.env.ANTHROPIC_AUTH_TOKEN || process.env.ANTHROPIC_PROFILE || process.env.EXILE_CLAUDE_LOGIN === '1');

export function aiStatus(): AiStatus {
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

const FALLBACK_MODELS = new Set(['claude-fable-5-2', 'claude-fable-5-1', 'claude-opus-5-5', 'claude-opus-5', 'claude-sonnet-5-5']);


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
export async function extractScreenshot(data: Uint8Array, mime: string): Promise<{ extraction: ScreenshotExtraction; model: string }> {
  const media = (['image/png', 'image/jpeg', 'image/webp', 'image/gif'] as const).find((m) => m === mime);
  if (!media) throw new HttpError(415, 'Für die Auswertung werden PNG, JPEG, WebP oder GIF unterstützt.');
  const response = await client().messages.parse({
    model: R.getSettings().aiModel,
    max_tokens: 16000,
    output_config: { effort: 'medium', format: jsonSchemaOutputFormat(EXTRACTION_SCHEMA) },
    system: EXTRACTION_SYSTEM,
    messages: [{ role: 'user', content: [{ type: 'image', source: { type: 'base64', media_type: media, data: Buffer.from(data).toString('base64') } }, { type: 'text', text: 'Lies diesen Screenshot aus.' }] }],
  });
  if (response.stop_reason === 'refusal' || !response.parsed_output) throw new HttpError(502, 'Der Screenshot konnte nicht ausgewertet werden.');
  return { extraction: response.parsed_output as unknown as ScreenshotExtraction, model: response.model };
}

// ------------------------------------------------------------------ Ziel-Build aus Guide-Material
const IMAGE_TYPES = ['image/png', 'image/jpeg', 'image/webp', 'image/gif'] as const;
/** Liest Text und Screenshots, die der Benutzer selbst aus einem Guide kopiert hat. Die App ruft die Guide-Seite nicht ab. */
export async function extractGuide(text: string, images: GuideImage[]): Promise<{ extraction: GuideExtraction; model: string }> {
  const blocks: Anthropic.ContentBlockParam[] = images.map((img) => {
    const media = IMAGE_TYPES.find((m) => m === img.mime);
    if (!media) throw new HttpError(415, 'Für die Auswertung werden PNG, JPEG, WebP oder GIF unterstützt.');
    return { type: 'image', source: { type: 'base64', media_type: media, data: Buffer.from(img.data).toString('base64') } };
  });
  const response = await client().messages.parse({
    model: R.getSettings().aiModel,
    max_tokens: 16000,
    output_config: { effort: 'medium', format: jsonSchemaOutputFormat(GUIDE_SCHEMA) },
    system: GUIDE_SYSTEM,
    messages: [{ role: 'user', content: [...blocks, { type: 'text', text: guideRequest(text) }] }],
  });
  if (response.stop_reason === 'refusal' || !response.parsed_output) throw new HttpError(502, 'Das Material konnte nicht ausgewertet werden.');
  return { extraction: response.parsed_output as unknown as GuideExtraction, model: response.model };
}
