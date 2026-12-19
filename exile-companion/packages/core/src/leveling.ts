// Leveling-Assistent: XP-Multiplikator je Waystone-Tier (Formel aus Path of Building), Tablet-Setup,
// auf den Build zugeschnittene Warnungen. Alle Regelwerte kommen aus den versionsbezogenen GameRules.
import type { GameData } from './gamedata.ts';
import type { ProgressCategory } from './progress.ts';
import { RULE_LABELS } from './rules.ts';
import { resistances } from './stats.ts';
import { emptyFilter, tradeCategory, type TradeFilterSpec, type TradeStatFilter } from './trade.ts';
import type { CharacterState, GameRules, TargetBuild, Verification } from './types.ts';

const triangular = (n: number) => (n * (n + 1)) / 2;

/** XP-Multiplikator für Charakterlevel und Area Level (Formel der Level-Anzeige in Path of Building PoE2). */
export function xpMultiplier(playerLevel: number, areaLevel: number, rules: GameRules): number {
  const free = rules.xp.penaltyFreeAreaLevel;
  const eff = areaLevel <= free ? areaLevel : areaLevel - triangular(areaLevel - free) * rules.xp.penaltyMultiplier;
  const safeZone = 3 + Math.floor(playerLevel / 16);
  const diff = Math.abs(playerLevel - eff) - safeZone;
  let mult = diff <= 0 ? 1 : Math.pow((playerLevel + 5) / (playerLevel + 5 + Math.pow(diff, 2.5)), 1.5);
  if (playerLevel >= 95) {
    const pen = [0.935, 0.885, 0.813, 0.7175, 0.6][playerLevel - 95] ?? 0;
    mult *= (1 / (1 + 0.1 * (playerLevel - 94))) * pen;
  }
  return mult;
}

export const areaLevelOfTier = (tier: number, rules: GameRules) => rules.waystone.areaLevelOffset + tier;

export function tabletSlotsFor(waystoneMods: number, rules: GameRules): number {
  let slots = 0;
  for (const s of rules.tablet.slotsByWaystoneMods) if (waystoneMods >= s.minMods) slots = Math.max(slots, s.slots);
  return slots;
}

export interface SelfAssessment {
  clearSpeed: 'slow' | 'medium' | 'fast';
  survivability: 'low' | 'medium' | 'high';
  irradiatedUnlocked: boolean;
  overseerUnlocked: boolean;
}
export const DEFAULT_ASSESSMENT: SelfAssessment = { clearSpeed: 'medium', survivability: 'medium', irradiatedUnlocked: false, overseerUnlocked: false };

export interface TabletPlan {
  slot: number;
  typeId: string;
  name: string;
  why: string;
  wantedMods: TradeStatFilter[];
  filter: TradeFilterSpec;
}
export interface ModWarning {
  mod: string;
  severity: 'high' | 'medium' | 'low';
  why: string;
}
export interface LevelingPlan {
  currentLevel: number;
  targetLevel: number;
  tierTable: { tier: number; areaLevel: number; multNow: number; multAtTarget: number; recommended: boolean }[];
  recommendedTier: number;
  bestXpTier: number;
  tierReasons: string[];
  waystone: { tier: number; modCount: string; tabletSlots: number; reason: string; filter: TradeFilterSpec };
  tablets: TabletPlan[];
  modifiers: { label: string; recommendation: string; why: string }[];
  atlas: { name: string; why: string; status: Verification }[];
  warnings: ModWarning[];
  notes: string[];
  ruleStatus: { label: string; status: Verification; source: string }[];
}

/** Sucht Trade-Stats zu einem Text und liefert einen Filter (ID nur, wenn in den Trade-Daten vorhanden). */
export function mapStat(gd: GameData, text: string, reason?: string): TradeStatFilter {
  return { id: gd.tradeStatId(text, 'explicit'), text, reason };
}

const TABLET_MODS: Record<string, string[]> = {
  common: ['#% increased Experience gain in Map', '#% increased Pack Size in Map', 'Map has #% increased Magic Monsters', 'Map has #% increased number of Rare Monsters'],
  breach: ['Breaches in Map have #% increased Pack Size', 'Breaches in Map spawn #% increased Magic Monsters'],
  abyss: ['Abyssal Monsters grant #% increased Experience', '# additional Rare Monsters are spawned from Abysses in Map'],
  delirium: ['Delirium Monsters in Map have #% increased Pack Size'],
  overseer: ['Map Bosses grant #% increased Experience'],
};

