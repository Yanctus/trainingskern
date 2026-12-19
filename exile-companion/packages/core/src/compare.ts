// Item-Vergleich: Kandidat gegen das ausgerüstete Item – Simulation, Bewertung und Kaufempfehlung.
// Die Bewertung nutzt dasselbe offene Punktemodell wie der Gear-Optimizer; Schaden fließt nicht ein.
import type { GameData } from './gamedata.ts';
import { SCORING, computeNeeds } from './optimizer.ts';
import { compareWithTarget } from './progress.ts';
import { simulateSwap, type SwapResult } from './stats.ts';
import type { CharacterState, GameRules, Item, Price, SlotId, TargetBuild } from './types.ts';

const de = (n: number) => (Math.round(n * 10) / 10).toLocaleString('de-DE');

export interface Verdict {
  rating: 'recommended' | 'conditional' | 'neutral' | 'not-recommended' | 'blocked';
  ratingLabel: string;
  /** Punkte = abgebauter Bedarf (positiv) bzw. neu entstandener Bedarf (negativ). */
  score: number;
  headline: string;
  pros: string[];
  cons: string[];
  requirementIssues: string[];
  /** Erfüllung der Modifikatoren des Ziel-Items in diesem Slot. */
  targetFit: { matched: number; total: number; before: number; missing: string[] } | null;
  priceNote: string;
  notEvaluated: string[];
}

const needPoints = (state: CharacterState, target: TargetBuild | undefined, rules: GameRules) =>
  computeNeeds(state, target, rules).reduce((s, n) => s + Math.min(n.gap, 9999) * n.pointsPerUnit, 0);

const RATING_LABEL: Record<Verdict['rating'], string> = {
  recommended: 'Kauf empfohlen', conditional: 'Bedingt empfohlen', neutral: 'Seitwärtsschritt', 'not-recommended': 'Nicht empfohlen', blocked: 'Derzeit nicht tragbar',
};

