// Normalisierung von Modifikator-Texten und Abbildung auf kanonische Effekte.
import type { CoreStat, ItemCategory } from './types.ts';

/** Entfernt API-Markup wie [Resistances|Resistance] und überflüssige Leerzeichen. */
export function cleanText(text: string): string {
  return text
    .replace(/\[([^\]|]+)\|([^\]]+)\]/g, '$2')
    .replace(/\[([^\]]+)\]/g, '$1')
    .replace(/\s+/g, ' ')
    .trim();
}

export interface ParsedLine {
  template: string;
  values: number[];
}

/**
 * Zerlegt eine Modifikator-Zeile eines Items in Template und Werte.
 * „+38 to maximum Life“ → { template: „# to maximum Life“, values: [38] }
 * „-20% to all Elemental Resistances“ → Wert −20, „15% reduced X“ → „#% increased X“ mit −15.
 * Wertebereichs-Anmerkungen der erweiterten Kopie („38(30-39)“) werden entfernt.
 */
export function parseModLine(raw: string): ParsedLine {
  let text = cleanText(raw)
    .replace(/\s*\((implicit|rune|enchant|crafted|fractured|desecrated|augmented)\)\s*$/i, '')
    .replace(/(\d)\(-?[\d.]+--?[\d.]+\)/g, '$1');
  const values: number[] = [];
  let negate = false;
  if (/\breduced\b/.test(text)) {
    text = text.replace(/\breduced\b/, 'increased');
    negate = true;
  }
  const template = text.replace(/([+-]?)(\d+(?:\.\d+)?)/g, (_m, sign: string, num: string) => {
    let v = Number(num);
    if (sign === '-') v = -v;
    values.push(v);
    return '#';
  });
  if (negate && values.length) values[0] = -values[0]!;
  return { template, values };
}

export interface DataLine {
  template: string;
  /** Pro Platzhalter [min, max]. */
  ranges: [number, number][];
}

/** Zerlegt eine Zeile aus den Spieldaten: „+(10-19) to maximum Life“, „Adds (1-2) to (3-5) Cold Damage“. */
export function parseDataLine(raw: string): DataLine {
  let text = cleanText(raw);
  const ranges: [number, number][] = [];
  let negate = false;
  if (/\breduced\b/.test(text)) {
    text = text.replace(/\breduced\b/, 'increased');
    negate = true;
  }
  const template = text.replace(
    /([+-]?)(?:\((-?\d+(?:\.\d+)?)-(-?\d+(?:\.\d+)?)\)|(\d+(?:\.\d+)?))/g,
    (_m, sign: string, lo: string | undefined, hi: string | undefined, single: string | undefined) => {
      let a = Number(lo ?? single);
      let b = Number(hi ?? single);
      if (sign === '-') {
        a = -a;
        b = -b;
      }
      ranges.push([Math.min(a, b), Math.max(a, b)]);
      return '#';
    },
  );
  if (negate && ranges.length) {
    const [a, b] = ranges[0]!;
    ranges[0] = [-b, -a];
  }
  return { template, ranges };
}

// ------------------------------------------------------------------ Effekte
export type EffectKey =
  | CoreStat
  | 'lifeInc' | 'manaInc' | 'energyShieldInc' | 'armourInc' | 'evasionInc' | 'spiritInc'
  | 'maxFireRes' | 'maxColdRes' | 'maxLightningRes' | 'maxChaosRes'
  | 'movementSpeed' | 'rarity' | 'lifeRegen' | 'manaRegenInc' | 'stunThreshold' | 'accuracy' | 'block'
  | 'spellDamageInc' | 'spellDamageMore' | 'castSpeedInc' | 'attackSpeedInc' | 'critChanceInc' | 'spellCritChanceInc'
  | 'critDamageInc' | 'spellCritDamageInc'
  | 'fireDamageInc' | 'coldDamageInc' | 'lightningDamageInc' | 'chaosDamageInc' | 'elementalDamageInc'
  | 'physDamageInc' | 'minionDamageInc' | 'attackDamageInc'
  | 'spellSkillLevel' | 'fireSpellSkillLevel' | 'coldSpellSkillLevel' | 'lightningSpellSkillLevel'
  | 'chaosSpellSkillLevel' | 'physSpellSkillLevel' | 'minionSkillLevel' | 'meleeSkillLevel'
  | 'projectileSkillLevel' | 'attackSkillLevel'
  | 'extraFire' | 'extraCold' | 'extraLightning' | 'extraChaos'
  | 'flatFireAttack' | 'flatColdAttack' | 'flatLightningAttack' | 'flatPhysAttack' | 'flatChaosAttack'
  | 'critDamageBonus' | 'attackCritChanceInc' | 'attackCritDamageInc' | 'elementalAttackDamageInc' | 'projectileDamageInc'
  | 'flatFireSpell' | 'flatColdSpell' | 'flatLightningSpell'
  | 'attackExtraFire' | 'attackExtraCold' | 'attackExtraLightning'
  | 'penFire' | 'penCold' | 'penLightning' | 'penElemental';

