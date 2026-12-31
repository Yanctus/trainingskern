// Chat mit dem Assistenten: Verlauf, Eingabe, Ergebnis-Karten und Bestätigung vorgeschlagener Änderungen.
import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { Send, Trash2 } from 'lucide-react';
import { api, transport, useAct, useCharQuery, type AiStatus, type ChatCard, type ChatMessage, type PendingAction } from './api.ts';
import { Badge, Button, Confirm, Delta, Meter, Note, Query, currency, fmt, fmtDate, useRun } from './ui.tsx';
import { EvaluationView, RecCard, TradeFilterView, VerdictBox } from './game.tsx';

const SUGGESTIONS = ['Was sollte ich als Nächstes verbessern?', 'Warum fehlt mir Spirit?', 'Welche Support Gems fehlen?', 'Kann ich T15 laufen?', 'Was ist mein größtes defensives Problem?', 'Erstelle ein XP-Farming-Setup.', 'Welches Upgrade lohnt sich für maximal 20 Divine?', 'Vergleiche meine beiden Ringe.'];

function PendingCard({ action, done }: { action: PendingAction; done?: boolean }) {
  const run = useRun();
  const confirm = useAct(() => api(`/pending/${action.id}/confirm`, { method: 'POST' }));
  const reject = useAct(() => api(`/pending/${action.id}/reject`, { method: 'POST' }));
  return (
    <div className="stack tight">
      <p><strong>{action.summary}</strong></p>
      {action.payload?.reason && <p className="small muted">{action.payload.reason}</p>}
      {action.payload?.verdict && <p className="small">{action.payload.verdict}</p>}
      {done ? <p className="small muted">Bereits bearbeitet.</p> : (
        <div className="row tight">
          <Button variant="primary" size="sm" busy={confirm.isPending} onClick={() => run(confirm.mutateAsync(), 'Ausrüstung geändert.')}>Bestätigen und ausrüsten</Button>
          <Button size="sm" busy={reject.isPending} onClick={() => run(reject.mutateAsync(), 'Vorschlag verworfen.')}>Verwerfen</Button>
        </div>
      )}
      <p className="xs faint">Die gespeicherte Ausrüstung ändert sich erst mit deiner Bestätigung.</p>
    </div>
  );
}

function CardBody({ card, pendingIds }: { card: ChatCard; pendingIds: Set<string> }) {
  const d = card.data;
  switch (card.type) {
    case 'recommendations': return <div className="stack tight">{(d as any[]).map((r, i) => <RecCard key={r.id} rec={r} rank={i + 1} compact />)}{!d.length && <p className="muted">Keine offenen Empfehlungen.</p>}</div>;
    case 'evaluation': return d ? <div className="stack tight"><VerdictBox v={d.verdict} /><div className="chips">{(d.deltas as any[]).slice(0, 8).map((x) => <span key={x.key} className="chip"><span className="en" lang="en">{x.label}</span><Delta value={x.delta} higherIsBetter={x.higherIsBetter} /></span>)}</div></div> : null;
    case 'tradeFilter': return <TradeFilterView view={d} />;
    case 'pendingAction': return <PendingCard action={d.action} done={!pendingIds.has(d.action.id)} />;
    case 'overview': return (
      <div className="stack tight">
        {(d.resistances as any[]).map((r) => <Meter key={r.key} label={r.label} value={r.total} target={r.cap} unit=" %" tone={r.key.replace('Res', '')} />)}
        {d.spirit && <Meter label="Spirit" value={d.spirit.available} target={d.spirit.reserved} tone="spirit" />}
      </div>
    );
    case 'passives': return <ul className="bullets">{(d.groups as any[]).map((g, n) => <li key={n}>{g.goal ? <><strong className="en" lang="en">{g.goal}</strong> <span className="muted">{g.points} {g.points === 1 ? 'Punkt' : 'Punkte'}</span></> : <span className="en" lang="en">{(g.path as string[]).join(' · ')}</span>}</li>)}{!d.groups.length && <li>Keine offenen Punkte.</li>}</ul>;
    case 'skills': return <ul className="bullets">{(d as any[]).slice(0, 8).map((i, n) => <li key={n}>{i.text}</li>)}{!d.length && <li>Keine offenen Punkte.</li>}</ul>;
    case 'leveling': return <div className="stack tight"><p>Empfohlen: <strong className="en" lang="en">Waystone Tier {d.recommendedTier}</strong> · {d.waystone.tabletSlots} Tablet-Slot(s)</p><ul className="bullets">{(d.tablets as any[]).map((t) => <li key={t.slot} className="en" lang="en">{t.name}</li>)}</ul></div>;
    case 'farming': return <div className="stack tight"><p>{d.goal}</p><p className="small en">Waystones Tier {d.waystone.tierMin}–{d.waystone.tierMax} · {(d.tablets as any[]).map((t) => t.name).join(' · ')}</p></div>;
    case 'budget': return <ul className="bullets">{(d.entries as any[]).filter((e) => e.included).map((e) => <li key={e.recommendationId}>{e.title} – bis <span className="num">{fmt(e.amount)}</span> {currency(d.ref)}</li>)}</ul>;
    default: return null;
  }
}

