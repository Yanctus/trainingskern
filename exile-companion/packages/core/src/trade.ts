// Trade-Filter: internes Filtermodell, Übersetzung in das Abfrageformat der offiziellen Handelsseite,
// Deep-Links und das Verstehen frei formulierter Suchwünsche (regelbasiert, deterministisch).
//
// Es werden keine Angebote abgerufen. Die App bereitet ausschließlich Filter vor; gesucht wird im Browser
// des Benutzers auf der offiziellen Seite.
import { gzipSync, strToU8 } from 'fflate';
import type { GameData } from './gamedata.ts';
import { KEY_TEMPLATES, fillTemplate, type EffectKey } from './modtext.ts';
import type { Item, ItemCategory, ModKind, Rarity } from './types.ts';

export type StatGroupType = 'and' | 'count' | 'weight' | 'not';

export interface TradeStatFilter {
  /** Vollständige Trade-Stat-ID, z. B. „explicit.stat_3299347043“; fehlt sie, ist der Filter nur manuell übertragbar. */
  id?: string;
  /** Lesbarer Text (Template), z. B. „# to maximum Life“. */
  text: string;
  min?: number;
  max?: number;
  weight?: number;
  disabled?: boolean;
  /** Warum dieser Filter gesetzt wurde. */
  reason?: string;
  /** Zwingender Filter (harte Anforderung) – bleibt beim Lockern in der AND-Gruppe. */
  essential?: boolean;
}

export interface TradeStatGroup {
  type: StatGroupType;
  /** Für COUNT: Mindestanzahl; für WEIGHT: Mindestsumme. */
  min?: number;
  max?: number;
  label?: string;
  filters: TradeStatFilter[];
}

export interface Range {
  min?: number;
  max?: number;
}

export interface TradeFilterSpec {
  league: string;
  status: 'securable' | 'available' | 'online' | 'any';
  /** Kategorie-Option der Handelsseite, z. B. „armour.gloves“. */
  category?: string;
  categoryLabel?: string;
  baseType?: string;
  name?: string;
  rarity?: 'nonunique' | 'unique' | 'rare' | 'magic' | 'normal';
  itemLevel?: Range;
  requiredLevel?: Range;
  quality?: Range;
  corrupted?: boolean;
  price?: Range & { currency: string };
  equipment?: { es?: Range; ar?: Range; ev?: Range; spirit?: Range; runeSockets?: Range };
  waystoneTier?: Range;
  groups: TradeStatGroup[];
  /** Hinweise, die sich nicht als Filter ausdrücken lassen. */
  notes: string[];
}

export const STATUS_LABELS: Record<TradeFilterSpec['status'], string> = {
  securable: 'Instant Buyout',
  available: 'Instant Buyout & In Person',
  online: 'In Person (Online)',
  any: 'Any',
};

export const CURRENCY_OPTIONS: Record<string, string> = { divine: 'Divine Orb', exalted: 'Exalted Orb', chaos: 'Chaos Orb' };

const WEAPON_CATEGORY: Record<string, string> = {
  Bow: 'weapon.bow', Crossbow: 'weapon.crossbow', Trap: 'weapon.trap', Talisman: 'weapon.talisman', Staff: 'weapon.staff',
  'Two Hand Sword': 'weapon.twosword', 'Two Hand Axe': 'weapon.twoaxe', 'Two Hand Mace': 'weapon.twomace',
  'One Hand Sword': 'weapon.onesword', Spear: 'weapon.spear', Flail: 'weapon.flail', 'One Hand Axe': 'weapon.oneaxe',
  'One Hand Mace': 'weapon.onemace', Sceptre: 'weapon.sceptre', Wand: 'weapon.wand', Dagger: 'weapon.dagger', Claw: 'weapon.claw',
};
const CATEGORY_OPTION: Partial<Record<ItemCategory, [string, string]>> = {
  helmet: ['armour.helmet', 'Helmet'], body: ['armour.chest', 'Body Armour'], gloves: ['armour.gloves', 'Gloves'],
  boots: ['armour.boots', 'Boots'], belt: ['accessory.belt', 'Belt'], amulet: ['accessory.amulet', 'Amulet'],
  ring: ['accessory.ring', 'Ring'], shield: ['armour.shield', 'Shield'], focus: ['armour.focus', 'Focus'],
  buckler: ['armour.buckler', 'Buckler'], quiver: ['armour.quiver', 'Quiver'], jewel: ['jewel', 'Jewel'],
  charm: ['flask.charm', 'Charm'], lifeFlask: ['flask.life', 'Life Flask'], manaFlask: ['flask.mana', 'Mana Flask'],
  tablet: ['map.tablet', 'Tablet'], waystone: ['map.waystone', 'Waystone'], weapon: ['weapon', 'Any Weapon'],
};

