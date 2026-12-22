// Gemeinsame Bausteine der Oberfläche. Seiten setzen sich ausschließlich aus diesen Teilen zusammen.
import { Component, createContext, useCallback, useContext, useEffect, useId, useRef, useState, type ButtonHTMLAttributes, type KeyboardEvent, type ReactNode } from 'react';
import { AlertTriangle, ArrowDown, ArrowUp, Calculator, Check, CircleHelp, Clock, Info, Minus, PencilLine, X, XCircle } from 'lucide-react';
import { useLocation } from 'react-router-dom';
import type { Provenance } from '@exile/core';
import { groupOf } from './nav.tsx';
import { useCountUp } from './fx.tsx';

// ---------------------------------------------------------------- Formatierung
const nf = new Intl.NumberFormat('de-DE', { maximumFractionDigits: 2 });
export const fmt = (n: number | null | undefined, unit = '') => (n == null ? '–' : `${nf.format(n)}${unit}`);
export const signed = (n: number, unit = '') => `${n > 0 ? '+' : n < 0 ? '−' : '±'}${nf.format(Math.abs(n))}${unit}`;
const df = new Intl.DateTimeFormat('de-DE', { dateStyle: 'medium', timeStyle: 'short' });
export const fmtDate = (iso: string | null | undefined) => (iso ? df.format(new Date(iso)) : '–');
export function ago(iso: string | null | undefined): string {
  if (!iso) return 'nie';
  const min = Math.round((Date.now() - new Date(iso).getTime()) / 60_000);
  if (min < 1) return 'gerade eben';
  if (min < 60) return `vor ${min} Min.`;
  if (min < 48 * 60) return `vor ${Math.round(min / 60)} Std.`;
  return `vor ${Math.round(min / 1440)} Tagen`;
}
export const CURRENCY_LABEL: Record<string, string> = { divine: 'Divine', exalted: 'Exalted', chaos: 'Chaos' };
export const currency = (c: string) => CURRENCY_LABEL[c] ?? c.charAt(0).toUpperCase() + c.slice(1);
export const price = (p: { amount: number; currency: string } | null | undefined) => (p ? `${fmt(p.amount)} ${currency(p.currency)}` : '–');
export const PRIORITY_LABEL: Record<string, string> = { critical: 'Kritisch', high: 'Hoch', medium: 'Mittel', low: 'Niedrig' };
export const errText = (e: unknown) => (e instanceof Error ? e.message : 'Unbekannter Fehler');

// ---------------------------------------------------------------- Seite & Flächen
export function Page({ title, sub, actions, children }: { title: string; sub?: ReactNode; actions?: ReactNode; children: ReactNode }) {
  useEffect(() => { document.title = `${title} · Exile Companion`; }, [title]);
  const group = groupOf(useLocation().pathname);
  return (
    <>
      <header className="page-head">
        <div>
          {group && <div className="eyebrow">{group}</div>}
          <h1 className="page-title">{title}</h1>
          <span className="rule" aria-hidden />
          {sub && <p className="page-sub">{sub}</p>}
        </div>
        {actions && <div className="page-actions">{actions}</div>}
      </header>
      <div className="stack loose page-body">{children}</div>
    </>
  );
}

export function Panel({ title, actions, children, flush, accent, tip }: { title?: string; actions?: ReactNode; children: ReactNode; flush?: boolean; accent?: boolean; tip?: string }) {
  return (
    <section className={`panel${accent ? ' accent' : ''}`}>
      {(title || actions) && (
        <div className="panel-head">
          {title && <h2 className="panel-title">{title}</h2>}
          {tip && <Tip text={tip}><CircleHelp size={14} className="faint" aria-label="Erklärung" /></Tip>}
          {actions && <div className="row tight push">{actions}</div>}
        </div>
      )}
      <div className={`panel-body${flush ? ' flush' : ''}`}>{children}</div>
    </section>
  );
}

