// Index über die Spieldaten (Mods/Tiers, Basen, Gems, Trade-Stats). Reine Nachschlagelogik.
import { parseDataLine, parseModLine } from './modtext.ts';
import type { ItemCategory, ModKind } from './types.ts';

export interface RawMod {
  id: string;
  t: 'P' | 'S';
  affix: string;
  lines: string[];
  level: number;
  group: string;
  wk: string[];
  wv: number[];
  tags: string[];
  trade: (string | null)[];
  origin: string;
}
export interface RawBase {
  id: string;
  name: string;
  type: string;
  subType?: string;
  tags: string[];
  implicit?: string;
  req: { level: number; str: number; dex: number; int: number };
  armour?: Record<string, number>;
  weapon?: Record<string, number>;
  sockets?: number;
  quality?: number;
  spirit?: number;
}
export interface RawGem {
  id: string;
  name: string;
  support: boolean;
  gemType: string | null;
  tagString: string;
  tags: string[];
  str: number;
  dex: number;
  int: number;
  tier: number | null;
  maxLevel: number | null;
  weapons?: string;
  /** Level → [Levelanforderung, Spirit-Reservierung] */
  levels?: Record<string, [number, number]>;
  types?: string[];
  requireTypes?: string[];
}
export interface RawTradeStat {
  id: string;
  text: string;
  type: string;
}
export interface RawGameData {
  meta: any;
  mods: RawMod[];
  bases: RawBase[];
  gems: RawGem[];
  tradeStats: RawTradeStat[];
  uniques: { name: string; base: string; type: string; req?: number }[];
}

interface IndexedMod {
  mod: RawMod;
  lines: { template: string; ranges: [number, number][] }[];
}

export interface FamilyTier {
  modId: string;
  affixName: string;
  level: number;
  /** Pro Zeile die Wertebereiche. */
  ranges: [number, number][][];
}
/** Eine Modifikator-Familie (alle Stufen einer Gruppe), wie sie auf einem Itemtyp rollen kann. */
export interface ModFamily {
  group: string;
  affix: 'prefix' | 'suffix';
  templates: string[];
  tradeHashes: (string | null)[];
  tiers: FamilyTier[];
}

const TYPE_TO_CATEGORY: Record<string, ItemCategory> = {
  Helmet: 'helmet', 'Body Armour': 'body', Gloves: 'gloves', Boots: 'boots', Belt: 'belt', Amulet: 'amulet', Ring: 'ring',
  Shield: 'shield', Focus: 'focus', Quiver: 'quiver', Buckler: 'buckler', Jewel: 'jewel', Charm: 'charm',
};
const WEAPON_TYPES = new Set([
  'One Hand Axe', 'Two Hand Axe', 'Bow', 'Claw', 'Crossbow', 'Dagger', 'Flail', 'One Hand Mace', 'Two Hand Mace',
  'Sceptre', 'Spear', 'Staff', 'One Hand Sword', 'Two Hand Sword', 'Talisman', 'Trap', 'Wand',
]);

/** Generische Tags je Kategorie, falls die Basis unbekannt ist. */
const CATEGORY_TAGS: Partial<Record<ItemCategory, string[]>> = {
  helmet: ['helmet', 'armour'], body: ['body_armour', 'armour'], gloves: ['gloves', 'armour'], boots: ['boots', 'armour'],
  belt: ['belt'], amulet: ['amulet'], ring: ['ring'], shield: ['shield', 'armour'], focus: ['focus', 'armour'],
  quiver: ['quiver'], jewel: ['jewel'], charm: ['utility_flask'], lifeFlask: ['life_flask'], manaFlask: ['mana_flask'],
};