/** Kategorie-Option der Handelsseite für ein Item bzw. eine Kategorie (Zuordnung wie in PoB/Exiled Exchange 2). */
export function tradeCategory(category: ItemCategory, baseTypeClass?: string, subType?: string): { option?: string; label: string } {
  if (category === 'weapon' && baseTypeClass) {
    if (baseTypeClass === 'Staff' && subType === 'Warstaff') return { option: 'weapon.warstaff', label: 'Quarterstaff' };
    if (WEAPON_CATEGORY[baseTypeClass]) return { option: WEAPON_CATEGORY[baseTypeClass], label: baseTypeClass };
  }
  const c = CATEGORY_OPTION[category];
  return c ? { option: c[0], label: c[1] } : { label: 'Any' };
}

export function emptyFilter(league: string): TradeFilterSpec {
  return { league, status: 'securable', groups: [{ type: 'and', filters: [] }], notes: [] };
}

const rangeObj = (r: Range | undefined) => {
  if (!r) return undefined;
  const o: Record<string, number> = {};
  if (r.min !== undefined && Number.isFinite(r.min)) o.min = r.min;
  if (r.max !== undefined && Number.isFinite(r.max)) o.max = r.max;
  return Object.keys(o).length ? o : undefined;
};

/**
 * Lockert einen Filter: Nicht zwingende AND-Filter wandern in eine COUNT-Gruppe, in der einer fehlen darf.
 * In schon vorhandenen COUNT-Gruppen darf einer mehr fehlen; verlangte eine Gruppe nur einen Wert, entfällt sie.
 */
export function relaxFilter(spec: TradeFilterSpec): TradeFilterSpec {
  const out: TradeFilterSpec = structuredClone(spec);
  const notes: string[] = [];
  let loosened = false;
  out.groups = out.groups.filter((g) => {
    if (g.type !== 'count') return true;
    const n = g.filters.filter((f) => !f.disabled).length;
    const min = Math.min(g.min ?? 1, n);
    loosened = true;
    if (min <= 1) return false;
    g.min = min - 1;
    if (g.label) {
      const base = g.label.replace(/(?:^| – )(?:mindestens \d+ von \d+|alle \d+|Pflicht)$/, '');
      g.label = `${base ? `${base} – ` : ''}mindestens ${min - 1} von ${n}`;
    }
    return true;
  });
  if (loosened) notes.push('Gelockert: In den COUNT-Gruppen darf ein Wert mehr fehlen; eine Gruppe, die nur einen Wert verlangte, entfällt.');
  const and = out.groups.find((g) => g.type === 'and');
  const optional = and ? and.filters.filter((f) => !f.essential && !f.disabled) : [];
  if (and && optional.length >= 2) {
    and.filters = and.filters.filter((f) => f.essential || f.disabled);
    out.groups.push({ type: 'count', min: optional.length - 1, label: `mindestens ${optional.length - 1} von ${optional.length}`, filters: optional });
    notes.push('Gelockert: Nicht zwingende Modifikatoren stehen in einer COUNT-Gruppe; die erwarteten Mindestwerte gelten dann nicht mehr vollständig.');
  }
  out.groups = out.groups.filter((g) => g.filters.length > 0);
  if (!out.groups.length) out.groups = [{ type: 'and', filters: [] }];
  out.notes = [...out.notes, ...notes.filter((n) => !out.notes.includes(n))];
  return out;
}

