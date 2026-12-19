// Ziel-Build aus Guide-Text: Der Benutzer kopiert Abschnitte eines Build-Guides (Ausrüstung, Skills) in die App.
// Dieses Regelwerk erkennt darin Slots, Item-Namen, Basistypen, Modifikatoren, Skill- und Support-Gems anhand der Spieldaten.
// Es ruft nichts ab und rät nichts: Zeilen, die sich nicht zuordnen lassen, werden unverändert als „nicht erkannt“ zurückgegeben.
import type { GameData } from './gamedata.ts';
import { cleanText, parseModLine } from './modtext.ts';
import { CLASSES } from './rules.ts';
import { enrichSkill, newSkill } from './skills.ts';
import { type CoreStat, type ItemCategory, type SkillSetup, type SlotId, type TargetBuild, type TargetItem } from './types.ts';

export interface GuideDraft {
  build: TargetBuild;
  /** Was erkannt wurde – als Anzahlen, damit die Oberfläche nichts beschönigt. */
  recognized: { items: number; mods: number; skills: number; supports: number; stats: number };
  /** Zeilen ohne Zuordnung, in der Reihenfolge des Textes. */
  unrecognized: string[];
}

const SLOT_WORDS: [RegExp, SlotId | 'ring' | 'charm'][] = [
  [/^(helmet|helm|head)$/i, 'helmet'],
  [/^(body armou?r|body|chest(piece)?|armou?r)$/i, 'body'],
  [/^(gloves?|hands)$/i, 'gloves'],
  [/^(boots?|feet)$/i, 'boots'],
  [/^belt$/i, 'belt'],
  [/^(amulet|neck(lace)?)$/i, 'amulet'],
  [/^(left ring|ring 1|ring one)$/i, 'ring1'],
  [/^(right ring|ring 2|ring two)$/i, 'ring2'],
  [/^rings?$/i, 'ring'],
  [/^(weapon|main ?hand|weapon 1|weapon set 1|main ?hand weapon|two[- ]hand(ed)? weapon)$/i, 'weapon1'],
  [/^(off[- ]?hand|shield|focus|quiver|buckler|off[- ]?hand 1)$/i, 'offhand1'],
  [/^(weapon 2|weapon set 2|weapon swap|swap weapon|second weapon)$/i, 'weapon2'],
  [/^(off[- ]?hand 2|swap off[- ]?hand)$/i, 'offhand2'],
  [/^life flask$/i, 'lifeFlask'],
  [/^mana flask$/i, 'manaFlask'],
  [/^charms?( \d)?$/i, 'charm'],
];

const CATEGORY_SLOT: Partial<Record<ItemCategory, SlotId | 'ring' | 'charm'>> = {
  helmet: 'helmet', body: 'body', gloves: 'gloves', boots: 'boots', belt: 'belt', amulet: 'amulet', ring: 'ring',
  weapon: 'weapon1', shield: 'offhand1', focus: 'offhand1', quiver: 'offhand1', buckler: 'offhand1',
  lifeFlask: 'lifeFlask', manaFlask: 'manaFlask', charm: 'charm',
};

const STAT_WORDS: [RegExp, CoreStat][] = [
  [/^(maximum )?life$/i, 'life'], [/^(maximum )?mana$/i, 'mana'], [/^(maximum )?energy shield$/i, 'energyShield'], [/^es$/i, 'energyShield'],
  [/^armou?r$/i, 'armour'], [/^evasion( rating)?$/i, 'evasion'], [/^spirit$/i, 'spirit'],
  [/^(strength|str)$/i, 'str'], [/^(dexterity|dex)$/i, 'dex'], [/^(intelligence|int)$/i, 'int'],
  [/^fire res(istance)?$/i, 'fireRes'], [/^cold res(istance)?$/i, 'coldRes'], [/^lightning res(istance)?$/i, 'lightningRes'], [/^chaos res(istance)?$/i, 'chaosRes'],
];

const strip = (line: string) => cleanText(line).replace(/^[\s•·▪◦*>\-–—]+/, '').replace(/^\d+[.)]\s+/, '').replace(/\s+/g, ' ').trim();
const number = (raw: string): number | null => {
  const m = /^([\d.,]+)\s*(k)?\s*%?$/i.exec(raw.trim());
  if (!m) return null;
  const digits = m[2] ? m[1]!.replace(',', '.') : m[1]!.replace(/[.,](?=\d{3}\b)/g, '').replace(',', '.');
  const n = Number(digits) * (m[2] ? 1000 : 1);
  return Number.isFinite(n) ? n : null;
};