export class GameData {
  readonly meta: any;
  private readonly baseByName = new Map<string, RawBase>();
  private readonly baseNamesByLength: string[];
  private readonly modsByTemplate = new Map<string, { im: IndexedMod; line: number }[]>();
  private readonly modsByGroup = new Map<string, IndexedMod[]>();
  private readonly modById = new Map<string, IndexedMod>();
  private readonly tradeByText = new Map<string, RawTradeStat[]>();
  private readonly tradeIds = new Set<string>();
  private readonly gemByName = new Map<string, RawGem>();
  private readonly uniqueByName = new Map<string, { name: string; base: string; type: string; req?: number }>();
  readonly gems: RawGem[];
  readonly bases: RawBase[];
  readonly tradeStats: RawTradeStat[];

  constructor(raw: RawGameData) {
    this.meta = raw.meta;
    this.gems = raw.gems;
    this.bases = raw.bases;
    this.tradeStats = raw.tradeStats;
    for (const b of raw.bases) if (!this.baseByName.has(b.name)) this.baseByName.set(b.name, b);
    this.baseNamesByLength = [...this.baseByName.keys()].sort((a, b) => b.length - a.length);
    for (const mod of raw.mods) {
      const im: IndexedMod = { mod, lines: mod.lines.map(parseDataLine) };
      this.modById.set(mod.id, im);
      im.lines.forEach((l, line) => {
        const arr = this.modsByTemplate.get(l.template) ?? [];
        arr.push({ im, line });
        this.modsByTemplate.set(l.template, arr);
      });
      const g = this.modsByGroup.get(mod.group) ?? [];
      g.push(im);
      this.modsByGroup.set(mod.group, g);
    }
    for (const t of raw.tradeStats) {
      this.tradeIds.add(t.id);
      const key = normalizeTradeText(t.text);
      const arr = this.tradeByText.get(key) ?? [];
      arr.push(t);
      this.tradeByText.set(key, arr);
    }
    for (const g of raw.gems) {
      const key = g.name.toLowerCase();
      // Aktive Gemme gewinnt bei Namensgleichheit gegenüber Varianten
      if (!this.gemByName.has(key)) this.gemByName.set(key, g);
    }
    for (const u of raw.uniques) this.uniqueByName.set(u.name.toLowerCase(), u);
  }

  // ---------------------------------------------------------------- Basen
  findBase(name: string | undefined): RawBase | undefined {
    if (!name) return undefined;
    const exact = this.baseByName.get(name);
    if (exact) return exact;
    // Magische Items tragen Präfix/Suffix im Namen: längsten enthaltenen Basisnamen suchen
    for (const n of this.baseNamesByLength) if (name.includes(n)) return this.baseByName.get(n);
    return undefined;
  }

  findUnique(name: string) {
    return this.uniqueByName.get(name.toLowerCase());
  }

  categoryOfBase(base: RawBase | undefined): ItemCategory | undefined {
    if (!base) return undefined;
    if (TYPE_TO_CATEGORY[base.type]) return TYPE_TO_CATEGORY[base.type];
    if (WEAPON_TYPES.has(base.type)) return 'weapon';
    if (base.type === 'Flask') return base.tags.includes('mana_flask') || /Mana/.test(base.name) ? 'manaFlask' : 'lifeFlask';
    return undefined;
  }

  /** Tags eines Items für die Frage „welche Mods können hier rollen?“. */
  itemTags(baseType: string | undefined, category: ItemCategory): string[] {
    const base = this.findBase(baseType);
    if (base) return base.tags;
    return CATEGORY_TAGS[category] ?? [];
  }

  canRoll(mod: RawMod, tags: string[]): boolean {
    for (let i = 0; i < mod.wk.length; i++) {
      const k = mod.wk[i]!;
      if (k === 'default' || tags.includes(k)) return (mod.wv[i] ?? 0) > 0;
    }
    return false;
  }

