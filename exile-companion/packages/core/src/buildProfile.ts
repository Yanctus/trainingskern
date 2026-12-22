// Build-Profil: Welche Schadenswerte wirken für diesen Build – und welche nicht?
//
// Abgeleitet wird das aus dem Build selbst, nicht aus einer Liste bekannter Builds: aus dem Hauptskill und seinen
// Typen in den Spieldaten, aus dem Passivbaum und aus den Items. Sicher ist dabei nur die Frage „wirkt ein Wert
// überhaupt?“ (Cast Speed tut nichts für einen Attack). Wie stark ein Wert wirkt, kann nur Path of Building rechnen –
// deshalb gibt es hier Punkte für passende Werte und ausdrücklich keine DPS-Zahl.
import type { GameData, RawGem } from './gamedata.ts';
import { EFFECT_LABELS, OFFENSE_KEYS, effectsOf, isLocalMod, parseModLine, type EffectKey } from './modtext.ts';
import { itemEffects } from './stats.ts';
import type { TreeIndex } from './tree.ts';
import type { CharacterState, Item, ItemCategory, PassiveTree, Provenance, SkillSetup, TargetBuild } from './types.ts';

export type SkillKind = 'attack' | 'spell' | 'minion' | 'unknown';
export type DamageType = 'physical' | 'fire' | 'cold' | 'lightning' | 'chaos';
export type Applies = 'full' | 'partial';

export const SKILL_KIND_LABEL: Record<SkillKind, string> = { attack: 'Attack', spell: 'Spell', minion: 'Minion', unknown: 'unbekannt' };
export const DAMAGE_TYPE_LABEL: Record<DamageType, string> = { physical: 'Physical', fire: 'Fire', cold: 'Cold', lightning: 'Lightning', chaos: 'Chaos' };

export interface ProfileDriver {
  key: EffectKey;
  label: string;
  applies: Applies;
  why: string;
  /** Wie oft der Build selbst diesen Wert nimmt: Punkte im Passivbaum, deren Summe und Items, die ihn tragen. */
  treeNodes: number;
  treeSum: number;
  items: number;
}

export interface BuildProfile {
  /** Woraus das Profil gelesen wurde. */
  basis: 'target' | 'character';
  buildName: string;
  /** false: Hauptskill fehlt oder ist nicht in den Spieldaten – dann gibt es keine Bewertung nach Schaden. */
  usable: boolean;
  kind: SkillKind;
  /** Englischer Spielbegriff zur Art (Attack, Spell, Minion). */
  kindLabel: string;
  mainSkill: { name: string; tags: string[]; supports: string[]; assumed: boolean; weaponSet: SkillSetup['weaponSet'] } | null;
  damageTypes: { type: DamageType; label: string; from: 'skill' | 'weapon' | 'build' }[];
  /** Werte, die für den Build wirken – die mit vollem Gewicht zuerst, dann nach Häufigkeit im Build. */
  drivers: ProfileDriver[];
  /** Offensive Werte, die für diesen Build nichts tun. */
  ignored: { key: EffectKey; label: string; why: string }[];
  notes: string[];
}

export interface ProfileInput {
  basis: 'target' | 'character';
  name: string;
  skills: SkillSetup[];
  tree?: PassiveTree;
  items: { category: ItemCategory; mods: { template: string; values: number[] }[] }[];
  /** Trefferchance des Charakters laut Path of Building in Prozent, falls bekannt. */
  hitChance: number | null;
}

const SLOT_CATEGORY: Record<string, ItemCategory> = {
  weapon1: 'weapon', weapon2: 'weapon', offhand1: 'focus', offhand2: 'focus', helmet: 'helmet', body: 'body', gloves: 'gloves', boots: 'boots',
  belt: 'belt', amulet: 'amulet', ring1: 'ring', ring2: 'ring', lifeFlask: 'lifeFlask', manaFlask: 'manaFlask',
};
const categoryOfSlot = (slot: string): ItemCategory => SLOT_CATEGORY[slot] ?? (slot.startsWith('jewel') ? 'jewel' : slot.startsWith('charm') ? 'charm' : 'other');

