// Import: Text/Datei einfügen, prüfen (mit erkannter Änderung), dann übernehmen. Dazu offizielle API und Screenshots.
import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { ExternalLink, FileUp, ImageUp, RefreshCw } from 'lucide-react';
import { transport } from '../api.ts';
import type * as C from '@exile/core';
import { api, useAct, type Bootstrap } from '../api.ts';
import { Badge, Button, ErrorNote, Note, Panel, Segmented, Tabs, TextArea, fmtDate, useRun } from '../ui.tsx';
import { ItemSheet } from '../game.tsx';

interface ImportResult { kind: string; kindLabel: string; warnings: string[]; character?: C.CharacterState; items?: { item: C.Item; slot?: string }[]; diff?: C.StateDiff; applied: boolean; characterId?: string; message?: string; fetchedAt?: string; fromCache?: boolean; stale?: boolean; link?: BuildLinkRef; via?: { site: string; pageUrl: string; fetchedAt: string; fromCache: boolean } }
/** Build-Link, dessen Code die App nicht holen konnte: `rawUrl` ist die Adresse, unter der die Seite den Code bereitstellt. */
export interface BuildLinkRef { site: string; pageUrl: string; rawUrl: string }

export function DiffView({ diff }: { diff: C.StateDiff }) {
  if (!diff.hasChanges) return <Note>Keine Änderungen gegenüber dem gespeicherten Stand erkannt.</Note>;
  return (
    <div className="stack tight">
      <p className="small"><strong>{diff.summary}</strong></p>
      {diff.levelChange && <p className="small">Level {diff.levelChange.before} → {diff.levelChange.after}</p>}
      {diff.itemChanges.length > 0 && (
        <ul className="bullets">
          {diff.itemChanges.map((c) => (
            <li key={c.slot}>
              <strong>{c.slotLabel}:</strong>{' '}
              {c.type === 'added' && <>neu <span className="en up">{c.after?.name}</span></>}
              {c.type === 'removed' && <><span className="en down">{c.before?.name}</span> entfernt</>}
              {c.type === 'replaced' && <><span className="en" lang="en">{c.before?.name}</span> → <span className="en gold">{c.after?.name}</span></>}
              {c.type === 'modified' && <><span className="en" lang="en">{c.after?.name}</span> verändert</>}
              {c.modChanges.length > 0 && <span className="muted en xs"> ({c.modChanges.slice(0, 4).map((m) => `${m.change === 'added' ? '+' : m.change === 'removed' ? '−' : '~'} ${m.text}`).join(' · ')}{c.modChanges.length > 4 ? ' …' : ''})</span>}
            </li>
          ))}
        </ul>
      )}
      {diff.statChanges.length > 0 && <p className="small muted en">{diff.statChanges.map((s) => `${s.label}: ${s.before ?? '–'} → ${s.after ?? '–'}`).join(' · ')}</p>}
      {diff.skillChanges.length > 0 && <p className="small muted en">Skills: {diff.skillChanges.map((s) => `${s.name} (${s.change})`).join(' · ')}</p>}
    </div>
  );
}

function ResultView({ r }: { r: ImportResult }) {
  return (
    <div className="stack">
      <div className="row tight"><Badge tone="gold">Erkannt: {r.kindLabel}</Badge>{r.fetchedAt && <Badge>API-Stand: {fmtDate(r.fetchedAt)}{r.fromCache ? ' (Cache)' : ''}{r.stale ? ' · veraltet' : ''}</Badge>}{r.via && <Badge>Code-Stand {r.via.site}: {fmtDate(r.via.fetchedAt)}{r.via.fromCache ? ' (Cache)' : ''}</Badge>}</div>
      {r.message && <Note tone="warn">{r.message}</Note>}
      {r.link && <div className="row tight"><a className="btn" href={r.link.rawUrl} target="_blank" rel="noreferrer noopener"><ExternalLink />Code bei {r.link.site} öffnen</a><code className="en small">{r.link.rawUrl}</code></div>}
      {r.warnings.map((w, i) => <Note key={i} tone="warn">{w}</Note>)}
      {r.character && <p className="small">Charakter: <strong>{r.character.name}</strong> · Level {r.character.level} <span className="en" lang="en">{r.character.ascendancy || r.character.className}</span> · {r.character.items.length} Items · {r.character.skills.length} Skills</p>}
      {r.diff && <DiffView diff={r.diff} />}
      {r.items && r.items.length > 0 && !r.character && <div className="grid auto">{r.items.map((x, i) => <div className="panel" key={i}><div className="panel-body"><div className="item-slot">{x.slot ?? 'Slot unbestimmt'}</div><ItemSheet item={x.item} /></div></div>)}</div>}
    </div>
  );
}