function Message({ m, pendingIds }: { m: ChatMessage; pendingIds: Set<string> }) {
  return (
    <li className={`msg ${m.role}`}>
      <div className="msg-bubble">{m.content}</div>
      {m.meta.notice && <Note tone="warn">{m.meta.notice}</Note>}
      {m.meta.cards?.map((c, i) => (
        <div className="chat-card" key={i}>
          <div className="chat-card-head"><span>{c.title}</span>{c.link && <Link to={c.link} className="xs">Öffnen</Link>}</div>
          <div className="chat-card-body"><CardBody card={c} pendingIds={pendingIds} /></div>
        </div>
      ))}
      {m.role === 'assistant' && <div className="msg-meta"><Badge tone={m.meta.mode === 'claude' ? 'gold' : undefined}>{m.meta.mode === 'claude' ? `Claude${m.meta.model ? ` · ${m.meta.model}` : ''}` : 'Lokaler Assistent (Regeln)'}</Badge><span>{fmtDate(m.createdAt)}</span></div>}
    </li>
  );
}

export function ChatPanel({ characterId, seed, compact }: { characterId: string; seed?: { text: string; n: number } | null; compact?: boolean }) {
  const q = useCharQuery(characterId, 'chat', () => api<{ messages: ChatMessage[]; pending: PendingAction[]; ai: AiStatus }>(`/characters/${characterId}/chat`));
  const [text, setText] = useState('');
  const run = useRun();
  const send = useAct((t: string) => api(`/characters/${characterId}/chat`, { body: { text: t } }));
  const [clearing, setClearing] = useState(false);
  const clear = useAct(() => api(`/characters/${characterId}/chat`, { method: 'DELETE' }), { onDone: () => setClearing(false) });
  const logRef = useRef<HTMLUListElement>(null);
  const count = q.data?.messages.length ?? 0;
  useEffect(() => { logRef.current?.scrollTo({ top: logRef.current.scrollHeight }); }, [count, send.isPending]);
  const lastSeed = useRef(0);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  // In der Seitenleiste liegt der Fokus gleich im Feld; eine vorbereitete Frage wird eingetragen und mit Enter gesendet.
  useEffect(() => { if (compact) inputRef.current?.focus(); }, [compact]);
  useEffect(() => { if (seed && seed.n !== lastSeed.current) { lastSeed.current = seed.n; setText(seed.text); inputRef.current?.focus(); } }, [seed]);
  const submit = async (t: string) => {
    const v = t.trim();
    if (!v || send.isPending) return;
    setText('');
    const ok = await run(send.mutateAsync(v));
    if (!ok) setText(v);
  };
  return (
    <div className={`chat${compact ? '' : ' page'}`}>
      <Query q={q} label="Verlauf wird geladen …">
        {(d) => {
          const pendingIds = new Set(d.pending.map((p) => p.id));
          return (
            <>
              <ul className="chat-log" ref={logRef} aria-live="polite">
                {!d.messages.length && (
                  <li className="stack tight">
                    <Note>{d.ai.configured && d.ai.enabled
                      ? d.ai.source === 'host'
                        ? <>Der Assistent fragt Claude über dein Claude-Konto; vor der ersten Frage wirst du um Zustimmung gebeten. Zahlen stammen immer aus der Berechnungslogik der App – Claude erklärt und berät.</>
                        : <>Der Assistent nutzt die Claude API ({d.ai.model}). Zahlen stammen immer aus der Berechnungslogik der App – Claude erklärt und berät.</>
                      : transport.local
                        ? <>Hier antwortet der lokale Assistent (Regeln) auf feste Fragetypen. {d.ai.configured ? <>Claude ist unter <Link to="/einstellungen">Einstellungen</Link> ausgeschaltet.</> : 'Claude steht in dieser Ansicht nicht zur Verfügung.'}</>
                        : <>Ohne Claude-API-Schlüssel antwortet der lokale Assistent (Regeln) auf feste Fragetypen. Frei formulierte Fragen beantwortet der Assistent, sobald du unter <Link to="/einstellungen">Einstellungen</Link> einen Schlüssel hinterlegst.</>}
                    </Note>
                  </li>
                )}
                {d.messages.map((m) => <Message key={m.id} m={m} pendingIds={pendingIds} />)}
                {send.isPending && <li className="msg"><div className="msg-bubble muted"><span className="spinner" aria-hidden /> Der Assistent wertet deine Daten aus …</div></li>}
              </ul>
              {(!d.messages.length || !compact) && <div className="suggestions">{SUGGESTIONS.slice(0, compact ? 5 : 8).map((s) => <button key={s} type="button" className="suggestion" onClick={() => submit(s)}>{s}</button>)}</div>}
            </>
          );
        }}
      </Query>
      <form className="chat-form" onSubmit={(e) => { e.preventDefault(); submit(text); }}>
        <label className="sr-only" htmlFor={`chat-input-${compact ? 'dock' : 'page'}`}>Frage an den Assistenten</label>
        <textarea ref={inputRef} id={`chat-input-${compact ? 'dock' : 'page'}`} className="textarea" rows={compact ? 2 : 3} value={text} placeholder="Frage stellen oder Item-Text einfügen …" onChange={(e) => setText(e.target.value)} onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); submit(text); } }} />
        <Button type="submit" variant="primary" iconOnly icon={<Send />} busy={send.isPending} disabled={!text.trim()}>Senden</Button>
        {count > 0 && <Button variant="ghost" iconOnly icon={<Trash2 />} onClick={() => setClearing(true)}>Verlauf löschen</Button>}
      </form>
      <Confirm open={clearing} title="Verlauf löschen?" confirmLabel="Verlauf löschen" danger busy={clear.isPending} onClose={() => setClearing(false)} onConfirm={() => run(clear.mutateAsync(), 'Verlauf gelöscht.')}>
        <p>Alle Nachrichten dieses Charakters werden gelöscht. Offene Vorschläge des Assistenten verfallen dabei.</p>
      </Confirm>
    </div>
  );
}
