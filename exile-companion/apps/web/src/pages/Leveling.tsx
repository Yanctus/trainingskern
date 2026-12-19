// Leveling-Assistent: Ziel-Level, Waystone-Tier nach XP-Formel und Sicherheit, Tablets, Modifikatoren, Atlas, Warnungen.
import { useState } from 'react';
import type * as C from '@exile/core';
import { api, useCharQuery, useDebounced, type ProgressCat, type TradeView } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Checkbox, Note, NumField, Page, Panel, Query, Segmented, SelectField, Tip, fmt } from '../ui.tsx';
import { TradeFilterView } from '../game.tsx';

export const VERIFY: Record<string, { label: string; tone?: 'up' | 'warn' | 'down' }> = { confirmed: { label: 'belegt', tone: 'up' }, 'third-party': { label: 'Drittquelle', tone: 'warn' }, conflicting: { label: 'widersprüchlich', tone: 'down' }, unverified: { label: 'nicht überprüft', tone: 'warn' } };
export const VerifyBadge = ({ status, source }: { status: string; source?: string }) => { const v = VERIFY[status] ?? VERIFY.unverified!; return <Tip text={source ?? 'Keine Quelle hinterlegt.'}><Badge tone={v.tone}>{v.label}</Badge></Tip>; };
const SEVERITY: Record<string, { label: string; tone: 'down' | 'warn' | undefined }> = { high: { label: 'Meiden', tone: 'down' }, medium: { label: 'Vorsicht', tone: 'warn' }, low: { label: 'Beachten', tone: undefined } };
interface Leveling { plan: C.LevelingPlan; assessment: C.SelfAssessment; endgame?: ProgressCat; links: { waystone: TradeView; tablets: TradeView[] } }

export function AssessmentForm({ value, onChange }: { value: C.SelfAssessment; onChange: (a: C.SelfAssessment) => void }) {
  return (
    <div className="stack tight">
      <div className="form-grid">
        <SelectField label="Clear Speed (deine Einschätzung)" value={value.clearSpeed} onChange={(clearSpeed) => onChange({ ...value, clearSpeed })} options={[{ value: 'slow', label: 'langsam' }, { value: 'medium', label: 'mittel' }, { value: 'fast', label: 'schnell' }]} />
        <SelectField label="Überlebensfähigkeit (deine Einschätzung)" value={value.survivability} onChange={(survivability) => onChange({ ...value, survivability })} options={[{ value: 'low', label: 'sterbe häufiger' }, { value: 'medium', label: 'solide' }, { value: 'high', label: 'sehr sicher' }]} />
      </div>
      <div className="row">
        <Checkbox label="Irradiated Tablets im Atlas freigeschaltet" checked={value.irradiatedUnlocked} onChange={(irradiatedUnlocked) => onChange({ ...value, irradiatedUnlocked })} />
        <Checkbox label="Overseer Tablets im Atlas freigeschaltet" checked={value.overseerUnlocked} onChange={(overseerUnlocked) => onChange({ ...value, overseerUnlocked })} />
      </div>
      <p className="xs faint">Schaden und Clear Speed kann die App nicht berechnen. Deine Einschätzung fließt als Sicherheitsabschlag bzw. -zuschlag in die Tier-Empfehlung ein und wird gespeichert.</p>
    </div>
  );
}

