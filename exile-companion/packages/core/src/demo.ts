// Demo-Modus: ein frei erfundener Beispielcharakter samt Ziel-Build, damit sich die Anwendung ohne Import testen lässt.
// Die Items sind als Text im Format der Spiel-Zwischenablage hinterlegt und laufen durch denselben Parser wie echte Importe.
// Nichts davon stammt von einem echten Account; in der Oberfläche ist der Demo-Modus dauerhaft gekennzeichnet.
import type { GameData } from './gamedata.ts';
import { parseItemText } from './itemParser.ts';
import { parseModLine } from './modtext.ts';
import { enrichSkill, newSkill } from './skills.ts';
import { emptyMultipliers, emptyStats } from './stats.ts';
import type { CharacterState, CoreStat, GameRules, Item, SlotId, TargetBuild, TargetItem } from './types.ts';

export const DEMO_NAME = 'Velara (Demo)';
const SRC = 'Demo-Daten';

const item = (cls: string, name: string, base: string, body: string) => `Item Class: ${cls}\nRarity: Rare\n${name}\n${base}\n--------\n${body.trim()}`;

export const DEMO_ITEM_TEXTS: { slot: SlotId; text: string; price?: [number, string] }[] = [
  { slot: 'weapon1', price: [1, 'divine'], text: item('Wands', 'Storm Spire', 'Dueling Wand', `
Requirements:
Level: 61
Int: 108
--------
Item Level: 70
--------
Grants Skill: Level 14 Spellslinger (implicit)
--------
44% more Spell Damage
+2 to Level of all Lightning Spell Skills
+68 to maximum Mana
18% increased Cast Speed
22% increased Mana Regeneration Rate`) },
  { slot: 'offhand1', price: [20, 'exalted'], text: item('Foci', 'Dusk Emblem', 'Druidic Focus', `
Energy Shield: 138 (augmented)
--------
Requirements:
Level: 65
Int: 91
--------
Item Level: 68
--------
+33 to maximum Energy Shield
45% increased Energy Shield
+72 to maximum Mana
+31% to Cold Resistance`) },
  { slot: 'helmet', price: [35, 'exalted'], text: item('Helmets', 'Rune Crest', 'Skycrown Tiara', `
Energy Shield: 195 (augmented)
--------
Requirements:
Level: 65
Int: 91
--------
Item Level: 71
--------
+38 to maximum Energy Shield
52% increased Energy Shield
+88 to maximum Life
+36% to Fire Resistance
+24 to Intelligence`) },
  { slot: 'body', price: [2, 'divine'], text: item('Body Armours', 'Gale Shroud', 'Vile Robe', `
Energy Shield: 438 (augmented)
--------
Requirements:
Level: 65
Int: 121
--------
Sockets: S S
--------
Item Level: 72
--------
+90 to maximum Energy Shield
68% increased Energy Shield
+102 to maximum Life
+38% to Fire Resistance
+24% to Cold Resistance`) },
  { slot: 'gloves', price: [5, 'exalted'], text: item('Gloves', 'Hollow Grasp', 'Grim Gloves', `
Energy Shield: 66 (augmented)
--------
Requirements:
Level: 65
Int: 80
--------
Item Level: 66
--------
+21 to maximum Energy Shield
+45 to maximum Life
+18% to Lightning Resistance
+12 to Intelligence`) },
  { slot: 'boots', price: [40, 'exalted'], text: item('Boots', 'Dread Stride', 'Bound Sandals', `
Energy Shield: 98 (augmented)
--------
Requirements:
Level: 65
Int: 86
--------
Item Level: 70
--------
20% increased Movement Speed
+30 to maximum Energy Shield
+63 to maximum Life
+33% to Fire Resistance
+21% to Cold Resistance`) },
  { slot: 'belt', price: [10, 'exalted'], text: item('Belts', 'Grim Cord', 'Double Belt', `
Charm Slots: 2
--------
Requirements:
Level: 44
--------
Item Level: 69
--------
Has 2 Charm Slots (implicit)
24% increased Charm Charges gained (implicit)
--------
+95 to maximum Life
+61 to maximum Mana
+19% to Fire Resistance`) },
  { slot: 'amulet', price: [1, 'divine'], text: item('Amulets', 'Sol Beads', 'Solar Amulet', `
Requirements:
Level: 30
--------
Item Level: 70
--------
+15 to Spirit (implicit)
--------
18% increased maximum Energy Shield
+74 to maximum Mana
+27% to Cold Resistance
+33% to Lightning Resistance
+19 to Intelligence`) },
  { slot: 'ring1', price: [15, 'exalted'], text: item('Rings', 'Storm Loop', 'Topaz Ring', `
Requirements:
Level: 16
--------
Item Level: 67
--------
+28% to Lightning Resistance (implicit)
--------
+41 to maximum Life
+58 to maximum Mana
+25% to Fire Resistance
+12% to Chaos Resistance`) },
  { slot: 'ring2', price: [12, 'exalted'], text: item('Rings', 'Rime Coil', 'Sapphire Ring', `
Requirements:
Level: 12
--------
Item Level: 64
--------
+25% to Cold Resistance (implicit)
--------
+52 to maximum Life
+32% to Lightning Resistance
+14 to Intelligence`) },
  { slot: 'lifeFlask', text: `Item Class: Life Flasks\nRarity: Magic\nSeething Ultimate Life Flask\n--------\nRequirements:\nLevel: 60\n--------\nItem Level: 66\n--------\n32% of Recovery applied Instantly` },
  { slot: 'manaFlask', text: `Item Class: Mana Flasks\nRarity: Normal\nUltimate Mana Flask\n--------\nRequirements:\nLevel: 60\n--------\nItem Level: 65` },
  { slot: 'charm1', text: `Item Class: Charms\nRarity: Magic\nThawing Charm of the Novice\n--------\nRequirements:\nLevel: 12\n--------\nItem Level: 60\n--------\nUsed when you become Frozen (implicit)\n--------\n17% increased Charges gained` },
  { slot: 'jewel1', text: `Item Class: Jewels\nRarity: Rare\nStorm Shard\nSapphire\n--------\nItem Level: 68\n--------\n12% increased Spell Damage\n14% increased maximum Energy Shield\n4% increased Cast Speed` },
];