/** Übersetzt den Filter in das `query`-Objekt der offiziellen Handelsseite. Filter ohne ID werden ausgelassen. */
export function toTradeQuery(spec: TradeFilterSpec): { query: any; skipped: TradeStatFilter[] } {
  const skipped: TradeStatFilter[] = [];
  const stats = spec.groups
    .map((g) => {
      const filters = g.filters
        .filter((f) => {
          if (f.disabled) return false;
          if (!f.id) { skipped.push(f); return false; }
          return true;
        })
        .map((f) => {
          const value: Record<string, number> = {};
          if (f.min !== undefined) value.min = f.min;
          if (f.max !== undefined) value.max = f.max;
          if (g.type === 'weight') value.weight = f.weight ?? 1;
          return { id: f.id!, ...(Object.keys(value).length ? { value } : {}), disabled: false };
        });
      const value = rangeObj({ min: g.min, max: g.max });
      return { type: g.type, filters, ...(value && g.type !== 'and' && g.type !== 'not' ? { value } : {}) };
    })
    .filter((g, i) => g.filters.length > 0 || i === 0);
  if (!stats.length) stats.push({ type: 'and', filters: [] });

  const filters: any = {};
  const type: any = {};
  if (spec.category) type.category = { option: spec.category };
  if (spec.rarity) type.rarity = { option: spec.rarity };
  if (rangeObj(spec.itemLevel)) type.ilvl = rangeObj(spec.itemLevel);
  if (rangeObj(spec.quality)) type.quality = rangeObj(spec.quality);
  if (Object.keys(type).length) filters.type_filters = { filters: type };
  if (rangeObj(spec.requiredLevel)) filters.req_filters = { filters: { lvl: rangeObj(spec.requiredLevel) } };
  const eq: any = {};
  if (rangeObj(spec.equipment?.es)) eq.es = rangeObj(spec.equipment?.es);
  if (rangeObj(spec.equipment?.ar)) eq.ar = rangeObj(spec.equipment?.ar);
  if (rangeObj(spec.equipment?.ev)) eq.ev = rangeObj(spec.equipment?.ev);
  if (rangeObj(spec.equipment?.spirit)) eq.spirit = rangeObj(spec.equipment?.spirit);
  if (rangeObj(spec.equipment?.runeSockets)) eq.rune_sockets = rangeObj(spec.equipment?.runeSockets);
  if (Object.keys(eq).length) filters.equipment_filters = { filters: eq };
  if (rangeObj(spec.waystoneTier)) filters.map_filters = { filters: { map_tier: rangeObj(spec.waystoneTier) } };
  if (spec.corrupted !== undefined) filters.misc_filters = { filters: { corrupted: { option: spec.corrupted ? 'true' : 'false' } } };
  if (spec.price && (spec.price.max !== undefined || spec.price.min !== undefined)) {
    filters.trade_filters = { filters: { price: { option: spec.price.currency, ...rangeObj(spec.price) } } };
  }
  const query: any = { status: { option: spec.status }, stats };
  if (spec.name) query.name = spec.name;
  if (spec.baseType) query.type = spec.baseType;
  if (Object.keys(filters).length) query.filters = filters;
  return { query, skipped };
}

const TRADE_HOST = 'https://www.pathofexile.com';

function encodeLeague(league: string): string {
  return encodeURIComponent(league).replace(/%20/g, '+');
}

function base64Url(bytes: Uint8Array): string {
  let bin = '';
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_');
}

export type DeepLinkMode = 'q-param' | 'path-gzip' | 'none';

export interface TradeLink {
  /** Seite der Liga ohne Filter – funktioniert immer. */
  plainUrl: string;
  /** Vorbefüllter Link (falls Modus aktiv). */
  deepUrl?: string;
  mode: DeepLinkMode;
  /** Beschreibung der verwendeten Methode und ihres Beleg-Status. */
  method: string;
  query: any;
  skipped: TradeStatFilter[];
}

/**
 * Baut den Link zur offiziellen Handelsseite.
 *  - 'q-param':  …/trade2/search/poe2/<League>?q=<JSON {query, sort}>        (so in Exiled Exchange 2)
 *  - 'path-gzip': …/trade2/search/poe2/<League>/<Base64URL(gzip(query))>      (so in Path of Building PoE2)
 * Beide Formen werden von der Seite selbst ausgewertet, sind aber nicht offiziell dokumentiert.
 */
