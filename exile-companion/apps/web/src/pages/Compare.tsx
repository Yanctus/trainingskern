// Item-Vergleich: links das aktuelle Item, rechts der Kandidat; mehrere Angebote vergleichen; beste Kombination über mehrere Slots; Kauf simulieren.
import { Fragment, useEffect, useRef, useState } from 'react';
import { Link, useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { ArrowLeftRight, Check, Download, ListPlus, Plus, RotateCcw, ShoppingCart, Trash2, X } from 'lucide-react';
import type * as C from '@exile/core';
import { api, useAct, useCharQuery, type Evaluation, type PobImport, type PobRank, type PobSimulation, type PobStatus, type PurchasePlanView, type ShoppingListView, type Snapshot } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Confirm, CopyButton, Delta, Dialog, Empty, Meter, Note, Page, Panel, Prov, Query, Segmented, SelectField, TextField, currency, fmt, fmtDate, price as fmtPrice, signed, useAsk, useRun } from '../ui.tsx';
import { EvaluationView, ItemInput, PriceInput, itemInputFilled, itemPayload, itemTitle, priceOf, type ItemInputValue, type PriceDraft } from '../game.tsx';
import { RES_TONE } from './Dashboard.tsx';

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
    <Dialog open onClose={onClose} title="Angebot einfügen" wide footer={<><Button onClick={onClose}>Abbrechen</Button><Button variant="primary" busy={add.isPending} disabled={!itemInputFilled(input)} onClick={() => run(add.mutateAsync(), 'Angebot hinzugefügt.')}>Zum Vergleich hinzufügen</Button></>}>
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

const POB_STAT: [string, string][] = [['FullDPS', 'Full DPS'], ['CombinedDPS', 'Combined DPS'], ['TotalEHP', 'Effective Hit Pool'], ['Life', 'Life'], ['EnergyShield', 'Energy Shield'], ['FireResist', 'Fire Resistance'], ['ColdResist', 'Cold Resistance'], ['LightningResist', 'Lightning Resistance'], ['ChaosResist', 'Chaos Resistance']];
const usePobStatus = () => useQuery({ queryKey: ['pob-status'], queryFn: () => api<PobStatus>('/pob/status'), staleTime: 0 });
const buildName = (b: NonNullable<PobStatus['build']>) => <>„{b.name}“{b.className || b.level != null ? <> ({b.ascendancy ?? b.className ? <span className="en" lang="en">{b.ascendancy ?? b.className}</span> : null}{(b.ascendancy ?? b.className) && b.level != null ? ', ' : ''}{b.level != null ? `Level ${b.level}` : ''})</> : null}</>;
/** „1 Prozentpunkt“, „7 Prozentpunkte“. */
const pp = (n: number | null | undefined) => `${fmt(n)} ${n === 1 ? 'Prozentpunkt' : 'Prozentpunkte'}`;
/** „fehlt 1 Prozentpunkt“, „fehlen dir noch 7 Prozentpunkte“. */
const short = (n: number | null | undefined, who = '') => `${n === 1 ? 'fehlt' : 'fehlen'}${who ? ` ${who}` : ''} ${pp(n)}`;

/** Übernimmt, was Path of Building nach einer dort ausgelösten Suche an Treffern zeigt. Die App selbst sucht nicht. */
function PobImportDialog({ onClose }: { onClose: () => void }) {
  const { characterId } = useApp();
  const st = usePobStatus();
  const [limit, setLimit] = useState('15');
  const [done, setDone] = useState<PobImport | null>(null);
  const run = useRun();
  const imp = useAct(() => api<PobImport>(`/characters/${characterId}/pob/import`, { body: { limit: Number(limit) } }), { onDone: (out) => setDone(out) });
  const ready = !!st.data?.reachable && !!st.data.build;
  return (
    <Dialog open onClose={onClose} title="Treffer aus Path of Building übernehmen" wide footer={done
      ? <Button onClick={onClose}>Schließen</Button>
      : <><Button onClick={onClose}>Abbrechen</Button><Button variant="primary" icon={<Download />} busy={imp.isPending} disabled={!ready} onClick={() => run(imp.mutateAsync())}>Treffer übernehmen</Button></>}>
      <Query q={st} label="Verbindung zu Path of Building wird geprüft …">
        {(s) => done ? (
          <div className="stack">
            <Note tone={done.imported ? 'ok' : 'warn'}>{done.imported ? `${fmt(done.imported)} Treffer als Angebote übernommen.` : 'Es wurde nichts übernommen.'}{done.imported > 0 && done.league ? <> Liga: <span className="en" lang="en">{done.league}</span>.</> : null}</Note>
            {done.slots.length > 0 && <ul className="list">{done.slots.map((x) => <li key={x.slot} className="row between"><span>{x.slotLabel}</span><span className="xs faint">{fmt(x.imported)} von {fmt(x.total)} Treffern</span></li>)}</ul>}
            {done.notes.map((n, i) => <Note key={i} tone="warn">{n}</Note>)}
          </div>
        ) : (
          <div className="stack">
            {!s.enabled ? <Note tone="warn">Die Verbindung zu Path of Building ist ausgeschaltet. Schalte sie unter Einstellungen → Datenquellen ein.</Note>
              : !s.reachable ? <><Note tone="error">{s.error ?? 'Path of Building ist nicht erreichbar.'}</Note><div className="row tight"><Button size="sm" busy={st.isFetching} onClick={() => void st.refetch()}>Erneut prüfen</Button></div></>
              : !s.build ? <><Note tone="warn">Path of Building läuft, aber es ist kein Build geöffnet. Öffne dort deinen Charakter.</Note><div className="row tight"><Button size="sm" busy={st.isFetching} onClick={() => void st.refetch()}>Erneut prüfen</Button></div></>
              : <Note tone="ok">Verbunden mit Path of Building{s.version ? ` ${s.version}` : ''}. Geöffneter Build: {buildName(s.build)}.</Note>}
            <ol className="howto">{[
              'In Path of Building: „Items“ → „Trade for these items“ öffnen.',
              'Dort je Slot die Suche starten („Find best“). Die Suche läuft in Path of Building mit dessen eigener Anmeldung.',
              'Hier „Treffer übernehmen“ wählen. Die App liest nur, was Path of Building gerade anzeigt.',
            ].map((t, i) => <li key={i}><span className="step-mark" aria-hidden>{i + 1}</span><span>{t}</span></li>)}</ol>
            <div className="row tight"><div className="w-lg"><SelectField label="Treffer je Slot" value={limit} onChange={setLimit} options={['5', '10', '15', '25', '50'].map((v) => ({ value: v, label: `die besten ${v}` }))} hint="In der Reihenfolge, die Path of Building zeigt." /></div></div>
            <p className="xs faint">Früher übernommene Treffer desselben Slots werden ersetzt. Von Hand eingetragene Angebote bleiben. Die App startet keine Suche und fragt die Handelsseite nicht ab.</p>
          </div>
        )}
      </Query>
    </Dialog>
  );
}

const comboTitle = (c: C.PlanCombo) => c.picks.map((p) => p.itemName).join(' + ');
function costText(cost: C.PlanCombo['cost']): string {
  const parts: string[] = [];
  if (cost.inRef > 0 || (!cost.unconverted.length && !cost.unpriced)) parts.push(`${fmt(cost.inRef)} ${currency(cost.ref)}`);
  for (const p of cost.unconverted) parts.push(`${fmtPrice(p)} (ohne Kurs)`);
  if (cost.unpriced) parts.push(`${fmt(cost.unpriced)} ohne Preis`);
  return parts.join(' + ');
}
function BudgetBadge({ within, budget }: { within: boolean | null; budget: number | null }) {
  return within === true ? <Badge tone="up">im Budget</Badge> : within === false ? <Badge tone="down">über Budget</Badge> : <span className="xs faint">{budget == null ? 'kein Budget eingetragen' : 'Preis unvollständig'}</span>;
}

