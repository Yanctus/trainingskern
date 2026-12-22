// Ziel-Build: Builds verwalten (Import, Referenz-Link, von Hand), bearbeiten und je Slot mit der Ausrüstung vergleichen.
import { useEffect, useRef, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { BookOpenText, Check, ExternalLink, ImagePlus, Plus, Save, Trash2, X } from 'lucide-react';
import type * as C from '@exile/core';
import { resolveBuildLink } from '@exile/core/buildLinks';
import { api, transport, useAct, useAnalysis, type Analysis, type SlotComparison } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Confirm, Delta, Dialog, Empty, Note, NumField, Page, Panel, Prov, Query, SelectField, Tabs, TextArea, TextField, fmt, fmtDate, useRun, useToast } from '../ui.tsx';
import { DeltaTable, LinkBtn, itemTitle } from '../game.tsx';
import { ProgressList } from './Dashboard.tsx';
import { ScreenshotUpload, type BuildLinkRef } from './Import.tsx';

const STATUS: Record<string, { label: string; tone?: 'up' | 'warn' | 'down' }> = { match: { label: 'Ziel erreicht', tone: 'up' }, partial: { label: 'Teilweise', tone: 'warn' }, different: { label: 'Weicht ab', tone: 'down' }, missing: { label: 'Slot leer', tone: 'down' }, 'no-target': { label: 'Kein Ziel hinterlegt' } };
const SOURCE: Record<string, string> = { pob: 'Path of Building', link: 'Referenz-Link', manual: 'Manuell', screenshot: 'Screenshot', guide: 'Aus Guide' };
const num = (n: number, one: string, many: string) => `${n} ${n === 1 ? one : many}`;

interface Draft { build: C.TargetBuild; method: 'rules' | 'claude'; model?: string; recognized: { items: number; mods: number; skills: number; supports: number; stats: number }; unrecognized: string[]; warnings: string[] }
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

