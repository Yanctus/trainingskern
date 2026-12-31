// Kaufplan: Welche Angebote aus mehreren Slots ergeben zusammen den besten Kauf?
// Gerechnet wird über den ganzen Charakter: Resistenzen bis zum Cap, Attribute, Spirit und der offene Bedarf
// aus dem Gear-Optimizer. Schaden fließt hier nicht ein – den kann nur Path of Building rechnen.
//
// Ablauf: Erst werden alle Kombinationen mit den additiven Werten (Resistenzen, Attribute, Spirit, Preis)
// vorsortiert, dann die besten vollständig simuliert. Die App ruft dafür keine Angebote ab – sie rechnet mit dem,
// was als Kandidat eingetragen ist.
import { damageDelta, rarityDelta, type BuildProfile, type DamageDelta } from './buildProfile.ts';
import type { GameData } from './gamedata.ts';
import { computeNeeds } from './optimizer.ts';
import { applySwap, attributeNeeds, itemEffects, resistances, spiritInfo, type ResistanceInfo } from './stats.ts';
import { slotLabel, type CharacterState, type GameRules, type Item, type Price, type SlotId, type TargetBuild } from './types.ts';

export interface PlanCandidate {
  id: string;
  slot: SlotId;
  item: Item;
  price: Price | null;
  /** Preis in der Referenzwährung; null, wenn kein Preis oder kein Kurs hinterlegt ist. */
  priceInRef: number | null;
}

export interface PlanPick {
  candidateId: string;
  slot: SlotId;
  slotLabel: string;
  itemName: string;
  replaces: string | null;
  price: Price | null;
  priceInRef: number | null;
}

export interface PlanCombo {
  /** Stabile Kennung aus den gewählten Kandidaten. */
  id: string;
  picks: PlanPick[];
  resistances: ResistanceInfo[];
  /** Fehlende Prozentpunkte der Elementar-Resistenzen zusammen (0 = alle am Cap). */
  resGap: number;
  /** Anforderungen, die erst durch diese Kombination verletzt werden. */
  newIssues: string[];
  /** Anforderungen, die vorher verletzt waren und es bleiben. */
  openIssues: string[];
  /** Abgebauter offener Bedarf (Punkte wie im Gear-Optimizer). */
  score: number;
  cost: { inRef: number; ref: string; unconverted: Price[]; unpriced: number };
  /** Alle Elementar-Resistenzen am Cap und keine neue Lücke. */
  covers: boolean;
  withinBudget: boolean | null;
}

export interface PurchasePlan {
  baseline: { resistances: ResistanceInfo[]; resGap: number; issues: string[] };
  combos: PlanCombo[];
  /** Geprüfte Kombinationen (ohne „nichts kaufen“). */
  considered: number;
  slots: { slot: SlotId; slotLabel: string; candidates: number; used: number }[];
  notes: string[];
  ref: string;
  budget: number | null;
}

const ELEMENTAL = ['fireRes', 'coldRes', 'lightningRes'] as const;
const ATTRS = ['str', 'dex', 'int'] as const;
const round1 = (n: number) => Math.round(n * 10) / 10;

const needPoints = (state: CharacterState, target: TargetBuild | undefined, rules: GameRules) =>
  computeNeeds(state, target, rules).reduce((s, n) => s + Math.min(n.gap, 9999) * n.pointsPerUnit, 0);

const resGapOf = (res: ResistanceInfo[]) => res.filter((r) => (ELEMENTAL as readonly string[]).includes(r.key)).reduce((s, r) => s + (r.missing ?? 0), 0);

/** Offene Anforderungen eines Zustands: Attribute, Spirit, Level der Items. */
function issuesOf(state: CharacterState): string[] {
  const out: string[] = [];
  for (const a of attributeNeeds(state)) if ((a.missing ?? 0) > 0) out.push(`${a.label}: es fehlen ${a.missing} für ${a.driver}`);
  const sp = spiritInfo(state);
  if ((sp.missing ?? 0) > 0) out.push(`Spirit: es fehlen ${sp.missing}`);
  for (const i of state.items) if ((i.requirements.level ?? 0) > state.level) out.push(`${i.name || i.baseType}: erst ab Level ${i.requirements.level} tragbar`);
  return out;
}
const issueKey = (text: string) => text.split(':')[0]!;

