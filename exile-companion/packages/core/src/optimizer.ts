// Gear-Optimizer: ermittelt, welcher Slot aktuell den größten Nutzen bringt – im Zusammenhang des gesamten
// Charakters, nicht anhand hoher Tiers. Vollständig deterministisch und nachvollziehbar (Punkte-Aufschlüsselung).
//
// Grundsätze:
//  • Bedarf zuerst: fehlende Resistenzen, Attribute, Spirit und Abstände zu den Zielwerten des Ziel-Builds.
//  • Ein Item wird als Ganzes ersetzt – was das aktuelle Item liefert, geht verloren und wird gegengerechnet.
//  • Keine DPS-Zahlen: Offensive wird nur über fehlende Ziel-Modifikatoren bewertet.
import type { BuildProfile } from './buildProfile.ts';
import type { GameData, ModFamily } from './gamedata.ts';
import { newId } from './itemParser.ts';
import { EFFECT_LABELS, effectsOf, fillTemplate, isLocalMod, type EffectKey } from './modtext.ts';
import { attributeNeeds, itemEffects, resistances, simulateSwap, spiritInfo, type StatDelta } from './stats.ts';
import { emptyFilter, keepMinimum, statFilter, tradeCategory, type TradeFilterSpec, type TradeIntent } from './trade.ts';
import {
  STAT_LABELS, slotLabel,
  type CharacterState, type GameRules, type Item, type ItemCategory, type ItemMod, type Provenance, type SlotId, type TargetBuild, type TargetItem,
} from './types.ts';

const de = (n: number) => (Math.round(n * 100) / 100).toLocaleString('de-DE');

/** Bewertungsmodell – bewusst einfach, offen einsehbar und in der Oberfläche erklärt. */
export const SCORING = {
  spiritPerPoint: 3,
  attributePerPoint: 2,
  elementalResPerPoint: 1.5,
  chaosResPerPoint: 0.5,
  /** Punkte, wenn ein Pool-Zielwert zu 100 % verfehlt würde (linear anteilig). */
  poolShortfall: { life: 60, energyShield: 60, mana: 25, armour: 30, evasion: 30 } as Record<string, number>,
  targetModMissing: 12,
  emptySlot: 40,
  /** Erhalt vorhandener Werte ohne Zielwert (Punkte je Einheit). */
  retention: { life: 0.15, mana: 0.05, movementSpeed: 0.8, energyShield: 0.1 } as Record<string, number>,
  priorityHigh: 40,
  priorityMedium: 15,
  minScore: 4,
  /** Annahme zur Tragbarkeit: Level-Anforderung eines Mods ≈ 80 % seines Mod-Levels. */
  modLevelFactor: 0.8,
  defenceImprovement: 0.15,
};

export const SCORING_EXPLANATION: string[] = [
  `Fehlender Spirit für aktive/geplante Skills: ${de(SCORING.spiritPerPoint)} Punkte je Punkt (Blocker).`,
  `Fehlende Attribute für Ausrüstung/Skills: ${de(SCORING.attributePerPoint)} Punkte je Punkt (Blocker).`,
  `Elementar-Resistenz unter dem Cap: ${de(SCORING.elementalResPerPoint)} Punkte je fehlendem Prozentpunkt.`,
  `Chaos Resistance unter dem Zielwert des Ziel-Builds: ${de(SCORING.chaosResPerPoint)} Punkte je Prozentpunkt.`,
  `Abstand zu Zielwerten (Life/Energy Shield je ${SCORING.poolShortfall.life}, Armour/Evasion je ${SCORING.poolShortfall.armour}, Mana ${SCORING.poolShortfall.mana} Punkte bei vollem Fehlbetrag, anteilig).`,
  `Fehlender Modifikator des Ziel-Items im Slot: bis ${de(SCORING.targetModMissing)} Punkte.`,
  `Leerer Slot: ${de(SCORING.emptySlot)} Punkte zusätzlich.`,
  'Vom Ergebnis wird abgezogen, was das aktuelle Item zu denselben Bedarfen bereits beiträgt.',
  `Priorität: „Kritisch“ wenn der Tausch einen heute bestehenden Blocker verkleinert, „Hoch“ ab ${de(SCORING.priorityHigh)}, „Mittel“ ab ${de(SCORING.priorityMedium)} Punkten, sonst „Niedrig“.`,
  'Schaden (DPS) wird nicht geschätzt. Offensive Verbesserungen entstehen nur aus Modifikatoren des Ziel-Builds.',
  'Schadenswerte des aktuellen Items, die für deinen Build wirken, bleiben in der Suche: mit mindestens 80 % des heutigen Werts (Skill-Level voll), so viele, wie neben den nötigen Werten als Prefix und Suffix auf ein Item passen. Nicht festhalten lässt sich, was es auf seltenen Items dieser Art laut Spieldaten nicht gibt (etwa Zeilen eines Uniques) oder was auf der Handelsseite keine Kennung hat.',
  'Uniques, deren Wirkung die App nicht bewerten kann, werden ohne Vorgabe aus einem Ziel-Build nicht zum Tausch vorgeschlagen.',
  'Bei gleicher Priorität steht der Tausch vorn, bei dem am wenigsten verloren geht. Gezählt wird: neu gerissene Anforderungen am stärksten, dann Schadenswerte, die fehlen oder fehlen können, dann nicht bewertbare Zeilen, dann schlechtere Einzelwerte, zuletzt Runen, die neu gesockelt werden müssen.',
];

export interface Need {
  key: string;
  label: string;
  category: 'spirit' | 'attribute' | 'resistance' | 'pool' | 'target-mod' | 'retention';
  gap: number;
  unit: '' | '%';
  pointsPerUnit: number;
  blocker: boolean;
  reason: string;
  provenance: Provenance;
}

const norm = (s: string) => s.toLowerCase().replace(/ support$/, '').trim();

function missingTargetSkills(state: CharacterState, target?: TargetBuild) {
  if (!target) return [];
  const have = new Set(state.skills.map((s) => norm(s.name)));
  return target.skills.filter((s) => s.enabled && !have.has(norm(s.name)) && s.reqLevel <= state.level);
}