/** Der Ziel-Build ist die Vorlage, sobald er Skills mitbringt; sonst zählt, was der Charakter gerade spielt. */
export function profileInput(state: CharacterState, target: TargetBuild | undefined): ProfileInput {
  const hit = (stats: { key: string; value: number }[] | undefined) => stats?.find((s) => s.key === 'HitChance')?.value ?? null;
  if (target && target.skills.some((s) => s.enabled)) {
    return {
      basis: 'target', name: target.name, skills: target.skills, tree: target.tree ?? state.tree, hitChance: hit(state.customStats),
      items: target.items.map((i) => ({ category: categoryOfSlot(i.slot), mods: i.mods.map((m) => ({ template: m.template, values: [m.min ?? 1] })) })),
    };
  }
  return {
    basis: 'character', name: state.name || 'dein Charakter', skills: state.skills, tree: state.tree, hitChance: hit(state.customStats),
    items: state.items.map((i) => ({ category: i.category, mods: i.mods.map((m) => ({ template: m.template, values: m.values })) })),
  };
}

function kindOf(gem: RawGem | undefined): SkillKind {
  const t = gem?.types ?? [];
  if (!gem || gem.support) return 'unknown';
  if (t.includes('Minion') || t.includes('CreatesMinion')) return 'minion';
  if (t.includes('Attack')) return 'attack';
  if (t.includes('Spell')) return 'spell';
  return 'unknown';
}
/** Skills, die nur begleiten (Auren, Herolde, Flüche, Schreie) – nie der Hauptskill, wenn keiner markiert ist. */
const COMPANION_TYPES = ['Buff', 'Aura', 'Herald', 'Warcry', 'Meta', 'Mark', 'AppliesCurse', 'Banner', 'Travel'];
const TYPE_OF: Record<string, DamageType> = { Physical: 'physical', Fire: 'fire', Cold: 'cold', Lightning: 'lightning', Chaos: 'chaos' };
const ELEMENTS: DamageType[] = ['fire', 'cold', 'lightning'];
const ucfirst = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

const TYPE_INC: Partial<Record<EffectKey, DamageType>> = { physDamageInc: 'physical', fireDamageInc: 'fire', coldDamageInc: 'cold', lightningDamageInc: 'lightning', chaosDamageInc: 'chaos' };
const SPELL_LEVEL: Partial<Record<EffectKey, string>> = { fireSpellSkillLevel: 'Fire', coldSpellSkillLevel: 'Cold', lightningSpellSkillLevel: 'Lightning', chaosSpellSkillLevel: 'Chaos', physSpellSkillLevel: 'Physical' };
const SPELL_ONLY: EffectKey[] = ['spellDamageInc', 'spellDamageMore', 'castSpeedInc', 'spellCritChanceInc', 'spellCritDamageInc', 'spellSkillLevel', 'flatFireSpell', 'flatColdSpell', 'flatLightningSpell'];
const ATTACK_ONLY: EffectKey[] = ['attackSpeedInc', 'attackDamageInc', 'flatFireAttack', 'flatColdAttack', 'flatLightningAttack', 'flatPhysAttack', 'flatChaosAttack', 'attackSkillLevel', 'accuracy',
  'attackCritChanceInc', 'attackCritDamageInc', 'elementalAttackDamageInc', 'attackExtraFire', 'attackExtraCold', 'attackExtraLightning'];
const PENETRATION: Partial<Record<EffectKey, DamageType>> = { penFire: 'fire', penCold: 'cold', penLightning: 'lightning' };
const MINION_ONLY: EffectKey[] = ['minionDamageInc', 'minionSkillLevel'];

type Verdict = { applies: Applies | 'no'; why: string };

