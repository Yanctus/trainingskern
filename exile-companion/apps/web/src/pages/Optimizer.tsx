// Gear-Optimizer: offene Bedarfe, priorisierte Empfehlungen mit Begründung, erwarteter Wirkung, Nachteilen und Trade-Filter.
import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Check, ChevronDown, ChevronUp, RotateCcw, X } from 'lucide-react';
import { api, useAct, useAnalysis, type Rec } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Empty, Note, Page, Panel, Prov, Query, Segmented, fmt, useRun } from '../ui.tsx';
import { LinkBtn, RecCard, TradeFilterFor } from '../game.tsx';

function Recommendation({ rec, rank, open, onToggle }: { rec: Rec; rank: number; open: boolean; onToggle: () => void }) {
  const { characterId, openAssistant } = useApp();
  const run = useRun();
  const status = useAct((s: Rec['status']) => api(`/recommendations/${rec.id}`, { method: 'PATCH', body: { status: s } }));
  const profile = useAct(() => api('/trade/profiles', { body: { characterId, name: rec.title, filter: rec.tradeFilter } }), { refresh: 'none' });
  return (
    <div id={`rec-${rec.slot}`}>
      <RecCard rec={rec} rank={rank} compact={!open}
        actions={
          <>
            <Button size="sm" variant="primary" icon={open ? <ChevronUp /> : <ChevronDown />} aria-expanded={open} onClick={onToggle}>{open ? 'Weniger anzeigen' : 'Details & Trade-Filter'}</Button>
            <LinkBtn to={`/vergleich?slot=${rec.slot}`}>Gefundenes Item vergleichen</LinkBtn>
            <Button size="sm" busy={profile.isPending} onClick={() => run(profile.mutateAsync(), 'Als Suchprofil gespeichert (Trade-Suche).')}>Als Suchprofil speichern</Button>
            <Button size="sm" variant="ghost" onClick={() => openAssistant(`Erkläre mir die Empfehlung „${rec.title}“.`)}>Vom Assistenten erklären lassen</Button>
            <span className="grow" />
            {rec.status === 'open' ? (
              <>
                <Button size="sm" icon={<Check />} busy={status.isPending} onClick={() => run(status.mutateAsync('done'), 'Als erledigt markiert.')}>Erledigt</Button>
                <Button size="sm" variant="ghost" icon={<X />} busy={status.isPending} onClick={() => run(status.mutateAsync('dismissed'), 'Empfehlung verworfen.')}>Verwerfen</Button>
              </>
            ) : <Button size="sm" icon={<RotateCcw />} busy={status.isPending} onClick={() => run(status.mutateAsync('open'), 'Empfehlung wieder geöffnet.')}>Wieder öffnen</Button>}
          </>
        }>
        {open && <div><div className="item-section-title">Trade-Filter für diese Empfehlung</div><TradeFilterFor filter={rec.tradeFilter} /></div>}
      </RecCard>
    </div>
  );
}

export function OptimizerPage() {
  const { characterId } = useApp();
  const q = useAnalysis(characterId);
  const [params] = useSearchParams();
  const focus = params.get('slot');
  const [open, setOpen] = useState<string | null>(focus);
  const [show, setShow] = useState<'open' | 'done' | 'dismissed'>('open');
  const loaded = !!q.data;
  useEffect(() => { if (focus && loaded) { setOpen(focus); document.getElementById(`rec-${focus}`)?.scrollIntoView({ block: 'start', behavior: 'smooth' }); } }, [focus, loaded]);
  return (
    <Page title="Gear-Optimizer" sub="Bewertet jeden Slot danach, was deinem Charakter gerade fehlt – nicht nach möglichst hohen Stufen. Bei gleicher Priorität steht vorn, wobei du am wenigsten verlierst. Jede Empfehlung nennt Grund, erwartete Mindestverbesserung, Nachteile und was nicht berechnet werden kann.">
      <Query q={q} label="Ausrüstung wird bewertet …">
        {(a) => {
          const recs = a.optimizer.recommendations.filter((r) => r.status === show);
          const counts = { open: 0, done: 0, dismissed: 0 } as Record<string, number>;
          for (const r of a.optimizer.recommendations) counts[r.status] = (counts[r.status] ?? 0) + 1;
          return (
            <>
              <div className="grid side">
                <Panel title="Offene Bedarfe deines Charakters" tip="Daraus leitet der Gear-Optimizer die Gewichte ab: Was stärker fehlt, zählt mehr. Blocker (z. B. fehlender Spirit für einen Skill) haben Vorrang.">
                  {a.optimizer.needs.length ? (
                    <div className="table-wrap"><table className="table">
                      <thead><tr><th>Bedarf</th><th className="r">Lücke</th><th className="r">Gewicht</th><th>Warum</th></tr></thead>
                      <tbody>{a.optimizer.needs.map((n) => (
                        <tr key={n.key}>
                          <td className="en nowrap">{n.label} {n.blocker && <Badge tone="down">Blocker</Badge>}</td>
                          <td className="r num nowrap">{fmt(Math.round(n.gap * 10) / 10)}{n.unit} <Prov p={n.provenance} short /></td>
                          <td className="r num nowrap">{fmt(n.pointsPerUnit)} Pkt. je Einheit</td>
                          <td className="small muted">{n.reason}</td>
                        </tr>
                      ))}</tbody>
                    </table></div>
                  ) : <Empty title="Kein offener Bedarf">Resistenzen, Attribute und Spirit sind gedeckt{a.target ? '' : ' – hinterlege einen Ziel-Build, damit auch dessen Vorgaben einfließen'}.</Empty>}
                </Panel>
                <Panel title="So wird bewertet">
                  <ul className="bullets">{a.optimizer.scoring.map((s, i) => <li key={i} className="small">{s}</li>)}</ul>
                </Panel>
              </div>
              {a.optimizer.notes.map((n, i) => <Note key={i}>{n}</Note>)}
              <div className="row between">
                <h2 className="panel-title">Empfehlungen nach Priorität</h2>
                <Segmented label="Status" value={show} onChange={setShow} options={[{ value: 'open', label: `Offen (${counts.open})` }, { value: 'done', label: `Erledigt (${counts.done})` }, { value: 'dismissed', label: `Verworfen (${counts.dismissed})` }]} />
              </div>
              {recs.length ? <div className="stack">{recs.map((r, i) => <Recommendation key={r.id} rec={r} rank={i + 1} open={open === r.slot} onToggle={() => setOpen(open === r.slot ? null : r.slot)} />)}</div>
                : <Panel><Empty title={show === 'open' ? 'Keine offenen Empfehlungen' : 'Nichts in dieser Liste'}>{show === 'open' ? (a.state.items.length ? 'Kein Slot erreicht aktuell die Mindestschwelle für eine Empfehlung.' : 'Trage zuerst deine Ausrüstung ein.') : 'Markiere Empfehlungen als erledigt oder verworfen, um sie hier wiederzufinden.'}</Empty></Panel>}
              {a.optimizer.skipped.length > 0 && show === 'open' && (
                <Panel title="Slots ohne Empfehlung">
                  <ul className="bullets">{a.optimizer.skipped.map((s) => <li key={s.slot} className="small"><strong>{s.slotLabel}:</strong> <span className="muted">{s.reason}</span></li>)}</ul>
                </Panel>
              )}
            </>
          );
        }}
      </Query>
    </Page>
  );
}
