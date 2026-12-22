// Deterministische Stat-Logik: Beiträge der Ausrüstung, Simulation eines Item-Tauschs, Anforderungen.
// Jede Zahl trägt eine Herkunft (exakt / berechnet / geschätzt / unbekannt).
import { DEFENSE_EXTRA_KEYS, EFFECT_LABELS, OFFENSE_KEYS, effectsOf, type EffectKey } from './modtext.ts';
import {
  CORE_STATS, STAT_LABELS, slotLabel,
  type CharacterState, type CoreStat, type GameRules, type GlobalMultipliers, type Item, type Provenance,
  type SkillSetup, type SlotId, type StatValue,
} from './types.ts';

export type EffectTotals = Partial<Record<EffectKey, number>>;

const ARMOUR_CATS = new Set(['helmet', 'body', 'gloves', 'boots', 'shield', 'focus', 'buckler']);

/** Alle globalen Beiträge eines Items: Modifikatoren + Eigenschaften (lokale Defensivwerte, Spirit der Basis). */
export function itemEffects(item: Item | undefined): EffectTotals {
  const out: EffectTotals = {};
  if (!item) return out;
  const add = (key: EffectKey, v: number | undefined) => {
    if (v) out[key] = (out[key] ?? 0) + v;
  };
  for (const mod of item.mods) {
    for (const e of effectsOf(mod.template, mod.values, item.category)) add(e.key, e.value);
  }
  if (ARMOUR_CATS.has(item.category)) {
    add('armour', item.props.armour);
    add('evasion', item.props.evasion);
    add('energyShield', item.props.energyShield);
  }
  add('spirit', item.props.spirit);
  return out;
}

/** Waffen-Set-2-Slots zählen nur, wenn das Set aktiv ist – für die Charakterwerte gilt Set 1. */
export function isActiveSlot(slot: string | undefined): boolean {
  return !!slot && slot !== 'weapon2' && slot !== 'offhand2';
}

export function gearTotals(items: Item[]): EffectTotals {
  const total: EffectTotals = {};
  for (const item of items) {
    if (!isActiveSlot(item.slot)) continue;
    for (const [k, v] of Object.entries(itemEffects(item))) total[k as EffectKey] = (total[k as EffectKey] ?? 0) + (v as number);
  }
  return total;
}

export interface GearContribution {
  key: EffectKey;
  label: string;
  total: number;
  bySlot: { slot: string; slotLabel: string; item: string; value: number }[];
}

/** Aufschlüsselung „welcher Slot liefert wie viel“ für einen Effekt. */
export function contributions(items: Item[], keys: EffectKey[]): GearContribution[] {
  return keys.map((key) => {
    const bySlot = items
      .filter((i) => isActiveSlot(i.slot))
      .map((i) => ({ slot: i.slot!, slotLabel: slotLabel(i.slot!), item: i.name || i.baseType, value: itemEffects(i)[key] ?? 0 }))
      .filter((c) => c.value !== 0);
    return { key, label: EFFECT_LABELS[key] ?? key, total: bySlot.reduce((s, c) => s + c.value, 0), bySlot };
  });
}

export function emptyStats(): Record<CoreStat, StatValue> {
  return Object.fromEntries(CORE_STATS.map((k) => [k, { value: null, provenance: 'unknown' as Provenance }])) as Record<CoreStat, StatValue>;
}
export function emptyMultipliers(): GlobalMultipliers {
  return { lifeInc: null, manaInc: null, energyShieldInc: null, armourInc: null, evasionInc: null, spiritInc: null };
}

// ------------------------------------------------------------------ Resistenzen
export interface ResistanceInfo {
  key: CoreStat;
  label: string;
  /** Ungedeckelter Gesamtwert laut Charakterbogen. */
  total: number | null;
  cap: number;
  effective: number | null;
  /** Fehlende Prozentpunkte bis zum Cap (0 = gedeckt). */
  missing: number | null;
  overcap: number | null;
  provenance: Provenance;
}

export function resistanceCaps(state: CharacterState, rules: GameRules): Record<'fireRes' | 'coldRes' | 'lightningRes' | 'chaosRes', number> {
  const g = gearTotals(state.items);
  const cap = (extra: number | undefined) => Math.min(rules.resistanceHardCap, rules.maxResistance + (extra ?? 0));
  return { fireRes: cap(g.maxFireRes), coldRes: cap(g.maxColdRes), lightningRes: cap(g.maxLightningRes), chaosRes: cap(g.maxChaosRes) };
}

