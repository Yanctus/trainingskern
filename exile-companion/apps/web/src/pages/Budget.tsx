// Budget-Manager: Bestand, Kurse mit Quelle und Stand, Upgrade-Plan innerhalb des Budgets, Kaufhistorie.
import { useState } from 'react';
import { Plus, RefreshCw, Save, Trash2 } from 'lucide-react';
import type * as C from '@exile/core';
import { api, useAct, useCharQuery, useDebounced, type BudgetTotal, type DataSource } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Checkbox, Empty, Note, Prov, NumField, Page, Panel, PRIORITY_LABEL, Query, Stale, Stat, TextField, currency, fmt, fmtDate, price, useAsk, useRun, useToast } from '../ui.tsx';
import { LinkBtn } from '../game.tsx';

interface Budget { holdings: C.CurrencyHolding[]; rates: C.CurrencyRate[]; ref: string; total: BudgetTotal; league: string; plan: C.BudgetPlan; planned: number; ninja: { enabled: boolean; source: DataSource | null } }
interface PlanOpts { maxAmount: number | null; reservePct: number | null; singlePct: number | null; includeLow: boolean; assumptions: Record<string, number> }
interface Purchase { id: string; createdAt: string; slot: string | null; itemName: string; price: { amount: number; currency: string } | null; simulated: boolean; applied: boolean; note: string | null }
const BASE = ['divine', 'exalted', 'chaos'];
const r2 = (n: number) => Math.round(n * 100) / 100;

function HoldingsForm({ data }: { data: Budget }) {
  const { characterId } = useApp();
  const initial = [...BASE.map((c) => ({ currency: c, amount: data.holdings.find((h) => h.currency === c)?.amount ?? 0 })), ...data.holdings.filter((h) => !BASE.includes(h.currency))];
  const [rows, setRows] = useState<{ currency: string; amount: number | null }[]>(initial);
  const run = useRun();
  const save = useAct(() => api(`/characters/${characterId}/budget/holdings`, { method: 'PUT', body: { holdings: rows.filter((r) => r.currency.trim() && (r.amount ?? 0) > 0).map((r) => ({ currency: r.currency.trim(), amount: r.amount })) } }));
  const set = (i: number, patch: Partial<{ currency: string; amount: number | null }>) => setRows(rows.map((r, j) => (j === i ? { ...r, ...patch } : r)));
  return (
    <form className="stack" onSubmit={(e) => { e.preventDefault(); run(save.mutateAsync(), 'Bestand gespeichert.'); }}>
      <div className="form-grid">
        {rows.map((r, i) => i < BASE.length
          ? <NumField key={r.currency} label={`${currency(r.currency)} Orbs`} min={0} value={r.amount} onChange={(amount) => set(i, { amount })} />
          : (
            <div key={i} className="row tight nowrap bottom">
              <TextField label="Weitere Währung" value={r.currency} onChange={(v) => set(i, { currency: v })} placeholder="z. B. Regal" />
              <NumField label="Menge" min={0} value={r.amount} onChange={(amount) => set(i, { amount })} />
              <Button variant="ghost" iconOnly icon={<Trash2 />} onClick={() => setRows(rows.filter((_, j) => j !== i))}>Währung entfernen</Button>
            </div>
          ))}
      </div>
      <div className="form-actions">
        <Button icon={<Plus />} onClick={() => setRows([...rows, { currency: '', amount: null }])}>Weitere Währung</Button>
        <Button type="submit" variant="primary" icon={<Save />} busy={save.isPending}>Bestand speichern</Button>
      </div>
    </form>
  );
}

