// Skills & Support Gems: Skills pflegen, gegen Ziel-Build und Anforderungen prüfen, konkrete To-do-Liste.
import { useEffect, useId, useState } from 'react';
import { AlertTriangle, CircleAlert, Info, Plus, Save, Trash2 } from 'lucide-react';
import type * as C from '@exile/core';
import { api, useAct, useAnalysis, type Analysis } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Checkbox, Empty, Meter, Note, NumField, Page, Panel, Query, SelectField, TextField, fmt, useRun } from '../ui.tsx';

type Draft = Pick<C.SkillSetup, 'id' | 'name' | 'level' | 'quality' | 'supportSlots' | 'weaponSet' | 'enabled' | 'isMain'> & { supports: string[]; spiritCost: number; req: string };
const toDraft = (s: C.SkillSetup): Draft => ({ id: s.id, name: s.name, level: s.level, quality: s.quality, supportSlots: s.supportSlots, weaponSet: s.weaponSet, enabled: s.enabled, isMain: s.isMain, supports: s.supports.map((g) => g.name), spiritCost: s.spiritCost, req: [s.reqLevel ? `Level ${s.reqLevel}` : '', s.reqStr ? `Str ${s.reqStr}` : '', s.reqDex ? `Dex ${s.reqDex}` : '', s.reqInt ? `Int ${s.reqInt}` : ''].filter(Boolean).join(' · ') });
const SEV = { critical: { tone: 'down' as const, label: 'Kritisch', icon: <CircleAlert /> }, warning: { tone: 'warn' as const, label: 'Wichtig', icon: <AlertTriangle /> }, info: { tone: undefined, label: 'Hinweis', icon: <Info /> } };

function GemField({ label, value, onChange, support }: { label: string; value: string; onChange: (v: string) => void; support: boolean }) {
  const [opts, setOpts] = useState<{ name: string }[]>([]);
  const id = useId();
  useEffect(() => {
    if (value.trim().length < 2) return;
    const t = setTimeout(() => api(`/gems?q=${encodeURIComponent(value)}&support=${support ? 1 : 0}`).then(setOpts, () => {}), 200);
    return () => clearTimeout(t);
  }, [value, support]);
  return <><TextField label={label} value={value} onChange={onChange} list={id} /><datalist id={id}>{opts.map((o) => <option key={o.name} value={o.name} />)}</datalist></>;
}

function Editor({ a }: { a: Analysis }) {
  const { characterId } = useApp();
  const [list, setList] = useState<Draft[]>(() => a.state.skills.map(toDraft));
  const [dirty, setDirty] = useState(false);
  useEffect(() => { if (!dirty) setList(a.state.skills.map(toDraft)); /* eslint-disable-next-line react-hooks/exhaustive-deps */ }, [a.meta.updatedAt]);
  const upd = (i: number, patch: Partial<Draft>) => { setList(list.map((s, j) => (j === i ? { ...s, ...patch } : s))); setDirty(true); };
  const run = useRun();
  const save = useAct(() => api(`/characters/${characterId}/skills`, { method: 'PUT', body: { skills: list.filter((s) => s.name.trim()).map((s) => ({ id: s.id, name: s.name.trim(), level: s.level, quality: s.quality, supportSlots: s.supportSlots, weaponSet: s.weaponSet, enabled: s.enabled, isMain: s.isMain, supports: s.supports.filter((n) => n.trim()).map((name) => ({ name: name.trim() })) })) } }), { onDone: () => setDirty(false) });
  return (
    <Panel title="Deine Skills" actions={<>{dirty && <Badge tone="warn">Ungespeicherte Änderungen</Badge>}<Button size="sm" icon={<Plus />} onClick={() => { setList([...list, { id: `s${Date.now()}`, name: '', level: 1, quality: 0, supportSlots: 2, weaponSet: 'both', enabled: true, isMain: false, supports: [], spiritCost: 0, req: '' }]); setDirty(true); }}>Skill hinzufügen</Button><Button size="sm" variant="primary" icon={<Save />} busy={save.isPending} disabled={!dirty} onClick={() => run(save.mutateAsync(), 'Skills gespeichert.')}>Speichern</Button></>}>
      <div className="stack">
        {list.map((s, i) => (
          <div className="panel" key={s.id}>
            <div className="panel-body stack tight">
              <div className="row tight nowrap bottom">
                <div className="grow"><GemField label="Skill Gem" value={s.name} onChange={(name) => upd(i, { name })} support={false} /></div>
                <div className="w-xs"><NumField label="Gem Level" value={s.level} min={1} max={40} onChange={(v) => upd(i, { level: v ?? 1 })} /></div>
                <div className="w-xs"><NumField label="Quality" value={s.quality} min={0} max={40} onChange={(v) => upd(i, { quality: v ?? 0 })} /></div>
                <div className="w-sm"><NumField label="Support-Slots" value={s.supportSlots} min={0} max={6} onChange={(v) => upd(i, { supportSlots: v ?? 0, supports: s.supports.slice(0, Math.max(v ?? 0, s.supports.filter(Boolean).length)) })} /></div>
                <div className="w-md"><SelectField label="Weapon Set" value={String(s.weaponSet)} onChange={(v) => upd(i, { weaponSet: v === 'both' ? 'both' : (Number(v) as 1 | 2) })} options={[{ value: 'both', label: 'Beide Sets' }, { value: '1', label: 'Nur Set 1' }, { value: '2', label: 'Nur Set 2' }]} /></div>
                <Button variant="ghost" iconOnly icon={<Trash2 />} onClick={() => { setList(list.filter((_, j) => j !== i)); setDirty(true); }}>Skill entfernen</Button>
              </div>
              <div className="form-grid">
                {Array.from({ length: Math.max(s.supportSlots, s.supports.length) }, (_, k) => <GemField key={k} label={`Support ${k + 1}`} value={s.supports[k] ?? ''} onChange={(v) => { const sup = [...s.supports]; sup[k] = v; upd(i, { supports: sup }); }} support />)}
              </div>
              <div className="row tight">
                <Checkbox label="aktiv (reserviert Spirit, zählt für Anforderungen)" checked={s.enabled} onChange={(enabled) => upd(i, { enabled })} />
                <Checkbox label="Haupt-Skill" checked={!!s.isMain} onChange={(isMain) => upd(i, { isMain })} />
                <span className="grow" />
                {s.spiritCost > 0 && <Badge tone="gold">Spirit {s.spiritCost}</Badge>}
                {s.req && <Badge><span className="en" lang="en">Requires {s.req}</span></Badge>}
              </div>
            </div>
          </div>
        ))}
        {!list.length && <Empty title="Noch keine Skills eingetragen">Füge deine Skill Gems hinzu oder importiere einen Path-of-Building-Export – dann prüft die App Supports, Spirit und Anforderungen.</Empty>}
        <p className="xs faint">Spirit-Kosten sowie Level- und Attribut-Anforderungen werden beim Speichern aus den Spieldaten bestimmt (Stand Patch {a.gameVersion.version}).</p>
      </div>
    </Panel>
  );
}