/** Übergebener Text (z. B. ein irgendwo in der App eingefügter PoB-Code); `n` unterscheidet zwei Übergaben. */
export interface Handover { text: string; n: string }

export function ImportPanel({ boot, characterId, onDone, initial }: { boot: Bootstrap; characterId?: string; onDone?: (characterId: string) => void; initial?: Handover }) {
  const [content, setContent] = useState('');
  const [mode, setMode] = useState<'new' | 'update'>(characterId ? 'update' : 'new');
  const [preview, setPreview] = useState<ImportResult | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const run = useRun();
  const check = useAct((a: { dryRun: boolean; text?: string }) => api<ImportResult>('/import', { body: { content: a.text ?? content, mode, characterId: mode === 'update' ? characterId : undefined, dryRun: a.dryRun } }), { refresh: 'all' });
  const submit = async (dryRun: boolean, text?: string) => {
    const r = await run(check.mutateAsync({ dryRun, text }));
    if (!r) return;
    setPreview(r);
    if (r.applied && r.characterId) { setContent(''); onDone?.(r.characterId); }
  };
  // Ein übergebener Text wird eingetragen und sofort geprüft (nur Prüfung – gespeichert wird erst nach „übernehmen“).
  const handed = useRef('');
  useEffect(() => {
    if (!initial?.text || handed.current === initial.n) return;
    handed.current = initial.n;
    setContent(initial.text);
    setPreview(null);
    void submit(true, initial.text);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initial?.n]);
  const readFile = async (f: File | undefined) => {
    if (!f) return;
    if (f.size > 4_000_000) return void run(Promise.reject(new Error('Die Datei ist größer als 4 MB.')));
    setContent(await f.text());
    setPreview(null);
  };
  return (
    <div className="stack">
      {characterId && <Segmented label="Ziel des Imports" value={mode} onChange={(m) => { setMode(m); setPreview(null); }} options={[{ value: 'update', label: 'Aktiven Charakter aktualisieren' }, { value: 'new', label: 'Als neuen Charakter anlegen' }]} />}
      <TextArea label="Daten einfügen" mono rows={9} value={content} onChange={(v) => { setContent(v); setPreview(null); }} placeholder="Path-of-Building-Code oder Build-Link (z. B. poe.ninja/poe2/pob/…), PoB-XML, Item-Text aus dem Spiel (Strg+C, mehrere Items durch Leerzeile getrennt), Charakter-JSON der offiziellen API oder ein Exile-Companion-Export" hint="Das Format wird automatisch erkannt. Bei einem Build-Link (z. B. von poe.ninja, pobb.in oder Maxroll) holt die App den Code dahinter. Guide-Seiten wie Mobalytics ruft sie nicht ab." />
      <div className="row tight">
        <input ref={fileRef} type="file" accept=".json,.xml,.txt,application/json,text/plain,text/xml" hidden onChange={(e) => { readFile(e.target.files?.[0]); e.target.value = ''; }} />
        <Button icon={<FileUp />} onClick={() => fileRef.current?.click()}>Datei wählen (JSON, XML, TXT)</Button>
        <div className="grow" />
        <Button busy={check.isPending} disabled={!content.trim()} onClick={() => submit(true)}>Prüfen</Button>
        <Button variant="primary" busy={check.isPending} disabled={!content.trim() || !preview || preview.applied || !!preview.message} onClick={() => submit(false)}>{mode === 'update' ? 'Änderungen übernehmen' : 'Charakter anlegen'}</Button>
      </div>
      {!preview && content.trim() && <p className="xs faint">Erst prüfen: Du siehst, was erkannt wurde und was sich ändern würde, bevor etwas gespeichert wird.</p>}
      {preview && (preview.applied ? <Note tone="ok">Import übernommen. Der vorherige Stand bleibt in der Historie erhalten.</Note> : <ResultView r={preview} />)}
    </div>
  );
}

