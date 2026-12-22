// Historie: jeder gespeicherte Stand mit erkannten Änderungen, Wiederherstellen und Kaufhistorie.
import { useState } from 'react';
import { RotateCcw, Trash2 } from 'lucide-react';
import { api, useAct, useCharQuery, type Snapshot } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Confirm, Empty, Page, Panel, Query, Segmented, fmtDate, price, useAsk, useRun } from '../ui.tsx';
import { LinkBtn } from '../game.tsx';
import { DiffView } from './Import.tsx';

interface Purchase { id: string; createdAt: string; slot: string | null; itemName: string; price: { amount: number; currency: string } | null; simulated: boolean; applied: boolean; note: string | null }
const KIND: Record<string, string> = { import: 'Import', update: 'Aktualisierung', manual: 'Manuelle Änderung', equipment: 'Ausrüstung geändert', 'equipment-set': 'Gespeicherter Ausrüstungsstand', purchase: 'Kauf', restore: 'Wiederherstellung', assistant: 'Über den Assistenten bestätigt', demo: 'Demo-Daten', skills: 'Skills geändert', initial: 'Ausgangsstand' };

export function HistoryPage() {
  const { characterId, boot } = useApp();
  const q = useCharQuery(characterId, 'history', () => api<{ snapshots: Snapshot[]; purchases: Purchase[] }>(`/characters/${characterId}/history`));
  const [filter, setFilter] = useState<'all' | 'changes' | 'sets'>('all');
  const [restore, setRestore] = useState<{ snap: Snapshot; mode: 'all' | 'equipment' } | null>(null);
  const [apply, setApply] = useState<Purchase | null>(null);
  const run = useRun();
  const ask = useAsk();
  const doRestore = useAct(() => api(`/snapshots/${restore!.snap.id}/restore`, { body: { mode: restore!.mode } }), { onDone: () => setRestore(null) });
  const delSnap = useAct((id: string) => api(`/snapshots/${id}`, { method: 'DELETE' }));
  const doApply = useAct(() => api(`/purchases/${apply!.id}/apply`, { body: {} }), { onDone: () => setApply(null) });
  const delPurchase = useAct((id: string) => api(`/purchases/${id}`, { method: 'DELETE' }));
  const slotLabel = (s: string | null) => boot.slots.find((x) => x.id === s)?.label ?? s ?? '–';
  return (
    <Page title="Historie" sub="Jede Änderung an deinem Charakter wird als Stand gespeichert. Du siehst, was sich geändert hat, und kannst einen früheren Stand wiederherstellen.">
      <Query q={q}>
        {(d) => {
          const snaps = d.snapshots.filter((s) => filter === 'all' || (filter === 'sets' ? s.kind === 'equipment-set' : s.kind !== 'equipment-set'));
          return (
            <>
              <Panel title="Stände" actions={<Segmented label="Anzeige" value={filter} onChange={setFilter} options={[{ value: 'all', label: 'Alle' }, { value: 'changes', label: 'Änderungen' }, { value: 'sets', label: 'Gespeicherte Ausrüstungsstände' }]} />}>
                {snaps.length ? (
                  <ol className="timeline">{snaps.map((s, i) => (
                    <li key={s.id} className="timeline-item">
                      <div className="row between">
                        <div className="row tight"><Badge tone={s.kind === 'equipment-set' ? 'ice' : s.kind === 'purchase' ? 'gold' : undefined}>{KIND[s.kind] ?? s.kind}</Badge><strong>{s.label}</strong>{i === 0 && filter !== 'sets' && <Badge tone="up">aktueller Stand</Badge>}</div>
                        <span className="xs faint">{fmtDate(s.createdAt)} · {s.source}</span>
                      </div>
                      {s.summary.length > 0 && <ul className="bullets">{s.summary.map((x, j) => <li key={j} className="small muted">{x}</li>)}</ul>}
                      {s.diff && <details><summary className="small">Erkannte Änderungen anzeigen</summary><DiffView diff={s.diff} /></details>}
                      <div className="row tight">
                        <Button size="sm" icon={<RotateCcw />} onClick={() => setRestore({ snap: s, mode: 'equipment' })}>Ausrüstung wiederherstellen</Button>
                        <Button size="sm" onClick={() => setRestore({ snap: s, mode: 'all' })}>Ganzen Stand wiederherstellen</Button>
                        <Button size="sm" variant="ghost" iconOnly icon={<Trash2 />} onClick={async () => { if (await ask({ title: 'Stand löschen?', text: <p>Das lässt sich nicht rückgängig machen.</p>, confirmLabel: 'Löschen' })) run(delSnap.mutateAsync(s.id), 'Stand gelöscht.'); }}>Stand löschen</Button>
                      </div>
                    </li>
                  ))}</ol>
                ) : <Empty title="Keine Stände in dieser Ansicht">Stände entstehen bei jedem Import, jeder Aktualisierung und jeder Änderung an der Ausrüstung. Eigene Ausrüstungsstände speicherst du unter „Equipment“.</Empty>}
              </Panel>
              <Panel title="Kaufhistorie" actions={<LinkBtn to="/vergleich">Zum Item-Vergleich</LinkBtn>}>
                {d.purchases.length ? (
                  <div className="table-wrap"><table className="table">
                    <thead><tr><th>Datum</th><th>Item</th><th>Slot</th><th className="r">Preis</th><th>Status</th><th><span className="sr-only">Aktionen</span></th></tr></thead>
                    <tbody>{d.purchases.map((p) => (
                      <tr key={p.id}>
                        <td className="small">{fmtDate(p.createdAt)}</td><td className="en" lang="en">{p.itemName}{p.note && <div className="xs muted">{p.note}</div>}</td><td className="small">{slotLabel(p.slot)}</td>
                        <td className="r num">{price(p.price)}</td>
                        <td><Badge tone={p.applied ? 'up' : 'warn'}>{p.applied ? 'gekauft und angelegt' : 'nur simuliert'}</Badge></td>
                        <td className="r"><span className="row tight right">{!p.applied && <Button size="sm" onClick={() => setApply(p)}>Als gekauft anlegen</Button>}<Button size="sm" variant="ghost" iconOnly icon={<Trash2 />} onClick={async () => { if (await ask({ title: 'Eintrag löschen?', text: <p>Das lässt sich nicht rückgängig machen.</p>, confirmLabel: 'Löschen' })) run(delPurchase.mutateAsync(p.id), 'Eintrag gelöscht.'); }}>Eintrag löschen</Button></span></td>
                      </tr>
                    ))}</tbody>
                  </table></div>
                ) : <Empty title="Noch keine Käufe">Simulierte und eingetragene Käufe aus dem Item-Vergleich erscheinen hier – mit dem Preis, den du angegeben hast.</Empty>}
              </Panel>
            </>
          );
        }}
      </Query>
      <Confirm open={!!restore} title={restore?.mode === 'equipment' ? 'Ausrüstung wiederherstellen?' : 'Ganzen Stand wiederherstellen?'} confirmLabel="Wiederherstellen" busy={doRestore.isPending} onClose={() => setRestore(null)} onConfirm={() => run(doRestore.mutateAsync(), 'Stand wiederhergestellt.')}>
        {restore && <p>Der Stand „{restore.snap.label}“ vom {fmtDate(restore.snap.createdAt)} ersetzt {restore.mode === 'equipment' ? 'deine aktuelle Ausrüstung' : 'Ausrüstung, Werte und Skills'}. Der jetzige Stand bleibt in der Historie erhalten.</p>}
      </Confirm>
      <Confirm open={!!apply} title="Als gekauft anlegen?" confirmLabel="Anlegen" busy={doApply.isPending} onClose={() => setApply(null)} onConfirm={() => run(doApply.mutateAsync(), 'Item angelegt.')}>
        {apply && <p>„{apply.itemName}“ ersetzt das Item im Slot {slotLabel(apply.slot)}. Die App kauft nichts – sie übernimmt nur, was du im Spiel gekauft hast.</p>}
      </Confirm>
    </Page>
  );
}