export function tabletFilter(gd: GameData, league: string, typeId: string, typeName: string, extraTexts: string[] = [], common = TABLET_MODS.common!): { filter: TradeFilterSpec; wanted: TradeStatFilter[] } {
  const filter = emptyFilter(league);
  const cat = tradeCategory('tablet');
  filter.category = cat.option;
  filter.categoryLabel = cat.label;
  const wanted = [...new Set([...(TABLET_MODS[typeId] ?? []), ...extraTexts, ...common])].map((t) => mapStat(gd, t));
  filter.groups = [{ type: 'count', min: 1, label: 'mindestens einer dieser Modifikatoren', filters: wanted }];
  filter.notes.push(`Tablet-Typ „${typeName}“ auf der Handelsseite im Feld „Item Base“ wählen – die Basisbezeichnung wird hier nicht geraten.`);
  filter.notes.push('Für mehr passende Modifikatoren die COUNT-Mindestanzahl erhöhen.');
  return { filter, wanted };
}

/** Kennzeichen des Builds, aus denen die Warnungen abgeleitet werden. */
function traits(state: CharacterState, target: TargetBuild | undefined, rules: GameRules, gd: GameData) {
  const life = state.stats.life?.value ?? 0;
  const es = state.stats.energyShield?.value ?? 0;
  const res = resistances(state, rules);
  const ele = res.filter((r) => r.key !== 'chaosRes');
  const elements = new Set<string>();
  for (const s of state.skills.filter((x) => x.enabled && x.spiritCost === 0)) {
    for (const t of gd.findGem(s.name)?.tags ?? []) if (['fire', 'cold', 'lightning', 'chaos', 'physical'].includes(t)) elements.add(t);
  }
  const poolGoal = (target?.targetStats.life ?? 0) + (target?.targetStats.energyShield ?? 0);
  return {
    esBased: es > life && es > 0,
    pool: life + es,
    poolKnown: state.stats.life?.value != null,
    poolBelowTarget: poolGoal > 0 && life + es < poolGoal * 0.8,
    uncapped: ele.filter((r) => r.missing && r.missing > 0).map((r) => r.label),
    lowOvercap: ele.filter((r) => r.total !== null && r.missing === 0 && (r.overcap ?? 0) < 10).map((r) => r.label),
    chaosRes: state.stats.chaosRes?.value ?? null,
    lowMitigation: (state.stats.armour?.value ?? 0) < 1000 && (state.stats.evasion?.value ?? 0) < 1000,
    elements: [...elements],
  };
}