  // ---------------------------------------------------------------- Mods
  /**
   * Bestimmt Familie und Stufe eines Item-Modifikators anhand von Template, Wert und Item-Tags.
   * Liefert nichts, wenn die Zuordnung nicht eindeutig ist (z. B. zusammengefasste Hybrid-Werte).
   */
  identifyMod(text: string, tags: string[], origin = 'item') {
    const { template, values } = parseModLine(text);
    const cands = (this.modsByTemplate.get(template) ?? []).filter(
      (c) => c.im.mod.origin === origin && this.canRoll(c.im.mod, tags),
    );
    if (!cands.length) return undefined;
    const fitting = cands.filter((c) => {
      const ranges = c.im.lines[c.line]!.ranges;
      return ranges.every((r, i) => values[i] !== undefined && values[i]! >= r[0] && values[i]! <= r[1]);
    });
    // Reine (einzeilige) Mods bevorzugen, wenn mehrere passen
    const pick = fitting.length === 1 ? fitting[0] : fitting.filter((c) => c.im.lines.length === 1).length === 1
      ? fitting.find((c) => c.im.lines.length === 1)
      : undefined;
    const affixType = uniformAffix(cands);
    if (!pick) {
      return { template, values, affix: affixType, group: undefined, tier: undefined, tradeHash: uniformHash(cands) };
    }
    const mod = pick.im.mod;
    const family = (this.modsByGroup.get(mod.group) ?? [])
      .filter((m) => m.mod.origin === origin && this.canRoll(m.mod, tags))
      .sort((a, b) => a.mod.level - b.mod.level);
    const rank = family.findIndex((m) => m.mod.id === mod.id) + 1;
    return {
      template,
      values,
      affix: (mod.t === 'P' ? 'prefix' : 'suffix') as 'prefix' | 'suffix',
      group: mod.group,
      tier: rank > 0 ? { rank, of: family.length, modId: mod.id, affixName: mod.affix, level: mod.level } : undefined,
      tradeHash: mod.trade[pick.line] ?? undefined,
    };
  }

  /** Kann diese Zeile auf einem Item mit diesen Tags als Modifikator stehen – und als Prefix oder Suffix? Über alle Herkünfte; nichts, wenn nicht. */
  affixOnItem(template: string, tags: string[]): 'prefix' | 'suffix' | undefined {
    for (const members of this.modsByGroup.values()) {
      for (const m of members) {
        if ((m.mod.t === 'P' || m.mod.t === 'S') && m.lines.some((l) => l.template === template) && this.canRoll(m.mod, tags)) return m.mod.t === 'P' ? 'prefix' : 'suffix';
      }
    }
    return undefined;
  }

  /** Alle Modifikator-Familien, die auf einem Item mit diesen Tags rollen können (bis Itemlevel). Ohne Tags: alle Familien der Herkunft. */
  rollableFamilies(tags: string[] | null, maxItemLevel = 100, origin = 'item'): ModFamily[] {
    const out: ModFamily[] = [];
    for (const [group, members] of this.modsByGroup) {
      const usable = members
        .filter((m) => m.mod.origin === origin && m.mod.level <= maxItemLevel && (!tags || this.canRoll(m.mod, tags)))
        .sort((a, b) => a.mod.level - b.mod.level);
      if (!usable.length) continue;
      const top = usable[usable.length - 1]!;
      out.push({
        group,
        affix: top.mod.t === 'P' ? 'prefix' : 'suffix',
        templates: top.lines.map((l) => l.template),
        tradeHashes: top.mod.trade,
        tiers: usable.map((m) => ({
          modId: m.mod.id,
          affixName: m.mod.affix,
          level: m.mod.level,
          ranges: m.lines.map((l) => l.ranges),
        })),
      });
    }
    return out;
  }

  // ---------------------------------------------------------------- Trade
  hasTradeId(id: string): boolean {
    return this.tradeIds.has(id);
  }