export const EFFECT_LABELS: Record<string, string> = {
  life: 'Maximum Life', mana: 'Maximum Mana', energyShield: 'Energy Shield', armour: 'Armour', evasion: 'Evasion',
  spirit: 'Spirit', str: 'Strength', dex: 'Dexterity', int: 'Intelligence',
  fireRes: 'Fire Resistance', coldRes: 'Cold Resistance', lightningRes: 'Lightning Resistance', chaosRes: 'Chaos Resistance',
  lifeInc: 'increased maximum Life', manaInc: 'increased maximum Mana', energyShieldInc: 'increased maximum Energy Shield',
  armourInc: 'increased Armour', evasionInc: 'increased Evasion Rating', spiritInc: 'increased Spirit',
  maxFireRes: 'Maximum Fire Resistance', maxColdRes: 'Maximum Cold Resistance',
  maxLightningRes: 'Maximum Lightning Resistance', maxChaosRes: 'Maximum Chaos Resistance',
  movementSpeed: 'Movement Speed', rarity: 'Rarity of Items found', lifeRegen: 'Life Regeneration per second',
  manaRegenInc: 'Mana Regeneration Rate', stunThreshold: 'Stun Threshold', accuracy: 'Accuracy Rating', block: 'Block chance',
  spellDamageInc: 'increased Spell Damage', spellDamageMore: 'more Spell Damage', castSpeedInc: 'increased Cast Speed', attackSpeedInc: 'increased Attack Speed',
  critChanceInc: 'increased Critical Hit Chance', spellCritChanceInc: 'increased Critical Hit Chance for Spells',
  critDamageInc: 'increased Critical Damage Bonus', spellCritDamageInc: 'increased Critical Spell Damage Bonus',
  fireDamageInc: 'increased Fire Damage', coldDamageInc: 'increased Cold Damage',
  lightningDamageInc: 'increased Lightning Damage', chaosDamageInc: 'increased Chaos Damage',
  elementalDamageInc: 'increased Elemental Damage', physDamageInc: 'increased Physical Damage',
  minionDamageInc: 'Minions deal increased Damage', attackDamageInc: 'increased Attack Damage',
  spellSkillLevel: 'Level of all Spell Skills', fireSpellSkillLevel: 'Level of all Fire Spell Skills',
  coldSpellSkillLevel: 'Level of all Cold Spell Skills', lightningSpellSkillLevel: 'Level of all Lightning Spell Skills',
  chaosSpellSkillLevel: 'Level of all Chaos Spell Skills', physSpellSkillLevel: 'Level of all Physical Spell Skills',
  minionSkillLevel: 'Level of all Minion Skills', meleeSkillLevel: 'Level of all Melee Skills',
  projectileSkillLevel: 'Level of all Projectile Skills', attackSkillLevel: 'Level of all Attack Skills',
  extraFire: 'Damage as Extra Fire Damage', extraCold: 'Damage as Extra Cold Damage',
  extraLightning: 'Damage as Extra Lightning Damage', extraChaos: 'Damage as Extra Chaos Damage',
  flatFireAttack: 'Fire Damage to Attacks (Ø)', flatColdAttack: 'Cold Damage to Attacks (Ø)',
  flatLightningAttack: 'Lightning Damage to Attacks (Ø)', flatPhysAttack: 'Physical Damage to Attacks (Ø)',
  flatChaosAttack: 'Chaos Damage to Attacks (Ø)',
  critDamageBonus: 'Critical Damage Bonus', attackCritChanceInc: 'increased Critical Hit Chance for Attacks',
  attackCritDamageInc: 'increased Critical Damage Bonus for Attack Damage',
  elementalAttackDamageInc: 'increased Elemental Damage with Attacks', projectileDamageInc: 'increased Projectile Damage',
  flatFireSpell: 'Fire Damage to Spells (Ø)', flatColdSpell: 'Cold Damage to Spells (Ø)', flatLightningSpell: 'Lightning Damage to Spells (Ø)',
  attackExtraFire: 'Attacks Gain Damage as Extra Fire Damage', attackExtraCold: 'Attacks Gain Damage as Extra Cold Damage',
  attackExtraLightning: 'Attacks Gain Damage as Extra Lightning Damage',
  penFire: 'Damage Penetrates Fire Resistance', penCold: 'Damage Penetrates Cold Resistance',
  penLightning: 'Damage Penetrates Lightning Resistance', penElemental: 'Damage Penetrates Elemental Resistances',
};