/** Baut aus eingefügtem Guide-Text einen Entwurf. Gespeichert wird hier nichts. */
export function draftBuildFromGuideText(text: string, gd: GameData, opts: { name?: string; sourceRef?: string } = {}): GuideDraft {
  const items = new Map<SlotId, TargetItem>();
  const skills: SkillSetup[] = [];
  const targetStats: Partial<Record<CoreStat, number>> = {};
  const unrecognized: string[] = [];
  const recognized = { items: 0, mods: 0, skills: 0, supports: 0, stats: 0 };
  let className: string | undefined;
  let ascendancy: string | undefined;
  let slot: SlotId | undefined;
  let skill: SkillSetup | undefined;
  let charms = 0;

  const resolve = (s: SlotId | 'ring' | 'charm'): SlotId => {
    if (s === 'ring') return items.has('ring1') && !items.has('ring2') ? 'ring2' : items.has('ring1') && items.has('ring2') ? 'ring2' : 'ring1';
    if (s === 'charm') return `charm${Math.min(3, ++charms)}` as SlotId;
    return s;
  };
  const slotOf = (word: string) => SLOT_WORDS.find(([re]) => re.test(word))?.[1];
  const open = (s: SlotId): TargetItem => {
    let it = items.get(s);
    if (!it) { it = { slot: s, mods: [] }; items.set(s, it); }
    slot = s;
    skill = undefined;
    return it;
  };
  /** Trägt einen Unique-Namen oder Basistyp ein; der Slot ergibt sich aus dem Basistyp, wenn keiner offen ist. */
  const nameItem = (line: string, into?: SlotId): boolean => {
    const raw = line.replace(/\s*\([^)]*\)\s*$/, '').trim();
    const unique = gd.findUnique(raw);
    const base = gd.findBase(unique?.base ?? raw);
    if (!unique && (!base || base.name.toLowerCase() !== raw.toLowerCase())) return false;
    const bySlot = CATEGORY_SLOT[(unique?.type as ItemCategory | undefined) ?? gd.categoryOfBase(base) ?? 'other'];
    const target = into ?? (bySlot ? resolve(bySlot) : slot);
    if (!target) return false;
    const it = open(target);
    if (unique) { it.name = unique.name; it.baseType = unique.base; it.rarity = 'unique'; if (unique.req) it.requiredLevel = unique.req; }
    else if (base) it.baseType = base.name;
    recognized.items++;
    return true;
  };
  const addGem = (raw: string): boolean => {
    const m = /^(.*?)(?:\s*\(?\s*(?:lvl|level|lv\.?)\s*(\d{1,2})\s*\)?)?$/i.exec(raw);
    const gem = gd.findGem(m?.[1] ?? raw);
    if (!gem) return false;
    if (gem.support) {
      if (!skill) return false;
      if (!skill.supports.some((g) => g.name === gem.name)) { skill.supports.push({ name: gem.name }); recognized.supports++; }
      return true;
    }
    skill = newSkill(gem.name, { level: m?.[2] ? Math.min(40, Number(m[2])) : 20, supportSlots: 5 });
    skills.push(skill);
    slot = undefined;
    recognized.skills++;
    return true;
  };
  const looksLikeMod = (s: string) => /[a-z]{3}/i.test(s) && s.length <= 120 && (/\d/.test(s) || gd.searchTradeStats(s, 1).some((t) => t.text.replace(/[#+%]/g, '').replace(/\s+/g, ' ').trim().toLowerCase() === s.toLowerCase()));

  let seen = 0;
  for (const rawLine of text.split(/\r?\n/)) {
    const line = strip(rawLine);
    if (!line) continue;

    // Klasse und Ascendancy stehen im Kopf des Guides – weiter unten wären die Wörter zu oft Teil anderer Sätze.
    const inHead = ++seen <= 12;
    if (inHead && !ascendancy) {
      for (const [cls, list] of Object.entries(CLASSES)) {
        const hit = list.find((a) => new RegExp(`\\b${a}\\b`, 'i').test(line));
        if (hit) { ascendancy = hit; className = cls; }
      }
    }
    if (inHead && !className) className = Object.keys(CLASSES).find((c) => new RegExp(`\\b${c}\\b`, 'i').test(line));
    // Eine reine Angabe wie „Class: Duelist“ ist damit vollständig gelesen.
    if (inHead && /^(class|klasse|ascendancy)\s*:/i.test(line) && (className || ascendancy)) continue;

    // „Helmet“ oder „Helmet: Name“
    const head = /^([^:]{2,32}):\s*(.*)$/.exec(line);
    const word = slotOf(head ? head[1]!.trim() : line);
    if (word) {
      const s = resolve(word);
      open(s);
      const rest = head?.[2]?.trim();
      if (rest && !nameItem(rest, s) && looksLikeMod(rest)) { items.get(s)!.mods.push({ text: rest, template: parseModLine(rest).template }); recognized.mods++; }
      continue;
    }
    // „Maximum Life: 3,200“
    if (head) {
      const stat = STAT_WORDS.find(([re]) => re.test(head[1]!.trim()))?.[1];
      const value = stat ? number(head[2]!) : null;
      if (stat && value != null) { targetStats[stat] = value; recognized.stats++; continue; }
    }
    if (nameItem(line)) continue;
    if (addGem(line)) continue;
    // „Arc – Lightning Infusion – Controlled Destruction“ oder „Arc: Lightning Infusion, …“
    const parts = line.split(/\s*(?:,|\||·|→|->|>|\+|\s[–—-]\s|:)\s*/).map((p) => p.trim()).filter(Boolean);
    if (parts.length > 1 && parts.filter((p) => gd.findGem(p.replace(/\s*\(?\s*(?:lvl|level|lv\.?)\s*\d{1,2}\s*\)?$/i, ''))).length >= Math.ceil(parts.length / 2)) {
      let any = false;
      for (const p of parts) any = addGem(p) || any;
      if (any) continue;
    }
    if (slot && looksLikeMod(line)) { items.get(slot)!.mods.push({ text: line, template: parseModLine(line).template }); recognized.mods++; continue; }
    if (unrecognized.length < 200) unrecognized.push(line);
  }

  const build: TargetBuild = {
    name: opts.name?.trim() || `${ascendancy ?? className ?? 'Build'} – Ziel aus Guide`,
    sourceType: 'guide',
    sourceRef: opts.sourceRef?.trim() || undefined,
    className, ascendancy,
    targetStats,
    items: [...items.values()].filter((i) => i.name || i.baseType || i.mods.length),
    skills: skills.map((s) => enrichSkill(s, gd)),
    notes: 'Entwurf aus eingefügtem Guide-Text. Namen und Modifikatoren wurden gegen die Spieldaten abgeglichen; Zahlenwerte stammen aus dem Text und sind nicht geprüft.',
  };
  return { build, recognized, unrecognized };
}
