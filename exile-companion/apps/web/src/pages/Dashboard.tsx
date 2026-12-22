// Dashboard: Charakter auf einen Blick, Lücken bei Resistenzen/Attributen/Spirit, Top-3-Upgrades, Fortschritt, To-dos.
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Check, MessageSquare, RefreshCw } from 'lucide-react';
import { useAnalysis, type Analysis, type ProgressCat } from '../api.ts';
import { useApp } from '../App.tsx';
import { Constellation } from '../sky.tsx';
import { PRIORITY_LABEL, Badge, Button, Empty, Meter, Note, Orb, Page, Panel, Prov, Query, Stat, Tip, ago, currency, fmt, fmtDate } from '../ui.tsx';
import { LinkBtn, RecCard } from '../game.tsx';

const GUIDE_KEY = 'exile-companion:guide-hidden';
export const RES_TONE: Record<string, string> = { fireRes: 'fire', coldRes: 'cold', lightningRes: 'lightning', chaosRes: 'chaos' };

export function ProgressList({ progress }: { progress: ProgressCat[] }) {
  return (
    <div>
      {progress.map((p) => (
        <div className="progress-row" key={p.id}>
          <span>{p.label}</span>
          <Tip text={<>{p.criteria.map((c, i) => <span key={i}>{c.met === true ? '✓' : c.met === false ? '✗' : '?'} {c.label}: {c.detail}<br /></span>)}{!p.total && !p.unknown ? 'Keine prüfbaren Kriterien hinterlegt.' : null}</>}>
            <span className="pips" role="img" aria-label={p.total ? `${p.met} von ${p.total} Kriterien erfüllt` : 'Keine prüfbaren Kriterien'}>
              {p.criteria.map((c, i) => <span key={i} className={`pip ${c.met === true ? 'met' : c.met === false ? 'open' : 'unknown'}`} />)}
              {!p.criteria.length && <span className="xs faint">keine Kriterien</span>}
            </span>
          </Tip>
          <span className="num small nowrap">{p.total ? `${p.met} / ${p.total} erfüllt` : '–'}{p.unknown ? <span className="faint"> · {p.unknown} nicht prüfbar</span> : null}</span>
        </div>
      ))}
    </div>
  );
}

export function ResistancePanel({ a }: { a: Analysis }) {
  return (
    <Panel title="Resistenzen" tip={`Cap ${a.gameVersion.rules.maxResistance} %. Schraffiert: fehlende Prozentpunkte bis zum Cap.`}>
      <div className="stack">
        {a.derived.resistances.map((r) => (
          <Meter key={r.key} label={r.label} value={r.total} target={r.cap} max={Math.max(r.cap, r.total ?? 0)} unit=" %" tone={RES_TONE[r.key]}
            foot={r.total == null ? 'Wert unbekannt – im Charakterbogen eintragen.' : r.missing > 0 ? <span className="down">Es fehlen {fmt(r.missing)} Prozentpunkte bis zum Cap.</span> : r.overcap > 0 ? `${fmt(r.overcap)} Prozentpunkte über dem Cap (Reserve für Tausch).` : 'Genau am Cap.'} />
        ))}
      </div>
    </Panel>
  );
}

export function RequirementPanel({ a }: { a: Analysis }) {
  const sp = a.derived.spirit;
  return (
    <Panel title="Attribute & Spirit" tip="Verglichen wird mit den höchsten Anforderungen deiner Items, Skills und Support Gems.">
      <div className="stack">
        {a.derived.attributes.map((x) => (
          <Meter key={x.key} label={x.label} value={x.current} target={x.required} tone={x.missing > 0 ? 'gold' : undefined}
            foot={x.required === 0 ? 'Keine Anforderung.' : x.missing > 0 ? <span className="down">Es fehlen {fmt(x.missing)} für <span className="en" lang="en">{x.driver}</span>.</span> : <>Erfüllt{x.driver ? <> – höchste Anforderung: <span className="en" lang="en">{x.driver}</span></> : null}.</>} />
        ))}
        <Meter label="Spirit" value={sp.available} target={sp.reserved} tone={sp.missing > 0 ? 'spirit' : undefined} right={sp.available == null ? 'unbekannt' : `${fmt(sp.available)} verfügbar / ${fmt(sp.reserved)} benötigt`}
          foot={sp.missing > 0 ? <span className="down">Es fehlen {fmt(sp.missing)} Spirit: <span className="en" lang="en">{sp.skills.map((s) => `${s.name} ${s.cost}`).join(' + ')}</span>.</span> : sp.reserved ? <>Reicht – <span className="en" lang="en">{sp.skills.map((s) => `${s.name} ${s.cost}`).join(' + ')}</span>.</> : 'Keine persistenten Skills eingetragen.'} />
      </div>
    </Panel>
  );
}

