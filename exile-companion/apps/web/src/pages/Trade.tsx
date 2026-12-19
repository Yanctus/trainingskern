// Trade-Suche: frei formulierter Wunsch → vorbereiteter Filter für die offizielle Handelsseite; Filter bearbeiten, speichern.
import { useEffect, useState } from 'react';
import { Plus, Save, Search, Trash2 } from 'lucide-react';
import type * as C from '@exile/core';
import { api, useAct, useCharQuery, type TradeInterpretation, type TradeView } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Checkbox, Empty, Note, NumField, Page, Panel, Query, SelectField, TextField, fmtDate, useAsk, useRun } from '../ui.tsx';
import { RecCard, TradeFilterView } from '../game.tsx';

const EXAMPLES = ['Suche mir bessere Handschuhe für maximal 10 Divine.', 'Ich brauche einen Ring mit Lightning Resistance und Cold Damage.', 'Finde mir günstige Übergangsschuhe bis Level 75.', 'Suche mir Breach Tablets mit maximalem XP-Bonus.'];
const GROUP_LABEL: Record<string, string> = { and: 'AND – alle müssen zutreffen', count: 'COUNT – mindestens N davon', weight: 'WEIGHT – gewichtete Summe', not: 'NOT – darf nicht vorkommen' };
interface Profile { id: string; name: string; requestText: string | null; filter: C.TradeFilterSpec; updatedAt: string }

function StatSearch({ onPick }: { onPick: (s: { id: string; text: string; type: string }) => void }) {
  const [q, setQ] = useState('');
  const [hits, setHits] = useState<{ id: string; text: string; type: string }[]>([]);
  useEffect(() => {
    if (q.trim().length < 2) { setHits([]); return; }
    const t = setTimeout(() => api(`/trade/stats?q=${encodeURIComponent(q)}`).then(setHits, () => setHits([])), 200);
    return () => clearTimeout(t);
  }, [q]);
  return (
    <div className="stack tight">
      <TextField label="Stat hinzufügen (Suche in den Trade-Stats)" value={q} onChange={setQ} placeholder="z. B. maximum life, lightning resistance" />
      {hits.length > 0 && <ul className="panel list scroll-sm">{hits.map((h) => <li key={h.id} className="row between"><span className="en small">{h.text} <span className="faint xs">{h.type}</span></span><Button size="sm" onClick={() => { onPick(h); setQ(''); }}>Hinzufügen</Button></li>)}</ul>}
    </div>
  );
}

