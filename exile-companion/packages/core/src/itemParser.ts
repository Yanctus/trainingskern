// Liest Items aus: (a) im Spiel kopiertem Text (Strg+C / Strg+Alt+C), (b) Path-of-Building-Rohtext,
// (c) JSON der offiziellen Charakter-API. Ergebnis ist immer das einheitliche Item-Modell.
import type { GameData } from './gamedata.ts';
import { cleanText, parseModLine } from './modtext.ts';
import type { DataOrigin, Item, ItemCategory, ItemMod, ItemProps, ModKind, Rarity, Requirements, SlotId } from './types.ts';

let idCounter = 0;
export function newId(prefix = 'it'): string {
  idCounter += 1;
  return `${prefix}_${Date.now().toString(36)}_${idCounter.toString(36)}_${Math.random().toString(36).slice(2, 7)}`;
}

const CLASS_TO_CATEGORY: [RegExp, ItemCategory][] = [
  [/^helmets?$/i, 'helmet'], [/^body armours?$/i, 'body'], [/^gloves$/i, 'gloves'], [/^boots$/i, 'boots'],
  [/^belts?$/i, 'belt'], [/^amulets?$/i, 'amulet'], [/^rings?$/i, 'ring'], [/^shields?$/i, 'shield'],
  [/^foci$|^focus$/i, 'focus'], [/^bucklers?$/i, 'buckler'], [/^quivers?$/i, 'quiver'], [/^jewels?$/i, 'jewel'],
  [/^charms?$/i, 'charm'], [/^life flasks?$/i, 'lifeFlask'], [/^mana flasks?$/i, 'manaFlask'],
  [/tablet/i, 'tablet'], [/^waystones?$/i, 'waystone'],
  [/wand|stave|staff|sceptre|bow|mace|sword|axe|spear|flail|dagger|claw|talisman|trap/i, 'weapon'],
];

function categoryFromClass(itemClass: string | undefined): ItemCategory | undefined {
  if (!itemClass) return undefined;
  for (const [re, cat] of CLASS_TO_CATEGORY) if (re.test(itemClass.trim())) return cat;
  return undefined;
}

function parseRarity(s: string | undefined): Rarity {
  const r = (s ?? '').trim().toLowerCase();
  if (r.startsWith('uni') || r === 'relic') return 'unique';
  if (r.startsWith('rar')) return 'rare';
  if (r.startsWith('mag')) return 'magic';
  return 'normal';
}

const num = (s: string | undefined): number | undefined => {
  if (s == null) return undefined;
  const m = /-?\d+(?:\.\d+)?/.exec(s.replace(/,/g, ''));
  return m ? Number(m[0]) : undefined;
};

function applyProperty(key: string, value: string, props: ItemProps, item: Partial<Item>): boolean {
  const k = key.trim().toLowerCase();
  switch (k) {
    case 'armour': props.armour = num(value); return true;
    case 'evasion':
    case 'evasion rating': props.evasion = num(value); return true;
    case 'energy shield':
    case 'energyshield': props.energyShield = num(value); return true;
    case 'runic ward':
    case 'ward': props.ward = num(value); return true;
    case 'spirit': props.spirit = num(value); return true;
    case 'block chance': props.block = num(value); return true;
    case 'charm slots': props.charmSlots = num(value); return true;
    case 'quality': item.quality = num(value); return true;
    case 'item level': item.itemLevel = num(value); return true;
    case 'attacks per second': props.aps = num(value); return true;
    case 'critical hit chance': props.critChance = num(value); return true;
    case 'physical damage': {
      const m = /(\d+)\s*-\s*(\d+)/.exec(value);
      if (m) { props.physMin = Number(m[1]); props.physMax = Number(m[2]); }
      return true;
    }
    // Hinzugefügter Schaden einer Waffe („Elemental Damage: 5-9, 3-8“) – Eigenschaft, kein Modifikator.
    case 'fire damage': case 'cold damage': case 'lightning damage': case 'chaos damage': case 'elemental damage': {
      for (const m of value.matchAll(/(\d+)\s*-\s*(\d+)/g)) { props.addedMin = (props.addedMin ?? 0) + Number(m[1]); props.addedMax = (props.addedMax ?? 0) + Number(m[2]); }
      return true;
    }
    case 'sockets': item.sockets = value.trim().split(/\s+/).filter(Boolean).length; return true;
    case 'levelreq': (item.requirements ??= {}).level = num(value); return true;
    default: return false;
  }
}

