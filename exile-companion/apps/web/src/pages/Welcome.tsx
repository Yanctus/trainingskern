// Startseite ohne Charakter: Demo laden, importieren oder von Hand anlegen.
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, Download, FlaskConical, UserPlus } from 'lucide-react';
import { api, useAct, type Bootstrap } from '../api.ts';
import { Button, Panel, SelectField, NumField, TextField, useRun } from '../ui.tsx';
import { Sigil } from '../App.tsx';
import { ApiImport, ImportPanel } from './Import.tsx';

export function NewCharacterForm({ boot, onDone }: { boot: Bootstrap; onDone?: () => void }) {
  const [f, setF] = useState({ name: '', className: '', ascendancy: '', level: 1 as number | null });
  const [touched, setTouched] = useState(false);
  const run = useRun();
  const create = useAct(() => api('/characters', { body: { ...f, level: f.level ?? 1 } }), { refresh: 'all', onDone });
  const nameError = touched && !f.name.trim() ? 'Bitte einen Namen eintragen.' : null;
  return (
    <form className="stack" onSubmit={(e) => { e.preventDefault(); setTouched(true); if (f.name.trim()) run(create.mutateAsync(), 'Charakter angelegt.'); }}>
      <div className="form-grid">
        <TextField label="Name" value={f.name} onChange={(name) => setF({ ...f, name })} error={nameError} />
        <SelectField label="Klasse" value={f.className} onChange={(className) => setF({ ...f, className, ascendancy: '' })} options={[{ value: '', label: '– wählen –' }, ...Object.keys(boot.classes).map((c) => ({ value: c, label: c }))]} />
        <SelectField label="Ascendancy" value={f.ascendancy} onChange={(ascendancy) => setF({ ...f, ascendancy })} options={[{ value: '', label: '– keine –' }, ...(boot.classes[f.className] ?? []).map((a) => ({ value: a, label: a }))]} />
        <NumField label="Level" value={f.level} min={1} max={100} onChange={(level) => setF({ ...f, level })} />
      </div>
      <div className="form-actions"><Button type="submit" variant="primary" icon={<UserPlus />} busy={create.isPending}>Charakter anlegen</Button></div>
    </form>
  );
}

export function Welcome({ boot }: { boot: Bootstrap }) {
  const nav = useNavigate();
  const run = useRun();
  const demo = useAct(() => api('/demo/load', { method: 'POST' }), { refresh: 'all', onDone: () => nav('/') });
  useEffect(() => { document.title = 'Exile Companion'; }, []);
  const go = (id: string) => { const el = document.getElementById(id); el?.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' }); el?.querySelector<HTMLElement>('input, textarea, select, button')?.focus({ preventScroll: true }); };
  return (
    <div className="stack loose page-body">
      <section className="hero">
        <Sigil className="sigil" />
        <div>
          <div className="eyebrow">Begleiter für Path of Exile 2</div>
          <h1>Dein Build, <em>ehrlich</em> durchgerechnet.</h1>
          <p className="page-sub">Exile Companion vergleicht deinen Charakter mit deinem Ziel-Build, zeigt die Lücken bei Resistenzen, Attributen und Spirit und bereitet passende Trade-Suchen vor.</p>
        </div>
        <ul className="bullets">
          <li><strong>Berechnet, was sich belegen lässt.</strong> <span className="muted">Kein erfundener DPS, keine geratenen Prozentwerte.</span></li>
          <li><strong>Kennzeichnet jeden Wert.</strong> <span className="muted">Exakt, berechnet, geschätzt oder unbekannt – immer sichtbar.</span></li>
          <li><strong>Kauft und automatisiert nichts.</strong> <span className="muted">Deine Ausrüstung ändert sich erst nach deiner Bestätigung.</span></li>
        </ul>
      </section>
      <div className="choices">
        <button type="button" className="choice primary" disabled={demo.isPending} onClick={() => run(demo.mutateAsync(), 'Demo-Charakter geladen.')}>
          <span className="choice-icon"><FlaskConical aria-hidden /></span>
          <span className="choice-title">Erst einmal ausprobieren</span>
          <span className="choice-text">Lädt einen klar gekennzeichneten Beispielcharakter (Stormweaver, Level 72) mit erfundener Ausrüstung. Jederzeit wieder entfernbar.</span>
          <span className="choice-go">Demo-Modus starten <ArrowRight aria-hidden /></span>
        </button>
        <button type="button" className="choice" onClick={() => go('import')}>
          <span className="choice-icon"><Download aria-hidden /></span>
          <span className="choice-title">Eigenen Charakter importieren</span>
          <span className="choice-text">Aus einer Export-Datei, einem Screenshot des Charakterbogens oder aus kopierten Item-Texten.</span>
          <span className="choice-go">Zum Import <ArrowRight aria-hidden /></span>
        </button>
        <button type="button" className="choice" onClick={() => go('anlegen')}>
          <span className="choice-icon"><UserPlus aria-hidden /></span>
          <span className="choice-title">Von Hand anlegen</span>
          <span className="choice-text">Name, Klasse und Level genügen. Werte und Ausrüstung trägst du danach Schritt für Schritt ein.</span>
          <span className="choice-go">Zum Formular <ArrowRight aria-hidden /></span>
        </button>
      </div>
      <div className="grid split">
        <div id="import"><Panel title="Charakter importieren"><ImportPanel boot={boot} onDone={() => nav('/')} /></Panel></div>
        <div className="stack">
          <div id="anlegen"><Panel title="Von Hand anlegen"><NewCharacterForm boot={boot} onDone={() => nav('/charakter')} /></Panel></div>
          <Panel title="Offizielle API"><ApiImport boot={boot} onDone={() => nav('/')} /></Panel>
        </div>
      </div>
    </div>
  );
}