/** Was Path of Building für eine Auswahl von Angeboten gerechnet hat – beide Ansichten teilen sich die Ergebnisse. */
const simKey = (ids: string[]) => [...ids].sort().join('+');
function usePobSims() {
  const { characterId } = useApp();
  const [sims, setSims] = useState<Record<string, PobSimulation>>({});
  const run = useRun();
  const sim = useAct((ids: string[]) => api<PobSimulation>(`/characters/${characterId}/pob/simulate`, { body: { candidateIds: ids } }), { refresh: 'none', onDone: (out, ids) => setSims((m) => ({ ...m, [simKey(ids)]: out })) });
  const busyKey = sim.isPending && sim.variables ? simKey(sim.variables) : null;
  // Je Slot: die Alternativen einzeln, zusammen mit dem Rest der Liste. Der Schlüssel enthält diesen Rest – ändert sich die Liste, gilt das Ergebnis nicht mehr.
  const [ranks, setRanks] = useState<Record<string, PobRank>>({});
  const rank = useAct((v: { key: string; context: string[]; options: string[] }) => api<PobRank>(`/characters/${characterId}/pob/rank`, { body: { context: v.context, options: v.options } }), { refresh: 'none', onDone: (out, v) => setRanks((m) => ({ ...m, [v.key]: out })) });
  return {
    result: (ids: string[]) => sims[simKey(ids)], busy: (ids: string[]) => busyKey === simKey(ids), locked: sim.isPending, start: (ids: string[]) => run(sim.mutateAsync(ids)),
    rank: (key: string) => ranks[key], rankBusy: (key: string) => rank.isPending && rank.variables?.key === key, rankLocked: rank.isPending, startRank: (v: { key: string; context: string[]; options: string[] }) => run(rank.mutateAsync(v)),
  };
}
type PobSims = ReturnType<typeof usePobSims>;
const PobCalcButton = ({ sims, ids }: { sims: PobSims; ids: string[] }) => <Button size="sm" busy={sims.busy(ids)} disabled={sims.locked} onClick={() => sims.start(ids)}>{sims.result(ids) ? 'Erneut durchrechnen' : 'In Path of Building durchrechnen'}</Button>;

/** Beste Kombination über mehrere Slots: gerechnet aus den eingetragenen Angeboten, Schaden nur auf Wunsch über Path of Building. */
function PlanPanels({ pob, sims }: { pob: PobStatus | undefined; sims: PobSims }) {
  const { characterId } = useApp();
  const q = useCharQuery(characterId, 'purchase-plan', () => api<PurchasePlanView>(`/characters/${characterId}/purchase-plan`));
  const [sel, setSel] = useState<string | null>(null);
  return (
    <Query q={q} label="Kombinationen werden gerechnet …">
      {({ plan, offers, candidates }) => {
        if (!candidates) return null;
        const current = plan.combos.find((c) => c.id === sel) ?? plan.combos[0];
        const capped = plan.baseline.resGap === 0;
        const top = capped ? plan.combos[0]?.id : plan.combos.find((c) => c.covers)?.id;
        const open = plan.baseline.resistances.filter((r) => r.key !== 'chaosRes' && (r.missing ?? 0) > 0);
        const ids = current ? current.picks.map((p) => p.candidateId) : [];
        const result = current ? sims.result(ids) : undefined;
        return (
          <>
            <Panel title={`Beste Kombination (${plan.combos.length})`} tip="Gesucht wird der günstigste Kauf, mit dem alle Elementar-Resistenzen am Cap stehen, ohne dass bei Attributen, Spirit oder Level eine neue Lücke entsteht. Stehen sie schon am Cap, zählt, was sonst am meisten offenen Bedarf abbaut. Gerechnet wird mit allen Angeboten, unabhängig vom gewählten Slot. Schaden fließt nicht ein.">
              <div className="stack">
                <p className="small muted">{open.length ? <>Dir {short(plan.baseline.resGap, 'zusammen')}: {open.map((r, i) => <span key={r.key}>{i ? ', ' : ''}<span className="en" lang="en">{r.label}</span> {fmt(r.missing)}</span>)}.</> : 'Deine Elementar-Resistenzen stehen schon am Cap. Gezeigt wird, was sie dort hält und sonst offenen Bedarf abbaut.'} Geprüft: {fmt(plan.considered)} Kombinationen aus {fmt(candidates)} {candidates === 1 ? 'Angebot' : 'Angeboten'} in {fmt(plan.slots.length)} {plan.slots.length === 1 ? 'Slot' : 'Slots'}.</p>
                {plan.notes.map((n, i) => <Note key={i} tone="warn">{n}</Note>)}
              {plan.combos.length > 0 && (
                <div className="table-wrap"><table className="table">
                  <thead><tr><th>Kombination</th><th>Elementar-Resistenzen</th><th>Neue Lücken</th><th className="r">Gesamtpreis</th><th>Budget</th></tr></thead>
                  <tbody>{plan.combos.map((c) => (
                    <tr key={c.id} className={c.id === current?.id ? 'hl' : ''}>
                      <td><Button variant="ghost" size="sm" className="wrap" aria-pressed={c.id === current?.id} onClick={() => setSel(c.id)}><span className="en" lang="en">{comboTitle(c)}</span></Button>{c.id === top && <> <Badge tone="gold">{capped ? 'baut am meisten Bedarf ab' : 'günstigste Lösung'}</Badge></>}<div className="xs faint">{c.picks.map((p) => p.slotLabel).join(' · ')}</div></td>
                      <td>{c.resGap === 0 ? <Badge tone="up">alle am Cap</Badge> : <Badge tone="warn">es {short(c.resGap)}</Badge>}</td>
                      <td>{c.newIssues.length ? <Badge tone="down">{fmt(c.newIssues.length)}</Badge> : <span className="xs faint">keine</span>}</td>
                      <td className="r num nowrap">{costText(c.cost)}</td>
                      <td><BudgetBadge within={c.withinBudget} budget={plan.budget} /></td>
                    </tr>
                  ))}</tbody>
                </table></div>
              )}
              </div>
            </Panel>
            {current && (
              <Panel title={`Kombination: ${comboTitle(current)}`}>
                <div className="stack">
                  <div>
                    <div className="item-section-title">Das kaufst du</div>
                    <ul className="list">{current.picks.map((p) => { const o = offers[p.candidateId]; return (
                      <li key={p.candidateId} className="row between">
                        <span><strong className="en" lang="en">{p.itemName}</strong> <span className="xs faint">{p.slotLabel}{p.replaces ? <> · ersetzt „<span className="en" lang="en">{p.replaces}</span>“</> : ' · Slot ist leer'}{o?.trader ? ` · Verkäufer ${o.trader}` : ''}</span></span>
                        <span className="row tight"><span className="num nowrap">{fmtPrice(p.price)}</span>{o?.whisper && <CopyButton text={o.whisper} label="Whisper kopieren" />}</span>
                      </li>
                    ); })}</ul>
                  </div>
                  <div>
                    <div className="item-section-title">Resistenzen danach</div>
                    <div className="stack">
                      {current.resistances.map((r) => { const before = plan.baseline.resistances.find((x) => x.key === r.key); return (
                        <Meter key={r.key} label={r.label} value={r.total} target={r.cap} max={Math.max(r.cap, r.total ?? 0)} unit=" %" tone={RES_TONE[r.key]}
                          foot={r.total == null ? 'Wert unbekannt – im Charakterbogen eintragen.' : <>{before?.total != null && before.total !== r.total ? `Vorher ${fmt(before.total, ' %')}. ` : ''}{(r.missing ?? 0) > 0 ? <span className="down">Es {short(r.missing)} bis zum Cap.</span> : (r.overcap ?? 0) > 0 ? `${pp(r.overcap)} über dem Cap.` : 'Genau am Cap.'}</>} />
                      ); })}
                    </div>
                  </div>
                  {current.newIssues.length > 0 && <Note tone="warn">Diese Kombination reißt neue Lücken: {current.newIssues.join(' · ')}</Note>}
                  {current.openIssues.length > 0 && <p className="xs faint">Bleibt wie bisher offen: {current.openIssues.join(' · ')}</p>}
                  <div>
                    <div className="item-section-title">Schaden und Verteidigung laut Path of Building</div>
                    {!pob?.available ? <p className="xs faint">Schaden und <span className="en" lang="en">Effective Hit Pool</span> rechnet nur Path of Building. Die Verbindung dorthin gibt es in der lokalen Installation.</p>
                      : !pob.enabled ? <p className="xs faint">Die Verbindung zu Path of Building ist ausgeschaltet (Einstellungen → Datenquellen).</p>
                      : (
                        <div className="stack tight">
                          {result && (
                            <>
                              <p className="small muted">Gerechnet von Path of Building für den dort geöffneten Build {buildName(result.build)}, {fmtDate(result.at)}. Dein Build dort bleibt unverändert.</p>
                              <div className="table-wrap"><table className="table">
                                <thead><tr><th>Wert</th><th className="r">Vorher</th><th className="r">Nachher</th><th className="r">Änderung</th></tr></thead>
                                <tbody>{POB_STAT.filter(([k]) => result.stats[k] && (result.stats[k]!.before != null || result.stats[k]!.after != null)).map(([k, label]) => { const v = result.stats[k]!; return (
                                  <tr key={k}><td className="en" lang="en">{label}</td><td className="r num">{fmt(v.before == null ? null : Math.round(v.before))}</td><td className="r num">{fmt(v.after == null ? null : Math.round(v.after))}</td><td className="r">{k.endsWith('Resist') ? (v.before == null || v.after == null ? <span className="xs faint">–</span> : <Delta value={Math.round(v.after - v.before)} unit=" Prozentpunkte" />) : v.pct == null ? <span className="xs faint">–</span> : <Delta value={Math.round(v.pct * 10) / 10} unit=" %" />}</td></tr>
                                ); })}</tbody>
                              </table></div>
                              {result.unsupported.length > 0 && <Note tone="warn">Path of Building konnte diese Zeilen nicht lesen; sie fehlen im Ergebnis: <span className="en" lang="en">{result.unsupported.flatMap((u) => u.lines).join(' · ')}</span></Note>}
                              {result.missing.length > 0 && <Note tone="warn">Ohne Item-Text nicht mitgerechnet: <span className="en" lang="en">{result.missing.join(' · ')}</span></Note>}
                            </>
                          )}
                          <div className="form-actions"><PobCalcButton sims={sims} ids={ids} /></div>
                        </div>
                      )}
                  </div>
                  <p className="xs faint">Die App kauft nichts und schreibt niemanden an. Den Whisper fügst du selbst im Spiel ein. Nach dem Kauf wählst du unten beim Angebot „Gekauft“.</p>
                </div>
              </Panel>
            )}
          </>
        );
      }}
    </Query>
  );
}

