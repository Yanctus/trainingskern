// Chat-Ablauf: Nachricht speichern, Claude oder lokalen Assistenten wählen, Antwort mit Karten speichern.
import * as R from '../repo.ts';
import { aiStatus, askClaude, describeAiError, type AssistantReply } from './claude.ts';
import { askLocal } from './local.ts';

export async function chat(characterId: string, text: string): Promise<{ user: R.ChatMessage; assistant: R.ChatMessage }> {
  const history = R.listChat(characterId, 24);
  const user = R.addChat(characterId, 'user', text);
  const ai = aiStatus();
  let reply: AssistantReply;
  if (ai.configured && ai.enabled) {
    try {
      reply = await askClaude(characterId, text, history);
      R.markDataSource('anthropic', { ok: true });
    } catch (e) {
      const msg = describeAiError(e);
      R.markDataSource('anthropic', { ok: false, error: msg });
      reply = askLocal(characterId, text);
      reply.notice = `${msg} Diese Antwort stammt vom lokalen Assistenten.`;
    }
  } else {
    reply = askLocal(characterId, text);
  }
  const assistant = R.addChat(characterId, 'assistant', reply.text, { mode: reply.mode, model: reply.model, cards: reply.cards, toolCalls: reply.toolCalls, notice: reply.notice });
  return { user, assistant };
}
