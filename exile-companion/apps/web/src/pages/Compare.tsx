// Item-Vergleich: links das aktuelle Item, rechts der Kandidat; mehrere Angebote vergleichen; Kauf simulieren.
import { useEffect, useState } from 'react';
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import { Plus, ShoppingCart, Trash2 } from 'lucide-react';
import { api, useAct, useCharQuery, type Evaluation, type Snapshot } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Confirm, Delta, Dialog, Empty, Note, Page, Panel, Query, SelectField, TextField, fmt, fmtDate, price as fmtPrice, useAsk, useRun } from '../ui.tsx';
import { EvaluationView, ItemInput, PriceInput, itemInputFilled, itemPayload, itemTitle, priceOf, type ItemInputValue, type PriceDraft } from '../game.tsx';

interface Candidates { results: (Evaluation & { candidateId: string; createdAt: string })[]; ranking: string[]; bestId: string | null }
interface Purchase { id: string; createdAt: string; slot: string | null; itemName: string; price: { amount: number; currency: string } | null; simulated: boolean; applied: boolean; note: string | null }
const TONE: Record<string, 'up' | 'warn' | 'down' | undefined> = { recommended: 'up', conditional: 'warn', neutral: undefined, 'not-recommended': 'down', blocked: 'down' };

function AddDialog({ slot, text = '', onClose }: { slot: string; text?: string; onClose: () => void }) {
  const { characterId, boot } = useApp();
  const [input, setInput] = useState<ItemInputValue>({ mode: 'text', text });
  const [s, setS] = useState(slot);
  const [p, setP] = useState<PriceDraft>({ amount: null, currency: 'divine' });
  const [note, setNote] = useState('');
  const run = useRun();
  const add = useAct(() => api(`/characters/${characterId}/candidates`, { body: { ...itemPayload(input), slot: s || undefined, price: priceOf(p), note: note.trim() || null } }), { onDone: onClose });
  return (
    <Dialog open onClose={onClose} title="Kandidat hinzufügen" wide footer={<><Button onClick={onClose}>Abbrechen</Button><Button variant="primary" busy={add.isPending} disabled={!itemInputFilled(input)} onClick={() => run(add.mutateAsync(), 'Kandidat hinzugefügt.')}>Zum Vergleich hinzufügen</Button></>}>
      <div className="stack">
        <Note>Füge ein Angebot von der Handelsseite ein (dort beim Item „Copy“ bzw. im Spiel Strg+C). Mehrere Items auf einmal: durch eine Leerzeile trennen. Preise trägst du selbst ein – die App ruft keine Angebote ab.</Note>
        <ItemInput value={input} onChange={setInput} category={s.replace(/\d+$/, '')} />
        <div className="grid c2">
          <SelectField label="Slot" value={s} onChange={setS} options={[{ value: '', label: 'Automatisch aus der Item-Art' }, ...boot.slots.map((x) => ({ value: x.id, label: x.label }))]} />
          <PriceInput label="Angebotspreis" value={p} onChange={setP} />
        </div>
        <TextField label="Notiz" value={note} onChange={setNote} placeholder="z. B. Verkäufer, Angebot vom …" />
      </div>
    </Dialog>
  );
}