type Way = 'pob' | 'items' | 'account' | 'file';
const WAYS: { id: Way; label: string; steps: string[] }[] = [
  { id: 'pob', label: 'Code von poe.ninja', steps: ['Öffne deine Charakterseite auf poe.ninja und kopiere dort den PoB-Code. Oder erzeuge ihn in Path of Building (PoE2) unter „Import/Export Build“.', 'Füge den Code unten ein und klicke auf „Prüfen“ – oder drücke irgendwo in der App Strg+V. Statt des Codes geht auch der Build-Link (poe.ninja/poe2/pob/…): Die App holt den Code dann über die Adresse, die auch Path of Building nutzt.', 'Du siehst, was erkannt wurde und was sich ändern würde – übernommen werden Ausrüstung, Skills, Werte und Passive Tree. Lehnt die Seite den Abruf ab, bekommst du die Adresse zum Selbst-Öffnen.'] },
  { id: 'items', label: 'Items kopieren', steps: ['Halte im Spiel die Maus über ein Item und drücke Strg+C.', 'Füge den Text unten ein. Mehrere Items trennst du mit einer Leerzeile.', 'Nach „Prüfen“ siehst du je Item den erkannten Slot – erst dann wird gespeichert.'] },
  { id: 'account', label: 'Konto', steps: ['Die offizielle Path-of-Exile-API erlaubt den Zugriff nur über eine bei Grinding Gear Games registrierte Anwendung (OAuth).', 'Trage deine Client-ID unter Einstellungen → Offizielle API ein und melde dich dort bei Path of Exile an.', 'Danach lädst du hier deine Charaktere und aktualisierst sie mit einem Klick. Ein Passwort gibst du nie in der App ein.'] },
  { id: 'file', label: 'Datei', steps: ['Hast du einen Export dieser App oder ein Charakter-JSON der offiziellen API, wähle die Datei unten aus.', 'Das Format wird automatisch erkannt.', 'Nach „Prüfen“ siehst du, was sich gegenüber dem gespeicherten Stand ändern würde.'] },
];

/**
 * „So kommt dein Charakter in die App“: vier Wege, jeder mit seinen Schritten und dem passenden Eingabefeld.
 * Die App liest nichts aus dem Spiel aus – der Charakter kommt über einen dieser Wege. Abgerufen wird nur der Code hinter einem Build-Link.
 */
export function ConnectWays({ boot, characterId, onDone, initial }: { boot: Bootstrap; characterId?: string; onDone?: (characterId: string) => void; initial?: Handover }) {
  const [way, setWay] = useState<Way>(initial ? 'pob' : boot.poe.connected ? 'account' : 'pob');
  useEffect(() => { if (initial) setWay('pob'); }, [initial?.n]); // eslint-disable-line react-hooks/exhaustive-deps
  const w = WAYS.find((x) => x.id === way)!;
  return (
    <div className="stack">
      <Tabs label="Weg, den Charakter zu verbinden" value={way} onChange={setWay} tabs={WAYS.map((x) => ({ id: x.id, label: x.label }))} />
      <ol className="howto">{w.steps.map((t, i) => <li key={i}><span className="step-mark" aria-hidden>{i + 1}</span><span>{t}</span></li>)}</ol>
      {way === 'account'
        ? (transport.local ? <Note>In der Browser-Ausgabe ist die offizielle API nicht erreichbar. Nutze hier den Code von poe.ninja, einen Code aus Path of Building oder kopierte Items; das Verbinden des Kontos gibt es in der lokalen Installation.</Note> : <ApiImport boot={boot} characterId={characterId} onDone={onDone} />)
        : <ImportPanel boot={boot} characterId={characterId} onDone={onDone} initial={initial} />}
    </div>
  );
}

