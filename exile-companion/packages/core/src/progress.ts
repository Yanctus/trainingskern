// Build-Fortschritt und Soll/Ist-Vergleich mit dem Ziel-Build. Jede Bewertung ist eine Liste prüfbarer
// Kriterien („erfüllt / nicht erfüllt / nicht bewertbar“) – keine frei geschätzten Prozentwerte.
import type { GameData } from './gamedata.ts';
import { newId } from './itemParser.ts';
import { OFFENSE_KEYS, effectsOf, isLocalMod } from './modtext.ts';
import type { UpgradeRecommendation } from './optimizer.ts';
import { analyzeSkills, type SkillIssue } from './skills.ts';
import { attributeNeeds, resistances, simulateSwap, spiritInfo, type StatDelta } from './stats.ts';
import { EQUIP_SLOTS, STAT_LABELS, slotLabel, type CharacterState, type GameRules, type Item, type ItemMod, type TargetBuild, type TargetItem } from './types.ts';

export interface Criterion {
  label: string;
  /** null = nicht bewertbar (Daten fehlen). */
  met: boolean | null;
  detail: string;
}
export interface ProgressCategory {
  id: string;
  label: string;
  criteria: Criterion[];
  met: number;
  total: number;
  unknown: number;
  status: 'complete' | 'partial' | 'open' | 'not-evaluable';
  note?: string;
}

function category(id: string, label: string, criteria: Criterion[], note?: string): ProgressCategory {
  const evaluable = criteria.filter((c) => c.met !== null);
  const met = evaluable.filter((c) => c.met).length;
  const total = evaluable.length;
  return {
    id, label, criteria, met, total, unknown: criteria.length - total, note,
    status: total === 0 ? 'not-evaluable' : met === total ? 'complete' : met === 0 ? 'open' : 'partial',
  };
}

const norm = (s: string) => s.toLowerCase().replace(/ support$/, '').trim();

// ------------------------------------------------------------------ Slot-Vergleich
export interface SlotComparison {
  slot: string;
  slotLabel: string;
  current?: Item;
  target?: TargetItem;
  status: 'match' | 'partial' | 'different' | 'missing' | 'no-target';
  missingMods: { text: string; min?: number }[];
  deviating: { text: string; current: number; target: number }[];
  fulfilled: { text: string }[];
  improvements: StatDelta[];
  requiredLevel?: number;
  usableNow: boolean;
  /** Empfehlung für ein Übergangsitem, wenn das Ziel-Item noch nicht tragbar ist. */
  transitionHint?: string;
  cost: string;
}

function targetAsItem(t: TargetItem, category: Item['category']): Item {
  const mods: ItemMod[] = t.mods.map((m) => ({ kind: 'explicit', text: m.text, template: m.template, values: m.min !== undefined ? [m.min] : [] }));
  return { id: newId('tgt'), slot: t.slot, name: t.name ?? '', baseType: t.baseType ?? '', category, rarity: t.rarity ?? 'rare', requirements: { level: t.requiredLevel }, props: { ...(t.props ?? {}) }, mods, origin: 'manual' };
}