export function deriveBuildProfile(input: ProfileInput, gd: GameData, tree?: TreeIndex): BuildProfile {
  const notes: string[] = [];
  const enabled = input.skills.filter((s) => s.enabled);
  const base = { basis: input.basis, buildName: input.name, damageTypes: [], drivers: [], ignored: [] } as Pick<BuildProfile, 'basis' | 'buildName' | 'damageTypes' | 'drivers' | 'ignored'>;

  let main = enabled.find((s) => s.isMain);
  let assumed = false;
  if (main && kindOf(gd.findGem(main.name)) === 'unknown') {
    notes.push(`Der Hauptskill „${main.name}“ steht nicht als Attack, Spell oder Minion in den Spieldaten – wofür er Schaden braucht, lässt sich daraus nicht ablesen.`);
    return { ...base, usable: false, kind: 'unknown', kindLabel: SKILL_KIND_LABEL.unknown, mainSkill: { name: main.name, tags: [], supports: main.supports.map((s) => s.name), assumed: false, weaponSet: main.weaponSet }, notes };
  }
  if (!main) {
    const usable = enabled.filter((s) => { const g = gd.findGem(s.name); const k = kindOf(g); return k === 'minion' || (k !== 'unknown' && !COMPANION_TYPES.some((t) => g!.types!.includes(t)) && !s.spiritCost); });
    main = [...usable].sort((a, b) => b.supports.length - a.supports.length || b.level - a.level)[0];
    assumed = !!main;
  }
  if (!main) {
    notes.push(enabled.length ? 'Unter den Skills ist kein Attack, Spell oder Minion-Skill, der als Hauptskill in Frage kommt.' : 'Es sind keine Skills hinterlegt – ohne Hauptskill lässt sich nicht sagen, welche Schadenswerte wirken.');
    return { ...base, usable: false, kind: 'unknown', kindLabel: SKILL_KIND_LABEL.unknown, mainSkill: null, notes };
  }
  const gem = gd.findGem(main.name)!;
  const kind = kindOf(gem);
  const types = gem.types ?? [];
  if (assumed) notes.push(`Kein Skill ist als Hauptskill markiert. Angenommen wird „${main.name}“ – der Skill mit den meisten Support Gems. Unter „Skills & Support Gems“ kannst du den Hauptskill festlegen.`);

  // Was der Build selbst nimmt: Passivbaum und Items.
  const seen = new Map<EffectKey, { treeNodes: number; treeSum: number; items: number }>();
  const ev = (k: EffectKey) => { let e = seen.get(k); if (!e) seen.set(k, (e = { treeNodes: 0, treeSum: 0, items: 0 })); return e; };
  let unknownNodes = 0;
  if (tree && input.tree) {
    for (const id of new Set(input.tree.nodes)) {
      const node = tree.byId.get(id);
      if (!node) { unknownNodes++; continue; }
      for (const line of node.stats) {
        const { template, values } = parseModLine(line);
        for (const e of effectsOf(template, values, 'jewel')) { const x = ev(e.key); x.treeNodes++; x.treeSum += e.value; }
      }
    }
  }
  for (const item of input.items) {
    const keys = new Set<EffectKey>();
    for (const m of item.mods) for (const e of effectsOf(m.template, m.values, item.category)) keys.add(e.key);
    for (const k of keys) ev(k).items++;
  }
  if (!input.tree?.nodes.length) notes.push('Kein Passive Tree hinterlegt – wie oft der Build einen Wert im Baum nimmt, fehlt in dieser Übersicht.');
  else if (unknownNodes) notes.push(unknownNodes === 1 ? '1 Punkt des Passive Tree steht nicht in den Baumdaten dieser Spielversion und fehlt in der Zählung.' : `${unknownNodes} Punkte des Passive Tree stehen nicht in den Baumdaten dieser Spielversion und fehlen in der Zählung.`);

  // Schadensarten: aus dem Skill, bei Attacks aus der Waffe, dazu was der Build an Schaden hinzufügt.
  const damageTypes: BuildProfile['damageTypes'] = [];
  const addType = (type: DamageType, from: 'skill' | 'weapon' | 'build') => { if (!damageTypes.some((d) => d.type === type)) damageTypes.push({ type, label: DAMAGE_TYPE_LABEL[type], from }); };
  if (kind !== 'minion') {
    for (const [t, d] of Object.entries(TYPE_OF)) if (types.includes(t)) addType(d, 'skill');
    if (kind === 'attack') addType('physical', 'weapon');
    for (const d of ['fire', 'cold', 'lightning', 'chaos'] as const) {
      const used = (k: string) => { const e = seen.get(k as EffectKey); return !!e && e.items + e.treeNodes > 0; };
      const own = kind === 'attack' ? [`flat${ucfirst(d)}Attack`, `attackExtra${ucfirst(d)}`] : d === 'chaos' ? [] : [`flat${ucfirst(d)}Spell`];
      if (used(`extra${ucfirst(d)}`) || own.some(used)) addType(d, 'build');
    }
  }
  const has = (d: DamageType) => damageTypes.some((x) => x.type === d);
  const typeLabel = (d: DamageType) => DAMAGE_TYPE_LABEL[d];

  const verdict = (key: EffectKey): Verdict => {
    if (kind === 'minion') return MINION_ONLY.includes(key) ? { applies: 'full', why: 'wirkt auf deine Minions' } : { applies: 'no', why: 'wirkt auf deinen eigenen Schaden, nicht auf den deiner Minions' };
    if (MINION_ONLY.includes(key)) return { applies: 'no', why: 'wirkt nur auf Minions' };
    if (kind === 'attack' && (SPELL_ONLY.includes(key) || key in SPELL_LEVEL)) return { applies: 'no', why: 'wirkt nur auf Spells – dein Hauptskill ist ein Attack' };
    if (kind === 'spell' && (ATTACK_ONLY.includes(key) || key === 'meleeSkillLevel')) return { applies: 'no', why: 'wirkt nur auf Attacks – dein Hauptskill ist ein Spell' };
    if (key === 'accuracy') {
      if (input.hitChance != null && input.hitChance >= 100) return { applies: 'no', why: 'deine Trefferchance steht laut Path of Building schon bei 100 %' };
      if (input.hitChance != null) return { applies: 'full', why: `deine Trefferchance liegt laut Path of Building bei ${Math.round(input.hitChance)} %` };
      return { applies: 'partial', why: 'hilft nur, solange deine Trefferchance unter 100 % liegt – die ist hier nicht bekannt' };
    }
    const t = TYPE_INC[key];
    if (t) {
      if (!has(t)) return { applies: 'no', why: `dein Build macht nach diesen Daten keinen ${typeLabel(t)}-Schaden` };
      return damageTypes.length === 1 ? { applies: 'full', why: `dein Schaden ist ${typeLabel(t)}` } : { applies: 'partial', why: `wirkt nur auf den ${typeLabel(t)}-Anteil deines Schadens` };
    }
    const pen = PENETRATION[key];
    if (pen) {
      if (!has(pen)) return { applies: 'no', why: `dein Build macht nach diesen Daten keinen ${typeLabel(pen)}-Schaden` };
      return damageTypes.length === 1 ? { applies: 'full', why: `dein Schaden ist ${typeLabel(pen)}` } : { applies: 'partial', why: `wirkt nur auf den ${typeLabel(pen)}-Anteil deines Schadens` };
    }
    if (key === 'projectileDamageInc') return types.includes('Projectile') ? { applies: 'full', why: 'dein Hauptskill ist ein Projectile Skill' } : { applies: 'no', why: 'dein Hauptskill ist kein Projectile Skill' };
    if (key === 'elementalDamageInc' || key === 'elementalAttackDamageInc' || key === 'penElemental') {
      const el = ELEMENTS.filter(has);
      if (!el.length) return { applies: 'no', why: 'dein Build macht nach diesen Daten keinen Elementarschaden' };
      return el.length === damageTypes.length ? { applies: 'full', why: 'dein Schaden ist elementar' } : { applies: 'partial', why: 'wirkt nur auf den elementaren Anteil deines Schadens' };
    }
    const lvl = SPELL_LEVEL[key];
    if (lvl) return types.includes(lvl) ? { applies: 'full', why: `dein Hauptskill ist ein ${lvl} Spell` } : { applies: 'no', why: `dein Hauptskill ist kein ${lvl} Spell` };
    if (key === 'meleeSkillLevel') return types.includes('Melee') ? { applies: 'full', why: 'dein Hauptskill ist ein Melee Skill' } : { applies: 'no', why: 'dein Hauptskill ist kein Melee Skill' };
    if (key === 'projectileSkillLevel') return types.includes('Projectile') ? { applies: 'full', why: 'dein Hauptskill ist ein Projectile Skill' } : { applies: 'no', why: 'dein Hauptskill ist kein Projectile Skill' };
    if (key.startsWith('flat')) return { applies: 'full', why: key.endsWith('Spell') ? 'fügt deinen Spells Schaden hinzu' : 'fügt deinen Attacks Schaden hinzu' };
    if (key.startsWith('extra')) return { applies: 'full', why: 'gilt für jeden Treffer' };
    if (key.startsWith('attackExtra')) return { applies: 'full', why: 'gilt für jeden Treffer deiner Attacks' };
    if (/^(crit|spellCrit|attackCrit)/.test(key)) return { applies: 'full', why: 'Treffer deines Hauptskills können kritisch treffen' };
    return { applies: 'full', why: kind === 'attack' ? 'dein Hauptskill ist ein Attack' : 'dein Hauptskill ist ein Spell' };
  };

  const drivers: ProfileDriver[] = [];
  const ignored: BuildProfile['ignored'] = [];
  for (const key of OFFENSE_KEYS) {
    const v = verdict(key);
    const label = EFFECT_LABELS[key] ?? key;
    if (v.applies === 'no') ignored.push({ key, label, why: v.why });
    else drivers.push({ key, label, applies: v.applies, why: v.why, ...(seen.get(key) ?? { treeNodes: 0, treeSum: 0, items: 0 }) });
  }
  drivers.sort((a, b) => Number(b.applies === 'full') - Number(a.applies === 'full') || (b.treeNodes + b.items) - (a.treeNodes + a.items) || a.label.localeCompare(b.label));
  if (kind !== 'minion' && damageTypes.length > 1) notes.push('Der Build mischt mehrere Schadensarten. Wie groß die Anteile sind, weiß nur Path of Building – Werte für eine einzelne Schadensart zählen hier deshalb halb.');
  if (kind !== 'minion') notes.push('Wandelt der Build Schaden um (Conversion durch Support Gems, Uniques oder den Baum), erkennt die App das nicht.');

  return {
    ...base, usable: true, kind, kindLabel: SKILL_KIND_LABEL[kind],
    mainSkill: { name: main.name, tags: gem.tagString ? gem.tagString.split(',').map((s) => s.trim()).filter(Boolean) : [], supports: main.supports.map((s) => s.name), assumed, weaponSet: main.weaponSet },
    damageTypes, drivers, ignored, notes,
  };
}

