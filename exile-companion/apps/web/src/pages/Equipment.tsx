// Equipment-Manager: alle Slots als Karten, Detailansicht mit Auswirkung auf den Charakter, Tausch mit Simulation, gespeicherte Stände.
import { useState } from 'react';
import { Save, Search, Trash2 } from 'lucide-react';
import type * as C from '@exile/core';
import { api, useAct, useAnalysis, useCharQuery, type Analysis, type Evaluation, type Snapshot, type TradeView } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Confirm, Dialog, Empty, ErrorNote, Loading, Note, Page, Panel, Query, Stale, Tabs, TextField, fmtDate, price as fmtPrice, useAsk, useRun } from '../ui.tsx';
import { DeltaTable, EvaluationView, ItemCard, ItemInput, ItemSheet, PriceInput, TradeFilterView, draftFromItem, itemInputFilled, itemPayload, priceOf, type ItemInputValue, type PriceDraft } from '../game.tsx';

const CATEGORY_OF = (slot: string) => slot.replace(/\d+$/, '').replace('offhand', 'focus');

function SlotDialog({ a, slot, label, onClose }: { a: Analysis; slot: string; label: string; onClose: () => void }) {
  const { characterId } = useApp();
  const item = a.state.items.find((i) => i.slot === slot);
  const [tab, setTab] = useState<'info' | 'swap' | 'trade'>(item ? 'info' : 'swap');
  const [input, setInput] = useState<ItemInputValue>({ mode: 'text', text: '' });
  const [sim, setSim] = useState<Evaluation | null>(null);
  const [trade, setTrade] = useState<TradeView | null>(null);
  const [pp, setPp] = useState<PriceDraft>({ amount: item?.purchasePrice?.amount ?? null, currency: item?.purchasePrice?.currency ?? 'divine' });
  const [mv, setMv] = useState<PriceDraft>({ amount: item?.marketValue?.amount ?? null, currency: item?.marketValue?.currency ?? 'divine' });
  const [mvSource, setMvSource] = useState(item?.marketValue?.source ?? '');
  const [note, setNote] = useState(item?.note ?? '');
  const [clearing, setClearing] = useState(false);
  const run = useRun();
  const simulate = useAct(() => api<Evaluation>(`/characters/${characterId}/simulate`, { body: { ...itemPayload(input), slot } }), { refresh: 'none', onDone: setSim });
  const equip = useAct(() => api(`/characters/${characterId}/equipment/${slot}`, { method: 'PUT', body: itemPayload(input) }), { onDone: onClose });
  const clear = useAct(() => api(`/characters/${characterId}/equipment/${slot}`, { method: 'DELETE' }), { onDone: onClose });
  const annotate = useAct(() => api(`/characters/${characterId}/equipment/${slot}/annotation`, { method: 'PATCH', body: { purchasePrice: priceOf(pp), note: note.trim() || null, marketValue: priceOf(mv) && mvSource.trim() ? { ...priceOf(mv)!, source: mvSource.trim(), at: new Date().toISOString() } : null } }));
  const loadTrade = useAct(() => api<TradeView>(`/characters/${characterId}/trade/from-item`, { body: { slot } }), { refresh: 'none', onDone: setTrade });
  const impact = a.derived.itemImpact[slot] ?? [];
  const mvMissingSource = priceOf(mv) != null && !mvSource.trim();
  return (
    <Dialog open onClose={onClose} title={label} wide>
      <Tabs label="Ansicht" value={tab} onChange={(t) => { setTab(t); if (t === 'trade' && !trade && item) run(loadTrade.mutateAsync()); }} tabs={[...(item ? [{ id: 'info' as const, label: 'Item & Auswirkung' }] : []), { id: 'swap' as const, label: item ? 'Tauschen' : 'Item eintragen' }, ...(item ? [{ id: 'trade' as const, label: 'Ähnliches Item suchen' }] : [])]} />
      {tab === 'info' && item && (
        <div className="stack">
          <div className="grid split">
            <ItemSheet item={item} />
            <div className="stack">
              <div><div className="item-section-title">Auswirkung auf den Charakter (wenn dieses Item fehlen würde)</div><DeltaTable deltas={impact} empty="Dieses Item trägt keine berechenbaren Werte bei." /></div>
              <Note>Schadensbeitrag: nicht berechnet. Gezeigt werden nur Werte, die sich aus den Modifikatoren ableiten lassen.</Note>
            </div>
          </div>
          <hr className="divider" />
          <form className="stack" onSubmit={(e) => { e.preventDefault(); if (!mvMissingSource) run(annotate.mutateAsync(), 'Angaben gespeichert.'); }}>
            <div className="grid c2">
              <div className="stack tight">
                <PriceInput label="Kaufpreis" value={pp} onChange={setPp} />
                <TextField label="Notiz" value={note} onChange={setNote} placeholder="z. B. Übergangsitem" />
              </div>
              <div className="stack tight">
                <PriceInput label="Geschätzter Marktwert" value={mv} onChange={setMv} />
                <TextField label="Quelle des Marktwerts" value={mvSource} onChange={setMvSource} placeholder="z. B. eigene Suche auf der Handelsseite" error={mvMissingSource ? 'Bitte die Quelle nennen – ohne Quelle wird kein Marktwert gespeichert.' : null} hint="Pflicht für den Marktwert – ohne Quelle wird keiner gespeichert. Die App schätzt Preise seltener Items nicht selbst." />
                {item.marketValue && <span className="small">Gespeichert: {fmtPrice(item.marketValue)} <Stale at={item.marketValue.at} source={item.marketValue.source} /></span>}
              </div>
            </div>
            <div className="form-actions">
              <Button variant="danger" icon={<Trash2 />} onClick={() => setClearing(true)}>Slot leeren</Button>
              <Button onClick={() => { setInput({ mode: 'form', draft: draftFromItem(item) }); setSim(null); setTab('swap'); }}>Item bearbeiten</Button>
              <Button type="submit" variant="primary" icon={<Save />} busy={annotate.isPending} disabled={mvMissingSource}>Angaben speichern</Button>
            </div>
          </form>
        </div>
      )}
      {tab === 'swap' && (
        <div className="stack">
          <ItemInput value={input} onChange={(v) => { setInput(v); setSim(null); }} category={CATEGORY_OF(slot)} />
          <div className="form-actions">
            <Button busy={simulate.isPending} disabled={!itemInputFilled(input)} onClick={() => run(simulate.mutateAsync())}>Tausch simulieren</Button>
            <Button variant="primary" busy={equip.isPending} disabled={!itemInputFilled(input)} onClick={() => run(equip.mutateAsync(), `${label} geändert. Der vorherige Stand liegt in der Historie.`)}>In diesem Slot ausrüsten</Button>
          </div>
          {sim && <EvaluationView e={sim} />}
        </div>
      )}
      {tab === 'trade' && (trade ? <TradeFilterView view={trade} /> : loadTrade.isError ? <ErrorNote error={loadTrade.error} /> : <Loading label="Filter wird aus den Modifikatoren des Items gebaut …" />)}
      <Confirm open={clearing} onClose={() => setClearing(false)} title={`${label} leeren?`} confirmLabel="Slot leeren" danger busy={clear.isPending} onConfirm={() => run(clear.mutateAsync(), `${label} geleert.`)}>
        <p>Das Item wird aus dem Slot entfernt und die Charakterwerte werden entsprechend fortgeschrieben. Über die Historie kannst du den Stand wiederherstellen.</p>
      </Confirm>
    </Dialog>
  );
}