// ---------------------------------------------------------------- Einfache Ansicht: eine Antwort, eine Einkaufsliste, eine Rangliste je Slot
type View = 'simple' | 'details';
const VIEW_KEY = 'exile-companion:compare-view';
const storedView = (): View => { try { return localStorage.getItem(VIEW_KEY) === 'details' ? 'details' : 'simple'; } catch { return 'simple'; } };
const listKey = (characterId: string) => `exile-companion:shopping-list:${characterId}`;
function storedList(characterId: string): string[] | null {
  try { const v: unknown = JSON.parse(localStorage.getItem(listKey(characterId)) ?? 'null'); return Array.isArray(v) && v.every((x) => typeof x === 'string') ? v : null; } catch { return null; }
}
const goalKey = (characterId: string) => `exile-companion:compare-goal:${characterId}`;
const storedGoal = (characterId: string): C.Objective => { try { const v = localStorage.getItem(goalKey(characterId)); return v === 'damage' || v === 'rarity' ? v : 'needs'; } catch { return 'needs'; } };
const GOALS: { value: C.Objective; label: React.ReactNode }[] = [{ value: 'needs', label: 'Lücken schließen' }, { value: 'damage', label: 'Schaden' }, { value: 'rarity', label: <span className="en" lang="en">Magic Find</span> }];
const GOAL_LABEL = 'Worauf soll die App achten?';
/** Prozentwerte tragen ihr Zeichen, Skill-Level und hinzugefügter Schaden nicht. */
const effUnit = (key: string) => (/Inc$|More$|^extra|^attackExtra|^pen|^critDamageBonus$/.test(key) ? ' %' : '');
const ELEMENTAL = ['fireRes', 'coldRes', 'lightningRes'];
const sameSet = (a: string[], b: string[]) => a.length === b.length && a.every((x) => b.includes(x));
/** Ganze Prozent ab 10, darunter eine Nachkommastelle – genauer ist die Rechnung nicht. */
const roundPct = (n: number) => Math.sign(n) * (Math.abs(n) >= 10 ? Math.round(Math.abs(n)) : Math.round(Math.abs(n) * 10) / 10);
/** „A“, „A und B“, „A, B und C“ – Item-Namen bleiben englisch. */
function Names({ names }: { names: string[] }) {
  return <>{names.map((n, i) => <span key={i}>{i ? (i === names.length - 1 ? ' und ' : ', ') : ''}<em className="en" lang="en">{n}</em></span>)}</>;
}

/** Drei Phiolen: der Stand vorher (blass) und nachher (leuchtend) je Elementar-Resistenz, der Strich ist das Cap. */
function ResVials({ before, after }: { before: C.ResistanceInfo[]; after: C.ResistanceInfo[] }) {
  const rows = ELEMENTAL.map((k) => ({ a: after.find((r) => r.key === k), b: before.find((r) => r.key === k) })).filter((x): x is { a: C.ResistanceInfo; b: C.ResistanceInfo | undefined } => !!x.a);
  const top = Math.max(...rows.map(({ a }) => a.cap)) / 0.8;
  const pct = (n: number | null | undefined) => `${Math.max(0, Math.min(100, ((n ?? 0) / top) * 100))}%`;
  const say = ({ a, b }: (typeof rows)[number]) => (a.total == null ? `${a.label}: unbekannt` : `${a.label}: ${b?.total != null && b.total !== a.total ? `von ${fmt(b.total)} auf ` : ''}${fmt(a.total)} %, ${(a.missing ?? 0) > 0 ? `es ${short(a.missing)}` : 'am Cap'}`);
  return (
    <div className="vials" role="img" aria-label={rows.map(say).join('; ')}>
      {rows.map(({ a, b }) => { const done = a.total != null && (a.missing ?? 0) === 0; const moved = b?.total != null && a.total != null && b.total !== a.total; const lost = moved && a.total! < b!.total!; return (
        <div key={a.key} className={`vial ${RES_TONE[a.key] ?? ''}${done ? ' done' : ''}`} aria-hidden>
          <div className="vial-glass" style={{ '--from': pct(lost ? a.total : b ? b.total : 0), '--to': pct(a.total), '--was': pct(lost ? b!.total : a.total), '--cap': pct(a.cap) } as React.CSSProperties}>
            <div className="vial-before" /><div className="vial-after" />{lost && <div className="vial-lost" />}<div className="vial-cap" />
          </div>
          <div className="vial-value num">{a.total == null ? '?' : <>{done && <Check />}{fmt(a.total)} %</>}</div>
          <div className="vial-label en" lang="en">{a.label.replace(' Resistance', '')}</div>
          <div className="vial-note">{a.total == null ? 'unbekannt' : <>{(a.missing ?? 0) > 0 ? `es ${short(a.missing)}` : `Cap ${fmt(a.cap)} %`}{moved ? ` · vorher ${fmt(b!.total)} %` : ''}</>}</div>
        </div>
      ); })}
    </div>
  );
}

interface Buying { candidateId: string; name: string; slotLabel: string; price: C.Price | null }
const RANK_LABEL: [string, string][] = [['FullDPS', 'Full DPS'], ['TotalEHP', 'Effective Hit Pool'], ['Life', 'Life'], ['EnergyShield', 'Energy Shield']];
const SHOWN = 3;