/** Auftakt des Dashboards: wer du bist, die Ausrüstung als Sternbild und der nächste Schritt. */
function CharacterPlate({ a }: { a: Analysis }) {
  const { openAssistant, boot } = useApp();
  const sum = (pick: (p: ProgressCat) => number) => a.progress.reduce((n, p) => n + pick(p), 0);
  const next = a.todos[0];
  // Wegweiser: vom Verbinden des Charakters bis zum nächsten Upgrade – jede Zahl stammt aus der Auswertung.
  const openPoints = a.passives && a.passives.stageIndex >= 0 ? a.passives.stages[a.passives.stageIndex]!.missing : 0;
  const openSkills = a.skillIssues.filter((i) => i.severity !== 'info').length;
  const openRecs = a.optimizer.recommendations.filter((r) => r.status === 'open').length;
  const steps = [
    { label: 'Ausrüstung eintragen', to: '/equipment', done: a.state.items.length > 0 },
    { label: 'Ziel-Build hinterlegen', to: '/ziel-build', done: !!a.target },
    { label: a.passives ? (openPoints ? `Passive Tree: ${openPoints} ${openPoints === 1 ? 'Punkt' : 'Punkte'} offen` : 'Passive Tree vollständig') : 'Passive Tree ansehen', to: '/passive-tree', done: !!a.passives && !openPoints },
    { label: !a.state.skills.length ? 'Skills eintragen' : openSkills ? `Skills: ${openSkills} ${openSkills === 1 ? 'Auffälligkeit' : 'Auffälligkeiten'}` : 'Skills ohne Auffälligkeiten', to: '/skills', done: a.state.skills.length > 0 && !openSkills },
    { label: !a.state.items.length ? 'Upgrades prüfen' : openRecs ? `Ausrüstung: ${openRecs} ${openRecs === 1 ? 'Upgrade' : 'Upgrades'} offen` : 'Ausrüstung ohne offene Upgrades', to: '/optimizer', done: a.state.items.length > 0 && !openRecs },
    { label: 'Budget eintragen', to: '/budget', done: a.budget.total.total > 0 || a.budget.total.unconverted.length > 0 },
  ];
  const [guideHidden, setGuideHidden] = useState(() => { try { return localStorage.getItem(GUIDE_KEY) === '1'; } catch { return false; } });
  const toggleGuide = (hidden: boolean) => { setGuideHidden(hidden); try { if (hidden) localStorage.setItem(GUIDE_KEY, '1'); else localStorage.removeItem(GUIDE_KEY); } catch { /* ohne Speicher gilt die Wahl nur für diesen Besuch */ } };
  return (
    <>
      <section className="plate" aria-label="Charakter und nächster Schritt">
        <span className="numeral" aria-hidden>{a.state.level}</span>
        <div className="plate-main">
          <div className="plate-id">
            <div className="eyebrow"><span className="en" lang="en">{a.league}</span> · {a.target ? <span className="en" lang="en">{a.target.build.name}</span> : 'kein Ziel-Build hinterlegt'}</div>
            <div className="char-line">
              <h2 className="char-name">{a.state.name}</h2>
              <span className="char-class">Level {a.state.level} {a.state.ascendancy || a.state.className ? <span className="en" lang="en">{a.state.ascendancy || a.state.className}{a.state.ascendancy && a.state.className ? ` (${a.state.className})` : ''}</span> : 'Klasse nicht eingetragen'}</span>
            </div>
            <div className="facts">
              <Tip text={<>Gezählt werden die prüfbaren Kriterien deines Builds (Resistenzen, Anforderungen, Spirit, Ziel-Build je Slot) – der goldene Bogen um das Sternbild zeigt dieselbe Zahl.{sum((p) => p.unknown) ? <> {sum((p) => p.unknown)} weitere lassen sich mit den vorhandenen Daten nicht prüfen.</> : null} Details unter „Build-Fortschritt“.</>}>
                <div className="fact"><span className="item-section-title">Kriterien erfüllt</span><span className="fact-value">{sum((p) => p.met)}<small> / {sum((p) => p.total)}</small></span></div>
              </Tip>
              <div className="fact"><span className="item-section-title">Ziel-Level</span><span className="fact-value">{a.meta.targetLevel ?? a.target?.build.targetLevel ?? <small>nicht gesetzt</small>}</span></div>
              <Tip text={a.budget.total.unconverted.length ? `Ohne Kurs nicht umgerechnet: ${a.budget.total.unconverted.map(currency).join(', ')}. Kurse unter Budget eintragen.` : 'Summe aller Währungen in der Referenzwährung.'}>
                <div className="fact"><span className="item-section-title">Budget</span><span className="fact-value">{fmt(a.budget.total.total)}<small> {currency(a.budget.ref)}{a.budget.total.unconverted.length ? ' + nicht Umgerechnetes' : ''}</small></span></div>
              </Tip>
            </div>
          </div>
          <div className="next">
            <div className="eyebrow">Nächster Schritt</div>
            {next ? (
              <>
                <h2 className="next-title">{next.title}</h2>
                <p className="next-text">{next.detail}</p>
                <div className="row tight">
                  {next.link && <Link className="btn primary" to={next.link}>Jetzt angehen <ArrowRight aria-hidden /></Link>}
                  <Button icon={<MessageSquare />} onClick={() => openAssistant('Was sollte ich als Nächstes verbessern?')}>Erklären lassen</Button>
                  <Badge tone={next.priority === 'critical' ? 'down' : next.priority === 'high' ? 'gold' : undefined}>Priorität: {PRIORITY_LABEL[next.priority] ?? next.priority}</Badge>
                </div>
              </>
            ) : (
              <>
                <h2 className="next-title">Nichts offen</h2>
                <p className="next-text">Alle prüfbaren Kriterien sind erfüllt. Hinterlege einen anspruchsvolleren Ziel-Build oder vergleiche neue Angebote.</p>
                <div className="row tight"><Link className="btn" to="/vergleich">Angebot vergleichen</Link></div>
              </>
            )}
          </div>
          <div className="plate-meta">
            <Tip text={a.lastChange ? `${a.lastChange.label} (${fmtDate(a.lastChange.createdAt)})` : 'Noch keine Änderung gespeichert.'}><span>Zuletzt aktualisiert {ago(a.meta.updatedAt)}</span></Tip>
          </div>
        </div>
        <Constellation a={a} slots={boot.slots} />
      </section>
      {steps.some((x) => !x.done) && (
        <>
          {!guideHidden && (
            <nav className="steps" aria-label="Wegweiser">
              {steps.map((x, i) => x.done
                ? <span key={x.to} className="step done"><span className="step-mark"><Check aria-hidden /></span>{x.label}<span className="sr-only"> – erledigt</span></span>
                : <Link key={x.to} className="step" to={x.to}><span className="step-mark">{i + 1}</span><span className="grow">{x.label}</span><ArrowRight aria-hidden /></Link>)}
            </nav>
          )}
          <div className="row"><span className="grow" /><Button size="sm" variant="ghost" onClick={() => toggleGuide(!guideHidden)}>{guideHidden ? 'Wegweiser einblenden' : 'Wegweiser ausblenden'}</Button></div>
        </>
      )}
    </>
  );
}