/** Globale Bedarfe des Charakters. */
export function computeNeeds(state: CharacterState, target: TargetBuild | undefined, rules: GameRules): Need[] {
  const needs: Need[] = [];
  const extra = missingTargetSkills(state, target);
  const sp = spiritInfo(state, extra);
  if (sp.missing && sp.missing > 0) {
    needs.push({ key: 'spirit', label: 'Spirit', category: 'spirit', gap: sp.missing, unit: '', pointsPerUnit: SCORING.spiritPerPoint, blocker: true,
      reason: `${sp.reserved} Spirit werden reserviert (${sp.skills.map((s) => `${s.name} ${s.cost}`).join(', ')}), verfügbar sind ${sp.available}.`, provenance: 'calculated' });
  }
  for (const a of attributeNeeds(state, extra)) {
    if (a.missing && a.missing > 0) {
      needs.push({ key: a.key, label: a.label, category: 'attribute', gap: a.missing, unit: '', pointsPerUnit: SCORING.attributePerPoint, blocker: true,
        reason: `${a.driver} verlangt ${a.required} ${a.label}, vorhanden sind ${a.current}.`, provenance: 'calculated' });
    }
  }
  for (const r of resistances(state, rules)) {
    if (r.total === null) continue;
    if (r.key === 'chaosRes') {
      const goal = target?.targetStats.chaosRes;
      if (goal === undefined) continue;
      const gap = Math.max(0, Math.min(goal, r.cap) - r.total);
      if (gap > 0) needs.push({ key: r.key, label: r.label, category: 'resistance', gap, unit: '%', pointsPerUnit: SCORING.chaosResPerPoint, blocker: false, reason: `Ziel-Build: ${Math.min(goal, r.cap)}%, aktuell ${r.total}%.`, provenance: 'calculated' });
    } else if (r.missing! > 0) {
      needs.push({ key: r.key, label: r.label, category: 'resistance', gap: r.missing!, unit: '%', pointsPerUnit: SCORING.elementalResPerPoint, blocker: false, reason: `${r.total}% von ${r.cap}% (Cap) – es fehlen ${r.missing} Prozentpunkte.`, provenance: 'calculated' });
    }
  }
  for (const key of ['life', 'energyShield', 'mana', 'armour', 'evasion'] as const) {
    const goal = target?.targetStats[key];
    const cur = state.stats[key]?.value;
    if (goal === undefined || goal <= 0 || cur === null || cur === undefined || cur >= goal) continue;
    needs.push({ key, label: STAT_LABELS[key], category: 'pool', gap: goal - cur, unit: '', pointsPerUnit: SCORING.poolShortfall[key]! / goal, blocker: false,
      reason: `Ziel-Build: ${goal}, aktuell ${cur} (${Math.round((cur / goal) * 100)} % erreicht).`, provenance: 'calculated' });
  }
  return needs;
}

export interface ProfileMod {
  template: string;
  text: string;
  min: number;
  affix: 'prefix' | 'suffix';
  group: string;
  covers: string;
  /** Welche Stufe der Mindestwert voraussetzt, z. B. „Stufe 5 von 8 (ab Itemlevel 46)“. */
  tierNote: string;
  tradeHash?: string;
  points: number;
  /** true = deckt eine harte Anforderung (Spirit, Attribute, Elementar-Resistenzen) oder einen ausdrücklichen Wunsch. */
  essential: boolean;
}

export interface UpgradeRecommendation {
  id: string;
  slot: SlotId;
  slotLabel: string;
  kind: 'needs' | 'target-item' | 'transition' | 'empty-slot';
  priority: 'critical' | 'high' | 'medium' | 'low';
  score: number;
  scoreBreakdown: { label: string; points: number; detail: string }[];
  title: string;
  reasons: string[];
  currentItem?: { name: string; baseType: string };
  profile: ProfileMod[];
  /** Erwartete Mindest-Verbesserungen bei Erfüllung des Filters. */
  expected: StatDelta[];
  /** Werte, die sich verschlechtern. */
  sideEffects: StatDelta[];
  downsides: string[];
  /** Probleme, die schon vorher bestanden und durch diesen Tausch nicht gelöst werden. */
  stillOpen: string[];
  unknowns: string[];
  requiredLevel: number;
  levelNote?: string;
  cost: { cap: number | null; currency: string; basis: 'budget' | 'user' | 'none'; note: string };
  tradeFilter: TradeFilterSpec;
  /** Was die Suche vom aktuellen Item festhält: Verteidigung des Items und Schadenswerte, die für den Build wirken. */
  keeps: string[];
  /** Wie viel bei diesem Tausch verloren geht (kleiner = weniger). Bei gleicher Priorität steht der kleinste Verlust vorn. */
  loss: number;
}

const GEAR_SLOTS: { slot: SlotId; category: ItemCategory }[] = [
  { slot: 'helmet', category: 'helmet' }, { slot: 'body', category: 'body' }, { slot: 'gloves', category: 'gloves' },
  { slot: 'boots', category: 'boots' }, { slot: 'belt', category: 'belt' }, { slot: 'amulet', category: 'amulet' },
  { slot: 'ring1', category: 'ring' }, { slot: 'ring2', category: 'ring' }, { slot: 'weapon1', category: 'weapon' },
  { slot: 'offhand1', category: 'focus' },
];

const ARMOUR = new Set<ItemCategory>(['helmet', 'body', 'gloves', 'boots', 'shield', 'focus', 'buckler']);

function retentionNeeds(item: Item | undefined, needs: Need[]): Need[] {
  if (!item) return [];
  const out: Need[] = [];
  const eff = itemEffects(item);
  for (const [key, ppu] of Object.entries(SCORING.retention)) {
    const v = eff[key as EffectKey] ?? 0;
    if (v <= 0 || needs.some((n) => n.key === key)) continue;
    if (key === 'energyShield' && ARMOUR.has(item.category)) continue; // lokale ES wird über den Equipment-Filter gehalten
    out.push({ key, label: EFFECT_LABELS[key] ?? key, category: 'retention', gap: v, unit: key === 'movementSpeed' ? '%' : '', pointsPerUnit: ppu, blocker: false, reason: `Das aktuelle Item liefert ${v} ${EFFECT_LABELS[key] ?? key}.`, provenance: 'calculated' });
  }
  return out;
}

