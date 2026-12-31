// Farming-Assistent: Strategievorlagen, die aus Regeln, Spieldaten und Charakterzustand zusammengesetzt werden.
// Es gibt keine Ertrags- oder Preisdaten – die Vorlagen beschreiben Aufbau, Voraussetzungen und Risiken.
import type { GameData } from './gamedata.ts';
import { ATLAS_HINTS, areaLevelOfTier, tabletFilter, tabletSlotsFor, waystoneWarnings, xpMultiplier, type ModWarning, type SelfAssessment } from './leveling.ts';
import { emptyFilter, tradeCategory, type TradeFilterSpec, type TradeStatFilter } from './trade.ts';
import type { CharacterState, GameRules, TargetBuild, Verification } from './types.ts';

export type FarmingType = 'xp' | 'divine' | 'currency' | 'breach' | 'abyss' | 'delirium' | 'ritual' | 'expedition' | 'boss' | 'waystone';

interface StrategyDef {
  type: FarmingType;
  name: string;
  goal: string;
  tablets: string[];
  /** Suchbegriffe, mit denen passende Tablet-Modifikatoren in den Trade-Daten gefunden werden. */
  modKeywords: string[];
  tierFromTop: number;
  difficulty: 1 | 2 | 3 | 4;
  difficultyWhy: string;
  atlasTags: string[];
  risks: string[];
  basis: string;
}