export function SkillsPage() {
  const { characterId, openAssistant } = useApp();
  const q = useAnalysis(characterId);
  return (
    <Page title="Skills & Support Gems" sub="Prüft deine Skills gegen Ziel-Build und Anforderungen: fehlende Supports, Spirit, Attribute, Weapon-Set-Zuordnung und Synergien." actions={<Button onClick={() => openAssistant('Welche Support Gems fehlen?')}>Fehlende Supports erklären lassen</Button>}>
      <Query q={q}>
        {(a) => {
          const sp = a.derived.spirit;
          const todos = a.skillIssues.filter((i) => i.severity !== 'info');
          return (
            <>
              <div className="grid side">
                <Panel title="To-do-Liste" tip="Aus den Prüfungen unten abgeleitet, nach Dringlichkeit sortiert.">
                  {todos.length ? <ul className="stack tight">{todos.map((t, i) => <li key={i} className="todo"><span className={`prio-dot ${t.severity === 'critical' ? 'critical' : 'high'}`} aria-hidden /><div className="grow"><div className="small"><strong>{t.todo}</strong></div><div className="xs muted">{t.text}</div></div></li>)}</ul> : <Empty title="Alles erledigt">Keine offenen Punkte bei Skills und Support Gems.</Empty>}
                </Panel>
                <Panel title="Attribute & Spirit">
                  <div className="stack">
                    <Meter label="Spirit" value={sp.available} target={sp.reserved} tone={sp.missing > 0 ? 'spirit' : undefined} right={sp.available == null ? 'unbekannt' : `${fmt(sp.available)} / ${fmt(sp.reserved)}`} foot={sp.skills.length ? <span className="en" lang="en">{sp.skills.map((s) => `${s.name} ${s.cost}`).join(' + ')}</span> : 'Keine persistenten Skills aktiv.'} />
                    {a.derived.attributes.map((x) => <Meter key={x.key} label={x.label} value={x.current} target={x.required} tone={x.missing > 0 ? 'gold' : undefined} foot={x.driver ? <>Höchste Anforderung: <span className="en" lang="en">{x.driver}</span></> : 'Keine Anforderung.'} />)}
                  </div>
                </Panel>
              </div>
              <Editor a={a} />
              <Panel title="Prüfergebnisse im Detail" flush>
                {a.skillIssues.length ? (
                  <ul className="list">{a.skillIssues.map((i, n) => { const s = SEV[i.severity as keyof typeof SEV] ?? SEV.info; return <li key={n} className="row top nowrap"><Badge tone={s.tone} icon={s.icon}>{s.label}</Badge><div className="grow"><div className="small">{i.text}</div><div className="xs muted">{i.todo}</div></div></li>; })}</ul>
                ) : <Empty title="Keine Auffälligkeiten">{a.target ? 'Skills und Supports passen zum Ziel-Build.' : 'Ohne Ziel-Build werden nur Anforderungen, Spirit und Slots geprüft.'}</Empty>}
              </Panel>
              {!a.target && <Note>Hinterlege einen Ziel-Build, damit fehlende Skills und Support Gems erkannt werden.</Note>}
            </>
          );
        }}
      </Query>
    </Page>
  );
}