function targetModNeeds(item: Item | undefined, tItem: TargetItem | undefined, category: ItemCategory, needs: Need[]): Need[] {
  if (!tItem || tItem.rarity === 'unique') return [];
  const out: Need[] = [];
  for (const tm of tItem.mods) {
    if (isLocalMod(tm.template, category)) continue;
    const eff = effectsOf(tm.template, [tm.min ?? 1], category);
    if (eff.some((e) => needs.some((n) => n.key === e.key))) continue; // bereits als globaler Bedarf erfasst
    const cur = item?.mods.filter((m) => m.template === tm.template).reduce((s, m) => s + (m.values[0] ?? 1), 0) ?? 0;
    const goal = tm.min ?? 1;
    if (cur >= goal) continue;
    out.push({ key: `tpl:${tm.template}`, label: tm.text, category: 'target-mod', gap: goal - cur, unit: '', pointsPerUnit: SCORING.targetModMissing / goal, blocker: false, reason: `Ziel-Item hat „${tm.text}“${cur ? `, aktuell ${cur}` : ', fehlt aktuell'}.`, provenance: 'calculated' });
  }
  return out;
}

interface Pick {
  family: ModFamily;
  tierIndex: number;
  values: number[][];
  points: number;
  covers: string[];
  usedKeys: string[];
}

/** Niedrigste Stufe, deren Mindestwerte den offenen Bedarf genauso decken wie die zweithöchste tragbare Stufe. */
function chooseTier(f: ModFamily, category: ItemCategory, remaining: Map<string, Need & { left: number }>): number {
  const top = Math.max(0, f.tiers.length - 2);
  const full = familyPoints(f, familyValues(f, top), category, remaining).points;
  for (let i = 0; i < top; i++) {
    if (familyPoints(f, familyValues(f, i), category, remaining).points >= full - 1e-9) return i;
  }
  return top;
}

function familyValues(f: ModFamily, tierIndex: number): number[][] {
  return f.tiers[tierIndex]!.ranges.map((line) => line.map((r) => r[0]));
}

/** Punkte, die eine Familie für die offenen Bedarfe bringt (ohne zu verändern). */
function familyPoints(f: ModFamily, values: number[][], category: ItemCategory, remaining: Map<string, Need & { left: number }>) {
  let points = 0;
  const covers: string[] = [];
  const used: [string, number][] = [];
  f.templates.forEach((tpl, li) => {
    const vals = values[li] ?? [];
    const tn = remaining.get(`tpl:${tpl}`);
    if (tn && tn.left > 0 && vals.length) {
      const c = Math.min(tn.left, vals[0]!);
      points += c * tn.pointsPerUnit;
      covers.push(tn.label);
      used.push([tn.key, c]);
    }
    for (const e of effectsOf(tpl, vals, category)) {
      const n = remaining.get(e.key);
      if (!n || n.left <= 0 || e.value <= 0) continue;
      const c = Math.min(n.left, e.value);
      points += c * n.pointsPerUnit;
      covers.push(n.label);
      used.push([n.key, c]);
    }
  });
  return { points, covers: [...new Set(covers)], used };
}

function coverageOfItem(item: Item | undefined, needs: Need[]): number {
  if (!item) return 0;
  const eff = itemEffects(item);
  let pts = 0;
  for (const n of needs) {
    if (n.key.startsWith('tpl:')) {
      const tpl = n.key.slice(4);
      const cur = item.mods.filter((m) => m.template === tpl).reduce((s, m) => s + (m.values[0] ?? 1), 0);
      pts += Math.min(n.gap, cur) * n.pointsPerUnit;
    } else {
      pts += Math.min(n.gap, Math.max(0, eff[n.key as EffectKey] ?? 0)) * n.pointsPerUnit;
    }
  }
  return pts;
}

export interface OptimizerInput {
  state: CharacterState;
  target?: TargetBuild;
  rules: GameRules;
  gd: GameData;
  league?: string;
  /** Build-Profil: Damit hält die Suche Schadenswerte fest, die für den Build wirken. Ohne Profil bleiben sie unberücksichtigt. */
  profile?: BuildProfile;
}

export interface OptimizerResult {
  needs: Need[];
  recommendations: UpgradeRecommendation[];
  /** Slots, die geprüft wurden, aber keine Empfehlung erhielten – mit Begründung. */
  skipped: { slot: string; slotLabel: string; reason: string }[];
  notes: string[];
}

function hypotheticalItem(slot: SlotId, category: ItemCategory, current: Item | undefined, picks: Pick[], baseType: string): Item {
  const mods: ItemMod[] = [];
  for (const p of picks) {
    p.family.templates.forEach((tpl, li) => {
      const values = p.values[li] ?? [];
      mods.push({ kind: 'explicit', text: fillTemplate(tpl, values), template: tpl, values, affix: p.family.affix, group: p.family.group });
    });
  }
  // Implizite Modifikatoren und Basiswerte werden wie beim aktuellen Item angenommen
  for (const m of current?.mods.filter((x) => x.kind === 'implicit') ?? []) mods.push(m);
  return {
    id: newId('hyp'), slot, name: 'Such-Profil', baseType, category, rarity: 'rare', requirements: {},
    props: { ...(current?.props ?? {}) }, mods, origin: 'manual',
  };
}