const DEFS: StrategyDef[] = [
  { type: 'xp', name: 'XP Farming', goal: 'Möglichst viel Erfahrung pro Stunde bei wenigen Toden.', tablets: ['breach', 'abyss', 'irradiated'], modKeywords: ['Experience'], tierFromTop: 1, difficulty: 2, difficultyWhy: 'Dichte Monster, aber frei wählbares Tempo.', atlasTags: ['xp', 'general'], risks: ['Jeder Tod kostet XP – lieber einen Tier tiefer als sterben.'], basis: 'XP-Formel (belegt) + Monsterdichte als Prinzip' },
  { type: 'divine', name: 'Divine Orb Farming', goal: 'Chance auf Divine Orbs über viele und seltene Monster.', tablets: ['irradiated', 'breach', 'delirium'], modKeywords: ['Rarity of Items', 'Rare Monsters'], tierFromTop: 0, difficulty: 3, difficultyWhy: 'Höchste Tiers mit vielen Modifikatoren.', atlasTags: ['currency', 'general'], risks: ['Erträge schwanken stark. Es liegen keine Drop-Daten vor – die Strategie folgt nur dem Prinzip „mehr und seltenere Monster“.'], basis: 'Allgemeines Prinzip, keine Ertragsdaten' },
  { type: 'currency', name: 'Currency Farming', goal: 'Breit gestreute Currency über Menge an Monstern und Truhen.', tablets: ['breach', 'ritual', 'expedition'], modKeywords: ['Rarity of Items', 'Pack Size', 'Gold'], tierFromTop: 1, difficulty: 2, difficultyWhy: 'Mittlere Tiers reichen; Tempo zählt.', atlasTags: ['currency', 'general'], risks: ['Ohne Preisdaten ist nicht bestimmbar, welche Mechanik aktuell am meisten einbringt.'], basis: 'Allgemeines Prinzip, keine Ertragsdaten' },
  { type: 'breach', name: 'Breach Farming', goal: 'Breaches mit hoher Dichte abschließen.', tablets: ['breach', 'breach', 'irradiated'], modKeywords: ['Breach'], tierFromTop: 1, difficulty: 3, difficultyWhy: 'Viele Monster gleichzeitig, Zeitdruck.', atlasTags: ['mechanic', 'general'], risks: ['Breaches spawnen Monster rund um dich – wenig Flächenschaden oder wenig Defensive wird schnell tödlich.'], basis: 'Mechanik + Tablet-Modifikatoren aus den Trade-Daten' },
  { type: 'abyss', name: 'Abyss Farming', goal: 'Abysses verfolgen und Abyssal-Monster töten.', tablets: ['abyss', 'abyss', 'irradiated'], modKeywords: ['Abyss'], tierFromTop: 1, difficulty: 3, difficultyWhy: 'Wellen mit Rare Monsters.', atlasTags: ['mechanic', 'general'], risks: ['Abyssal Rare Monsters haben zusätzliche Modifikatoren.'], basis: 'Mechanik + Tablet-Modifikatoren aus den Trade-Daten' },
  { type: 'delirium', name: 'Delirium Farming', goal: 'Delirium-Nebel durch die ganze Map tragen.', tablets: ['delirium', 'delirium', 'breach'], modKeywords: ['Delirium'], tierFromTop: 2, difficulty: 4, difficultyWhy: 'Monster werden mit Fortschritt stärker; Zeitdruck.', atlasTags: ['mechanic', 'general'], risks: ['Schwierigkeit steigt mit der Tiefe im Nebel – erfordert hohen Schaden und Bewegungstempo.', 'Laut Patch Notes 1.0.0 droppen Maps mit permanentem Delirium weniger Delirium Tablets.'], basis: 'Mechanik + Patch Notes 1.0.0' },
  { type: 'ritual', name: 'Ritual Farming', goal: 'Rituale abschließen und Tribute für Belohnungen einsetzen.', tablets: ['ritual', 'ritual', 'irradiated'], modKeywords: ['Ritual'], tierFromTop: 1, difficulty: 2, difficultyWhy: 'Begrenzte Arenen, gut planbar.', atlasTags: ['mechanic', 'general'], risks: ['Im Ritualkreis ist Ausweichen begrenzt – Bodeneffekte sind dort gefährlicher.'], basis: 'Mechanik + Tablet-Modifikatoren aus den Trade-Daten' },
  { type: 'expedition', name: 'Expedition Farming', goal: 'Sprengladungen legen und ausgegrabene Monster/Truhen abräumen.', tablets: ['expedition', 'expedition', 'irradiated'], modKeywords: ['Expedition'], tierFromTop: 1, difficulty: 3, difficultyWhy: 'Monster mit selbst gewählten Zusatzmodifikatoren.', atlasTags: ['mechanic', 'general'], risks: ['Relikte geben Monstern Immunitäten/Boni – vor dem Zünden lesen.', 'Commanders erhalten laut Patch Notes Verisium Alloys aus Maps mit Expedition Tablets.'], basis: 'Mechanik + Patch Notes 1.0.0' },
  { type: 'boss', name: 'Boss Farming', goal: 'Map-Bosse (und über Fragmente Pinnacle-Bosse) gezielt töten.', tablets: ['overseer', 'overseer', 'irradiated'], modKeywords: ['Map Boss'], tierFromTop: 0, difficulty: 4, difficultyWhy: 'Einzelzielschaden und Mechanik-Kenntnis nötig.', atlasTags: ['boss', 'general'], risks: ['Verstärkte Bosse (Overseer) treffen deutlich härter.', 'Tablet-Modifikatoren für Waystone-Menge wirken laut Patch Notes 1.0.0 nicht mehr auf Boss-Fragmente.'], basis: 'Mechanik + Patch Notes 1.0.0' },
  { type: 'waystone', name: 'Waystone Farming', goal: 'Waystone-Vorrat aufbauen und hohe Tiers halten.', tablets: ['breach', 'ritual', 'abyss'], modKeywords: ['Waystone'], tierFromTop: 2, difficulty: 1, difficultyWhy: 'Niedrigere Tiers genügen.', atlasTags: ['waystone', 'general'], risks: ['Bringt wenig, wenn dein Vorrat bereits reicht.'], basis: 'Tablet-Modifikatoren aus den Trade-Daten' },
];

export const FARMING_TYPES: { type: FarmingType; name: string }[] = DEFS.map((d) => ({ type: d.type, name: d.name }));
const DIFFICULTY = ['', 'niedrig', 'mittel', 'hoch', 'sehr hoch'];

export interface FarmingStrategy {
  type: FarmingType;
  name: string;
  goal: string;
  basis: string;
  recommendedLevel: number;
  levelReason: string;
  meetsLevel: boolean;
  difficulty: string;
  difficultyWhy: string;
  waystone: { tierMin: number; tierMax: number; areaLevel: string; note: string; filter: TradeFilterSpec };
  tablets: { slot: number; typeId: string; name: string; unlocked: boolean | null; mods: TradeStatFilter[]; filter: TradeFilterSpec }[];
  tabletSlots: number;
  atlas: { name: string; why: string; status: Verification }[];
  investment: { items: string[]; cost: string };
  risks: string[];
  warnings: ModWarning[];
  xpNow: number;
}