function parseRequirementText(text: string, req: Requirements): void {
  const lvl = /Level:?\s*(\d+)/i.exec(text);
  if (lvl) req.level = Number(lvl[1]);
  for (const [attr, key] of [['Str', 'str'], ['Dex', 'dex'], ['Int', 'int']] as const) {
    const m = new RegExp(`(\\d+)\\s*(?:\\([^)]*\\)\\s*)?${attr}|${attr}[a-z]*:?\\s*(\\d+)`, 'i').exec(text);
    if (m) req[key] = Number(m[1] ?? m[2]);
  }
}

function makeMod(text: string, kind: ModKind, flags: Partial<ItemMod> = {}): ItemMod {
  const { template, values } = parseModLine(text);
  const clean = cleanText(text).replace(/\s*\((implicit|rune|enchant|crafted|fractured|desecrated)\)\s*$/i, '').replace(/(\d)\(-?[\d.]+--?[\d.]+\)/g, '$1');
  return { kind, text: clean, template, values, ...flags };
}

// ------------------------------------------------------------------ (a) Spieltext
/** Erkennt, ob ein Text wie ein im Spiel kopiertes Item aussieht. */
export function looksLikeItemText(text: string): boolean {
  return /^(Item Class:|Rarity:)/m.test(text) && /^-{4,}\s*$/m.test(text);
}

/** Teilt eine Zwischenablage mit mehreren Items (durch Leerzeilen getrennt) auf. */
export function splitItemTexts(text: string): string[] {
  const norm = text.replace(/\r\n/g, '\n').trim();
  const parts = norm.split(/\n\s*\n(?=(?:Item Class:|Rarity:))/);
  return parts.map((p) => p.trim()).filter(Boolean);
}

