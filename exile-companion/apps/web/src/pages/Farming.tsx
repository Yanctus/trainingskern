// Farming-Assistent: zehn Strategien mit Setup, Risiken und Trade-Filtern; eigene Setups als Vorlagen speichern.
import { useState } from 'react';
import { Save, Trash2 } from 'lucide-react';
import type * as C from '@exile/core';
import { api, useAct, useCharQuery, useDebounced, type TradeView } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Empty, Note, Page, Panel, Query, Tabs, TextArea, TextField, fmt, fmtDate, useAsk, useRun } from '../ui.tsx';
import { TradeFilterView } from '../game.tsx';
import { AssessmentForm, VerifyBadge } from './Leveling.tsx';

type Strategy = C.FarmingStrategy & { links: { waystone: TradeView; tablets: TradeView[] } };
interface Template { id: string; name: string; type: string; notes: string | null; data: Strategy; updatedAt: string }
interface Farming { strategies: Strategy[]; assessment: C.SelfAssessment; templates: Template[] }

function StrategyView({ s, saved }: { s: Strategy; saved?: Template }) {
  const [name, setName] = useState(saved?.name ?? '');
  const [notes, setNotes] = useState(saved?.notes ?? '');
  const run = useRun();
  const save = useAct(() => api('/farming/templates', { body: { id: saved?.id, name: name.trim(), type: s.type, notes: notes.trim() || null, data: s } }));
  return (
    <div className="stack loose">
      {saved && <Note>Gespeicherte Vorlage vom {fmtDate(saved.updatedAt)} – sie zeigt den Stand von damals. Die aktuelle Fassung der Strategie findest du im Reiter „{s.name}“.</Note>}
      <div className="grid side">
        <Panel title={s.name} accent>
          <div className="stack">
            <p>{s.goal}</p>
            <div className="row tight">
              <Badge tone={s.meetsLevel ? 'up' : 'warn'}>Empfohlen ab Level {s.recommendedLevel}{s.meetsLevel ? '' : ' – noch nicht erreicht'}</Badge>
              <Badge>Schwierigkeit: {s.difficulty}</Badge>
              <Badge tone="ice"><span className="en" lang="en">Waystone Tier {s.waystone.tierMin}–{s.waystone.tierMax} · Area Level {s.waystone.areaLevel}</span></Badge>
              <Badge>XP-Multiplikator jetzt: {fmt(Math.round(s.xpNow * 100))} %</Badge>
            </div>
            <p className="small muted">{s.levelReason} {s.difficultyWhy}</p>
            <p className="small muted">{s.waystone.note}</p>
            <p className="xs faint">Grundlage: {s.basis}</p>
          </div>
        </Panel>
        <Panel title="Geschätztes Investment">
          <div className="stack tight">
            <ul className="bullets">{s.investment.items.map((x, i) => <li key={i} className="small">{x}</li>)}</ul>
            <Note>{s.investment.cost}</Note>
          </div>
        </Panel>
      </div>
      <div className="grid split">
        <Panel title="Risiken">
          <div className="stack tight">
            <ul className="bullets down">{s.risks.map((r, i) => <li key={i} className="small">{r}</li>)}</ul>
            {s.warnings.length > 0 && <><div className="item-section-title">Für deinen Build riskante Waystone-Modifikatoren</div><ul className="bullets">{s.warnings.map((w, i) => <li key={i} className="small"><span className="en" lang="en">{w.mod}</span> <span className="muted">– {w.why}</span></li>)}</ul></>}
          </div>
        </Panel>
        <Panel title="Atlas-Empfehlungen">
          <ul className="stack tight">{s.atlas.map((x) => <li key={x.name}><div className="row tight"><strong className="small en">{x.name}</strong><VerifyBadge status={x.status} /></div><div className="xs muted">{x.why}</div></li>)}</ul>
        </Panel>
      </div>
      <Panel title="Waystones"><TradeFilterView view={s.links.waystone} /></Panel>
      <Panel title={`Tablets (${s.tabletSlots} Slot${s.tabletSlots === 1 ? '' : 's'})`}>
        <div className="stack loose">
          {s.tablets.map((t, i) => (
            <div key={t.slot} className="stack tight">
              <div className="row tight"><Badge tone="ice">Slot {t.slot}</Badge><strong className="en" lang="en">{t.name}</strong>{t.unlocked === false && <Badge tone="warn">laut deiner Angabe noch nicht freigeschaltet</Badge>}</div>
              {s.links.tablets[i] && <TradeFilterView view={s.links.tablets[i]!} />}
            </div>
          ))}
        </div>
      </Panel>
      <Panel title={saved ? 'Vorlage bearbeiten' : 'Als eigene Vorlage speichern'}>
        <form className="stack" onSubmit={(e) => { e.preventDefault(); if (name.trim()) run(save.mutateAsync(), 'Vorlage gespeichert.'); }}>
          <TextField label="Name der Vorlage" value={name} onChange={setName} placeholder={`z. B. ${s.name} mit meinem Atlas`} />
          <TextArea label="Eigene Notizen (Atlas, Ablauf, Erfahrungen)" rows={3} value={notes} onChange={setNotes} />
          <div className="form-actions"><Button type="submit" icon={<Save />} busy={save.isPending} disabled={!name.trim()}>Vorlage speichern</Button></div>
        </form>
      </Panel>
    </div>
  );
}