function recommendSlot(input: OptimizerInput, slot: SlotId, fallbackCategory: ItemCategory, intent?: TradeIntent): { rec?: UpgradeRecommendation; skipped?: string } {
  const { state, target, rules, gd } = input;
  const league = input.league || state.league || rules.league;
  const current = state.items.find((i) => i.slot === slot);
  const tItem = target?.items.find((t) => t.slot === slot);
  const category = current?.category && current.category !== 'other' ? current.category : (tItem && gd.categoryOfBase(gd.findBase(tItem.baseType))) || fallbackCategory;
  const baseType = current?.baseType || tItem?.baseType || '';
  const base = gd.findBase(baseType);
  const tags = gd.itemTags(baseType, category);

  // Ziel-Unique: direkt als Kaufempfehlung
  if (tItem?.rarity === 'unique' && tItem.name && current?.name !== tItem.name && !intent) {
    return { rec: uniqueRecommendation(input, slot, category, current, tItem, league) };
  }

  // Ein Unique, dessen Wirkung die App nicht bewerten kann (Mageblood, Kalandra's Touch …), gegen ein Item mit etwas Resistenz
  // zu tauschen, wäre geraten. Ohne Vorgabe aus einem Ziel-Build gibt es dafür keinen Vorschlag.
  if (!intent && !tItem && current?.rarity === 'unique') {
    const special = current.mods.filter((m) => m.kind === 'explicit' && !isLocalMod(m.template, category) && effectsOf(m.template, m.values.length ? m.values : [1], category).length === 0);
    if (special.length) return { skipped: `„${current.name || current.baseType}“ ist ein Unique mit ${special.length === 1 ? 'einer Wirkung' : 'Wirkungen'}, die die App nicht bewerten kann (z. B. „${special[0]!.text}“). Sie schlägt deshalb keinen Tausch vor.` };
  }

  const without = simulateSwap(state, slot, undefined, rules).after;
  const globalNeeds = computeNeeds(without, target, rules);
  const needs: Need[] = [...globalNeeds, ...targetModNeeds(undefined, tItem, category, globalNeeds)];
  needs.push(...retentionNeeds(current, needs));
  // Ausdrücklich gewünschte Modifikatoren (Trade-Suche in natürlicher Sprache)
  for (const w of intent?.wanted ?? []) {
    const key = w.key ?? `tpl:${w.template}`;
    const existing = needs.find((n) => n.key === key);
    if (existing) { existing.pointsPerUnit = Math.max(existing.pointsPerUnit, 5); existing.gap = Math.max(existing.gap, w.min ?? existing.gap); }
    else needs.push({ key, label: w.label, category: 'target-mod', gap: w.min ?? 9999, unit: '', pointsPerUnit: 5, blocker: false, reason: 'ausdrücklich gewünscht', provenance: 'exact' });
  }

  const maxModLevel = Math.floor(Math.min(state.level, intent?.maxRequiredLevel ?? state.level) / SCORING.modLevelFactor);
  const families = gd.rollableFamilies(tags, maxModLevel);
  const remaining = new Map(needs.map((n) => [n.key, { ...n, left: n.gap }]));
  const picks: Pick[] = [];
  const counts = { prefix: 0, suffix: 0 };
  const usedTemplates = new Set<string>();
  for (let round = 0; round < rules.maxPrefixes + rules.maxSuffixes; round++) {
    let best: (Pick & { used: [string, number][] }) | undefined;
    for (const f of families) {
      if (counts[f.affix] >= (f.affix === 'prefix' ? rules.maxPrefixes : rules.maxSuffixes)) continue;
      if (picks.some((p) => p.family.group === f.group) || f.templates.some((t) => usedTemplates.has(t))) continue;
      const tierIndex = chooseTier(f, category, remaining);
      const values = familyValues(f, tierIndex);
      const r = familyPoints(f, values, category, remaining);
      // Hybrid-Mods nur wählen, wenn sie mehr bringen als reine – einfache Bevorzugung einzeiliger Mods
      const adj = r.points - (f.templates.length > 1 ? 0.01 : 0);
      if (r.points > 0.5 && (!best || adj > best.points)) best = { family: f, tierIndex, values, points: adj, covers: r.covers, used: r.used, usedKeys: r.used.map((u) => u[0]) };
    }
    if (!best) break;
    picks.push(best);
    counts[best.family.affix]++;
    best.family.templates.forEach((t) => usedTemplates.add(t));
    for (const [key, c] of best.used) remaining.get(key)!.left -= c;
  }

  // Schadenswerte des aktuellen Items, die für den Build wirken, bleiben in der Suche – so viele, wie neben den nötigen Werten auf ein Item passen.
  const drives = new Set<EffectKey>(!intent && input.profile?.usable ? input.profile.drivers.map((d) => d.key) : []);
  const keepMods: ItemMod[] = [];
  for (const m of current?.mods ?? []) {
    if (m.kind !== 'explicit' || usedTemplates.has(m.template) || isLocalMod(m.template, category) || keepMods.some((k) => k.template === m.template)) continue;
    if (effectsOf(m.template, m.values.length ? m.values : [1], category).some((e) => drives.has(e.key) && e.value > 0)) keepMods.push(m);
  }
  // Festhalten lässt sich nur, was auf einem seltenen Item dieser Art stehen kann und auf der Handelsseite eine Kennung hat.
  const keepFilter = (m: ItemMod) => statFilter(gd, m.template, { min: keepMinimum(m.template, m.values), hash: m.tradeHash, reason: 'wirkt für deinen Build' });
  // Was auf dem eigenen seltenen Item steht, gibt es auf seltenen Items – auch wenn es dort nur über einen Sonderweg hinkommt. Zeilen eines Uniques nicht.
  const affixOf = (m: ItemMod) => gd.affixOnItem(m.template, tags) ?? (current?.rarity !== 'unique' ? m.affix : undefined);
  const offClass = keepMods.filter((m) => !affixOf(m));
  const noId = keepMods.filter((m) => !offClass.includes(m) && !keepFilter(m).id);
  const searchable = keepMods.filter((m) => !offClass.includes(m) && !noId.includes(m));
  // Wie viele davon passen neben den nötigen Werten noch auf ein Item – getrennt nach Prefix und Suffix.
  // Rüstungsteile brauchen ihre Prefixe auch für den verlangten Defensivwert: bis zu zwei bleiben dafür frei.
  const defencePrefixes = ARMOUR.has(category) ? Math.min(2, new Set((current?.mods ?? []).filter((m) => m.kind === 'explicit' && isLocalMod(m.template, category)).map((m) => m.template)).size) : 0;
  const free = { prefix: Math.max(0, rules.maxPrefixes - counts.prefix - defencePrefixes), suffix: Math.max(0, rules.maxSuffixes - counts.suffix) };
  const keepGroups = (['prefix', 'suffix'] as const).map((affix) => {
    const mods = searchable.filter((m) => affixOf(m) === affix);
    return { affix, mods, min: Math.min(mods.length, free[affix]) };
  });
  const keepMin = keepGroups.reduce((n, g) => n + g.min, 0);
  const modKeys = (m: ItemMod) => effectsOf(m.template, m.values.length ? m.values : [1], category).map((e) => e.key as string);
  const keptKeys = new Set<string>(keepGroups.filter((g) => g.min > 0).flatMap((g) => g.mods.flatMap(modKeys)));
  /** Schadenswerte, die die Suche gar nicht festhalten kann – ihr Verlust wird einmal genannt und einmal gezählt. */
  const unkeptKeys = new Set<string>([...offClass, ...noId, ...keepGroups.filter((g) => g.min === 0).flatMap((g) => g.mods)].flatMap(modKeys).filter((k) => !keptKeys.has(k)));
  const keeps: string[] = [];

  const breakdown: UpgradeRecommendation['scoreBreakdown'] = [];
  let newPoints = 0;
  for (const n of needs) {
    const covered = n.gap - remaining.get(n.key)!.left;
    if (covered <= 0) continue;
    const pts = covered * n.pointsPerUnit;
    newPoints += pts;
    if (n.category !== 'retention') {
      breakdown.push({ label: n.label, points: Math.round(pts * 10) / 10, detail: `deckt ${de(Math.min(covered, n.gap))}${n.unit} von ${n.gap >= 9999 ? 'gewünscht' : `${de(n.gap)}${n.unit}`} · ${n.reason}` });
    }
  }
  // Lokale Defensivwerte: über Equipment-Filter „mindestens 15 % mehr als bisher“
  const equipment: TradeFilterSpec['equipment'] = {};
  if (ARMOUR.has(category) && current) {
    for (const [prop, key, short] of [['energyShield', 'energyShield', 'es'], ['armour', 'armour', 'ar'], ['evasion', 'evasion', 'ev']] as const) {
      const cur = current.props[prop];
      if (!cur) continue;
      const n = remaining.get(key);
      if (n && n.left > 0 && n.category === 'pool') {
        const gain = Math.round(cur * SCORING.defenceImprovement);
        const pts = Math.min(n.left, gain) * n.pointsPerUnit;
        newPoints += pts;
        equipment[short] = { min: cur + gain };
        breakdown.push({ label: `${STAT_LABELS[key]} (Item-Basiswert)`, points: Math.round(pts * 10) / 10, detail: `Filter verlangt mind. ${cur + gain} statt ${cur} auf dem Item (+${Math.round(SCORING.defenceImprovement * 100)} %) · Schätzung` });
      } else {
        equipment[short] = { min: Math.round(cur * 0.9) };
        keeps.push(`${STAT_LABELS[key]}: mindestens ${de(Math.round(cur * 0.9))} auf dem Item (heute ${de(cur)}).`);
      }
    }
  }
  const currentPoints = coverageOfItem(current, needs);
  if (currentPoints > 0) breakdown.push({ label: 'Abzug: Beitrag des aktuellen Items', points: -Math.round(currentPoints * 10) / 10, detail: `${current!.name || current!.baseType} deckt diese Bedarfe bereits teilweise.` });
  let score = newPoints - currentPoints;
  if (!current) {
    score += SCORING.emptySlot;
    breakdown.push({ label: 'Leerer Slot', points: SCORING.emptySlot, detail: 'Der Slot ist nicht belegt.' });
  }
  score = Math.round(score * 10) / 10;

  if (!picks.length && !intent) return { skipped: category === 'weapon' ? 'Für Waffen gibt es ohne Ziel-Build keine belastbare Empfehlung: Der Schaden ist nicht berechenbar.' : 'Kein offener Bedarf, den dieser Slot decken könnte.' };
  if (score < SCORING.minScore && !intent) return { skipped: `Das aktuelle Item deckt die offenen Bedarfe bereits ähnlich gut (Differenz ${de(score)} Punkte).` };

  const hyp = hypotheticalItem(slot, category, current, picks, baseType);
  const sim = simulateSwap(state, slot, hyp, rules);
  const expected = sim.deltas.filter((d) => d.delta > 0).map((d) => ({ ...d, note: `Mindestwert bei erfülltem Filter · ${d.note ?? ''}`.trim() }));
  // Was die Suche festhält, ist kein Verlust – das Such-Profil selbst enthält diese Werte nur nicht.
  const sideEffects = sim.deltas.filter((d) => d.delta < 0 && !keptKeys.has(d.key));
  const downsides: string[] = [];
  const quote = (mods: ItemMod[]) => mods.map((m) => `„${m.text}“`).join(', ');
  const these = (mods: ItemMod[]) => (mods.length === 1 ? 'diesen Schadenswert' : 'diese Schadenswerte');
  for (const g of keepGroups) {
    if (!g.mods.length) continue;
    const kind = g.affix === 'prefix' ? 'Prefix' : 'Suffix';
    if (g.min === 0) { downsides.push(`Kein ${kind} mehr frei neben den nötigen Werten: ${quote(g.mods)} – ${these(g.mods)} hält die Suche nicht fest.`); continue; }
    const all = g.min === g.mods.length;
    keeps.push(`Schadenswerte für deinen Build (${kind}e) – ${all ? 'Pflicht' : `mindestens ${g.min} von ${g.mods.length}`}, mit mindestens 80 % des heutigen Werts (Skill-Level voll): ${quote(g.mods)}.`);
    if (!all) downsides.push(`Bis zu ${g.mods.length - g.min} der ${g.mods.length} ${kind}-Schadenswerte können fehlen: Neben den nötigen Werten passen nicht alle auf ein Item.`);
  }
  if (offClass.length) downsides.push(`${current?.rarity === 'unique' ? 'Auf seltenen Items dieser Art laut Spieldaten nicht als Prefix oder Suffix vorhanden' : 'Laut Spieldaten weder als Prefix noch als Suffix dieser Item-Art einzuordnen'}: ${quote(offClass)} – ${these(offClass)} hält die Suche nicht fest.`);
  if (noId.length) downsides.push(`Ohne Kennung auf der Handelsseite: ${quote(noId)} – ${these(noId)} kann die Suche nicht festhalten; beim Angebot selbst prüfen.`);
  for (const d of sideEffects) if (!unkeptKeys.has(d.key)) downsides.push(`${d.label}: ${d.delta}${pct(d.key)} gegenüber dem aktuellen Item`);
  const failedBefore = new Set(simulateSwap(state, slot, current, rules).requirements.filter((x) => !x.ok).map((x) => x.label));
  const stillOpen: string[] = [];
  for (const r of sim.requirements.filter((x) => !x.ok)) {
    if (failedBefore.has(r.label)) stillOpen.push(`${r.label}: ${r.detail}`);
    else downsides.push(`Nach dem Tausch nicht mehr erfüllt – ${r.label}: ${r.detail}`);
  }
  const lost = (current?.mods ?? []).filter((m) => (m.kind === 'explicit' || m.kind === 'enchant') && !usedTemplates.has(m.template) && effectsOf(m.template, m.values, category).length === 0 && !isLocalMod(m.template, category));
  for (const m of lost) downsides.push(`Entfällt: ${m.kind === 'enchant' ? 'Verzauberung ' : ''}„${m.text}“ (Auswirkung nicht bewertbar)`);
  // Werte, die das aktuelle Item liefert, die die Simulation aber nicht als Zahl ausweist (z. B. Rarity of Items found)
  const curE = itemEffects(current), hypE = itemEffects(hyp);
  let unlisted = 0;
  for (const [key, v] of Object.entries(curE) as [EffectKey, number][]) {
    const diff = (hypE[key] ?? 0) - v;
    if (diff >= 0 || keptKeys.has(key) || unkeptKeys.has(key) || sim.deltas.some((d) => d.key === key)) continue;
    unlisted++;
    downsides.push(`${EFFECT_LABELS[key] ?? key}: ${de(Math.round(diff * 10) / 10)}${pct(key)} gegenüber dem aktuellen Item`);
  }
  if (current?.runes?.length) downsides.push(`Runen im aktuellen Item (${current.runes.join(', ')}) müssen neu gesockelt werden.`);

  // Dringend ist nur, was heute wirklich fehlt und durch den Tausch kleiner wird – nicht, was erst beim Ablegen des aktuellen Items fehlen würde.
  const actual = new Map(computeNeeds(state, target, rules).map((n) => [n.key, n]));
  const afterGap = new Map(computeNeeds(sim.after, target, rules).map((n) => [n.key, n.gap]));
  const improves = (key: string) => { const a = actual.get(key); return !!a && (afterGap.get(key) ?? 0) < a.gap; };
  const solved = needs.filter((n) => n.blocker && improves(n.key));
  const broken = sim.requirements.filter((x) => !x.ok && !failedBefore.has(x.label)).length;
  const loss = broken * 100 + (keepMods.length - keepMin) * 10 + lost.length * 5 + (sideEffects.filter((d) => !unkeptKeys.has(d.key)).length + unlisted) * 2 + (current?.runes?.length ? 1 : 0);
  const mirror = /^ring[12]$/.test(slot) ? state.items.find((i) => i.slot !== slot && /^ring[12]$/.test(i.slot ?? '') && i.mods.some((m) => /^Reflects opposite Ring$/i.test(m.template))) : undefined;
  const priority: UpgradeRecommendation['priority'] = solved.length ? 'critical' : score >= SCORING.priorityHigh ? 'high' : score >= SCORING.priorityMedium ? 'medium' : 'low';

  // Harte Anforderungen: Spirit, Attribute und Elementar-Resistenzen (auch der Erhalt dessen, was das aktuelle Item liefert) sowie ausdrückliche Wünsche
  const essentialKeys = new Set<string>(globalNeeds.filter((n) => n.blocker || n.category === 'spirit' || n.category === 'attribute' || (n.category === 'resistance' && n.key !== 'chaosRes')).map((n) => n.key));
  for (const w of intent?.wanted ?? []) essentialKeys.add(w.key ?? `tpl:${w.template}`);
  const profile: ProfileMod[] = [];
  for (const p of picks) {
    const tier = p.family.tiers[p.tierIndex]!;
    p.family.templates.forEach((tpl, li) => {
      const values = p.values[li] ?? [];
      profile.push({
        template: tpl, text: fillTemplate(tpl, values), min: values[0] ?? 0, affix: p.family.affix, group: p.family.group,
        covers: p.covers.join(', '), tradeHash: p.family.tradeHashes[li] ?? undefined, points: Math.round(p.points * 10) / 10,
        tierNote: `Stufe ${p.tierIndex + 1} von ${p.family.tiers.length} verfügbaren (Mod-Level ${tier.level})`,
        essential: p.usedKeys.some((k) => essentialKeys.has(k)),
      });
    });
  }

  const cat = tradeCategory(category, base?.type, base?.subType);
  const filter = emptyFilter(league);
  filter.category = cat.option;
  filter.categoryLabel = cat.label;
  filter.rarity = intent?.rarity === 'unique' ? 'unique' : 'nonunique';
  filter.requiredLevel = { max: intent?.maxRequiredLevel ?? state.level };
  if (intent?.corrupted !== undefined) filter.corrupted = intent.corrupted;
  if (Object.keys(equipment).length) filter.equipment = equipment;
  for (const pm of profile) {
    const local = isLocalMod(pm.template, category);
    filter.groups[0]!.filters.push({ ...statFilter(gd, pm.template, { min: pm.min, hash: pm.tradeHash, local, reason: pm.covers }), essential: pm.essential });
  }
  for (const g of keepGroups) {
    if (g.min === 0) continue;
    filter.groups.push({
      type: 'count', min: g.min, label: `Schadenswerte für deinen Build (${g.affix === 'prefix' ? 'Prefixe' : 'Suffixe'}) – ${g.min === g.mods.length ? (g.min === 1 ? 'Pflicht' : `alle ${g.min}`) : `mindestens ${g.min} von ${g.mods.length}`}`,
      filters: g.mods.map(keepFilter),
    });
  }
  filter.notes.push('Mindestwerte: die niedrigste Stufe, die den offenen Bedarf deckt – höchstens die zweithöchste für dein Level tragbare Stufe. Liefert die Suche zu wenig: „Lockerer suchen“ verschiebt alle nicht zwingenden Filter in eine COUNT-Gruppe und verlangt von den Schadenswerten einen weniger.');

  // Begründung: echte Bedarfe des Charakters zuerst; was nur beim Wegfall des aktuellen Items entstünde, gilt als „halten“
  const reasons: string[] = [];
  const keep: string[] = [];
  let mainNeed: { label: string; points: number; blocker: boolean } | undefined;
  for (const n of needs.filter((x) => x.category !== 'retention')) {
    const covered = n.gap - remaining.get(n.key)!.left;
    if (covered <= 0) continue;
    const a = actual.get(n.key);
    if ((a && improves(n.key)) || n.category === 'target-mod') {
      reasons.push(`${n.label}: ${(a ?? n).reason}`);
      const pts = Math.min(covered, (a ?? n).gap) * n.pointsPerUnit;
      if (!mainNeed || (n.blocker && !mainNeed.blocker) || (n.blocker === mainNeed.blocker && pts > mainNeed.points)) mainNeed = { label: n.label, points: pts, blocker: n.blocker };
    } else {
      keep.push(n.label);
    }
  }
  if (keep.length) reasons.push(`Muss erhalten bleiben: ${keep.join(', ')} – das aktuelle Item trägt dazu bei, das Such-Profil gleicht das aus.`);
  if (!current) reasons.unshift('Der Slot ist leer – jedes passende Item ist eine Verbesserung.');
  const tLevel = tItem?.requiredLevel ?? 0;
  const transitional = !!tItem && tLevel > state.level;
  const unknowns = ['Schaden/DPS: nicht berechnet.'];
  if (state.multipliers.lifeInc === null && expected.some((d) => d.key === 'life')) unknowns.push('„increased maximum Life“ des Charakters unbekannt – Life-Zuwachs ist eine Untergrenze.');
  if (ARMOUR.has(category)) unknowns.push('Basis-Defensivwerte des neuen Items: angenommen wie beim aktuellen Item, real abhängig vom Angebot.');
  if (mirror) unknowns.push(`„${mirror.name || mirror.baseType}“ spiegelt diesen Ring. Die Spiegelung rechnet die App nicht mit – was dieser Ring bringt oder verliert, zählt im Spiel doppelt.`);

  return {
    rec: {
      id: newId('rec'), slot, slotLabel: slotLabel(slot), kind: !current ? 'empty-slot' : transitional ? 'transition' : 'needs', priority, score, scoreBreakdown: breakdown,
      title: !current ? `${slotLabel(slot)} besetzen` : transitional ? `${slotLabel(slot)}: Übergangsitem bis Level ${tLevel}` : `${slotLabel(slot)} ersetzen${mainNeed ? ` – ${mainNeed.label}` : ''}`,
      reasons, currentItem: current ? { name: current.name || current.baseType, baseType: current.baseType } : undefined,
      profile, expected, sideEffects, downsides, stillOpen, unknowns, keeps, loss,
      requiredLevel: intent?.maxRequiredLevel ?? state.level,
      levelNote: transitional ? `Das Ziel-Item „${tItem!.name || tItem!.baseType}“ ist erst ab Level ${tLevel} tragbar. Bis dahin lohnt nur ein günstiges Übergangsitem.` : undefined,
      cost: { cap: null, currency: 'divine', basis: 'none', note: 'Keine Marktdaten für seltene Items – es gibt keine belastbare Preisschätzung. Im Budget-Manager wird eine Obergrenze zugewiesen.' },
      tradeFilter: filter,
    },
  };
}