function BuildEditor({ initial, buildId, draft, onClose }: { initial: C.TargetBuild; buildId?: string; draft?: Draft; onClose: () => void }) {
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
    <Dialog open onClose={onClose} title={buildId ? 'Ziel-Build bearbeiten' : draft ? 'Entwurf aus dem Guide prüfen' : 'Ziel-Build anlegen'} wide
      footer={<><Button onClick={onClose}>Abbrechen</Button><Button variant="primary" icon={<Save />} busy={save.isPending} onClick={() => { setTouched(true); if (b.name.trim()) run(save.mutateAsync(), 'Ziel-Build gespeichert.'); else setTab('base'); }}>Speichern</Button></>}>
      {draft && (
        <div className="stack tight gap-bottom">
          <Note tone="warn"><strong>Entwurf – noch nichts gespeichert.</strong> {draft.method === 'claude' ? 'Claude hat dein eingefügtes Material gelesen' : 'Die App hat deinen eingefügten Text nach festen Regeln gelesen'} und erkannt: {num(draft.recognized.items, 'Item', 'Items')}, {num(draft.recognized.mods, 'Modifikator', 'Modifikatoren')}, {num(draft.recognized.skills, 'Skill', 'Skills')}, {num(draft.recognized.supports, 'Support Gem', 'Support Gems')}, {num(draft.recognized.stats, 'Zielwert', 'Zielwerte')}. Prüfe die Reiter und speichere erst dann.</Note>
          {draft.warnings.map((w, i) => <Note key={i} tone="warn">{w}</Note>)}
          {draft.unrecognized.length > 0 && <details className="small"><summary>{draft.unrecognized.length === 1 ? '1 Zeile' : `${draft.unrecognized.length} Zeilen`} nicht zugeordnet – nichts davon wurde geraten</summary><ul className="bullets scroll-sm">{draft.unrecognized.map((l, i) => <li key={i} className="muted en" lang="en">{l}</li>)}</ul></details>}
        </div>
      )}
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

type GuideWay = 'pob' | 'text' | 'shots';
const MAX_SHOTS = 3;
async function toBase64(f: File): Promise<string> {
  const buf = new Uint8Array(await f.arrayBuffer());
  let bin = '';
  for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode(...buf.subarray(i, i + 0x8000));
  return btoa(bin);
}

/**
 * Ziel-Build aus einem Guide übernehmen. Die App ruft die Guide-Seite nicht ab: Der Link bleibt Referenz,
 * den Inhalt bringt der Benutzer selbst mit – als PoB-Code, als kopierten Text oder (mit Claude) als Screenshots.
 */
function GuideDialog({ aiReady, onClose, onDraft }: { aiReady: boolean; onClose: () => void; onDraft: (d: Draft) => void }) {
  const { characterId } = useApp();
  const [way, setWay] = useState<GuideWay>('pob');
  const [link, setLink] = useState('');
  const [name, setName] = useState('');
  const [content, setContent] = useState('');
  const [text, setText] = useState('');
  const [shots, setShots] = useState<File[]>([]);
  const [result, setResult] = useState<{ buildId?: string; warnings: string[]; message?: string; link?: BuildLinkRef; via?: { site: string } } | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const run = useRun();
  const toast = useToast();
  const ref = link.trim() || undefined;
  // Namensvorschlag aus dem letzten Abschnitt des Links (z. B. …/builds/arc-stormweaver → „Arc Stormweaver“) – nur die Adresse, kein Abruf.
  const slug = /^https?:\/\//i.test(link.trim()) ? (link.trim().split(/[?#]/)[0]!.split('/').filter(Boolean).pop() ?? '') : '';
  const suggested = /[a-z]/i.test(slug) && !slug.includes('.') ? slug.replace(/%[0-9a-f]{2}/gi, ' ').split(/[-_]+/).filter(Boolean).map((w) => w[0]!.toUpperCase() + w.slice(1)).join(' ').slice(0, 80) : '';
  const buildName = name.trim() || suggested || undefined;
  const buildLink = content.trim() ? null : resolveBuildLink(link);
  const linkError = link.trim() && !/^https?:\/\/\S+$/i.test(link.trim()) ? 'Bitte eine vollständige Adresse eintragen (https://…).' : null;
  const imp = useAct(() => api(`/characters/${characterId}/builds/import`, { body: { content: content.trim() || link.trim(), name: buildName, sourceRef: content.trim() ? ref : undefined } }), { onDone: (r) => { setResult(r); if (r.buildId) toast(r.via ? `Ziel-Build von ${r.via.site} importiert.` : content.trim() ? 'Ziel-Build importiert.' : 'Link als Referenz gespeichert.'); if (r.buildId && !r.warnings.length) onClose(); } });
  const draft = useAct(async (useAi: boolean) => {
    if (shots.some((f) => f.size > 8 * 1024 * 1024)) throw new Error('Ein Bild ist größer als 8 MB.');
    const images = useAi && way === 'shots' ? await Promise.all(shots.map(async (f) => ({ mime: f.type, dataBase64: await toBase64(f) }))) : [];
    return api<Draft>(`/characters/${characterId}/builds/draft`, { body: { text: way === 'shots' ? '' : text, name: buildName, sourceRef: ref, useAi, images } });
  }, { refresh: 'none', onDone: onDraft });
  const steps: Record<GuideWay, string[]> = {
    pob: ['Suche im Guide nach einem Knopf oder Link wie „Path of Building“, „PoB“ oder „Export“.', 'Kopiere den Code (eine lange Zeichenkette) oder den Build-Link dahinter, z. B. poe.ninja/poe2/pob/….', 'Füge ihn unten ein. Das ist der genaueste Weg: Items, Skills, Werte und Passive Tree kommen vollständig mit. „Importieren“ speichert den Ziel-Build sofort und macht ihn zum aktiven Ziel.'],
    text: ['Markiere im Guide die Abschnitte zu Ausrüstung und Skills und kopiere sie (Strg+C).', 'Füge den Text unten ein – am besten eine Zeile je Slot, Item, Modifikator oder Skill.', 'Die App gleicht jede Zeile mit den Spieldaten ab und öffnet einen Entwurf, den du prüfst und speicherst.'],
    shots: ['Mache Screenshots der Guide-Abschnitte zu Ausrüstung und Skills (höchstens drei Bilder).', 'Claude liest sie aus; die App prüft alle Namen gegen die Spieldaten.', 'Du erhältst einen Entwurf, den du prüfst und speicherst. Nichts wird ungeprüft übernommen.'],
  };
  const busy = imp.isPending || draft.isPending;
  return (
    <Dialog open onClose={onClose} title="Ziel-Build aus einem Guide übernehmen" wide
      footer={<>
        <Button onClick={onClose}>{result?.buildId ? 'Schließen' : 'Abbrechen'}</Button>
        {way === 'pob' && <Button variant="primary" busy={imp.isPending} disabled={busy || !!linkError || !(content.trim() || link.trim()) || !!result?.buildId} onClick={() => run(imp.mutateAsync())}>{content.trim() || buildLink ? 'Importieren' : 'Nur Link als Referenz speichern'}</Button>}
        {way === 'text' && aiReady && <Button busy={draft.isPending && draft.variables === true} disabled={busy || !!linkError || !text.trim()} onClick={() => run(draft.mutateAsync(true))}>Mit Claude auslesen</Button>}
        {way === 'text' && <Button variant="primary" busy={draft.isPending && draft.variables === false} disabled={busy || !!linkError || !text.trim()} onClick={() => run(draft.mutateAsync(false))}>Entwurf erstellen</Button>}
        {way === 'shots' && <Button variant="primary" busy={draft.isPending} disabled={busy || !!linkError || !shots.length || !aiReady} onClick={() => run(draft.mutateAsync(true))}>Mit Claude auslesen</Button>}
      </>}>
      <div className="stack">
        <Note>Build-Links (z. B. von poe.ninja, pobb.in oder Maxroll) löst die App auf: Sie holt den Code über die Adresse, die auch Path of Building nutzt. Guide-Seiten wie Mobalytics ruft sie nicht ab – dort bringst du den Inhalt selbst mit, der Link bleibt als Referenz am Build.</Note>
        <div className="form-grid wide">
          <TextField label="Link zum Guide (optional)" value={link} onChange={(v) => { setLink(v); setResult(null); }} placeholder="https://…" error={linkError} hint={buildLink ? (way === 'pob' ? `Build-Link von ${buildLink.site} erkannt – „Importieren“ holt den Code dahinter.` : `Build-Link von ${buildLink.site} erkannt – den Code dahinter holt die App im Reiter „PoB-Code aus dem Guide“.`) : 'Guide-Seiten werden nur als Referenz gespeichert, nie abgerufen.'} />
          <TextField label="Name des Ziel-Builds (optional)" value={name} onChange={setName} placeholder={suggested || undefined} hint={suggested && !name.trim() ? 'Vorschlag aus dem Link – du kannst ihn überschreiben.' : undefined} />
        </div>
        <Tabs label="Woher der Inhalt kommt" value={way} onChange={(w) => { setWay(w); setResult(null); }} tabs={[{ id: 'pob', label: 'PoB-Code aus dem Guide' }, { id: 'text', label: 'Text aus dem Guide' }, { id: 'shots', label: 'Screenshots' }]} />
        <ol className="howto">{steps[way].map((t, i) => <li key={i}><span className="step-mark" aria-hidden>{i + 1}</span><span>{t}</span></li>)}</ol>
        {way === 'pob' && <TextArea label="Path-of-Building-Code, Build-Link oder PoB-XML" mono rows={6} value={content} onChange={(v) => { setContent(v); setResult(null); }} hint="Bietet der Guide keinen PoB-Code an, nimm den Reiter „Text aus dem Guide“." />}
        {way === 'text' && <TextArea label="Kopierter Text aus dem Guide" mono rows={10} value={text} onChange={setText} placeholder={'Helmet\nSkycrown Tiara\n+90 to maximum Life\n+35% to Lightning Resistance\n\nArc - Elemental Focus - Controlled Destruction\n\nMaximum Life: 2,400'} hint={aiReady ? '„Entwurf erstellen“ arbeitet nach festen Regeln und ohne Claude. „Mit Claude auslesen“ kommt auch mit Fließtext zurecht.' : 'Die App erkennt Slots, Unique-Namen, Basistypen, Modifikatoren, Skill- und Support-Gems. Fließtext bleibt unberührt und wird dir als „nicht zugeordnet“ gezeigt.'} />}
        {way === 'shots' && (
          aiReady ? (
            <div className="stack tight">
              <input ref={fileRef} type="file" accept="image/png,image/jpeg,image/webp,image/gif" multiple hidden onChange={(e) => { setShots([...shots, ...Array.from(e.target.files ?? [])].slice(0, MAX_SHOTS)); e.target.value = ''; }} />
              <div className="row tight"><Button icon={<ImagePlus />} disabled={shots.length >= MAX_SHOTS} onClick={() => fileRef.current?.click()}>Screenshots wählen</Button><span className="xs faint">{shots.length} von {MAX_SHOTS} gewählt · PNG, JPEG, WebP oder GIF, je höchstens 8 MB</span></div>
              {shots.length > 0 && <ul className="chips">{shots.map((f, i) => <li key={i} className="chip">{f.name}<Button variant="ghost" size="sm" iconOnly icon={<X />} onClick={() => setShots(shots.filter((_, j) => j !== i))}>{f.name} entfernen</Button></li>)}</ul>}
            </div>
          ) : <Note tone="warn">Screenshots lassen sich nur mit Claude auslesen{transport.local ? ', und Claude ist in dieser Ansicht gerade nicht verfügbar' : ' – hinterlege dazu einen API-Schlüssel unter Einstellungen → KI-Assistent'}. Ohne Claude funktioniert der Reiter „Text aus dem Guide“.</Note>
        )}
        {result?.message && <Note tone="warn">{result.message}</Note>}
        {result?.link && <div className="row tight"><a className="btn" href={result.link.rawUrl} target="_blank" rel="noreferrer noopener"><ExternalLink />Code bei {result.link.site} öffnen</a><code className="en small">{result.link.rawUrl}</code></div>}
        {result?.buildId && <Note tone="ok">Ziel-Build gespeichert und aktiviert.</Note>}
        {result?.warnings.map((w, i) => <Note key={i} tone="warn">{w}</Note>)}
      </div>
    </Dialog>
  );
}

function Builds({ a }: { a: Analysis }) {
  const { characterId, boot } = useApp();
  const [edit, setEdit] = useState<{ build: C.TargetBuild; id?: string; draft?: Draft } | null>(null);
  const [importing, setImporting] = useState(false);
  const aiReady = boot.ai.configured && boot.ai.enabled;
  // Aus der Befehlssuche oder vom Dashboard: Dialog gleich öffnen.
  const loc = useLocation();
  const nav = useNavigate();
  useEffect(() => { if ((loc.state as { guide?: boolean } | null)?.guide) { setImporting(true); nav(loc.pathname, { replace: true, state: null }); } }, [loc, nav]);
  const [del, setDel] = useState<{ id: string; name: string } | null>(null);
  const run = useRun();
  const activate = useAct((id: string | null) => api(`/characters/${characterId}`, { method: 'PATCH', body: { activeBuildId: id } }));
  const remove = useAct((id: string) => api(`/builds/${id}`, { method: 'DELETE' }), { onDone: () => setDel(null) });
  const fromCurrent = useAct(() => api(`/characters/${characterId}/builds/from-current`, { body: {} }));
  return (
    <Panel title="Gespeicherte Ziel-Builds" actions={<><Button size="sm" variant="primary" icon={<BookOpenText />} onClick={() => setImporting(true)}>Aus Guide übernehmen</Button><Button size="sm" icon={<Plus />} onClick={() => setEdit({ build: emptyBuild() })}>Von Hand anlegen</Button><Button size="sm" busy={fromCurrent.isPending} onClick={() => run(fromCurrent.mutateAsync(), 'Aktueller Stand als Ziel-Build gespeichert.')}>Aus aktuellem Stand</Button>{a.target && <ScreenshotUpload characterId={characterId} purpose="build" buildId={a.target.id} aiReady={false} />}</>}>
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
      ) : <Empty title="Noch kein Ziel-Build" action={<Button variant="primary" icon={<BookOpenText />} onClick={() => setImporting(true)}>Aus Guide übernehmen</Button>}>Übernimm einen Build aus einem Guide – per PoB-Code oder mit kopiertem Text –, oder lege Zielwerte von Hand an.</Empty>}
      {a.builds.length > 0 && <p className="xs faint">Zum Bearbeiten den Build zuerst aktivieren. Screenshots werden dem aktiven Build als Referenz zugeordnet ({boot.ai.configured ? 'ohne automatische Auswertung' : 'keine automatische Auswertung'}).</p>}
      {edit && <BuildEditor initial={edit.build} buildId={edit.id} draft={edit.draft} onClose={() => setEdit(null)} />}
      {importing && <GuideDialog aiReady={aiReady} onClose={() => setImporting(false)} onDraft={(d) => { setImporting(false); setEdit({ build: d.build, draft: d }); }} />}
      <Confirm open={!!del} onClose={() => setDel(null)} title="Ziel-Build löschen?" confirmLabel="Löschen" danger busy={remove.isPending} onConfirm={() => del && run(remove.mutateAsync(del.id), 'Ziel-Build gelöscht.')}><p>„{del?.name}“ wird gelöscht. Empfehlungen und Fortschritt richten sich danach nur noch nach den allgemeinen Kriterien.</p></Confirm>
    </Panel>
  );
}