export function compareWithTarget(state: CharacterState, target: TargetBuild, rules: GameRules, gd: GameData): SlotComparison[] {
  const slots = new Set<string>([...EQUIP_SLOTS, ...state.items.map((i) => i.slot!).filter(Boolean), ...target.items.map((t) => t.slot)]);
  const out: SlotComparison[] = [];
  for (const slot of slots) {
    const current = state.items.find((i) => i.slot === slot);
    const t = target.items.find((x) => x.slot === slot);
    if (!current && !t) continue;
    if (!t) { out.push({ slot, slotLabel: slotLabel(slot), current, status: 'no-target', missingMods: [], deviating: [], fulfilled: [], improvements: [], usableNow: true, cost: '–' }); continue; }
    const missingMods: SlotComparison['missingMods'] = [];
    const deviating: SlotComparison['deviating'] = [];
    const fulfilled: SlotComparison['fulfilled'] = [];
    for (const tm of t.mods) {
      const cur = current?.mods.filter((m) => m.template === tm.template) ?? [];
      if (!cur.length) { missingMods.push({ text: tm.text, min: tm.min }); continue; }
      const curVal = cur.reduce((s, m) => s + (m.values[0] ?? 0), 0);
      if (tm.min !== undefined && curVal < tm.min) deviating.push({ text: tm.text, current: curVal, target: tm.min });
      else fulfilled.push({ text: tm.text });
    }
    const cat = current?.category ?? gd.categoryOfBase(gd.findBase(t.baseType)) ?? 'other';
    const sim = simulateSwap(state, slot as any, targetAsItem(t, cat), rules);
    const usableNow = (t.requiredLevel ?? 0) <= state.level;
    const sameUnique = t.rarity === 'unique' && !!current && current.name === t.name;
    const status: SlotComparison['status'] = !current ? 'missing'
      : sameUnique || (t.mods.length > 0 && missingMods.length === 0 && deviating.length === 0) ? 'match'
      : fulfilled.length > 0 ? 'partial' : 'different';
    out.push({
      slot, slotLabel: slotLabel(slot), current, target: t, status, missingMods, deviating, fulfilled,
      improvements: status === 'match' ? [] : sim.deltas.filter((d) => d.delta !== 0).map((d) => ({ ...d, provenance: d.provenance === 'calculated' ? 'estimated' as const : d.provenance, note: 'gegenüber dem Ziel-Item mit den im Ziel-Build hinterlegten Werten' })),
      requiredLevel: t.requiredLevel, usableNow,
      transitionHint: usableNow ? undefined : `Ziel-Item erst ab Level ${t.requiredLevel} tragbar (Charakter: Level ${state.level}). Bis dahin ein günstiges Übergangsitem mit den wichtigsten fehlenden Werten nutzen – der Gear-Optimizer erstellt dafür einen Filter mit Required Level ≤ ${state.level}.`,
      cost: 'unbekannt – keine Marktdaten für dieses Item hinterlegt',
    });
  }
  return out;
}

