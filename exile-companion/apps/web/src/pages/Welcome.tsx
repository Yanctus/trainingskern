// Startseite ohne Charakter: Demo laden, importieren oder von Hand anlegen.
import { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { ArrowRight, Download, FlaskConical, UserPlus } from 'lucide-react';
import { api, useAct, type Bootstrap } from '../api.ts';
import { Button, Panel, SelectField, NumField, TextField, useRun } from '../ui.tsx';
import { SkySigil } from '../sky.tsx';
import { ConnectWays } from './Import.tsx';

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
  // Ein vor dem ersten Charakter eingefügter PoB-Code landet im Verbinden-Bereich und wird dort geprüft.
  const loc = useLocation();
  const handedText = (loc.state as { importText?: string } | null)?.importText;
  const handed = handedText ? { text: handedText, n: loc.key } : undefined;
  useEffect(() => { if (handedText) go('import'); }, [handedText, loc.key]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <div className="stack loose page-body">
      <section className="hero">
        <div className="hero-copy">
          <div className="eyebrow">Begleiter für Path of Exile 2</div>
          <h1 aria-label="Dein Build, ehrlich durchgerechnet."><span className="word">Dein</span> <span className="word">Build,</span> <em className="word">ehrlich</em> <span className="word">durchgerechnet.</span></h1>
          <p className="page-sub">Exile Companion legt deinen Charakter neben deinen Ziel-Build, zeigt die Lücken bei Resistenzen, Attributen und Spirit – und bereitet die passende Trade-Suche vor.</p>
          <ul className="bullets">
            <li><strong>Berechnet, was sich belegen lässt.</strong> <span className="muted">Kein erfundener DPS, keine geratenen Prozentwerte.</span></li>
            <li><strong>Kennzeichnet jeden Wert.</strong> <span className="muted">Exakt, berechnet, geschätzt oder unbekannt – immer sichtbar.</span></li>
            <li><strong>Kauft und automatisiert nichts.</strong> <span className="muted">Deine Ausrüstung ändert sich erst nach deiner Bestätigung.</span></li>
          </ul>
        </div>
        <div className="hero-art"><SkySigil /></div>
      </section>
      <ol className="journey" aria-label="So arbeitest du mit der App">
        <li><span className="journey-no" aria-hidden>I</span><div><h2 className="journey-title">Charakter verbinden</h2><p className="small muted">Mit dem Code von poe.ninja oder aus Path of Building, mit kopierten Items aus dem Spiel, per Datei oder über dein Konto bei der offiziellen API.</p></div></li>
        <li><span className="journey-no" aria-hidden>II</span><div><h2 className="journey-title">Ziel-Build aus einem Guide übernehmen</h2><p className="small muted">PoB-Code des Guides einfügen – oder Ausrüstung und Skills aus dem Guide kopieren, die App erkennt sie.</p></div></li>
        <li><span className="journey-no" aria-hidden>III</span><div><h2 className="journey-title">Lücken schließen</h2><p className="small muted">Das Sternbild deiner Ausrüstung zeigt, welcher Slot als Nächstes dran ist, samt vorbereitetem Trade-Filter.</p></div></li>
      </ol>
      <div className="choices">
        <button type="button" className="choice primary" disabled={demo.isPending} onClick={() => run(demo.mutateAsync(), 'Demo-Charakter geladen.')}>
          <span className="choice-icon"><FlaskConical aria-hidden /></span>
          <span className="choice-title">Erst einmal ausprobieren</span>
          <span className="choice-text">Lädt einen klar gekennzeichneten Beispielcharakter (Stormweaver, Level 72) mit erfundener Ausrüstung. Jederzeit wieder entfernbar.</span>
          <span className="choice-go">Demo-Modus starten <ArrowRight aria-hidden /></span>
        </button>
        <button type="button" className="choice" onClick={() => go('import')}>
          <span className="choice-icon"><Download aria-hidden /></span>
          <span className="choice-title">Eigenen Charakter verbinden</span>
          <span className="choice-text">Über den Code von poe.ninja oder aus Path of Building, kopierte Items aus dem Spiel, eine Export-Datei oder dein Konto bei der offiziellen API.</span>
          <span className="choice-go">Zum Verbinden <ArrowRight aria-hidden /></span>
        </button>
        <button type="button" className="choice" onClick={() => go('anlegen')}>
          <span className="choice-icon"><UserPlus aria-hidden /></span>
          <span className="choice-title">Von Hand anlegen</span>
          <span className="choice-text">Name, Klasse und Level genügen. Werte und Ausrüstung trägst du danach Schritt für Schritt ein.</span>
          <span className="choice-go">Zum Formular <ArrowRight aria-hidden /></span>
        </button>
      </div>
      <div className="grid split">
        <div id="import"><Panel title="So kommt dein Charakter in die App"><ConnectWays boot={boot} onDone={() => nav('/')} initial={handed} /></Panel></div>
        <div id="anlegen"><Panel title="Von Hand anlegen"><NewCharacterForm boot={boot} onDone={() => nav('/charakter')} /></Panel></div>
      </div>
    </div>
  );
}