export function Dashboard() {
  const { characterId } = useApp();
  const q = useAnalysis(characterId);
  return (
    <Page title="Dashboard" actions={<Link className="btn only-compact" to="/charakter?import=1"><RefreshCw aria-hidden />Charakter aktualisieren</Link>}>
    <Query q={q} label="Charakter wird ausgewertet …">
      {(a) => {
        const s = a.state.stats;
        const custom = (cat: string) => a.state.customStats.filter((c) => c.category === cat);
        const goal = a.target?.build.targetStats ?? {};
        return (
          <>
            <CharacterPlate a={a} />

            <section aria-labelledby="top3-title" className="stack">
              <div className="row between"><h2 className="panel-title" id="top3-title">Die drei wichtigsten Upgrades</h2><Link to="/optimizer" className="small">Alle Empfehlungen <ArrowRight size={12} /></Link></div>
              {a.top3.length ? (
                <div className="grid c3">{a.top3.map((r, i) => <RecCard key={r.id} rec={r} rank={i + 1} compact actions={<><LinkBtn to={`/optimizer?slot=${r.slot}`} primary>Details & Trade-Filter</LinkBtn></>} />)}</div>
              ) : <Panel><Empty title="Keine offenen Empfehlungen">{a.state.items.length ? 'Der Gear-Optimizer findet aktuell kein Upgrade, das die Mindestschwelle erreicht.' : 'Trage zuerst deine Ausrüstung ein oder importiere deinen Charakter.'}</Empty></Panel>}
            </section>

            <div className="grid split">
              <ResistancePanel a={a} />
              <RequirementPanel a={a} />
            </div>

            <Panel title="Aktuelle Werte" tip="Die Kugeln zeigen deinen aktuellen Wert gemessen am Zielwert deines Ziel-Builds. Ohne Zielwert ist die Kugel voll, ohne bekannten Wert leer." actions={<LinkBtn to="/charakter">Werte bearbeiten</LinkBtn>}>
              <div className="stack">
              <div className="orbs">
                <Orb label="Maximum Life" value={s.life.value} target={goal.life} prov={s.life.provenance} source={s.life.source} tone="life" />
                <Orb label="Maximum Mana" value={s.mana.value} target={goal.mana} prov={s.mana.provenance} source={s.mana.source} tone="mana" />
                <Orb label="Energy Shield" value={s.energyShield.value} target={goal.energyShield} prov={s.energyShield.provenance} source={s.energyShield.source} tone="es" />
                <Orb label="Spirit" value={s.spirit.value} target={goal.spirit} prov={s.spirit.provenance} source={s.spirit.source} tone="spirit" />
              </div>
              <div className="grid auto-sm">
                <Stat label="Armour" value={s.armour.value} prov={s.armour.provenance} source={s.armour.source} />
                <Stat label="Evasion" value={s.evasion.value} prov={s.evasion.provenance} source={s.evasion.source} />
                <Stat label="Strength" value={s.str.value} prov={s.str.provenance} source={s.str.source} />
                <Stat label="Dexterity" value={s.dex.value} prov={s.dex.provenance} source={s.dex.source} />
                <Stat label="Intelligence" value={s.int.value} prov={s.int.provenance} source={s.int.source} />
              </div>
              </div>
            </Panel>

            <div className="grid split">
              <Panel title="Offensive" tip="Eigene Werte aus dem Charakterbogen und die Summen der Modifikatoren auf deiner Ausrüstung. Ein Gesamtschaden (DPS) wird nicht berechnet.">
                <div className="stack">
                  <div className="grid auto-sm">
                    {custom('offense').map((c) => <Stat key={c.key} label={c.label} value={c.value} unit={c.unit ? ` ${c.unit}` : ''} prov={c.provenance} source={c.source} />)}
                    {a.derived.offense.map((o) => <Stat key={o.key} label={o.label} value={o.total} prov="calculated" source={`Summe auf der Ausrüstung: ${o.bySlot.map((b) => `${b.slotLabel} ${b.value}`).join(', ')}`} foot={<span className="xs faint">aus Items</span>} />)}
                  </div>
                  <Note>DPS: unbekannt <Prov p="unknown" short /> – eine Schadenssimulation (Skills, Passive Tree, Gegnerwerte) ist nicht Teil der App. Trage Werte aus dem Spiel oder Path of Building im Charakterbogen ein, wenn du sie verfolgen willst.</Note>
                </div>
              </Panel>
              <Panel title="Defensive (weitere Werte)">
                <div className="grid auto-sm">
                  {custom('defense').map((c) => <Stat key={c.key} label={c.label} value={c.value} unit={c.unit ? ` ${c.unit}` : ''} prov={c.provenance} source={c.source} />)}
                  {a.derived.defenseExtra.map((o) => <Stat key={o.key} label={o.label} value={o.total} prov="calculated" source={`Summe auf der Ausrüstung: ${o.bySlot.map((b) => `${b.slotLabel} ${b.value}`).join(', ')}`} foot={<span className="xs faint">aus Items</span>} />)}
                  {!custom('defense').length && !a.derived.defenseExtra.length && <p className="small muted">Keine weiteren Werte hinterlegt.</p>}
                </div>
              </Panel>
            </div>

            <div className="grid split">
              <Panel title="Build-Fortschritt" tip="Je Kategorie: wie viele prüfbare Kriterien erfüllt sind. Keine Prozentwerte – jedes Kästchen ist ein konkretes Kriterium (Maus darüber zeigt die Liste)." actions={<LinkBtn to="/ziel-build">Zum Ziel-Build</LinkBtn>}>
                {a.target ? <ProgressList progress={a.progress} /> : <><ProgressList progress={a.progress} /><Note>Ohne Ziel-Build werden nur allgemeine Kriterien geprüft (Resistenzen, Anforderungen, Spirit). Hinterlege einen Ziel-Build für den Vergleich je Slot.</Note></>}
              </Panel>
              <Panel title="To-do-Liste" tip="Wird bei jeder Änderung neu aus den offenen Kriterien und Empfehlungen aufgebaut.">
                {a.todos.length ? (
                  <ul className="stack tight">
                    {a.todos.slice(0, 10).map((t) => (
                      <li key={t.id} className="todo">
                        <span className={`prio-dot ${t.priority}`} aria-hidden />
                        <div className="grow"><div className="small"><strong>{t.title}</strong></div><div className="xs muted">{t.detail}</div></div>
                        {t.link && <Link to={t.link} className="xs nowrap">Öffnen</Link>}
                      </li>
                    ))}
                    {a.todos.length > 10 && <li className="xs faint">… und {a.todos.length - 10} weitere unter Ziel-Build und Skills.</li>}
                  </ul>
                ) : <Empty title="Nichts offen">Aktuell gibt es keine offenen Punkte.</Empty>}
              </Panel>
            </div>
          </>
        );
      }}
    </Query>
    </Page>
  );
}