export function waystoneWarnings(state: CharacterState, target: TargetBuild | undefined, rules: GameRules, gd: GameData, a: SelfAssessment): ModWarning[] {
  const t = traits(state, target, rules, gd);
  const w: ModWarning[] = [];
  w.push({ mod: 'Players have #% less Recovery Rate of Life and Energy Shield', severity: t.esBased ? 'high' : 'medium',
    why: t.esBased ? 'Dein Build ist Energy-Shield-basiert (Energy Shield > Life): Recharge und Regeneration sind dein Hauptpolster.' : 'Verlangsamt Regeneration, Leech-Erholung und Flasks.' });
  w.push({ mod: 'Monster Damage Penetrates #% Elemental Resistances', severity: t.uncapped.length || t.lowOvercap.length ? 'high' : 'medium',
    why: t.uncapped.length ? `Nicht am Cap: ${t.uncapped.join(', ')} – Penetration trifft dich doppelt.` : t.lowOvercap.length ? `Kaum Überschuss bei ${t.lowOvercap.join(', ')}: Penetration senkt die wirksame Resistenz direkt.` : 'Alle Elementar-Resistenzen haben Reserve über dem Cap.' });
  w.push({ mod: '-#% maximum Player Resistances', severity: t.lowMitigation ? 'high' : 'medium',
    why: t.lowMitigation ? 'Wenig Armour/Evasion: Elementarschaden wird bei dir fast nur über Resistenzen gemindert.' : 'Senkt das Cap aller Resistenzen – Überschuss hilft hier nicht.' });
  w.push({ mod: 'Area has patches of Burning Ground / Shocked Ground / Chilled Ground', severity: t.uncapped.length ? 'high' : 'low',
    why: t.uncapped.length ? `Bodeneffekte sind mit offenen Resistenzen (${t.uncapped.join(', ')}) deutlich gefährlicher.` : 'Mit gedeckelten Resistenzen meist beherrschbar; Shocked Ground erhöht den erlittenen Schaden.' });
  w.push({ mod: 'Monsters have #% increased Critical Hit Chance', severity: t.poolBelowTarget || !t.poolKnown ? 'high' : 'medium',
    why: !t.poolKnown ? 'Life/Energy Shield sind nicht hinterlegt – Risiko nicht einschätzbar.' : t.poolBelowTarget ? `Life + Energy Shield (${t.pool}) liegen unter 80 % des Ziel-Builds – kritische Treffer können dich in einem Schlag töten.` : `Life + Energy Shield: ${t.pool}.` });
  if (t.chaosRes !== null) {
    w.push({ mod: 'Monsters deal #% of Damage as Extra Chaos Damage', severity: t.chaosRes <= 0 ? 'high' : t.chaosRes < 40 ? 'medium' : 'low', why: `Chaos Resistance: ${t.chaosRes}%.` });
  }
  if (t.elements.length === 1) {
    w.push({ mod: '+#% Monster Elemental Resistances', severity: 'high', why: `Alle aktiven Schadens-Skills tragen laut Spieldaten nur das Element „${t.elements[0]}“ – Monster-Resistenzen senken deinen gesamten Schaden.` });
  } else {
    w.push({ mod: '+#% Monster Elemental Resistances', severity: 'low', why: 'Deine Skills verteilen sich auf mehrere Schadensarten (oder sind nicht hinterlegt).' });
  }
  w.push({ mod: '#% more Monster Life / Monsters cannot be Stunned', severity: a.clearSpeed === 'slow' ? 'high' : 'low', why: a.clearSpeed === 'slow' ? 'Du hast deine Clear Speed als langsam eingestuft – zähere Monster kosten XP pro Stunde.' : 'Bei guter Clear Speed vor allem ein Zeitfaktor.' });
  w.push({ mod: 'Players are Cursed with Temporal Chains', severity: 'medium', why: 'Verlangsamt Bewegung und Aktionen – gefährlich in Kombination mit Bodeneffekten.' });
  const order = { high: 0, medium: 1, low: 2 } as const;
  return w.sort((x, y) => order[x.severity] - order[y.severity]);
}

export const ATLAS_HINTS: { name: string; why: string; status: Verification; tags: string[] }[] = [
  { name: 'Eons of Contamination', why: 'schaltet Irradiated Tablets frei (+1 Area Level)', status: 'third-party', tags: ['xp', 'general'] },
  { name: 'Eons of Domination', why: 'schaltet Overseer Tablets frei (verstärkter Map-Boss)', status: 'third-party', tags: ['boss'] },
  { name: 'Eons of Escalation', why: 'wird in 1.0-Guides als Kernknoten genannt', status: 'third-party', tags: ['general'] },
  { name: 'Adaptive Biology / Mutating Monsters', why: 'mehr/stärkere Monster – in Guides für Dichte genannt', status: 'third-party', tags: ['xp', 'currency'] },
  { name: 'Environment of the Exceptional', why: 'in Guides für zusätzliche Inhalte genannt', status: 'third-party', tags: ['currency'] },
  { name: 'Fellow Outcasts', why: 'Rogue Exiles mit Chance auf zusätzlichen Waystone', status: 'third-party', tags: ['waystone'] },
  { name: 'Liga-Unterbäume (Breach, Abyss, Delirium, Ritual, Expedition, Temple)', why: 'je Mechanik ein eigener Baum; Punkte über den jeweiligen Pinnacle-Boss (3 je Kill laut Patch Notes 1.0.0)', status: 'confirmed', tags: ['mechanic'] },
];