export function evaluateCandidate(
  state: CharacterState, slot: SlotId, candidate: Item, target: TargetBuild | undefined, rules: GameRules, gd: GameData,
  opts: { price?: Price | null; budgetTotal?: number | null; budgetRef?: string; priceInRef?: number | null } = {},
): { sim: SwapResult; verdict: Verdict } {
  const sim = simulateSwap(state, slot, candidate, rules);
  const before = needPoints(state, target, rules);
  const after = needPoints(sim.after, target, rules);
  let score = before - after;
  const pros: string[] = [];
  const cons: string[] = [];
  const notEvaluated: string[] = [];

  // Pools ohne Zielwert: mit den Erhaltungs-Gewichten bewerten, damit Life/ES/Mana nie unbewertet bleiben
  for (const d of sim.deltas) {
    const hasGoal = target?.targetStats[d.key as keyof TargetBuild['targetStats']] !== undefined;
    if (d.group === 'core' && ['life', 'energyShield', 'mana'].includes(d.key) && !hasGoal) score += d.delta * (SCORING.retention[d.key] ?? 0);
    if (d.group === 'defense' && d.key === 'movementSpeed') score += d.delta * (SCORING.retention.movementSpeed ?? 0);
    const unit = /Res$/.test(d.key) || d.group !== 'core' ? '%' : '';
    const text = `${d.label} ${d.delta > 0 ? '+' : ''}${d.delta}${d.group === 'core' && !/Res$/.test(d.key) ? '' : unit}${d.provenance === 'estimated' ? ' (geschätzt)' : ''}`;
    if (d.group === 'offense') { notEvaluated.push(text); continue; }
    (d.delta > 0 ? pros : cons).push(text);
  }
  if (notEvaluated.length) notEvaluated.unshift('Offensive Modifikatoren – Wirkung auf den Schaden nicht berechnet:');

  // Anforderungen: nur was durch den Tausch neu verletzt wird, zählt gegen den Kandidaten
  const failedBefore = new Set(simulateSwap(state, slot, state.items.find((i) => i.slot === slot), rules).requirements.filter((r) => !r.ok).map((r) => r.label));
  const newlyFailed = sim.requirements.filter((r) => !r.ok && !failedBefore.has(r.label));
  const fixed = [...failedBefore].filter((l) => sim.requirements.find((r) => r.label === l)?.ok);
  const requirementIssues = newlyFailed.map((r) => `${r.label}: ${r.detail}`);
  for (const l of fixed) pros.unshift(`Behebt: ${l} ist nach dem Tausch erfüllt`);
  const levelBlocked = (candidate.requirements.level ?? 0) > state.level;

  let targetFit: Verdict['targetFit'] = null;
  if (target?.items.some((t) => t.slot === slot)) {
    const b = compareWithTarget(state, target, rules, gd).find((c) => c.slot === slot);
    const a = compareWithTarget(sim.after, target, rules, gd).find((c) => c.slot === slot);
    if (a && b) {
      const total = a.fulfilled.length + a.missingMods.length + a.deviating.length;
      targetFit = { matched: a.fulfilled.length, total, before: b.fulfilled.length, missing: [...a.missingMods.map((m) => m.text), ...a.deviating.map((m) => `${m.text} (aktuell ${m.current}, Ziel ${m.target})`)] };
      score += (a.fulfilled.length - b.fulfilled.length) * (SCORING.targetModMissing / 2);
    }
  }
  score = Math.round(score * 10) / 10;

  let priceNote = 'Kein Preis hinterlegt – Preis-Leistung nicht bewertbar.';
  let overBudget = false;
  if (opts.price) {
    priceNote = `Preis: ${opts.price.amount} ${opts.price.currency}.`;
    if (opts.budgetTotal != null && opts.priceInRef != null) {
      overBudget = opts.priceInRef > opts.budgetTotal;
      priceNote += overBudget ? ` Übersteigt dein Budget (${opts.budgetTotal} ${opts.budgetRef}).` : ` Im Budget (${Math.round((opts.priceInRef / Math.max(opts.budgetTotal, 1e-9)) * 100)} % von ${opts.budgetTotal} ${opts.budgetRef}).`;
      if (score > 0 && opts.priceInRef > 0) priceNote += ` ${de(score / opts.priceInRef)} Bewertungspunkte je ${opts.budgetRef}.`;
    } else if (opts.budgetTotal != null) priceNote += ' Kein Kurs für diese Währung hinterlegt – Abgleich mit dem Budget nicht möglich.';
  }

  let rating: Verdict['rating'];
  let headline: string;
  if (levelBlocked) {
    rating = 'blocked';
    headline = `Erst ab Level ${candidate.requirements.level} tragbar (du bist Level ${state.level}).`;
  } else if (newlyFailed.length) {
    rating = score > SCORING.minScore ? 'conditional' : 'not-recommended';
    headline = rating === 'conditional' ? `Verbessert deinen Bedarf um ${de(score)} Punkte, reißt aber eine neue Lücke: ${newlyFailed.map((r) => r.label).join(', ')}.` : `Reißt eine neue Lücke (${newlyFailed.map((r) => r.label).join(', ')}) ohne ausreichenden Gegenwert.`;
  } else if (score >= SCORING.minScore) {
    rating = overBudget ? 'conditional' : 'recommended';
    headline = overBudget ? `Klare Verbesserung (${de(score)} Punkte), liegt aber über deinem Budget.` : `Klare Verbesserung: baut ${de(score)} Punkte offenen Bedarf ab.`;
  } else if (score <= -SCORING.minScore) {
    rating = 'not-recommended';
    headline = `Verschlechterung: ${Math.abs(score)} Punkte zusätzlicher Bedarf.`;
  } else {
    rating = 'neutral';
    headline = 'Kein messbarer Vorteil gegenüber dem aktuellen Item in den bewerteten Werten.';
  }
  if (notEvaluated.length && rating !== 'blocked') headline += ' Offensive Unterschiede sind nicht eingerechnet.';

  return { sim, verdict: { rating, ratingLabel: RATING_LABEL[rating], score, headline, pros, cons, requirementIssues, targetFit, priceNote, notEvaluated } };
}