  /**
   * Sucht die Trade-Stat-ID zu einem Template. `hash` (aus den Mod-Daten) hat Vorrang.
   * Gibt nur IDs zurück, die in der Trade-Stat-Liste tatsächlich vorkommen.
   */
  tradeStatId(template: string, kind: ModKind | 'pseudo' = 'explicit', opts: { hash?: string; local?: boolean } = {}): string | undefined {
    const type = kind === 'rune' ? 'rune' : kind;
    if (opts.hash) {
      const id = `${type}.stat_${opts.hash}`;
      if (this.tradeIds.has(id)) return id;
    }
    const tries = opts.local ? [`${template} (Local)`, template] : [template, `${template} (Local)`];
    for (const t of tries) {
      const hit = (this.tradeByText.get(normalizeTradeText(t)) ?? []).find((s) => s.type === type);
      if (hit) return hit.id;
    }
    return undefined;
  }

  searchTradeStats(query: string, limit = 30): RawTradeStat[] {
    const q = query.toLowerCase().trim();
    if (!q) return [];
    const words = q.split(/\s+/);
    const hits: RawTradeStat[] = [];
    for (const s of this.tradeStats) {
      const t = s.text.toLowerCase();
      if (words.every((w) => t.includes(w))) {
        hits.push(s);
        if (hits.length >= limit * 4) break;
      }
    }
    const order = ['pseudo', 'explicit', 'implicit', 'rune', 'enchant', 'fractured', 'desecrated', 'crafted'];
    return hits
      .sort((a, b) => a.text.length - b.text.length || order.indexOf(a.type) - order.indexOf(b.type))
      .slice(0, limit);
  }

  tradeStatText(id: string): string | undefined {
    return this.tradeStats.find((s) => s.id === id)?.text;
  }

  // ---------------------------------------------------------------- Gems
  findGem(name: string): RawGem | undefined {
    const n = name.toLowerCase().trim();
    return this.gemByName.get(n) ?? this.gemByName.get(n.replace(/ support$/, ''));
  }

  searchGems(query: string, support?: boolean, limit = 20): RawGem[] {
    const q = query.toLowerCase().trim();
    const out: RawGem[] = [];
    for (const g of this.gems) {
      if (support !== undefined && g.support !== support) continue;
      if (g.name.includes('{')) continue;
      if (g.name.toLowerCase().includes(q)) out.push(g);
      if (out.length >= limit) break;
    }
    return out;
  }

  /**
   * Attributanforderung einer Gemme auf einem Level.
   * Formel aus Path of Building (CalcTools.getGemStatRequirement); Support-Gemmen: 0.
   */
  gemAttributeRequirement(gem: RawGem, level: number): { str: number; dex: number; int: number } {
    const lvlReq = gem.levels?.[String(level)]?.[0] ?? 0;
    const calc = (multi: number) => {
      if (!multi || gem.support) return 0;
      const req = Math.round((5 + (lvlReq - 3) * 1.7) * Math.pow(multi / 100, 0.9)) + 4;
      return req < 8 ? 0 : req;
    };
    return { str: calc(gem.str), dex: calc(gem.dex), int: calc(gem.int) };
  }

  gemLevelRequirement(gem: RawGem, level: number): number {
    return gem.levels?.[String(level)]?.[0] ?? 0;
  }

  gemSpiritCost(gem: RawGem, level: number): number {
    return gem.levels?.[String(level)]?.[1] ?? 0;
  }
}

function uniformAffix(cands: { im: IndexedMod }[]): 'prefix' | 'suffix' | undefined {
  const set = new Set(cands.map((c) => c.im.mod.t));
  if (set.size !== 1) return undefined;
  return set.has('P') ? 'prefix' : 'suffix';
}
function uniformHash(cands: { im: IndexedMod; line: number }[]): string | undefined {
  const set = new Set(cands.map((c) => c.im.mod.trade[c.line]).filter(Boolean));
  return set.size === 1 ? ([...set][0] as string) : undefined;
}

/** Trade-Texte schreiben „# to maximum Life“ ohne Vorzeichen – identisch zu unseren Templates. */
export function normalizeTradeText(text: string): string {
  return text.replace(/\+#/g, '#').replace(/\s+/g, ' ').trim().toLowerCase();
}