/** Import über die offizielle API (OAuth). */
export function ApiImport({ boot, characterId, onDone }: { boot: Bootstrap; characterId?: string; onDone?: (characterId: string) => void }) {
  const run = useRun();
  const [list, setList] = useState<{ data: { name: string; className: string; level: number; league: string }[]; fetchedAt: string; fromCache: boolean; stale: boolean } | null>(null);
  const [preview, setPreview] = useState<{ name: string; r: ImportResult } | null>(null);
  const load = useAct((force: boolean) => api(`/poe/characters${force ? '?force=1' : ''}`), { refresh: 'none', onDone: setList });
  const imp = useAct((v: { name: string; mode: 'new' | 'update'; dryRun: boolean }) => api<ImportResult>('/poe/characters/import', { body: { ...v, characterId: v.mode === 'update' ? characterId : undefined } }), { refresh: 'all' });
  if (!boot.poe.connected) {
    return <Note>Nicht verbunden. Die offizielle API verlangt eine bei Grinding Gear Games registrierte OAuth-Anwendung. Trage deine Client-ID unter <Link to="/einstellungen">Einstellungen → Offizielle API</Link> ein und verbinde dein Konto. Alle anderen Importwege funktionieren ohne API.</Note>;
  }
  const go = async (name: string, mode: 'new' | 'update', dryRun: boolean) => {
    const r = await run(imp.mutateAsync({ name, mode, dryRun }));
    if (!r) return;
    if (r.applied && r.characterId) { setPreview(null); onDone?.(r.characterId); } else setPreview({ name, r });
  };
  return (
    <div className="stack">
      <div className="row tight">
        <Badge tone="up">Verbunden{boot.poe.username ? `: ${boot.poe.username}` : ''}</Badge>
        <Button icon={<RefreshCw />} busy={load.isPending} onClick={() => run(load.mutateAsync(!!list))}>{list ? 'Liste neu laden' : 'Charaktere laden'}</Button>
        {list && <span className="xs faint">Stand: {fmtDate(list.fetchedAt)}{list.fromCache ? ' (aus dem Cache)' : ''}{list.stale ? ' · veraltet' : ''}</span>}
      </div>
      <ErrorNote error={load.error} />
      {list && (
        <ul className="panel list">
          {list.data.map((c) => (
            <li key={c.name} className="row between">
              <span><strong>{c.name}</strong> <span className="muted small en">Level {c.level} {c.className} · {c.league}</span></span>
              <span className="row tight">
                {characterId && <Button size="sm" busy={imp.isPending} onClick={() => go(c.name, 'update', true)}>Mit aktivem Charakter vergleichen</Button>}
                <Button size="sm" busy={imp.isPending} onClick={() => go(c.name, 'new', false)}>Als neuen Charakter importieren</Button>
              </span>
            </li>
          ))}
          {!list.data.length && <li className="muted">Keine PoE2-Charaktere gefunden.</li>}
        </ul>
      )}
      {preview && <Panel title={`Vorschau: ${preview.name}`} actions={<Button variant="primary" size="sm" busy={imp.isPending} onClick={() => go(preview.name, 'update', false)}>Änderungen übernehmen</Button>}><ResultView r={preview.r} /></Panel>}
    </div>
  );
}

/** Screenshot hochladen; mit Claude-Schlüssel auslesen, sonst als Referenz behalten. */
export function ScreenshotUpload({ characterId, purpose, buildId, aiReady, onExtract }: { characterId: string; purpose: 'character' | 'item' | 'build' | 'skills'; buildId?: string; aiReady: boolean; onExtract?: (x: any) => void }) {
  const ref = useRef<HTMLInputElement>(null);
  const run = useRun();
  const up = useAct(async (f: File) => {
    if (f.size > 8 * 1024 * 1024) throw new Error('Das Bild ist größer als 8 MB.');
    const buf = new Uint8Array(await f.arrayBuffer());
    let bin = '';
    for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode(...buf.subarray(i, i + 0x8000));
    const att = await api('/characters/' + characterId + '/attachments', { body: { filename: f.name, mime: f.type, dataBase64: btoa(bin), purpose, buildId } });
    if (!aiReady) return { att, extraction: null };
    return { att, extraction: await api(`/attachments/${att.id}/extract`, { method: 'POST' }) };
  });
  return (
    <>
      <input ref={ref} type="file" accept="image/png,image/jpeg,image/webp,image/gif" hidden onChange={async (e) => {
        const f = e.target.files?.[0];
        e.target.value = '';
        if (!f) return;
        const r = await run(up.mutateAsync(f), aiReady ? 'Screenshot ausgewertet – bitte Werte prüfen.' : 'Screenshot als Referenz gespeichert.');
        if (r?.extraction) onExtract?.(r.extraction);
      }} />
      <Button icon={<ImageUp />} busy={up.isPending} onClick={() => ref.current?.click()}>Screenshot hochladen</Button>
    </>
  );
}