interface Option { cand: PlanCandidate; res: number[]; attr: number[]; req: number[]; spirit: number; level: number }

export function planPurchases(
  state: CharacterState, candidates: PlanCandidate[], target: TargetBuild | undefined, rules: GameRules,
  opts: { ref: string; budget?: number | null; perSlot?: number; limit?: number; maxCombos?: number; shortlist?: number } = { ref: 'divine' },
): PurchasePlan {
  const perSlot = opts.perSlot ?? 10;
  const limit = opts.limit ?? 5;
  const maxCombos = opts.maxCombos ?? 60_000;
  const shortlist = opts.shortlist ?? 60;
  const notes: string[] = [];

  const baseRes = resistances(state, rules);
  const baseIssues = issuesOf(state);
  const baseIssueKeys = new Set(baseIssues.map(issueKey));
  const basePoints = needPoints(state, target, rules);
  const baseline = { resistances: baseRes, resGap: resGapOf(baseRes), issues: baseIssues };

  // Je Slot: Optionen mit ihren additiven Änderungen gegenüber dem aktuellen Item.
  const bySlot = new Map<SlotId, Option[]>();
  for (const cand of candidates) {
    const old = itemEffects(state.items.find((i) => i.slot === cand.slot));
    const neu = itemEffects(cand.item);
    const d = (k: string) => ((neu as Record<string, number | undefined>)[k] ?? 0) - ((old as Record<string, number | undefined>)[k] ?? 0);
    const opt: Option = {
      cand, res: ELEMENTAL.map(d), attr: ATTRS.map(d), req: ATTRS.map((k) => cand.item.requirements[k] ?? 0),
      spirit: d('spirit'), level: cand.item.requirements.level ?? 0,
    };
    bySlot.set(cand.slot, [...(bySlot.get(cand.slot) ?? []), opt]);
  }

  const gaps = ELEMENTAL.map((k) => baseRes.find((r) => r.key === k)!).map((r) => ({ total: r.total ?? 0, cap: r.cap, known: r.total !== null }));
  if (gaps.some((g) => !g.known)) notes.push('Mindestens eine Elementar-Resistenz ist nicht eingetragen. Sie bleibt in der Rechnung außen vor – ob sie am Cap steht, weiß die App nicht.');
  const attrBase = attributeNeeds(state);
  const spBase = spiritInfo(state);

  // Zu viele Angebote je Slot: die mit dem größten Beitrag zu den offenen Resistenzen behalten.
  const useful = (o: Option) => o.res.reduce((s, v, i) => s + (gaps[i]!.known ? Math.min(Math.max(0, gaps[i]!.cap - gaps[i]!.total), Math.max(0, v)) - Math.max(0, -v) : 0), 0);
  const cheap = (o: Option) => o.cand.priceInRef ?? Number.POSITIVE_INFINITY;
  const slots = [...bySlot.keys()].sort();
  const sizes = new Map<SlotId, number>(slots.map((s) => [s, Math.min(perSlot, bySlot.get(s)!.length)]));
  const product = () => slots.reduce((p, s) => p * (sizes.get(s)! + 1), 1);
  while (product() > maxCombos) {
    const widest = slots.reduce((a, b) => (sizes.get(b)! > sizes.get(a)! ? b : a));
    if (sizes.get(widest)! <= 1) break;
    sizes.set(widest, sizes.get(widest)! - 1);
  }
  const options = slots.map((s) => {
    const all = [...bySlot.get(s)!].sort((a, b) => useful(b) - useful(a) || cheap(a) - cheap(b));
    const kept = all.slice(0, sizes.get(s)!);
    if (kept.length < all.length) notes.push(`${slotLabel(s)}: ${all.length} Angebote – gerechnet wird mit den ${kept.length}, die den offenen Resistenzen am meisten bringen.`);
    return kept;
  });

  // Vorsortierung aller Kombinationen mit den additiven Werten.
  interface Rough { idx: number[]; tier: number; gap: number; unknown: number; price: number; picks: number }
  const rough: Rough[] = [];
  const idx = options.map(() => -1); // -1 = aktuelles Item behalten
  let considered = 0;
  const visit = (depth: number) => {
    if (depth === options.length) {
      const chosen = idx.map((i, s) => (i < 0 ? null : options[s]![i]!)).filter((o): o is Option => !!o);
      if (!chosen.length) return;
      considered++;
      let gap = 0;
      for (let r = 0; r < ELEMENTAL.length; r++) if (gaps[r]!.known) gap += Math.max(0, gaps[r]!.cap - (gaps[r]!.total + chosen.reduce((s, o) => s + o.res[r]!, 0)));
      let other = 0;
      for (let a = 0; a < ATTRS.length; a++) {
        const cur = attrBase[a]!.current;
        if (cur === null) continue;
        const required = Math.max(attrBase[a]!.required, ...chosen.map((o) => o.req[a]!));
        other += Math.max(0, required - (cur + chosen.reduce((s, o) => s + o.attr[a]!, 0))) - (attrBase[a]!.missing ?? 0);
      }
      if (spBase.available !== null) other += Math.max(0, spBase.reserved - (spBase.available + chosen.reduce((s, o) => s + o.spirit, 0))) - (spBase.missing ?? 0);
      if (chosen.some((o) => o.level > state.level)) other += 1000;
      const unknown = chosen.filter((o) => o.cand.priceInRef === null).length;
      const price = chosen.reduce((s, o) => s + (o.cand.priceInRef ?? 0), 0);
      rough.push({ idx: [...idx], tier: gap === 0 && other <= 0 ? 0 : 1, gap: gap + Math.max(0, other), unknown, price, picks: chosen.length });
      return;
    }
    for (let i = -1; i < options[depth]!.length; i++) { idx[depth] = i; visit(depth + 1); }
  };
  if (options.length) visit(0);
  rough.sort((a, b) => a.tier - b.tier || (a.tier === 0 ? a.unknown - b.unknown || a.price - b.price || a.picks - b.picks : a.gap - b.gap || a.unknown - b.unknown || a.price - b.price));

  // Die besten vollständig simulieren.
  const combos: PlanCombo[] = rough.slice(0, shortlist).map((r) => {
    const chosen = r.idx.map((i, s) => (i < 0 ? null : options[s]![i]!)).filter((o): o is Option => !!o);
    let after = state;
    for (const o of chosen) after = applySwap(after, o.cand.slot, { ...o.cand.item, slot: o.cand.slot }, rules);
    const res = resistances(after, rules);
    const issues = issuesOf(after);
    const newIssues = issues.filter((t) => !baseIssueKeys.has(issueKey(t)));
    const resGap = resGapOf(res);
    const unconverted = chosen.filter((o) => o.cand.price && o.cand.priceInRef === null).map((o) => o.cand.price!);
    const inRef = round1(chosen.reduce((s, o) => s + (o.cand.priceInRef ?? 0), 0));
    const complete = chosen.every((o) => o.cand.priceInRef !== null);
    return {
      id: chosen.map((o) => o.cand.id).join('+'),
      picks: chosen.map((o) => {
        const old = state.items.find((i) => i.slot === o.cand.slot);
        return { candidateId: o.cand.id, slot: o.cand.slot, slotLabel: slotLabel(o.cand.slot), itemName: o.cand.item.name || o.cand.item.baseType, replaces: old ? old.name || old.baseType : null, price: o.cand.price, priceInRef: o.cand.priceInRef };
      }),
      resistances: res, resGap, newIssues, openIssues: issues.filter((t) => baseIssueKeys.has(issueKey(t))),
      score: round1(basePoints - needPoints(after, target, rules)),
      cost: { inRef, ref: opts.ref, unconverted, unpriced: chosen.filter((o) => !o.cand.price).length },
      covers: resGap === 0 && newIssues.length === 0,
      withinBudget: opts.budget == null || !complete ? null : inRef <= opts.budget,
    };
  });
  const incomplete = (c: PlanCombo) => c.cost.unpriced + c.cost.unconverted.length;
  combos.sort((a, b) =>
    Number(b.covers) - Number(a.covers)
    || (a.covers ? 0 : a.newIssues.length - b.newIssues.length || a.resGap - b.resGap)
    || incomplete(a) - incomplete(b)
    || a.cost.inRef - b.cost.inRef
    || b.score - a.score
    || a.picks.length - b.picks.length);

  // Wer die Lücke nicht kleiner macht als „nichts kaufen“, gehört nicht in die Auswahl.
  const baseGap = resGapOf(baseRes);
  // Stehen die Resistenzen schon, zählt nur, wer sie hält und sonst etwas vom offenen Bedarf abbaut.
  const helpful = combos.filter((c) => (baseGap === 0 ? c.covers && c.score > 0 : c.covers || c.resGap < baseGap));
  if (baseGap === 0) helpful.sort((a, b) => b.score - a.score || a.cost.inRef - b.cost.inRef || a.picks.length - b.picks.length);
  if (combos.length && !helpful.length) notes.push(baseGap === 0 ? 'Keines der Angebote baut offenen Bedarf ab, ohne eine Resistenz unter das Cap zu ziehen oder eine neue Lücke zu reißen.' : 'Keines der Angebote verkleinert die Lücke bei den Elementar-Resistenzen.');
  combos.length = 0; combos.push(...helpful);

  // Eine Kombination, die nur mehr kostet als eine ihrer Teilmengen und bei Resistenzen und Lücken nicht besser ist, hilft bei der Wahl nicht.
  const kept: PlanCombo[] = [];
  for (const c of combos) {
    const ids = new Set(c.picks.map((p) => p.candidateId));
    const dominated = kept.some((k) => k.picks.length < c.picks.length && k.picks.every((p) => ids.has(p.candidateId)) && k.resGap <= c.resGap && k.newIssues.length <= c.newIssues.length && (baseGap > 0 || k.score >= c.score));
    if (!dominated) kept.push(c);
  }
  combos.length = 0; combos.push(...kept);

  if (baseGap > 0 && combos.length && !combos.some((c) => c.covers)) notes.push('Keine Kombination aus diesen Angeboten bringt alle Elementar-Resistenzen ans Cap, ohne eine neue Lücke zu reißen. Gezeigt werden die, die am nächsten herankommen.');
  return {
    baseline, combos: combos.slice(0, limit), considered,
    slots: slots.map((s, i) => ({ slot: s, slotLabel: slotLabel(s), candidates: bySlot.get(s)!.length, used: options[i]!.length })),
    notes, ref: opts.ref, budget: opts.budget ?? null,
  };
}

