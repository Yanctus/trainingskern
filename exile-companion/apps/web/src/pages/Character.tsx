// Mein Charakter: Stammdaten und Werte pflegen, importieren/aktualisieren, Screenshots, Export, weitere Charaktere.
import { useEffect, useState } from 'react';
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import { Download, Plus, Save, Trash2 } from 'lucide-react';
import type * as C from '@exile/core';
import { api, transport, useAct, useAnalysis, useAttachmentUrl, useCharQuery, type Analysis } from '../api.ts';
import { useApp } from '../App.tsx';
import { Badge, Button, Confirm, Dialog, Empty, Loading, Note, NumField, Page, Panel, Prov, Query, SelectField, Tabs, TextArea, TextField, Tip, fmtDate, useAsk, useRun, useToast } from '../ui.tsx';
import { LinkBtn } from '../game.tsx';
import { ConnectWays, ScreenshotUpload } from './Import.tsx';
import { NewCharacterForm } from './Welcome.tsx';

const STAT_ORDER: C.CoreStat[] = ['life', 'mana', 'energyShield', 'armour', 'evasion', 'spirit', 'str', 'dex', 'int', 'fireRes', 'coldRes', 'lightningRes', 'chaosRes'];
const MULT: [keyof C.CharacterState['multipliers'], string][] = [['lifeInc', 'increased maximum Life (%)'], ['manaInc', 'increased maximum Mana (%)'], ['energyShieldInc', 'increased maximum Energy Shield (%)'], ['armourInc', 'increased Armour (%)'], ['evasionInc', 'increased Evasion Rating (%)'], ['spiritInc', 'increased Spirit (%)']];
type StatForm = Record<string, { value: number | null; provenance: C.Provenance }>;