/** Die Alternativen eines Slots als Rangliste. Jede Zeile ist mit dem Rest der Einkaufsliste gerechnet. */
function SlotRanking({ slot, goal, blind, listed, others, unknown, pob, pobResult, pobBusy, pobLocked, onPob, onToggle }: {
  slot: C.ListSlot; goal: C.Objective; blind: boolean; listed: boolean; others: boolean; unknown: boolean; pob: boolean; pobResult: PobRank | undefined; pobBusy: boolean; pobLocked: boolean;
  onPob: (ids: string[]) => void; onToggle: (o: C.ListOption) => void;
}) {
  const [all, setAll] = useState(false);
  const dps = (o: C.ListOption) => pobResult?.results.find((r) => r.candidateId === o.candidateId)?.pct.FullDPS ?? null;
  // Hat Path of Building für diesen Slot gerechnet, sortiert der Slot beim Ziel „Schaden“ nach dessen Full DPS: erst, was dort Schaden bringt,
  // dann was nicht gerechnet wurde (in der bisherigen Reihenfolge), zuletzt was dort nichts bringt oder Schaden kostet. Angebote, die etwas kosten, bleiben hinten.
  const byPob = goal === 'damage' && !!pobResult && slot.options.some((o) => dps(o) != null);
  const clean = (o: C.ListOption) => !o.newIssues.length && o.resLoss === 0;
  const tier = (o: C.ListOption) => { const d = dps(o); return d == null ? 1 : d > 0 ? 0 : 2; };
  const options = byPob
    ? [...slot.options].sort((a, b) => Number(clean(b)) - Number(clean(a)) || tier(a) - tier(b) || (dps(b) ?? 0) - (dps(a) ?? 0) || a.rank - b.rank).map((o, i) => ({ ...o, rank: i + 1, best: i === 0 && (dps(o) ?? 0) > 0 && clean(o) }))
    : slot.options;
  const uncounted = byPob && options.some((o) => dps(o) == null);
  const shown = all ? options : options.filter((o, i) => i < SHOWN || o.onList);
  return (
    <section className="rank-slot">
      <div className="row between">
        <h3 className="rank-title">{slot.slotLabel}</h3>
        <span className="xs faint">{slot.current ? <>heute: <span className="en" lang="en">{slot.current}</span></> : 'heute leer'}</span>
      </div>
      <ol className="rank-list">{shown.map((o) => {
        const p = pobResult?.results.find((r) => r.candidateId === o.candidateId);
        const moved = !byPob && o.rank !== o.soloRank;
        const w = goal === 'damage' ? o.damage?.weapon ?? null : null;
        const full = dps(o);
        const guessed = !!w && (w.before?.provenance === 'estimated' || w.after?.provenance === 'estimated');
        const idle = goal === 'damage' && !!o.damage?.inactiveSet;
        // Die große Zahl rechts: je nach Ziel offener Bedarf, Schaden oder Rarity.
        const metric: { value: number | null; text: string; caption: React.ReactNode; bar: number } = goal === 'rarity'
          ? { value: o.rarity, text: signed(o.rarity, ' %'), caption: <span className="en" lang="en">Rarity of Items found</span>, bar: o.rarity * 2 }
          : goal !== 'damage' ? { value: o.gainPct, text: o.gainPct == null ? '–' : signed(roundPct(o.gainPct), ' %'), caption: o.gainPct != null ? 'vom offenen Bedarf' : null, bar: o.gainPct ?? 0 }
          : byPob && full != null ? { value: full, text: signed(full, ' %'), caption: <><span className="en" lang="en">Full DPS</span> laut PoB</>, bar: full }
          : idle ? { value: null, text: '–', caption: 'nicht bewertet', bar: 0 }
          : w?.pct != null ? { value: w.pct, text: signed(roundPct(w.pct), ' %'), caption: 'Waffenschaden', bar: w.pct }
          : w?.after ? { value: w.before ? w.after.dps - w.before.dps : w.after.dps, text: fmt(Math.round(w.after.dps)), caption: 'Waffenschaden je Sekunde', bar: 0 }
          : o.damage ? { value: o.damage.points, text: signed(o.damage.points), caption: 'Schadens-Punkte', bar: o.damage.points / 3 }
          : { value: null, text: '–', caption: null, bar: 0 };
        const costly = goal !== 'needs' && o.resLoss > 0;
        const act = o.onList ? 'Von der Liste nehmen' : listed ? 'Tauschen' : 'Auf die Liste';
        return (
          <li key={o.candidateId} className={`rank-row${o.best ? ' best' : ''}${o.onList ? ' on' : ''}`}>
            <span className="step-mark" aria-hidden>{o.rank}</span>
            <div className="rank-main">
              <div className="row tight">
                <strong className="rank-name en" lang="en"><span className="sr-only" lang="de">Platz {o.rank}: </span>{o.itemName}</strong>
                {o.best && <Badge tone="gold">passt am besten</Badge>}
                {o.onList && <Badge tone="up" icon={<Check />}>auf der Liste</Badge>}
                {moved && <Badge tone={o.rank < o.soloRank ? 'ice' : undefined}>allein Platz {o.soloRank}</Badge>}
                {o.newIssues.length > 0 && <Badge tone="down">{o.newIssues.length === 1 ? 'reißt eine Lücke' : `reißt ${fmt(o.newIssues.length)} Lücken`}</Badge>}
                {costly && <Badge tone="down">kostet Resistenz</Badge>}
                {goal === 'needs' && o.gainPct == null && o.gainPoints < 0 && <Badge tone="down">macht es schlechter</Badge>}
              </div>
              <div className="rank-bar" aria-hidden><div className="rank-fill" style={{ width: `${metric.bar > 0 ? Math.max(2, Math.min(100, metric.bar)) : 0}%` }} /></div>
              <div className="rank-meta">
                {idle && <span>liegt im Waffenset, das dein Hauptskill nicht benutzt – nicht nach Schaden bewertet</span>}
                {goal === 'damage' && o.damage && o.damage.parts.length > 0 && <span>zählt für deinen Build: {o.damage.parts.map((x, i) => <Fragment key={x.key}>{i ? ' · ' : ''}<span className="en" lang="en">{x.label}</span>{'\u00a0'}<span className={`num ${x.value > 0 ? 'up' : 'down'}`}>{signed(x.value, effUnit(x.key))}</span>{x.applies === 'partial' ? ' (zählt halb)' : ''}{x.unscaled ? ' (ohne Vergleichswert)' : ''}</Fragment>)}</span>}
                {goal === 'damage' && o.damage && o.damage.ignored.length > 0 && <span>wirkt für deinen Build nicht: <span className="en" lang="en">{o.damage.ignored.map((x) => x.label).join(' · ')}</span></span>}
                {goal === 'damage' && o.damage && o.damage.unrated.length > 0 && <span>nicht bewertet: <span className="en" lang="en">{o.damage.unrated.join(' · ')}</span></span>}
                {goal === 'damage' && w?.before && w.after && <span>Waffenschaden je Sekunde: <span className="num">{fmt(Math.round(w.before.dps))}</span> → <span className="num">{fmt(Math.round(w.after.dps))}</span>{guessed ? <> <Prov p="estimated" /></> : null}</span>}
                {goal === 'damage' && w?.after && !w.before && w.after.provenance === 'estimated' && <span>Waffenschaden <Prov p="estimated" /></span>}
                {goal === 'damage' && w && !w.after && <span>Waffenschaden nicht ablesbar – die Punkte zählen nur die übrigen Werte</span>}
                {goal !== 'needs' && !costly && o.gainPoints < 0 && <span className="down">damit wäre mehr offen als heute</span>}
                <span>{o.resGapAfter === 0 ? `${unknown ? 'eingetragene ' : ''}Elementar-Resistenzen danach am Cap` : `danach ${short(o.resGapAfter)} bis zum Cap`}</span>
                <span className="num nowrap">{fmtPrice(o.price)}</span>
                {o.newIssues.length > 0 && <span className="down">{o.newIssues.join(' · ')}</span>}
                {p && (RANK_LABEL.some(([k]) => p.pct[k])
                  ? <span>laut Path of Building: {RANK_LABEL.filter(([k]) => p.pct[k]).map(([k, label], i) => <Fragment key={k}>{i ? ' · ' : ''}<span className="en" lang="en">{label}</span>{'\u00a0'}<span className={`num ${p.pct[k]! > 0 ? 'up' : 'down'}`}>{signed(p.pct[k]!, ' %')}</span></Fragment>)}</span>
                  : <span>laut Path of Building keine Änderung an Schaden und Verteidigung</span>)}
              </div>
            </div>
            <div className="rank-side">
              <span className="rank-gain"><span className={`rank-pct num ${!metric.value ? 'faint' : metric.value < 0 ? 'down' : o.newIssues.length || costly ? 'warn' : 'up'}`}>{metric.text}</span>{metric.caption && <span className="xs faint">{metric.caption}</span>}</span>
              <Button size="sm" variant={o.onList ? 'ghost' : 'default'} data-rank={o.candidateId} aria-label={`${act}: ${o.itemName}`} icon={o.onList ? <X /> : listed ? <ArrowLeftRight /> : <ListPlus />} onClick={() => onToggle(o)}>{act}</Button>
            </div>
          </li>
        );
      })}</ol>
      {!slot.options.some((o) => o.helps) && !byPob && !blind && <p className="xs faint">{goal === 'damage' ? 'Hier bringt keines der Angebote mehr Schadenswerte, die die App deinem Build zuordnen kann.'
        : goal === 'rarity' ? <>Hier bringt keines der Angebote mehr <span className="en" lang="en">Rarity of Items found</span> als das Item, das du trägst.</>
        : others ? 'Mit dem Rest deiner Liste baut hier keines der Angebote offenen Bedarf ab.' : 'Hier baut keines der Angebote offenen Bedarf ab.'}</p>}
      {byPob && <p className="xs faint">Reihenfolge nach <span className="en" lang="en">Full DPS</span> laut Path of Building (PoB). Angebote, die eine Lücke reißen oder Resistenz kosten, stehen dahinter.{uncounted ? ' Angebote ohne Zahl von dort hat Path of Building nicht gerechnet – sie stehen vor denen, die dort nichts bringen.' : ''}</p>}
      <div className="row tight">
        {options.length > shown.length || all ? <Button size="sm" variant="ghost" aria-expanded={all} onClick={() => setAll(!all)}>{all ? 'Weniger zeigen' : `Alle ${fmt(options.length)} zeigen`}</Button> : null}
        {pob && <Button size="sm" variant="ghost" busy={pobBusy} disabled={pobLocked} aria-label={`${pobResult ? 'Schaden erneut rechnen' : 'Schaden laut Path of Building'}: ${slot.slotLabel}`} onClick={() => onPob(shown.slice(0, 8).map((o) => o.candidateId))}>{pobResult ? 'Schaden erneut rechnen' : 'Schaden laut Path of Building'}</Button>}
      </div>
      {pobResult && <p className="xs faint">Schaden und Verteidigung: gerechnet von Path of Building für den dort geöffneten Build {buildName(pobResult.build)}{pobResult.withList.length ? <>, zusammen mit <span className="en" lang="en">{pobResult.withList.join(', ')}</span></> : ''}.{pobResult.missing.length ? <> Ohne Item-Text nicht mitgerechnet: <span className="en" lang="en">{pobResult.missing.join(', ')}</span>.</> : ''}</p>}
      {pobResult?.results.some((r) => r.unsupported) && <Note tone="warn">Path of Building konnte nicht bei allen Angeboten jede Zeile lesen – dort fehlt ein Teil im Ergebnis.</Note>}
    </section>
  );
}