// ---------------------------------------------------------------- Einkaufsliste
// Eine Liste aus höchstens einem Kandidaten je Slot wird als Ganzes durchgerechnet. Jede Alternative eines Slots wird
// dabei mit dem Rest der Liste bewertet: Was die Liste schon abdeckt, zählt für sie nicht mehr. So kann ein Item, das für
// sich allein auf Platz 2 steht, auf Platz 1 rücken, sobald woanders etwas auf der Liste steht.

/** Wonach die Rangliste sortiert: offenen Bedarf schließen, Schaden nach dem Build-Profil oder „Rarity of Items found“. */
export type Objective = 'needs' | 'damage' | 'rarity';
export const OBJECTIVES: Objective[] = ['needs', 'damage', 'rarity'];
export interface RankMode { objective: Objective; profile?: BuildProfile | null; gd?: GameData }

export interface ListOption {
  candidateId: string;
  slot: SlotId;
  itemName: string;
  price: Price | null;
  priceInRef: number | null;
  /** Abgebauter offener Bedarf, gerechnet mit dem Rest der Liste (Punkte wie im Gear-Optimizer). Negativ = verschlechtert. */
  gainPoints: number;
  /** gainPoints als Anteil am heute offenen Bedarf; null, wenn heute nichts offen ist. */
  gainPct: number | null;
  /** Fehlende Prozentpunkte der Elementar-Resistenzen mit diesem Item und dem Rest der Liste. */
  resGapAfter: number;
  /** Prozentpunkte, um die dieses Item die Lücke bei den Elementar-Resistenzen vergrößert (mit dem Rest der Liste gerechnet). */
  resLoss: number;
  /** Lücken, die dieses Item zusätzlich zum Rest der Liste reißt. */
  newIssues: string[];
  /** Schadens-Punkte nach dem Build-Profil gegenüber dem heutigen Item; null, wenn kein Profil ableitbar ist. */
  damage: DamageDelta | null;
  /** Unterschied bei „Rarity of Items found“ gegenüber dem heutigen Item, in Prozentpunkten. */
  rarity: number;
  /** Bringt das Angebot beim gewählten Ziel etwas? */
  helps: boolean;
  onList: boolean;
  /** Platz 1 des Slots, bringt beim gewählten Ziel etwas und reißt keine Lücke. */
  best: boolean;
  rank: number;
  /** Platz und Anteil ohne den Rest der Liste – jedes Item für sich. */
  soloRank: number;
  soloPct: number | null;
}

