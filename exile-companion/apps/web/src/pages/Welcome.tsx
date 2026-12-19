// Startseite ohne Charakter: Demo laden, importieren oder von Hand anlegen.
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { FlaskConical, UserPlus } from 'lucide-react';
import { api, useAct, type Bootstrap } from '../api.ts';
import { Button, Note, Panel, SelectField, NumField, TextField, useRun } from '../ui.tsx';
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
        <TextField label="Name" value={f.name} onChange={(name) => setF({ ...f, name })} error={nameError} required />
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
  return (
    <div className="stack loose">
      <section className="hero">
        <div className="stack">
          <h1>Dein Build, <em>ehrlich</em> durchgerechnet.</h1>
          <p className="page-sub">Exile Companion vergleicht deinen Charakter mit deinem Ziel-Build, findet die Lücken bei Resistenzen, Attributen und Spirit und bereitet passende Trade-Suchen vor. Berechnet wird, was sich belegen lässt – alles andere ist als geschätzt oder unbekannt gekennzeichnet.</p>
          <div className="row">
            <Button variant="primary" icon={<FlaskConical />} busy={demo.isPending} onClick={() => run(demo.mutateAsync(), 'Demo-Charakter geladen.')}>Demo-Modus starten</Button>
            <a className="btn" href="#import">Eigenen Charakter importieren</a>
          </div>
        </div>
        <Note>Der Demo-Modus lädt einen klar gekennzeichneten Beispielcharakter (Stormweaver, Level 72) mit erfundener Ausrüstung, damit du alle Funktionen ausprobieren kannst. Er lässt sich jederzeit entfernen.</Note>
      </section>
      <div className="grid split" id="import">
        <Panel title="Charakter importieren"><ImportPanel boot={boot} onDone={() => nav('/')} /></Panel>
        <div className="stack">
          <Panel title="Von Hand anlegen"><NewCharacterForm boot={boot} onDone={() => nav('/charakter')} /></Panel>
          <Panel title="Offizielle API"><ApiImport boot={boot} onDone={() => nav('/')} /></Panel>
        </div>
      </div>
    </div>
  );
}