// ------------------------------------------------------------------ Schadens-Punkte eines Items
export interface FitPart {
  key: EffectKey;
  label: string;
  /** Wert auf dem Item (bei Vergleichen: Unterschied zum heutigen Item). */
  value: number;
  applies: Applies;
  points: number;
  /** Für diesen Wert gibt es in den Spieldaten keinen Vergleichswert – er zählt pauschal als ein bestmöglicher Wert. */
  unscaled?: boolean;
}
export interface DamageFit {
  /** 100 Punkte = ein bestmöglicher Wert, der für den Build voll wirkt (gemessen am Itemtyp, sonst am besten Wert im Spiel). */
  points: number;
  parts: FitPart[];
  /** Offensive Werte auf dem Item, die für den Build nichts tun. */
  ignored: { key: EffectKey; label: string; value: number; why: string }[];
  /** Zeilen, die nach Schaden aussehen, die die App aber nicht einordnen kann (bedingte Werte, Besonderheiten) – ohne Punkte. */
  unrated: string[];
}

const refCache = new WeakMap<GameData, Map<string, Partial<Record<EffectKey, number>>>>();
/** Bestmöglicher Wert je Effekt auf einem Itemtyp – höchste Stufe der Modifikator-Familien aus den Spieldaten. */
function referenceRolls(gd: GameData, tags: string[], category: ItemCategory): Partial<Record<EffectKey, number>> {
  let cache = refCache.get(gd);
  if (!cache) refCache.set(gd, (cache = new Map()));
  const id = `${category}|${[...tags].sort().join(',')}`;
  let ref = cache.get(id);
  if (ref) return ref;
  ref = {};
  for (const f of gd.rollableFamilies(tags, 100, category === 'jewel' ? 'jewel' : 'item')) {
    const top = f.tiers[f.tiers.length - 1];
    if (!top) continue;
    f.templates.forEach((tpl, i) => {
      for (const e of effectsOf(tpl, (top.ranges[i] ?? []).map((r) => r[1]), category)) if (e.value > (ref![e.key] ?? 0)) ref![e.key] = e.value;
    });
  }
  cache.set(id, ref);
  return ref;
}
type Refs = Partial<Record<EffectKey, number>>;
const globalCache = new WeakMap<GameData, { gear: Refs; all: Refs }>();
/** Die besten Werte über alle Itemtypen: einmal nur Ausrüstung, einmal mit Jewels und Sonderwegen (z. B. Essences). */
function globalReferences(gd: GameData): { gear: Refs; all: Refs } {
  let g = globalCache.get(gd);
  if (g) return g;
  const gear: Refs = {}; const all: Refs = {};
  const seen = new Set<string>();
  for (const b of gd.bases) {
    const c = gd.categoryOfBase(b);
    if (!c) continue;
    const id = `${c}|${[...b.tags].sort().join(',')}`;
    if (seen.has(id)) continue;
    seen.add(id);
    for (const [k, v] of Object.entries(referenceRolls(gd, b.tags, c)) as [EffectKey, number][]) {
      if (c !== 'jewel' && v > (gear[k] ?? 0)) gear[k] = v;
      if (v > (all[k] ?? 0)) all[k] = v;
    }
  }
  for (const origin of ['jewel', 'item']) {
    const rare: Refs = {};
    for (const f of gd.rollableFamilies(null, 100, origin)) {
      const top = f.tiers[f.tiers.length - 1];
      if (!top) continue;
      f.templates.forEach((tpl, i) => {
        // Was auf Waffen lokal wirkt, ist kein Maßstab für denselben Wortlaut auf anderen Items.
        if (isLocalMod(tpl.replace(/^\+/, ''), 'weapon')) return;
        for (const e of effectsOf(tpl, (top.ranges[i] ?? []).map((r) => r[1]), 'other')) if (all[e.key] == null) rare[e.key] = Math.max(rare[e.key] ?? 0, e.value);
      });
    }
    Object.assign(all, rare);
  }
  globalCache.set(gd, (g = { gear, all }));
  return g;
}
/** Allgemeine „increased Damage“-Werte rollen auf Ausrüstung kaum; ihr Maßstab ist dort der Wert für eine einzelne Schadensart. */
const TYPED_INC: EffectKey[] = ['fireDamageInc', 'coldDamageInc', 'lightningDamageInc', 'chaosDamageInc'];
const SIBLINGS: Partial<Record<EffectKey, EffectKey[]>> = {
  elementalDamageInc: TYPED_INC, physDamageInc: TYPED_INC, attackDamageInc: TYPED_INC, projectileDamageInc: TYPED_INC, elementalAttackDamageInc: TYPED_INC,
};
/**
 * Der Wert, der als ein bestmöglicher gilt: auf diesem Itemtyp; sonst der eines verwandten Werts dort; sonst der beste
 * auf irgendeiner Ausrüstung; zuletzt der beste im Spiel (Jewels, Sonderwege). Jewels messen sich nur an Jewels.
 */