function uniqueRecommendation(input: OptimizerInput, slot: SlotId, category: ItemCategory, current: Item | undefined, tItem: TargetItem, league: string): UpgradeRecommendation {
  const { state, rules, gd } = input;
  const usable = (tItem.requiredLevel ?? 0) <= state.level;
  const base = gd.findBase(tItem.baseType);
  const mods: ItemMod[] = tItem.mods.map((m) => ({ kind: 'explicit', text: m.text, template: m.template, values: m.min !== undefined ? [m.min] : [] }));
  const hyp: Item = { id: newId('hyp'), slot, name: tItem.name!, baseType: tItem.baseType ?? '', category, rarity: 'unique', requirements: { level: tItem.requiredLevel }, props: { ...(tItem.props ?? {}) }, mods, origin: 'manual' };
  const sim = simulateSwap(state, slot, hyp, rules);
  const failedBefore = new Set(simulateSwap(state, slot, current, rules).requirements.filter((x) => !x.ok).map((x) => x.label));
  const cat = tradeCategory(category, base?.type, base?.subType);
  const filter = emptyFilter(league);
  filter.name = tItem.name;
  filter.baseType = tItem.baseType;
  filter.category = cat.option;
  filter.categoryLabel = cat.label;
  filter.rarity = 'unique';
  filter.notes.push('Name und Basis stammen aus dem Ziel-Build. Meldet die Handelsseite einen unbekannten Namen, den Namen dort per Auswahlliste setzen.');
  const score = usable ? SCORING.priorityHigh : SCORING.priorityMedium;
  return {
    id: newId('rec'), slot, slotLabel: slotLabel(slot), kind: usable ? 'target-item' : 'transition', priority: usable ? 'high' : 'low', score,
    scoreBreakdown: [{ label: 'Ziel-Unique des Builds', points: score, detail: usable ? 'Build-definierendes Item laut Ziel-Build, jetzt tragbar.' : `Erst ab Level ${tItem.requiredLevel} tragbar.` }],
    title: usable ? `${slotLabel(slot)}: Ziel-Unique „${tItem.name}“` : `${slotLabel(slot)}: „${tItem.name}“ ab Level ${tItem.requiredLevel}`,
    reasons: [`Der Ziel-Build sieht in diesem Slot das Unique „${tItem.name}“ vor${current ? `, ausgerüstet ist „${current.name || current.baseType}“` : ', der Slot ist leer'}.`],
    currentItem: current ? { name: current.name || current.baseType, baseType: current.baseType } : undefined,
    profile: [],
    expected: sim.deltas.filter((d) => d.delta > 0).map((d) => ({ ...d, provenance: 'estimated' as Provenance, note: 'Werte des Ziel-Items aus dem Ziel-Build; das gekaufte Exemplar kann anders gerollt sein.' })),
    sideEffects: sim.deltas.filter((d) => d.delta < 0),
    downsides: [...sim.deltas.filter((d) => d.delta < 0).map((d) => `${d.label}: ${d.delta}${pct(d.key)}`), ...sim.requirements.filter((r) => !r.ok).map((r) => `Nach dem Tausch nicht erfüllt – ${r.label}: ${r.detail}`)],
    stillOpen: [],
    unknowns: ['Schaden/DPS: nicht berechnet.', 'Besondere Effekte des Uniques werden nicht simuliert.'],
    requiredLevel: tItem.requiredLevel ?? 0,
    levelNote: usable ? undefined : `Noch nicht tragbar (Level ${state.level} / ${tItem.requiredLevel}).`,
    cost: { cap: null, currency: 'divine', basis: 'none', note: 'Preis unbekannt – keine Marktdaten hinterlegt.' },
    tradeFilter: filter, keeps: [],
    loss: sim.requirements.filter((r) => !r.ok && !failedBefore.has(r.label)).length * 100 + sim.deltas.filter((d) => d.delta < 0).length * 2,
  };
}