export function resistances(state: CharacterState, rules: GameRules): ResistanceInfo[] {
  const caps = resistanceCaps(state, rules);
  return (['fireRes', 'coldRes', 'lightningRes', 'chaosRes'] as const).map((key) => {
    const s = state.stats[key];
    const total = s?.value ?? null;
    const cap = caps[key];
    return {
      key,
      label: STAT_LABELS[key],
      total,
      cap,
      effective: total === null ? null : Math.min(total, cap),
      missing: total === null ? null : Math.max(0, cap - total),
      overcap: total === null ? null : Math.max(0, total - cap),
      provenance: s?.provenance ?? 'unknown',
    };
  });
}

// ------------------------------------------------------------------ Anforderungen
export interface AttributeNeed {
  key: 'str' | 'dex' | 'int';
  label: string;
  current: number | null;
  required: number;
  missing: number | null;
  /** Was die höchste Anforderung stellt. */
  driver: string;
}

export function attributeNeeds(state: CharacterState, extraSkills: SkillSetup[] = []): AttributeNeed[] {
  return (['str', 'dex', 'int'] as const).map((key) => {
    let required = 0;
    let driver = '–';
    for (const item of state.items) {
      const r = item.requirements[key] ?? 0;
      if (r > required) { required = r; driver = `${item.name || item.baseType} (${slotLabel(item.slot ?? '')})`; }
    }
    const reqKey = key === 'str' ? 'reqStr' : key === 'dex' ? 'reqDex' : 'reqInt';
    for (const skill of [...state.skills, ...extraSkills]) {
      if (!skill.enabled) continue;
      const r = skill[reqKey] ?? 0;
      if (r > required) { required = r; driver = `${skill.name} (Level ${skill.level})`; }
      for (const sup of skill.supports) {
        const sr = (key === 'str' ? sup.reqStr : key === 'dex' ? sup.reqDex : sup.reqInt) ?? 0;
        if (sr > required) { required = sr; driver = `${sup.name} (Support von ${skill.name})`; }
      }
    }
    const current = state.stats[key]?.value ?? null;
    return { key, label: STAT_LABELS[key], current, required, missing: current === null ? null : Math.max(0, required - current), driver };
  });
}

export interface SpiritInfo {
  available: number | null;
  reserved: number;
  missing: number | null;
  free: number | null;
  skills: { name: string; cost: number; weaponSet: SkillSetup['weaponSet'] }[];
  provenance: Provenance;
}

/** Spirit-Bilanz. Skills, die nur in Set 2 liegen, reservieren dort – gerechnet wird der höhere der beiden Set-Bedarfe. */
export function spiritInfo(state: CharacterState, extraSkills: SkillSetup[] = []): SpiritInfo {
  const all = [...state.skills, ...extraSkills].filter((s) => s.enabled && s.spiritCost > 0);
  const both = all.filter((s) => s.weaponSet === 'both').reduce((a, s) => a + s.spiritCost, 0);
  const set1 = all.filter((s) => s.weaponSet === 1).reduce((a, s) => a + s.spiritCost, 0);
  const set2 = all.filter((s) => s.weaponSet === 2).reduce((a, s) => a + s.spiritCost, 0);
  const reserved = both + Math.max(set1, set2);
  const available = state.stats.spirit?.value ?? null;
  return {
    available,
    reserved,
    missing: available === null ? null : Math.max(0, reserved - available),
    free: available === null ? null : available - reserved,
    skills: all.map((s) => ({ name: s.name, cost: s.spiritCost, weaponSet: s.weaponSet })),
    provenance: state.stats.spirit?.provenance ?? 'unknown',
  };
}

// ------------------------------------------------------------------ Tausch-Simulation
export interface StatDelta {
  key: string;
  label: string;
  before: number | null;
  after: number | null;
  delta: number;
  provenance: Provenance;
  /** Erläuterung der Rechnung/Annahme. */
  note?: string;
  group: 'core' | 'defense' | 'offense';
  /** true = höher ist besser (für Farbgebung). */
  higherIsBetter: boolean;
}

export interface RequirementCheck {
  ok: boolean;
  label: string;
  detail: string;
}

export interface SwapResult {
  slot: SlotId;
  oldItem?: Item;
  newItem?: Item;
  deltas: StatDelta[];
  /** Zeilenweiser Vergleich aller Modifikatoren (nach Template). */
  modDiff: { template: string; text: string; old: number | null; new: number | null; delta: number | null }[];
  requirements: RequirementCheck[];
  /** Resistenzen/Attribute/Spirit nach dem Tausch (für Folgeprüfungen). */
  after: CharacterState;
  dps: { provenance: 'unknown'; note: string };
}