export interface ListSlot {
  slot: SlotId;
  slotLabel: string;
  /** Name des heute getragenen Items. */
  current: string | null;
  options: ListOption[];
}

export interface ShoppingList {
  baseline: { resistances: ResistanceInfo[]; resGap: number; issues: string[]; needPoints: number };
  /** Die Liste, bereinigt: bekannte Kandidaten, höchstens einer je Slot. */
  chosen: string[];
  picks: PlanPick[];
  resistances: ResistanceInfo[];
  resGap: number;
  newIssues: string[];
  openIssues: string[];
  /** Offener Bedarf, den die ganze Liste abbaut – in Punkten und als Anteil am heute offenen Bedarf. */
  coveredPoints: number;
  coveredPct: number | null;
  /** Was mit der Liste noch offen bleibt (wie im Gear-Optimizer). */
  remaining: { key: string; label: string; gap: number; unit: string }[];
  cost: PlanCombo['cost'];
  covers: boolean;
  withinBudget: boolean | null;
  objective: Objective;
  /** Schadens-Punkte der ganzen Liste gegenüber heute; null, wenn kein Build-Profil ableitbar ist. */
  damagePoints: number | null;
  /** Je Waffe eines Attack-Builds auf der Liste: ihr eigener Schaden vorher und nachher (after null = nicht ablesbar). Er steckt nicht in den Punkten. */
  weaponDamage: (NonNullable<DamageDelta['weapon']> & { slotLabel: string; itemName: string })[];
  /** „Rarity of Items found“ der ganzen Liste gegenüber heute, in Prozentpunkten. */
  rarity: number;
  slots: ListSlot[];
  ref: string;
  budget: number | null;
}

