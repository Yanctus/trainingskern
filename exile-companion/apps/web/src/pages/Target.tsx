// Ziel-Build: Builds verwalten (Import, Referenz-Link, von Hand), bearbeiten und je Slot mit der Ausrüstung vergleichen.
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Check, Plus, Save, Trash2 } from 'lucide-react';
import type * as C from '@exile/core';
import { api, useAct, useAnalysis, type Analysis, type SlotComparison } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Confirm, Delta, Dialog, Empty, Note, NumField, Page, Panel, Prov, Query, SelectField, Tabs, TextArea, TextField, fmt, fmtDate, useRun } from '../ui.tsx';
import { DeltaTable, LinkBtn, itemTitle } from '../game.tsx';
import { ProgressList } from './Dashboard.tsx';
import { ScreenshotUpload } from './Import.tsx';

const STATUS: Record<string, { label: string; tone?: 'up' | 'warn' | 'down' }> = { match: { label: 'Ziel erreicht', tone: 'up' }, partial: { label: 'Teilweise', tone: 'warn' }, different: { label: 'Weicht ab', tone: 'down' }, missing: { label: 'Slot leer', tone: 'down' }, 'no-target': { label: 'Kein Ziel hinterlegt' } };
const SOURCE: Record<string, string> = { pob: 'Path of Building', link: 'Referenz-Link', manual: 'Manuell', screenshot: 'Screenshot' };
const STATS: C.CoreStat[] = ['life', 'mana', 'energyShield', 'armour', 'evasion', 'spirit', 'str', 'dex', 'int', 'fireRes', 'coldRes', 'lightningRes', 'chaosRes'];
const emptyBuild = (): C.TargetBuild => ({ name: '', sourceType: 'manual', targetStats: {}, items: [], skills: [] });

function SlotRow({ c }: { c: SlotComparison }) {
  const st = STATUS[c.status] ?? { label: c.status };
  return (
    <li className="stack tight">
      <div className="row between">
        <div className="row tight"><strong>{c.slotLabel}</strong><Badge tone={st.tone}>{st.label}</Badge>{c.requiredLevel ? <Badge tone={c.usableNow ? undefined : 'warn'}>Ziel-Item ab Level {c.requiredLevel}</Badge> : null}</div>
        {c.status !== 'match' && c.status !== 'no-target' && <LinkBtn to={`/optimizer?slot=${c.slot}`}>Upgrade planen</LinkBtn>}
      </div>
      <div className="grid c2 small">
        <div><span className="label">Aktuell: </span>{c.current ? <span className={`en rarity-${c.current.rarity}`}>{itemTitle(c.current)}</span> : <span className="muted">leer</span>}</div>
        <div><span className="label">Ziel: </span>{c.target ? <span className="en" lang="en">{c.target.name || c.target.baseType || 'Rare mit den Ziel-Modifikatoren'}</span> : <span className="muted">kein Ziel</span>}</div>
      </div>
      {c.missingMods.length > 0 && <p className="small"><span className="label">Fehlende Modifikatoren: </span><span className="en down">{c.missingMods.map((m) => m.text).join(' · ')}</span></p>}
      {c.deviating.length > 0 && <p className="small"><span className="label">Abweichende Werte: </span><span className="en" lang="en">{c.deviating.map((m) => `${m.text} (aktuell ${fmt(m.current)}, Ziel ${fmt(m.target)})`).join(' · ')}</span></p>}
      {c.fulfilled.length > 0 && <p className="small"><span className="label">Erfüllt: </span><span className="en up">{c.fulfilled.map((m) => m.text).join(' · ')}</span></p>}
      {c.improvements.length > 0 && <details className="small"><summary>Verbesserung mit dem Ziel-Item (Mindestwerte)</summary><DeltaTable deltas={c.improvements} /></details>}
      {c.transitionHint && <Note tone="warn">{c.transitionHint}</Note>}
      {c.target && c.status !== 'match' && <p className="xs faint">Geschätzte Upgrade-Kosten: {c.cost} <Prov p="estimated" source="Obergrenze nach Priorität, kein Marktpreis" short /></p>}
    </li>
  );
}