function SavedSets() {
  const { characterId } = useApp();
  const q = useCharQuery(characterId, 'history', () => api<{ snapshots: Snapshot[] }>(`/characters/${characterId}/history`));
  const [label, setLabel] = useState('');
  const run = useRun();
  const ask = useAsk();
  const save = useAct(() => api(`/characters/${characterId}/equipment-sets`, { body: { label } }), { onDone: () => setLabel('') });
  const restore = useAct((id: string) => api(`/snapshots/${id}/restore`, { body: { mode: 'equipment' } }));
  const del = useAct((id: string) => api(`/snapshots/${id}`, { method: 'DELETE' }));
  const [restoring, setRestoring] = useState<Snapshot | null>(null);
  return (
    <Panel title="Gespeicherte Ausrüstungsstände" tip="Halte den aktuellen Stand fest, bevor du etwas ausprobierst. Beim Wiederherstellen werden nur die Items zurückgetauscht; die Charakterwerte gehen rechnerisch mit.">
      <div className="stack">
        <form className="row tight nowrap bottom" onSubmit={(e) => { e.preventDefault(); run(save.mutateAsync(), 'Ausrüstungsstand gespeichert.'); }}>
          <div className="grow"><TextField label="Bezeichnung" value={label} onChange={setLabel} placeholder="z. B. vor dem Amulett-Tausch" /></div>
          <Button type="submit" icon={<Save />} busy={save.isPending}>Aktuellen Stand speichern</Button>
        </form>
        <Query q={q}>
          {(h) => {
            const sets = h.snapshots.filter((s) => s.kind === 'equipment-set');
            return sets.length ? (
              <ul className="list panel">
                {sets.map((s) => (
                  <li key={s.id} className="row between">
                    <span><strong>{s.label}</strong> <span className="xs faint">{fmtDate(s.createdAt)}</span></span>
                    <span className="row tight"><Button size="sm" onClick={() => setRestoring(s)}>Ausrüstung wiederherstellen</Button><Button size="sm" variant="ghost" iconOnly icon={<Trash2 />} onClick={async () => { if (await ask({ title: 'Stand löschen?', text: <p>Das lässt sich nicht rückgängig machen.</p>, confirmLabel: 'Löschen' })) run(del.mutateAsync(s.id), 'Stand gelöscht.'); }}>Stand löschen</Button></span>
                  </li>
                ))}
              </ul>
            ) : <Empty title="Noch keine Stände gespeichert">Jede Änderung landet zusätzlich automatisch in der Historie.</Empty>;
          }}
        </Query>
        <Confirm open={!!restoring} title="Ausrüstung wiederherstellen?" confirmLabel="Wiederherstellen" busy={restore.isPending} onClose={() => setRestoring(null)} onConfirm={async () => { await run(restore.mutateAsync(restoring!.id), 'Ausrüstung wiederhergestellt.'); setRestoring(null); }}>
          {restoring && <p>Der Stand „{restoring.label}“ vom {fmtDate(restoring.createdAt)} ersetzt deine aktuelle Ausrüstung. Der jetzige Stand bleibt in der Historie erhalten.</p>}
        </Confirm>
      </div>
    </Panel>
  );
}