export function buildTradeLink(spec: TradeFilterSpec, mode: DeepLinkMode = 'q-param'): TradeLink {
  const { query, skipped } = toTradeQuery(spec);
  const plainUrl = `${TRADE_HOST}/trade2/search/poe2/${encodeLeague(spec.league || 'Standard')}`;
  if (mode === 'none') {
    return { plainUrl, mode, method: 'Kein vorbefüllter Link – Filter bitte manuell übertragen.', query, skipped };
  }
  if (mode === 'path-gzip') {
    const packed = base64Url(gzipSync(strToU8(JSON.stringify(query)), { level: 9, mtime: 0 }));
    return {
      plainUrl, deepUrl: `${plainUrl}/${packed}`, mode, query, skipped,
      method: 'Abfrage als komprimiertes Pfadsegment (Verfahren von Path of Building PoE2). Nicht offiziell dokumentiert.',
    };
  }
  const body = JSON.stringify({ query, sort: { price: 'asc' } });
  return {
    plainUrl, deepUrl: `${plainUrl}?q=${encodeURIComponent(body)}`, mode, query, skipped,
    method: 'Abfrage als URL-Parameter „q“ (Verfahren von Exiled Exchange 2). Nicht offiziell dokumentiert.',
  };
}

/** Vollständige, lesbare Filterliste zum manuellen Übertragen. */
export function describeFilter(spec: TradeFilterSpec): { section: string; lines: string[] }[] {
  const out: { section: string; lines: string[] }[] = [];
  const range = (r: Range | undefined, unit = '') => {
    if (!r || (r.min === undefined && r.max === undefined)) return undefined;
    if (r.min !== undefined && r.max !== undefined) return `${r.min}${unit} – ${r.max}${unit}`;
    return r.min !== undefined ? `min. ${r.min}${unit}` : `max. ${r.max}${unit}`;
  };
  const type: string[] = [`League: ${spec.league || 'Standard'}`, `Listed: ${STATUS_LABELS[spec.status]}`];
  if (spec.name) type.push(`Item Name: ${spec.name}`);
  if (spec.baseType) type.push(`Item Base: ${spec.baseType}`);
  if (spec.categoryLabel || spec.category) type.push(`Item Category: ${spec.categoryLabel ?? spec.category}`);
  if (spec.rarity) type.push(`Item Rarity: ${spec.rarity === 'nonunique' ? 'Any Non-Unique' : spec.rarity}`);
  if (range(spec.itemLevel)) type.push(`Item Level: ${range(spec.itemLevel)}`);
  if (range(spec.quality)) type.push(`Quality: ${range(spec.quality, '%')}`);
  out.push({ section: 'Type Filters', lines: type });
  const req: string[] = [];
  if (range(spec.requiredLevel)) req.push(`Level: ${range(spec.requiredLevel)}`);
  if (req.length) out.push({ section: 'Requirements', lines: req });
  const eq: string[] = [];
  if (range(spec.equipment?.es)) eq.push(`Energy Shield: ${range(spec.equipment?.es)}`);
  if (range(spec.equipment?.ar)) eq.push(`Armour: ${range(spec.equipment?.ar)}`);
  if (range(spec.equipment?.ev)) eq.push(`Evasion: ${range(spec.equipment?.ev)}`);
  if (range(spec.equipment?.spirit)) eq.push(`Spirit: ${range(spec.equipment?.spirit)}`);
  if (range(spec.equipment?.runeSockets)) eq.push(`Rune Sockets: ${range(spec.equipment?.runeSockets)}`);
  if (eq.length) out.push({ section: 'Equipment Filters', lines: eq });
  if (range(spec.waystoneTier)) out.push({ section: 'Waystone Filters', lines: [`Waystone Tier: ${range(spec.waystoneTier)}`] });
  if (spec.corrupted !== undefined) out.push({ section: 'Miscellaneous', lines: [`Corrupted: ${spec.corrupted ? 'Yes' : 'No'}`] });
  if (spec.price && (spec.price.max !== undefined || spec.price.min !== undefined)) {
    out.push({ section: 'Trade Filters', lines: [`Buyout Price: ${range(spec.price)} ${CURRENCY_OPTIONS[spec.price.currency] ?? spec.price.currency}`] });
  }
  spec.groups.forEach((g, i) => {
    const active = g.filters.filter((f) => !f.disabled);
    if (!active.length) return;
    const head = g.type === 'and' ? 'Stat Filters (AND)' : g.type === 'count' ? `Stat Filters (COUNT, min. ${g.min ?? 1})` : g.type === 'weight' ? `Stat Filters (WEIGHTED SUM${g.min !== undefined ? `, min. ${g.min}` : ''})` : 'Stat Filters (NOT)';
    out.push({
      section: `${head}${g.label ? ` – ${g.label}` : spec.groups.length > 1 ? ` #${i + 1}` : ''}`,
      lines: active.map((f) => {
        const r = range({ min: f.min, max: f.max });
        const w = g.type === 'weight' ? ` · Gewicht ${f.weight ?? 1}` : '';
        return `${f.text}${r ? ` · ${r}` : ''}${w}${f.id ? '' : ' · (keine Stat-ID gefunden – auf der Seite per Text suchen)'}`;
      }),
    });
  });
  if (spec.notes.length) out.push({ section: 'Hinweise', lines: spec.notes });
  return out;
}