function SheetForm({ a }: { a: Analysis }) {
  const { boot, characterId } = useApp();
  const init = () => ({
    name: a.state.name, className: a.state.className, ascendancy: a.state.ascendancy, level: a.state.level as number | null, league: a.state.league,
    stats: Object.fromEntries(STAT_ORDER.map((k) => [k, { value: a.state.stats[k].value, provenance: a.state.stats[k].provenance }])) as StatForm,
    multipliers: { ...a.state.multipliers } as Record<string, number | null>,
    customStats: a.state.customStats.map((c) => ({ ...c })),
    treeNotes: a.state.tree?.notes ?? '',
  });
  const [f, setF] = useState(init);
  const [dirty, setDirty] = useState(false);
  useEffect(() => { if (!dirty) setF(init()); /* eslint-disable-next-line react-hooks/exhaustive-deps */ }, [a.meta.updatedAt]);
  const set = (patch: Partial<typeof f>) => { setF({ ...f, ...patch }); setDirty(true); };
  const run = useRun();
  const save = useAct(() => api(`/characters/${characterId}`, { method: 'PATCH', body: { sheet: { name: f.name, className: f.className, ascendancy: f.ascendancy, level: f.level ?? 1, league: f.league, stats: f.stats, multipliers: f.multipliers, customStats: f.customStats.filter((c) => c.label.trim()), tree: { ...(a.state.tree ?? { nodes: [] }), notes: f.treeNotes } } } }), { onDone: () => setDirty(false) });
  const toast = useToast();
  const nameError = !f.name.trim() ? 'Bitte einen Namen eintragen.' : null;
  const applyExtraction = (x: any) => {
    if (!x?.stats) return;
    const stats = { ...f.stats };
    let n = 0;
    for (const k of STAT_ORDER) if (typeof x.stats[k] === 'number') { stats[k] = { value: x.stats[k], provenance: 'estimated' }; n++; }
    set({ stats, ...(typeof x.stats.level === 'number' ? { level: x.stats.level } : {}) });
    toast(n ? `${n === 1 ? '1 Wert' : `${n} Werte`} aus dem Screenshot eingetragen (als geschätzt markiert). Bitte prüfen und speichern.` : 'Im Screenshot wurden keine Charakterwerte erkannt.', !n);
  };
  return (
    <form className="stack loose" onSubmit={(e) => { e.preventDefault(); if (!nameError) run(save.mutateAsync(), 'Charakter gespeichert. Der vorherige Stand liegt in der Historie.'); }}>
      <Panel title="Stammdaten">
        <div className="form-grid">
          <TextField label="Charaktername" value={f.name} onChange={(name) => set({ name })} error={nameError} required />
          <SelectField label="Klasse" value={f.className} onChange={(className) => set({ className, ascendancy: '' })} options={[{ value: '', label: '– wählen –' }, ...Object.keys(boot.classes).map((c) => ({ value: c, label: c })), ...(f.className && !boot.classes[f.className] ? [{ value: f.className, label: f.className }] : [])]} />
          <SelectField label="Ascendancy" value={f.ascendancy} onChange={(ascendancy) => set({ ascendancy })} options={[{ value: '', label: '– keine –' }, ...(boot.classes[f.className] ?? []).map((x) => ({ value: x, label: x })), ...(f.ascendancy && !(boot.classes[f.className] ?? []).includes(f.ascendancy) ? [{ value: f.ascendancy, label: f.ascendancy }] : [])]} />
          <NumField label="Level" value={f.level} min={1} max={100} onChange={(level) => set({ level })} />
          <TextField label="Liga" value={f.league} onChange={(league) => set({ league })} hint={`Aktuelle Liga laut Spieldaten: ${boot.gameVersion.league}`} />
        </div>
      </Panel>
      <Panel title="Charakterwerte" tip="Trage die Werte so ein, wie sie der Charakterbogen im Spiel zeigt. Resistenzen als ungedeckelten Gesamtwert, falls bekannt. Leere Felder gelten als unbekannt – es wird nichts geraten." actions={<ScreenshotUpload characterId={characterId} purpose="character" aiReady={boot.ai.configured && boot.ai.enabled} onExtract={applyExtraction} />}>
        <div className="stack">
          <div className="form-grid">
            {STAT_ORDER.map((k) => (
              <NumField key={k} label={boot.statLabels[k] ?? k} value={f.stats[k]!.value} onChange={(value) => set({ stats: { ...f.stats, [k]: { value, provenance: value == null ? 'unknown' : 'exact' } } })}
                hint={<Prov p={f.stats[k]!.value == null ? 'unknown' : f.stats[k]!.provenance} source={a.state.stats[k].source} />} />
            ))}
          </div>
          {!(boot.ai.configured && boot.ai.enabled) && <p className="xs faint">{transport.local ? 'Screenshots werden ohne Claude nur als Referenz gespeichert; mit Claude liest die App die Werte aus und trägt sie hier als „geschätzt“ ein.' : 'Screenshots werden ohne Claude-API-Schlüssel nur als Referenz gespeichert; mit Schlüssel liest die App die Werte aus und trägt sie hier als „geschätzt“ ein.'}</p>}
        </div>
      </Panel>
      <Panel title="Globale Multiplikatoren" tip="Summe aller „increased“-Boni aus Passivbaum und Ausrüstung. Damit rechnet die Tausch-Simulation flache Werte (z. B. +80 Life) korrekt hoch. Leer = unbekannt: Die Simulation zeigt dann nur den flachen Wert und markiert ihn als geschätzt.">
        <div className="form-grid">{MULT.map(([k, label]) => <NumField key={k} label={label} value={f.multipliers[k] ?? null} onChange={(v) => set({ multipliers: { ...f.multipliers, [k]: v } })} />)}</div>
      </Panel>
      <Panel title="Eigene Offensiv- und Defensivwerte" tip="Werte, die die App nicht berechnen kann (z. B. DPS laut Spiel oder Path of Building, Cast Speed, Crit, Block). Sie werden angezeigt und im Verlauf gespeichert, aber nie hochgerechnet." actions={<Button size="sm" icon={<Plus />} onClick={() => set({ customStats: [...f.customStats, { key: `c${Date.now()}`, label: '', value: 0, unit: '', category: 'offense', provenance: 'exact', source: 'manuell' }] })}>Wert hinzufügen</Button>}>
        <div className="stack tight">
          {f.customStats.map((c, i) => {
            const upd = (patch: Partial<C.CustomStat>) => set({ customStats: f.customStats.map((x, j) => (j === i ? { ...x, ...patch } : x)) });
            return (
              <div className="row tight nowrap bottom" key={c.key}>
                <div className="grow"><TextField label="Bezeichnung" value={c.label} onChange={(label) => upd({ label })} placeholder="z. B. Arc DPS (Path of Building)" /></div>
                <NumField label="Wert" value={c.value} onChange={(v) => upd({ value: v ?? 0 })} />
                <TextField label="Einheit" value={c.unit ?? ''} onChange={(unit) => upd({ unit })} placeholder="%, /s" />
                <SelectField label="Bereich" value={c.category} onChange={(category) => upd({ category })} options={[{ value: 'offense', label: 'Offensive' }, { value: 'defense', label: 'Defensive' }]} />
                <Button variant="ghost" iconOnly icon={<Trash2 />} onClick={() => set({ customStats: f.customStats.filter((_, j) => j !== i) })}>Wert entfernen</Button>
              </div>
            );
          })}
          {!f.customStats.length && <p className="small muted">Noch keine eigenen Werte.</p>}
        </div>
      </Panel>
      <Panel title="Passive Tree" tip="Aus einem Path-of-Building-Import werden die gewählten Knoten übernommen. Welche Punkte als Nächstes dran sind, zeigt die Seite Passive Tree." actions={<LinkBtn to="/passive-tree">Zum Passive Tree</LinkBtn>}>
        <div className="stack">
          <p className="small">{a.state.tree?.nodes?.length ? <><span className="num">{a.state.tree.nodes.length}</span> Knoten aus dem Import gespeichert{a.state.tree.treeVersion ? ` (Tree-Version ${a.state.tree.treeVersion})` : ''}.</> : 'Keine Knoten gespeichert – importiere einen Path-of-Building-Export, um den Baum zu hinterlegen.'}</p>
          <TextArea label="Notizen zum Passive Tree" rows={3} value={f.treeNotes} onChange={(treeNotes) => set({ treeNotes })} placeholder="z. B. nächste Knoten, geplante Umskillung" />
        </div>
      </Panel>
      <div className="form-actions">
        {dirty && <Badge tone="warn">Ungespeicherte Änderungen</Badge>}
        <Button disabled={!dirty} onClick={() => { setF(init()); setDirty(false); }}>Verwerfen</Button>
        <Button type="submit" variant="primary" icon={<Save />} busy={save.isPending} disabled={!dirty || !!nameError}>Speichern</Button>
      </div>
    </form>
  );
}

