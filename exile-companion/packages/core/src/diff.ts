// Vergleich zweier Charakterstände: erkennt Änderungen an Ausrüstung, Werten, Skills und Level.
import { CORE_STATS, STAT_LABELS, slotLabel, type CharacterState, type Item } from './types.ts';

export interface ItemChange {
  slot: string;
  slotLabel: string;
  type: 'added' | 'removed' | 'replaced' | 'modified';
  before?: { name: string; baseType: string };
  after?: { name: string; baseType: string };
  modChanges: { text: string; change: 'added' | 'removed' | 'changed'; before?: number; after?: number }[];
}

export interface StateDiff {
  levelChange?: { before: number; after: number };
  itemChanges: ItemChange[];
  statChanges: { key: string; label: string; before: number | null; after: number | null }[];
  skillChanges: { name: string; change: string }[];
  summary: string;
  hasChanges: boolean;
}

const itemKey = (i: Item) => `${i.name}|${i.baseType}|${i.mods.map((m) => m.text).sort().join('|')}|${i.quality ?? ''}|${i.props.armour ?? ''}|${i.props.evasion ?? ''}|${i.props.energyShield ?? ''}|${(i.runes ?? []).join(',')}`;
const head = (i: Item) => ({ name: i.name || i.baseType, baseType: i.baseType });
const v0 = (vals: number[]) => (vals.length ? vals[0] : undefined);

function modChanges(a: Item, b: Item): ItemChange['modChanges'] {
  const out: ItemChange['modChanges'] = [];
  const am = new Map(a.mods.map((m) => [m.template, m]));
  const bm = new Map(b.mods.map((m) => [m.template, m]));
  for (const [t, m] of bm) {
    const old = am.get(t);
    if (!old) out.push({ text: m.text, change: 'added', after: v0(m.values) });
    else if (old.text !== m.text) out.push({ text: m.text, change: 'changed', before: v0(old.values), after: v0(m.values) });
  }
  for (const [t, m] of am) if (!bm.has(t)) out.push({ text: m.text, change: 'removed', before: v0(m.values) });
  return out;
}

export function diffStates(prev: CharacterState, next: CharacterState): StateDiff {
  const itemChanges: ItemChange[] = [];
  const slots = new Set([...prev.items, ...next.items].map((i) => i.slot).filter(Boolean) as string[]);
  for (const slot of slots) {
    const a = prev.items.find((i) => i.slot === slot);
    const b = next.items.find((i) => i.slot === slot);
    if (a && !b) itemChanges.push({ slot, slotLabel: slotLabel(slot), type: 'removed', before: head(a), modChanges: [] });
    else if (!a && b) itemChanges.push({ slot, slotLabel: slotLabel(slot), type: 'added', after: head(b), modChanges: [] });
    else if (a && b && itemKey(a) !== itemKey(b)) {
      const same = a.name === b.name && a.baseType === b.baseType;
      itemChanges.push({ slot, slotLabel: slotLabel(slot), type: same ? 'modified' : 'replaced', before: head(a), after: head(b), modChanges: modChanges(a, b) });
    }
  }
  const statChanges = CORE_STATS.filter((k) => (prev.stats[k]?.value ?? null) !== (next.stats[k]?.value ?? null)).map((k) => ({
    key: k, label: STAT_LABELS[k], before: prev.stats[k]?.value ?? null, after: next.stats[k]?.value ?? null,
  }));
  const skillChanges: StateDiff['skillChanges'] = [];
  const ps = new Map(prev.skills.map((s) => [s.name.toLowerCase(), s]));
  const ns = new Map(next.skills.map((s) => [s.name.toLowerCase(), s]));
  for (const [k, s] of ns) {
    const o = ps.get(k);
    if (!o) { skillChanges.push({ name: s.name, change: 'neu hinzugefügt' }); continue; }
    const parts: string[] = [];
    if (o.level !== s.level) parts.push(`Level ${o.level} → ${s.level}`);
    const os = o.supports.map((x) => x.name).sort().join(', ');
    const nsup = s.supports.map((x) => x.name).sort().join(', ');
    if (os !== nsup) parts.push(`Supports: ${os || '–'} → ${nsup || '–'}`);
    if (o.weaponSet !== s.weaponSet) parts.push(`Weapon Set ${o.weaponSet} → ${s.weaponSet}`);
    if (o.enabled !== s.enabled) parts.push(s.enabled ? 'aktiviert' : 'deaktiviert');
    if (parts.length) skillChanges.push({ name: s.name, change: parts.join('; ') });
  }
  for (const [k, s] of ps) if (!ns.has(k)) skillChanges.push({ name: s.name, change: 'entfernt' });
  const levelChange = prev.level !== next.level ? { before: prev.level, after: next.level } : undefined;
  const parts: string[] = [];
  if (levelChange) parts.push(`Level ${levelChange.before} → ${levelChange.after}`);
  if (itemChanges.length) parts.push(`${itemChanges.length} ${itemChanges.length === 1 ? 'Slot' : 'Slots'} geändert`);
  if (statChanges.length) parts.push(`${statChanges.length} ${statChanges.length === 1 ? 'Wert' : 'Werte'} geändert`);
  if (skillChanges.length) parts.push(`${skillChanges.length} ${skillChanges.length === 1 ? 'Skill' : 'Skills'} geändert`);
  return { levelChange, itemChanges, statChanges, skillChanges, summary: parts.join(' · ') || 'Keine Änderungen', hasChanges: parts.length > 0 };
}
