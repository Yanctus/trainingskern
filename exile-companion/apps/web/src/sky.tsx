// Sternbild der Ausrüstung: jeder Slot ein Stern, angeordnet wie am Charakter, verbunden zu einem Bild.
// Farbe und Form eines Sterns kommen aus der Auswertung (Empfehlung, Vergleich mit dem Ziel-Build, leer) – nichts davon ist geschätzt.
// Der äußere Bogen zeigt die erfüllten Kriterien als Anzahl, nicht als erfundenen Prozentwert.
import { useState, type ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import type { Analysis } from './api.ts';
import { itemTitle } from './game.tsx';

export type StarState = 'empty' | 'idle' | 'match' | 'gap' | 'medium' | 'high' | 'critical';
export interface Star { slot: string; label: string; state: StarState; name?: string; rarity?: string; text: ReactNode; to: string; go: string }

/** Lage der Sterne im Feld 400 × 400 – wie die Slots am Charakter. */
const MAP: Record<string, { x: number; y: number; size: 'lg' | 'md' | 'sm' }> = {
  helmet: { x: 200, y: 62, size: 'md' }, amulet: { x: 262, y: 104, size: 'sm' }, body: { x: 200, y: 150, size: 'lg' },
  weapon1: { x: 96, y: 150, size: 'lg' }, offhand1: { x: 304, y: 150, size: 'md' }, weapon2: { x: 52, y: 214, size: 'sm' }, offhand2: { x: 348, y: 214, size: 'sm' },
  ring1: { x: 140, y: 212, size: 'sm' }, ring2: { x: 260, y: 212, size: 'sm' }, belt: { x: 200, y: 236, size: 'md' },
  gloves: { x: 112, y: 272, size: 'md' }, boots: { x: 288, y: 272, size: 'md' }, lifeFlask: { x: 152, y: 326, size: 'sm' }, manaFlask: { x: 248, y: 326, size: 'sm' },
  charm1: { x: 176, y: 356, size: 'sm' }, charm2: { x: 200, y: 364, size: 'sm' }, charm3: { x: 224, y: 356, size: 'sm' },
};
const LINES: [string, string][] = [
  ['helmet', 'body'], ['helmet', 'amulet'], ['amulet', 'offhand1'], ['body', 'weapon1'], ['body', 'offhand1'], ['body', 'belt'],
  ['weapon1', 'weapon2'], ['offhand1', 'offhand2'], ['weapon1', 'ring1'], ['offhand1', 'ring2'], ['ring1', 'belt'], ['ring2', 'belt'],
  ['belt', 'gloves'], ['belt', 'boots'], ['gloves', 'lifeFlask'], ['boots', 'manaFlask'], ['lifeFlask', 'charm1'], ['charm1', 'charm2'], ['charm2', 'charm3'], ['charm3', 'manaFlask'],
];
const R = 188;
const LEN = 2 * Math.PI * R;
const pct = (n: number) => `${n / 4}%`;
const STATE_LABEL: Record<StarState, string> = { empty: 'leer', idle: 'ausgerüstet', match: 'entspricht dem Ziel-Build', gap: 'weicht vom Ziel-Build ab', medium: 'Upgrade möglich', high: 'Upgrade empfohlen', critical: 'kritisch' };
const STATE_SHORT: Record<StarState, string> = { empty: 'leer', idle: 'ausgerüstet', match: 'wie im Ziel-Build', gap: 'weicht ab', medium: 'Upgrade möglich', high: 'Upgrade empfohlen', critical: 'kritisch' };
const ORDER: StarState[] = ['critical', 'high', 'medium', 'gap', 'match', 'idle', 'empty'];

/** Leitet die Sterne aus der Auswertung des Charakters ab. */
export function starsOf(a: Analysis, slots: { id: string; label: string }[]): Star[] {
  const charms = a.state.items.filter((i) => /^charm[1-3]$/.test(i.slot ?? '')).map((i) => ({ id: i.slot!, label: `Charm ${i.slot!.slice(-1)}` }));
  return [...slots, ...charms].filter((s) => MAP[s.id]).map((s) => {
    const item = a.state.items.find((i) => i.slot === s.id);
    const rec = a.optimizer.recommendations.find((r) => r.slot === s.id && r.status === 'open');
    const cmp = a.comparison.find((c) => c.slot === s.id);
    const base = { slot: s.id, label: s.label, name: item ? itemTitle(item) : undefined, rarity: item?.rarity };
    if (rec && rec.priority !== 'low') return { ...base, state: rec.priority as StarState, text: <>{rec.title}. {rec.reasons[0]}</>, to: `/optimizer?slot=${s.id}`, go: 'Upgrade ansehen' };
    if (!item) return { ...base, state: 'empty' as const, text: 'Dieser Slot ist leer.', to: '/equipment', go: 'Item eintragen' };
    if (cmp?.status === 'match') return { ...base, state: 'match' as const, text: 'Entspricht dem Ziel-Item deines Ziel-Builds.', to: '/ziel-build', go: 'Zum Ziel-Build' };
    if (cmp && (cmp.status === 'partial' || cmp.status === 'different')) return { ...base, state: 'gap' as const, text: cmp.missingMods.length ? `${cmp.missingMods.length === 1 ? '1 Modifikator fehlt' : `${cmp.missingMods.length} Modifikatoren fehlen`} gegenüber dem Ziel-Item.` : 'Weicht vom Ziel-Item ab.', to: '/ziel-build', go: 'Abstand ansehen' };
    return { ...base, state: 'idle' as const, text: 'Kein offener Punkt für diesen Slot.', to: '/equipment', go: 'Im Equipment öffnen' };
  });
}

function Field({ stars, arc }: { stars: { slot: string; state: StarState }[]; arc?: { met: number; total: number; unknown: number } }) {
  const has = new Map(stars.map((s) => [s.slot, s.state]));
  const all = arc ? arc.total + arc.unknown : 0;
  const part = (n: number) => (all ? (n / all) * LEN : 0);
  return (
    <svg className="sky-field" viewBox="0 0 400 400" aria-hidden>
      <defs><linearGradient id="sky-grad" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="var(--gold-bright)" /><stop offset="1" stopColor="var(--gold-deep)" /></linearGradient></defs>
      <g className="sky-dial">
        <circle className="sky-ticks" cx="200" cy="200" r="174" />
        <circle className="sky-orbit" cx="200" cy="200" r="128" />
        <path className="sky-cross" d="M200 30V370M30 200H370" />
      </g>
      <g transform="rotate(-90 200 200)">
        <circle className="sky-track" cx="200" cy="200" r={R} />
        {arc && arc.unknown > 0 && <circle className="sky-unknown" cx="200" cy="200" r={R} strokeDasharray={`${part(arc.unknown)} ${LEN}`} strokeDashoffset={part(arc.unknown) - LEN} />}
        {arc && arc.met > 0 && <circle className="sky-arc" cx="200" cy="200" r={R} strokeDasharray={`${part(arc.met)} ${LEN}`} style={{ ['--ring-len' as string]: `${part(arc.met)}px` }} />}
      </g>
      {LINES.filter(([a, b]) => has.has(a) && has.has(b)).map(([a, b], i) => {
        const p = MAP[a]!;
        const q = MAP[b]!;
        const lit = has.get(a) !== 'empty' && has.get(b) !== 'empty';
        return <line key={`${a}-${b}`} className={`sky-line${lit ? ' lit' : ''}`} pathLength={1} x1={p.x} y1={p.y} x2={q.x} y2={q.y} style={{ ['--i' as string]: i }} />;
      })}
    </svg>
  );
}

/** Schmuckfassung ohne Daten (Startseite): dasselbe Bild, alle Sterne neutral. */
export function SkySigil() {
  const stars = Object.keys(MAP).map((slot) => ({ slot, state: 'idle' as StarState }));
  return (
    <div className="sky decorative" aria-hidden>
      <Field stars={stars} />
      {stars.map((s, i) => <span key={s.slot} className={`star ${MAP[s.slot]!.size} idle`} style={{ left: pct(MAP[s.slot]!.x), top: pct(MAP[s.slot]!.y), ['--i' as string]: i }} />)}
    </div>
  );
}

export function Constellation({ a, slots }: { a: Analysis; slots: { id: string; label: string }[] }) {
  const stars = starsOf(a, slots);
  const sum = (pick: (p: Analysis['progress'][number]) => number) => a.progress.reduce((n, p) => n + pick(p), 0);
  // Der Stern, um den es als Nächstes geht: die oberste Empfehlung, sonst der dringendste Zustand.
  const first = stars.find((s) => s.slot === a.top3[0]?.slot) ?? (['critical', 'high', 'medium', 'gap', 'empty'] as StarState[]).map((st) => stars.find((s) => s.state === st)).find(Boolean);
  const [picked, setPicked] = useState<string | null>(null);
  const [hover, setHover] = useState<string | null>(null);
  const shown = stars.find((s) => s.slot === (hover ?? picked)) ?? first ?? stars[0];
  const present = ORDER.filter((st) => stars.some((s) => s.state === st));
  return (
    <div className="sky-wrap">
      <div className="sky" role="group" aria-label="Ausrüstung als Sternbild: ein Stern je Slot">
        <Field stars={stars} arc={{ met: sum((p) => p.met), total: sum((p) => p.total), unknown: sum((p) => p.unknown) }} />
        {stars.map((s, i) => (
          <button key={s.slot} type="button" className={`star ${MAP[s.slot]!.size} ${s.state}${s.slot === first?.slot ? ' pulse' : ''}`} style={{ left: pct(MAP[s.slot]!.x), top: pct(MAP[s.slot]!.y), ['--i' as string]: i }}
            aria-pressed={shown?.slot === s.slot} onClick={() => setPicked(s.slot)} onMouseEnter={() => setHover(s.slot)} onMouseLeave={() => setHover(null)} onFocus={() => setPicked(s.slot)}>
            <span className="sr-only">{s.label}: {s.name ?? 'leer'} – {STATE_LABEL[s.state]}</span>
          </button>
        ))}
      </div>
      {shown && (
        <div className="sky-card" aria-live="polite">
          <div className="row tight between">
            <span className="item-slot">{shown.label}</span>
            <span className={`sky-state ${shown.state}`}><span className={`star sm ${shown.state} flat`} aria-hidden />{STATE_LABEL[shown.state]}</span>
          </div>
          <div className={`item-name en${shown.rarity ? ` rarity-${shown.rarity}` : ' faint'}`} lang="en">{shown.name ?? '–'}</div>
          <p className="small muted">{shown.text}</p>
          <Link className="sky-go" to={shown.to}>{shown.go} <ArrowRight aria-hidden /></Link>
        </div>
      )}
      <ul className="sky-legend" aria-label="Legende">
        {present.map((st) => <li key={st}><span className={`star sm ${st} flat`} aria-hidden />{STATE_SHORT[st]}</li>)}
      </ul>
    </div>
  );
}
