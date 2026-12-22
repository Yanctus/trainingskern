// Import von Path-of-Building-Exporten (PoE2): Base64URL(zlib(XML)) → Charakter/Ziel-Build.
import { XMLParser } from 'fast-xml-parser';
import { inflateSync, unzlibSync, strFromU8 } from 'fflate';
import type { GameData } from './gamedata.ts';
import { parsePobItemText } from './itemParser.ts';
import { CLASSES } from './rules.ts';
import { enrichSkill, newSkill } from './skills.ts';
import { emptyMultipliers, emptyStats } from './stats.ts';
import type { CharacterState, CustomStat, Item, PassiveTree, SkillSetup, SlotId, TargetBuild, TargetItem } from './types.ts';

export function looksLikePobCode(text: string): boolean {
  const t = text.trim();
  return t.length > 200 && /^[A-Za-z0-9_\-+/=\s]+$/.test(t) && /^e[AFJN]/.test(t);
}

export function decodePobCode(code: string): string {
  const b64 = code.trim().replace(/\s+/g, '').replace(/-/g, '+').replace(/_/g, '/');
  let bin: string;
  try {
    bin = atob(b64);
  } catch {
    throw new Error('Der Text ist kein gültiger Path-of-Building-Code (Base64 nicht lesbar).');
  }
  const bytes = Uint8Array.from(bin, (c) => c.charCodeAt(0));
  try {
    return strFromU8(unzlibSync(bytes));
  } catch {
    try {
      return strFromU8(inflateSync(bytes));
    } catch {
      throw new Error('Der Path-of-Building-Code konnte nicht entpackt werden.');
    }
  }
}

const POB_SLOT: Record<string, SlotId> = {
  'Weapon 1': 'weapon1', 'Weapon 2': 'offhand1', 'Weapon 1 Swap': 'weapon2', 'Weapon 2 Swap': 'offhand2',
  Helmet: 'helmet', 'Body Armour': 'body', Gloves: 'gloves', Boots: 'boots', Amulet: 'amulet',
  'Ring 1': 'ring1', 'Ring 2': 'ring2', Belt: 'belt', 'Flask 1': 'lifeFlask', 'Flask 2': 'manaFlask',
};

const arr = <T>(x: T | T[] | undefined): T[] => (x === undefined ? [] : Array.isArray(x) ? x : [x]);

const OFFENSE_STATS: [string, string, string?][] = [
  ['FullDPS', 'Full DPS'], ['CombinedDPS', 'Combined DPS'], ['TotalDPS', 'Hit DPS'], ['TotalDotDPS', 'DoT DPS'],
  ['CritChance', 'Critical Hit Chance', '%'], ['CritMultiplier', 'Critical Damage Multiplier', '×'], ['Speed', 'Attacks/Casts per second'],
  ['HitChance', 'Hit Chance', '%'], ['ManaCost', 'Mana Cost'],
];
const DEFENSE_STATS: [string, string, string?][] = [
  ['TotalEHP', 'Effective Hit Pool'], ['PhysicalMaximumHitTaken', 'Max Hit (Physical)'], ['FireMaximumHitTaken', 'Max Hit (Fire)'],
  ['ColdMaximumHitTaken', 'Max Hit (Cold)'], ['LightningMaximumHitTaken', 'Max Hit (Lightning)'], ['ChaosMaximumHitTaken', 'Max Hit (Chaos)'],
  ['EffectiveBlockChance', 'Block Chance', '%'], ['EvadeChance', 'Evade Chance', '%'], ['PhysicalDamageReduction', 'Physical Damage Reduction', '%'],
  ['EffectiveMovementSpeedMod', 'Movement Speed Multiplier', '×'], ['LifeRegenRecovery', 'Life Regeneration/s'], ['EnergyShieldRecharge', 'ES Recharge/s'],
];

export interface PobImport {
  character: CharacterState;
  warnings: string[];
  /** Alle PlayerStat-Werte aus dem Export (unverändert). */
  rawStats: Record<string, number>;
  buildName?: string;
}