const DEMO_STATS: Partial<Record<CoreStat, number>> = {
  life: 1184, mana: 1462, energyShield: 2148, armour: 0, evasion: 286, spirit: 115,
  str: 38, dex: 62, int: 173, fireRes: 91, coldRes: 68, lightningRes: 51, chaosRes: 12,
};

/**
 * Erfundener Passive Tree für die Demo (Sorceress/Stormweaver, Baumversion 1_0): jeweils die dem Start nächstgelegenen
 * größeren Knoten samt Weg – erzeugt aus den Baumdaten, keine Build-Empfehlung. Der Charakter hat einen Punkt abseits des Ziels.
 */
export const DEMO_TREE = {
  version: '1_0',
  current: [4739, 18845, 1755, 41965, 51184, 3242, 59636, 13769, 2254, 4748, 17973, 14666, 9642, 517, 61027, 29502, 36302, 22290, 32404, 5501, 22314, 22821, 3823, 45522, 64046, 51968, 51335, 15618, 57710, 58090, 34367, 48774, 21540, 27658, 13542, 4456, 4776, 14363, 61338, 32427, 62844, 18086, 42127, 41573, 24655, 34058, 36286, 14033, 34553, 41130, 8397, 31644, 8349, 56564, 42077, 40783, 15358, 10320, 41905, 12488, 49189, 55807],
  early: [4739, 18845, 1755, 41965, 51184, 3242, 59636, 13769, 2254, 4748, 17973, 14666, 9642, 517, 61027, 29502, 36302, 22290, 32404, 5501, 22314, 22821, 3823, 45522, 64046, 51968, 51335, 15618, 57710, 58090, 34367, 48774, 21540, 27658, 13542, 4456, 4776, 14363, 61338, 32427, 62844, 18086, 42127, 41573, 24655, 34058, 36286, 14033, 34553, 41130, 8397, 31644, 8349, 56564, 42077, 40783, 15358, 10320, 41905, 14548, 59541, 3443, 55180, 28544, 8483, 34520, 23738, 24035, 60741, 33922, 12488, 49189, 13673, 61985],
  endgame: [4739, 18845, 1755, 41965, 51184, 3242, 59636, 13769, 2254, 4748, 17973, 14666, 9642, 517, 61027, 29502, 36302, 22290, 32404, 5501, 22314, 22821, 3823, 45522, 64046, 51968, 51335, 15618, 57710, 58090, 34367, 48774, 21540, 27658, 13542, 4456, 4776, 14363, 61338, 32427, 62844, 18086, 42127, 41573, 24655, 34058, 36286, 14033, 34553, 41130, 8397, 31644, 8349, 56564, 42077, 40783, 15358, 10320, 41905, 14548, 59541, 3443, 55180, 28544, 8483, 34520, 23738, 24035, 60741, 33922, 45530, 17394, 49088, 63009, 37593, 46124, 63739, 11672, 48030, 62436, 3215, 41372, 6715, 116, 58115, 52241, 94, 65393, 2732, 16790, 17711, 46989, 33180, 60269, 47155, 35896, 17672, 11230, 47754, 23455, 49740, 55847, 55668, 29240, 57513, 10881, 33112, 11838, 31977, 4828, 19044, 12488, 49189, 13673, 61985, 29398, 18849, 44484, 42522],
};