function RatesPanel({ data }: { data: Budget }) {
  const [cur, setCur] = useState('');
  const [val, setVal] = useState<number | null>(null);
  const run = useRun();
  const ask = useAsk();
  const toast = useToast();
  const save = useAct(() => api('/rates', { method: 'PUT', body: { league: data.league, currency: cur.trim(), ref: data.ref, value: val } }), { onDone: () => { setCur(''); setVal(null); } });
  const del = useAct((c: string) => api('/rates', { method: 'DELETE', body: { league: data.league, currency: c, ref: data.ref } }));
  const refresh = useAct(() => api<{ rates: unknown[]; fromCache: boolean; stale: boolean; note?: string }>('/rates/refresh', { body: { league: data.league, force: true } }));
  const rates = data.rates.filter((r) => r.ref === data.ref);
  const ok = cur.trim().length > 0 && (val ?? 0) > 0 && cur.trim().toLowerCase() !== data.ref;
  return (
    <Panel title={`Kurse in ${currency(data.ref)}`} tip="Jeder Kurs trägt Quelle und Zeitpunkt. Ohne Kurs wird eine Währung nicht in die Summe eingerechnet – die App schätzt keine Kurse.">
      <div className="stack">
        <p className="small muted">Liga: <span className="en" lang="en">{data.league}</span> · Referenzwährung: {currency(data.ref)} (änderbar unter Einstellungen)</p>
        {rates.length ? (
          <div className="table-wrap"><table className="table">
            <thead><tr><th>Währung</th><th className="r">1 Einheit = </th><th>Quelle</th><th>Stand</th><th><span className="sr-only">Aktionen</span></th></tr></thead>
            <tbody>{rates.map((r) => (
              <tr key={r.currency}>
                <td className="en" lang="en">{currency(r.currency)}</td><td className="r num">{fmt(r2(r.value))} {currency(r.ref)}</td>
                <td className="small">{r.source}</td><td><Stale at={r.fetchedAt} source={r.source} /></td>
                <td className="r"><Button size="sm" variant="ghost" iconOnly icon={<Trash2 />} onClick={async () => { if (await ask({ title: 'Kurs löschen?', text: <p>Das lässt sich nicht rückgängig machen.</p>, confirmLabel: 'Löschen' })) run(del.mutateAsync(r.currency), 'Kurs gelöscht.'); }}>Kurs löschen</Button></td>
              </tr>
            ))}</tbody>
          </table></div>
        ) : <Empty title="Noch keine Kurse">Trage Kurse von Hand ein{data.ninja.enabled ? ' oder rufe sie von poe.ninja ab' : ''}. Bis dahin zählt nur dein Bestand in {currency(data.ref)}.</Empty>}
        <form className="row bottom" onSubmit={(e) => { e.preventDefault(); if (ok) run(save.mutateAsync(), 'Kurs gespeichert (Quelle: manuell).'); }}>
          <TextField label="Währung" value={cur} onChange={setCur} placeholder="z. B. exalted" list="currencies" />
          <datalist id="currencies">{BASE.filter((c) => c !== data.ref).map((c) => <option key={c} value={c} />)}</datalist>
          <NumField label={`Wert in ${currency(data.ref)}`} value={val} min={0} step={0.0001} onChange={setVal} />
          <Button type="submit" icon={<Save />} busy={save.isPending} disabled={!ok}>Kurs eintragen</Button>
        </form>
        {data.ninja.enabled ? (
          <div className="row between">
            <span className="small muted">poe.ninja: {data.ninja.source?.lastSuccessAt ? <>letzter erfolgreicher Abruf {fmtDate(data.ninja.source.lastSuccessAt)}</> : 'noch kein erfolgreicher Abruf'}{data.ninja.source?.lastError ? <> · letzter Fehler: {data.ninja.source.lastError}</> : null}</span>
            <Button icon={<RefreshCw />} busy={refresh.isPending} onClick={async () => { const r = await run(refresh.mutateAsync()); if (r) toast(r.note ?? (r.fromCache ? 'Kurse aus dem Zwischenspeicher übernommen.' : `${r.rates.length} Kurse von poe.ninja übernommen.`), r.stale); }}>Kurse von poe.ninja abrufen</Button>
          </div>
        ) : <Note>poe.ninja ist ausgeschaltet. Schaltest du die Quelle unter Einstellungen → Datenquellen ein, kannst du hier Kurse abrufen; die App übernimmt sie nur, wenn die Antwort dem erwarteten Format entspricht, und zeigt Quelle und Zeitpunkt an.</Note>}
      </div>
    </Panel>
  );
}