// ------------------------------------------------------------------ Fortschritt
export function buildProgress(state: CharacterState, target: TargetBuild | undefined, rules: GameRules, gd: GameData): ProgressCategory[] {
  const cats: ProgressCategory[] = [];
  const fixedGear = ['weapon1', 'helmet', 'body', 'gloves', 'boots', 'belt', 'amulet', 'ring1', 'ring2'];

  // Equipment
  if (target?.items.length) {
    const cmp = compareWithTarget(state, target, rules, gd).filter((c) => c.target);
    cats.push(category('equipment', 'Equipment', cmp.map((c) => ({
      label: c.slotLabel,
      met: c.status === 'match',
      detail: c.status === 'match' ? `entspricht dem Ziel-Item${c.target!.name ? ` „${c.target!.name}“` : ''}`
        : c.status === 'missing' ? 'Slot leer'
        : `${c.fulfilled.length} von ${c.target!.mods.length} Ziel-Modifikatoren erfüllt${c.missingMods.length ? `, es fehlen: ${c.missingMods.map((m) => m.text).join('; ')}` : ''}`,
    }))));
  } else {
    cats.push(category('equipment', 'Equipment', fixedGear.map((s) => {
      const it = state.items.find((i) => i.slot === s);
      return { label: slotLabel(s), met: !!it, detail: it ? it.name || it.baseType : 'Slot leer' };
    }), 'Ohne Ziel-Build wird nur geprüft, ob die Slots belegt sind.'));
  }

  // Schaden
  {
    const crit: Criterion[] = [];
    for (const ts of target?.targetCustomStats?.filter((s) => s.category === 'offense') ?? []) {
      const cur = state.customStats.find((s) => s.key === ts.key);
      crit.push({ label: ts.label, met: cur ? cur.value >= ts.value : null, detail: cur ? `${cur.value.toLocaleString('de-DE')} / Ziel ${ts.value.toLocaleString('de-DE')}` : `Ziel ${ts.value.toLocaleString('de-DE')} – aktueller Wert nicht hinterlegt` });
    }
    for (const t of target?.items ?? []) {
      const cat = state.items.find((i) => i.slot === t.slot)?.category ?? 'other';
      for (const tm of t.mods) {
        const eff = effectsOf(tm.template, [tm.min ?? 1], cat === 'other' ? 'ring' : cat);
        if (!eff.some((e) => OFFENSE_KEYS.includes(e.key)) && !(cat === 'weapon' && isLocalMod(tm.template, 'weapon'))) continue;
        const cur = state.items.find((i) => i.slot === t.slot)?.mods.filter((m) => m.template === tm.template).reduce((s, m) => s + (m.values[0] ?? 0), 0) ?? 0;
        crit.push({ label: `${slotLabel(t.slot)}: ${tm.text}`, met: cur >= (tm.min ?? 1), detail: cur ? `aktuell ${cur}` : 'fehlt' });
      }
    }
    cats.push(category('damage', 'Schaden', crit, crit.length ? 'Bewertet werden hinterlegte Zielwerte (z. B. aus PoB) und offensive Ziel-Modifikatoren. Es wird kein DPS berechnet.' : 'Nicht bewertbar: Es sind weder Schadens-Zielwerte noch offensive Ziel-Modifikatoren hinterlegt.'));
  }

  // Defensive
  {
    const crit: Criterion[] = [];
    for (const k of ['life', 'energyShield', 'armour', 'evasion', 'mana'] as const) {
      const goal = target?.targetStats[k];
      if (goal === undefined || goal <= 0) continue;
      const cur = state.stats[k]?.value;
      crit.push({ label: STAT_LABELS[k], met: cur === null || cur === undefined ? null : cur >= goal, detail: cur === null || cur === undefined ? `Ziel ${goal} – aktueller Wert unbekannt` : `${cur} / ${goal}` });
    }
    cats.push(category('defense', 'Defensive', crit, crit.length ? undefined : 'Nicht bewertbar: Im Ziel-Build sind keine Defensiv-Zielwerte hinterlegt.'));
  }

  // Resistenzen
  cats.push(category('resistances', 'Resistenzen', resistances(state, rules).filter((r) => r.key !== 'chaosRes' || target?.targetStats.chaosRes !== undefined).map((r) => {
    if (r.key === 'chaosRes') {
      const goal = Math.min(target!.targetStats.chaosRes!, r.cap);
      return { label: r.label, met: r.total === null ? null : r.total >= goal, detail: r.total === null ? 'Wert unbekannt' : `${r.total}% / Ziel ${goal}%` };
    }
    return { label: r.label, met: r.total === null ? null : r.missing === 0, detail: r.total === null ? 'Wert unbekannt' : `${r.total}% / Cap ${r.cap}%` };
  })));

  // Attribute
  cats.push(category('attributes', 'Attribute', attributeNeeds(state, target?.skills ?? []).map((a) => ({
    label: a.label, met: a.current === null ? null : a.missing === 0,
    detail: a.required === 0 ? 'keine Anforderung' : a.current === null ? `benötigt ${a.required} – Wert unbekannt` : `${a.current} / ${a.required} (${a.driver})`,
  }))));

  // Spirit
  {
    const sp = spiritInfo(state);
    const spT = target ? spiritInfo(state, target.skills.filter((s) => s.enabled && !state.skills.some((c) => norm(c.name) === norm(s.name)))) : undefined;
    const crit: Criterion[] = [{ label: 'Aktive persistente Skills', met: sp.available === null ? null : sp.missing === 0, detail: sp.available === null ? `reserviert ${sp.reserved} – Spirit unbekannt` : `${sp.reserved} reserviert / ${sp.available} verfügbar` }];
    if (spT && spT.reserved !== sp.reserved) crit.push({ label: 'Vollständiger Ziel-Build', met: spT.available === null ? null : spT.missing === 0, detail: `${spT.reserved} benötigt / ${spT.available ?? '?'} verfügbar` });
    if (target?.targetStats.spirit !== undefined) crit.push({ label: 'Spirit-Zielwert', met: sp.available === null ? null : sp.available >= target.targetStats.spirit, detail: `${sp.available ?? '?'} / ${target.targetStats.spirit}` });
    cats.push(category('spirit', 'Spirit', crit));
  }

  // Skills & Supports
  if (target?.skills.length) {
    const cur = new Map(state.skills.map((s) => [norm(s.name), s]));
    cats.push(category('skills', 'Skills', target.skills.filter((s) => s.enabled).map((ts) => {
      const cs = cur.get(norm(ts.name));
      return { label: ts.name, met: !!cs && cs.level >= ts.level, detail: !cs ? 'fehlt' : cs.level >= ts.level ? `Level ${cs.level}` : `Level ${cs.level} / Ziel ${ts.level}` };
    })));
    const sup: Criterion[] = [];
    for (const ts of target.skills.filter((s) => s.enabled)) {
      const have = new Set((cur.get(norm(ts.name))?.supports ?? []).map((s) => norm(s.name)));
      for (const s of ts.supports) sup.push({ label: `${ts.name}: ${s.name}`, met: have.has(norm(s.name)), detail: have.has(norm(s.name)) ? 'eingesetzt' : 'fehlt' });
    }
    cats.push(category('supports', 'Support Gems', sup));
  } else {
    cats.push(category('skills', 'Skills', [], 'Nicht bewertbar: Im Ziel-Build sind keine Skills hinterlegt.'));
    cats.push(category('supports', 'Support Gems', [], 'Nicht bewertbar: Im Ziel-Build sind keine Support Gems hinterlegt.'));
  }

  // Passivbaum
  {
    const tn = target?.tree?.nodes ?? [];
    const cn = new Set(state.tree?.nodes ?? []);
    if (tn.length && cn.size) {
      // Ein Kriterium je Abschnitt des Ziel-Baums (mehrere PoB-Specs) – gezählt werden Abschnitte, keine Prozentwerte.
      const stages = target!.tree!.stages?.length ? target!.tree!.stages : [{ title: 'Ziel-Baum', nodes: tn }];
      const criteria: Criterion[] = stages.map((st) => {
        const hit = st.nodes.filter((n) => cn.has(n)).length;
        return { label: `Passive Tree: ${st.title}`, met: hit === st.nodes.length, detail: `${hit} von ${st.nodes.length} Punkten vergeben.` };
      });
      const hit = tn.filter((n) => cn.has(n)).length;
      cats.push(category('tree', 'Passive Tree', criteria, `${hit} von ${tn.length} Punkten des Ziel-Baums sind vergeben.`));
    } else {
      cats.push(category('tree', 'Passive Tree', [], tn.length ? 'Nicht bewertbar: Der aktuelle Passivbaum ist nicht hinterlegt (Import über PoB oder API).' : 'Nicht bewertbar: Im Ziel-Build ist kein Passivbaum hinterlegt.'));
    }
  }

  // Endgame-Bereitschaft: ausschließlich harte, prüfbare Kriterien
  {
    const res = resistances(state, rules).filter((r) => r.key !== 'chaosRes');
    const attrs = attributeNeeds(state);
    const sp = spiritInfo(state);
    const t1 = rules.waystone.areaLevelOffset + rules.waystone.minTier;
    cats.push(category('endgame', 'Endgame-Bereitschaft', [
      ...res.map((r) => ({ label: `${r.label} am Cap`, met: r.total === null ? null : r.missing === 0, detail: r.total === null ? 'Wert unbekannt' : `${r.total}% / ${r.cap}%` })),
      { label: 'Alle Attribut-Anforderungen erfüllt', met: attrs.some((a) => a.current === null) ? null : attrs.every((a) => a.missing === 0), detail: attrs.filter((a) => a.missing).map((a) => `${a.label} −${a.missing}`).join(', ') || 'erfüllt' },
      { label: 'Spirit ausreichend', met: sp.available === null ? null : sp.missing === 0, detail: sp.available === null ? 'Wert unbekannt' : `${sp.reserved} / ${sp.available}` },
      { label: 'Alle Ausrüstungsslots belegt', met: fixedGear.every((s) => state.items.some((i) => i.slot === s)), detail: fixedGear.filter((s) => !state.items.some((i) => i.slot === s)).map(slotLabel).join(', ') || 'vollständig' },
      { label: `Charakterlevel ≥ ${t1} (Area Level eines Tier-${rules.waystone.minTier}-Waystones)`, met: state.level >= t1, detail: `Level ${state.level}` },
    ], 'Geprüft werden nur harte Kriterien. Ob ein Build höhere Tiers schafft, hängt zusätzlich von Schaden und Spielweise ab – das wird nicht bewertet.'));
  }
  return cats;
}