/** Erstellt einen Stat-Filter aus einem Template, inklusive Nachschlagen der Trade-ID. */
export function statFilter(
  gd: GameData, template: string, opts: { min?: number; max?: number; kind?: ModKind | 'pseudo'; hash?: string; local?: boolean; reason?: string; weight?: number } = {},
): TradeStatFilter {
  const id = gd.tradeStatId(template, opts.kind ?? 'explicit', { hash: opts.hash, local: opts.local });
  return { id, text: template, min: opts.min, max: opts.max, reason: opts.reason, weight: opts.weight };
}

export function statFilterForKey(gd: GameData, key: EffectKey, opts: { min?: number; reason?: string; local?: boolean } = {}): TradeStatFilter | undefined {
  const template = KEY_TEMPLATES[key];
  if (!template) return undefined;
  return statFilter(gd, template, opts);
}

/** Der Wert, mit dem die Handelsseite eine Zeile vergleicht: bei „Adds # to #“ der Mittelwert beider Zahlen, sonst die erste Zahl. */
export function tradeValue(template: string, values: number[]): number | undefined {
  if (!values.length) return undefined;
  return values.length >= 2 && /# to #/.test(template) ? (values[0]! + values[1]!) / 2 : values[0]!;
}

/** Mindestwert „etwa so gut wie heute“: mindestens der Anteil `tolerance` des heutigen Werts (aufgerundet); Skill-Level bleiben voll. */
export function keepMinimum(template: string, values: number[], tolerance = 0.8): number | undefined {
  const v = tradeValue(template, values);
  if (v === undefined) return undefined;
  if (/Level of/.test(template) || v <= 0) return v;
  return Math.min(v, Math.ceil(v * tolerance - 1e-9));
}

/** Filter für „genau dieses Item nochmal / ähnlich“: Kategorie + alle expliziten Mods mit ~Wert. */
export function filterFromItem(item: Item, gd: GameData, league: string, tolerance = 0.8): TradeFilterSpec {
  const base = gd.findBase(item.baseType);
  const cat = tradeCategory(item.category, base?.type, base?.subType);
  const spec = emptyFilter(league);
  spec.category = cat.option;
  spec.categoryLabel = cat.label;
  if (item.rarity === 'unique') {
    spec.rarity = 'unique';
    spec.name = item.name;
    spec.baseType = item.baseType;
    return spec;
  }
  spec.rarity = 'nonunique';
  for (const mod of item.mods.filter((m) => m.kind === 'explicit')) {
    const local = /Energy Shield|Armour|Evasion/.test(mod.template) && ['helmet', 'body', 'gloves', 'boots', 'shield', 'focus', 'buckler'].includes(item.category);
    const f = statFilter(gd, mod.template, { hash: mod.tradeHash, local });
    if (mod.values.length) f.min = keepMinimum(mod.template, mod.values, tolerance);
    spec.groups[0]!.filters.push(f);
  }
  return spec;
}