const pctOf = (points: number, base: number) => (base > 0 ? round1((points / base) * 100) : null);
const nameOf = (i: Item | undefined) => (i ? i.name || i.baseType : null);
const wear = (state: CharacterState, cands: PlanCandidate[], rules: GameRules) => cands.reduce((s, c) => applySwap(s, c.slot, { ...c.item, slot: c.slot }, rules), state);

interface Rated { cand: PlanCandidate; gain: number; resGapAfter: number; resLoss: number; newIssues: string[]; damage: DamageDelta | null; rarity: number }
const NEEDS: RankMode = { objective: 'needs' };
const byPrice = (a: Rated, b: Rated) => (a.cand.priceInRef ?? Number.POSITIVE_INFINITY) - (b.cand.priceInRef ?? Number.POSITIVE_INFINITY)
  || (a.cand.item.name || a.cand.item.baseType).localeCompare(b.cand.item.name || b.cand.item.baseType);
/** Bei Waffen eines Attack-Builds entscheidet zuerst der Schaden der Waffe selbst; Angebote ohne lesbaren Wert stehen dahinter. */
const weaponAfter = (r: Rated) => r.damage?.weapon?.after?.dps ?? -1;
/** Bringt das Angebot beim gewählten Ziel etwas? */
function helps(r: Rated, objective: Objective): boolean {
  if (objective === 'rarity') return r.rarity > 0;
  if (objective === 'damage') { const w = r.damage?.weapon; return w?.before && w.after ? w.after.dps > w.before.dps : (r.damage?.points ?? 0) > 0 || (!!w?.after && !w.before); }
  return r.gain > 0;
}
/**
 * Bewertet die Kandidaten eines Slots vor dem Hintergrund eines Zustands und sortiert nach dem gewählten Ziel.
 * Immer zuerst: ohne neue Lücke. Bei „Schaden“ und „Magic Find“ danach: ohne Verlust bei den Elementar-Resistenzen –
 * ob ein Item Resistenz kostet, hängt vom Rest der Liste ab, deshalb ordnet sich auch hier die Rangfolge mit der Liste neu.
 */