/** Editor für alle unterstützten Filter: Preis, Level, Seltenheit, Corrupted und Stat-Gruppen (AND/COUNT/WEIGHT/NOT). */
function FilterEditor({ filter, onChange }: { filter: C.TradeFilterSpec; onChange: (f: C.TradeFilterSpec) => void }) {
  const set = (patch: Partial<C.TradeFilterSpec>) => onChange({ ...filter, ...patch });
  const setGroup = (gi: number, patch: Partial<C.TradeStatGroup>) => set({ groups: filter.groups.map((g, i) => (i === gi ? { ...g, ...patch } : g)) });
  const setStat = (gi: number, fi: number, patch: Partial<C.TradeStatFilter>) => setGroup(gi, { filters: filter.groups[gi]!.filters.map((f, i) => (i === fi ? { ...f, ...patch } : f)) });
  const range = (r: C.Range | undefined, key: 'min' | 'max', v: number | null): C.Range | undefined => { const n = { ...(r ?? {}) }; if (v == null) delete n[key]; else n[key] = v; return Object.keys(n).length ? n : undefined; };
  const [target, setTarget] = useState(0);
  return (
    <div className="stack">
      <div className="form-grid">
        <TextField label="League" value={filter.league} onChange={(league) => set({ league })} />
        <SelectField label="Listed" value={filter.status} onChange={(status) => set({ status })} options={[{ value: 'securable', label: 'Instant Buyout' }, { value: 'available', label: 'Instant Buyout & In Person' }, { value: 'online', label: 'In Person (Online)' }, { value: 'any', label: 'Any' }]} />
        <TextField label="Item Category" value={filter.categoryLabel ?? ''} readOnly hint="aus dem Suchwunsch übernommen, hier nicht änderbar" />
        <TextField label="Base Type" value={filter.baseType ?? ''} onChange={(baseType) => set({ baseType: baseType || undefined })} />
        <SelectField label="Rarity" value={filter.rarity ?? ''} onChange={(r) => set({ rarity: (r || undefined) as C.TradeFilterSpec['rarity'] })} options={[{ value: '', label: 'Any' }, { value: 'nonunique', label: 'Any Non-Unique' }, { value: 'normal', label: 'Normal' }, { value: 'magic', label: 'Magic' }, { value: 'rare', label: 'Rare' }, { value: 'unique', label: 'Unique' }]} />
        <SelectField label="Corrupted" value={filter.corrupted == null ? '' : filter.corrupted ? 'yes' : 'no'} onChange={(v) => set({ corrupted: v === '' ? undefined : v === 'yes' })} options={[{ value: '', label: 'Any' }, { value: 'no', label: 'No' }, { value: 'yes', label: 'Yes' }]} />
        <NumField label="Item Level min." value={filter.itemLevel?.min ?? null} min={1} max={100} onChange={(v) => set({ itemLevel: range(filter.itemLevel, 'min', v) })} />
        <NumField label="Required Level max." value={filter.requiredLevel?.max ?? null} min={1} max={100} onChange={(v) => set({ requiredLevel: range(filter.requiredLevel, 'max', v) })} />
        <NumField label="Buyout Price max." value={filter.price?.max ?? null} min={0} onChange={(v) => set({ price: { currency: filter.price?.currency ?? 'divine', ...(v == null ? {} : { max: v }) } })} />
        <SelectField label="Currency" value={filter.price?.currency ?? 'divine'} onChange={(currency) => set({ price: { ...(filter.price ?? {}), currency } })} options={[{ value: 'divine', label: 'Divine Orb' }, { value: 'exalted', label: 'Exalted Orb' }, { value: 'chaos', label: 'Chaos Orb' }]} />
      </div>
      {filter.groups.map((g, gi) => (
        <div className="panel" key={gi}>
          <div className="panel-head">
            <label className="sr-only" htmlFor={`gt-${gi}`}>Art der Gruppe {gi + 1}</label>
            <select id={`gt-${gi}`} className="select auto" value={g.type} onChange={(e) => setGroup(gi, { type: e.target.value as C.StatGroupType, min: e.target.value === 'count' ? Math.max(1, g.min ?? 1) : e.target.value === 'weight' ? g.min : undefined })}>
              {Object.entries(GROUP_LABEL).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </select>
            {(g.type === 'count' || g.type === 'weight') && <div className="w-sm"><NumField label={g.type === 'count' ? 'Mindestanzahl' : 'Mindestsumme'} value={g.min ?? null} min={0} onChange={(v) => setGroup(gi, { min: v ?? undefined })} /></div>}
            <span className="grow" />
            {filter.groups.length > 1 && <Button variant="ghost" size="sm" iconOnly icon={<Trash2 />} onClick={() => { set({ groups: filter.groups.filter((_, i) => i !== gi) }); setTarget(0); }}>Gruppe entfernen</Button>}
          </div>
          <div className="panel-body stack tight">
            {g.filters.map((f, fi) => (
              <div className="row tight nowrap bottom" key={`${f.id ?? f.text}-${fi}`}>
                <div className="grow small"><span className="en" lang="en">{f.text}</span>{f.essential && <> <Badge tone="gold">zwingend</Badge></>}{!f.id && <> <Badge tone="warn">ohne Stat-ID – manuell eintragen</Badge></>}{f.reason && <div className="xs faint">{f.reason}</div>}</div>
                <div className="w-xs"><NumField label="min" value={f.min ?? null} onChange={(v) => setStat(gi, fi, { min: v ?? undefined })} /></div>
                <div className="w-xs"><NumField label="max" value={f.max ?? null} onChange={(v) => setStat(gi, fi, { max: v ?? undefined })} /></div>
                {g.type === 'weight' && <div className="w-xs"><NumField label="Gewicht" value={f.weight ?? null} onChange={(v) => setStat(gi, fi, { weight: v ?? undefined })} /></div>}
                <Checkbox label="aktiv" checked={!f.disabled} onChange={(on) => setStat(gi, fi, { disabled: !on })} />
                <Button variant="ghost" iconOnly icon={<Trash2 />} onClick={() => setGroup(gi, { filters: g.filters.filter((_, i) => i !== fi) })}>Stat entfernen</Button>
              </div>
            ))}
            {!g.filters.length && <p className="small muted">Noch keine Stats in dieser Gruppe.</p>}
          </div>
        </div>
      ))}
      <div className="grid c2">
        <div className="stack tight">
          <SelectField label="Neue Stats landen in" value={String(Math.min(target, filter.groups.length - 1))} onChange={(v) => setTarget(Number(v))} options={filter.groups.map((g, i) => ({ value: String(i), label: `Gruppe ${i + 1} (${g.type.toUpperCase()})` }))} />
          <div><Button size="sm" icon={<Plus />} onClick={() => set({ groups: [...filter.groups, { type: 'count', min: 1, filters: [] }] })}>Gruppe hinzufügen</Button></div>
        </div>
        <StatSearch onPick={(s) => { const gi = Math.min(target, filter.groups.length - 1); setGroup(gi, { filters: [...filter.groups[gi]!.filters, { id: s.id, text: s.text }] }); }} />
      </div>
    </div>
  );
}

export function TradePage() {
  const { characterId, boot } = useApp();
  const [text, setText] = useState('');
  const [result, setResult] = useState<TradeInterpretation | null>(null);
  const [view, setView] = useState<TradeView | null>(null);
  const [editing, setEditing] = useState(false);
  const [name, setName] = useState('');
  const run = useRun();
  const ask = useAsk();
  const profiles = useCharQuery(characterId, 'trade-profiles', () => api<Profile[]>('/trade/profiles'));
  const interpret = useAct((t: string) => api<TradeInterpretation>(`/characters/${characterId}/trade/interpret`, { body: { text: t } }), { refresh: 'none', onDone: (r, t) => { setResult(r); setView(r); setName(t.slice(0, 60)); setEditing(false); } });
  const rebuild = useAct((filter: C.TradeFilterSpec) => api<TradeView>('/trade/link', { body: { filter } }), { refresh: 'none', onDone: setView });
  const relax = useAct(() => api<TradeView>('/trade/relax', { body: { filter: view!.filter } }), { refresh: 'none', onDone: setView });
  const save = useAct(() => api('/trade/profiles', { body: { characterId, name: name.trim(), requestText: result?.intent.raw ?? null, filter: view!.filter } }));
  const del = useAct((id: string) => api(`/trade/profiles/${id}`, { method: 'DELETE' }));
  const submit = (t: string) => { if (t.trim().length >= 2) { setText(t); run(interpret.mutateAsync(t.trim())); } };
  return (
    <Page title="Trade-Suche" sub="Beschreibe, was du suchst. Die App baut daraus einen Filter, der zu Level, Ausrüstung, fehlenden Werten, Ziel-Build und Budget passt – gesucht und gekauft wird von dir auf der offiziellen Handelsseite.">
      <Panel accent>
        <form className="stack" onSubmit={(e) => { e.preventDefault(); submit(text); }}>
          <div className="row tight nowrap bottom">
            <div className="grow"><TextField label="Suchwunsch" value={text} onChange={setText} placeholder="z. B. bessere Handschuhe für maximal 10 Divine" /></div>
            <Button type="submit" variant="primary" icon={<Search />} busy={interpret.isPending} disabled={text.trim().length < 2}>Filter erstellen</Button>
          </div>
          <div className="suggestions flush">{EXAMPLES.map((e) => <button type="button" key={e} className="suggestion" onClick={() => submit(e)}>{e}</button>)}</div>
        </form>
      </Panel>
      {result && view && (
        <div className="grid side">
          <Panel title="Vorbereiteter Filter" actions={<Button size="sm" aria-expanded={editing} onClick={() => setEditing(!editing)}>{editing ? 'Bearbeitung schließen' : 'Filter bearbeiten'}</Button>}>
            <div className="stack">
              {editing && <><FilterEditor filter={view.filter} onChange={(f) => { setView({ ...view, filter: f }); run(rebuild.mutateAsync(f)); }} /><hr className="divider" /></>}
              <TradeFilterView view={view} onRelax={() => run(relax.mutateAsync(), 'Nicht zwingende Filter in eine COUNT-Gruppe verschoben.')} />
              <form className="row tight nowrap bottom" onSubmit={(e) => { e.preventDefault(); if (name.trim()) run(save.mutateAsync(), 'Suchprofil gespeichert.'); }}>
                <div className="grow"><TextField label="Als Suchprofil speichern" value={name} onChange={setName} placeholder="Name des Profils" /></div>
                <Button type="submit" icon={<Save />} busy={save.isPending} disabled={!name.trim()}>Speichern</Button>
              </form>
            </div>
          </Panel>
          <div className="stack">
            <Panel title="So wurde dein Wunsch verstanden">
              <div className="stack tight">
                <div className="chips">{result.intent.understood.map((u) => <span key={u} className="chip">{u}</span>)}</div>
                {result.intent.unknown.length > 0 && <Note tone="warn">Nicht zugeordnet: {result.intent.unknown.join(', ')}. Ergänze den Filter bei Bedarf über „Filter bearbeiten“.</Note>}
                <ul className="bullets">{result.explanation.map((e, i) => <li key={i} className="small">{e}</li>)}</ul>
              </div>
            </Panel>
            {result.recommendation && <RecCard rec={result.recommendation} compact />}
          </div>
        </div>
      )}
      <Panel title="Gespeicherte Suchprofile">
        <Query q={profiles}>
          {(list) => list.length ? (
            <ul className="list">
              {list.map((p) => (
                <li key={p.id} className="row between">
                  <span><strong>{p.name}</strong> <span className="xs faint">{fmtDate(p.updatedAt)} · {p.filter.groups.reduce((n, g) => n + g.filters.length, 0)} Stat-Filter · Liga {p.filter.league}</span>{p.filter.league !== boot.gameVersion.league && <> <Badge tone="warn">andere Liga</Badge></>}</span>
                  <span className="row tight">
                    <Button size="sm" onClick={async () => { const v = await run(api<TradeView>('/trade/link', { body: { filter: p.filter } })); if (v) { setView(v); setResult({ ...v, intent: { raw: p.requestText ?? p.name, understood: [`Gespeichertes Profil: ${p.name}`], unknown: [] } as unknown as C.TradeIntent, explanation: [p.requestText ? `Ursprünglicher Wunsch: „${p.requestText}“` : 'Aus einer Empfehlung gespeichert.'], recommendation: null }); setName(p.name); window.scrollTo({ top: 0, behavior: 'smooth' }); } }}>Öffnen</Button>
                    <Button size="sm" variant="ghost" iconOnly icon={<Trash2 />} onClick={async () => { if (await ask({ title: 'Suchprofil löschen?', text: <p>Das lässt sich nicht rückgängig machen.</p>, confirmLabel: 'Löschen' })) run(del.mutateAsync(p.id), 'Suchprofil gelöscht.'); }}>Suchprofil löschen</Button>
                  </span>
                </li>
              ))}
            </ul>
          ) : <Empty title="Noch keine Suchprofile">Erstelle einen Filter und speichere ihn – oder speichere eine Empfehlung aus dem Gear-Optimizer.</Empty>}
        </Query>
      </Panel>
    </Page>
  );
}
