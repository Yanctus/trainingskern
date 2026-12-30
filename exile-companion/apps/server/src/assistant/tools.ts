// Werkzeuge des Assistenten. Jedes Werkzeug ruft die deterministische Fachlogik auf und liefert
//  – ein kompaktes Ergebnis für das Sprachmodell (bzw. den lokalen Assistenten) und
//  – optional eine „Karte“, die die Oberfläche direkt aus den berechneten Daten rendert.
// Der Assistent rechnet nie selbst und ändert keine gespeicherte Ausrüstung: Änderungen werden nur vorgeschlagen.
import * as C from '@exile/core';
import type Anthropic from '@anthropic-ai/sdk';
import * as R from '../repo.ts';
import * as S from '../services.ts';

export interface Card { type: 'recommendations' | 'evaluation' | 'tradeFilter' | 'leveling' | 'farming' | 'budget' | 'pendingAction' | 'skills' | 'overview' | 'passives'; title: string; data: any; link?: string }
export interface ToolOutcome { result: unknown; card?: Card }
interface ToolDef { name: string; description: string; input_schema: Anthropic.Tool.InputSchema; run: (characterId: string, input: any) => ToolOutcome }

const recBrief = (r: C.UpgradeRecommendation & { status?: string }) => ({
  id: r.id, slot: r.slotLabel, title: r.title, priority: r.priority, score: r.score, status: r.status ?? 'open', reasons: r.reasons,
  search_profile: r.profile.map((p) => `${p.text}${p.essential ? ' (zwingend)' : ''}`),
  expected_minimum: r.expected.map((d) => `${d.label} ${d.delta > 0 ? '+' : ''}${d.delta} (${d.provenance === 'calculated' ? 'berechnet' : 'geschätzt'})`),
  search_keeps: r.keeps ?? [], downsides: r.downsides, still_open: r.stillOpen, not_calculated: r.unknowns, required_level: r.requiredLevel, cost: r.cost.note,
});
const itemBrief = (i: C.Item) => ({ slot: i.slot ? C.slotLabel(i.slot) : undefined, name: i.name, base: i.baseType, rarity: i.rarity, item_level: i.itemLevel, requirements: i.requirements, properties: i.props, mods: i.mods.map((m) => `${m.text}${m.kind !== 'explicit' ? ` (${m.kind})` : ''}${m.tier ? ` [Stufe ${m.tier.rank}/${m.tier.of}]` : ''}`), purchase_price: i.purchasePrice });
const evalBrief = (e: ReturnType<typeof S.evaluate>) => ({
  slot: e.slotLabel, current: e.current ? itemBrief(e.current) : null, candidate: itemBrief(e.candidate), verdict: e.verdict.ratingLabel, score: e.verdict.score, headline: e.verdict.headline,
  stat_changes: e.deltas.map((d) => `${d.label} ${d.delta > 0 ? '+' : ''}${d.delta} (${d.provenance === 'calculated' ? 'berechnet' : d.provenance === 'estimated' ? 'geschätzt' : d.provenance})`),
  requirements_after_swap: e.requirements.map((r) => `${r.ok ? 'ok' : 'NICHT ERFÜLLT'} – ${r.label}: ${r.detail}`), target_fit: e.verdict.targetFit, price: e.verdict.priceNote, damage: e.dps.note,
});