function rate(ctx: CharacterState, cands: PlanCandidate[], target: TargetBuild | undefined, rules: GameRules, mode: RankMode = NEEDS): Rated[] {
  const before = needPoints(ctx, target, rules);
  const gapBefore = resGapOf(resistances(ctx, rules));
  const known = new Set(issuesOf(ctx).map(issueKey));
  const rated = cands.map((cand): Rated => {
    const after = applySwap(ctx, cand.slot, { ...cand.item, slot: cand.slot }, rules);
    const current = ctx.items.find((i) => i.slot === cand.slot);
    const resGapAfter = resGapOf(resistances(after, rules));
    return {
      cand, gain: round1(before - needPoints(after, target, rules)), resGapAfter, resLoss: round1(Math.max(0, resGapAfter - gapBefore)),
      newIssues: issuesOf(after).filter((t) => !known.has(issueKey(t))),
      damage: mode.profile?.usable && mode.gd ? damageDelta(mode.profile, current, cand.item, mode.gd, cand.slot) : null,
      rarity: rarityDelta(current, cand.item),
    };
  });
  const broken = (a: Rated, b: Rated) => Number(a.newIssues.length > 0) - Number(b.newIssues.length > 0);
  if (mode.objective === 'needs') return rated.sort((a, b) => broken(a, b) || b.gain - a.gain || byPrice(a, b));
  const costly = (a: Rated, b: Rated) => Number(a.resLoss > 0) - Number(b.resLoss > 0);
  if (mode.objective === 'rarity') return rated.sort((a, b) => broken(a, b) || costly(a, b) || b.rarity - a.rarity || b.gain - a.gain || byPrice(a, b));
  return rated.sort((a, b) => broken(a, b) || costly(a, b) || weaponAfter(b) - weaponAfter(a) || (b.damage?.points ?? 0) - (a.damage?.points ?? 0) || b.gain - a.gain || byPrice(a, b));
}

export function simulateShoppingList(
  state: CharacterState, candidates: PlanCandidate[], target: TargetBuild | undefined, rules: GameRules, chosenIds: string[],
  opts: { ref: string; budget?: number | null; mode?: RankMode } = { ref: 'divine' },
): ShoppingList {
  const mode = opts.mode ?? NEEDS;
  const byId = new Map(candidates.map((c) => [c.id, c]));
  const perSlot = new Map<SlotId, PlanCandidate>();
  for (const id of chosenIds) { const c = byId.get(id); if (c) perSlot.set(c.slot, c); } // je Slot gilt die letzte Wahl
  const chosen = [...perSlot.values()];

  const baseRes = resistances(state, rules);
  const baseIssues = issuesOf(state);
  const baseKeys = new Set(baseIssues.map(issueKey));
  const baseNeed = needPoints(state, target, rules);

  const after = wear(state, chosen, rules);
  const res = resistances(after, rules);
  const issues = issuesOf(after);
  const newIssues = issues.filter((t) => !baseKeys.has(issueKey(t)));
  const resGap = resGapOf(res);
  const coveredPoints = round1(baseNeed - needPoints(after, target, rules));
  const inRef = round1(chosen.reduce((s, c) => s + (c.priceInRef ?? 0), 0));
  const complete = chosen.every((c) => c.priceInRef !== null);

  const deltas = mode.profile?.usable && mode.gd ? chosen.map((c) => damageDelta(mode.profile!, state.items.find((i) => i.slot === c.slot), c.item, mode.gd!, c.slot)) : null;
  const slotIds = [...new Set(candidates.map((c) => c.slot))].sort();
  const slots: ListSlot[] = slotIds.map((slot) => {
    const cands = candidates.filter((c) => c.slot === slot);
    const solo = rate(state, cands, target, rules, mode);
    const rest = chosen.filter((c) => c.slot !== slot);
    const ranked = rest.length ? rate(wear(state, rest, rules), cands, target, rules, mode) : solo;
    return {
      slot, slotLabel: slotLabel(slot), current: nameOf(state.items.find((i) => i.slot === slot)),
      options: ranked.map((r, i) => {
        const s = solo.findIndex((x) => x.cand.id === r.cand.id);
        return {
          candidateId: r.cand.id, slot, itemName: nameOf(r.cand.item)!, price: r.cand.price, priceInRef: r.cand.priceInRef,
          gainPoints: r.gain, gainPct: pctOf(r.gain, baseNeed), resGapAfter: r.resGapAfter, resLoss: r.resLoss, newIssues: r.newIssues,
          damage: r.damage, rarity: r.rarity, helps: helps(r, mode.objective), onList: perSlot.get(slot)?.id === r.cand.id,
          best: i === 0 && helps(r, mode.objective) && !r.newIssues.length && (mode.objective === 'needs' || r.resLoss === 0), rank: i + 1,
          soloRank: s + 1, soloPct: pctOf(solo[s]!.gain, baseNeed),
        };
      }),
    };
  });

  return {
    baseline: { resistances: baseRes, resGap: resGapOf(baseRes), issues: baseIssues, needPoints: round1(baseNeed) },
    chosen: chosen.map((c) => c.id),
    picks: chosen.map((c) => ({ candidateId: c.id, slot: c.slot, slotLabel: slotLabel(c.slot), itemName: nameOf(c.item)!, replaces: nameOf(state.items.find((i) => i.slot === c.slot)), price: c.price, priceInRef: c.priceInRef })),
    resistances: res, resGap, newIssues, openIssues: issues.filter((t) => baseKeys.has(issueKey(t))),
    coveredPoints, coveredPct: pctOf(coveredPoints, baseNeed),
    remaining: computeNeeds(after, target, rules).map((n) => ({ key: n.key, label: n.label, gap: round1(n.gap), unit: n.unit })),
    cost: { inRef, ref: opts.ref, unconverted: chosen.filter((c) => c.price && c.priceInRef === null).map((c) => c.price!), unpriced: chosen.filter((c) => !c.price).length },
    covers: resGap === 0 && newIssues.length === 0,
    withinBudget: opts.budget == null || !complete || !chosen.length ? null : inRef <= opts.budget,
    objective: mode.objective,
    // Punkte und Rarity hängen nur am jeweiligen Slot – die Liste ist die Summe ihrer Items.
    damagePoints: deltas ? deltas.reduce((sum, d) => sum + d.points, 0) : null,
    weaponDamage: deltas ? deltas.flatMap((d, i) => (d.weapon ? [{ slotLabel: slotLabel(chosen[i]!.slot), itemName: chosen[i]!.item.name || chosen[i]!.item.baseType, ...d.weapon }] : [])) : [],
    rarity: round1(chosen.reduce((sum, c) => sum + rarityDelta(state.items.find((i) => i.slot === c.slot), c.item), 0)),
    slots, ref: opts.ref, budget: opts.budget ?? null,
  };
}