export function parseItemText(text: string, gd: GameData, origin: DataOrigin = 'item-text'): Item {
  const sections = text.replace(/\r\n/g, '\n').trim().split(/\n-{4,}\s*\n/).map((s) => s.split('\n').map((l) => l.trim()).filter(Boolean));
  const header = sections[0] ?? [];
  let itemClass: string | undefined;
  let rarity: Rarity = 'normal';
  const nameLines: string[] = [];
  for (const line of header) {
    const m = /^(Item Class|Rarity):\s*(.+)$/.exec(line);
    if (m?.[1] === 'Item Class') itemClass = m[2];
    else if (m?.[1] === 'Rarity') rarity = parseRarity(m[2]);
    else nameLines.push(line);
  }
  const item: Partial<Item> = { requirements: {} };
  const props: ItemProps = {};
  const mods: ItemMod[] = [];
  let pendingTier: { affix?: 'prefix' | 'suffix'; ingame?: number; name?: string; kind?: ModKind; flags?: Partial<ItemMod> } | undefined;
  const modSections: number[] = [];

  sections.slice(1).forEach((lines, si) => {
    let inRequirements = false;
    for (const line of lines) {
      if (/^(Corrupted|Twice Corrupted)$/i.test(line)) { item.corrupted = true; continue; }
      if (/^(Mirrored|Unidentified|Sanctified|Unmodifiable|Split|Fractured Item)$/i.test(line)) continue;
      if (/^Requires:?/i.test(line) || /^Requirements:?$/i.test(line)) {
        parseRequirementText(line, item.requirements!);
        inRequirements = /^Requirements:?$/i.test(line);
        continue;
      }
      if (inRequirements && /^(Level|Str|Dex|Int)[a-z]*:/i.test(line)) { parseRequirementText(line, item.requirements!); continue; }
      // Kopfzeile der erweiterten Kopie: { Prefix Modifier "Hale" (Tier: 3) — Life }
      const adv = /^\{\s*(?:(Fractured|Desecrated|Crafted)\s+)?(Prefix|Suffix|Implicit|Unique|Enchant|Rune)?\s*Modifier(?:\s+"([^"]*)")?(?:\s*\((?:Tier|Rank):\s*(\d+)\))?/i.exec(line);
      if (adv) {
        const flag = adv[1]?.toLowerCase();
        pendingTier = {
          affix: /prefix/i.test(adv[2] ?? '') ? 'prefix' : /suffix/i.test(adv[2] ?? '') ? 'suffix' : undefined,
          name: adv[3],
          ingame: adv[4] ? Number(adv[4]) : undefined,
          kind: /implicit/i.test(adv[2] ?? '') ? 'implicit' : /enchant/i.test(adv[2] ?? '') ? 'enchant' : /rune/i.test(adv[2] ?? '') ? 'rune' : 'explicit',
          flags: flag ? { [flag]: true } : {},
        };
        continue;
      }
      const kv = /^([A-Za-z ]+):\s*(.+)$/.exec(line);
      if (kv && applyProperty(kv[1]!, kv[2]!, props, item)) continue;
      if (kv && /^(Stack Size|Limited to|Radius|Uses Remaining|Waystone Tier|Charges|Lasts|Recovers)/i.test(kv[1]!)) continue;
      if (/^"|^Place into|^Right click|^Can only be|^Used when|^Shift click|^Travel to|^Use at/i.test(line)) continue;
      const tag = /\((implicit|rune|enchant|crafted|fractured|desecrated)\)\s*$/i.exec(line)?.[1]?.toLowerCase();
      const kind: ModKind = tag === 'implicit' ? 'implicit' : tag === 'rune' ? 'rune' : tag === 'enchant' ? 'enchant' : pendingTier?.kind ?? 'explicit';
      const mod = makeMod(line, kind, {
        ...(tag === 'crafted' ? { crafted: true } : {}),
        ...(tag === 'fractured' ? { fractured: true } : {}),
        ...(tag === 'desecrated' ? { desecrated: true } : {}),
        ...(pendingTier?.flags ?? {}),
        ...(pendingTier?.affix ? { affix: pendingTier.affix } : {}),
      });
      if (pendingTier?.ingame !== undefined) (mod as any)._ingame = pendingTier.ingame;
      (mod as any)._section = si;
      mods.push(mod);
      if (!modSections.includes(si)) modSections.push(si);
    }
  });

  // Flavour-Text von Uniques: letzter Abschnitt ohne Ziffern, wenn es mehrere Mod-Abschnitte gibt
  if (rarity === 'unique' && modSections.length > 1) {
    const last = modSections[modSections.length - 1];
    const lastMods = mods.filter((m) => (m as any)._section === last);
    if (lastMods.every((m) => m.values.length === 0)) for (const m of lastMods) mods.splice(mods.indexOf(m), 1);
  }

  const name = nameLines[0] ?? 'Unbekanntes Item';
  const baseType = nameLines.length > 1 ? nameLines[nameLines.length - 1]! : gd.findBase(name)?.name ?? name;
  return finalizeItem(
    {
      id: newId(),
      name,
      baseType,
      itemClass,
      category: categoryFromClass(itemClass) ?? 'other',
      rarity,
      requirements: item.requirements ?? {},
      itemLevel: item.itemLevel,
      quality: item.quality,
      corrupted: item.corrupted,
      sockets: item.sockets,
      props,
      mods,
      rawText: text.trim(),
      origin,
    },
    gd,
  );
}

// ------------------------------------------------------------------ (b) PoB-Rohtext
export function parsePobItemText(raw: string, gd: GameData, origin: DataOrigin = 'pob'): Item {
  const lines = raw.replace(/\r\n/g, '\n').split('\n').map((l) => l.trim()).filter(Boolean);
  let rarity: Rarity = 'normal';
  const nameLines: string[] = [];
  const item: Partial<Item> = { requirements: {} };
  const props: ItemProps = {};
  const mods: ItemMod[] = [];
  const runes: string[] = [];
  let implicitsLeft = -1;
  let headerDone = false;
  let i = 0;
  if (/^Rarity:/i.test(lines[0] ?? '')) {
    rarity = parseRarity(lines[0]!.split(':')[1]);
    i = 1;
  }
  for (; i < lines.length; i++) {
    const line = lines[i]!;
    if (!headerDone) {
      const kv = /^([A-Za-z ]+):\s*(.*)$/.exec(line);
      if (kv) {
        headerDone = nameLines.length > 0;
        if (!headerDone) { nameLines.push(line); continue; }
      } else if (nameLines.length < 2) { nameLines.push(line); continue; } else headerDone = true;
    }
    const kv = /^([A-Za-z ]+):\s*(.*)$/.exec(line);
    if (kv) {
      const key = kv[1]!;
      const value = kv[2]!;
      if (key === 'Implicits') { implicitsLeft = Number(value) || 0; continue; }
      if (key === 'Rune') { if (value && value !== 'None') runes.push(value); continue; }
      if (/^(Unique ID|League|Crafted|Prefix|Suffix|Catalyst|CatalystQuality|Talisman Tier|Variant|Selected Variant|Selected Variant Group|Base Type Id|Base Variant|Selected Base Variant|Version|Selected Version|Has Alt Variant|Selected Alt Variant|Unreleased|Radius|Limited to|Source|Requires Level|Allow Duplicate Variants)/.test(key)) {
        if (key === 'Requires Level') item.requirements!.level = num(value);
        continue;
      }
      if (applyProperty(key, value, props, item)) continue;
    }
    if (/^Corrupted$/i.test(line)) { item.corrupted = true; continue; }
    if (/^(Mirrored|Sanctified|Split)$/i.test(line)) continue;
    // Modifikator-Zeile mit {tags}
    let text = line;
    const flags: Partial<ItemMod> = {};
    let range: number | undefined;
    let isRune = false;
    let isEnchant = false;
    let skip = false;
    text = text.replace(/\{([a-zA-Z]+)(?::([^}]*))?\}/g, (_m, tag: string, val: string | undefined) => {
      if (tag === 'range') range = Number((val ?? '').split(',')[0]);
      else if (tag === 'rune') isRune = true;
      else if (tag === 'enchant') isEnchant = true;
      else if (tag === 'crafted') flags.crafted = true;
      else if (tag === 'fractured') flags.fractured = true;
      else if (tag === 'desecrated') flags.desecrated = true;
      else if (tag === 'prefix') flags.affix = 'prefix';
      else if (tag === 'suffix') flags.affix = 'suffix';
      else if (tag === 'disabled') skip = true;
      return '';
    });
    if (skip || !text.trim()) { if (implicitsLeft > 0) implicitsLeft--; continue; }
    // Wertebereiche auflösen: (a-b) mit range r → a + (b−a)·r
    if (/\(-?[\d.]+--?[\d.]+\)/.test(text)) {
      const r = range ?? 0.5;
      text = text.replace(/\((-?[\d.]+)-(-?[\d.]+)\)/g, (_m, a: string, b: string) => {
        const lo = Number(a);
        const hi = Number(b);
        const v = lo + (hi - lo) * r;
        const decimals = /\./.test(a) || /\./.test(b) ? 1 : 0;
        return v.toFixed(decimals).replace(/\.0$/, '');
      });
      flags.approximate = true;
    }
    const kind: ModKind = isRune ? 'rune' : isEnchant ? 'enchant' : implicitsLeft > 0 ? 'implicit' : 'explicit';
    if (implicitsLeft > 0) implicitsLeft--;
    mods.push(makeMod(text, kind, flags));
  }
  const name = nameLines[0] ?? 'Unbekanntes Item';
  const baseType = nameLines[1] ?? gd.findBase(name)?.name ?? name;
  const base = gd.findBase(baseType);
  return finalizeItem(
    {
      id: newId(),
      name,
      baseType,
      category: gd.categoryOfBase(base) ?? 'other',
      rarity,
      requirements: item.requirements ?? {},
      itemLevel: item.itemLevel,
      quality: item.quality,
      corrupted: item.corrupted,
      sockets: item.sockets,
      runes: runes.length ? runes : undefined,
      props,
      mods,
      rawText: raw.trim(),
      origin,
    },
    gd,
  );
}

