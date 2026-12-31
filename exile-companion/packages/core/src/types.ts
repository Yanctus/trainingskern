// Zentrale Domänentypen von Exile Companion. Keine Logik, keine I/O.

/** Herkunft/Belastbarkeit eines Zahlenwerts. */
export type Provenance =
  | 'exact' // aus Spiel/PoB/API übernommen oder vom Benutzer eingetragen
  | 'calculated' // deterministisch aus exakten Eingaben berechnet (additive Werte)
  | 'estimated' // Näherung – Annahmen sind im Text genannt
  | 'unknown'; // keine Berechnungsgrundlage

export type DataOrigin = 'api' | 'pob' | 'item-text' | 'json' | 'screenshot' | 'manual' | 'demo';

export const CORE_STATS = [
  'life', 'mana', 'energyShield', 'armour', 'evasion', 'spirit',
  'str', 'dex', 'int',
  'fireRes', 'coldRes', 'lightningRes', 'chaosRes',
] as const;
export type CoreStat = (typeof CORE_STATS)[number];

export const STAT_LABELS: Record<CoreStat, string> = {
  life: 'Maximum Life',
  mana: 'Maximum Mana',
  energyShield: 'Energy Shield',
  armour: 'Armour',
  evasion: 'Evasion',
  spirit: 'Spirit',
  str: 'Strength',
  dex: 'Dexterity',
  int: 'Intelligence',
  fireRes: 'Fire Resistance',
  coldRes: 'Cold Resistance',
  lightningRes: 'Lightning Resistance',
  chaosRes: 'Chaos Resistance',
};

export interface StatValue {
  value: number | null;
  provenance: Provenance;
  /** Woher der Wert stammt, z. B. „Path of Building“, „manuell“. */
  source?: string;
}

export interface CustomStat {
  key: string;
  label: string;
  value: number;
  unit?: string;
  category: 'offense' | 'defense';
  provenance: Provenance;
  source?: string;
}

/** Globale „increased“-Summen (Passivbaum + Ausrüstung). null = unbekannt. */
export interface GlobalMultipliers {
  lifeInc: number | null;
  manaInc: number | null;
  energyShieldInc: number | null;
  armourInc: number | null;
  evasionInc: number | null;
  spiritInc: number | null;
}

// ------------------------------------------------------------------ Slots
export const EQUIP_SLOTS = [
  'weapon1', 'offhand1', 'weapon2', 'offhand2',
  'helmet', 'body', 'gloves', 'boots', 'belt', 'amulet', 'ring1', 'ring2',
  'lifeFlask', 'manaFlask',
] as const;
export type FixedSlot = (typeof EQUIP_SLOTS)[number];
/** Feste Slots plus dynamische: charm1…charm6, jewel1…jewelN. */
export type SlotId = FixedSlot | `charm${number}` | `jewel${number}`;

export const SLOT_LABELS: Record<string, string> = {
  weapon1: 'Weapon Set 1',
  offhand1: 'Offhand (Set 1)',
  weapon2: 'Weapon Set 2',
  offhand2: 'Offhand (Set 2)',
  helmet: 'Helmet',
  body: 'Body Armour',
  gloves: 'Gloves',
  boots: 'Boots',
  belt: 'Belt',
  amulet: 'Amulet',
  ring1: 'Ring 1',
  ring2: 'Ring 2',
  lifeFlask: 'Life Flask',
  manaFlask: 'Mana Flask',
};
export function slotLabel(slot: string): string {
  if (SLOT_LABELS[slot]) return SLOT_LABELS[slot]!;
  const m = /^(charm|jewel)(\d+)$/.exec(slot);
  if (m) return `${m[1] === 'charm' ? 'Charm' : 'Jewel'} ${m[2]}`;
  return slot;
}

export type ItemCategory =
  | 'helmet' | 'body' | 'gloves' | 'boots' | 'belt' | 'amulet' | 'ring'
  | 'weapon' | 'shield' | 'focus' | 'quiver' | 'buckler'
  | 'jewel' | 'charm' | 'lifeFlask' | 'manaFlask' | 'tablet' | 'waystone' | 'other';

export type Rarity = 'normal' | 'magic' | 'rare' | 'unique';

// ------------------------------------------------------------------ Items
export type ModKind = 'implicit' | 'explicit' | 'rune' | 'enchant';

export interface ModTier {
  /** Rang in aufsteigender Zählung: 1 = niedrigste Stufe, `of` = höchste. */
  rank: number;
  of: number;
  modId: string;
  affixName: string;
  /** Mindest-Itemlevel dieser Stufe. */
  level: number;
  /** Im Spiel angezeigte Tier-Nummer, falls im kopierten Text enthalten. */
  ingame?: number;
}

export interface ItemMod {
  kind: ModKind;
  text: string;
  /** Text mit # statt Zahlen, normalisiert. */
  template: string;
  values: number[];
  affix?: 'prefix' | 'suffix';
  group?: string;
  tier?: ModTier;
  /** Trade-Stat-IDs (ohne Typ-Präfix), z. B. „stat_3299347043“. */
  tradeHash?: string;
  crafted?: boolean;
  fractured?: boolean;
  desecrated?: boolean;
  /** Wert stammt aus einem Wertebereich (PoB) und ist gerundet. */
  approximate?: boolean;
}