/** Werte, die in Prozent angegeben werden. */
const pct = (key: string) => (/Res|Inc$|Speed|More$|Extra|^extra|^pen|^rarity$|^block$|^critDamageBonus$/.test(key) ? '%' : '');

const PRIORITY_ORDER = { critical: 0, high: 1, medium: 2, low: 3 } as const;

export function optimize(input: OptimizerInput): OptimizerResult {
  const needs = computeNeeds(input.state, input.target, input.rules);
  const recommendations: UpgradeRecommendation[] = [];
  const skipped: OptimizerResult['skipped'] = [];
  for (const { slot, category } of GEAR_SLOTS) {
    const hasItem = input.state.items.some((i) => i.slot === slot);
    const hasTarget = input.target?.items.some((t) => t.slot === slot);
    if (slot === 'offhand1' && !hasItem && !hasTarget) continue; // Zweihand-Builds haben keine Offhand
    const { rec, skipped: why } = recommendSlot(input, slot, category);
    if (rec) recommendations.push(rec);
    else skipped.push({ slot, slotLabel: slotLabel(slot), reason: why ?? 'Keine Empfehlung.' });
  }
  recommendations.sort((a, b) => PRIORITY_ORDER[a.priority] - PRIORITY_ORDER[b.priority] || a.loss - b.loss || b.score - a.score);
  const notes: string[] = [];
  if (!input.target) notes.push('Kein Ziel-Build hinterlegt: Bewertet werden nur Resistenzen, Attribute und Spirit. Mit einem Ziel-Build kommen Life/Energy Shield-Ziele und Ziel-Modifikatoren hinzu.');
  const unknownStats = (['fireRes', 'coldRes', 'lightningRes', 'spirit', 'str', 'dex', 'int'] as const).filter((k) => input.state.stats[k]?.value === null || input.state.stats[k]?.value === undefined);
  if (unknownStats.length) notes.push(`Unbekannte Charakterwerte (${unknownStats.map((k) => STAT_LABELS[k]).join(', ')}) werden nicht bewertet – bitte unter „Mein Charakter“ eintragen.`);
  notes.push('Jewels, Charms und Flasks werden derzeit nicht automatisch bewertet.');
  return { needs, recommendations, skipped, notes };
}