function BuildEditor({ initial, buildId, onClose }: { initial: C.TargetBuild; buildId?: string; onClose: () => void }) {
  const { characterId, boot } = useApp();
  const [b, setB] = useState<C.TargetBuild>(() => structuredClone(initial));
  const [tab, setTab] = useState<'base' | 'items' | 'skills'>('base');
  const [touched, setTouched] = useState(false);
  const set = (patch: Partial<C.TargetBuild>) => setB({ ...b, ...patch });
  const run = useRun();
  const save = useAct(() => (buildId ? api(`/builds/${buildId}`, { method: 'PUT', body: { build: b } }) : api(`/characters/${characterId}/builds`, { body: { build: b } })), { onDone: onClose });
  const nameError = touched && !b.name.trim() ? 'Bitte einen Namen eintragen.' : null;
  const setItem = (i: number, patch: Partial<C.TargetItem>) => set({ items: b.items.map((x, j) => (j === i ? { ...x, ...patch } : x)) });
  const setSkill = (i: number, patch: Partial<C.SkillSetup>) => set({ skills: b.skills.map((x, j) => (j === i ? { ...x, ...patch } : x)) });
  const freeSlots = boot.slots.filter((s) => !b.items.some((i) => i.slot === s.id));
  return (
    <Dialog open onClose={onClose} title={buildId ? 'Ziel-Build bearbeiten' : 'Ziel-Build anlegen'} wide
      footer={<><Button onClick={onClose}>Abbrechen</Button><Button variant="primary" icon={<Save />} busy={save.isPending} onClick={() => { setTouched(true); if (b.name.trim()) run(save.mutateAsync(), 'Ziel-Build gespeichert.'); else setTab('base'); }}>Speichern</Button></>}>
      <Tabs label="Bereich" value={tab} onChange={setTab} tabs={[{ id: 'base', label: 'Grunddaten & Zielwerte' }, { id: 'items', label: `Ziel-Items (${b.items.length})` }, { id: 'skills', label: `Skills & Supports (${b.skills.length})` }]} />
      {tab === 'base' && (
        <div className="stack">
          <div className="form-grid">
            <TextField label="Name" value={b.name} onChange={(name) => set({ name })} error={nameError} required />
            <NumField label="Ziel-Level" value={b.targetLevel ?? null} min={1} max={100} onChange={(v) => set({ targetLevel: v ?? undefined })} />
            <SelectField label="Klasse" value={b.className ?? ''} onChange={(className) => set({ className, ascendancy: '' })} options={[{ value: '', label: '– offen –' }, ...Object.keys(boot.classes).map((c) => ({ value: c, label: c }))]} />
            <SelectField label="Ascendancy" value={b.ascendancy ?? ''} onChange={(ascendancy) => set({ ascendancy })} options={[{ value: '', label: '– offen –' }, ...(boot.classes[b.className ?? ''] ?? []).map((c) => ({ value: c, label: c })), ...(b.ascendancy && !(boot.classes[b.className ?? ''] ?? []).includes(b.ascendancy) ? [{ value: b.ascendancy, label: b.ascendancy }] : [])]} />
          </div>
          <TextField label="Referenz (Build-Link oder Quelle)" value={b.sourceRef ?? ''} onChange={(sourceRef) => set({ sourceRef })} placeholder="https://…" hint="Wird nur als Referenz gespeichert und nicht abgerufen." />
          <div className="label">Zielwerte (leer = kein Ziel)</div>
          <div className="form-grid">{STATS.map((k) => <NumField key={k} label={boot.statLabels[k] ?? k} value={b.targetStats[k] ?? null} onChange={(v) => { const t = { ...b.targetStats }; if (v == null) delete t[k]; else t[k] = v; set({ targetStats: t }); }} />)}</div>
          <TextArea label="Notizen (Passive Tree, Ascendancy-Reihenfolge, Spielweise)" rows={4} value={b.notes ?? ''} onChange={(notes) => set({ notes })} />
          {b.tree?.nodes?.length ? <p className="small muted">Passive Tree: {b.tree.nodes.length} Knoten aus dem Import gespeichert.</p> : null}
        </div>
      )}
      {tab === 'items' && (
        <div className="stack">
          {b.items.map((it, i) => (
            <div className="panel" key={it.slot}>
              <div className="panel-head"><h3 className="panel-title">{boot.slots.find((s) => s.id === it.slot)?.label ?? it.slot}</h3><Button variant="ghost" size="sm" iconOnly icon={<Trash2 />} className="push" onClick={() => set({ items: b.items.filter((_, j) => j !== i) })}>Ziel-Item entfernen</Button></div>
              <div className="panel-body stack tight">
                <div className="form-grid">
                  <TextField label="Name (bei Uniques)" value={it.name ?? ''} onChange={(name) => setItem(i, { name })} />
                  <TextField label="Base Type" value={it.baseType ?? ''} onChange={(baseType) => setItem(i, { baseType })} />
                  <NumField label="Required Level" value={it.requiredLevel ?? null} min={1} max={100} onChange={(v) => setItem(i, { requiredLevel: v ?? undefined })} />
                </div>
                <TextArea label="Gewünschte Modifikatoren (eine Zeile je Modifikator, Zahl = Mindestwert)" mono rows={Math.max(3, it.mods.length + 1)} value={it.mods.map((m) => m.text).join('\n')} onChange={(v) => setItem(i, { mods: v.split('\n').map((text) => ({ text, template: text })) })} placeholder={'+35% to Lightning Resistance\n+90 to maximum Life'} />
              </div>
            </div>
          ))}
          {freeSlots.length > 0 && (
            <div className="row tight">
              <label className="sr-only" htmlFor="add-target-slot">Slot für neues Ziel-Item</label>
              <select id="add-target-slot" className="select auto" value="" onChange={(e) => e.target.value && set({ items: [...b.items, { slot: e.target.value as C.SlotId, mods: [] }] })}>
                <option value="">+ Ziel-Item für Slot hinzufügen …</option>
                {freeSlots.map((s) => <option key={s.id} value={s.id}>{s.label}</option>)}
              </select>
            </div>
          )}
          {!b.items.length && <p className="small muted">Noch keine Ziel-Items. Ohne Ziel-Items vergleicht die App nur Zielwerte und Skills.</p>}
        </div>
      )}
      {tab === 'skills' && (
        <div className="stack">
          {b.skills.map((s, i) => (
            <div className="row tight nowrap bottom" key={s.id ?? i}>
              <TextField label="Skill" value={s.name} onChange={(name) => setSkill(i, { name })} />
              <NumField label="Level" value={s.level} min={1} max={40} onChange={(v) => setSkill(i, { level: v ?? 1 })} />
              <div className="grow"><TextField label="Support Gems (durch Komma getrennt)" value={s.supports.map((g) => g.name).join(', ')} onChange={(v) => setSkill(i, { supports: v.split(',').map((name) => ({ name: name.trimStart() })) })} /></div>
              <Button variant="ghost" iconOnly icon={<Trash2 />} onClick={() => set({ skills: b.skills.filter((_, j) => j !== i) })}>Skill entfernen</Button>
            </div>
          ))}
          <div><Button size="sm" icon={<Plus />} onClick={() => set({ skills: [...b.skills, { id: `t${Date.now()}`, name: '', level: 20, quality: 0, supportSlots: 5, supports: [], spiritCost: 0, reqStr: 0, reqDex: 0, reqInt: 0, reqLevel: 0, weaponSet: 'both', enabled: true } as C.SkillSetup] })}>Skill hinzufügen</Button></div>
          <p className="xs faint">Spirit-Kosten und Anforderungen werden beim Speichern aus den Spieldaten ergänzt.</p>
        </div>
      )}
    </Dialog>
  );
}