/** Findet in den Trade-Daten Map-/Tablet-Modifikatoren zu Suchbegriffen. */
export function findMapStats(gd: GameData, keywords: string[], limit = 6): TradeStatFilter[] {
  const out: TradeStatFilter[] = [];
  const seen = new Set<string>();
  for (const kw of keywords) {
    const k = kw.toLowerCase();
    for (const s of gd.tradeStats) {
      if (s.type !== 'explicit' || seen.has(s.id)) continue;
      const t = s.text.toLowerCase();
      if (!t.includes(k) || !/\bmap\b|in area|your maps/.test(t)) continue;
      seen.add(s.id);
      out.push({ id: s.id, text: s.text });
      if (out.length >= limit) return out;
    }
  }
  return out;
}

export function farmingStrategies(input: { state: CharacterState; target?: TargetBuild; rules: GameRules; gd: GameData; assessment: SelfAssessment; league?: string }): FarmingStrategy[] {
  const { state, rules, gd, assessment: a } = input;
  const league = input.league || state.league || rules.league;
  const topRegular = rules.waystone.maxTier - 1;
  const types = new Map(rules.tablet.types.map((t) => [t.id, t]));
  const warnings = waystoneWarnings(state, input.target, rules, gd, a);
  return DEFS.map((d) => {
    const tierMax = Math.max(rules.waystone.minTier, topRegular - d.tierFromTop);
    const tierMin = Math.max(rules.waystone.minTier, tierMax - 4);
    // Empfohlenes Level: niedrigstes Level ohne XP-Abzug im unteren Tier der Spanne
    const areaMin = areaLevelOfTier(tierMin, rules);
    let recommendedLevel = areaMin;
    for (let lvl = 1; lvl <= rules.levelCap; lvl++) if (xpMultiplier(lvl, areaMin, rules) >= 0.98) { recommendedLevel = lvl; break; }
    const stats = findMapStats(gd, d.modKeywords);
    const wsFilter = emptyFilter(league);
    const wsCat = tradeCategory('waystone');
    wsFilter.category = wsCat.option;
    wsFilter.categoryLabel = wsCat.label;
    wsFilter.waystoneTier = { min: tierMin, max: tierMax };
    const slots = tabletSlotsFor(6, rules);
    const tablets = d.tablets.slice(0, slots).map((id, i) => {
      const t = types.get(id);
      const unlocked = id === 'irradiated' ? a.irradiatedUnlocked : id === 'overseer' ? a.overseerUnlocked : null;
      const { filter } = tabletFilter(gd, league, id, t?.name ?? id, stats.map((s) => s.text), d.type === 'xp' ? undefined : ['#% increased Pack Size in Map', 'Map has #% increased number of Rare Monsters']);
      // gefundene IDs der Schlüsselwort-Suche übernehmen
      for (const f of filter.groups[0]!.filters) f.id ??= stats.find((s) => s.text === f.text)?.id;
      return { slot: i + 1, typeId: id, name: t?.name ?? id, unlocked, mods: filter.groups[0]!.filters, filter };
    });
    return {
      type: d.type, name: d.name, goal: d.goal, basis: d.basis,
      recommendedLevel, meetsLevel: state.level >= recommendedLevel,
      levelReason: `Ab Level ${recommendedLevel} gibt es in Tier ${tierMin} (Area Level ${areaMin}) keinen XP-Abzug mehr.`,
      difficulty: DIFFICULTY[d.difficulty]!, difficultyWhy: d.difficultyWhy,
      waystone: { tierMin, tierMax, areaLevel: `${areaMin}–${areaLevelOfTier(tierMax, rules)}`, note: `6 Modifikatoren für ${slots} Tablet-Slots; mit weniger Modifikatoren entfallen Slots.`, filter: wsFilter },
      tablets, tabletSlots: slots,
      atlas: ATLAS_HINTS.filter((h) => h.tags.some((t) => d.atlasTags.includes(t))).map(({ tags: _t, ...h }) => h),
      investment: {
        items: [`${tablets.length} Tablets (je ca. ${rules.tablet.usesDefault} Nutzungen)`, `Waystones Tier ${tierMin}–${tierMax} – einer pro Map`, 'ggf. Currency zum Aufwerten der Waystones auf 6 Modifikatoren'],
        cost: 'Nicht bezifferbar: Für Tablets und Waystones liegen keine Marktdaten vor. Preise bitte über die vorbereiteten Filter auf der Handelsseite prüfen.',
      },
      risks: d.risks,
      warnings: warnings.filter((w) => w.severity === 'high'),
      xpNow: xpMultiplier(state.level, areaLevelOfTier(tierMax, rules), rules),
    };
  });
}