// ---------------------------------------------------------------- Bedienelemente
type BtnProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: 'default' | 'primary' | 'ghost' | 'danger'; size?: 'md' | 'sm'; icon?: ReactNode; busy?: boolean; iconOnly?: boolean };
export function Button({ variant = 'default', size = 'md', icon, busy, iconOnly, children, className = '', disabled, type = 'button', ...rest }: BtnProps) {
  const cls = ['btn', variant !== 'default' && variant, size === 'sm' && 'sm', iconOnly && 'icon', className].filter(Boolean).join(' ');
  return (
    <button type={type} className={cls} disabled={disabled || busy} aria-busy={busy || undefined} {...rest}>
      {busy ? <span className="spinner" aria-hidden /> : icon}
      {iconOnly ? <span className="sr-only">{children}</span> : children}
    </button>
  );
}

export function Field({ label, hint, error, children, srLabel }: { label: string; hint?: ReactNode; error?: string | null; srLabel?: boolean; children: (id: string, describedBy: string | undefined) => ReactNode }) {
  const id = useId();
  const descId = `${id}-d`;
  return (
    <div className="field">
      <label htmlFor={id} className={srLabel ? 'sr-only' : undefined}>{label}</label>
      {children(id, hint || error ? descId : undefined)}
      {error ? <span className="error" id={descId} role="alert">{error}</span> : hint ? <span className="hint" id={descId}>{hint}</span> : null}
    </div>
  );
}
export function TextField({ label, value, onChange, hint, error, placeholder, type = 'text', required, list, readOnly }: { label: string; value: string; onChange?: (v: string) => void; hint?: ReactNode; error?: string | null; placeholder?: string; type?: string; required?: boolean; list?: string; readOnly?: boolean }) {
  return <Field label={label} hint={hint} error={error}>{(id, d) => <input id={id} className="input" type={type} value={value} placeholder={placeholder} required={required} list={list} readOnly={readOnly} aria-describedby={d} aria-invalid={error ? true : undefined} onChange={(e) => onChange?.(e.target.value)} />}</Field>;
}
export function NumField({ label, value, onChange, hint, error, min, max, step, placeholder, srLabel }: { label: string; srLabel?: boolean; value: number | null | undefined; onChange: (v: number | null) => void; hint?: ReactNode; error?: string | null; min?: number; max?: number; step?: number; placeholder?: string }) {
  return (
    <Field label={label} hint={hint} error={error} srLabel={srLabel}>
      {(id, d) => <input id={id} className="input num" type="number" inputMode="decimal" value={value ?? ''} min={min} max={max} step={step ?? 'any'} placeholder={placeholder ?? '–'} aria-describedby={d} aria-invalid={error ? true : undefined} onChange={(e) => onChange(e.target.value === '' ? null : Number(e.target.value))} />}
    </Field>
  );
}
export function SelectField<T extends string>({ label, value, onChange, options, hint, disabled }: { label: string; value: T; onChange: (v: T) => void; options: { value: T; label: string }[]; hint?: ReactNode; disabled?: boolean }) {
  return <Field label={label} hint={hint}>{(id, d) => <select id={id} className="select" value={value} disabled={disabled} aria-describedby={d} onChange={(e) => onChange(e.target.value as T)}>{options.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}</select>}</Field>;
}
export function TextArea({ label, value, onChange, hint, error, placeholder, rows = 6, mono }: { label: string; value: string; onChange: (v: string) => void; hint?: ReactNode; error?: string | null; placeholder?: string; rows?: number; mono?: boolean }) {
  return <Field label={label} hint={hint} error={error}>{(id, d) => <textarea id={id} className={`textarea${mono ? ' mono' : ''}`} rows={rows} value={value} placeholder={placeholder} spellCheck={false} aria-describedby={d} aria-invalid={error ? true : undefined} onChange={(e) => onChange(e.target.value)} />}</Field>;
}
export function Check_({ label, checked, onChange }: { label: ReactNode; checked: boolean; onChange: (v: boolean) => void }) {
  return <label className="check"><input type="checkbox" checked={checked} onChange={(e) => onChange(e.target.checked)} /><span>{label}</span></label>;
}
export { Check_ as Checkbox };