function ImportDialog({ onClose }: { onClose: () => void }) {
  const { characterId } = useApp();
  const [content, setContent] = useState('');
  const [name, setName] = useState('');
  const [result, setResult] = useState<{ buildId?: string; warnings: string[]; message?: string } | null>(null);
  const run = useRun();
  const imp = useAct(() => api(`/characters/${characterId}/builds/import`, { body: { content, name: name.trim() || undefined } }), { onDone: (r) => { setResult(r); if (r.buildId && !r.warnings.length) onClose(); } });
  return (
    <Dialog open onClose={onClose} title="Ziel-Build importieren" footer={<><Button onClick={onClose}>{result?.buildId ? 'Fertig' : 'Abbrechen'}</Button><Button variant="primary" busy={imp.isPending} disabled={!content.trim() || !!result?.buildId} onClick={() => run(imp.mutateAsync())}>Importieren</Button></>}>
      <div className="stack">
        <TextField label="Name (optional)" value={name} onChange={setName} />
        <TextArea label="Path-of-Building-Code, PoB-XML oder Build-Link" mono rows={8} value={content} onChange={(v) => { setContent(v); setResult(null); }} hint="Links werden als Referenz gespeichert, aber nicht abgerufen. Für den Vergleich je Slot brauchst du den PoB-Code des Builds." />
        {result?.message && <Note tone="warn">{result.message}</Note>}
        {result?.buildId && <Note tone="ok">Ziel-Build gespeichert und aktiviert.</Note>}
        {result?.warnings.map((w, i) => <Note key={i} tone="warn">{w}</Note>)}
      </div>
    </Dialog>
  );
}

