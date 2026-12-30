// Spielbezogene Bausteine: Items, Modifikatoren, Trade-Filter, Empfehlungen, Bewertungen.
import { useEffect, useState, type ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { ExternalLink, Lock, Plus, Trash2 } from 'lucide-react';
import type * as C from '@exile/core';
import { api, type Evaluation, type Rec, type TradeView } from './api.ts';
import { Badge, Button, CopyButton, Delta, ErrorNote, Field, Loading, Note, NumField, PRIORITY_LABEL, Prov, SelectField, Tabs, TextArea, TextField, Tip, currency, fmt, price as fmtPrice, useRun } from './ui.tsx';

export const RARITY_LABEL: Record<string, string> = { normal: 'Normal', magic: 'Magic', rare: 'Rare', unique: 'Unique' };
const KIND_LABEL: Record<string, string> = { implicit: 'Implicit', rune: 'Rune', enchant: 'Enchant', explicit: '' };
const PROP_LABEL: Record<string, string> = { armour: 'Armour', evasion: 'Evasion Rating', energyShield: 'Energy Shield', ward: 'Runic Ward', spirit: 'Spirit', block: 'Block Chance', charmSlots: 'Charm Slots', physMin: 'Physical Damage (min)', physMax: 'Physical Damage (max)', aps: 'Attacks per Second', critChance: 'Critical Hit Chance' };
const REQ_LABEL: Record<string, string> = { level: 'Level', str: 'Str', dex: 'Dex', int: 'Int' };
export const itemTitle = (i: { name?: string; baseType?: string }) => i.name || i.baseType || 'Unbenanntes Item';

export function ModLine({ mod, state }: { mod: C.ItemMod; state?: 'added' | 'removed' }) {
  const t = mod.tier;
  return (
    <li className={`mod ${mod.kind}${state ? ` ${state}` : ''}`}>
      <span className="mod-text en">{mod.text}</span>
      <span className="mod-meta">
        {KIND_LABEL[mod.kind] && <span>{KIND_LABEL[mod.kind]}</span>}
        {mod.fractured && <span>Fractured</span>}
        {mod.desecrated && <span>Desecrated</span>}
        {mod.approximate && <Tip text="Wert stammt aus einem Wertebereich und ist gerundet."><span>≈</span></Tip>}
        {mod.affix && <Tip text={mod.affix === 'prefix' ? 'Prefix' : 'Suffix'}><span className="affix">{mod.affix === 'prefix' ? 'P' : 'S'}</span></Tip>}
        {t && (
          <Tip text={<>Stufe {t.rank} von {t.of} dieser Modifikator-Familie (1 = niedrigste). „{t.affixName}“, ab Itemlevel {t.level}.{t.ingame ? ` Im Spiel als Tier ${t.ingame} angezeigt.` : ''} Eine hohe Stufe allein macht ein Item nicht besser – entscheidend ist, was dein Charakter braucht.</>}>
            <span className={`tier${t.rank === t.of ? ' top' : ''}`}>{t.rank}/{t.of}</span>
          </Tip>
        )}
      </span>
    </li>
  );
}
export const ModList = ({ mods }: { mods: C.ItemMod[] }) => <ul className="mods">{mods.map((m, i) => <ModLine key={i} mod={m} />)}</ul>;

/** Anklickbare Karte eines Slots (belegt oder leer). */
export function ItemCard({ slotLabel, item, selected, onClick, extra }: { slotLabel: string; item?: C.Item | null; selected?: boolean; onClick?: () => void; extra?: ReactNode }) {
  if (!item) {
    return <button type="button" className="item-card empty-slot" aria-pressed={selected} onClick={onClick}><span className="item-slot">{slotLabel}</span><span className="small">leer – Item eintragen</span></button>;
  }
  const explicit = item.mods.filter((m) => m.kind === 'explicit');
  return (
    <button type="button" className="item-card" data-rarity={item.rarity} aria-pressed={selected} onClick={onClick}>
      <span className="item-slot">{slotLabel}</span>
      <span>
        <span className={`item-name rarity-${item.rarity} en`}>{itemTitle(item)}</span>
        {item.name && <span className="item-base en"> · {item.baseType}</span>}
      </span>
      <span className="small muted en">{explicit.slice(0, 3).map((m) => m.text).join(' · ')}{explicit.length > 3 ? ` · +${explicit.length - 3}` : ''}</span>
      <span className="item-tags">
        {item.itemLevel != null && <Badge>ilvl {item.itemLevel}</Badge>}
        {item.requirements.level != null && <Badge>Lvl {item.requirements.level}</Badge>}
        {item.corrupted && <Badge tone="down">Corrupted</Badge>}
        {item.purchasePrice && <Badge tone="gold">{fmtPrice(item.purchasePrice)}</Badge>}
        {extra}
      </span>
    </button>
  );
}

/** Vollständige Darstellung eines Items. */
export function ItemSheet({ item, children }: { item: C.Item; children?: ReactNode }) {
  const props = Object.entries(item.props).filter(([, v]) => v != null);
  const reqs = Object.entries(item.requirements).filter(([, v]) => v != null);
  const groups: [string, C.ItemMod[]][] = [
    ['Implicits', item.mods.filter((m) => m.kind === 'implicit')],
    ['Enchants & Runes', item.mods.filter((m) => m.kind === 'rune' || m.kind === 'enchant')],
    ['Prefixes', item.mods.filter((m) => m.kind === 'explicit' && m.affix === 'prefix')],
    ['Suffixes', item.mods.filter((m) => m.kind === 'explicit' && m.affix === 'suffix')],
    ['Weitere Modifikatoren (Prefix/Suffix nicht bestimmbar)', item.mods.filter((m) => m.kind === 'explicit' && !m.affix)],
  ];
  return (
    <div className="item-sheet">
      <div className="item-sheet-head">
        <div className={`item-name rarity-${item.rarity} en`}>{itemTitle(item)}</div>
        <div className="small muted en">{item.baseType}{item.itemClass ? ` · ${item.itemClass}` : ''}</div>
        <div className="item-tags gap-top">
          <Badge>{RARITY_LABEL[item.rarity] ?? item.rarity}</Badge>
          {item.itemLevel != null && <Badge>Item Level {item.itemLevel}</Badge>}
          {item.quality ? <Badge>Quality +{item.quality}%</Badge> : null}
          {item.sockets ? <Badge>{item.sockets} Rune Socket{item.sockets > 1 ? 's' : ''}</Badge> : null}
          {item.corrupted && <Badge tone="down" icon={<Lock />}>Corrupted</Badge>}
        </div>
      </div>
      {(props.length > 0 || reqs.length > 0) && (
        <dl className="kv en">
          {props.map(([k, v]) => <div key={k} className="contents"><dt>{PROP_LABEL[k] ?? k}</dt><dd className="num">{fmt(v as number)}</dd></div>)}
          {reqs.length > 0 && <div className="contents"><dt>Requires</dt><dd className="num">{reqs.map(([k, v]) => `${REQ_LABEL[k] ?? k} ${v}`).join(' · ')}</dd></div>}
        </dl>
      )}
      {groups.filter(([, m]) => m.length).map(([title, mods]) => <div key={title}><div className="item-section-title">{title}</div><ModList mods={mods} /></div>)}
      {item.runes?.length ? <div><div className="item-section-title">Runes</div><p className="small en">{item.runes.join(' · ')}</p></div> : null}
      {!item.mods.length && <p className="small muted">Keine Modifikatoren eingetragen.</p>}
      {children}
    </div>
  );
}

/** Tabelle der Wertänderungen. */
export function DeltaTable({ deltas, empty = 'Keine berechenbaren Änderungen.' }: { deltas: C.StatDelta[]; empty?: string }) {
  if (!deltas.length) return <p className="small muted">{empty}</p>;
  return (
    <div className="table-wrap">
      <table className="table">
        <thead><tr><th>Wert</th><th className="r">Vorher</th><th className="r">Nachher</th><th className="r">Änderung</th><th>Basis</th></tr></thead>
        <tbody>
          {deltas.map((d) => (
            <tr key={d.key}>
              <td className="en" lang="en">{d.label}</td>
              <td className="r num">{fmt(d.before)}</td>
              <td className="r num">{fmt(d.after)}</td>
              <td className="r"><Delta value={d.delta} higherIsBetter={d.higherIsBetter} /></td>
              <td><Prov p={d.provenance} source={d.note} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// ---------------------------------------------------------------- Trade-Filter
/** Zeigt einen vorbereiteten Filter vollständig an und öffnet die offizielle Handelsseite. */
export function TradeFilterView({ view, onRelax, actions }: { view: TradeView; onRelax?: () => void; actions?: ReactNode }) {
  const text = view.sections.map((s) => `${s.section}\n${s.lines.map((l) => `  ${l}`).join('\n')}`).join('\n\n');
  const deep = view.link.deepUrl;
  return (
    <div className="filter">
      {view.sections.map((s) => (
        <div key={s.section} className={`filter-section${s.section === 'Hinweise' ? ' hints' : ''}`}>
          <h3 className="en" lang="en">{s.section}</h3>
          <ul className="en" lang="en">{s.lines.map((l, i) => <li key={i}>{l}</li>)}</ul>
        </div>
      ))}
      <div className="row tight">
        <a className="btn primary" href={deep ?? view.link.plainUrl} target="_blank" rel="noreferrer noopener"><ExternalLink />Auf PoE Trade suchen</a>
        <CopyButton text={text} label="Filter kopieren" />
        <CopyButton text={JSON.stringify(view.link.query, null, 2)} label="Abfrage als JSON kopieren" />
        {onRelax && <Button size="sm" onClick={onRelax}>Lockerer suchen</Button>}
        {actions}
      </div>
      <Note tone={deep ? 'warn' : 'info'}>
        {deep
          ? <>Der Link befüllt die Suche vor ({view.link.method}). Dieses Link-Format ist nicht offiziell dokumentiert – prüfe die Filter auf der Seite und übertrage sie notfalls von Hand.</>
          : <>Die Schaltfläche öffnet die Handelsseite deiner Liga. Die Filter überträgst du von Hand – ein vorbefüllter Link ist ausgeschaltet, weil es dafür kein offiziell dokumentiertes Format gibt (Einstellungen → Trade-Suche und Währung).</>}
        {' '}Die App ruft keine Angebote ab und kauft nichts.
        {view.link.skipped.length > 0 && <> Ohne Stat-ID, nur manuell übertragbar: <span className="en" lang="en">{view.link.skipped.map((s) => s.text).join(' · ')}</span>.</>}
      </Note>
    </div>
  );
}
/** Baut die Anzeige eines Filters über den Server (ein Ort für Link-Modus und Beschriftung). */
export function useTradeView(filter: C.TradeFilterSpec | null | undefined) {
  const [state, setState] = useState<{ view: TradeView | null; error: unknown }>({ view: null, error: null });
  const key = filter ? JSON.stringify(filter) : '';
  useEffect(() => {
    let alive = true;
    if (!filter) { setState({ view: null, error: null }); return; }
    api<TradeView>('/trade/link', { body: { filter } }).then((view) => { if (alive) setState({ view, error: null }); }, (error) => { if (alive) setState({ view: null, error }); });
    return () => { alive = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);
  return state;
}
export function TradeFilterFor({ filter }: { filter: C.TradeFilterSpec }) {
  const { view, error } = useTradeView(filter);
  const run = useRun();
  const [relaxed, setRelaxed] = useState<TradeView | null>(null);
  const shown = relaxed ?? view;
  if (!shown) return error ? <ErrorNote error={error} /> : <Loading label="Filter wird vorbereitet …" />;
  return <TradeFilterView view={shown} onRelax={async () => { const r = await run(api<TradeView>('/trade/relax', { body: { filter: shown.filter } })); if (r) setRelaxed(r); }} />;
}

// ---------------------------------------------------------------- Empfehlungen
export function RecCard({ rec, rank, compact, actions, children }: { rec: Rec | C.UpgradeRecommendation; rank?: number; compact?: boolean; actions?: ReactNode; children?: ReactNode }) {
  return (
    <article className={`rec ${rec.priority}`}>
      <div className="row top nowrap">
        {rank != null && <span className="rec-rank" aria-hidden>{rank}</span>}
        <div className="grow stack tight">
          <div className="row tight">
            <Badge tone={rec.priority === 'critical' ? 'down' : rec.priority === 'high' ? 'gold' : undefined}>Priorität: {PRIORITY_LABEL[rec.priority]}</Badge>
            <Badge>{rec.slotLabel}</Badge>
            {rec.requiredLevel ? <Badge>bis Level {rec.requiredLevel}</Badge> : null}
            <Tip text={<>Punktwert des Optimizers (höher = dringender):<br />{rec.scoreBreakdown.map((b) => `${b.label}: ${b.points > 0 ? '+' : ''}${fmt(b.points)}`).join(' · ')}</>}><span className="badge num">{fmt(rec.score)} Pkt.</span></Tip>
          </div>
          <h3 className="rec-title">{rec.title}</h3>
          <ul className="bullets">{rec.reasons.slice(0, compact ? 2 : 8).map((r, i) => <li key={i}>{r}</li>)}</ul>
        </div>
      </div>
      {rec.expected.length > 0 && (
        <div>
          <div className="item-section-title">Erwartete Mindestverbesserung</div>
          <div className="chips">{rec.expected.slice(0, compact ? 4 : 12).map((d) => <span key={d.key} className="chip"><span className="en" lang="en">{d.label}</span><Delta value={d.delta} higherIsBetter={d.higherIsBetter} /><Prov p={d.provenance} source={d.note} short /></span>)}</div>
        </div>
      )}
      {!compact && (
        <>
          <div>
            <div className="item-section-title">Such-Profil</div>
            <div className="chips">{rec.profile.map((p) => <Tip key={p.template} text={<>{p.covers}<br />{p.tierNote}{p.essential ? <><br />Zwingend – bleibt auch bei gelockerter Suche Pflicht.</> : null}</>}><span className={`chip en${p.essential ? ' essential' : ''}`}>{p.text}</span></Tip>)}</div>
          </div>
          {(rec.keeps?.length ?? 0) > 0 && <div><div className="item-section-title">Das hält die Suche fest</div><ul className="bullets">{rec.keeps.map((d, i) => <li key={i}>{d}</li>)}</ul></div>}
          {rec.sideEffects.length > 0 && <div><div className="item-section-title">Auswirkungen auf andere Werte</div><div className="chips">{rec.sideEffects.map((d) => <span key={d.key} className="chip"><span className="en" lang="en">{d.label}</span><Delta value={d.delta} higherIsBetter={d.higherIsBetter} /></span>)}</div></div>}
          {rec.downsides.length > 0 && <div><div className="item-section-title">Nachteile</div><ul className="bullets down">{rec.downsides.map((d, i) => <li key={i}>{d}</li>)}</ul></div>}
          {rec.stillOpen.length > 0 && <div><div className="item-section-title">Bleibt danach offen</div><ul className="bullets">{rec.stillOpen.map((d, i) => <li key={i}>{d}</li>)}</ul></div>}
          <div><div className="item-section-title">Nicht berechnet</div><ul className="bullets">{rec.unknowns.map((d, i) => <li key={i} className="muted">{d}</li>)}</ul></div>
          <p className="small"><span className="label">Geschätzte Kosten: </span>{rec.cost.cap != null ? <>bis {fmt(rec.cost.cap)} {currency(rec.cost.currency)} <Prov p="estimated" source={rec.cost.basis} /></> : <span className="muted">unbekannt <Prov p="unknown" short /> – {rec.cost.note}</span>}</p>
        </>
      )}
      {children}
      {actions && <div className="row tight">{actions}</div>}
    </article>
  );
}

// ---------------------------------------------------------------- Bewertung eines Kandidaten
export function VerdictBox({ v }: { v: C.Verdict }) {
  return (
    <div className={`verdict ${v.rating}`}>
      <div className="grow stack tight">
        <div className="row tight"><span className="verdict-label">{v.ratingLabel}</span><Tip text="Punktwert: Abbau offener Bedarfe minus neu gerissene Lücken, gleiche Gewichte wie im Gear-Optimizer."><span className="badge num">{fmt(v.score)} Pkt.</span></Tip></div>
        <p className="small">{v.headline}</p>
      </div>
    </div>
  );
}
export function EvaluationView({ e, footer }: { e: Evaluation; footer?: ReactNode }) {
  const v = e.verdict;
  return (
    <div className="stack">
      <VerdictBox v={v} />
      <div className="compare">
        <div><div className="compare-col-title">Aktuell · {e.slotLabel}</div>{e.current ? <div className="panel"><div className="panel-body"><ItemSheet item={e.current} /></div></div> : <Note>Slot ist leer.</Note>}</div>
        <div><div className="compare-col-title">Kandidat{e.price ? ` · ${fmtPrice(e.price)}` : ''}</div><div className="panel accent"><div className="panel-body"><ItemSheet item={e.candidate} /></div></div></div>
      </div>
      <div><div className="item-section-title">Auswirkungen auf deine Werte</div><DeltaTable deltas={e.deltas} /></div>
      {e.modDiff.length > 0 && (
        <div className="table-wrap">
          <table className="table">
            <thead><tr><th>Modifikator</th><th className="r">Aktuell</th><th className="r">Kandidat</th><th className="r">Differenz</th></tr></thead>
            <tbody>{e.modDiff.map((m) => <tr key={m.template}><td className="en" lang="en">{m.text}</td><td className="r num">{fmt(m.old)}</td><td className="r num">{fmt(m.new)}</td><td className="r">{m.delta != null ? <Delta value={m.delta} /> : '–'}</td></tr>)}</tbody>
          </table>
        </div>
      )}
      <div className="grid c2">
        <div className="stack tight">
          <div className="item-section-title">Dafür spricht</div>
          {v.pros.length ? <ul className="bullets up">{v.pros.map((p, i) => <li key={i}>{p}</li>)}</ul> : <p className="small muted">Nichts Berechenbares.</p>}
          <div className="item-section-title">Dagegen spricht</div>
          {v.cons.length ? <ul className="bullets down">{v.cons.map((p, i) => <li key={i}>{p}</li>)}</ul> : <p className="small muted">Keine berechenbaren Nachteile.</p>}
        </div>
        <div className="stack tight">
          <div className="item-section-title">Anforderungen nach dem Tausch</div>
          <ul className="bullets">{e.requirements.map((r, i) => <li key={i} className={r.ok ? '' : 'down'}><strong>{r.ok ? 'Erfüllt' : 'Nicht erfüllt'}</strong> – {r.label}: {r.detail}</li>)}</ul>
          {v.targetFit && <><div className="item-section-title">Passung zum Ziel-Build</div><p className="small">{v.targetFit.matched} von {v.targetFit.total} Ziel-Modifikatoren erfüllt (aktuelles Item: {v.targetFit.before}).{v.targetFit.missing.length ? <span className="muted en"> Fehlt: {v.targetFit.missing.join(' · ')}</span> : null}</p></>}
          <div className="item-section-title">Preis</div>
          <p className="small">{v.priceNote}</p>
        </div>
      </div>
      <Note>{e.dps.note}{v.notEvaluated.length ? <> Nicht bewertet: {v.notEvaluated.join(' · ')}</> : null}</Note>
      {footer}
    </div>
  );
}

// ---------------------------------------------------------------- Eingabe von Items und Preisen
export interface PriceDraft { amount: number | null; currency: string }
export const priceOf = (p: PriceDraft) => (p.amount && p.amount > 0 ? { amount: p.amount, currency: p.currency } : null);
export function PriceInput({ value, onChange, label = 'Preis' }: { value: PriceDraft; onChange: (p: PriceDraft) => void; label?: string }) {
  return (
    <div className="row tight nowrap bottom">
      <NumField label={label} value={value.amount} min={0} onChange={(amount) => onChange({ ...value, amount })} />
      <SelectField label="Währung" value={value.currency} onChange={(currency) => onChange({ ...value, currency })} options={[{ value: 'divine', label: 'Divine' }, { value: 'exalted', label: 'Exalted' }, { value: 'chaos', label: 'Chaos' }]} />
    </div>
  );
}

export interface ItemDraft { name: string; baseType: string; rarity: C.Rarity; itemLevel: number | null; quality: number | null; corrupted: boolean; sockets: number | null; runes: string; mods: { kind: C.ModKind; text: string }[]; props: C.ItemProps; requirements: C.Requirements }
export const emptyDraft = (): ItemDraft => ({ name: '', baseType: '', rarity: 'rare', itemLevel: null, quality: null, corrupted: false, sockets: null, runes: '', mods: [{ kind: 'explicit', text: '' }], props: {}, requirements: {} });
export const draftFromItem = (i: C.Item): ItemDraft => ({ name: i.name, baseType: i.baseType, rarity: i.rarity, itemLevel: i.itemLevel ?? null, quality: i.quality ?? null, corrupted: !!i.corrupted, sockets: i.sockets ?? null, runes: (i.runes ?? []).join(', '), mods: i.mods.map((m) => ({ kind: m.kind, text: m.text })), props: { ...i.props }, requirements: { ...i.requirements } });
export type ItemInputValue = { mode: 'text'; text: string } | { mode: 'form'; draft: ItemDraft };
/** Wandelt die Eingabe in den Körper der API-Anfrage. */
export function itemPayload(v: ItemInputValue): { text?: string; draft?: unknown } {
  if (v.mode === 'text') return { text: v.text };
  const d = v.draft;
  return { draft: { ...d, runes: d.runes.split(',').map((s) => s.trim()).filter(Boolean), mods: d.mods.filter((m) => m.text.trim()) } };
}
export const itemInputFilled = (v: ItemInputValue) => (v.mode === 'text' ? v.text.trim().length > 0 : v.draft.baseType.trim().length > 0 || v.draft.mods.some((m) => m.text.trim()));

const PROP_FIELDS: [keyof C.ItemProps, string][] = [['energyShield', 'Energy Shield'], ['armour', 'Armour'], ['evasion', 'Evasion Rating'], ['spirit', 'Spirit'], ['ward', 'Runic Ward']];
const REQ_FIELDS: [keyof C.Requirements, string][] = [['level', 'Required Level'], ['str', 'Required Str'], ['dex', 'Required Dex'], ['int', 'Required Int']];

/** Item eintragen: als kopierter Text aus dem Spiel oder über ein Formular mit Vorschlägen aus den Spieldaten. */
export function ItemInput({ value, onChange, category }: { value: ItemInputValue; onChange: (v: ItemInputValue) => void; category?: string }) {
  const [bases, setBases] = useState<{ name: string }[]>([]);
  const [families, setFamilies] = useState<{ group: string; affix: string; templates: string[]; top: { level: number; ranges: number[][][] } }[]>([]);
  const draft = value.mode === 'form' ? value.draft : null;
  const baseType = draft?.baseType ?? '';
  const ilvl = draft?.itemLevel ?? 100;
  useEffect(() => {
    if (value.mode !== 'form') return;
    const t = setTimeout(() => { api(`/gamedata/bases?category=${encodeURIComponent(category ?? '')}&q=${encodeURIComponent(baseType)}`).then(setBases, () => setBases([])); }, 200);
    return () => clearTimeout(t);
  }, [value.mode, baseType, category]);
  useEffect(() => {
    if (value.mode !== 'form') return;
    api(`/gamedata/mods?category=${encodeURIComponent(category ?? 'other')}&base=${encodeURIComponent(baseType)}&ilvl=${ilvl}`).then(setFamilies, () => setFamilies([]));
  }, [value.mode, baseType, category, ilvl]);
  const set = (patch: Partial<ItemDraft>) => draft && onChange({ mode: 'form', draft: { ...draft, ...patch } });
  return (
    <div className="stack">
      <Tabs label="Art der Eingabe" value={value.mode} onChange={(m) => onChange(m === 'text' ? { mode: 'text', text: '' } : { mode: 'form', draft: emptyDraft() })} tabs={[{ id: 'text', label: 'Aus dem Spiel einfügen' }, { id: 'form', label: 'Manuell eintragen' }]} />
      {value.mode === 'text' && (
        <TextArea label="Item-Text" mono rows={12} value={value.text} onChange={(text) => onChange({ mode: 'text', text })} placeholder={'Item Class: Gloves\nRarity: Rare\n…'} hint="Im Spiel mit der Maus über das Item fahren und Strg+C drücken (Strg+Alt+C zeigt zusätzlich die Tiers), dann hier einfügen. Auch das Item-Format aus Path of Building wird erkannt." />
      )}
      {draft && (
        <>
          <div className="form-grid">
            <TextField label="Name" value={draft.name} onChange={(name) => set({ name })} placeholder="z. B. Storm Loop" />
            <TextField label="Base Type" value={draft.baseType} onChange={(b) => set({ baseType: b })} list="base-options" placeholder="z. B. Sapphire Ring" hint="Vorschläge aus den Spieldaten" />
            <datalist id="base-options">{bases.map((b) => <option key={b.name} value={b.name} />)}</datalist>
            <SelectField label="Rarity" value={draft.rarity} onChange={(rarity) => set({ rarity })} options={Object.entries(RARITY_LABEL).map(([value, label]) => ({ value: value as C.Rarity, label }))} />
            <NumField label="Item Level" value={draft.itemLevel} min={1} max={100} onChange={(itemLevel) => set({ itemLevel })} />
            <NumField label="Quality (%)" value={draft.quality} min={0} max={40} onChange={(quality) => set({ quality })} />
            <NumField label="Rune Sockets" value={draft.sockets} min={0} max={6} onChange={(sockets) => set({ sockets })} />
            {PROP_FIELDS.map(([k, label]) => <NumField key={k} label={label} value={draft.props[k] ?? null} min={0} onChange={(v) => set({ props: { ...draft.props, [k]: v ?? undefined } })} />)}
            {REQ_FIELDS.map(([k, label]) => <NumField key={k} label={label} value={draft.requirements[k] ?? null} min={0} onChange={(v) => set({ requirements: { ...draft.requirements, [k]: v ?? undefined } })} />)}
            <TextField label="Runes" value={draft.runes} onChange={(runes) => set({ runes })} placeholder="durch Komma getrennt" />
          </div>
          <label className="check"><input type="checkbox" checked={draft.corrupted} onChange={(e) => set({ corrupted: e.target.checked })} /><span>Corrupted</span></label>
          <div className="stack tight">
            <div className="label">Modifikatoren (englischer Originaltext mit Wert, z. B. „+35% to Lightning Resistance“)</div>
            <datalist id="mod-options">{families.flatMap((f) => f.templates.map((t) => <option key={`${f.group}-${t}`} value={t.replace(/#/g, () => String(f.top.ranges[0]?.[0]?.[0] ?? ''))} label={`${f.affix === 'prefix' ? 'Prefix' : 'Suffix'} · höchste Stufe ab ilvl ${f.top.level}`} />))}</datalist>
            {draft.mods.map((m, i) => (
              <div className="row tight nowrap" key={i}>
                <select className="select auto" aria-label="Art des Modifikators" value={m.kind} onChange={(e) => set({ mods: draft.mods.map((x, j) => (j === i ? { ...x, kind: e.target.value as C.ModKind } : x)) })}>
                  <option value="explicit">Explicit</option><option value="implicit">Implicit</option><option value="rune">Rune</option><option value="enchant">Enchant</option>
                </select>
                <input className="input en" aria-label={`Modifikator ${i + 1}`} list="mod-options" value={m.text} placeholder="+# to maximum Life" onChange={(e) => set({ mods: draft.mods.map((x, j) => (j === i ? { ...x, text: e.target.value } : x)) })} />
                <Button variant="ghost" iconOnly icon={<Trash2 />} onClick={() => set({ mods: draft.mods.filter((_, j) => j !== i) })}>Modifikator entfernen</Button>
              </div>
            ))}
            <div><Button size="sm" icon={<Plus />} onClick={() => set({ mods: [...draft.mods, { kind: 'explicit', text: '' }] })}>Modifikator hinzufügen</Button></div>
            <p className="xs faint">Stufe und Prefix/Suffix werden beim Speichern aus den Spieldaten bestimmt ({families.length} mögliche Modifikator-Familien für diese Basis).</p>
          </div>
        </>
      )}
    </div>
  );
}
export const LinkBtn = ({ to, children, primary }: { to: string; children: ReactNode; primary?: boolean }) => <Link className={`btn sm${primary ? ' primary' : ''}`} to={to}>{children}</Link>;
export { Field };