export function LevelingPage() {
  const { characterId, character } = useApp();
  const [target, setTarget] = useState<number | null>(character.targetLevel);
  const [assessment, setAssessment] = useState<C.SelfAssessment>(character.assessment);
  const sent = useDebounced({ targetLevel: target ?? undefined, assessment });
  const q = useCharQuery(characterId, 'leveling', () => api<Leveling>(`/characters/${characterId}/leveling`, { body: sent }), [JSON.stringify(sent)], { saves: true });
  const [draft, setDraft] = useState<number | null>(character.targetLevel);
  const draftOk = draft == null || (Number.isInteger(draft) && draft >= 2 && draft <= 100);
  return (
    <Page title="Leveling" sub="Welcher Waystone-Tier bringt dir am meisten Erfahrung, ohne dass du stirbst? Die Empfehlung rechnet mit der XP-Formel deiner Spielversion und zieht Sicherheit ab, wo deine Defensive Lücken hat.">
      <Panel accent>
        <div className="stack">
          <div className="row bottom">
            <div><div className="label">Ziel-Level</div><Segmented label="Ziel-Level" value={String(target ?? '')} onChange={(v) => { setTarget(Number(v)); setDraft(Number(v)); }} options={[{ value: '75', label: '75' }, { value: '90', label: '90' }, { value: '100', label: '100' }]} /></div>
            <div className="w-sm"><NumField label="Eigenes Ziel" value={draft} min={2} max={100} step={1} error={draftOk ? null : 'Ganze Zahl von 2 bis 100'} onChange={(v) => { setDraft(v); if (v == null) setTarget(null); else if (Number.isInteger(v) && v >= 2 && v <= 100) setTarget(v); }} /></div>
          </div>
          <AssessmentForm value={assessment} onChange={setAssessment} />
        </div>
      </Panel>
      <Query q={q} label="Plan wird berechnet …">
        {({ plan, links, endgame }) => (
          <>
            <div className="grid side">
              <Panel title={`Empfehlung: Waystone Tier ${plan.recommendedTier}`}>
                <div className="stack">
                  <div className="row tight">
                    <Badge tone="gold">Level {plan.currentLevel} → {plan.targetLevel}</Badge>
                    <Badge><span className="en" lang="en">{plan.waystone.modCount} Modifikatoren</span></Badge>
                    <Badge tone="ice">{plan.waystone.tabletSlots} Tablet-Slot{plan.waystone.tabletSlots === 1 ? '' : 's'}</Badge>
                    {plan.bestXpTier !== plan.recommendedTier && <Badge>höchster Tier ohne XP-Abzug: {plan.bestXpTier}</Badge>}
                  </div>
                  <ul className="bullets">{plan.tierReasons.map((r, i) => <li key={i}>{r}</li>)}</ul>
                  <p className="small muted">{plan.waystone.reason}</p>
                  {plan.notes.map((n, i) => <Note key={i}>{n}</Note>)}
                </div>
              </Panel>
              <Panel title="Endgame-Bereitschaft" tip="Dieselben Kriterien wie im Build-Fortschritt. Offene harte Kriterien senken die Tier-Empfehlung.">
                {endgame ? <ul className="bullets">{endgame.criteria.map((c, i) => <li key={i} className={c.met === false ? 'down' : c.met ? '' : 'muted'}><strong>{c.met === true ? 'Erfüllt' : c.met === false ? 'Offen' : 'Nicht prüfbar'}</strong> – {c.label}: <span className="num">{c.detail}</span></li>)}</ul> : <p className="small muted">Keine Kriterien.</p>}
              </Panel>
            </div>

            <Panel title="XP-Multiplikator je Waystone-Tier" flush tip="1,00 = volle Erfahrung. Darunter greift der Abzug für den Level-Abstand zwischen dir und dem Gebiet.">
              <div className="table-wrap"><table className="table">
                <thead><tr><th>Tier</th><th className="r">Area Level</th><th className="r">XP jetzt (Level {plan.currentLevel})</th><th className="r">XP am Ziel (Level {plan.targetLevel})</th><th></th></tr></thead>
                <tbody>{plan.tierTable.filter((t) => t.tier >= Math.max(1, plan.recommendedTier - 4)).map((t) => (
                  <tr key={t.tier} className={t.recommended ? 'hl' : ''}>
                    <td className="en" lang="en">Tier {t.tier}</td><td className="r num">{t.areaLevel}</td>
                    <td className={`r num ${t.multNow >= 0.99 ? 'up' : t.multNow < 0.5 ? 'down' : ''}`}>{fmt(Math.round(t.multNow * 100))} %</td>
                    <td className={`r num ${t.multAtTarget >= 0.99 ? 'up' : t.multAtTarget < 0.5 ? 'down' : ''}`}>{fmt(Math.round(t.multAtTarget * 100))} %</td>
                    <td>{t.recommended && <Badge tone="gold">empfohlen</Badge>}</td>
                  </tr>
                ))}</tbody>
              </table></div>
            </Panel>

            <div className="grid split">
              <Panel title="Gewünschte Modifikatoren">
                <ul className="stack tight">{plan.modifiers.map((m) => <li key={m.label}><div className="small"><strong className="en" lang="en">{m.label}</strong> – {m.recommendation}</div><div className="xs muted">{m.why}</div></li>)}</ul>
              </Panel>
              <Panel title="Für deinen Build gefährliche Waystone-Modifikatoren" tip="Abgeleitet aus deinen Werten: offene Resistenzen, Energy-Shield-/Life-Verhältnis, Armour/Evasion.">
                {plan.warnings.length ? <ul className="stack tight">{plan.warnings.map((w, i) => { const s = SEVERITY[w.severity] ?? SEVERITY.low!; return <li key={i} className="row top nowrap"><Badge tone={s.tone}>{s.label}</Badge><div><div className="small en">{w.mod}</div><div className="xs muted">{w.why}</div></div></li>; })}</ul> : <p className="small muted">Keine build-spezifischen Warnungen.</p>}
              </Panel>
            </div>

            <Panel title="Waystones kaufen"><TradeFilterView view={links.waystone} /></Panel>
            <Panel title={`Tablets (${plan.waystone.tabletSlots} Slot${plan.waystone.tabletSlots === 1 ? '' : 's'} bei diesem Waystone)`}>
              <div className="stack loose">
                {plan.tablets.map((t, i) => (
                  <div key={t.slot} className="stack tight">
                    <div className="row tight"><Badge tone="ice">Slot {t.slot}</Badge><strong className="en" lang="en">{t.name}</strong></div>
                    <p className="small muted">{t.why}</p>
                    {links.tablets[i] && <TradeFilterView view={links.tablets[i]!} />}
                  </div>
                ))}
              </div>
            </Panel>

            <div className="grid split">
              <Panel title="Atlas-Passives">
                <ul className="stack tight">{plan.atlas.map((x) => <li key={x.name}><div className="row tight"><strong className="small en">{x.name}</strong><VerifyBadge status={x.status} /></div><div className="xs muted">{x.why}</div></li>)}</ul>
              </Panel>
              <Panel title="Regelstand dieser Empfehlung" tip="Auf welchen Regeln die Rechnung beruht und wie gut sie belegt sind. Werte änderst du unter Einstellungen → Spielversion.">
                <ul className="stack tight">{plan.ruleStatus.map((r) => <li key={r.label} className="row between nowrap"><span className="small">{r.label}</span><VerifyBadge status={r.status} source={r.source} /></li>)}</ul>
              </Panel>
            </div>
          </>
        )}
      </Query>
    </Page>
  );
}