export function Tabs<T extends string>({ tabs, value, onChange, label }: { tabs: { id: T; label: ReactNode }[]; value: T; onChange: (v: T) => void; label: string }) {
  return (
    <div className="tabs" role="group" aria-label={label}>
      {tabs.map((t) => <button key={t.id} type="button" className="tab" aria-pressed={value === t.id} onClick={() => onChange(t.id)}>{t.label}</button>)}
    </div>
  );
}
export function Segmented<T extends string>({ options, value, onChange, label }: { options: { value: T; label: ReactNode }[]; value: T; onChange: (v: T) => void; label: string }) {
  return (
    <div className="seg" role="group" aria-label={label}>
      {options.map((o) => <button key={o.value} type="button" aria-pressed={value === o.value} onClick={() => onChange(o.value)}>{o.label}</button>)}
    </div>
  );
}

// ---------------------------------------------------------------- Kennzeichen
export function Badge({ tone, children, icon }: { tone?: 'gold' | 'ice' | 'up' | 'down' | 'warn'; children: ReactNode; icon?: ReactNode }) {
  return <span className={`badge${tone ? ` ${tone}` : ''}`}>{icon}{children}</span>;
}
export function Tip({ text, children }: { text: ReactNode; children: ReactNode }) {
  const id = useId();
  const [pos, setPos] = useState<{ x: number; y: number; below: boolean } | null>(null);
  // Der Hinweis wird am Fenster ausgerichtet und an dessen Rand gehalten, damit er nie aus dem Bild ragt.
  const show = (el: HTMLElement) => {
    const r = el.getBoundingClientRect();
    const half = 168;
    const x = Math.min(Math.max(r.left + r.width / 2, half), window.innerWidth - half);
    const below = r.top < 140;
    setPos({ x, y: below ? r.bottom + 8 : r.top - 8, below });
  };
  const hide = () => setPos(null);
  return (
    <span className="tip" tabIndex={0} aria-describedby={pos ? id : undefined} onMouseEnter={(e) => show(e.currentTarget)} onMouseLeave={hide} onFocus={(e) => show(e.currentTarget)} onBlur={hide} onKeyDown={(e) => e.key === 'Escape' && hide()}>
      {children}
      {pos && <span id={id} className={`tip-body${pos.below ? ' below' : ''}`} role="tooltip" style={{ left: pos.x, top: pos.y }}>{text}</span>}
    </span>
  );
}
const PROV: Record<Provenance, { label: string; tip: string; icon: ReactNode }> = {
  exact: { label: 'exakt', tip: 'Exakter Wert: aus dem Spiel, einem Import oder von dir eingetragen.', icon: <Check /> },
  calculated: { label: 'berechnet', tip: 'Berechnet: aus exakten Werten und den Modifikatoren der Items abgeleitet.', icon: <Calculator /> },
  estimated: { label: 'geschätzt', tip: 'Geschätzt: beruht auf Annahmen (z. B. fehlende Multiplikatoren). Im Spiel gegenprüfen.', icon: <PencilLine /> },
  unknown: { label: 'unbekannt', tip: 'Unbekannt: Dafür liegen keine belastbaren Daten vor. Es wird nichts geraten.', icon: <CircleHelp /> },
};
/** Kennzeichnet, wie belastbar ein Wert ist. */
export function Prov({ p, source, short }: { p: Provenance; source?: string; short?: boolean }) {
  const d = PROV[p] ?? PROV.unknown;
  return <Tip text={<>{d.tip}{source ? <><br />Quelle: {source}</> : null}</>}><span className={`prov ${p}`}>{d.icon}{!short && d.label}</span></Tip>;
}
export function Stale({ at, source }: { at: string | null | undefined; source: string }) {
  const old = !at || Date.now() - new Date(at).getTime() > 24 * 3600_000;
  return <Tip text={`Quelle: ${source}. Stand: ${fmtDate(at)}.${old ? ' Älter als 24 Stunden – als veraltet zu behandeln.' : ''}`}><span className={`prov ${old ? 'stale' : ''}`}><Clock />{ago(at)}{old ? ' · veraltet' : ''}</span></Tip>;
}
/** Veränderung eines Werts: Farbe, Vorzeichen und Pfeil (nie Farbe allein). */
export function Delta({ value, unit = '', higherIsBetter = true }: { value: number; unit?: string; higherIsBetter?: boolean }) {
  if (!value) return <span className="delta flat"><Minus />0</span>;
  const good = value > 0 === higherIsBetter;
  return <span className={`delta ${good ? 'up' : 'down'}`}>{value > 0 ? <ArrowUp /> : <ArrowDown />}{signed(value, unit)}</span>;
}