export function ComparePage() {
  const { characterId, boot } = useApp();
  const [params, setParams] = useSearchParams();
  const slot = params.get('slot') ?? '';
  const q = useCharQuery(characterId, 'candidates', () => api<Candidates>(`/characters/${characterId}/candidates${slot ? `?slot=${slot}` : ''}`), [slot]);
  const hist = useCharQuery(characterId, 'history', () => api<{ snapshots: Snapshot[]; purchases: Purchase[] }>(`/characters/${characterId}/history`));
  const [sel, setSel] = useState<string | null>(null);
  const [adding, setAdding] = useState<{ text: string } | null>(null);
  // Ein überall in der App eingefügtes Item kommt hier an und öffnet den Dialog mit dem Text.
  const loc = useLocation();
  const nav = useNavigate();
  const ask = useAsk();
  const pasted = (loc.state as { paste?: string } | null)?.paste;
  useEffect(() => {
    if (pasted === undefined) return;
    setAdding({ text: pasted });
    nav(`${loc.pathname}${loc.search}`, { replace: true, state: null });
  }, [pasted, loc.pathname, loc.search, nav]);
  const [buying, setBuying] = useState<Evaluation | null>(null);
  const [applying, setApplying] = useState<Purchase | null>(null);
  const run = useRun();
  const purchase = useAct((v: { id: string; mode: 'simulate' | 'apply' }) => api(`/characters/${characterId}/candidates/${v.id}/purchase`, { body: { mode: v.mode } }), { onDone: () => setBuying(null) });
  const del = useAct((id: string) => api(`/candidates/${id}`, { method: 'DELETE' }));
  const applySim = useAct((id: string) => api(`/purchases/${id}/apply`, { method: 'POST' }), { onDone: () => setApplying(null) });
  const delPurchase = useAct((id: string) => api(`/purchases/${id}`, { method: 'DELETE' }));
  return (
    <Page title="Item-Vergleich" sub="Stelle Angebote deinem ausgerüsteten Item gegenüber: alle Wertänderungen, Anforderungen, Passung zum Ziel-Build und eine begründete Kaufempfehlung. „Kauf simulieren“ ändert deine Ausrüstung nicht."
      actions={<Button variant="primary" icon={<Plus />} onClick={() => setAdding({ text: '' })}>Kandidat hinzufügen</Button>}>
      <div className="row tight">
        <div className="w-lg"><SelectField label="Slot" value={slot} onChange={(v) => { setSel(null); setParams(v ? { slot: v } : {}); }} options={[{ value: '', label: 'Alle Slots' }, ...boot.slots.map((x) => ({ value: x.id, label: x.label }))]} /></div>
      </div>
      <Query q={q} label="Kandidaten werden bewertet …">
        {(d) => {
          const ranked = d.ranking.map((id) => d.results.find((r) => r.candidateId === id)!).filter(Boolean);
          const current = ranked.find((r) => r.candidateId === sel) ?? ranked[0];
          if (!ranked.length) return <Panel title="Angebote im Vergleich"><Empty icon={<ShoppingCart />} title="Noch keine Kandidaten" action={<Button icon={<Plus />} onClick={() => setAdding({ text: '' })}>Kandidat hinzufügen</Button>}>Füge ein oder mehrere Angebote ein, um sie mit deiner Ausrüstung zu vergleichen. Am schnellsten: Item im Spiel mit Strg+C kopieren und hier mit Strg+V einfügen.</Empty></Panel>;
          return (
            <>
              <Panel title={`Angebote im Vergleich (${ranked.length})`} flush tip="Sortiert nach Empfehlung, dann nach Punktwert. Der Punktwert misst den Abbau offener Bedarfe abzüglich neu gerissener Lücken – Schaden fließt nicht ein.">
                <div className="table-wrap"><table className="table">
                  <thead><tr><th>Kandidat</th><th>Slot</th><th>Empfehlung</th><th className="r">Punkte</th><th className="r">Preis</th><th>Wichtigste Änderungen</th><th><span className="sr-only">Aktionen</span></th></tr></thead>
                  <tbody>{ranked.map((r) => (
                    <tr key={r.candidateId} className={r.candidateId === current?.candidateId ? 'hl' : ''}>
                      <td><Button variant="ghost" size="sm" aria-pressed={r.candidateId === current?.candidateId} onClick={() => setSel(r.candidateId)}><span className={`en rarity-${r.candidate.rarity}`}>{itemTitle(r.candidate)}</span></Button>{r.candidateId === d.bestId && <> <Badge tone="gold">bestes Angebot</Badge></>}{r.note && <div className="xs faint">{r.note}</div>}</td>
                      <td className="nowrap">{r.slotLabel}</td>
                      <td><Badge tone={TONE[r.verdict.rating]}>{r.verdict.ratingLabel}</Badge></td>
                      <td className="r num">{fmt(r.verdict.score)}</td>
                      <td className="r num nowrap">{fmtPrice(r.price)}</td>
                      <td><span className="chips">{[...r.deltas].sort((x, y) => Math.abs(y.delta) - Math.abs(x.delta)).slice(0, 4).map((x) => <span key={x.key} className="chip"><span className="en" lang="en">{x.label}</span><Delta value={x.delta} higherIsBetter={x.higherIsBetter} /></span>)}</span></td>
                      <td className="r"><Button size="sm" variant="ghost" iconOnly icon={<Trash2 />} onClick={async () => { if (await ask({ title: 'Kandidat löschen?', text: <p>„{itemTitle(r.candidate)}“ wird aus dem Vergleich entfernt.</p>, confirmLabel: 'Löschen' })) run(del.mutateAsync(r.candidateId), 'Kandidat gelöscht.'); }}>Kandidat löschen</Button></td>
                    </tr>
                  ))}</tbody>
                </table></div>
              </Panel>
              {current && (
                <Panel title={`Vergleich: ${itemTitle(current.candidate)}`}>
                  <EvaluationView e={current} footer={
                    <div className="form-actions">
                      <Button icon={<ShoppingCart />} busy={purchase.isPending} onClick={() => run(purchase.mutateAsync({ id: current.candidateId, mode: 'simulate' }), 'Kauf simuliert – deine Ausrüstung ist unverändert. Eintrag unter „Simulierte Käufe“.')}>Kauf simulieren</Button>
                      <Button variant="primary" onClick={() => setBuying(current)}>Gekauft – jetzt ausrüsten</Button>
                    </div>
                  } />
                </Panel>
              )}
            </>
          );
        }}
      </Query>
      <Panel title="Simulierte Käufe" tip="Hier siehst du, was du probeweise „gekauft“ hast. Erst „Als gekauft anlegen“ ändert deine gespeicherte Ausrüstung.">
        <Query q={hist}>
          {(h) => {
            const sims = h.purchases.filter((p) => p.simulated && !p.applied);
            return sims.length ? (
              <ul className="list">{sims.map((p) => (
                <li key={p.id} className="row between">
                  <span><strong className="en" lang="en">{p.itemName}</strong> <span className="xs faint">{p.slot ? boot.slots.find((s) => s.id === p.slot)?.label ?? p.slot : ''} · {fmtPrice(p.price)} · simuliert {fmtDate(p.createdAt)}</span></span>
                  <span className="row tight"><Button size="sm" onClick={() => setApplying(p)}>Als gekauft anlegen</Button><Button size="sm" variant="ghost" iconOnly icon={<Trash2 />} onClick={async () => { if (await ask({ title: 'Simulation löschen?', text: <p>Das lässt sich nicht rückgängig machen.</p>, confirmLabel: 'Löschen' })) run(delPurchase.mutateAsync(p.id), 'Simulation gelöscht.'); }}>Simulation löschen</Button></span>
                </li>
              ))}</ul>
            ) : <Empty title="Keine simulierten Käufe">„Kauf simulieren“ legt hier einen Eintrag an, ohne deine Ausrüstung zu ändern.</Empty>;
          }}
        </Query>
      </Panel>
      {adding && <AddDialog slot={slot} text={adding.text} onClose={() => setAdding(null)} />}
      <Confirm open={!!buying} onClose={() => setBuying(null)} title="Kauf übernehmen?" confirmLabel="Ausrüsten und in die Kaufhistorie eintragen" busy={purchase.isPending} onConfirm={() => buying && run(purchase.mutateAsync({ id: buying.candidateId!, mode: 'apply' }), 'Item ausgerüstet und Kauf eingetragen.')}>
        <p>„{buying ? itemTitle(buying.candidate) : ''}“ ersetzt das Item in {buying?.slotLabel}. Die App kauft nichts – bestätige nur, wenn du das Item im Spiel tatsächlich erworben hast.</p>
        {buying?.price && <p className="small muted">Eingetragener Preis: {fmtPrice(buying.price)}</p>}
      </Confirm>
      <Confirm open={!!applying} onClose={() => setApplying(null)} title="Als gekauft anlegen?" confirmLabel="Anlegen" busy={applySim.isPending} onConfirm={() => applying && run(applySim.mutateAsync(applying.id), 'Item angelegt.')}>
        {applying && <p>„{applying.itemName}“ ersetzt das Item im Slot {boot.slots.find((s) => s.id === applying.slot)?.label ?? applying.slot ?? '–'}. Die App kauft nichts – sie übernimmt nur, was du im Spiel gekauft hast.</p>}
      </Confirm>
    </Page>
  );
}