function Builds({ a }: { a: Analysis }) {
  const { characterId, boot } = useApp();
  const [edit, setEdit] = useState<{ build: C.TargetBuild; id?: string } | null>(null);
  const [importing, setImporting] = useState(false);
  const [del, setDel] = useState<{ id: string; name: string } | null>(null);
  const run = useRun();
  const activate = useAct((id: string | null) => api(`/characters/${characterId}`, { method: 'PATCH', body: { activeBuildId: id } }));
  const remove = useAct((id: string) => api(`/builds/${id}`, { method: 'DELETE' }), { onDone: () => setDel(null) });
  const fromCurrent = useAct(() => api(`/characters/${characterId}/builds/from-current`, { body: {} }));
  return (
    <Panel title="Gespeicherte Ziel-Builds" actions={<><Button size="sm" onClick={() => setImporting(true)}>Importieren (PoB / Link)</Button><Button size="sm" icon={<Plus />} onClick={() => setEdit({ build: emptyBuild() })}>Von Hand anlegen</Button><Button size="sm" busy={fromCurrent.isPending} onClick={() => run(fromCurrent.mutateAsync(), 'Aktueller Stand als Ziel-Build gespeichert.')}>Aus aktuellem Stand</Button>{a.target && <ScreenshotUpload characterId={characterId} purpose="build" buildId={a.target.id} aiReady={false} />}</>}>
      {a.builds.length ? (
        <ul className="list">
          {a.builds.map((b) => {
            const active = a.target?.id === b.id;
            return (
              <li key={b.id} className="row between">
                <span className="row tight"><strong>{b.name}</strong><Badge>{SOURCE[b.sourceType] ?? b.sourceType}</Badge>{active && <Badge tone="gold" icon={<Check />}>aktiv</Badge>}<span className="xs faint">geändert {fmtDate(b.updatedAt)}</span></span>
                <span className="row tight">
                  {active ? <Button size="sm" onClick={() => run(activate.mutateAsync(null), 'Ziel-Build deaktiviert.')}>Deaktivieren</Button> : <Button size="sm" onClick={() => run(activate.mutateAsync(b.id), 'Ziel-Build aktiviert.')}>Aktivieren</Button>}
                  {active && a.target && <Button size="sm" onClick={() => setEdit({ build: a.target!.build, id: b.id })}>Bearbeiten</Button>}
                  <Button size="sm" variant="ghost" iconOnly icon={<Trash2 />} onClick={() => setDel({ id: b.id, name: b.name })}>Ziel-Build löschen</Button>
                </span>
              </li>
            );
          })}
        </ul>
      ) : <Empty title="Noch kein Ziel-Build">Importiere einen Path-of-Building-Export, hinterlege einen Build-Link als Referenz oder lege Zielwerte von Hand an.</Empty>}
      {a.builds.length > 0 && <p className="xs faint">Zum Bearbeiten den Build zuerst aktivieren. Screenshots werden dem aktiven Build als Referenz zugeordnet ({boot.ai.configured ? 'ohne automatische Auswertung' : 'keine automatische Auswertung'}).</p>}
      {edit && <BuildEditor initial={edit.build} buildId={edit.id} onClose={() => setEdit(null)} />}
      {importing && <ImportDialog onClose={() => setImporting(false)} />}
      <Confirm open={!!del} onClose={() => setDel(null)} title="Ziel-Build löschen?" confirmLabel="Löschen" danger busy={remove.isPending} onConfirm={() => del && run(remove.mutateAsync(del.id), 'Ziel-Build gelöscht.')}><p>„{del?.name}“ wird gelöscht. Empfehlungen und Fortschritt richten sich danach nur noch nach den allgemeinen Kriterien.</p></Confirm>
    </Panel>
  );
}