export function EquipmentPage() {
  const { characterId, boot } = useApp();
  const q = useAnalysis(characterId);
  const [open, setOpen] = useState<{ slot: string; label: string } | null>(null);
  return (
    <Page title="Equipment" sub="Alle Slots auf einen Blick. Ein Klick öffnet das Item mit Modifikatoren, Stufen und seiner Auswirkung auf den Charakter – dort tauschst oder bearbeitest du es.">
      <Query q={q}>
        {(a) => {
          const by = (slot: string) => a.state.items.find((i) => i.slot === slot);
          const label = (slot: string) => boot.slots.find((s) => s.id === slot)?.label ?? slot.replace(/^charm(\d+)$/, 'Charm $1').replace(/^jewel(\d+)$/, 'Jewel $1');
          const dyn = (prefix: string, max: number) => {
            const used = a.state.items.filter((i) => i.slot?.startsWith(prefix)).map((i) => Number(i.slot!.slice(prefix.length)));
            const n = Math.min(max, Math.max(0, ...used) + 1);
            return Array.from({ length: n }, (_, i) => `${prefix}${i + 1}`);
          };
          const card = (slot: string) => {
            const rec = a.optimizer.recommendations.find((r) => r.slot === slot && r.status === 'open');
            return <ItemCard key={slot} slotLabel={label(slot)} item={by(slot)} selected={open?.slot === slot} onClick={() => setOpen({ slot, label: label(slot) })} extra={rec && (rec.priority === 'critical' || rec.priority === 'high') ? <Badge tone={rec.priority === 'critical' ? 'down' : 'gold'}>Upgrade empfohlen</Badge> : null} />;
          };
          const runes = a.state.items.flatMap((i) => [...(i.runes ?? []).map((r) => ({ slot: i.slot!, text: r })), ...i.mods.filter((m) => m.kind === 'rune').map((m) => ({ slot: i.slot!, text: m.text }))]);
          const sockets = a.state.items.reduce((n, i) => n + (i.sockets ?? 0), 0);
          const groups: [string, string[]][] = [
            ['Weapon Set 1', ['weapon1', 'offhand1']], ['Weapon Set 2', ['weapon2', 'offhand2']],
            ['Rüstung', ['helmet', 'body', 'gloves', 'boots']], ['Schmuck', ['belt', 'amulet', 'ring1', 'ring2']],
            ['Flasks', ['lifeFlask', 'manaFlask']], [`Charms (bis zu ${a.gameVersion.rules.maxCharmSlots}, je nach Belt)`, dyn('charm', a.gameVersion.rules.maxCharmSlots)], ['Jewels', dyn('jewel', 12)],
          ];
          return (
            <>
              {!a.state.items.length && <Note>Noch keine Ausrüstung eingetragen. Klicke einen Slot an und füge das Item aus dem Spiel ein (Strg+C) – oder importiere alles auf einmal unter „Mein Charakter“.</Note>}
              {groups.map(([title, slots]) => <Panel key={title} title={title}><div className="slot-grid">{slots.map(card)}</div></Panel>)}
              <Panel title="Runes" tip="Runes stecken in den Rune Sockets deiner Items. Bearbeitet werden sie am jeweiligen Item.">
                {runes.length ? (
                  <ul className="bullets">{runes.map((r, i) => <li key={i}><span className="en" lang="en">{r.text}</span> <span className="xs faint">in {label(r.slot)}</span></li>)}</ul>
                ) : <Empty icon={<Search />} title="Keine Runes eingetragen">{sockets ? `${sockets} Rune Sockets sind auf deinen Items vorhanden.` : 'Auf deinen Items sind keine Rune Sockets hinterlegt.'}</Empty>}
              </Panel>
              <SavedSets />
              {open && <SlotDialog key={open.slot} a={a} slot={open.slot} label={open.label} onClose={() => setOpen(null)} />}
            </>
          );
        }}
      </Query>
    </Page>
  );
}