const TYPE_FROM: Record<string, string> = { skill: 'vom Skill', weapon: 'von der Waffe', build: 'im Build hinzugefügt' };

/** Was beim Schaden des Builds wirkt – abgelesen aus Hauptskill, Passive Tree und Items. Grundlage der Sortierung „Schaden“ im Item-Vergleich. */
export function BuildProfilePanel({ profile }: { profile: C.BuildProfile }) {
  const evidence = (d: C.ProfileDriver) => [d.treeNodes ? `${fmt(d.treeNodes)} Knoten im Passive Tree` : '', d.items ? num(d.items, 'Item', 'Items') : ''].filter(Boolean).join(' · ');
  const used = profile.drivers.filter((d) => d.treeNodes || d.items);
  const rest = profile.drivers.filter((d) => !d.treeNodes && !d.items);
  const more = profile.ignored.length - 6;
  return (
    <Panel title="So funktioniert der Build" tip="Die App liest aus Hauptskill, Passive Tree und Items ab, welche Schadenswerte für den Build überhaupt wirken. Im Item-Vergleich sortiert das Ziel „Schaden“ danach. Wie stark ein Wert wirkt, rechnet nur Path of Building." actions={<LinkBtn to="/vergleich">Zum Item-Vergleich</LinkBtn>}>
      {!profile.usable ? (
        <div className="stack tight">
          <Note tone="warn">{profile.notes[0] ?? 'Für diesen Build lässt sich nicht ablesen, welche Schadenswerte wirken.'}</Note>
          <p className="small muted">Markiere unter <Link to="/skills">Skills & Support Gems</Link> deinen Hauptskill oder lade einen Ziel-Build mit Skills – dann leitet die App die Regeln daraus ab.</p>
        </div>
      ) : (
        <div className="stack">
          <div className="row tight">
            <Badge tone="gold"><span className="en" lang="en">{profile.mainSkill!.name}</span></Badge>
            <Badge><span className="en" lang="en">{profile.kindLabel}</span></Badge>
            {profile.damageTypes.map((t) => <Badge key={t.type}><span className="en" lang="en">{t.label}</span> ({TYPE_FROM[t.from]})</Badge>)}
            <Badge>{profile.basis === 'target' ? 'aus dem Ziel-Build' : 'aus deinem Charakter'}</Badge>
          </div>
          {profile.mainSkill!.supports.length > 0 && <p className="small muted">Support Gems: <span className="en" lang="en">{profile.mainSkill!.supports.join(' · ')}</span></p>}
          <div className="grid c2">
            <div className="stack tight">
              <div className="item-section-title">Das wirkt auf deinen Schaden</div>
              {used.length > 0 && <ul className="bullets up">{used.map((d) => <li key={d.key}><strong className="en" lang="en">{d.label}</strong>{d.applies === 'partial' ? ' (zählt halb)' : ''}<div className="xs muted">{d.why} · im Build: {evidence(d)}</div></li>)}</ul>}
              {rest.length > 0 && <details className="small"><summary>{used.length ? `${num(rest.length, 'weiterer Wert, der wirken würde', 'weitere Werte, die wirken würden')} – der Build nutzt ${rest.length === 1 ? 'ihn' : 'sie'} bisher nicht` : num(rest.length, 'Wert, der wirkt', 'Werte, die wirken')}</summary><ul className="bullets">{rest.map((d) => <li key={d.key}><span className="en" lang="en">{d.label}</span>{d.applies === 'partial' ? ' (zählt halb)' : ''} <span className="xs muted">– {d.why}</span></li>)}</ul></details>}
            </div>
            <div className="stack tight">
              <div className="item-section-title">Das bringt dem Build nichts</div>
              <ul className="bullets down">{profile.ignored.slice(0, 6).map((d) => <li key={d.key}><span className="en" lang="en">{d.label}</span><div className="xs muted">{d.why}</div></li>)}</ul>
              {more > 0 && <details className="small"><summary>{num(more, 'weiterer', 'weitere')}</summary><ul className="bullets down">{profile.ignored.slice(6).map((d) => <li key={d.key}><span className="en" lang="en">{d.label}</span> <span className="xs muted">– {d.why}</span></li>)}</ul></details>}
            </div>
          </div>
          {profile.notes.map((n) => <Note key={n}>{n}</Note>)}
        </div>
      )}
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
            {!a.target && <BuildProfilePanel profile={a.buildProfile} />}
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
                <BuildProfilePanel profile={a.buildProfile} />
                <Panel title="Vergleich je Slot" flush>
                  <ul className="list">{a.comparison.filter((c) => c.status !== 'no-target' || c.current).map((c) => <SlotRow key={c.slot} c={c} />)}</ul>
                </Panel>
                <Panel title="Skills, Support Gems, Passive Tree und Ascendancy" actions={<><LinkBtn to="/skills">Zu Skills & Support Gems</LinkBtn><LinkBtn to="/passive-tree">Zum Passive Tree</LinkBtn></>}>
                  <div className="stack tight">
                    {a.target.build.skills.length ? <ul className="bullets">{a.target.build.skills.map((s) => <li key={s.id}><strong className="en" lang="en">{s.name}</strong> <span className="muted">Level {s.level}</span>{s.supports.length ? <span className="en small"> – {s.supports.map((g) => g.name).join(' · ')}</span> : null}</li>)}</ul> : <p className="small muted">Keine Skills im Ziel-Build hinterlegt.</p>}
                    <p className="small muted">{a.target.build.tree?.nodes?.length ? (a.passives ? `Passive Tree: ${a.passives.stages.at(-1)!.allocated} von ${a.passives.stages.at(-1)!.total} Punkten des Ziel-Builds vergeben.` : `Passive Tree: ${a.target.build.tree.nodes.length} Knoten gespeichert (aus dem Import).`) : 'Passive Tree: keine Knoten hinterlegt – Hinweise dazu stehen in den Notizen des Builds.'}</p>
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