// ------------------------------------------------------------------ To-do-Liste
export interface Todo {
  id: string;
  priority: 'critical' | 'high' | 'medium' | 'low';
  area: 'equipment' | 'skills' | 'attributes' | 'spirit' | 'resistances' | 'tree' | 'data';
  title: string;
  detail: string;
  /** Verweis in die App (Route). */
  link?: string;
}

export function buildTodos(state: CharacterState, target: TargetBuild | undefined, recs: UpgradeRecommendation[], rules: GameRules, gd: GameData): Todo[] {
  const todos: Todo[] = [];
  const issues: SkillIssue[] = analyzeSkills(state, target, gd);
  for (const r of recs) {
    todos.push({ id: `rec-${r.slot}`, priority: r.priority, area: 'equipment', title: r.title, detail: r.reasons[0] ?? '', link: '/optimizer' });
  }
  for (const i of issues) {
    if (i.kind === 'spirit' || i.kind === 'attribute') continue; // bereits über Ausrüstungsempfehlungen/Bedarf abgedeckt
    todos.push({ id: `skill-${todos.length}`, priority: i.severity === 'critical' ? 'critical' : i.severity === 'warning' ? 'medium' : 'low', area: 'skills', title: i.todo, detail: i.text, link: '/skills' });
  }
  const unknown = (['life', 'fireRes', 'coldRes', 'lightningRes', 'spirit', 'str', 'dex', 'int'] as const).filter((k) => state.stats[k]?.value === null || state.stats[k]?.value === undefined);
  if (unknown.length) todos.push({ id: 'data-stats', priority: 'high', area: 'data', title: 'Charakterwerte ergänzen', detail: `Unbekannt: ${unknown.map((k) => STAT_LABELS[k]).join(', ')}. Ohne diese Werte bleiben Empfehlungen unvollständig.`, link: '/charakter' });
  if (!target) todos.push({ id: 'data-target', priority: 'medium', area: 'data', title: 'Ziel-Build hinterlegen', detail: 'Mit einem Ziel-Build werden Ausrüstung, Skills und Passivbaum gezielt verglichen.', link: '/ziel-build' });
  if (target?.tree?.nodes.length && state.tree?.nodes.length) {
    const have = new Set(state.tree.nodes);
    const missing = target.tree.nodes.filter((n) => !have.has(n)).length;
    if (missing) todos.push({ id: 'tree', priority: 'low', area: 'tree', title: `${missing} ${missing === 1 ? 'Punkt' : 'Punkte'} im Passive Tree vergeben`, detail: 'Welche Punkte als Nächstes dran sind, zeigt die Seite Passive Tree.', link: '/passive-tree' });
  }
  const order = { critical: 0, high: 1, medium: 2, low: 3 } as const;
  return todos.sort((a, b) => order[a.priority] - order[b.priority]);
}