// ------------------------------------------------------------------ Freitext verstehen
export interface TradeIntent {
  raw: string;
  category?: ItemCategory;
  /** Bevorzugter Slot (z. B. ring1), falls der Charakter dort etwas trägt. */
  slotHint?: string;
  maxPrice?: number;
  currency?: string;
  maxRequiredLevel?: number;
  minItemLevel?: number;
  wanted: { key?: EffectKey; template: string; min?: number; label: string }[];
  better: boolean;
  cheap: boolean;
  transitional: boolean;
  maximize: boolean;
  tabletType?: string;
  rarity?: Rarity;
  corrupted?: boolean;
  waystoneTier?: number;
  /** Was verstanden wurde – zur Anzeige. */
  understood: string[];
  /** Was nicht zugeordnet werden konnte. */
  unknown: string[];
}

const CATEGORY_WORDS: [RegExp, ItemCategory, string][] = [
  [/(?<![a-zäöüß])[a-zäöüß]*(handschuhe?n?|gloves)(?![a-zäöüß])/i, 'gloves', 'Gloves'],
  [/(?<![a-zäöüß])[a-zäöüß]*(schuhe?n?|stiefeln?|boots)(?![a-zäöüß])/i, 'boots', 'Boots'],
  [/(?<![a-zäöüß])(helm|helmet|kopfbedeckung)(?![a-zäöüß])/i, 'helmet', 'Helmet'],
  [/(?<![a-zäöüß])(brust(panzer|rüstung)?|körperrüstung|body ?armou?r|chest|rüstung)(?![a-zäöüß])/i, 'body', 'Body Armour'],
  [/(?<![a-zäöüß])[a-zäöüß]*(gürtel|belt)(?![a-zäöüß])/i, 'belt', 'Belt'],
  [/(?<![a-zäöüß])[a-zäöüß]*(amulette?|amulet|halskette)(?![a-zäöüß])/i, 'amulet', 'Amulet'],
  [/(?<![a-zäöüß])(ringe?|ring)(?![a-zäöüß])/i, 'ring', 'Ring'],
  [/(?<![a-zäöüß])(schilde?|shield)(?![a-zäöüß])/i, 'shield', 'Shield'],
  [/(?<![a-zäöüß])(fokus|focus)(?![a-zäöüß])/i, 'focus', 'Focus'],
  [/(?<![a-zäöüß])(köcher|quiver)(?![a-zäöüß])/i, 'quiver', 'Quiver'],
  [/(?<![a-zäöüß])(juwel|jewel)(?![a-zäöüß])/i, 'jewel', 'Jewel'],
  [/(?<![a-zäöüß])(charms?)(?![a-zäöüß])/i, 'charm', 'Charm'],
  [/(?<![a-zäöüß])tablets?(?![a-zäöüß])/i, 'tablet', 'Tablet'],
  [/(?<![a-zäöüß])waystones?(?![a-zäöüß])/i, 'waystone', 'Waystone'],
  [/(?<![a-zäöüß])(waffe|weapon|stab|staff|zauberstab|wand|zepter|sceptre|bogen|bow|armbrust|crossbow|speer|spear|streitkolben|mace|schwert|sword|axt|axe|quarterstaff)(?![a-zäöüß])/i, 'weapon', 'Weapon'],
];