function Thumb({ id, filename }: { id: string; filename: string }) {
  const url = useAttachmentUrl(id);
  if (!url) return <Loading label="Bild wird geladen …" />;
  const img = <img src={url} alt={`Screenshot ${filename}`} className="thumb" />;
  return transport.local ? img : <a href={url} target="_blank" rel="noreferrer">{img}</a>;
}

function Attachments() {
  const { characterId } = useApp();
  const q = useCharQuery(characterId, 'attachments', () => api<any[]>(`/characters/${characterId}/attachments`));
  const run = useRun();
  const ask = useAsk();
  const del = useAct((id: string) => api(`/attachments/${id}`, { method: 'DELETE' }));
  return (
    <Query q={q}>
      {(list) => list.length ? (
        <ul className="grid auto">
          {list.map((x) => (
            <li key={x.id} className="panel">
              <div className="panel-body stack tight">
                <Thumb id={x.id} filename={x.filename} />
                <div className="row between"><span className="small">{x.filename}</span><Button variant="ghost" size="sm" iconOnly icon={<Trash2 />} onClick={async () => { if (await ask({ title: 'Screenshot löschen?', text: <p>Das lässt sich nicht rückgängig machen.</p>, confirmLabel: 'Löschen' })) run(del.mutateAsync(x.id), 'Screenshot gelöscht.'); }}>Screenshot löschen</Button></div>
                <span className="xs faint">{fmtDate(x.createdAt)} · {x.extraction ? <Tip text={x.extraction.summary}><span>ausgewertet</span></Tip> : 'als Referenz gespeichert'}</span>
              </div>
            </li>
          ))}
        </ul>
      ) : <Empty title="Noch keine Screenshots hochgeladen">Screenshots bleiben als Referenz bei deinem Charakter gespeichert.</Empty>}
    </Query>
  );
}