export function FarmingPage() {
  const { characterId, character } = useApp();
  const [assessment, setAssessment] = useState<C.SelfAssessment>(character.assessment);
  const [tab, setTab] = useState('xp');
  const sent = useDebounced(assessment);
  const q = useCharQuery(characterId, 'farming', () => api<Farming>(`/characters/${characterId}/farming`, { body: { assessment: sent } }), [JSON.stringify(sent)], { saves: true });
  const run = useRun();
  const ask = useAsk();
  const del = useAct((id: string) => api(`/farming/templates/${id}`, { method: 'DELETE' }), { onDone: () => setTab('xp') });
  return (
    <Page title="Farming" sub="Strategien für Erfahrung, Währung und die Liga-Mechaniken – jeweils mit Setup, Risiken für deinen Build und vorbereiteten Trade-Filtern. Erträge pro Stunde nennt die App nicht: Dafür gibt es keine belastbare Datengrundlage.">
      <Panel title="Deine Einschätzung"><AssessmentForm value={assessment} onChange={setAssessment} /></Panel>
      <Query q={q} label="Strategien werden zusammengestellt …">
        {(d) => {
          const tpl = d.templates.find((t) => `tpl:${t.id}` === tab);
          const s = d.strategies.find((x) => x.type === tab) ?? d.strategies[0]!;
          return (
            <>
              <div>
                <Tabs label="Strategie" value={tpl ? tab : s.type} onChange={setTab} tabs={[...d.strategies.map((x) => ({ id: x.type as string, label: x.name })), ...d.templates.map((t) => ({ id: `tpl:${t.id}`, label: `★ ${t.name}` }))]} />
                {tpl ? <StrategyView key={tab} s={tpl.data} saved={tpl} /> : <StrategyView key={s.type} s={s} />}
              </div>
              <Panel title="Gespeicherte Vorlagen">
                {d.templates.length ? (
                  <ul className="list">{d.templates.map((t) => (
                    <li key={t.id} className="row between">
                      <span><strong>{t.name}</strong> <span className="xs faint">{d.strategies.find((x) => x.type === t.type)?.name ?? t.type} · {fmtDate(t.updatedAt)}</span>{t.notes && <div className="xs muted">{t.notes}</div>}</span>
                      <span className="row tight"><Button size="sm" onClick={() => { setTab(`tpl:${t.id}`); window.scrollTo({ top: 0, behavior: 'smooth' }); }}>Öffnen</Button><Button size="sm" variant="ghost" iconOnly icon={<Trash2 />} onClick={async () => { if (await ask({ title: 'Vorlage löschen?', text: <p>Das lässt sich nicht rückgängig machen.</p>, confirmLabel: 'Löschen' })) run(del.mutateAsync(t.id), 'Vorlage gelöscht.'); }}>Vorlage löschen</Button></span>
                    </li>
                  ))}</ul>
                ) : <Empty title="Noch keine Vorlagen">Speichere ein Setup unter einer Strategie, um es hier wiederzufinden.</Empty>}
              </Panel>
            </>
          );
        }}
      </Query>
    </Page>
  );
}