const STAT_WORDS: [RegExp, EffectKey | null, string, string?][] = [
  [/lightning\s*res(istance|i)?|blitz\s*-?\s*resistenz|blitzres/i, 'lightningRes', 'Lightning Resistance'],
  [/fire\s*res(istance|i)?|feuer\s*-?\s*resistenz|feuerres/i, 'fireRes', 'Fire Resistance'],
  [/cold\s*res(istance|i)?|kälte\s*-?\s*resistenz|kälteres/i, 'coldRes', 'Cold Resistance'],
  [/chaos\s*res(istance|i)?|chaos\s*-?\s*resistenz/i, 'chaosRes', 'Chaos Resistance'],
  [/cold\s*damage|kälteschaden/i, 'coldDamageInc', 'increased Cold Damage'],
  [/fire\s*damage|feuerschaden/i, 'fireDamageInc', 'increased Fire Damage'],
  [/lightning\s*damage|blitzschaden/i, 'lightningDamageInc', 'increased Lightning Damage'],
  [/chaos\s*damage|chaosschaden/i, 'chaosDamageInc', 'increased Chaos Damage'],
  [/elemental\s*damage|elementarschaden/i, 'elementalDamageInc', 'increased Elemental Damage'],
  [/spell\s*damage|zauberschaden/i, 'spellDamageInc', 'increased Spell Damage'],
  [/cast\s*speed|zaubertempo|wirkgeschwindigkeit/i, 'castSpeedInc', 'increased Cast Speed'],
  [/attack\s*speed|angriffstempo|angriffsgeschwindigkeit/i, 'attackSpeedInc', 'increased Attack Speed'],
  [/crit(ical)?\s*(damage|multi|schaden)/i, 'critDamageInc', 'increased Critical Damage Bonus'],
  [/crit(ical)?(\s*(hit\s*)?chance)?|krit(isch\w*)?/i, 'critChanceInc', 'increased Critical Hit Chance'],
  [/\bspirit\b/i, 'spirit', 'Spirit'],
  [/energy\s*shield|energieschild|\bes\b/i, 'energyShield', 'Energy Shield'],
  [/(maximum\s*)?life|leben\b/i, 'life', 'Maximum Life'],
  [/\bmana\b/i, 'mana', 'Maximum Mana'],
  [/movement\s*speed|lauftempo|bewegungstempo|bewegungsgeschwindigkeit|move\s*speed/i, 'movementSpeed', 'Movement Speed'],
  [/strength|stärke\b/i, 'str', 'Strength'],
  [/dexterity|geschick(lichkeit)?\b/i, 'dex', 'Dexterity'],
  [/intelligence|intelligenz\b/i, 'int', 'Intelligence'],
  [/rarity|seltenheit/i, 'rarity', 'Rarity of Items found'],
  [/(spell\s*)?skill\s*-?\s*level|level of all spell/i, 'spellSkillLevel', 'Level of all Spell Skills'],
  [/\barmou?r\b(?!\s*(body|chest))/i, 'armour', 'Armour'],
  [/evasion|ausweichen/i, 'evasion', 'Evasion'],
  [/xp|experience|erfahrung/i, null, 'increased Experience gain', '#% increased Experience gain in Map'],
  [/pack\s*size|monsterdichte/i, null, 'increased Pack Size', '#% increased Pack Size in Map'],
  [/magic\s*monsters?/i, null, 'increased Magic Monsters', 'Map has #% increased Magic Monsters'],
  [/rare\s*monsters?/i, null, 'increased number of Rare Monsters', 'Map has #% increased number of Rare Monsters'],
];

const TABLET_WORDS: [RegExp, string][] = [
  [/breach/i, 'Breach'], [/abyss/i, 'Abyss'], [/delirium/i, 'Delirium'], [/ritual/i, 'Ritual'],
  [/expedition/i, 'Expedition'], [/overseer/i, 'Overseer'], [/irradiated/i, 'Irradiated'], [/temple/i, 'Temple'],
];

