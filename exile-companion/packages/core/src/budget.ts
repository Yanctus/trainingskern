// Budget-Manager: Umrechnung der hinterlegten Currency und Verteilung auf mehrere Upgrades.
// Preise seltener Items sind nicht bekannt – geplant wird mit Preisannahmen des Benutzers oder mit Obergrenzen.
import type { UpgradeRecommendation } from './optimizer.ts';
import type { CurrencyHolding, CurrencyRate } from './types.ts';

export interface BudgetTotal {
  ref: string;
  total: number;
  lines: { currency: string; amount: number; rate: number | null; value: number | null; source?: string; fetchedAt?: string }[];
  /** Währungen ohne Kurs – nicht eingerechnet. */
  unconverted: string[];
}

export function budgetTotal(holdings: CurrencyHolding[], rates: CurrencyRate[], ref = 'divine'): BudgetTotal {
  const lines: BudgetTotal['lines'] = [];
  const unconverted: string[] = [];
  let total = 0;
  for (const h of holdings) {
    if (!h.amount) continue;
    if (h.currency === ref) {
      lines.push({ currency: h.currency, amount: h.amount, rate: 1, value: h.amount });
      total += h.amount;
      continue;
    }
    const r = rates.find((x) => x.currency === h.currency && x.ref === ref);
    if (!r || !(r.value > 0)) {
      lines.push({ currency: h.currency, amount: h.amount, rate: null, value: null });
      unconverted.push(h.currency);
      continue;
    }
    const value = h.amount * r.value;
    lines.push({ currency: h.currency, amount: h.amount, rate: r.value, value, source: r.source, fetchedAt: r.fetchedAt });
    total += value;
  }
  return { ref, total: Math.round(total * 100) / 100, lines, unconverted };
}

export interface BudgetPlanEntry {
  recommendationId: string;
  slot: string;
  slotLabel: string;
  title: string;
  priority: UpgradeRecommendation['priority'];
  score: number;
  included: boolean;
  /** Eingeplanter Betrag in der Referenzwährung. */
  amount: number;
  basis: 'user' | 'cap';
  reason: string;
}

export interface BudgetPlan {
  ref: string;
  total: number;
  reserve: number;
  spendable: number;
  planned: number;
  remaining: number;
  entries: BudgetPlanEntry[];
  explanation: string[];
}

export interface BudgetOptions {
  /** Anteil, der nicht verplant wird (0–0.9). */
  reserveShare?: number;
  /** Preisannahmen des Benutzers je Slot (Referenzwährung). */
  priceAssumptions?: Record<string, number>;
  /** Maximaler Anteil eines einzelnen Upgrades am verfügbaren Betrag, wenn mehrere anstehen. */
  maxSingleShare?: number;
  includeLow?: boolean;
}

/**
 * Verteilt das Budget auf mehrere Upgrades.
 *  1. Upgrades mit Preisannahme: beste Kombination nach Bewertungspunkten (exakte Auswahl, 0/1-Rucksack).
 *  2. Restbetrag: Obergrenzen für die übrigen Upgrades, proportional zur Bewertung, gedeckelt je Upgrade.
 */