export function levelingPlan(input: {
  state: CharacterState; target?: TargetBuild; rules: GameRules; gd: GameData; targetLevel: number; assessment: SelfAssessment; endgame?: ProgressCategory; league?: string;
}): LevelingPlan {
  const { state, rules, gd, assessment: a } = input;
  const league = input.league || state.league || rules.league;
  const targetLevel = Math.min(rules.levelCap, Math.max(state.level, input.targetLevel));
  const tiers = Array.from({ length: rules.waystone.maxTier - rules.waystone.minTier + 1 }, (_, i) => rules.waystone.minTier + i);
  const table = tiers.map((tier) => {
    const areaLevel = areaLevelOfTier(tier, rules);
    return { tier, areaLevel, multNow: xpMultiplier(state.level, areaLevel, rules), multAtTarget: xpMultiplier(Math.max(state.level, targetLevel - 1), areaLevel, rules), recommended: false };
  });
  // Höchster regulär erhältlicher Tier ohne XP-Abzug (≥ 98 %) – der oberste Tier entsteht nur durch Korruption
  const regular = table.filter((r) => r.tier < rules.waystone.maxTier);
  const noPenalty = regular.filter((r) => r.multNow >= 0.98);
  const bestXpTier = (noPenalty.length ? noPenalty[noPenalty.length - 1]! : regular.reduce((b, r) => (r.multNow > b.multNow ? r : b), regular[0]!)).tier;
  const failed = input.endgame?.criteria.filter((c) => c.met === false) ?? [];
  const tierReasons: string[] = [`Tier ${bestXpTier} (Area Level ${areaLevelOfTier(bestXpTier, rules)}) ist der höchste reguläre Tier, in dem du auf Level ${state.level} keinen XP-Abzug hast.`];
  let step = 0;
  if (failed.length) { step = 3; tierReasons.push(`Sicherheitsabschlag −3 Tiers: Harte Endgame-Kriterien sind offen (${failed.map((f) => f.label).join('; ')}).`); }
  else if (a.survivability === 'low') { step = 3; tierReasons.push('Sicherheitsabschlag −3 Tiers: Überlebensfähigkeit selbst als niedrig eingestuft.'); }
  else if (a.survivability === 'medium') { step = 1; tierReasons.push('Sicherheitsabschlag −1 Tier: Überlebensfähigkeit selbst als mittel eingestuft.'); }
  if (a.clearSpeed === 'slow' && step < 2) { step += 1; tierReasons.push('−1 Tier: Clear Speed als langsam eingestuft – schnellere Maps bringen mehr XP pro Stunde als zähe.'); }
  const recommendedTier = Math.max(rules.waystone.minTier, bestXpTier - step);
  if (xpMultiplier(state.level, areaLevelOfTier(recommendedTier, rules), rules) < 0.9) tierReasons.push(`Achtung: In Tier ${recommendedTier} liegt dein XP-Multiplikator bereits bei ${Math.round(xpMultiplier(state.level, areaLevelOfTier(recommendedTier, rules), rules) * 100)} % – Defensive verbessern lohnt mehr als weiter in niedrigen Tiers zu leveln.`);
  {
    // Ab welchem Level verliert der empfohlene Tier spürbar XP? Dann ist ein Wechsel nach oben fällig.
    const area = areaLevelOfTier(recommendedTier, rules);
    let dropAt: number | null = null;
    for (let l = state.level + 1; l <= targetLevel; l++) if (xpMultiplier(l, area, rules) < 0.95) { dropAt = l; break; }
    if (dropAt !== null && recommendedTier < rules.waystone.maxTier) tierReasons.push(`Die Empfehlung gilt für dein jetziges Level. Ab Level ${dropAt} fällt der XP-Multiplikator in Tier ${recommendedTier} unter 95 % – spätestens dann einen Tier höher gehen (Spalte „XP am Ziel“ zeigt den Verlauf bis Level ${targetLevel}).`);
  }
  tierReasons.push(`Ein Tod kostet im Endgame ${rules.deathXpLossPercent} % des Levelbalkens${targetLevel >= 90 ? ' – ab Level 90 ist das mehr wert als ein höherer Tier' : ''}.`);
  for (const r of table) r.recommended = r.tier === recommendedTier;

  const modCount = failed.length || a.survivability === 'low' ? 2 : a.survivability === 'medium' ? 5 : 6;
  const tabletSlots = tabletSlotsFor(modCount, rules);
  const wsFilter = emptyFilter(league);
  const wsCat = tradeCategory('waystone');
  wsFilter.category = wsCat.option;
  wsFilter.categoryLabel = wsCat.label;
  wsFilter.waystoneTier = { min: recommendedTier, max: recommendedTier };
  wsFilter.notes.push(`Empfohlen: Waystones mit ${modCount <= 2 ? 'höchstens 2' : modCount === 5 ? '3 bis 5' : '6'} Modifikatoren (${tabletSlots} Tablet-Slot${tabletSlots === 1 ? '' : 's'}). Gefährliche Modifikatoren siehe Warnliste.`);

  const types = new Map(rules.tablet.types.map((t) => [t.id, t]));
  const wanted: { id: string; why: string }[] = [
    { id: 'breach', why: 'Breaches bringen viele Monster auf engem Raum – hohe Dichte bedeutet mehr XP pro Map.' },
    { id: 'abyss', why: 'Abysses erzeugen zusätzliche Monsterwellen; Tablets können „Abyssal Monsters grant #% increased Experience“ tragen.' },
  ];
  const irrArea = areaLevelOfTier(recommendedTier, rules) + 1;
  if (a.irradiatedUnlocked && xpMultiplier(state.level, irrArea, rules) >= 0.98) wanted.push({ id: 'irradiated', why: `+1 Area Level (${irrArea}) ohne XP-Abzug auf deinem Level – höhere Monster geben mehr Grund-XP.` });
  else if (a.survivability === 'high') wanted.push({ id: 'delirium', why: 'Zusätzliche Monster über die ganze Map – nur bei hoher Überlebensfähigkeit sinnvoll.' });
  else wanted.push({ id: 'ritual', why: 'Zusätzliche Monster in kontrollierbaren Kämpfen; alternativ ein drittes Tablet mit „increased Experience gain in Map“.' });
  const tablets: TabletPlan[] = wanted.slice(0, tabletSlots).map((w, i) => {
    const t = types.get(w.id)!;
    const { filter, wanted: mods } = tabletFilter(gd, league, w.id, t?.name ?? w.id);
    return { slot: i + 1, typeId: w.id, name: `${t?.name ?? w.id} mit Experience Gain`, why: w.why, wantedMods: mods, filter };
  });

  const notes: string[] = [
    'Die Grund-XP je Monster nach Area Level ist nicht hinterlegt. Die Empfehlung wählt deshalb den höchsten Tier ohne XP-Abzug und zieht davon einen Sicherheitsabschlag ab.',
    `Tablets haben laut Drittquellen ${rules.tablet.usesDefault} Nutzungen.`,
  ];
  if (!a.irradiatedUnlocked) notes.push('Irradiated Tablets sind als „nicht freigeschaltet“ markiert (Atlas-Knoten). Oben unter „Deine Einschätzung“ änderbar.');
  if (tabletSlots < 3) notes.push(`Mit ${modCount <= 2 ? 'bis zu 2' : '3–5'} Waystone-Modifikatoren ${tabletSlots === 1 ? 'steht 1 Tablet-Slot' : `stehen ${tabletSlots} Tablet-Slots`} zur Verfügung. Für 3 Slots sind 6 Modifikatoren nötig – erst sinnvoll, wenn die Defensive steht.`);

  return {
    currentLevel: state.level, targetLevel, tierTable: table, recommendedTier, bestXpTier, tierReasons,
    waystone: { tier: recommendedTier, modCount: modCount <= 2 ? '0–2' : modCount === 5 ? '3–5' : '6', tabletSlots, reason: `Anzahl der Tablet-Slots hängt an der Zahl der Waystone-Modifikatoren.`, filter: wsFilter },
    tablets,
    modifiers: [
      { label: 'Experience Gain', recommendation: 'auf jedem Tablet bevorzugen', why: 'Wirkt direkt auf die erhaltene Erfahrung.' },
      { label: 'Pack Size / Monsterdichte', recommendation: 'hoch', why: 'Mehr Monster pro Map = mehr XP pro Waystone und pro Minute.' },
      { label: 'Magic Monsters', recommendation: 'hoch', why: 'Magische Monster geben mehr XP als normale.' },
      { label: 'Rare Monsters', recommendation: a.clearSpeed === 'slow' ? 'mittel' : 'hoch', why: a.clearSpeed === 'slow' ? 'Rare Monster sind zäh – bei langsamer Clear Speed bremsen sie.' : 'Rare Monster geben viel XP, wenn sie schnell fallen.' },
      { label: 'Monster Effectiveness', recommendation: a.survivability === 'high' && !failed.length ? 'mittel bis hoch' : 'niedrig', why: 'Erhöht Wirkung der Monster-Modifikatoren und damit Gefahr und Belohnung zugleich – nur mit stabiler Defensive.' },
    ],
    atlas: ATLAS_HINTS.filter((h) => h.tags.some((t) => ['xp', 'general', 'mechanic'].includes(t))).map(({ tags: _t, ...h }) => h),
    warnings: waystoneWarnings(state, input.target, rules, gd, a),
    notes,
    ruleStatus: ['waystone.areaLevelOffset', 'waystone.maxTier', 'tablet.slotsByWaystoneMods', 'tablet.usesDefault', 'xp', 'deathXpLossPercent'].map((k) => ({ label: RULE_LABELS[k] ?? k, status: rules.notes[k]?.status ?? 'unknown', source: rules.notes[k]?.source ?? '' })),
  };
}