/** Versteht einen frei formulierten Suchwunsch. Rein regelbasiert – das Ergebnis wird dem Benutzer vollständig angezeigt. */
export function parseTradeRequest(text: string): TradeIntent {
  const intent: TradeIntent = { raw: text, wanted: [], better: false, cheap: false, transitional: false, maximize: false, understood: [], unknown: [] };
  let rest = ` ${text} `;
  const take = (re: RegExp): RegExpExecArray | null => {
    const m = re.exec(rest);
    if (m) rest = rest.slice(0, m.index) + ' ' + rest.slice(m.index + m[0].length);
    return m;
  };

  const price = take(/(?:f(?:ü|ue)r\s+)?(?:max(?:imal)?\.?|bis(?:\s+zu)?|unter|höchstens|budget(?:\s+von)?)\s*(\d+(?:[.,]\d+)?)\s*(divines?|div|exalted|exalts?|ex|chaos|c)\b(?:\s*orbs?)?/i)
    ?? take(/(\d+(?:[.,]\d+)?)\s*(divines?|div|exalted|exalts?|ex|chaos)\b(?:\s*orbs?)?/i);
  if (price) {
    intent.maxPrice = Number(price[1]!.replace(',', '.'));
    const c = price[2]!.toLowerCase();
    intent.currency = c.startsWith('d') ? 'divine' : c.startsWith('e') ? 'exalted' : 'chaos';
    intent.understood.push(`Budget: max. ${intent.maxPrice} ${CURRENCY_OPTIONS[intent.currency]}`);
  }
  const lvl = take(/(?:bis|ab|für|unter|max\.?)\s*(?:char(?:akter)?\s*-?\s*)?(?:level|lvl|stufe)\s*(\d{1,3})/i) ?? take(/(?:level|lvl|stufe)\s*(\d{1,3})/i);
  if (lvl) {
    intent.maxRequiredLevel = Number(lvl[1]);
    intent.understood.push(`Required Level: max. ${intent.maxRequiredLevel}`);
  }
  const tier = take(/\b(?:tier|t)\s*(\d{1,2})\b/i);
  if (tier) {
    intent.waystoneTier = Number(tier[1]);
    intent.understood.push(`Waystone Tier: ${intent.waystoneTier}`);
  }
  if (take(/\b(besser\w*|upgrade|verbesser\w*|stärker\w*)\b/i)) { intent.better = true; intent.understood.push('Besser als das aktuell ausgerüstete Item'); }
  if (take(/\b(günstig\w*|billig\w*|preiswert\w*|cheap)\b/i)) { intent.cheap = true; intent.understood.push('Günstig (niedrige Preisobergrenze)'); }
  if (take(/\b(maxim\w*|möglichst\s+(viel|hoh\w*)|höchst\w*|max\b)/i)) { intent.maximize = true; intent.understood.push('Wert möglichst hoch'); }
  if (take(/\b(unkorrumpiert|nicht\s+korrumpiert|uncorrupted)\b/i)) { intent.corrupted = false; intent.understood.push('Nicht Corrupted'); }
  else if (take(/\b(korrumpiert|corrupted)\b/i)) { intent.corrupted = true; intent.understood.push('Corrupted'); }
  if (take(/\bunique\b/i)) { intent.rarity = 'unique'; intent.understood.push('Rarity: Unique'); }
  else if (take(/\b(rare|selten\w*)\b/i)) { intent.rarity = 'rare'; intent.understood.push('Rarity: Rare'); }

  for (const [re, type] of TABLET_WORDS) {
    if (/tablet/i.test(rest) && re.test(rest)) {
      intent.tabletType = type;
      take(re);
      intent.understood.push(`Tablet-Typ: ${type}`);
      break;
    }
  }
  for (const [re, cat, label] of CATEGORY_WORDS) {
    if (take(re)) {
      intent.category = cat;
      intent.understood.push(`Kategorie: ${label}`);
      break;
    }
  }
  // erst nach der Kategorie prüfen: „Übergangsschuhe“ trägt beide Signale in einem Wort
  if (/übergang|transition|leveling/i.test(text)) { take(/übergang[a-zäöüß]*|transition\w*|leveling/i); intent.transitional = true; intent.understood.push('Übergangsitem (jetzt tragbar)'); }
  for (const [re, key, label, template] of STAT_WORDS) {
    const m = take(re);
    if (!m) continue;
    // Mindestwert direkt hinter/vor dem Begriff („mindestens 30 Lightning Resistance“)
    const around = new RegExp(`(?:mind(?:estens)?\\.?|min\\.?|ab|>=?)\\s*(\\d+)\\s*%?\\s*$`, 'i').exec(rest.slice(0, m.index));
    const min = around ? Number(around[1]) : undefined;
    const tpl = template ?? KEY_TEMPLATES[key!];
    if (!tpl) continue;
    intent.wanted.push({ key: key ?? undefined, template: tpl, min, label });
    intent.understood.push(`Modifikator: ${label}${min !== undefined ? ` (min. ${min})` : ''}`);
  }
  const leftovers = rest
    .replace(/[.,;:!?„“"()]/g, ' ')
    .split(/\s+/)
    .filter((w) => w.length > 3 && !/^(suche?|mir|eine?n?|einem|einer|finde|brauche|ich|mit|und|oder|für|maximal|bitte|mein\w*|meine|dem|der|die|das|bessere?|zeig\w*|welche?\w*|sollte?|kann|kaufen|bonus|nächst\w*|einen|orbs?|zum|zur|eine|gibt|mindestens|damage|schaden)$/i.test(w));
  intent.unknown = [...new Set(leftovers)];
  return intent;
}

/** Baut aus Werten eine lesbare Mod-Zeile. */
export function exampleText(template: string, min?: number): string {
  return min === undefined ? template : fillTemplate(template, [min]);
}
