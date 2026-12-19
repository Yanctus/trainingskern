// Dashboard: Charakter auf einen Blick, Lücken bei Resistenzen/Attributen/Spirit, Top-3-Upgrades, Fortschritt, To-dos.
import { Link } from 'react-router-dom';
import { ArrowRight, MessageSquare } from 'lucide-react';
import { useAnalysis, type Analysis, type ProgressCat } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Empty, Meter, Note, Page, Panel, Prov, Query, Stat, Tip, ago, currency, fmt, fmtDate } from '../ui.tsx';
import { LinkBtn, RecCard } from '../game.tsx';

const RES_TONE: Record<string, string> = { fireRes: 'fire', coldRes: 'cold', lightningRes: 'lightning', chaosRes: 'chaos' };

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

export function Dashboard() {
  const { characterId, openAssistant } = useApp();
  const q = useAnalysis(characterId);
  return (
    <Page title="Dashboard" actions={<Button icon={<MessageSquare />} onClick={() => openAssistant('Was sollte ich als Nächstes verbessern?')}>Nächsten Schritt erklären lassen</Button>}>
    <Query q={q} label="Charakter wird ausgewertet …">
      {(a) => {
        const s = a.state.stats;
        const custom = (cat: string) => a.state.customStats.filter((c) => c.category === cat);
        return (
          <>
            <Panel accent>
              <div className="row between top">
                <div className="stack tight">
                  <div className="char-line">
                    <span className="char-name">{a.state.name}</span>
                    <span className="en muted">Level {a.state.level} {a.state.ascendancy || a.state.className || 'Klasse nicht eingetragen'}{a.state.ascendancy && a.state.className ? ` (${a.state.className})` : ''}</span>
                  </div>
                  <div className="row tight">
                    <Badge tone="gold">Liga: {a.league}</Badge>
                    <Badge>Aktiver Build: {a.target?.build.name ?? 'keiner hinterlegt'}</Badge>
                    <Badge>Ziel-Level: {a.meta.targetLevel ?? a.target?.build.targetLevel ?? 'nicht gesetzt'}</Badge>
                    <Tip text={a.budget.total.unconverted.length ? `Ohne Kurs nicht umgerechnet: ${a.budget.total.unconverted.map(currency).join(', ')}. Kurse unter Budget eintragen.` : 'Summe aller Währungen in der Referenzwährung.'}>
                      <Badge tone="gold">Budget: {fmt(a.budget.total.total)} {currency(a.budget.ref)}{a.budget.total.unconverted.length ? ' + nicht Umgerechnetes' : ''}</Badge>
                    </Tip>
                  </div>
                </div>
                <div className="stack tight text-right">
                  <span className="xs faint">Letzte Aktualisierung</span>
                  <Tip text={a.lastChange ? `${a.lastChange.label} (${fmtDate(a.lastChange.createdAt)})` : 'Noch keine Änderung gespeichert.'}><span className="small">{ago(a.meta.updatedAt)}</span></Tip>
                  <LinkBtn to="/charakter?import=1">Charakter aktualisieren</LinkBtn>
                </div>
              </div>
            </Panel>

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

            <Panel title="Aktuelle Werte" actions={<LinkBtn to="/charakter">Werte bearbeiten</LinkBtn>}>
              <div className="grid auto-sm">
                <Stat label="Maximum Life" value={s.life.value} prov={s.life.provenance} source={s.life.source} tone="life" />
                <Stat label="Maximum Mana" value={s.mana.value} prov={s.mana.provenance} source={s.mana.source} tone="mana" />
                <Stat label="Energy Shield" value={s.energyShield.value} prov={s.energyShield.provenance} source={s.energyShield.source} tone="es" />
                <Stat label="Armour" value={s.armour.value} prov={s.armour.provenance} source={s.armour.source} />
                <Stat label="Evasion" value={s.evasion.value} prov={s.evasion.provenance} source={s.evasion.source} />
                <Stat label="Spirit" value={s.spirit.value} prov={s.spirit.provenance} source={s.spirit.source} tone="spirit" />
                <Stat label="Strength" value={s.str.value} prov={s.str.provenance} source={s.str.source} />
                <Stat label="Dexterity" value={s.dex.value} prov={s.dex.provenance} source={s.dex.source} />
                <Stat label="Intelligence" value={s.int.value} prov={s.int.provenance} source={s.int.source} />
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