export const TOOLS: ToolDef[] = [
  {
    name: 'get_overview',
    description: 'Liefert den aktuellen Charakter: Klasse, Level, Werte, Resistenzen mit fehlenden Prozentpunkten, Attribut-Anforderungen, Spirit-Bilanz, offene Bedarfe und Build-Fortschritt je Kategorie. Zuerst aufrufen, wenn nach Defensive, Resistenzen, Spirit, Attributen oder Endgame-Bereitschaft (z. B. „kann ich T15 laufen?“) gefragt wird.',
    input_schema: { type: 'object', properties: {}, additionalProperties: false },
    run: (id) => {
      const a = S.analysis(id);
      return {
        result: {
          character: { name: a.meta.name, class: a.state.className, ascendancy: a.state.ascendancy, level: a.state.level, league: a.league, demo: a.meta.isDemo, target_build: a.target?.build.name ?? null, target_level: a.meta.targetLevel },
          stats: Object.fromEntries(Object.entries(a.state.stats).map(([k, v]) => [C.STAT_LABELS[k as C.CoreStat], v.value === null ? 'unbekannt' : v.value])),
          resistances: a.derived.resistances.map((r) => ({ name: r.label, total: r.total, cap: r.cap, missing_to_cap: r.missing, overcap: r.overcap })),
          attributes: a.derived.attributes.map((x) => ({ name: x.label, current: x.current, required: x.required, missing: x.missing, highest_requirement_from: x.driver })),
          spirit: a.derived.spirit,
          open_needs: a.optimizer.needs.map((n) => ({ what: n.label, gap: `${(Math.round(n.gap * 10) / 10).toLocaleString('de-DE')}${n.unit}`, blocker: n.blocker, why: n.reason })),
          progress: a.progress.map((p) => ({ category: p.label, met: p.met, of: p.total, not_evaluable: p.unknown, open: p.criteria.filter((c) => c.met === false).map((c) => `${c.label}: ${c.detail}`) })),
          damage: 'DPS wird von der App nicht berechnet.',
        },
        card: { type: 'overview', title: 'Charakterstand', data: { resistances: a.derived.resistances, spirit: a.derived.spirit, attributes: a.derived.attributes }, link: '/' },
      };
    },
  },
  {
    name: 'get_recommendations',
    description: 'Liefert die priorisierten Upgrade-Empfehlungen des Gear-Optimizers (Begründung, Such-Profil, erwartete Mindestverbesserung, Nachteile, was nicht berechnet ist). Für „Was sollte ich als Nächstes verbessern?“ oder „Welches Upgrade lohnt sich?“.',
    input_schema: { type: 'object', properties: { limit: { type: 'integer', description: 'Anzahl, Standard 3' }, slot: { type: 'string', description: 'optional: nur dieser Slot, z. B. gloves, ring1' } }, additionalProperties: false },
    run: (id, input) => {
      const a = S.analysis(id);
      let recs = a.optimizer.recommendations.filter((r) => r.status === 'open');
      if (input?.slot) recs = recs.filter((r) => r.slot === input.slot);
      recs = recs.slice(0, Math.min(8, Math.max(1, input?.limit ?? 3)));
      return { result: { recommendations: recs.map(recBrief), slots_without_recommendation: a.optimizer.skipped, scoring_model: a.optimizer.scoring }, card: { type: 'recommendations', title: 'Upgrade-Empfehlungen', data: recs, link: '/optimizer' } };
    },
  },
  {
    name: 'get_equipment',
    description: 'Liefert die ausgerüsteten Items (alle oder ein Slot) mit Modifikatoren, Stufen und dem Beitrag jedes Items zu den Charakterwerten. Für Fragen zu einzelnen Items oder zum Vergleich zweier ausgerüsteter Items (z. B. beider Ringe).',
    input_schema: { type: 'object', properties: { slot: { type: 'string', description: 'optional, z. B. ring1, ring2, gloves, body, amulet, weapon1' } }, additionalProperties: false },
    run: (id, input) => {
      const a = S.analysis(id);
      const items = a.state.items.filter((i) => !input?.slot || i.slot === input.slot);
      return { result: { items: items.map((i) => ({ ...itemBrief(i), contribution_if_removed: (a.derived.itemImpact[i.slot ?? ''] ?? []).map((d) => `${d.label} ${d.delta > 0 ? '+' : ''}${d.delta}`) })), empty_slots: C.EQUIP_SLOTS.filter((s) => !a.state.items.some((i) => i.slot === s)).map((s) => C.slotLabel(s)) } };
    },
  },
  {
    name: 'evaluate_item',
    description: 'Simuliert ein Item (als Text aus dem Spiel, Strg+C) gegen das ausgerüstete Item im passenden Slot: alle Wertänderungen, erfüllte Anforderungen, Passung zum Ziel-Build und eine Kaufempfehlung. Ändert nichts an der gespeicherten Ausrüstung.',
    input_schema: { type: 'object', properties: { item_text: { type: 'string' }, slot: { type: 'string', description: 'optional; sonst wird der Slot aus der Item-Art bestimmt' }, price_amount: { type: 'number' }, price_currency: { type: 'string', description: 'divine, exalted oder chaos' }, save_as_candidate: { type: 'boolean', description: 'Kandidat in der Vergleichsliste speichern' } }, required: ['item_text'], additionalProperties: false },
    run: (id, input) => {
      const item = S.parseItem(String(input.item_text));
      const c = S.ctx(id);
      const slot = (input.slot as C.SlotId) ?? S.slotsFor(item, c.state)[0];
      if (!slot) return { result: { error: 'Für dieses Item konnte kein Slot bestimmt werden.' } };
      const price = typeof input.price_amount === 'number' ? { amount: input.price_amount, currency: String(input.price_currency ?? 'divine').toLowerCase() } : null;
      const e = S.evaluate(id, slot, item, price);
      if (input.save_as_candidate) R.addCandidate(id, slot, item, price, 'vom Assistenten gespeichert');
      return { result: evalBrief(e), card: { type: 'evaluation', title: `Vergleich: ${e.slotLabel}`, data: e, link: '/vergleich' } };
    },
  },
  {
    name: 'compare_candidates',
    description: 'Vergleicht alle in der Vergleichsliste gespeicherten Kandidaten (optional für einen Slot) mit der Ausrüstung und nennt den besten.',
    input_schema: { type: 'object', properties: { slot: { type: 'string' } }, additionalProperties: false },
    run: (id, input) => {
      const r = S.compareCandidates(id, input?.slot);
      return { result: { candidates: r.results.map((x) => ({ candidate_id: x.candidateId, ...evalBrief(x) })), best_candidate_id: r.bestId }, card: r.results.length ? { type: 'evaluation', title: 'Kandidaten-Vergleich', data: r.results.find((x) => x.candidateId === (r.bestId ?? r.ranking[0])), link: '/vergleich' } : undefined };
    },
  },
  {
    name: 'build_trade_search',
    description: 'Erstellt aus einem frei formulierten Suchwunsch (z. B. „bessere Handschuhe für maximal 10 Divine“, „Breach Tablets mit XP-Bonus“) einen vollständigen Filter für die offizielle Handelsseite – abgestimmt auf Charakter, Level, fehlende Werte und Budget. Es werden keine Angebote abgerufen.',
    input_schema: { type: 'object', properties: { request: { type: 'string', description: 'Suchwunsch in den Worten des Benutzers' } }, required: ['request'], additionalProperties: false },
    run: (id, input) => {
      const t = S.interpretTrade(id, String(input.request));
      return {
        result: { understood: t.intent.understood, not_understood: t.intent.unknown, explanation: t.explanation, filter: t.sections, deep_link_available: !!t.link.deepUrl, note: 'Die App ruft keine Angebote ab. Der Benutzer öffnet die Suche selbst über die Karte im Chat oder die Seite Trade-Suche.' },
        card: { type: 'tradeFilter', title: 'Vorbereitete Trade-Suche', data: { request: input.request, ...t }, link: '/trade' },
      };
    },
  },
  {
    name: 'get_skill_analysis',
    description: 'Prüft Skills und Support Gems gegen Ziel-Build und Anforderungen: fehlende Supports, nicht erfüllte Level-/Attribut-Anforderungen, Spirit-Reservierung, falsche Weapon-Set-Zuordnung, Synergie-Hinweise.',
    input_schema: { type: 'object', properties: {}, additionalProperties: false },
    run: (id) => {
      const a = S.analysis(id);
      return {
        result: { skills: a.state.skills.map((s) => ({ name: s.name, level: s.level, enabled: s.enabled, spirit: s.spiritCost, weapon_set: s.weaponSet, supports: s.supports.map((g) => g.name), support_slots: s.supportSlots })), spirit: a.derived.spirit, issues: a.skillIssues.map((i) => ({ kind: i.kind, skill: i.skill, severity: i.severity, problem: i.text, todo: i.todo })) },
        card: { type: 'skills', title: 'Skills & Support Gems', data: a.skillIssues, link: '/skills' },
      };
    },
  },
  {
    name: 'get_passive_plan',
    description: 'Passive Tree: vergleicht die vergebenen Punkte mit dem Ziel-Build (je Etappe) und liefert die nächsten Punkte in einer vergebbaren Reihenfolge. Die Reihenfolge ist aus den Verbindungen im Baum berechnet – sie stammt nicht aus dem Guide und bewertet keine Stärke.',
    input_schema: { type: 'object', properties: {}, additionalProperties: false },
    run: (id) => {
      const p = S.analysis(id).passives;
      if (!p) return { result: { available: false, reason: 'Kein Ziel-Build mit Passive Tree hinterlegt. Ein Path-of-Building-Code oder Build-Link bringt den Baum mit.' } };
      const groups = C.groupSteps(p.next).slice(0, 6).map((g) => ({ goal: g.goal?.name ?? null, kind: g.goal ? C.NODE_KIND_LABEL[g.goal.kind] : null, connected: g.connected, points: g.steps.length, path: g.steps.map((s) => s.name), effect: g.steps.at(-1)?.stats ?? [] }));
      return {
        result: { available: true, tree_version: p.treeVersion, stages: p.stages, current_stage: p.stageIndex >= 0 ? p.stages[p.stageIndex]!.title : null, open_points_in_stage: p.next.length, next_goals: groups, points_not_in_target: p.extra.length, notes: p.notes, order_basis: 'Aus den Verbindungen im Baum berechnet; nicht aus dem Guide abgelesen und keine Bewertung der Stärke.' },
        card: { type: 'passives', title: 'Nächste Punkte im Passive Tree', data: { stage: p.stageIndex >= 0 ? p.stages[p.stageIndex] : null, groups }, link: '/passive-tree' },
      };
    },
  },
  {
    name: 'get_leveling_plan',
    description: 'Erstellt den Leveling-Plan: empfohlener Waystone-Tier mit XP-Multiplikator, Tablet-Setup nach verfügbaren Slots, gewünschte Modifikatoren, Atlas-Hinweise und auf den Build zugeschnittene Warnungen vor gefährlichen Waystone-Modifikatoren.',
    input_schema: { type: 'object', properties: { target_level: { type: 'integer' } }, additionalProperties: false },
    run: (id, input) => {
      const { plan } = S.leveling(id, input?.target_level);
      return {
        result: {
          level: plan.currentLevel, target_level: plan.targetLevel, recommended_tier: plan.recommendedTier, highest_tier_without_xp_penalty: plan.bestXpTier, reasons: plan.tierReasons,
          waystone: { tier: plan.waystone.tier, modifiers: plan.waystone.modCount, tablet_slots: plan.waystone.tabletSlots },
          tablets: plan.tablets.map((t) => ({ slot: t.slot, tablet: t.name, why: t.why })), modifiers: plan.modifiers, warnings: plan.warnings.filter((w) => w.severity !== 'low'), atlas: plan.atlas, notes: plan.notes,
          rule_status: plan.ruleStatus.filter((r) => r.status !== 'confirmed'),
        },
        card: { type: 'leveling', title: `Leveling-Plan bis Level ${plan.targetLevel}`, data: plan, link: '/leveling' },
      };
    },
  },
  {
    name: 'get_farming_strategy',
    description: 'Liefert eine Farming-Strategie mit Waystones, Tablets, Atlas-Hinweisen, Risiken und Trade-Filtern. Typen: xp, divine, currency, breach, abyss, delirium, ritual, expedition, boss, waystone.',
    input_schema: { type: 'object', properties: { type: { type: 'string', enum: ['xp', 'divine', 'currency', 'breach', 'abyss', 'delirium', 'ritual', 'expedition', 'boss', 'waystone'] } }, required: ['type'], additionalProperties: false },
    run: (id, input) => {
      const s = S.farming(id).strategies.find((x) => x.type === input.type);
      if (!s) return { result: { error: 'Unbekannter Strategie-Typ.' } };
      return {
        result: { name: s.name, goal: s.goal, basis: s.basis, recommended_level: s.recommendedLevel, level_ok: s.meetsLevel, difficulty: `${s.difficulty} – ${s.difficultyWhy}`, waystones: `Tier ${s.waystone.tierMin}–${s.waystone.tierMax} (Area Level ${s.waystone.areaLevel})`, tablets: s.tablets.map((t) => ({ slot: t.slot, tablet: t.name, unlocked: t.unlocked, wanted_mods: t.mods.map((m) => m.text) })), atlas: s.atlas, investment: s.investment, risks: s.risks, build_warnings: s.warnings },
        card: { type: 'farming', title: s.name, data: s, link: '/farming' },
      };
    },
  },
  {
    name: 'plan_budget',
    description: 'Verteilt das hinterlegte Budget (oder einen Höchstbetrag) auf die besten Upgrades. Für „Welches Upgrade lohnt sich für maximal 20 Divine?“. Preise seltener Items sind nicht bekannt – geplant wird mit Obergrenzen je Upgrade.',
    input_schema: { type: 'object', properties: { max_amount: { type: 'number', description: 'Höchstbetrag in der Referenzwährung (Standard: gesamtes Budget)' } }, additionalProperties: false },
    run: (id, input) => {
      const b = S.budgetPlan(id, { maxAmount: typeof input?.max_amount === 'number' ? input.max_amount : undefined });
      return {
        result: { reference_currency: b.ref, planned_amount: b.planned, budget_total: b.total.total, exceeds_holdings: b.planned > b.total.total, not_converted: b.total.unconverted, rates: b.rates.map((r) => `1 ${r.currency} = ${r.value} ${r.ref} (${r.source}, ${r.fetchedAt})`), plan: b.plan.entries.map((e) => ({ upgrade: e.title, included: e.included, amount: e.amount, basis: e.basis === 'user' ? 'Preisannahme des Benutzers' : 'Obergrenze', why: e.reason })), explanation: b.plan.explanation, remaining: b.plan.remaining },
        card: { type: 'budget', title: 'Budget-Plan', data: b.plan, link: '/budget' },
      };
    },
  },
  {
    name: 'propose_equipment_change',
    description: 'Schlägt vor, ein Item (als Text) in einem Slot auszurüsten. Die gespeicherte Ausrüstung ändert sich NICHT – der Benutzer muss den Vorschlag in der App bestätigen.',
    input_schema: { type: 'object', properties: { item_text: { type: 'string' }, slot: { type: 'string' }, reason: { type: 'string' } }, required: ['item_text', 'reason'], additionalProperties: false },
    run: (id, input) => {
      const item = S.parseItem(String(input.item_text));
      const c = S.ctx(id);
      const slot = (input.slot as C.SlotId) ?? S.slotsFor(item, c.state)[0];
      if (!slot) return { result: { error: 'Für dieses Item konnte kein Slot bestimmt werden.' } };
      const e = S.evaluate(id, slot, item, null);
      const action = R.addPendingAction(id, 'equip', `${C.slotLabel(slot)}: „${item.name || item.baseType}“ ausrüsten`, { slot, item, reason: String(input.reason), verdict: e.verdict.headline });
      return { result: { status: 'wartet auf Bestätigung durch den Benutzer', action_id: action.id, evaluation: evalBrief(e) }, card: { type: 'pendingAction', title: 'Änderung wartet auf deine Bestätigung', data: { action, evaluation: e } } };
    },
  },
];

export function runTool(characterId: string, name: string, input: unknown): ToolOutcome {
  const tool = TOOLS.find((t) => t.name === name);
  if (!tool) return { result: { error: `Unbekanntes Werkzeug: ${name}` } };
  try {
    return tool.run(characterId, input ?? {});
  } catch (e: any) {
    return { result: { error: e?.message ?? 'Fehler bei der Berechnung' } };
  }
}