export function CharacterPage() {
  const { boot, characterId, character } = useApp();
  const q = useAnalysis(characterId);
  const [params, setParams] = useSearchParams();
  const [tab, setTab] = useState<'sheet' | 'import' | 'shots'>(params.get('import') ? 'import' : 'sheet');
  useEffect(() => { if (params.get('import')) { setTab('import'); setParams({}, { replace: true }); } }, [params, setParams]);
  // Ein irgendwo in der App eingefügter PoB-Code kommt hier an und öffnet die Änderungsprüfung.
  const loc = useLocation();
  const handedText = (loc.state as { importText?: string } | null)?.importText;
  const handed = handedText ? { text: handedText, n: loc.key } : undefined;
  useEffect(() => { if (handedText) setTab('import'); }, [handedText, loc.key]);
  const [creating, setCreating] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const nav = useNavigate();
  const run = useRun();
  const toast = useToast();
  const del = useAct(() => api(`/characters/${characterId}`, { method: 'DELETE' }), { refresh: 'all', onDone: () => { setDeleting(false); nav('/'); } });
  const exportJson = async () => {
    const data = await run(api(`/characters/${characterId}/export`));
    if (!data) return;
    const json = JSON.stringify(data, null, 2);
    const filename = `exile-companion-${character.name.replace(/[^\w-]+/g, '_')}.json`;
    // Die Browser-Ausgabe darf selbst keine Downloads auslösen: Sie speichert über die einbettende Seite oder kopiert in die Zwischenablage.
    if (transport.local) {
      const saved = transport.save ? await transport.save(filename, json) : 'unavailable';
      if (saved === 'saved') return toast('Export als JSON-Datei gespeichert.');
      if (saved === 'declined') return;
      return void navigator.clipboard.writeText(json).then(() => toast('Export als JSON in die Zwischenablage kopiert.'), () => toast('Der Export ließ sich weder speichern noch kopieren.', true));
    }
    const url = URL.createObjectURL(new Blob([json], { type: 'application/json' }));
    const el = document.createElement('a');
    el.href = url; el.download = filename; el.click();
    URL.revokeObjectURL(url);
  };
  return (
    <Page title="Mein Charakter" sub="Stammdaten und Werte pflegen, Importe prüfen und übernehmen. Jede Änderung wird als eigener Stand in der Historie abgelegt."
      actions={<><Button icon={<Download />} onClick={exportJson}>Export (JSON)</Button><Button icon={<Plus />} onClick={() => setCreating(true)}>Weiterer Charakter</Button><Button variant="danger" icon={<Trash2 />} onClick={() => setDeleting(true)}>Löschen</Button></>}>
      <div>
        <Tabs label="Bereich" value={tab} onChange={setTab} tabs={[{ id: 'sheet', label: 'Werte & Stammdaten' }, { id: 'import', label: 'Verbinden & aktualisieren' }, { id: 'shots', label: 'Screenshots' }]} />
        {tab === 'sheet' && <Query q={q}>{(a) => <SheetForm a={a} />}</Query>}
        {tab === 'import' && (
          <Panel title="So kommt dein Charakter in die App" tip="Was du hier einfügst oder lädst, wird mit dem gespeicherten Stand verglichen. Erst nach „Änderungen übernehmen“ wird gespeichert.">
            <ConnectWays boot={boot} characterId={characterId} initial={handed} />
          </Panel>
        )}
        {tab === 'shots' && (
          <Panel title="Screenshots" actions={<ScreenshotUpload characterId={characterId} purpose="character" aiReady={false} />}>
            <div className="stack"><Note>Screenshots dienen als Referenz. Die automatische Auswertung startest du im Reiter „Werte & Stammdaten“ (Charakterbogen) oder beim Eintragen eines Items – sie braucht {transport.local ? 'Claude' : 'einen Claude-API-Schlüssel'}, und ausgelesene Werte werden immer als geschätzt markiert.</Note><Attachments /></div>
          </Panel>
        )}
      </div>
      <Dialog open={creating} onClose={() => setCreating(false)} title="Weiteren Charakter anlegen"><NewCharacterForm boot={boot} onDone={() => { setCreating(false); nav('/charakter'); }} /></Dialog>
      <Confirm open={deleting} onClose={() => setDeleting(false)} title="Charakter löschen?" confirmLabel="Endgültig löschen" danger busy={del.isPending} onConfirm={() => run(del.mutateAsync(), 'Charakter gelöscht.')}>
        <p>„{character.name}“ wird mit Ausrüstung, Ziel-Builds, Historie, Budget und Chat-Verlauf gelöscht. Das lässt sich nicht rückgängig machen – exportiere den Charakter vorher, wenn du ihn behalten willst.</p>
      </Confirm>
    </Page>
  );
}