// ------------------------------------------------------------------ (c) Offizielle API
const FRAME_RARITY: Record<number, Rarity> = { 0: 'normal', 1: 'magic', 2: 'rare', 3: 'unique', 9: 'unique', 10: 'unique', 11: 'normal', 12: 'magic', 13: 'rare', 14: 'unique' };
const API_SLOT: Record<string, SlotId> = {
  Weapon: 'weapon1', Offhand: 'offhand1', Weapon2: 'weapon2', Offhand2: 'offhand2', Helm: 'helmet', BodyArmour: 'body',
  Gloves: 'gloves', Boots: 'boots', Amulet: 'amulet', Ring: 'ring1', Ring2: 'ring2', Belt: 'belt',
};

/** Slot-Zuordnung wie im PoB-Importer (inventoryId + x). */
export function apiSlotOf(itemData: any): SlotId | undefined {
  const inv = String(itemData.inventoryId ?? '');
  if (inv === 'Flask') {
    const x = Number(itemData.x ?? 0);
    if (x === 0) return 'lifeFlask';
    if (x === 1) return 'manaFlask';
    return `charm${x - 1}` as SlotId;
  }
  if (inv === 'PassiveJewels') return `jewel${Number(itemData.x ?? 0) + 1}` as SlotId;
  return API_SLOT[inv];
}