export function buildDemoCharacter(gd: GameData, rules: GameRules): CharacterState {
  const items: Item[] = DEMO_ITEM_TEXTS.map((d) => {
    const it = parseItemText(d.text, gd, 'demo');
    it.slot = d.slot;
    if (d.price) it.purchasePrice = { amount: d.price[0], currency: d.price[1] };
    return it;
  });
  const stats = emptyStats();
  for (const [k, v] of Object.entries(DEMO_STATS)) stats[k as CoreStat] = { value: v!, provenance: 'exact', source: SRC };
  const sk = (name: string, level: number, supports: string[], extra: Parameters<typeof newSkill>[1] = {}) =>
    enrichSkill(newSkill(name, { level, supportSlots: 3, supports: supports.map((s) => ({ name: s })), ...extra }), gd);
  return {
    name: DEMO_NAME, className: 'Sorceress', ascendancy: 'Stormweaver', level: 72, league: rules.league,
    stats,
    customStats: [
      { key: 'castSpeedTotal', label: 'Cast Speed (Arc)', value: 2.41, unit: '/s', category: 'offense', provenance: 'exact', source: SRC },
      { key: 'critChanceTotal', label: 'Critical Hit Chance (Arc)', value: 21.5, unit: '%', category: 'offense', provenance: 'exact', source: SRC },
      { key: 'esRecharge', label: 'Energy Shield Recharge', value: 716, unit: '/s', category: 'defense', provenance: 'exact', source: SRC },
    ],
    multipliers: { ...emptyMultipliers(), energyShieldInc: 118, lifeInc: 0, manaInc: 42, spiritInc: 0 },
    items,
    skills: [
      sk('Arc', 17, ['Controlled Destruction', 'Lightning Mastery'], { isMain: true, supportSlots: 4 }),
      sk('Spark', 16, ['Considered Casting', 'Unleash']),
      sk('Orb of Storms', 15, ['Shock Siphon']),
      sk('Archmage', 17, []),
      sk('Mana Remnants', 15, []),
      sk('Blink', 14, [], { enabled: false, note: 'Derzeit deaktiviert – Spirit reicht nicht.' }),
    ],
    tree: { treeVersion: DEMO_TREE.version, nodes: DEMO_TREE.current, notes: 'Erfundene Punkteverteilung für die Demo.' },
  };
}

const want = (slot: SlotId, baseType: string, requiredLevel: number, lines: string[], note?: string): TargetItem => ({
  slot, baseType, rarity: 'rare', requiredLevel, note,
  mods: lines.map((text) => {
    const p = parseModLine(text);
    return { template: p.template, text, min: p.values.length === 1 ? p.values[0] : undefined };
  }),
});