function bestRoll(gd: GameData, own: Refs, key: EffectKey, category: ItemCategory): number | null {
  const { gear, all } = globalReferences(gd);
  if (own[key]) return own[key]!;
  if (category === 'jewel') return all[key] ?? null;
  const sib = (refs: Refs) => Math.max(0, ...(SIBLINGS[key] ?? []).map((k) => refs[k] ?? 0)) || null;
  return sib(own) ?? gear[key] ?? sib(gear) ?? all[key] ?? null;
}
/** Zeilen, die nach Schaden aussehen – für den Hinweis „nicht bewertet“, wenn keine Regel sie einordnet. */
export const LOOKS_OFFENSIVE = /(Damage|Attack|Spell|Critical|Cast Speed|Skill Speed|Penetrat|Level of all|Projectile|Minion|Magnitude|Exposure|Curse|Poison|Bleed|Ignite|Shock|Wither|Culling)/i;
/** … und was davon Verteidigung, Kosten oder reiner Komfort ist. „damage equal to #% of maximum Life“ und „while Leeching“ bleiben Schaden. */
export const NOT_OFFENSIVE = new RegExp([
  '\\bon you\\b', 'you take', 'taken', 'Recoup', 'Thorns', 'Reflect', 'Block', 'Cost', 'Reservation', 'Stun', 'Prevent', 'Deflect', 'Avoid', 'Cannot be',
  'Ailment Threshold', 'Movement', 'Revive', 'Flask', 'Charm', 'Regenerat', 'Armour', 'Evasion', 'Energy Shield', 'Runic Ward', 'Light Radius',
  'Area of Effect', 'Duration', 'Cooldown', 'Requirement', 'Damage Reduction', 'Leech(?!ing)', 'Gain # (Life|Mana)', 'Explicit', 'Allies in your Presence',
  '(?<!of |their )maximum (Life|Mana)', 'to (\\w+ )*Resistances?$', 'maximum \\w+ Resistance',
].join('|'), 'i');
/** Ab hier beginnt die Bedingung einer Zeile („while …“, „against …“). Ob die Zeile Schaden ist, entscheidet der Teil davor. */
const CONDITION = /\s(while|during|if you|if you've|against|per|for each|when)\s/i;
/** Auf der Waffe lokal, für Attacks wichtig, aber weder im Waffenschaden noch in den Punkten enthalten. */
const LOCAL_WEAPON_UNRATED = /(Critical|Penetrate)/i;
const WEIGHT: Record<Applies, number> = { full: 1, partial: 0.5 };
/** Mehr als anderthalb bestmögliche Werte zählt ein einzelner Effekt nie – das fängt Ausreißer von Uniques ab. */
const MAX_ROLLS = 1.5;

/** Sieht die Zeile nach Schaden aus? Penetration nennt eine Resistenz und ist trotzdem Angriff. */
export function looksOffensive(template: string): boolean {
  const head = template.replace(/Penetrates? #% (\w+ )?Resistances?/i, 'Penetrates').split(CONDITION)[0]!;
  return LOOKS_OFFENSIVE.test(head) && !NOT_OFFENSIVE.test(head);
}

export function damageFit(profile: BuildProfile, item: Item | undefined, gd: GameData): DamageFit {
  const out: DamageFit = { points: 0, parts: [], ignored: [], unrated: [] };
  if (!item || !profile.usable) return out;
  const eff = itemEffects(item);
  for (const m of item.mods) {
    if (isLocalMod(m.template, item.category)) { if (item.category === 'weapon' && profile.kind === 'attack' && LOCAL_WEAPON_UNRATED.test(m.template)) out.unrated.push(m.text); continue; }
    if (effectsOf(m.template, m.values.length ? m.values : [1], item.category).length) continue;
    // Minion-Zeilen tun für einen Build ohne Minions nichts – sie sind kein offener Punkt.
    if (profile.kind !== 'minion' && /\bMinions?\b/i.test(m.template)) continue;
    if (looksOffensive(m.template)) out.unrated.push(m.text);
  }
  // Eine Zeile wie „Attack and Cast Speed“ liefert zwei Werte. Wirkt einer davon, ist der andere kein eigener Punkt „wirkt nicht“.
  const drives = (k: EffectKey) => profile.drivers.some((d) => d.key === k);
  const companion = new Set<EffectKey>(); const solo = new Set<EffectKey>();
  for (const m of item.mods) {
    const es = effectsOf(m.template, m.values.length ? m.values : [1], item.category);
    const any = es.some((e) => drives(e.key));
    for (const e of es) (any && !drives(e.key) ? companion : solo).add(e.key);
  }
  const ref = referenceRolls(gd, gd.itemTags(item.baseType, item.category), item.category);
  for (const key of OFFENSE_KEYS) {
    const value = eff[key];
    if (!value) continue;
    const driver = profile.drivers.find((d) => d.key === key);
    const label = EFFECT_LABELS[key] ?? key;
    if (!driver && companion.has(key) && !solo.has(key)) continue;
    if (!driver) { out.ignored.push({ key, label, value, why: profile.ignored.find((x) => x.key === key)?.why ?? 'wirkt für diesen Build nicht' }); continue; }
    const best = bestRoll(gd, ref, key, item.category);
    const rolls = best ? Math.max(-MAX_ROLLS, Math.min(MAX_ROLLS, value / best)) : Math.sign(value);
    const points = Math.round(rolls * WEIGHT[driver.applies] * 100);
    out.parts.push({ key, label, value, applies: driver.applies, points, ...(best ? {} : { unscaled: true }) });
    out.points += points;
  }
  return out;
}

// ------------------------------------------------------------------ Waffen-DPS (nur der Schaden der Waffe selbst)
export interface WeaponDps { dps: number; aps: number; provenance: Provenance }
const round1 = (n: number) => Math.round(n * 10) / 10;

/**
 * Schaden pro Sekunde der Waffe allein: (Physical + hinzugefügter Elementar-/Chaos-Schaden) × Attacks per Second.
 * Stehen die Eigenschaftszeilen im kopierten Item-Text, ist das eine reine Rechnung daraus. Fehlen sie (etwa bei Items
 * aus einem Path-of-Building-Import), wird aus Basis, Modifikatoren und Qualität geschätzt. Kritische Treffer und alles,
 * was der Charakter beiträgt, sind nicht enthalten.
 */
export function weaponDps(item: Item | undefined, gd: GameData): WeaponDps | null {
  if (!item || item.category !== 'weapon') return null;
  const p = item.props;
  const avg2 = (a: number | undefined, b: number | undefined) => (a != null && b != null ? (a + b) / 2 : null);
  const physProp = avg2(p.physMin, p.physMax);
  const addedProp = avg2(p.addedMin, p.addedMax);
  const base = gd.findBase(item.baseType)?.weapon;
  // Reine Rechnung nur, wenn die Eigenschaftszeilen vollständig sind: Fehlt die Zeile für hinzugefügten Schaden, obwohl ein
  // Modifikator ihn nennt, oder die für Physical, obwohl die Basis welchen hat, wird der Rest unten geschätzt.
  const addsElement = item.mods.some((m) => /^Adds # to # (Fire|Cold|Lightning|Chaos) Damage$/i.test(m.template));
  const complete = (addedProp != null || !addsElement) && (physProp != null || !(base?.PhysicalMax ?? 0));
  if (p.aps != null && (physProp != null || addedProp != null) && complete) {
    return { dps: round1(((physProp ?? 0) + (addedProp ?? 0)) * p.aps), aps: Math.round(p.aps * 100) / 100, provenance: 'calculated' };
  }
  let flatPhys = 0; let incPhys = 0; let incSpeed = 0; let added = 0;
  for (const m of item.mods) {
    const avg = ((m.values[0] ?? 0) + (m.values[1] ?? m.values[0] ?? 0)) / 2;
    const add = /^Adds # to # (Physical|Fire|Cold|Lightning|Chaos) Damage$/i.exec(m.template);
    if (add) { if (add[1]!.toLowerCase() === 'physical') flatPhys += avg; else added += avg; continue; }
    if (m.template === '#% increased Physical Damage') incPhys += m.values[0] ?? 0;
    if (m.template === '#% increased Attack Speed') incSpeed += m.values[0] ?? 0;
  }
  const aps = p.aps ?? (base?.AttackRateBase ? base.AttackRateBase * (1 + incSpeed / 100) : null);
  const phys = physProp ?? (base?.PhysicalMin != null && base.PhysicalMax != null
    ? ((base.PhysicalMin + base.PhysicalMax) / 2 + flatPhys) * (1 + (incPhys + (item.quality ?? 0)) / 100) : null);
  const extra = addedProp ?? added;
  if (aps == null || (phys == null && !extra)) return null;
  return { dps: round1(((phys ?? 0) + extra) * aps), aps: Math.round(aps * 100) / 100, provenance: 'estimated' };
}

// ------------------------------------------------------------------ Vergleich mit dem heutigen Item
export interface DamageDelta {
  /** Unterschied der Schadens-Punkte gegenüber dem heutigen Item. */
  points: number;
  /** Wirkende Werte, die sich ändern (Unterschied zum heutigen Item). */
  parts: FitPart[];
  /** Offensive Werte des Angebots, die für den Build nichts tun. */
  ignored: DamageFit['ignored'];
  /** Zeilen des Angebots, die nach Schaden aussehen, aber nicht eingeordnet werden können. */
  unrated: string[];
  /**
   * Nur bei Waffen eines Attack-Builds: Schaden der Waffe selbst vorher und nachher. Eine Prozentzahl gibt es nur,
   * wenn beide Werte aus dem Item-Text gerechnet sind – nicht, wenn einer geschätzt ist.
   */
  weapon: { before: WeaponDps | null; after: WeaponDps | null; pct: number | null } | null;
  /** Das Angebot liegt in einem Waffenset, das der Hauptskill nicht benutzt – es wird nicht nach Schaden bewertet. */
  inactiveSet: boolean;
}

/** In welchem Waffenset liegt der Slot? Slots außerhalb der Waffensets gelten immer. */
const setOfSlot = (slot: string | undefined): 1 | 2 | null => (slot && /^(weapon|offhand)[12]$/.test(slot) ? (slot.endsWith('2') ? 2 : 1) : null);

export function damageDelta(profile: BuildProfile, current: Item | undefined, candidate: Item, gd: GameData, slot?: string): DamageDelta {
  const set = setOfSlot(slot);
  const mainSet = profile.mainSkill?.weaponSet ?? 'both';
  if (set && mainSet !== 'both' && mainSet !== set) return { points: 0, parts: [], ignored: [], unrated: [], weapon: null, inactiveSet: true };
  const neu = damageFit(profile, candidate, gd);
  const old = damageFit(profile, current, gd);
  const parts: FitPart[] = [];
  for (const key of new Set([...neu.parts, ...old.parts].map((p) => p.key))) {
    const a = neu.parts.find((p) => p.key === key);
    const b = old.parts.find((p) => p.key === key);
    const value = round1((a?.value ?? 0) - (b?.value ?? 0));
    const points = (a?.points ?? 0) - (b?.points ?? 0);
    if (value || points) parts.push({ key, label: (a ?? b)!.label, value, applies: (a ?? b)!.applies, points, ...((a ?? b)!.unscaled ? { unscaled: true } : {}) });
  }
  parts.sort((x, y) => y.points - x.points);
  let weapon: DamageDelta['weapon'] = null;
  if (profile.usable && profile.kind === 'attack' && candidate.category === 'weapon') {
    const before = weaponDps(current, gd);
    const after = weaponDps(candidate, gd);
    const exact = before?.provenance === 'calculated' && after?.provenance === 'calculated';
    weapon = { before, after, pct: exact && before!.dps > 0 ? round1((after!.dps / before!.dps - 1) * 100) : null };
  }
  return { points: neu.points - old.points, parts, ignored: neu.ignored, unrated: neu.unrated, weapon, inactiveSet: false };
}

/** „Rarity of Items found“ auf der Ausrüstung addiert sich – der Unterschied zum heutigen Item ist eine reine Rechnung. */
export function rarityDelta(current: Item | undefined, candidate: Item): number {
  return round1((itemEffects(candidate).rarity ?? 0) - (itemEffects(current).rarity ?? 0));
}