export interface ItemProps {
  armour?: number;
  evasion?: number;
  energyShield?: number;
  /** Runic Ward (seit 1.0). */
  ward?: number;
  spirit?: number;
  block?: number;
  charmSlots?: number;
  physMin?: number;
  physMax?: number;
  /** Hinzugefügter Elementar- und Chaos-Schaden einer Waffe laut ihren Eigenschaftszeilen (Summe aller Arten). */
  addedMin?: number;
  addedMax?: number;
  aps?: number;
  critChance?: number;
}

export interface Requirements {
  level?: number;
  str?: number;
  dex?: number;
  int?: number;
}

export interface Price {
  amount: number;
  currency: string;
}

export interface Item {
  id: string;
  slot?: SlotId;
  name: string;
  baseType: string;
  itemClass?: string;
  category: ItemCategory;
  rarity: Rarity;
  itemLevel?: number;
  requirements: Requirements;
  quality?: number;
  corrupted?: boolean;
  sockets?: number;
  runes?: string[];
  props: ItemProps;
  mods: ItemMod[];
  purchasePrice?: Price;
  marketValue?: Price & { source: string; at: string };
  rawText?: string;
  origin: DataOrigin;
  note?: string;
}

// ------------------------------------------------------------------ Skills
export interface SupportGem {
  name: string;
  level?: number;
  reqStr?: number;
  reqDex?: number;
  reqInt?: number;
}

export interface SkillSetup {
  id: string;
  name: string;
  level: number;
  quality: number;
  /** Anzahl verfügbarer Support-Slots der Skill-Gemme. */
  supportSlots: number;
  supports: SupportGem[];
  /** Spirit-Reservierung (nur persistente Skills). */
  spiritCost: number;
  reqStr: number;
  reqDex: number;
  reqInt: number;
  reqLevel: number;
  /** 1, 2 oder 'both'. */
  weaponSet: 1 | 2 | 'both';
  enabled: boolean;
  isMain?: boolean;
  note?: string;
}

export interface PassiveTree {
  treeVersion?: string;
  classId?: string;
  ascendancy?: string;
  nodes: number[];
  /** Abschnitte eines Builds mit mehreren Bäumen (PoB-Specs, z. B. „Level 30“, „Endgame“), in der Reihenfolge des Builds. */
  stages?: { title: string; nodes: number[] }[];
  weaponSet1Nodes?: number[];
  weaponSet2Nodes?: number[];
  url?: string;
  notes?: string;
}

// ------------------------------------------------------------------ Charakter
export interface CharacterState {
  name: string;
  className: string;
  ascendancy: string;
  level: number;
  league: string;
  stats: Record<CoreStat, StatValue>;
  customStats: CustomStat[];
  multipliers: GlobalMultipliers;
  items: Item[];
  skills: SkillSetup[];
  tree?: PassiveTree;
}

export interface TargetItem {
  slot: SlotId;
  name?: string;
  baseType?: string;
  rarity?: Rarity;
  requiredLevel?: number;
  /** Gewünschte Modifikatoren (Template + Mindestwert). */
  mods: { template: string; text: string; min?: number }[];
  props?: ItemProps;
  note?: string;
}

export interface TargetBuild {
  name: string;
  sourceType: 'pob' | 'link' | 'manual' | 'screenshot' | 'guide';
  sourceRef?: string;
  className?: string;
  ascendancy?: string;
  targetLevel?: number;
  /** Zielwerte; fehlende Einträge = kein Ziel hinterlegt. */
  targetStats: Partial<Record<CoreStat, number>>;
  targetCustomStats?: CustomStat[];
  items: TargetItem[];
  skills: SkillSetup[];
  tree?: PassiveTree;
  notes?: string;
}

// ------------------------------------------------------------------ Regeln
export type Verification = 'confirmed' | 'third-party' | 'conflicting' | 'unknown';

export interface RuleNote {
  status: Verification;
  source: string;
}

export interface TabletType {
  id: string;
  name: string;
  mechanic: string;
  note?: string;
}

export interface GameRules {
  version: string;
  league: string;
  maxResistance: number;
  resistanceHardCap: number;
  endgameResistancePenalty: number;
  lifePerStrength: number;
  manaPerIntelligence: number;
  accuracyPerDexterity: number;
  levelCap: number;
  maxCharmSlots: number;
  maxPrefixes: number;
  maxSuffixes: number;
  deathXpLossPercent: number;
  waystone: { minTier: number; maxTier: number; areaLevelOffset: number; maxAreaLevel: number };
  tablet: {
    usesDefault: number;
    /** Slots nach Anzahl der Waystone-Modifikatoren. */
    slotsByWaystoneMods: { minMods: number; slots: number }[];
    types: TabletType[];
  };
  xp: { penaltyFreeAreaLevel: number; penaltyMultiplier: number; maxEnemyLevel: number };
  /** Pro Regelpfad: wie gut ist der Wert belegt? */
  notes: Record<string, RuleNote>;
}

// ------------------------------------------------------------------ Budget
export interface CurrencyHolding {
  currency: string;
  amount: number;
}
export interface CurrencyRate {
  currency: string;
  /** Wert einer Einheit in der Referenzwährung. */
  value: number;
  ref: string;
  source: string;
  fetchedAt: string;
}