function apiModLines(list: any[] | undefined): { text: string; flags: any }[] {
  if (!Array.isArray(list)) return [];
  const out: { text: string; flags: any }[] = [];
  for (const entry of list) {
    const desc = typeof entry === 'string' ? entry : entry?.description;
    const flags = typeof entry === 'object' && entry ? entry.flags ?? entry : {};
    if (typeof desc !== 'string') continue;
    for (const line of desc.split('\n')) if (line.trim()) out.push({ text: line.trim(), flags });
  }
  return out;
}

export function itemFromApi(d: any, gd: GameData, origin: DataOrigin = 'api'): Item {
  const props: ItemProps = {};
  const partial: Partial<Item> = { requirements: {} };
  for (const p of d.properties ?? []) {
    const name = cleanText(String(p.name ?? ''));
    const value = String(p.values?.[0]?.[0] ?? '');
    applyProperty(name, value, props, partial);
  }
  for (const r of d.requirements ?? []) {
    const name = cleanText(String(r.name ?? '')).toLowerCase();
    const value = num(String(r.values?.[0]?.[0] ?? ''));
    if (value === undefined) continue;
    if (name.startsWith('level')) partial.requirements!.level = value;
    else if (name.startsWith('str')) partial.requirements!.str = value;
    else if (name.startsWith('dex')) partial.requirements!.dex = value;
    else if (name.startsWith('int')) partial.requirements!.int = value;
  }
  const mods: ItemMod[] = [];
  for (const m of apiModLines(d.enchantMods)) mods.push(makeMod(m.text, 'enchant'));
  for (const m of apiModLines(d.runeMods)) mods.push(makeMod(m.text, 'rune'));
  for (const m of apiModLines(d.implicitMods)) mods.push(makeMod(m.text, 'implicit'));
  for (const m of apiModLines(d.explicitMods)) {
    mods.push(makeMod(m.text, 'explicit', {
      ...(m.flags?.fractured ? { fractured: true } : {}),
      ...(m.flags?.crafted ? { crafted: true } : {}),
      ...(m.flags?.desecrated ? { desecrated: true } : {}),
    }));
  }
  const typeLine = cleanText(String(d.typeLine ?? d.baseType ?? ''));
  const name = cleanText(String(d.name ?? '')) || typeLine;
  const baseType = cleanText(String(d.baseType ?? '')) || typeLine;
  const base = gd.findBase(baseType);
  const runes = (d.socketedItems ?? []).map((s: any) => cleanText(String(s.baseType ?? s.typeLine ?? ''))).filter(Boolean);
  return finalizeItem(
    {
      id: newId(),
      slot: apiSlotOf(d),
      name,
      baseType,
      category: gd.categoryOfBase(base) ?? 'other',
      rarity: FRAME_RARITY[Number(d.frameType ?? 0)] ?? 'normal',
      itemLevel: d.ilvl > 0 ? Number(d.ilvl) : partial.itemLevel,
      requirements: partial.requirements ?? {},
      quality: partial.quality,
      corrupted: !!d.corrupted,
      sockets: Array.isArray(d.sockets) ? d.sockets.length : partial.sockets,
      runes: runes.length ? runes : undefined,
      props,
      mods,
      origin,
    },
    gd,
  );
}