export function Note({ tone = 'info', children }: { tone?: 'info' | 'warn' | 'error' | 'ok'; children: ReactNode }) {
  const icon = tone === 'warn' ? <AlertTriangle /> : tone === 'error' ? <XCircle /> : tone === 'ok' ? <Check /> : <Info />;
  return <div className={`note${tone !== 'info' ? ` ${tone}` : ''}`} role={tone === 'error' ? 'alert' : undefined}>{icon}<div className="grow">{children}</div></div>;
}
export const ErrorNote = ({ error }: { error: unknown }) => (error ? <Note tone="error">{errText(error)}</Note> : null);
export function Loading({ label = 'Lädt …' }: { label?: string }) {
  return <div className="loading" role="status"><span className="spinner" aria-hidden />{label}</div>;
}
export function Empty({ icon, title, children, action }: { icon?: ReactNode; title: string; children?: ReactNode; action?: ReactNode }) {
  return <div className="empty">{icon}<h3>{title}</h3>{children && <p>{children}</p>}{action}</div>;
}
/** Lade- und Fehlerzustand einer Abfrage an einer Stelle. */
export function Query<T>({ q, children, label }: { q: { data: T | undefined; error: unknown; isPending: boolean }; children: (data: T) => ReactNode; label?: string }) {
  if (q.data !== undefined) return <>{children(q.data)}</>;
  if (q.error) return <ErrorNote error={q.error} />;
  return <Loading label={label} />;
}

// ---------------------------------------------------------------- Werte
export function Stat({ label, value, unit, prov, source, tone, foot }: { label: string; value: number | null | undefined; unit?: string; prov?: Provenance; source?: string; tone?: 'life' | 'mana' | 'es' | 'spirit'; foot?: ReactNode }) {
  return (
    <div className={`stat${tone ? ` ${tone}` : ''}`}>
      <span className="stat-label en">{label}</span>
      {value == null ? <span className="stat-value unknown">unbekannt</span> : <span className="stat-value">{fmt(value, unit)}</span>}
      <span className="stat-foot">{foot ?? <span />}{prov && <Prov p={value == null ? 'unknown' : prov} source={source} short />}</span>
    </div>
  );
}
/** Balken mit Zielmarke; die fehlende Strecke wird schraffiert gezeigt. */
export function Meter({ label, value, target, max, tone, right, foot, unit = '' }: { label: ReactNode; value: number | null; target: number; max?: number; tone?: string; right?: ReactNode; foot?: ReactNode; unit?: string }) {
  const top = Math.max(max ?? target, target, value ?? 0) || 1;
  const v = Math.max(0, value ?? 0);
  const pct = (n: number) => `${Math.min(100, (n / top) * 100)}%`;
  const missing = value != null && value < target;
  return (
    <div className={`meter ${value != null && !missing && !tone ? 'ok' : tone ?? ''}`}>
      <div className="meter-head">
        <span className="en" lang="en">{label}</span>
        <span className="num">{right ?? (value == null ? 'unbekannt' : `${fmt(value, unit)} / ${fmt(target, unit)}`)}</span>
      </div>
      <div className="meter-track" role="img" aria-label={value == null ? 'Wert unbekannt' : `${fmt(value, unit)} von ${fmt(target, unit)}`}>
        <div className="meter-fill" style={{ width: pct(v) }} />
        {missing && <div className="meter-gap" style={{ left: pct(v), width: `calc(${pct(target)} - ${pct(v)})` }} />}
        <div className="meter-cap" style={{ left: `calc(${pct(target)} - 1px)` }} />
      </div>
      {foot && <div className="meter-foot">{foot}</div>}
    </div>
  );
}

/**
 * Kugel für einen Vorrat (Life, Mana, Energy Shield, Spirit). Der Füllstand zeigt den aktuellen Wert gemessen am Zielwert
 * des Ziel-Builds; ohne Zielwert ist die Kugel voll und sagt das dazu, ohne bekannten Wert bleibt sie leer. Kein Anteil wird geraten.
 */