export const OFFENSE_KEYS: EffectKey[] = [
  'spellDamageInc', 'spellDamageMore', 'castSpeedInc', 'attackSpeedInc', 'critChanceInc', 'spellCritChanceInc', 'critDamageInc',
  'spellCritDamageInc', 'fireDamageInc', 'coldDamageInc', 'lightningDamageInc', 'chaosDamageInc', 'elementalDamageInc',
  'physDamageInc', 'minionDamageInc', 'attackDamageInc', 'spellSkillLevel', 'fireSpellSkillLevel', 'coldSpellSkillLevel',
  'lightningSpellSkillLevel', 'chaosSpellSkillLevel', 'physSpellSkillLevel', 'minionSkillLevel', 'meleeSkillLevel',
  'projectileSkillLevel', 'attackSkillLevel', 'extraFire', 'extraCold', 'extraLightning', 'extraChaos',
  'flatFireAttack', 'flatColdAttack', 'flatLightningAttack', 'flatPhysAttack', 'flatChaosAttack', 'accuracy',
  'critDamageBonus', 'attackCritChanceInc', 'attackCritDamageInc', 'elementalAttackDamageInc', 'projectileDamageInc',
  'flatFireSpell', 'flatColdSpell', 'flatLightningSpell', 'attackExtraFire', 'attackExtraCold', 'attackExtraLightning',
  'penFire', 'penCold', 'penLightning', 'penElemental',
];
export const DEFENSE_EXTRA_KEYS: EffectKey[] = [
  'maxFireRes', 'maxColdRes', 'maxLightningRes', 'maxChaosRes', 'block', 'stunThreshold', 'lifeRegen',
  'movementSpeed', 'lifeInc', 'energyShieldInc', 'armourInc', 'evasionInc',
];

export interface Effect {
  key: EffectKey;
  value: number;
}

const ELEMENT_RES: Record<string, CoreStat> = {
  Fire: 'fireRes', Cold: 'coldRes', Lightning: 'lightningRes', Chaos: 'chaosRes',
};
const ATTR: Record<string, CoreStat> = { Strength: 'str', Dexterity: 'dex', Intelligence: 'int' };

type Rule = [RegExp, (m: RegExpExecArray, v: number[]) => Effect[]];
const avg = (v: number[]) => ((v[0] ?? 0) + (v[1] ?? v[0] ?? 0)) / 2;
const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
const typeName = (s: string) => cap(s.toLowerCase());