function Purchases() {
  const { characterId } = useApp();
  const q = useCharQuery(characterId, 'history', () => api<{ purchases: Purchase[] }>(`/characters/${characterId}/history`));
  return (
    <Panel title="Kaufhistorie" actions={<LinkBtn to="/historie">Zur Historie</LinkBtn>}>
      <Query q={q}>{(d) => d.purchases.length ? (
        <ul className="list">{d.purchases.slice(0, 8).map((p) => (
          <li key={p.id} className="row between">
            <span><strong className="en" lang="en">{p.itemName}</strong> <span className="xs faint">{fmtDate(p.createdAt)}</span></span>
            <span className="row tight"><Badge tone={p.applied ? 'up' : 'warn'}>{p.applied ? 'gekauft und angelegt' : 'nur simuliert'}</Badge><span className="num">{price(p.price)}</span></span>
          </li>
        ))}</ul>
      ) : <Empty title="Noch keine Käufe">Käufe und Simulationen aus dem Item-Vergleich erscheinen hier. Die App kauft nie selbst – du trägst ein, was du im Spiel gekauft hast.</Empty>}</Query>
    </Panel>
  );
}

export function BudgetPage() {
  const { characterId } = useApp();
  const [opts, setOpts] = useState<PlanOpts>({ maxAmount: null, reservePct: 10, singlePct: 60, includeLow: false, assumptions: {} });
  const body = { maxAmount: opts.maxAmount && opts.maxAmount > 0 ? opts.maxAmount : undefined, reserveShare: Math.min(90, Math.max(0, opts.reservePct ?? 0)) / 100, maxSingleShare: Math.min(100, Math.max(10, opts.singlePct ?? 60)) / 100, includeLow: opts.includeLow, priceAssumptions: Object.fromEntries(Object.entries(opts.assumptions).filter(([, v]) => v > 0)) };
  const sent = useDebounced(body);
  const q = useCharQuery(characterId, 'budget', () => api<Budget>(`/characters/${characterId}/budget`, { body: sent }), [JSON.stringify(sent)]);
  return (
    <Page title="Budget" sub="Was du hast, was es wert ist und welche Upgrades sich damit am meisten lohnen. Preise stammen ausschließlich von dir oder aus einer Quelle mit Zeitstempel – die App erfindet keine Marktpreise.">
      <Query q={q} label="Budget wird berechnet …">
        {(d) => (
          <>
            <div className="grid side">
              <Panel title="Dein Bestand" accent><HoldingsForm key={JSON.stringify(d.holdings)} data={d} /></Panel>
              <Panel title="Gesamtwert">
                <div className="stack tight">
                  <Stat label={`Summe in ${currency(d.total.ref)}`} value={r2(d.total.total)} prov="calculated" source="Bestand mal gespeicherte Kurse" foot={<span className="xs faint">umgerechnet mit deinen Kursen</span>} />
                  <ul className="kv">{d.total.lines.map((l) => <li key={l.currency}><span>{fmt(l.amount)} {currency(l.currency)}</span><span className="num">{l.value == null ? 'ohne Kurs' : `${fmt(r2(l.value))} ${currency(d.total.ref)}`}</span></li>)}</ul>
                  {d.total.unconverted.length > 0 && <Note tone="warn">Nicht eingerechnet, weil ein Kurs fehlt: {d.total.unconverted.map(currency).join(', ')}.</Note>}
                </div>
              </Panel>
            </div>
            <RatesPanel data={d} />
            <Panel title="Upgrade-Plan" tip="Upgrades mit deiner Preisannahme werden als beste Kombination nach Bewertungspunkten ausgewählt. Ohne Preisannahme bekommt ein Upgrade eine Obergrenze nach Priorität – das ist ein Limit für deine Suche, kein Marktpreis.">
              <div className="stack">
                <div className="form-grid">
                  <NumField label={`Höchstbetrag in ${currency(d.ref)}`} hint="Leer = gesamter Bestand" min={0} value={opts.maxAmount} onChange={(maxAmount) => setOpts({ ...opts, maxAmount })} />
                  <NumField label="Reserve (%)" hint="Bleibt unverplant" min={0} max={90} value={opts.reservePct} onChange={(reservePct) => setOpts({ ...opts, reservePct })} />
                  <NumField label="Höchstanteil je Upgrade (%)" hint="Wenn mehrere Upgrades anstehen" min={10} max={100} value={opts.singlePct} onChange={(singlePct) => setOpts({ ...opts, singlePct })} />
                </div>
                <Checkbox label="Auch Upgrades mit niedriger Priorität einplanen" checked={opts.includeLow} onChange={(includeLow) => setOpts({ ...opts, includeLow })} />
                <div className="row tight">
                  <Badge tone="gold">Verfügbar: {fmt(r2(d.plan.total))} {currency(d.ref)}</Badge><Badge>Reserve: {fmt(r2(d.plan.reserve))}</Badge>
                  <Badge tone="ice">Verplant: {fmt(r2(d.plan.planned))}</Badge><Badge tone={d.plan.remaining >= 0 ? 'up' : 'down'}>Rest: {fmt(r2(d.plan.remaining))}</Badge>
                </div>
                {opts.maxAmount != null && opts.maxAmount > d.total.total && <Note tone="warn">Der Höchstbetrag liegt über deinem Bestand ({fmt(r2(d.total.total))} {currency(d.ref)}). Der Plan rechnet mit dem genannten Betrag.</Note>}
                {d.plan.entries.length ? (
                  <div className="table-wrap"><table className="table">
                    <thead><tr><th>Upgrade</th><th>Priorität</th><th className="r">Punkte</th><th className="r">Deine Preisannahme ({currency(d.ref)})</th><th className="r">Eingeplant</th><th>Begründung</th></tr></thead>
                    <tbody>{d.plan.entries.map((e) => (
                      <tr key={e.recommendationId} className={e.included ? '' : 'dim'}>
                        <td><div className="small"><strong>{e.slotLabel}</strong></div><div className="xs muted">{e.title}</div></td>
                        <td><Badge tone={e.priority === 'critical' ? 'down' : e.priority === 'high' ? 'warn' : undefined}>{PRIORITY_LABEL[e.priority]}</Badge></td>
                        <td className="r num">{fmt(Math.round(e.score))}</td>
                        <td className="r"><div className="w-xs push"><NumField srLabel label={`Preisannahme für ${e.slotLabel}`} min={0} value={opts.assumptions[e.slot] ?? null} onChange={(v) => { const a = { ...opts.assumptions }; if (v == null || !(v > 0)) delete a[e.slot]; else a[e.slot] = v; setOpts({ ...opts, assumptions: a }); }} /></div></td>
                        <td className="r num">{e.included ? <>{fmt(r2(e.amount))} <span className="xs faint">{e.basis === 'user' ? 'deine Annahme' : 'Obergrenze'}</span></> : '–'}</td>
                        <td className="xs muted">{e.reason}</td>
                      </tr>
                    ))}</tbody>
                  </table></div>
                ) : <Empty title="Keine offenen Upgrades" action={<LinkBtn to="/optimizer" primary>Zum Gear-Optimizer</LinkBtn>}>Der Gear-Optimizer hat aktuell keine offenen Empfehlungen, die sich einplanen lassen.</Empty>}
                <ul className="bullets">{d.plan.explanation.map((x, i) => <li key={i} className="small muted">{x}</li>)}</ul>
              </div>
            </Panel>
            <Purchases />
          </>
        )}
      </Query>
    </Page>
  );
}