export function Orb({ label, value, target, tone, prov, source }: { label: string; value: number | null | undefined; target?: number | null; tone: 'life' | 'mana' | 'es' | 'spirit'; prov?: Provenance; source?: string }) {
  const id = useId();
  const shown = useCountUp(value);
  const known = value != null;
  const hasTarget = known && target != null && target > 0;
  const fill = !known ? 0 : hasTarget ? Math.min(1, Math.max(0, value / target!)) : 1;
  const missing = hasTarget ? Math.max(0, target! - value) : 0;
  const level = 100 - fill * 100;
  const foot = !known ? <span>Wert unbekannt</span> : !hasTarget ? <span>kein Zielwert hinterlegt</span> : missing > 0 ? <><span>Ziel {fmt(target)}</span><span className="down">es fehlen {fmt(missing)}</span></> : <span>Ziel {fmt(target)} erreicht</span>;
  return (
    <div className={`orb ${tone}${known ? '' : ' unknown'}`}>
      <svg className="orb-glass" viewBox="0 0 100 100" role="img" aria-label={!known ? `${label}: unbekannt` : hasTarget ? `${label}: ${fmt(value)} von ${fmt(target)} Zielwert` : `${label}: ${fmt(value)}, kein Zielwert hinterlegt`}>
        <defs>
          <clipPath id={id}><circle cx="50" cy="50" r="46" /></clipPath>
          <radialGradient id={`${id}s`} cx="0.36" cy="0.3" r="0.8"><stop offset="0.35" stopColor="var(--glass-shade)" stopOpacity="0" /><stop offset="1" stopColor="var(--glass-shade)" /></radialGradient>
        </defs>
        <circle className="orb-back" cx="50" cy="50" r="46" />
        {known && (
          <g clipPath={`url(#${id})`}>
            <g className="orb-level" style={{ transform: `translateY(${level}%)` }}>
              <path className="orb-wave back" d="M-100 4 Q-75 -4 -50 4 T0 4 T50 4 T100 4 T150 4 T200 4 V120 H-100Z" />
              <path className="orb-wave" d="M-100 4 Q-75 10 -50 4 T0 4 T50 4 T100 4 T150 4 T200 4 V120 H-100Z" />
            </g>
          </g>
        )}
        <circle cx="50" cy="50" r="46" fill={`url(#${id}s)`} />
        <circle className="orb-rim" cx="50" cy="50" r="46" />
        <ellipse className="orb-shine" cx="34" cy="26" rx="13" ry="6" transform="rotate(-32 34 26)" />
      </svg>
      <div className="orb-text">
        <span className="stat-label en" lang="en">{label}</span>
        {known ? <span className="stat-value">{fmt(shown ?? value)}</span> : <span className="stat-value unknown">unbekannt</span>}
        <span className="orb-foot">{foot}{prov && <Prov p={known ? prov : 'unknown'} source={source} short />}</span>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- Dialog
export function Dialog({ open, onClose, title, children, footer, wide }: { open: boolean; onClose: () => void; title: string; children: ReactNode; footer?: ReactNode; wide?: boolean }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    if (open && !el.open) el.showModal();
    if (!open && el.open) el.close();
  }, [open]);
  if (!open) return null;
  // Eingabetaste in einem einzeiligen Feld löst die Hauptaktion der Fußzeile aus (Formulare im Dialog senden selbst ab).
  const onKey = (e: KeyboardEvent<HTMLDialogElement>) => {
    const t = e.target as HTMLElement;
    if (e.key !== 'Enter' || e.defaultPrevented || !(t instanceof HTMLInputElement) || t.type === 'checkbox' || t.type === 'file' || t.list || t.form) return;
    const primary = ref.current?.querySelector<HTMLButtonElement>('.dialog-foot .btn.primary:not(:disabled)');
    if (primary) { e.preventDefault(); primary.click(); }
  };
  return (
    <dialog ref={ref} className={`dialog${wide ? ' wide' : ''}`} onClose={onClose} onKeyDown={onKey} onClick={(e) => { if (e.target === ref.current) onClose(); }} aria-label={title}>
      <div className="dialog-head">
        <h2 className="dialog-title">{title}</h2>
        <Button variant="ghost" iconOnly icon={<X />} onClick={onClose}>Schließen</Button>
      </div>
      <div className="dialog-body">{children}</div>
      {footer && <div className="dialog-foot">{footer}</div>}
    </dialog>
  );
}
export function Confirm({ open, title, children, confirmLabel, onConfirm, onClose, busy, danger }: { open: boolean; title: string; children: ReactNode; confirmLabel: string; onConfirm: () => void; onClose: () => void; busy?: boolean; danger?: boolean }) {
  return (
    <Dialog open={open} onClose={onClose} title={title} footer={<><Button onClick={onClose}>Abbrechen</Button><Button variant={danger ? 'danger' : 'primary'} busy={busy} autoFocus={!danger} onClick={onConfirm}>{confirmLabel}</Button></>}>
      <div className="stack">{children}</div>
    </Dialog>
  );
}