/** Die Antwort auf „Was soll ich kaufen?“: eine Einkaufsliste, ihre Wirkung und je Slot die Rangliste der Alternativen. Alles Weitere liegt hinter „Alle Details“. */
function Answer({ pob, sims, onAdd, onImport, onBuy, onDetails }: { pob: PobStatus | undefined; sims: PobSims; onAdd: () => void; onImport: () => void; onBuy: (b: Buying) => void; onDetails: () => void }) {
  const { characterId } = useApp();
  // null = der Empfehlung folgen; sonst die eigene Liste. Je Charakter gemerkt.
  const [chosen, setChosen] = useState<string[] | null>(() => storedList(characterId));
  // Zwei schnelle Klicks nacheinander bauen auf der zuletzt gewählten Liste auf, nicht auf der letzten Antwort des Servers.
  const latest = useRef(chosen);
  // Wonach sortiert wird: offene Lücken, Schaden nach dem Build-Profil oder Magic Find. Je Charakter gemerkt.
  const [goal, setGoalState] = useState<C.Objective>(() => storedGoal(characterId));
  useEffect(() => { const v = storedList(characterId); latest.current = v; setChosen(v); setGoalState(storedGoal(characterId)); }, [characterId]);
  const setGoal = (g: C.Objective) => { setGoalState(g); try { localStorage.setItem(goalKey(characterId), g); } catch { /* ohne Speicher gilt die Wahl nur für diesen Besuch */ } };
  const q = useCharQuery(characterId, 'shopping-list', () => api<ShoppingListView>(`/characters/${characterId}/shopping-list`, { body: { chosen, objective: goal } }), [chosen ? chosen.join('+') : 'auto', goal]);
  // Was gewählt ist, zeigt der Umschalter sofort; alle Texte und Zahlen folgen dem Ziel, mit dem die gezeigte Liste gerechnet wurde.
  const picked = goal;
  const save = (ids: string[] | null) => { latest.current = ids; setChosen(ids); try { if (ids) localStorage.setItem(listKey(characterId), JSON.stringify(ids)); else localStorage.removeItem(listKey(characterId)); } catch { /* ohne Speicher gilt die Liste nur für diesen Besuch */ } };
  // Gekaufte oder gelöschte Angebote fallen aus der gemerkten Liste; bleibt nichts übrig, gilt wieder die Empfehlung.
  const kept = q.data && !q.isPlaceholderData && !q.isFetching ? q.data.list.chosen : null;
  useEffect(() => { if (chosen && chosen === latest.current && kept && kept.length < chosen.length) save(kept.length ? kept : null); });
  // Nach einer Änderung der Liste ordnet sich die Rangliste neu – der Fokus bleibt beim bedienten Angebot.
  const slipRef = useRef<HTMLElement>(null);
  const focusAfter = useRef<string | null>(null);
  useEffect(() => {
    const id = focusAfter.current;
    if (!id || q.isPlaceholderData) return;
    focusAfter.current = null;
    if (document.activeElement && document.activeElement !== document.body) return;
    (document.querySelector<HTMLElement>(`[data-rank="${id}"]`) ?? slipRef.current)?.focus();
  }, [q.data, q.isPlaceholderData]);
  const pobOn = !!pob?.available && pob.enabled;
  const addButtons = <>{pob?.available && <Button icon={<Download />} onClick={onImport}>Aus Path of Building übernehmen</Button>}<Button icon={<Plus />} onClick={onAdd}>Angebot einfügen</Button></>;
  return (
    <Query q={q} label="Die beste Wahl wird gerechnet …">
      {({ list, recommended, basis, considered, notes, offers, candidates, profile, objective: goal }) => {
        if (!candidates) return (
          <Panel accent title="Einkaufsliste">
            <Empty icon={<ShoppingCart />} title="Noch keine Angebote" action={<div className="row tight">{addButtons}</div>}>Gib der App ein paar Angebote – sie sagt dir, welche zusammen deine Lücken am besten schließen.</Empty>
            <ol className="howto">{[
              pob?.available ? 'Angebote einfügen: im Spiel oder auf der Handelsseite kopieren und hier Strg+V drücken – oder die Treffer aus Path of Building übernehmen.' : 'Angebote einfügen: im Spiel oder auf der Handelsseite kopieren und hier Strg+V drücken. Den Preis trägst du dazu ein.',
              'Die App stellt die Einkaufsliste zusammen, die deine Elementar-Resistenzen ans Cap bringt und am wenigsten kostet.',
              'Whisper kopieren, im Spiel kaufen, hier „Gekauft“ wählen – fertig.',
            ].map((t, i) => <li key={i}><span className="step-mark" aria-hidden>{i + 1}</span><span>{t}</span></li>)}</ol>
          </Panel>
        );
        const ids = list.chosen;
        const own = !sameSet(ids, recommended);
        const names = list.picks.map((x) => x.itemName);
        const gap0 = list.baseline.resGap;
        const need = list.baseline.needPoints > 0;
        const unknown = list.resistances.some((r) => ELEMENTAL.includes(r.key) && r.total == null);
        const worse = list.coveredPct != null && list.coveredPct < 0;
        const lost = list.resistances.some((r) => { const b = list.baseline.resistances.find((x) => x.key === r.key); return ELEMENTAL.includes(r.key) && r.total != null && b?.total != null && r.total < b.total; });
        const slotOf = new Map(list.slots.flatMap((s) => s.options.map((o) => [o.candidateId, s.slot] as const)));
        const set = (next: string[], focus: string | null) => { focusAfter.current = focus; save(sameSet(next, recommended) ? null : next); };
        const current = () => latest.current ?? recommended;
        // Was der Knopf zeigt, gilt: Ein zweiter Druck auf „Auf die Liste“, bevor die Antwort da ist, nimmt das Item nicht wieder herunter.
        const toggle = (o: C.ListOption) => set(o.onList ? current().filter((x) => x !== o.candidateId) : [...current().filter((x) => slotOf.get(x) !== o.slot && x !== o.candidateId), o.candidateId], o.candidateId);
        const remove = (id: string) => { set(current().filter((x) => x !== id), id); if (!document.querySelector(`[data-rank="${id}"]`)) slipRef.current?.focus(); };
        const result = ids.length ? sims.result(ids) : undefined;
        const left = list.budget != null && list.withinBudget != null ? Math.round((list.budget - list.cost.inRef) * 100) / 100 : null;
        const capWord = unknown ? 'alle eingetragenen Elementar-Resistenzen' : 'alle Elementar-Resistenzen';
        const stand = unknown ? 'Deine eingetragenen Elementar-Resistenzen stehen' : 'Deine Elementar-Resistenzen stehen';
        const blind = goal === 'damage' && !profile.usable;
        const rarityName = <span className="en" lang="en">Rarity of Items found</span>;
        const magicFind = <span className="en" lang="en">Magic Find</span>;
        const anyHelp = list.slots.some((x) => x.options.some((o) => o.helps));
        const wd = goal === 'damage' ? list.weaponDamage : [];
        return (
          <Panel accent>
            <p className="sr-only" role="status">{q.isFetching ? 'Die Einkaufsliste wird neu gerechnet.' : `Einkaufsliste: ${names.join(', ') || 'leer'}.${ids.length ? ` Summe ${costText(list.cost)}.` : ''}`}</p>
            <div className="answer" aria-busy={q.isFetching || undefined}>
              <div><div className="label">{GOAL_LABEL}</div><Segmented label={GOAL_LABEL} value={picked} onChange={setGoal} options={GOALS} /></div>
              <div className="stack tight">
                <div className="eyebrow">{!ids.length ? 'Nichts auf der Liste' : own ? 'Deine eigene Liste' : goal === 'damage' ? 'Unser Vorschlag für mehr Schaden' : goal === 'rarity' ? <>Unser Vorschlag für mehr {magicFind}</> : basis === 'covers' ? 'Deine beste Wahl' : basis === 'closest' ? 'Am nächsten dran' : 'Unser Vorschlag'}</div>
                <h2 className="answer-title">{goal !== 'needs' ? (
                  blind ? (profile.mainSkill ? <>Der Hauptskill <em className="en" lang="en">{profile.mainSkill.name}</em> lässt sich nicht einordnen – ohne das gibt es keine Sortierung nach Schaden.</> : 'Für die Sortierung nach Schaden fehlt der Hauptskill.')
                  : !ids.length ? (own ? 'Deine Einkaufsliste ist leer.'
                    : goal === 'damage' ? (anyHelp ? 'Jedes Angebot mit mehr Schadenswerten für deinen Build reißt woanders eine Lücke oder kostet Resistenz.' : 'Keines deiner Angebote bringt mehr Schadenswerte, die die App deinem Build zuordnen kann.')
                    : anyHelp ? <>Jedes Angebot mit mehr {rarityName} reißt woanders eine Lücke oder kostet Resistenz.</> : <>Keines deiner Angebote bringt mehr {rarityName}.</>)
                  : own ? <>Auf deiner Liste: <Names names={names} />.</>
                  : goal === 'damage' ? <>Für mehr Schaden mit <em className="en" lang="en">{profile.mainSkill?.name}</em>: <Names names={names} />.</>
                  : <>Für mehr {magicFind}: <Names names={names} />.</>
                ) : !ids.length
                  ? own ? 'Deine Einkaufsliste ist leer.' : gap0 > 0 ? 'Keines deiner Angebote verkleinert die Lücke bei den Elementar-Resistenzen.' : `${stand} – und keines der Angebote baut offenen Bedarf ab.`
                  : list.resGap > gap0 ? <>Mit <Names names={names} /> {short(list.resGap, 'dir')} bis zum Cap – {fmt(list.resGap - gap0)} mehr als heute.</>
                  : list.resGap > 0 ? <>Mit <Names names={names} /> {short(list.resGap, 'dir noch')} bis zum Cap.</>
                  : gap0 > 0 ? (own ? <>Mit <Names names={names} /> stehen {capWord} am Cap.</> : <>Kauf <Names names={names} /> – dann stehen {capWord} am Cap.</>)
                  : list.coveredPct != null && list.coveredPct > 0 ? <>{stand}. Mit <Names names={names} /> deckst du {fmt(roundPct(list.coveredPct))} % deines offenen Bedarfs.</>
                  : worse ? <>{stand}. Mit <Names names={names} /> wäre aber mehr offen als heute.</>
                  : <>{stand}. Auf deiner Liste: <Names names={names} />.</>}</h2>
                <div className="row tight">
                  <p className="small muted">{own ? 'Du hast die Empfehlung geändert. Alles hier rechnet mit deiner Liste.'
                    : blind ? 'Sobald der Hauptskill feststeht, sortiert die App hier nach Schaden.'
                    : !ids.length ? 'Füge weitere Angebote ein, dann rechnet die App neu.'
                    : goal === 'damage' ? 'Je Slot das Angebot, das für deinen Build am meisten Schadenswerte mitbringt, ohne eine Lücke zu reißen oder eine Elementar-Resistenz unter das Cap zu ziehen. Das ist ein Ausgangspunkt – wie viel Schaden es wirklich bringt, rechnet nur Path of Building.'
                    : goal === 'rarity' ? <>Je Slot das Angebot mit der meisten {rarityName}, das keine Lücke reißt und keine Elementar-Resistenz unter das Cap zieht.</>
                    : basis === 'greedy' ? 'Schritt für Schritt zusammengestellt: immer das Item, das mit dem Rest der Liste am meisten offenen Bedarf abbaut. Das ist ein guter Ausgangspunkt, nicht zwingend die beste denkbare Liste.'
                    : `${basis === 'covers' ? 'Der günstigste Weg' : 'Der beste Weg'} – geprüft: ${fmt(considered)} ${considered === 1 ? 'Kombination' : 'Kombinationen'} aus ${fmt(candidates)} ${candidates === 1 ? 'Angebot' : 'Angeboten'}.`}</p>
                  {own && <Button size="sm" icon={<RotateCcw />} onClick={() => { save(null); slipRef.current?.focus(); }}>Empfehlung wiederherstellen</Button>}
                </div>
              </div>
              {blind && <Note tone="warn">{profile.notes[0] ?? 'Für diesen Build lässt sich nicht ablesen, welche Schadenswerte wirken.'} Deshalb gibt es hier keine Schadens-Punkte.</Note>}
              {goal !== 'needs' && gap0 > 0 && <Note>Bei deinen Elementar-Resistenzen {short(gap0)} bis zum Cap. Diese Sortierung schließt die Lücke nicht – dafür gibt es „Lücken schließen“.</Note>}
              {worse && <Note tone="warn">Mit dieser Liste wäre mehr offen als heute. Meist liegt das daran, dass ein heute getragenes Item etwas mitbringt, das dann fehlt.</Note>}
              {list.newIssues.length > 0 && <Note tone="warn">Achtung, diese Liste reißt neue Lücken: {list.newIssues.join(' · ')}</Note>}
              {notes.map((n, i) => <Note key={i} tone="warn">{n}</Note>)}
              <div className="answer-grid">
                <div className="stack">
                  <div className="item-section-title">{ids.length ? 'Deine Elementar-Resistenzen danach' : 'Deine Elementar-Resistenzen'}</div>
                  <ResVials before={ids.length ? list.baseline.resistances : []} after={list.resistances} />
                  <p className="xs faint">{ids.length ? `Der Strich ist das Cap. Gedämpft: dein Stand heute. Leuchtend: was die Liste dazubringt.${lost ? ' Schraffiert: was mit der Liste wegfällt.' : ''}` : 'Der Strich ist das Cap.'}</p>
                </div>
                <section className="slip" ref={slipRef} tabIndex={-1} aria-label="Einkaufsliste">
                  <div className="item-section-title">Einkaufsliste</div>
                  {ids.length > 0 ? (
                    <>
                      <ol className="slip-list">{list.picks.map((x, i) => { const o = offers[x.candidateId]; return (
                        <li key={x.candidateId} className="slip-row">
                          <span className="step-mark" aria-hidden>{i + 1}</span>
                          <strong className="slip-name en" lang="en">{x.itemName}</strong>
                          <span className="slip-price num">{fmtPrice(x.price)}</span>
                          <span className="slip-meta">{x.slotLabel}{x.replaces ? <> · ersetzt „<span className="en" lang="en">{x.replaces}</span>“</> : ''}{o?.trader ? ` · Verkäufer ${o.trader}` : ''}</span>
                          <span className="slip-actions">
                            {o?.whisper && <CopyButton text={o.whisper} label="Whisper kopieren" />}
                            <Button size="sm" icon={<Check />} aria-label={`Gekauft: ${x.itemName}`} onClick={() => onBuy({ candidateId: x.candidateId, name: x.itemName, slotLabel: x.slotLabel, price: x.price })}>Gekauft</Button>
                            <Button size="sm" variant="ghost" iconOnly icon={<X />} onClick={() => remove(x.candidateId)}>„{x.itemName}“ von der Liste nehmen</Button>
                          </span>
                        </li>
                      ); })}</ol>
                      <div className="slip-total"><span className="item-section-title">Summe</span><span className="fact-value">{costText(list.cost)}</span></div>
                      <div className="row tight"><BudgetBadge within={list.withinBudget} budget={list.budget} />{list.withinBudget === true && left != null && <span className="xs faint">danach bleiben {fmt(left)} {currency(list.ref)}</span>}{list.withinBudget === false && <span className="xs faint">dein Budget: {fmt(list.budget)} {currency(list.ref)}</span>}</div>
                      {wd.map((x) => <div key={x.slotLabel} className="row between nowrap"><span className="small">Waffenschaden je Sekunde{wd.length > 1 ? <> · <span className="en" lang="en">{x.itemName}</span></> : null}{x.after && (x.before?.provenance === 'estimated' || x.after.provenance === 'estimated') ? <> <Prov p="estimated" /></> : null}</span>{x.after ? <strong className={`num nowrap${x.before && x.after.dps < x.before.dps ? ' down' : ''}`}>{x.before ? `${fmt(Math.round(x.before.dps))} → ` : ''}{fmt(Math.round(x.after.dps))}</strong> : <span className="small muted">nicht ablesbar</span>}</div>)}
                      {goal === 'damage' && list.damagePoints != null && <div className="row between nowrap"><span className="small">{wd.length ? 'Übrige Werte: Schadens-Punkte' : 'Schadens-Punkte gegenüber heute'}</span><strong className={`num${list.damagePoints < 0 ? ' down' : ''}`}>{signed(list.damagePoints)}</strong></div>}
                      {goal === 'rarity' && <div className="row between nowrap"><span className="small">Mehr {rarityName}</span><strong className={`num${list.rarity < 0 ? ' down' : ''}`}>{signed(list.rarity, ' %')}</strong></div>}
                      {list.coveredPct != null && (
                        <div className="stack tight">
                          <div className="row between"><span className="small">{worse ? 'Vergrößert deinen offenen Bedarf um' : 'Deckt von deinem offenen Bedarf'}</span><strong className={`num${worse ? ' down' : ''}`}>{fmt(roundPct(Math.abs(list.coveredPct)))} %</strong></div>
                          <div className="rank-bar" aria-hidden><div className="rank-fill" style={{ width: `${Math.max(0, Math.min(100, list.coveredPct))}%` }} /></div>
                          <p className="xs faint">{list.remaining.length ? <>Danach noch offen: {list.remaining.map((n, i) => <span key={n.key}>{i ? ' · ' : ''}<span className="en" lang="en">{n.label}</span> {n.unit === '%' ? pp(n.gap) : fmt(n.gap, n.unit)}</span>)}</> : 'Danach ist nach dieser Rechnung nichts mehr offen.'}</p>
                        </div>
                      )}
                    </>
                  ) : (
                    <Empty icon={<ShoppingCart />} title="Nichts auf der Liste">Setze unten ein Angebot auf die Liste oder füge über „Angebot einfügen“ weitere ein.</Empty>
                  )}
                </section>
              </div>
              {ids.length > 0 && pobOn && (
                <div className="stack tight">
                  <div className="item-section-title">Die ganze Liste laut Path of Building</div>
                  {result && (
                    <>
                      <div className="facts">{POB_STAT.slice(0, 4).filter(([k]) => result.stats[k]?.pct != null).map(([k, label]) => { const v = Math.round(result.stats[k]!.pct! * 10) / 10; return <div key={k} className="fact"><span className="item-section-title en" lang="en">{label}</span><span className={`fact-value ${v > 0 ? 'up' : v < 0 ? 'down' : 'faint'}`}>{signed(v, ' %')}</span></div>; })}</div>
                      <p className="xs faint">Gerechnet von Path of Building für den dort geöffneten Build {buildName(result.build)}.</p>
                      {result.unsupported.length > 0 && <Note tone="warn">Path of Building konnte diese Zeilen nicht lesen; sie fehlen im Ergebnis: <span className="en" lang="en">{result.unsupported.flatMap((u) => u.lines).join(' · ')}</span></Note>}
                      {result.missing.length > 0 && <Note tone="warn">Ohne Item-Text nicht mitgerechnet: <span className="en" lang="en">{result.missing.join(' · ')}</span></Note>}
                    </>
                  )}
                  <div className="row tight"><PobCalcButton sims={sims} ids={ids} /></div>
                </div>
              )}
              <div className="stack">
                <div className="stack tight">
                  <div className="item-section-title">Alternativen je Slot</div>
                  <p className="small muted">{goal === 'damage'
                    ? (blind ? <>Ohne einen Hauptskill, den die App einordnen kann, gibt es keine Schadens-Punkte. Die Reihenfolge unten richtet sich deshalb nach offenem Bedarf und Preis – markiere unter <Link to="/skills">Skills & Support Gems</Link> deinen Hauptskill oder lade einen Ziel-Build.</>
                      : <>Die Punkte zählen, was ein Item an Schadenswerten mitbringt, die für <strong className="en" lang="en">{profile.mainSkill?.name}</strong> (<span className="en" lang="en">{profile.kindLabel}</span>) wirken – gegenüber dem Item, das du heute trägst. 100 Punkte sind ein bestmöglicher Wert. Das ist keine DPS-Zahl: Wie stark ein Wert wirkt, rechnet nur Path of Building{pobOn ? ' – je Slot auf Knopfdruck' : ''}.</>)
                    : goal === 'rarity'
                    ? <>Die Zahl sagt, wie viel mehr {rarityName} ein Item mitbringt als das, das du heute trägst – direkt aus den Item-Texten. Der Balken ist bei 50 % voll. Angebote, die eine Lücke reißen oder eine Elementar-Resistenz unter das Cap ziehen, stehen hinten; ob sie das tun, hängt vom Rest deiner Liste ab.</>
                    : need
                    ? <>Die Prozentzahl und ihr Balken sagen, wie viel von deinem heute offenen Bedarf – Resistenzen, Attribute, Spirit, Ziel-Build – ein Item deckt. Gerechnet wird immer mit dem Rest deiner Einkaufsliste: Setzt du woanders etwas auf die Liste, ordnet sich die Rangfolge neu. Eine negative Zahl heißt: Mit diesem Item wäre mehr offen als ohne. Schaden steckt nicht in der Zahl{pobOn ? ' – den rechnet auf Knopfdruck Path of Building.' : pob?.available ? ' – den rechnet Path of Building, sobald die Verbindung unter Einstellungen → Datenquellen eingeschaltet ist.' : '; den rechnet nur Path of Building.'}</>
                    : <>Nach dieser Rechnung ist bei dir nichts offen – darum gibt es keine Prozentzahl. Ob ein Item mehr Schaden bringt, rechnet nur Path of Building.</>}</p>
                  {goal === 'damage' && !blind && (
                    <details className="small"><summary>Wie die Punkte entstehen</summary>
                      <ul className="bullets">
                        <li>Grundlage ist dein <Link to="/ziel-build">Build-Profil</Link>, gelesen aus {profile.basis === 'target' ? <>dem Ziel-Build „{profile.buildName}“</> : 'dem, was dein Charakter gerade spielt'}. Werte, die für den Hauptskill nichts tun, bekommen keine Punkte.</li>
                        <li>100 Punkte sind ein bestmöglicher Wert auf diesem Itemtyp. Kann der Wert dort nicht rollen, gilt bei allgemeinem Schaden der Wert für eine einzelne Schadensart auf diesem Itemtyp, sonst der beste auf anderer Ausrüstung, zuletzt der beste im Spiel. Der Balken ist bei 300 Punkten voll.</li>
                        <li>Bedingte Werte und Besonderheiten, die die App nicht einordnen kann, stehen als „nicht bewertet“ dabei – ohne Punkte.</li>
                        <li>Bei Waffen eines Attack-Builds zählt zuerst der Schaden der Waffe selbst. Eine Prozentzahl gibt es nur, wenn beide Waffen mit ihren Eigenschaftszeilen vorliegen. Fehlen sie, wird geschätzt – das steht dann dabei.</li>
                        {pobOn && <li>Rechnet Path of Building für einen Slot, sortiert sich dieser Slot nach dessen <span className="en" lang="en">Full DPS</span>. Der Vorschlag oben bleibt, wie er ist.</li>}
                        <li>Angebote, die eine Lücke reißen oder eine Elementar-Resistenz unter das Cap ziehen, stehen hinten. Ob sie das tun, hängt vom Rest deiner Liste ab.</li>
                      </ul>
                    </details>
                  )}
                </div>
                <div className="ranks">{list.slots.map((s) => {
                  const context = list.picks.filter((x) => x.slot !== s.slot).map((x) => x.candidateId);
                  const key = `${s.slot}|${simKey(context)}`;
                  return <SlotRanking key={s.slot} slot={s} goal={goal} blind={blind} listed={list.picks.some((x) => x.slot === s.slot)} others={context.length > 0} unknown={unknown} pob={pobOn} pobResult={sims.rank(key)}
                    pobBusy={sims.rankBusy(key)} pobLocked={sims.rankLocked} onPob={(options) => sims.startRank({ key, context, options })} onToggle={toggle} />;
                })}</div>
              </div>
              <div className="row between">
                <p className="xs faint">Die App kauft nichts und schreibt niemanden an.{ids.length ? ' „Gekauft“ wählst du erst, wenn du das Item im Spiel hast.' : ''}</p>
                <Button size="sm" variant="ghost" onClick={onDetails}>Alle Details anzeigen</Button>
              </div>
            </div>
          </Panel>
        );
      }}
    </Query>
  );
}