/** Regeln für globale Modifikatoren. Reihenfolge: spezifisch vor allgemein. */
const RULES: Rule[] = [
  [/^# to maximum Life$/, (_m, v) => [{ key: 'life', value: v[0]! }]],
  [/^# to maximum Mana$/, (_m, v) => [{ key: 'mana', value: v[0]! }]],
  [/^# to maximum Energy Shield$/, (_m, v) => [{ key: 'energyShield', value: v[0]! }]],
  [/^# to Armour$/, (_m, v) => [{ key: 'armour', value: v[0]! }]],
  [/^# to Evasion Rating$/, (_m, v) => [{ key: 'evasion', value: v[0]! }]],
  [/^# to Spirit$/, (_m, v) => [{ key: 'spirit', value: v[0]! }]],
  [/^#% increased Spirit$/, (_m, v) => [{ key: 'spiritInc', value: v[0]! }]],
  [/^#% increased maximum Life$/, (_m, v) => [{ key: 'lifeInc', value: v[0]! }]],
  [/^#% increased maximum Mana$/, (_m, v) => [{ key: 'manaInc', value: v[0]! }]],
  [/^#% increased maximum Energy Shield$/, (_m, v) => [{ key: 'energyShieldInc', value: v[0]! }]],
  [/^#% increased Armour$/, (_m, v) => [{ key: 'armourInc', value: v[0]! }]],
  [/^#% increased Evasion Rating$/, (_m, v) => [{ key: 'evasionInc', value: v[0]! }]],
  [/^# to (Strength|Dexterity|Intelligence)$/, (m, v) => [{ key: ATTR[m[1]!]!, value: v[0]! }]],
  [
    /^# to (Strength|Dexterity|Intelligence) and (Strength|Dexterity|Intelligence)$/,
    (m, v) => [
      { key: ATTR[m[1]!]!, value: v[0]! },
      { key: ATTR[m[2]!]!, value: v[0]! },
    ],
  ],
  [/^# to all Attributes$/, (_m, v) => (['str', 'dex', 'int'] as const).map((key) => ({ key, value: v[0]! }))],
  [/^#% to (Fire|Cold|Lightning|Chaos) Resistance$/, (m, v) => [{ key: ELEMENT_RES[m[1]!]!, value: v[0]! }]],
  [
    /^#% to (Fire|Cold|Lightning|Chaos) and (Fire|Cold|Lightning|Chaos) Resistances$/,
    (m, v) => [
      { key: ELEMENT_RES[m[1]!]!, value: v[0]! },
      { key: ELEMENT_RES[m[2]!]!, value: v[0]! },
    ],
  ],
  [
    /^#% to all Elemental Resistances$/,
    (_m, v) => (['fireRes', 'coldRes', 'lightningRes'] as const).map((key) => ({ key, value: v[0]! })),
  ],
  [/^#% to Maximum (Fire|Cold|Lightning|Chaos) Resistance$/i, (m, v) => [{ key: `max${cap(m[1]!)}Res` as EffectKey, value: v[0]! }]],
  [
    /^#% to all Maximum Elemental Resistances$/i,
    (_m, v) => (['maxFireRes', 'maxColdRes', 'maxLightningRes'] as const).map((key) => ({ key, value: v[0]! })),
  ],
  [/^#% increased Movement Speed$/, (_m, v) => [{ key: 'movementSpeed', value: v[0]! }]],
  [/^#% increased Rarity of Items found$/, (_m, v) => [{ key: 'rarity', value: v[0]! }]],
  [/^# Life Regeneration per second$/, (_m, v) => [{ key: 'lifeRegen', value: v[0]! }]],
  [/^#% increased Mana Regeneration Rate$/, (_m, v) => [{ key: 'manaRegenInc', value: v[0]! }]],
  [/^# to Stun Threshold$/, (_m, v) => [{ key: 'stunThreshold', value: v[0]! }]],
  [/^# to Accuracy Rating$/, (_m, v) => [{ key: 'accuracy', value: v[0]! }]],
  [/^#% increased Block chance$/, (_m, v) => [{ key: 'block', value: v[0]! }]],
  [/^#% increased Spell Damage$/, (_m, v) => [{ key: 'spellDamageInc', value: v[0]! }]],
  [/^#% more Spell Damage$/, (_m, v) => [{ key: 'spellDamageMore', value: v[0]! }]],
  [/^#% increased Cast Speed$/, (_m, v) => [{ key: 'castSpeedInc', value: v[0]! }]],
  [/^#% increased Attack Speed$/, (_m, v) => [{ key: 'attackSpeedInc', value: v[0]! }]],
  [/^#% increased Critical Hit Chance$/, (_m, v) => [{ key: 'critChanceInc', value: v[0]! }]],
  [/^#% increased Critical Hit Chance for Spells$/, (_m, v) => [{ key: 'spellCritChanceInc', value: v[0]! }]],
  [/^#% increased Critical Damage Bonus$/, (_m, v) => [{ key: 'critDamageInc', value: v[0]! }]],
  [/^#% increased Critical Spell Damage Bonus$/, (_m, v) => [{ key: 'spellCritDamageInc', value: v[0]! }]],
  [
    /^#% increased (Fire|Cold|Lightning|Chaos|Elemental) Damage$/,
    (m, v) => [{ key: `${m[1]!.toLowerCase()}DamageInc` as EffectKey, value: v[0]! }],
  ],
  [/^#% increased (?:Global )?Physical Damage$/, (_m, v) => [{ key: 'physDamageInc', value: v[0]! }]],
  [/^#% increased Attack Damage$/, (_m, v) => [{ key: 'attackDamageInc', value: v[0]! }]],
  [/^Minions deal #% increased Damage$/, (_m, v) => [{ key: 'minionDamageInc', value: v[0]! }]],
  [/^# to Level of all Spell Skills$/, (_m, v) => [{ key: 'spellSkillLevel', value: v[0]! }]],
  [
    /^# to Level of all (Fire|Cold|Lightning|Chaos|Physical) Spell Skills$/,
    (m, v) => [{ key: `${m[1] === 'Physical' ? 'phys' : m[1]!.toLowerCase()}SpellSkillLevel` as EffectKey, value: v[0]! }],
  ],
  [
    /^# to Level of all (Minion|Melee|Projectile|Attack) Skills$/,
    (m, v) => [{ key: `${m[1]!.toLowerCase()}SkillLevel` as EffectKey, value: v[0]! }],
  ],
  [
    /^Gain #% of Damage as Extra (Fire|Cold|Lightning|Chaos) Damage$/,
    (m, v) => [{ key: `extra${m[1]!}` as EffectKey, value: v[0]! }],
  ],
  // Die Spieldaten schreiben „Fire damage to Attacks“ klein, kopierte Items teils groß – beides gilt.
  [
    /^Adds # to # (Fire|Cold|Lightning|Physical|Chaos) Damage to Attacks$/i,
    (m, v) => [{ key: `flat${typeName(m[1]!) === 'Physical' ? 'Phys' : typeName(m[1]!)}Attack` as EffectKey, value: avg(v) }],
  ],
  [/^Adds # to # (Fire|Cold|Lightning) Damage to Spells$/i, (m, v) => [{ key: `flat${typeName(m[1]!)}Spell` as EffectKey, value: avg(v) }]],
  [/^Attacks Gain #% of Damage as Extra (Fire|Cold|Lightning) Damage$/i, (m, v) => [{ key: `attackExtra${typeName(m[1]!)}` as EffectKey, value: v[0]! }]],
  [/^Damage Penetrates #% (Fire|Cold|Lightning) Resistance$/i, (m, v) => [{ key: `pen${typeName(m[1]!)}` as EffectKey, value: v[0]! }]],
  [/^Damage Penetrates #% Elemental Resistances$/i, (_m, v) => [{ key: 'penElemental', value: v[0]! }]],
  [/^#% to Critical Damage Bonus$/, (_m, v) => [{ key: 'critDamageBonus', value: v[0]! }]],
  [/^#% increased Critical Hit Chance for Attacks$/, (_m, v) => [{ key: 'attackCritChanceInc', value: v[0]! }]],
  [/^#% increased Critical Damage Bonus for Attack Damage$/, (_m, v) => [{ key: 'attackCritDamageInc', value: v[0]! }]],
  [/^#% increased Elemental Damage with Attacks$/, (_m, v) => [{ key: 'elementalAttackDamageInc', value: v[0]! }]],
  [/^#% increased Projectile Damage$/, (_m, v) => [{ key: 'projectileDamageInc', value: v[0]! }]],
  [/^#% increased Attack and Cast Speed$/, (_m, v) => [{ key: 'attackSpeedInc', value: v[0]! }, { key: 'castSpeedInc', value: v[0]! }]],
];

const ARMOUR_CATEGORIES: ItemCategory[] = ['helmet', 'body', 'gloves', 'boots', 'shield', 'focus', 'buckler'];

/** Templates, die auf Rüstungsteilen lokal wirken und bereits in den Item-Eigenschaften stecken. */
const LOCAL_ARMOUR = /^(# to (maximum Energy Shield|Armour|Evasion Rating)|#% increased (Energy Shield|Armour|Evasion Rating|Armour and Evasion|Armour and Energy Shield|Evasion and Energy Shield|Armour, Evasion and Energy Shield))$/;
/** Templates, die auf Waffen lokal wirken. */
const LOCAL_WEAPON = /^(Adds # to # (Fire|Cold|Lightning|Physical|Chaos) Damage|#% increased Physical Damage|#% increased Attack Speed|#% to Critical Hit Chance|#% increased Critical Hit Chance|#% to Critical Damage Bonus|# to Accuracy Rating|Attacks with this Weapon Penetrate #% \w+ Resistance)$/i;

export function isLocalMod(template: string, category: ItemCategory): boolean {
  if (ARMOUR_CATEGORIES.includes(category)) return LOCAL_ARMOUR.test(template);
  if (category === 'weapon') return LOCAL_WEAPON.test(template);
  return false;
}

/** Kanonische Effekte einer Modifikator-Zeile. Lokale Modifikatoren liefern keine globalen Effekte. */
export function effectsOf(template: string, values: number[], category: ItemCategory): Effect[] {
  if (isLocalMod(template, category)) return [];
  for (const [re, fn] of RULES) {
    const m = re.exec(template);
    if (m && values.length) return fn(m, values).filter((e) => Number.isFinite(e.value));
  }
  return [];
}

/** Liefert das Template, mit dem ein Effekt-Schlüssel typischerweise auf Items steht (für Trade-Filter). */
export const KEY_TEMPLATES: Partial<Record<EffectKey, string>> = {
  life: '# to maximum Life', mana: '# to maximum Mana', energyShield: '# to maximum Energy Shield',
  armour: '# to Armour', evasion: '# to Evasion Rating', spirit: '# to Spirit',
  str: '# to Strength', dex: '# to Dexterity', int: '# to Intelligence',
  fireRes: '#% to Fire Resistance', coldRes: '#% to Cold Resistance', lightningRes: '#% to Lightning Resistance',
  chaosRes: '#% to Chaos Resistance', movementSpeed: '#% increased Movement Speed',
  rarity: '#% increased Rarity of Items found', spellDamageInc: '#% increased Spell Damage', spellDamageMore: '#% more Spell Damage',
  castSpeedInc: '#% increased Cast Speed', attackSpeedInc: '#% increased Attack Speed',
  critChanceInc: '#% increased Critical Hit Chance', spellCritChanceInc: '#% increased Critical Hit Chance for Spells',
  critDamageInc: '#% increased Critical Damage Bonus', spellCritDamageInc: '#% increased Critical Spell Damage Bonus',
  fireDamageInc: '#% increased Fire Damage', coldDamageInc: '#% increased Cold Damage',
  lightningDamageInc: '#% increased Lightning Damage', chaosDamageInc: '#% increased Chaos Damage',
  elementalDamageInc: '#% increased Elemental Damage', spellSkillLevel: '# to Level of all Spell Skills',
  fireSpellSkillLevel: '# to Level of all Fire Spell Skills', coldSpellSkillLevel: '# to Level of all Cold Spell Skills',
  lightningSpellSkillLevel: '# to Level of all Lightning Spell Skills',
  chaosSpellSkillLevel: '# to Level of all Chaos Spell Skills', minionSkillLevel: '# to Level of all Minion Skills',
  meleeSkillLevel: '# to Level of all Melee Skills', projectileSkillLevel: '# to Level of all Projectile Skills',
  stunThreshold: '# to Stun Threshold', accuracy: '# to Accuracy Rating', manaRegenInc: '#% increased Mana Regeneration Rate',
  lifeRegen: '# Life Regeneration per second',
};

/** Setzt Werte in ein Template ein („# to maximum Life“, [38] → „+38 to maximum Life“). */
export function fillTemplate(template: string, values: number[]): string {
  let i = 0;
  const startsWithHash = template.startsWith('#');
  return template.replace(/#/g, (_m, offset: number) => {
    const v = values[i++];
    if (v === undefined) return '#';
    const needsPlus = offset === 0 && startsWithHash && / to |% to /.test(template) && !/^# Life Regeneration/.test(template);
    return (needsPlus && v >= 0 ? '+' : '') + String(v);
  });
}