export function TargetPage() {
  const { characterId, boot } = useApp();
  const labels = boot.statLabels;
  const q = useAnalysis(characterId);
  return (
    <Page title="Ziel-Build" sub="Dein Referenz-Build und der Abstand dorthin – je Slot, bei den Zielwerten und bei Skills. Ist ein Ziel-Item noch nicht tragbar, empfiehlt die App ein Übergangsitem.">
      <Query q={q}>
        {(a) => (
          <>
            <Builds a={a} />
            {a.target && (
              <>
                <div className="grid split">
                  <Panel title={`Aktiv: ${a.target.build.name}`}>
                    <div className="stack tight">
                      <div className="row tight">
                        <Badge>{SOURCE[a.target.build.sourceType] ?? a.target.build.sourceType}</Badge>
                        {(a.target.build.ascendancy || a.target.build.className) && <Badge><span className="en" lang="en">{a.target.build.ascendancy || a.target.build.className}</span></Badge>}
                        {a.target.build.targetLevel && <Badge tone={a.state.level >= a.target.build.targetLevel ? 'up' : undefined}>Ziel-Level {a.target.build.targetLevel} (du: {a.state.level})</Badge>}
                      </div>
                      {a.target.build.sourceRef && <p className="small">Referenz: {/^https?:\/\//.test(a.target.build.sourceRef) ? <a href={a.target.build.sourceRef} target="_blank" rel="noreferrer noopener">{a.target.build.sourceRef}</a> : a.target.build.sourceRef}</p>}
                      {a.target.build.notes && <p className="small muted pre">{a.target.build.notes}</p>}
                      <div className="item-section-title">Zielwerte</div>
                      <div className="table-wrap"><table className="table">
                        <thead><tr><th>Wert</th><th className="r">Aktuell</th><th className="r">Ziel</th><th className="r">Abstand</th></tr></thead>
                        <tbody>{Object.entries(a.target.build.targetStats).map(([k, t]) => { const cur = a.state.stats[k as C.CoreStat]?.value ?? null; const gap = cur == null ? null : cur - (t as number); return <tr key={k}><td className="en" lang="en">{labels[k] ?? k}</td><td className="r num">{fmt(cur)}</td><td className="r num">{fmt(t as number)}</td><td className={`r num ${gap == null ? 'faint' : gap >= 0 ? 'up' : ''}`}>{gap == null ? 'unbekannt' : gap >= 0 ? 'erreicht' : <Delta value={gap} />}</td></tr>; })}</tbody>
                      </table></div>
                      {!Object.keys(a.target.build.targetStats).length && <p className="small muted">Keine Zielwerte hinterlegt.</p>}
                    </div>
                  </Panel>
                  <Panel title="Build-Fortschritt" tip="Jedes Kästchen ist ein konkretes, prüfbares Kriterium."><ProgressList progress={a.progress} /></Panel>
                </div>
                <Panel title="Vergleich je Slot" flush>
                  <ul className="list">{a.comparison.filter((c) => c.status !== 'no-target' || c.current).map((c) => <SlotRow key={c.slot} c={c} />)}</ul>
                </Panel>
                <Panel title="Skills, Support Gems, Passive Tree und Ascendancy" actions={<LinkBtn to="/skills">Zu Skills & Support Gems</LinkBtn>}>
                  <div className="stack tight">
                    {a.target.build.skills.length ? <ul className="bullets">{a.target.build.skills.map((s) => <li key={s.id}><strong className="en" lang="en">{s.name}</strong> <span className="muted">Level {s.level}</span>{s.supports.length ? <span className="en small"> – {s.supports.map((g) => g.name).join(' · ')}</span> : null}</li>)}</ul> : <p className="small muted">Keine Skills im Ziel-Build hinterlegt.</p>}
                    <p className="small muted">{a.target.build.tree?.nodes?.length ? `Passive Tree: ${a.target.build.tree.nodes.length} Knoten gespeichert (aus dem Import). Ein Knoten-für-Knoten-Vergleich ist nicht Teil der App.` : 'Passive Tree: keine Knoten hinterlegt – Hinweise dazu stehen in den Notizen des Builds.'}</p>
                    {a.skillIssues.length > 0 && <p className="small">{a.skillIssues.filter((i) => i.severity !== 'info').length} offene Punkte bei Skills – Details unter <Link to="/skills">Skills & Support Gems</Link>.</p>}
                  </div>
                </Panel>
              </>
            )}
          </>
        )}
      </Query>
    </Page>
  );
}