/** Baut aus einem verstandenen Suchwunsch einen Filter – mit Blick auf Charakter, Ziel-Build und Bedarf. */
export function filterFromIntent(intent: TradeIntent, input: OptimizerInput): { filter: TradeFilterSpec; recommendation?: UpgradeRecommendation; explanation: string[] } {
  const { state, rules, gd } = input;
  const league = input.league || state.league || rules.league;
  const explanation: string[] = [];
  const category = intent.category;

  if (category === 'tablet' || category === 'waystone' || !category || category === 'jewel' || category === 'charm') {
    const filter = emptyFilter(league);
    if (category) {
      const cat = tradeCategory(category);
      filter.category = cat.option;
      filter.categoryLabel = cat.label;
    } else explanation.push('Keine Item-Kategorie erkannt – der Filter gilt für alle Kategorien.');
    if (category === 'tablet' && intent.tabletType) {
      filter.notes.push(`Tablet-Typ „${intent.tabletType}“: bitte auf der Handelsseite im Feld „Item Base“ auswählen. Die genaue Basisbezeichnung wird hier nicht geraten, weil die Seite unbekannte Namen ablehnt.`);
    }
    if (category === 'waystone' && intent.waystoneTier) filter.waystoneTier = { min: intent.waystoneTier, max: intent.waystoneTier };
    for (const w of intent.wanted) {
      filter.groups[0]!.filters.push(statFilter(gd, w.template, { min: w.min, reason: 'gewünscht' }));
    }
    if (intent.maximize && intent.wanted.length) filter.notes.push('„Maximal“: Auf der Handelsseite nach dem Stat sortieren (Klick auf den Stat in der Ergebnisliste) – eine Sortierung lässt sich im Filter nicht vorgeben.');
    if (intent.maxPrice !== undefined) filter.price = { max: intent.maxPrice, currency: intent.currency ?? 'divine' };
    if (intent.corrupted !== undefined) filter.corrupted = intent.corrupted;
    explanation.push('Für diese Kategorie wird kein Charakterabgleich durchgeführt – der Filter enthält genau die genannten Kriterien.');
    return { filter, explanation };
  }

  // Slot wählen: bei Ringen den schwächeren (mehr Punkte) nehmen
  const slotCands: SlotId[] = category === 'ring' ? ['ring1', 'ring2'] : category === 'weapon' ? ['weapon1'] : ['shield', 'focus', 'quiver', 'buckler'].includes(category) ? ['offhand1'] : [category as SlotId];
  const effIntent: TradeIntent = { ...intent, maxRequiredLevel: intent.maxRequiredLevel ?? (intent.transitional ? state.level : undefined) };
  let best: UpgradeRecommendation | undefined;
  for (const slot of slotCands) {
    const { rec } = recommendSlot(input, slot, category, effIntent);
    if (rec && (!best || rec.score > best.score)) best = rec;
  }
  const filter = best?.tradeFilter ?? emptyFilter(league);
  if (!best) {
    const cat = tradeCategory(category);
    filter.category = cat.option;
    filter.categoryLabel = cat.label;
  }
  if (intent.maxPrice !== undefined) filter.price = { max: intent.maxPrice, currency: intent.currency ?? 'divine' };
  if (best) {
    explanation.push(`Abgleich mit ${best.slotLabel}${best.currentItem ? ` („${best.currentItem.name}“)` : ' (leer)'}.`);
    if (best.profile.length) explanation.push(`Aus deinem Bedarf abgeleitet: ${best.profile.map((p) => p.text).join(' · ')}`);
    else explanation.push('Kein offener Bedarf für diesen Slot gefunden – der Filter enthält nur Kategorie, Level und Budget.');
    if (best.levelNote) explanation.push(best.levelNote);
  }
  if (intent.cheap && intent.maxPrice === undefined) explanation.push('„Günstig“ ohne Betrag: bitte eine Preisobergrenze eintragen – es liegen keine Marktdaten vor, aus denen „günstig“ ableitbar wäre.');
  return { filter, recommendation: best, explanation };
}