export function buildDemoTarget(gd: GameData, rules: GameRules): TargetBuild {
  const sk = (name: string, level: number, supports: string[], extra: Parameters<typeof newSkill>[1] = {}) =>
    enrichSkill(newSkill(name, { level, supportSlots: 5, supports: supports.map((s) => ({ name: s })), ...extra }), gd);
  return {
    name: 'Arc Stormweaver – Endgame (Demo-Ziel)', sourceType: 'manual', sourceRef: 'Demo-Daten', className: 'Sorceress', ascendancy: 'Stormweaver', targetLevel: 90,
    targetStats: { life: 1500, mana: 2400, energyShield: 4200, spirit: 160, int: 230, fireRes: 75, coldRes: 75, lightningRes: 75, chaosRes: 30 },
    items: [
      want('weapon1', 'Dueling Wand', 61, ['52% more Spell Damage', '+4 to Level of all Lightning Spell Skills', '+120 to maximum Mana', '25% increased Cast Speed']),
      want('offhand1', 'Druidic Focus', 65, ['+70 to maximum Energy Shield', '80% increased Energy Shield', '+120 to maximum Mana', '+35% to Lightning Resistance']),
      want('helmet', 'Skycrown Tiara', 65, ['+70 to maximum Energy Shield', '80% increased Energy Shield', '+100 to maximum Life', '+35% to Lightning Resistance', '+25 to Intelligence']),
      want('body', 'Vile Robe', 65, ['+110 to maximum Energy Shield', '90% increased Energy Shield', '+50 to Spirit', '+120 to maximum Life', '+35% to Cold Resistance']),
      want('gloves', 'Grim Gloves', 65, ['+50 to maximum Energy Shield', '70% increased Energy Shield', '+90 to maximum Life', '+35% to Lightning Resistance', '+25 to Intelligence']),
      want('boots', 'Bound Sandals', 65, ['30% increased Movement Speed', '+50 to maximum Energy Shield', '+90 to maximum Life', '+35% to Fire Resistance', '+35% to Cold Resistance']),
      want('belt', 'Fine Belt', 62, ['+120 to maximum Life', '+100 to maximum Mana', '+35% to Fire Resistance', '+20% to Chaos Resistance']),
      want('amulet', 'Solar Amulet', 30, ['+45 to Spirit', '35% increased maximum Energy Shield', '+110 to maximum Mana', '+30 to Intelligence']),
      want('ring1', 'Topaz Ring', 16, ['+80 to maximum Life', '+100 to maximum Mana', '+35% to Fire Resistance', '+20% to Chaos Resistance']),
      want('ring2', 'Sapphire Ring', 12, ['+80 to maximum Life', '+100 to maximum Mana', '+35% to Lightning Resistance', '+25 to Intelligence']),
    ],
    skills: [
      sk('Arc', 20, ['Controlled Destruction', 'Lightning Mastery', 'Elemental Focus', 'Supercritical', 'Rising Tempest'], { isMain: true }),
      sk('Spark', 20, ['Considered Casting', 'Unleash', 'Energy Retention']),
      sk('Orb of Storms', 20, ['Shock Siphon', 'Lightning Exposure']),
      sk('Archmage', 20, []),
      sk('Mana Remnants', 20, []),
    ],
    tree: { treeVersion: DEMO_TREE.version, nodes: DEMO_TREE.endgame, stages: [{ title: 'Bis Level 72', nodes: DEMO_TREE.early }, { title: 'Endgame', nodes: DEMO_TREE.endgame }] },
    notes: 'Frei erfundenes Demo-Ziel. Es zeigt, wie Soll/Ist-Vergleiche arbeiten – es ist keine Build-Empfehlung.',
  };
}

/** Beispiel-Kandidaten für Item-Vergleich und Kaufsimulation (frei erfunden, keine Marktangebote). */
export const DEMO_CANDIDATE_TEXTS: { text: string; price: [number, string]; note: string }[] = [
  { price: [3, 'divine'], note: 'Demo-Kandidat A', text: item('Gloves', 'Tempest Clutch', 'Grim Gloves', `
Energy Shield: 118 (augmented)
--------
Requirements:
Level: 65
Int: 80
--------
Item Level: 75
--------
+41 to maximum Energy Shield
38% increased Energy Shield
+82 to maximum Life
+37% to Lightning Resistance
+21 to Intelligence`) },
  { price: [45, 'exalted'], note: 'Demo-Kandidat B', text: item('Gloves', 'Ghoul Palm', 'Grim Gloves', `
Energy Shield: 84 (augmented)
--------
Requirements:
Level: 65
Int: 80
--------
Item Level: 70
--------
+39 to maximum Energy Shield
+58 to maximum Life
+29% to Lightning Resistance
+17% to Chaos Resistance`) },
];

export const DEMO_BUDGET = [
  { currency: 'divine', amount: 6 },
  { currency: 'exalted', amount: 140 },
  { currency: 'chaos', amount: 35 },
];