export function planBudget(recs: UpgradeRecommendation[], total: number, ref: string, opts: BudgetOptions = {}): BudgetPlan {
  const reserveShare = Math.min(0.9, Math.max(0, opts.reserveShare ?? 0.1));
  const maxSingle = opts.maxSingleShare ?? 0.5;
  const prices = opts.priceAssumptions ?? {};
  const reserve = Math.round(total * reserveShare * 100) / 100;
  const spendable = Math.max(0, total - reserve);
  const explanation: string[] = [];
  const cands = recs.filter((r) => r.kind !== 'transition' || r.profile.length > 0).filter((r) => opts.includeLow || r.priority !== 'low' || recs.length <= 3);
  const priced = cands.filter((r) => prices[r.slot] !== undefined && prices[r.slot]! > 0);
  const unpriced = cands.filter((r) => !priced.includes(r));
  const entries: BudgetPlanEntry[] = [];

  // 1) exakte Auswahl der Upgrades mit Preisannahme
  let bestMask = 0;
  let bestScore = -1;
  let bestCost = 0;
  const n = Math.min(priced.length, 16);
  for (let mask = 0; mask < 1 << n; mask++) {
    let cost = 0;
    let score = 0;
    for (let i = 0; i < n; i++) if (mask & (1 << i)) { cost += prices[priced[i]!.slot]!; score += Math.max(0.1, priced[i]!.score) + (priced[i]!.priority === 'critical' ? 1000 : 0); }
    if (cost <= spendable + 1e-9 && (score > bestScore || (score === bestScore && cost < bestCost))) { bestMask = mask; bestScore = score; bestCost = cost; }
  }
  priced.slice(0, n).forEach((r, i) => {
    const included = !!(bestMask & (1 << i));
    entries.push({
      recommendationId: r.id, slot: r.slot, slotLabel: r.slotLabel, title: r.title, priority: r.priority, score: r.score, included,
      amount: prices[r.slot]!, basis: 'user',
      reason: included ? 'Preisannahme passt ins Budget und gehört zur Kombination mit der höchsten Gesamtbewertung.' : 'Mit dieser Preisannahme passt das Upgrade nicht in die beste Kombination.',
    });
  });
  if (priced.length) explanation.push(`${priced.length} Upgrade(s) mit Preisannahme: gewählt wurde die Kombination mit der höchsten Punktesumme innerhalb von ${fmt(spendable)} ${ref}.`);

  // 2) Obergrenzen für Upgrades ohne Preis
  let left = spendable - bestCost;
  const scoreSum = unpriced.reduce((s, r) => s + Math.max(1, r.score), 0);
  const capLimit = unpriced.length > 1 ? spendable * maxSingle : spendable;
  for (const r of unpriced) {
    const share = scoreSum > 0 ? Math.max(1, r.score) / scoreSum : 0;
    const amount = round(Math.min(capLimit, left * share));
    entries.push({
      recommendationId: r.id, slot: r.slot, slotLabel: r.slotLabel, title: r.title, priority: r.priority, score: r.score, included: amount > 0,
      amount, basis: 'cap',
      reason: amount > 0 ? `Obergrenze = ${Math.round(share * 100)} % des freien Betrags (Anteil an den Bewertungspunkten)${amount === round(capLimit) && unpriced.length > 1 ? `, gedeckelt auf ${Math.round(maxSingle * 100)} % je Upgrade` : ''}.` : 'Kein Budget mehr frei.',
    });
  }
  if (unpriced.length) explanation.push(`${unpriced.length} Upgrade(s) ohne Preisannahme erhalten eine Obergrenze proportional zu ihrer Bewertung. Die Obergrenze wird als Maximalpreis in den Trade-Filter übernommen – sie ist keine Preisschätzung.`);
  const planned = round(entries.filter((e) => e.included).reduce((s, e) => s + e.amount, 0));
  left = round(spendable - planned);
  explanation.push(`Reserve: ${Math.round(reserveShare * 100)} % (${fmt(reserve)} ${ref}) bleiben unverplant.`);
  if (!cands.length) explanation.push('Aktuell liegen keine Upgrade-Empfehlungen vor, die Budget benötigen.');
  const order = { critical: 0, high: 1, medium: 2, low: 3 } as const;
  entries.sort((a, b) => Number(b.included) - Number(a.included) || order[a.priority] - order[b.priority] || b.score - a.score);
  return { ref, total, reserve, spendable: round(spendable), planned, remaining: left, entries, explanation };
}

const round = (n: number) => Math.round(n * 100) / 100;
const fmt = (n: number) => (Math.round(n * 100) / 100).toLocaleString('de-DE');