export function importPob(codeOrXml: string, gd: GameData): PobImport {
  const xml = codeOrXml.trim().startsWith('<') ? codeOrXml : decodePobCode(codeOrXml);
  const parser = new XMLParser({ ignoreAttributes: false, attributeNamePrefix: '', textNodeName: '#text', trimValues: false, parseAttributeValue: false, parseTagValue: false });
  const doc = parser.parse(xml);
  const root = doc.PathOfBuilding2 ?? doc.PathOfBuilding;
  if (!root) throw new Error('Kein Path-of-Building-Export: Wurzelelement „PathOfBuilding2“ fehlt.');
  const warnings: string[] = [];
  if (!doc.PathOfBuilding2) warnings.push('Der Export stammt aus Path of Building für PoE1 – Daten können unvollständig zugeordnet sein.');

  const build = root.Build ?? {};
  const rawStats: Record<string, number> = {};
  for (const ps of arr<any>(build.PlayerStat)) {
    const v = Number(ps.value);
    if (ps.stat && Number.isFinite(v)) rawStats[ps.stat] = v;
  }
  const stats = emptyStats();
  const src = 'Path of Building';
  const setStat = (key: keyof typeof stats, v: number | undefined) => {
    if (v !== undefined && Number.isFinite(v)) stats[key] = { value: Math.round(v), provenance: 'exact', source: src };
  };
  setStat('life', rawStats.Life);
  setStat('mana', rawStats.Mana);
  setStat('energyShield', rawStats.EnergyShield);
  setStat('armour', rawStats.Armour);
  setStat('evasion', rawStats.Evasion);
  setStat('spirit', rawStats.Spirit);
  setStat('str', rawStats.Str);
  setStat('dex', rawStats.Dex);
  setStat('int', rawStats.Int);
  for (const [k, s] of [['fireRes', 'Fire'], ['coldRes', 'Cold'], ['lightningRes', 'Lightning'], ['chaosRes', 'Chaos']] as const) {
    const capped = rawStats[`${s}Resist`];
    if (capped !== undefined) setStat(k, capped + (rawStats[`${s}ResistOverCap`] ?? 0));
  }
  const customStats: CustomStat[] = [];
  for (const [list, category] of [[OFFENSE_STATS, 'offense'], [DEFENSE_STATS, 'defense']] as const) {
    for (const [key, label, unit] of list) {
      const v = rawStats[key];
      if (v !== undefined && v !== 0) customStats.push({ key, label, value: Math.round(v * 100) / 100, unit, category, provenance: 'exact', source: src });
    }
  }

  // Items
  const itemsNode = root.Items ?? {};
  const itemTexts = new Map<string, string>();
  for (const it of arr<any>(itemsNode.Item)) {
    const text = typeof it === 'string' ? it : it['#text'];
    if (it.id !== undefined && typeof text === 'string') itemTexts.set(String(it.id), text);
  }
  const sets = arr<any>(itemsNode.ItemSet);
  const activeSet = sets.find((s) => String(s.id) === String(itemsNode.activeItemSet ?? '1')) ?? sets[0];
  const slotNodes = arr<any>(activeSet?.Slot ?? itemsNode.Slot);
  const items: Item[] = [];
  let jewelIdx = 0;
  for (const sn of slotNodes) {
    const itemId = String(sn.itemId ?? '0');
    if (itemId === '0' || !itemTexts.has(itemId)) continue;
    const name = String(sn.name ?? '');
    let slot: SlotId | undefined = POB_SLOT[name];
    const charm = /^Charm (\d+)$/.exec(name);
    if (charm) slot = `charm${charm[1]}` as SlotId;
    if (!slot && /Jewel/i.test(name)) slot = `jewel${++jewelIdx}` as SlotId;
    if (!slot) continue;
    try {
      const item = parsePobItemText(itemTexts.get(itemId)!, gd, 'pob');
      item.slot = slot;
      if (slot.startsWith('jewel')) item.category = 'jewel';
      items.push(item);
    } catch (e) {
      warnings.push(`Item in Slot „${name}“ konnte nicht gelesen werden: ${(e as Error).message}`);
    }
  }

  // Skills
  const skillsNode = root.Skills ?? {};
  const skillSets = arr<any>(skillsNode.SkillSet);
  const activeSkillSet = skillSets.find((s) => String(s.id) === String(skillsNode.activeSkillSet ?? '1')) ?? skillSets[0];
  const groups = arr<any>(activeSkillSet?.Skill ?? skillsNode.Skill);
  const skills: SkillSetup[] = [];
  const mainGroup = Number(build.mainSocketGroup ?? 1);
  groups.forEach((g, gi) => {
    if (g.removed === 'true') return;
    const gems = arr<any>(g.Gem);
    if (!gems.length) return;
    const isSupport = (gem: any) => /Support/i.test(String(gem.gemId ?? '')) || /Support/i.test(String(gem.skillId ?? '')) || !!gd.findGem(String(gem.nameSpec ?? ''))?.support && !/SkillGem(?!.*Support)/.test(String(gem.gemId ?? ''));
    const actives = gems.filter((gem) => !isSupport(gem));
    const supports = gems.filter(isSupport);
    if (!actives.length) return;
    const set1 = g.set1 !== 'false';
    const set2 = g.set2 !== 'false';
    actives.forEach((gem, ai) => {
      const skill = newSkill(String(gem.nameSpec ?? 'Unbekannter Skill'), {
        level: Number(gem.level ?? 1) || 1,
        quality: Number(gem.quality ?? 0) || 0,
        enabled: g.enabled !== 'false' && gem.enabled !== 'false',
        weaponSet: set1 && set2 ? 'both' : set1 ? 1 : 2,
        supports: ai === 0 ? supports.map((s) => ({ name: String(s.nameSpec ?? '').replace(/ Support$/, ''), level: Number(s.level ?? 1) || 1 })) : [],
        supportSlots: ai === 0 ? Math.max(supports.length, 2) : 0,
        isMain: gi + 1 === mainGroup && ai === 0,
      });
      skills.push(enrichSkill(skill, gd));
    });
  });

  // Passivbaum
  const treeNode = root.Tree ?? {};
  const specs = arr<any>(treeNode.Spec);
  const spec = specs[Number(treeNode.activeSpec ?? 1) - 1] ?? specs[0];
  let tree: PassiveTree | undefined;
  if (spec) {
    const nodesOf = (sp: any) => String(sp.nodes ?? '').split(',').map((n) => Number(n)).filter((n) => Number.isFinite(n) && n > 0);
    const nodes = nodesOf(spec);
    // Mehrere Bäume im Build (z. B. Stufen eines Guides) bleiben als Abschnitte erhalten.
    const stages = specs.length > 1 ? specs.map((sp, i) => ({ title: String(sp.title ?? '').trim() || `Baum ${i + 1}`, nodes: nodesOf(sp) })).filter((st) => st.nodes.length) : undefined;
    tree = {
      treeVersion: spec.treeVersion ? String(spec.treeVersion) : undefined,
      classId: spec.classId !== undefined ? String(spec.classId) : undefined,
      ascendancy: build.ascendClassName && build.ascendClassName !== 'None' ? String(build.ascendClassName) : undefined,
      nodes,
      stages: stages && stages.length > 1 ? stages : undefined,
      url: typeof spec.URL === 'string' ? spec.URL.trim() : spec.URL?.['#text']?.trim(),
    };
  }

  let className = String(build.className ?? '');
  let ascendancy = build.ascendClassName && build.ascendClassName !== 'None' ? String(build.ascendClassName) : '';
  if (!CLASSES[className]) {
    const owner = Object.entries(CLASSES).find(([, asc]) => asc.includes(className));
    if (owner) { ascendancy = ascendancy || className; className = owner[0]; }
  }
  if (!Object.keys(rawStats).length) warnings.push('Der Export enthält keine berechneten Charakterwerte (PlayerStat). Werte bitte manuell ergänzen.');

  return {
    character: {
      name: '', className, ascendancy, level: Number(build.level ?? 1) || 1, league: '',
      stats, customStats, multipliers: emptyMultipliers(), items, skills, tree,
    },
    warnings,
    rawStats,
  };
}

/** Macht aus einem importierten Charakter einen Ziel-Build (Items → gewünschte Mods mit Mindestwerten). */
export function characterToTargetBuild(c: CharacterState, name: string, sourceType: TargetBuild['sourceType'], sourceRef?: string): TargetBuild {
  const targetStats: TargetBuild['targetStats'] = {};
  for (const [k, v] of Object.entries(c.stats)) if (v.value !== null) (targetStats as any)[k] = v.value;
  const items: TargetItem[] = c.items.filter((i) => i.slot).map((i) => ({
    slot: i.slot!,
    name: i.name,
    baseType: i.baseType,
    rarity: i.rarity,
    requiredLevel: i.requirements.level,
    props: i.props,
    mods: i.mods.filter((m) => m.kind === 'explicit' || m.kind === 'implicit').map((m) => ({ template: m.template, text: m.text, min: m.values.length === 1 ? m.values[0] : undefined })),
  }));
  return {
    name, sourceType, sourceRef, className: c.className, ascendancy: c.ascendancy, targetLevel: c.level,
    targetStats, targetCustomStats: c.customStats, items, skills: c.skills, tree: c.tree,
  };
}
