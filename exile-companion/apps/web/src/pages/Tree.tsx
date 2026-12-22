// Passive Tree: dein Baum, die Punkte des Ziel-Builds und die nächsten Punkte in einer vergebbaren Reihenfolge.
// Die Reihenfolge wird aus den Verbindungen im Baum berechnet (core/tree.ts) – sie stammt nicht aus dem Guide.
import { useMemo, useState } from 'react';
import { Crosshair } from 'lucide-react';
import type * as C from '@exile/core';
import { NODE_KIND_LABEL, groupSteps, indexTree, passivePlan, stagesOf } from '@exile/core/tree';
import { useAnalysis, useTree, type Analysis } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Empty, Meter, Note, Page, Panel, Query, Tabs } from '../ui.tsx';
import { LinkBtn } from '../game.tsx';
import { TreeMap, type TreeMarks } from '../tree.tsx';

const points = (n: number) => `${n} ${n === 1 ? 'Punkt' : 'Punkte'}`;
const SHOWN = 6;

function TreeView({ a, tree }: { a: Analysis; tree: C.TreeData }) {
  const ix = useMemo(() => indexTree(tree), [tree]);
  const stages = useMemo(() => stagesOf(a.target?.build.tree), [a.target]);
  const own = useMemo(() => a.state.tree?.nodes ?? [], [a.state.tree]);
  const [picked, setPicked] = useState<number | null>(null);
  const [all, setAll] = useState(false);
  const [focus, setFocus] = useState<{ id: number; n: number } | null>(null);
  const firstOpen = a.passives?.stageIndex ?? -1;
  const stage = picked != null && stages[picked] ? picked : firstOpen >= 0 ? firstOpen : Math.max(0, stages.length - 1);
  const plan = useMemo(() => (stages.length ? passivePlan(ix, own, stages, { className: a.state.className, ascendancy: a.state.ascendancy, stage }) : null), [ix, own, stages, stage, a.state.className, a.state.ascendancy]);
  const groups = useMemo(() => (plan ? groupSteps(plan.next) : []), [plan]);
  const marks = useMemo<TreeMarks>(() => ({ allocated: new Set(own), target: new Set(stages[stage]?.nodes ?? []), next: new Set(groups[0]?.steps.map((s) => s.id) ?? []), extra: new Set(plan?.extra ?? []) }), [own, stages, stage, groups, plan]);
  const extra = (plan?.extra ?? []).map((id) => ix.byId.get(id)).filter((n): n is C.TreeNode => !!n);
  const show = (id: number) => setFocus({ id, n: Date.now() });
  const current = plan?.stages[stage];
  const mapLabel = plan && current ? `Karte des Passive Tree: ${current.allocated} von ${current.total} Punkten der Etappe „${current.title}“ vergeben.` : `Karte des Passive Tree: ${points(own.length)} vergeben.`;

  return (
    <>
      {stages.length > 1 && <Tabs label="Etappe des Ziel-Builds" value={String(stage)} onChange={(v) => { setPicked(Number(v)); setAll(false); }} tabs={stages.map((s, i) => ({ id: String(i), label: s.title }))} />}
      {plan && current ? (
        <div className="grid side">
          <Panel title="Nächste Punkte" tip="Immer der nächstgelegene größere Knoten (Notable, Keystone, Jewel Socket) samt dem Weg dorthin. Berechnet aus den Verbindungen im Baum – nicht aus dem Guide abgelesen und keine Bewertung der Stärke." flush>
            {groups.length ? (
              <ol className="list">
                {(all ? groups : groups.slice(0, SHOWN)).map((g, i) => {
                  const last = g.steps.at(-1)!;
                  return (
                    <li key={last.id} className="row top nowrap">
                      <span className="step-mark" aria-hidden>{i + 1}</span>
                      <div className="grow">
                        {g.goal ? (
                          <>
                            <div className="small"><strong className="en" lang="en">{g.goal.name}</strong> <span className="muted">{points(g.steps.length)}</span></div>
                            {last.stats.length > 0 && <div className="xs muted en" lang="en">{last.stats.join(' · ')}</div>}
                            {g.steps.length > 1 && <div className="xs faint">Weg dorthin: <span className="en" lang="en">{g.steps.slice(0, -1).map((s) => s.name).join(' → ')}</span></div>}
                          </>
                        ) : (
                          <>
                            <div className="small"><strong>{g.connected ? 'Einzelne Punkte' : 'Nicht verbunden'}</strong> <span className="muted">{points(g.steps.length)}</span></div>
                            <div className="xs muted en" lang="en">{g.steps.map((s) => s.name).join(' · ')}</div>
                            {!g.connected && <div className="xs faint">Von deinen vergebenen Punkten aus nicht über Punkte des Ziel-Builds erreichbar.</div>}
                          </>
                        )}
                      </div>
                      {g.goal && <Badge tone={i === 0 ? 'ice' : undefined}><span className="en" lang="en">{NODE_KIND_LABEL[g.goal.kind]}</span></Badge>}
                      <Button size="sm" variant="ghost" iconOnly icon={<Crosshair />} onClick={() => show(last.id)}>{g.goal?.name ?? last.name} auf der Karte zeigen</Button>
                    </li>
                  );
                })}
                {groups.length > SHOWN && <li className="row tight"><span className="xs faint grow">{all ? `Alle ${groups.length} Schritte.` : `… und ${groups.length - SHOWN} weitere Schritte.`}</span><Button size="sm" variant="ghost" onClick={() => setAll(!all)}>{all ? 'Weniger zeigen' : 'Alle zeigen'}</Button></li>}
              </ol>
            ) : <Empty title="Etappe geschafft">Alle Punkte der Etappe „{current.title}“ sind vergeben.</Empty>}
          </Panel>
          <Panel title="Stand" tip="Gezählt werden vergebene Punkte je Etappe des Ziel-Builds. Start-Knoten der Klasse und der Ascendancy zählen nicht mit.">
            <div className="stack">
              {plan.stages.map((s, i) => <Meter key={i} label={s.title} value={s.allocated} target={s.total} tone={s.missing ? 'gold' : undefined} foot={s.missing ? `${points(s.missing)} offen` : 'Alle Punkte vergeben.'} />)}
              <div className="row tight">
                <Badge tone="gold">{points(plan.allocated)} vergeben</Badge>
                {plan.extra.length > 0 && <Badge tone="warn">{plan.extra.length} nicht im Ziel-Build</Badge>}
                {plan.unknown > 0 && <Badge>{plan.unknown} unbekannt</Badge>}
              </div>
              {plan.notes.map((n, i) => <Note key={i} tone="warn">{n}</Note>)}
              {stages.length === 1 && <p className="xs faint">Dieser Ziel-Build enthält einen einzigen Baum. Etappen (z. B. je Levelbereich) kommen nur mit, wenn der Path-of-Building-Export mehrere Bäume enthält.</p>}
            </div>
          </Panel>
        </div>
      ) : (
        <Panel title="Nächste Punkte">
          <Empty title={a.target ? 'Ziel-Build ohne Passive Tree' : 'Noch kein Ziel-Build'} action={<LinkBtn to="/ziel-build" primary>Zum Ziel-Build</LinkBtn>}>
            {a.target ? 'Dein Ziel-Build enthält keinen Passive Tree.' : 'Hinterlege einen Ziel-Build, damit die nächsten Punkte berechnet werden.'} Der Baum kommt mit einem Path-of-Building-Code oder Build-Link.{own.length ? '' : ' Auch deine vergebenen Punkte kommen so in die App – über „Charakter verbinden“.'}
          </Empty>
        </Panel>
      )}
      <Panel title="Baum" tip={`Alle Knoten des Hauptbaums${a.state.ascendancy ? ` und der Ascendancy ${a.state.ascendancy}` : ''} aus den Spieldaten (Baum-Version ${tree.version.replace('_', '.')}). Vereinfachte Darstellung: Verbindungen sind gerade Linien.${a.state.ascendancy ? ' Die Ascendancy liegt am äußeren Rand – zum Ansehen herauszoomen.' : ''}`} flush>
        <TreeMap tree={tree} marks={marks} className={a.state.className} ascendancy={a.state.ascendancy} focus={focus} label={mapLabel} />
      </Panel>
      {extra.length > 0 && (
        <Panel title="Nicht im Ziel-Build" tip="Punkte, die du vergeben hast, die im letzten Baum des Ziel-Builds aber nicht vorkommen." flush>
          <ul className="list">
            {extra.map((n) => (
              <li key={n.id} className="row top nowrap">
                <Badge tone="warn"><span className="en" lang="en">{NODE_KIND_LABEL[n.kind]}</span></Badge>
                <div className="grow"><div className="small"><strong className="en" lang="en">{n.name}</strong></div>{n.stats.length > 0 && <div className="xs muted en" lang="en">{n.stats.join(' · ')}</div>}</div>
                <Button size="sm" variant="ghost" iconOnly icon={<Crosshair />} onClick={() => show(n.id)}>{n.name} auf der Karte zeigen</Button>
              </li>
            ))}
          </ul>
        </Panel>
      )}
    </>
  );
}

export function TreePage() {
  const { characterId, openAssistant } = useApp();
  const q = useAnalysis(characterId);
  const tree = useTree();
  return (
    <Page title="Passive Tree" sub="Zeigt deinen Baum, die Punkte deines Ziel-Builds und was du als Nächstes vergeben kannst – Schritt für Schritt bis zum nächsten größeren Knoten." actions={<Button onClick={() => openAssistant('Welche Punkte im Passive Tree soll ich als Nächstes vergeben?')}>Nächste Punkte erklären lassen</Button>}>
      <Query q={q}>
        {(a) => <Query q={tree} label="Passive Tree wird geladen …">{(t) => <TreeView a={a} tree={t} />}</Query>}
      </Query>
    </Page>
  );
}