const mult = (inc: number | null) => 1 + (inc ?? 0) / 100;

function scaled(
  flatDelta: number, inc: number | null, label: string,
): { delta: number; provenance: Provenance; note: string } {
  if (inc === null) {
    return { delta: flatDelta, provenance: 'estimated', note: `${label}: Summe „increased“ unbekannt – gerechnet ohne Multiplikator (Untergrenze).` };
  }
  return {
    delta: Math.round(flatDelta * mult(inc)),
    provenance: inc === 0 ? 'calculated' : 'estimated',
    note: inc === 0 ? 'additiv gerechnet' : `mit ${inc}% increased gerechnet (Rundung im Spiel kann abweichen)`,
  };
}

/**
 * Simuliert den Tausch eines Items in einem Slot. Das Original wird nicht verändert.
 * newItem = undefined bedeutet: Slot leeren.
 */
export function simulateSwap(state: CharacterState, slot: SlotId, newItem: Item | undefined, rules: GameRules): SwapResult {
  const oldItem = state.items.find((i) => i.slot === slot);
  const active = isActiveSlot(slot);
  const oldE = active ? itemEffects(oldItem) : {};
  const newE = active ? itemEffects(newItem) : {};
  const d = (k: EffectKey) => (newE[k] ?? 0) - (oldE[k] ?? 0);
  const m: GlobalMultipliers = { ...state.multipliers };
  // Ändert der Tausch selbst die „increased“-Summen, wird der neue Wert verwendet
  const incAfter = (k: keyof GlobalMultipliers, ek: EffectKey) => (m[k] === null ? null : m[k]! + d(ek));
  const deltas: StatDelta[] = [];
  const after: CharacterState = structuredClone(state);
  after.items = after.items.filter((i) => i.slot !== slot);
  if (newItem) after.items.push({ ...structuredClone(newItem), slot });

  const pushCore = (key: CoreStat, delta: number, provenance: Provenance, note?: string) => {
    const before = state.stats[key]?.value ?? null;
    const baseProv = state.stats[key]?.provenance ?? 'unknown';
    const afterVal = before === null ? null : before + delta;
    after.stats[key] = { value: afterVal, provenance: before === null ? 'unknown' : provenance, source: 'Simulation' };
    if (delta !== 0) {
      deltas.push({
        key, label: STAT_LABELS[key], before, after: afterVal, delta,
        provenance: baseProv === 'unknown' && before === null ? provenance : provenance,
        note, group: 'core', higherIsBetter: true,
      });
    }
  };

  // Attribute (additiv, exakt aus Modifikatoren)
  for (const k of ['str', 'dex', 'int'] as const) pushCore(k, d(k), 'calculated', 'Summe der Attribut-Modifikatoren beider Items');
  // Resistenzen (additiv)
  for (const k of ['fireRes', 'coldRes', 'lightningRes', 'chaosRes'] as const) {
    pushCore(k, d(k), 'calculated', 'additiv; angezeigt wird der ungedeckelte Wert');
  }
  // Life: flach + 2 pro Strength, skaliert mit increased maximum Life
  {
    const flat = d('life') + d('str') * rules.lifePerStrength;
    const s = scaled(flat, incAfter('lifeInc', 'lifeInc'), 'Maximum Life');
    const incChange = d('lifeInc');
    pushCore('life', s.delta, incChange !== 0 ? 'estimated' : s.provenance,
      incChange !== 0 ? `${s.note}; zusätzlich ändert sich „increased maximum Life“ um ${incChange}% (Wirkung auf den Grundwert nicht eingerechnet)` : s.note);
  }
  {
    const flat = d('mana') + d('int') * rules.manaPerIntelligence;
    const s = scaled(flat, incAfter('manaInc', 'manaInc'), 'Maximum Mana');
    pushCore('mana', s.delta, d('manaInc') !== 0 ? 'estimated' : s.provenance, s.note);
  }
  for (const [k, mk, ek] of [
    ['energyShield', 'energyShieldInc', 'energyShieldInc'],
    ['armour', 'armourInc', 'armourInc'],
    ['evasion', 'evasionInc', 'evasionInc'],
  ] as const) {
    const s = scaled(d(k), incAfter(mk, ek), STAT_LABELS[k]);
    // Defensivwerte aus Item-Eigenschaften sind immer Näherungen (Umwandlungen, Rundung)
    pushCore(k, s.delta, s.delta === 0 ? 'calculated' : 'estimated',
      `${s.note}; Basiswert aus den Item-Eigenschaften`);
  }
  {
    const s = scaled(d('spirit'), incAfter('spiritInc', 'spiritInc'), 'Spirit');
    pushCore('spirit', s.delta, d('spiritInc') !== 0 ? 'estimated' : s.provenance, s.note);
  }

  for (const key of DEFENSE_EXTRA_KEYS) {
    const delta = d(key);
    if (delta !== 0) deltas.push({ key, label: EFFECT_LABELS[key] ?? key, before: oldE[key] ?? 0, after: newE[key] ?? 0, delta, provenance: 'calculated', note: 'Modifikator-Summe dieses Slots', group: 'defense', higherIsBetter: true });
  }
  for (const key of OFFENSE_KEYS) {
    const delta = d(key);
    if (delta !== 0) deltas.push({ key, label: EFFECT_LABELS[key] ?? key, before: oldE[key] ?? 0, after: newE[key] ?? 0, delta: Math.round(delta * 10) / 10, provenance: 'calculated', note: 'Modifikator-Summe dieses Slots; Auswirkung auf den Schaden nicht berechnet', group: 'offense', higherIsBetter: true });
  }

  // Zeilenweiser Mod-Vergleich
  const modMap = new Map<string, { text: string; old: number | null; new: number | null }>();
  const first = (item: Item | undefined, side: 'old' | 'new') => {
    for (const mod of item?.mods ?? []) {
      const e = modMap.get(mod.template) ?? { text: mod.text, old: null, new: null };
      const v = mod.values.length ? (mod.values.length > 1 ? (mod.values[0]! + mod.values[1]!) / 2 : mod.values[0]!) : 1;
      e[side] = (e[side] ?? 0) + v;
      if (side === 'new') e.text = mod.text;
      modMap.set(mod.template, e);
    }
  };
  first(oldItem, 'old');
  first(newItem, 'new');
  const modDiff = [...modMap.entries()].map(([template, e]) => ({
    template, text: e.text, old: e.old, new: e.new, delta: e.old !== null && e.new !== null ? Math.round((e.new - e.old) * 10) / 10 : null,
  }));

  // Anforderungen nach dem Tausch
  const requirements: RequirementCheck[] = [];
  if (newItem) {
    const lvl = newItem.requirements.level ?? 0;
    requirements.push({ ok: state.level >= lvl, label: 'Charakterlevel', detail: lvl ? `benötigt Level ${lvl}, Charakter ist Level ${state.level}` : 'keine Levelanforderung hinterlegt' });
  }
  for (const need of attributeNeeds(after)) {
    if (need.required === 0) continue;
    requirements.push({
      ok: need.missing === 0,
      label: need.label,
      detail: need.current === null ? `Wert unbekannt – benötigt ${need.required} für ${need.driver}`
        : need.missing === 0 ? `${need.current} / ${need.required} (höchste Anforderung: ${need.driver})`
        : `es fehlen ${need.missing} (${need.current} / ${need.required}) für ${need.driver}`,
    });
  }
  const sp = spiritInfo(after);
  if (sp.reserved > 0) {
    requirements.push({
      ok: sp.missing === 0,
      label: 'Spirit',
      detail: sp.available === null ? `Wert unbekannt – reserviert werden ${sp.reserved}` : sp.missing === 0 ? `${sp.available} verfügbar, ${sp.reserved} reserviert` : `es fehlen ${sp.missing} Spirit (${sp.available} / ${sp.reserved})`,
    });
  }
  for (const r of resistances(after, rules)) {
    if (r.key === 'chaosRes' || r.total === null) continue;
    requirements.push({ ok: r.missing === 0, label: r.label, detail: r.missing === 0 ? `${r.total}% (Cap ${r.cap}%)` : `${r.total}% – es fehlen ${r.missing} Prozentpunkte zum Cap` });
  }

  return {
    slot, oldItem, newItem, deltas, modDiff, requirements, after,
    dps: { provenance: 'unknown', note: 'Schadensänderung nicht berechenbar: Dafür wäre eine vollständige Schadenssimulation (Skills, Passivbaum, Gegnerwerte) nötig. Gezeigt werden die geänderten Modifikator-Summen.' },
  };
}

/** Wendet einen Tausch dauerhaft an (liefert neuen Zustand, Charakterwerte mit Simulations-Herkunft). */
export function applySwap(state: CharacterState, slot: SlotId, newItem: Item | undefined, rules: GameRules): CharacterState {
  return simulateSwap(state, slot, newItem, rules).after;
}