// ------------------------------------------------------------------ Anreicherung
/**
 * Ergänzt Kategorie, Basis-Anforderungen, Affix-Typ, Stufe und Trade-Hash aus den Spieldaten.
 * Verändert keine vom Benutzer/Import gelieferten Werte.
 */
export function finalizeItem(item: Item, gd: GameData): Item {
  const base = gd.findBase(item.baseType);
  if (base && base.name !== item.baseType && item.baseType.includes(base.name)) item.baseType = base.name;
  if (item.category === 'other' || !item.category) item.category = gd.categoryOfBase(base) ?? item.category ?? 'other';
  if (base) {
    item.requirements = {
      level: item.requirements.level ?? (base.req.level || undefined),
      str: item.requirements.str ?? (base.req.str || undefined),
      dex: item.requirements.dex ?? (base.req.dex || undefined),
      int: item.requirements.int ?? (base.req.int || undefined),
    };
    if (item.props.spirit === undefined && base.spirit) item.props.spirit = base.spirit;
    if (item.sockets === undefined && item.runes?.length) item.sockets = item.runes.length;
  }
  const tags = gd.itemTags(item.baseType, item.category);
  const origin = item.category === 'jewel' ? 'jewel' : item.category === 'charm' ? 'charm' : item.category === 'lifeFlask' || item.category === 'manaFlask' ? 'flask' : 'item';
  for (const mod of item.mods) {
    const ingame = (mod as any)._ingame as number | undefined;
    delete (mod as any)._ingame;
    delete (mod as any)._section;
    if (mod.kind !== 'explicit' || item.rarity === 'unique') continue;
    const info = gd.identifyMod(mod.text, tags, origin);
    if (!info) continue;
    mod.affix ??= info.affix;
    mod.group ??= info.group;
    mod.tradeHash ??= info.tradeHash;
    if (info.tier) mod.tier = { ...info.tier, ...(ingame !== undefined ? { ingame } : {}) };
  }
  return item;
}

/** Standard-Slot für ein Item, wenn keiner angegeben ist. */
export function defaultSlot(item: Item, occupied: Set<string>): SlotId | undefined {
  const pick = (...cands: string[]) => (cands.find((c) => !occupied.has(c)) ?? cands[0]) as SlotId;
  switch (item.category) {
    case 'helmet': return 'helmet';
    case 'body': return 'body';
    case 'gloves': return 'gloves';
    case 'boots': return 'boots';
    case 'belt': return 'belt';
    case 'amulet': return 'amulet';
    case 'ring': return pick('ring1', 'ring2');
    case 'weapon': return pick('weapon1', 'weapon2');
    case 'shield': case 'focus': case 'quiver': case 'buckler': return pick('offhand1', 'offhand2');
    case 'lifeFlask': return 'lifeFlask';
    case 'manaFlask': return 'manaFlask';
    case 'charm': return pick('charm1', 'charm2', 'charm3', 'charm4', 'charm5', 'charm6');
    case 'jewel': return pick(...Array.from({ length: 12 }, (_, i) => `jewel${i + 1}`));
    default: return undefined;
  }
}

/** Erstellt ein leeres, manuell zu füllendes Item. */
export function emptyItem(slot: SlotId, category: ItemCategory): Item {
  return { id: newId(), slot, name: '', baseType: '', category, rarity: 'rare', requirements: {}, props: {}, mods: [], origin: 'manual' };
}

/** Baut eine Modifikator-Zeile aus Freitext (für manuelle Eingabe). */
export function modFromText(text: string, kind: ModKind = 'explicit'): ItemMod {
  return makeMod(text, kind);
}