// ---------------------------------------------------------------- Rückmeldungen
type Toast = { id: number; text: string; error?: boolean };
const ToastCtx = createContext<(text: string, error?: boolean) => void>(() => {});
export const useToast = () => useContext(ToastCtx);
interface Question { title: string; text: ReactNode; confirmLabel: string }
const AskCtx = createContext<(q: Question) => Promise<boolean>>(async () => true);
/** Rückfrage vor einer Aktion, die sich nicht zurücknehmen lässt: `if (await ask({...})) …`. */
export const useAsk = () => useContext(AskCtx);
export function ToastProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<Toast[]>([]);
  const push = useCallback((text: string, error?: boolean) => {
    const id = Date.now() + Math.random();
    setItems((x) => [...x.slice(-3), { id, text, error }]);
    setTimeout(() => setItems((x) => x.filter((t) => t.id !== id)), error ? 8000 : 4000);
  }, []);
  const [asking, setAsking] = useState<(Question & { done: (ok: boolean) => void }) | null>(null);
  const ask = useCallback((q: Question) => new Promise<boolean>((done) => setAsking({ ...q, done })), []);
  const answer = (ok: boolean) => { asking?.done(ok); setAsking(null); };
  return (
    <ToastCtx.Provider value={push}>
      <AskCtx.Provider value={ask}>{children}</AskCtx.Provider>
      <Confirm open={!!asking} danger title={asking?.title ?? ''} confirmLabel={asking?.confirmLabel ?? ''} onClose={() => answer(false)} onConfirm={() => answer(true)}>{asking?.text}</Confirm>
      <div className="toasts" aria-live="polite">
        {items.map((t) => <div key={t.id} className={`toast${t.error ? ' error' : ''}`} role={t.error ? 'alert' : 'status'}>{t.error ? <XCircle size={16} className="down" /> : <Check size={16} className="up" />}<span>{t.text}</span></div>)}
      </div>
    </ToastCtx.Provider>
  );
}
/** Führt eine Änderung aus und meldet Erfolg oder Fehler. */
export function useRun() {
  const toast = useToast();
  return useCallback(async <T,>(p: Promise<T>, ok?: string): Promise<T | undefined> => {
    try { const r = await p; if (ok) toast(ok); return r; } catch (e) { toast(errText(e), true); return undefined; }
  }, [toast]);
}
export function CopyButton({ text, label = 'Kopieren' }: { text: string; label?: string }) {
  const toast = useToast();
  return <Button size="sm" onClick={() => navigator.clipboard.writeText(text).then(() => toast('In die Zwischenablage kopiert.'), () => toast('Kopieren nicht möglich – bitte von Hand markieren.', true))}>{label}</Button>;
}

/** Fängt einen Fehler beim Darstellen einer Seite ab, damit Navigation und übrige App bedienbar bleiben. */
export class PageBoundary extends Component<{ children: ReactNode; resetKey: string }, { error: Error | null }> {
  state = { error: null as Error | null };
  static getDerivedStateFromError(error: Error) { return { error }; }
  componentDidUpdate(prev: { resetKey: string }) { if (prev.resetKey !== this.props.resetKey && this.state.error) this.setState({ error: null }); }
  render() {
    if (!this.state.error) return this.props.children;
    return (
      <div className="stack">
        <Note tone="error">Diese Seite konnte nicht dargestellt werden: {this.state.error.message}</Note>
        <div><Button onClick={() => this.setState({ error: null })}>Erneut versuchen</Button></div>
      </div>
    );
  }
}