export function ComparePage() {
  const { characterId, boot } = useApp();
  const [params, setParams] = useSearchParams();
  // Ein Link mit Slot (z. B. aus dem Equipment) will den Vergleich für diesen Slot zeigen – das liegt in der Detailansicht.
  const [view, setViewState] = useState<View>(() => (params.get('slot') ? 'details' : storedView()));
  const segRef = useRef<HTMLDivElement>(null);
  const setView = (v: View) => {
    setViewState(v);
    if (v === 'simple' && params.get('slot')) setParams({}, { replace: true });
    try { localStorage.setItem(VIEW_KEY, v); } catch { /* ohne Speicher gilt die Wahl nur für diesen Besuch */ }
  };
  const slot = view === 'details' ? params.get('slot') ?? '' : '';
  const q = useCharQuery(characterId, 'candidates', () => api<Candidates>(`/characters/${characterId}/candidates${slot ? `?slot=${slot}` : ''}`), [slot]);
  const hist = useCharQuery(characterId, 'history', () => api<{ snapshots: Snapshot[]; purchases: Purchase[] }>(`/characters/${characterId}/history`));
  const [sel, setSel] = useState<string | null>(null);
  const [adding, setAdding] = useState<{ text: string } | null>(null);
  const [importing, setImporting] = useState(false);
  const pob = usePobStatus().data;
  const sims = usePobSims();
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
  const [buying, setBuying] = useState<Buying | null>(null);
  const [applying, setApplying] = useState<Purchase | null>(null);
  const run = useRun();
  const purchase = useAct((v: { id: string; mode: 'simulate' | 'apply' }) => api(`/characters/${characterId}/candidates/${v.id}/purchase`, { body: { mode: v.mode } }), { onDone: () => setBuying(null) });
  const del = useAct((id: string) => api(`/candidates/${id}`, { method: 'DELETE' }));
  const applySim = useAct((id: string) => api(`/purchases/${id}/apply`, { method: 'POST' }), { onDone: () => setApplying(null) });
  const delPurchase = useAct((id: string) => api(`/purchases/${id}`, { method: 'DELETE' }));
  return (
    <Page title="Item-Vergleich" sub={view === 'simple' ? 'Füge Angebote ein – die App sagt dir, was du kaufen sollst.' : 'Stelle Angebote deinem ausgerüsteten Item gegenüber: alle Wertänderungen, Anforderungen, Passung zum Ziel-Build und eine begründete Kaufempfehlung. „Kauf simulieren“ ändert deine Ausrüstung nicht.'}
      actions={<>{pob?.available && <Button icon={<Download />} onClick={() => setImporting(true)}>Aus Path of Building übernehmen</Button>}<Button variant="primary" icon={<Plus />} onClick={() => setAdding({ text: '' })}>Angebot einfügen</Button></>}>
      <div className="row" ref={segRef}><Segmented label="Ansicht" value={view} onChange={setView} options={[{ value: 'simple', label: 'Einfach' }, { value: 'details', label: 'Alle Details' }]} /></div>
      {view === 'simple' ? <Answer pob={pob} sims={sims} onAdd={() => setAdding({ text: '' })} onImport={() => setImporting(true)} onBuy={setBuying}
        onDetails={() => { setView('details'); requestAnimationFrame(() => segRef.current?.querySelector<HTMLButtonElement>('[aria-pressed="true"]')?.focus()); }} /> : <>
      <PlanPanels pob={pob} sims={sims} />
      <div className="row tight">
        <div className="w-lg"><SelectField label="Slot" value={slot} onChange={(v) => { setSel(null); setParams(v ? { slot: v } : {}); }} options={[{ value: '', label: 'Alle Slots' }, ...boot.slots.map((x) => ({ value: x.id, label: x.label }))]} /></div>
      </div>
      <Query q={q} label="Angebote werden bewertet …">
        {(d) => {
          const ranked = d.ranking.map((id) => d.results.find((r) => r.candidateId === id)!).filter(Boolean);
          const current = ranked.find((r) => r.candidateId === sel) ?? ranked[0];
          if (!ranked.length) return <Panel title="Angebote im Vergleich"><Empty icon={<ShoppingCart />} title="Noch keine Angebote" action={<Button icon={<Plus />} onClick={() => setAdding({ text: '' })}>Angebot einfügen</Button>}>Füge ein oder mehrere Angebote ein, um sie mit deiner Ausrüstung zu vergleichen. Am schnellsten: Item im Spiel mit Strg+C kopieren und hier mit Strg+V einfügen.</Empty></Panel>;
          return (
            <>
              <Panel title={`Angebote im Vergleich (${ranked.length})`} flush tip="Sortiert nach Empfehlung, dann nach Punktwert. Der Punktwert misst den Abbau offener Bedarfe abzüglich neu gerissener Lücken – Schaden fließt nicht ein.">
                <div className="table-wrap"><table className="table">
                  <thead><tr><th>Angebot</th><th>Slot</th><th>Empfehlung</th><th className="r">Punktwert</th><th className="r">Preis</th><th>Wichtigste Änderungen</th><th><span className="sr-only">Aktionen</span></th></tr></thead>
                  <tbody>{ranked.map((r) => (
                    <tr key={r.candidateId} className={r.candidateId === current?.candidateId ? 'hl' : ''}>
                      <td><Button variant="ghost" size="sm" className="wrap" aria-pressed={r.candidateId === current?.candidateId} onClick={() => setSel(r.candidateId)}><span className={`en rarity-${r.candidate.rarity}`} lang="en">{itemTitle(r.candidate)}</span></Button>{r.candidateId === d.bestId && <> <Badge tone="gold">bestes Angebot</Badge></>}{r.note && <div className="xs faint">{r.note}</div>}</td>
                      <td className="nowrap">{r.slotLabel}</td>
                      <td><Badge tone={TONE[r.verdict.rating]}>{r.verdict.ratingLabel}</Badge></td>
                      <td className="r num">{fmt(r.verdict.score)}</td>
                      <td className="r num nowrap">{fmtPrice(r.price)}</td>
                      <td><span className="chips">{[...r.deltas].sort((x, y) => Math.abs(y.delta) - Math.abs(x.delta)).slice(0, 4).map((x) => <span key={x.key} className="chip"><span className="en" lang="en">{x.label}</span><Delta value={x.delta} higherIsBetter={x.higherIsBetter} /></span>)}</span></td>
                      <td className="r"><Button size="sm" variant="ghost" iconOnly icon={<Trash2 />} onClick={async () => { if (await ask({ title: 'Angebot löschen?', text: <p>„{itemTitle(r.candidate)}“ wird aus dem Vergleich entfernt.</p>, confirmLabel: 'Löschen' })) run(del.mutateAsync(r.candidateId), 'Angebot gelöscht.'); }}>Angebot löschen</Button></td>
                    </tr>
                  ))}</tbody>
                </table></div>
              </Panel>
              {current && (
                <Panel title={`Vergleich: ${itemTitle(current.candidate)}`}>
                  <EvaluationView e={current} footer={
                    <div className="form-actions">
                      <Button icon={<ShoppingCart />} busy={purchase.isPending} onClick={() => run(purchase.mutateAsync({ id: current.candidateId, mode: 'simulate' }), 'Kauf simuliert – deine Ausrüstung ist unverändert. Eintrag unter „Simulierte Käufe“.')}>Kauf simulieren</Button>
                      <Button variant="primary" icon={<Check />} onClick={() => setBuying({ candidateId: current.candidateId, name: itemTitle(current.candidate), slotLabel: current.slotLabel, price: current.price })}>Gekauft</Button>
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
            const simulated = h.purchases.filter((p) => p.simulated && !p.applied);
            return simulated.length ? (
              <ul className="list">{simulated.map((p) => (
                <li key={p.id} className="row between">
                  <span><strong className="en" lang="en">{p.itemName}</strong> <span className="xs faint">{p.slot ? boot.slots.find((s) => s.id === p.slot)?.label ?? p.slot : ''} · {fmtPrice(p.price)} · simuliert {fmtDate(p.createdAt)}</span></span>
                  <span className="row tight"><Button size="sm" onClick={() => setApplying(p)}>Als gekauft anlegen</Button><Button size="sm" variant="ghost" iconOnly icon={<Trash2 />} onClick={async () => { if (await ask({ title: 'Simulation löschen?', text: <p>Das lässt sich nicht rückgängig machen.</p>, confirmLabel: 'Löschen' })) run(delPurchase.mutateAsync(p.id), 'Simulation gelöscht.'); }}>Simulation löschen</Button></span>
                </li>
              ))}</ul>
            ) : <Empty title="Keine simulierten Käufe">„Kauf simulieren“ legt hier einen Eintrag an, ohne deine Ausrüstung zu ändern.</Empty>;
          }}
        </Query>
      </Panel>
      </>}
      {adding && <AddDialog slot={slot} text={adding.text} onClose={() => setAdding(null)} />}
      {importing && <PobImportDialog onClose={() => setImporting(false)} />}
      <Confirm open={!!buying} onClose={() => setBuying(null)} title="Kauf übernehmen?" confirmLabel="Ausrüsten und in die Kaufhistorie eintragen" busy={purchase.isPending} onConfirm={() => buying && run(purchase.mutateAsync({ id: buying.candidateId, mode: 'apply' }), 'Item ausgerüstet und Kauf eingetragen.')}>
        <p>„<span className="en" lang="en">{buying?.name ?? ''}</span>“ ersetzt das Item in {buying?.slotLabel}. Die App kauft nichts – bestätige nur, wenn du das Item im Spiel tatsächlich erworben hast.</p>
        {buying?.price && <p className="small muted">Eingetragener Preis: {fmtPrice(buying.price)}</p>}
      </Confirm>
      <Confirm open={!!applying} onClose={() => setApplying(null)} title="Als gekauft anlegen?" confirmLabel="Anlegen" busy={applySim.isPending} onConfirm={() => applying && run(applySim.mutateAsync(applying.id), 'Item angelegt.')}>
        {applying && <p>„{applying.itemName}“ ersetzt das Item im Slot {boot.slots.find((s) => s.id === applying.slot)?.label ?? applying.slot ?? '–'}. Die App kauft nichts – sie übernimmt nur, was du im Spiel gekauft hast.</p>}
      </Confirm>
    </Page>
  );
}