/**
 * Schrittweise beste Liste: immer das Item dazunehmen, das mit der bisherigen Liste beim gewählten Ziel am meisten bringt,
 * ohne eine Lücke zu reißen – bei „Schaden“ und „Magic Find“ auch ohne eine Elementar-Resistenz unter das Cap zu ziehen.
 * Ein Ausgangspunkt, nicht zwingend die beste denkbare Liste.
 */
export function greedyShoppingList(state: CharacterState, candidates: PlanCandidate[], target: TargetBuild | undefined, rules: GameRules, mode: RankMode = NEEDS): string[] {
  const chosen: PlanCandidate[] = [];
  if (mode.objective === 'needs') {
    for (;;) {
      const used = new Set(chosen.map((c) => c.slot));
      const top = rate(wear(state, chosen, rules), candidates.filter((c) => !used.has(c.slot)), target, rules, mode)[0];
      if (!top || top.gain <= 0 || top.newIssues.length) break;
      chosen.push(top.cand);
    }
    return chosen.map((c) => c.id);
  }
  // Schaden und Rarity hängen nur am jeweiligen Slot: je Slot das beste Angebot, das nichts kostet. Mehrere Durchgänge,
  // weil ein Item mit Resistenz-Überschuss ein anderes erst möglich machen kann.
  const slots = [...new Set(candidates.map((c) => c.slot))].sort();
  for (let added = true; added;) {
    added = false;
    for (const slot of slots) {
      if (chosen.some((c) => c.slot === slot)) continue;
      const top = rate(wear(state, chosen, rules), candidates.filter((c) => c.slot === slot), target, rules, mode)[0];
      if (!top || !helps(top, mode.objective) || top.newIssues.length || top.resLoss > 0) continue;
      chosen.push(top.cand);
      added = true;
    }
  }
  return chosen.map((c) => c.id);
}
