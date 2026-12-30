// Fachlogik des Servers: verbindet Repositories, Spieldaten und den deterministischen Rechenkern.
// Jede Zahl in der Oberfläche und jede Antwort des Assistenten stammt aus diesen Funktionen.
import { loadRawGameData } from '@exile/gamedata';
import * as C from '@exile/core';
import type { CharacterState, Item, Price, SlotId, StateDiff, TargetBuild } from '@exile/core';
import * as R from './repo.ts';
import * as pob from './sources/pobBridge.ts';

export const raw = loadRawGameData();
export const gd = new C.GameData(raw);
/** Passive Tree mit Nachschlagetabellen (Daten aus Path of Building PoE2). */
export const tree = C.indexTree(raw.tree as C.TreeData);

export class HttpError extends Error {
  constructor(public status: number, message: string, public details?: unknown) { super(message); }
}
const notFound = (what: string) => new HttpError(404, `${what} nicht gefunden.`);

export interface Ctx {
  meta: R.CharacterMeta;
  state: CharacterState;
  target?: TargetBuild;
  buildId: string | null;
  rules: C.GameRules;
  league: string;
}
export function ctx(characterId: string): Ctx {
  const meta = R.getCharacterMeta(characterId);
  const state = R.loadState(characterId);
  if (!meta || !state) throw notFound('Charakter');
  const rules = R.activeGameVersion().rules;
  const b = meta.activeBuildId ? R.getBuild(meta.activeBuildId) : undefined;
  return { meta, state, target: b?.build, buildId: b?.id ?? null, rules, league: state.league || rules.league };
}

// ------------------------------------------------------------------ Analyse
export function budgetInfo(c: Ctx) {
  const settings = R.getSettings();
  const holdings = R.getHoldings(c.meta.id);
  const rates = R.getRates(c.league);
  return { holdings, rates, ref: settings.referenceCurrency, total: C.budgetTotal(holdings, rates, settings.referenceCurrency), league: c.league };
}

export function analysis(characterId: string) {
  const c = ctx(characterId);
  const { state, target, rules } = c;
  const opt = C.optimize({ state, target, rules, gd, league: c.league, profile: buildProfile(c) });
  const rows = R.syncRecommendations(characterId, c.buildId, opt.recommendations);
  const recommendations = rows.map((r) => ({ ...r.rec, status: r.status }));
  const open = recommendations.filter((r) => r.status === 'open');
  const progress = C.buildProgress(state, target, rules, gd);
  const itemImpact: Record<string, C.StatDelta[]> = {};
  for (const it of state.items) if (it.slot) itemImpact[it.slot] = C.simulateSwap(state, it.slot, undefined, rules).deltas.map((d) => ({ ...d, delta: -d.delta, before: d.after, after: d.before }));
  const snapshots = R.listSnapshots(characterId);
  return {
    meta: c.meta,
    state,
    gameVersion: { ...R.activeGameVersion(), gamedata: undefined },
    league: c.league,
    derived: {
      resistances: C.resistances(state, rules),
      attributes: C.attributeNeeds(state),
      spirit: C.spiritInfo(state),
      gearTotals: C.gearTotals(state.items),
      offense: C.contributions(state.items, C.OFFENSE_KEYS).filter((x) => x.total !== 0),
      defenseExtra: C.contributions(state.items, C.DEFENSE_EXTRA_KEYS).filter((x) => x.total !== 0),
      itemImpact,
    },
    target: target ? { id: c.buildId!, build: target } : null,
    builds: R.listBuilds(characterId).map((b) => ({ id: b.id, name: b.build.name, sourceType: b.build.sourceType, updatedAt: b.updatedAt })),
    comparison: target ? C.compareWithTarget(state, target, rules, gd) : [],
    // Passive Tree: offene Punkte des Ziel-Builds in vergebbarer Reihenfolge (nur wenn der Ziel-Build einen Baum mitbringt).
    passives: target?.tree && C.stagesOf(target.tree).length ? C.passivePlan(tree, state.tree?.nodes ?? [], C.stagesOf(target.tree), { className: state.className, ascendancy: state.ascendancy }) : null,
    optimizer: { needs: opt.needs, recommendations, skipped: opt.skipped, notes: opt.notes, scoring: C.SCORING_EXPLANATION },
    top3: open.slice(0, 3),
    progress,
    todos: C.buildTodos(state, target, open, rules, gd),
    skillIssues: C.analyzeSkills(state, target, gd),
    buildProfile: buildProfile(c),
    budget: budgetInfo(c),
    lastChange: snapshots[0] ?? null,
    pendingActions: R.listPendingActions(characterId),
  };
}

// ------------------------------------------------------------------ Zustand ändern (immer mit Historie)
function commit(characterId: string, prev: CharacterState, next: CharacterState, kind: string, label: string, source = ''): StateDiff {
  const diff = C.diffStates(prev, next);
  R.saveState(characterId, next);
  R.addSnapshot(characterId, kind, label, next, diff, source);
  return diff;
}

export function createCharacter(state: CharacterState, opts: { isDemo?: boolean; origin?: string; label?: string; activate?: boolean } = {}): string {
  const id = R.createCharacter(state, opts);
  R.addSnapshot(id, 'import', opts.label ?? 'Charakter angelegt', state, null, opts.origin ?? 'manual');
  if (opts.activate !== false) R.setActiveCharacterId(id);
  return id;
}

export function blankState(name: string, className = '', ascendancy = '', level = 1): CharacterState {
  return { name, className, ascendancy, level, league: R.activeGameVersion().league, stats: C.emptyStats(), customStats: [], multipliers: C.emptyMultipliers(), items: [], skills: [] };
}

export function updateCharacterSheet(characterId: string, patch: Partial<Pick<CharacterState, 'name' | 'className' | 'ascendancy' | 'level' | 'league' | 'stats' | 'customStats' | 'multipliers' | 'tree'>>): StateDiff {
  const c = ctx(characterId);
  const next: CharacterState = { ...structuredClone(c.state), ...patch, stats: { ...c.state.stats, ...(patch.stats ?? {}) }, multipliers: { ...c.state.multipliers, ...(patch.multipliers ?? {}) } };
  return commit(characterId, c.state, next, 'manual', 'Charakterwerte bearbeitet', 'manuell');
}

/** Liest ein Item aus Text (Spiel-Zwischenablage oder PoB-Format). */
export function parseItem(text: string): Item {
  const t = text.trim();
  if (!t) throw new HttpError(400, 'Kein Item-Text übergeben.');
  if (/^Rarity:\s*(RARE|MAGIC|NORMAL|UNIQUE|RELIC)\s*$/m.test(t) && !/^Item Class:/m.test(t) && !/^-{4,}/m.test(t)) return C.parsePobItemText(t, gd, 'item-text');
  return C.parseItemText(t, gd, 'item-text');
}

export function equip(characterId: string, slot: SlotId, item: Item | undefined, label?: string, kind = 'swap'): StateDiff {
  const c = ctx(characterId);
  const next = C.applySwap(c.state, slot, item ? { ...item, slot } : undefined, c.rules);
  const old = c.state.items.find((i) => i.slot === slot);
  return commit(characterId, c.state, next, kind, label ?? (item ? `${C.slotLabel(slot)}: ${old ? `„${old.name || old.baseType}“ → ` : ''}„${item.name || item.baseType}“` : `${C.slotLabel(slot)} geleert`), 'manuell');
}

/** Ändert Felder eines ausgerüsteten Items, die die Charakterwerte nicht berühren (Preis, Notiz, Marktwert). */
export function annotateItem(characterId: string, slot: string, patch: { purchasePrice?: Price | null; note?: string | null; marketValue?: Item['marketValue'] | null }) {
  const c = ctx(characterId);
  const next = structuredClone(c.state);
  const it = next.items.find((i) => i.slot === slot);
  if (!it) throw notFound('Item');
  if ('purchasePrice' in patch) { if (patch.purchasePrice) it.purchasePrice = patch.purchasePrice; else delete it.purchasePrice; }
  if ('note' in patch) { if (patch.note) it.note = patch.note; else delete it.note; }
  if ('marketValue' in patch) { if (patch.marketValue) it.marketValue = patch.marketValue; else delete it.marketValue; }
  R.saveState(characterId, next);
}

export function saveSkills(characterId: string, skills: C.SkillSetup[]): StateDiff {
  const c = ctx(characterId);
  const next = structuredClone(c.state);
  next.skills = skills.map((s) => C.enrichSkill({ ...C.newSkill(s.name), ...s, supports: (s.supports ?? []).filter((g) => g.name?.trim()) }, gd));
  return commit(characterId, c.state, next, 'manual', 'Skills & Support Gems bearbeitet', 'manuell');
}

export function saveEquipmentSet(characterId: string, label: string) {
  const c = ctx(characterId);
  return R.addSnapshot(characterId, 'equipment-set', label || 'Ausrüstungsstand', c.state, null, 'manuell');
}
export function restoreSnapshot(snapshotId: string, mode: 'all' | 'equipment' = 'all'): { characterId: string; diff: StateDiff } {
  const snap = R.getSnapshotState(snapshotId);
  if (!snap) throw notFound('Stand');
  const c = ctx(snap.characterId);
  let next: CharacterState;
  if (mode === 'equipment') {
    // Nur die Ausrüstung zurückholen: Slot für Slot tauschen, damit die Charakterwerte nachvollziehbar mitgehen
    next = c.state;
    const slots = new Set<string>([...c.state.items.map((i) => i.slot!), ...snap.state.items.map((i) => i.slot!)].filter(Boolean));
    for (const s of slots) next = C.applySwap(next, s as SlotId, snap.state.items.find((i) => i.slot === s), c.rules);
  } else next = snap.state;
  return { characterId: snap.characterId, diff: commit(snap.characterId, c.state, next, 'restore', `Wiederhergestellt: ${snap.label}`, 'manuell') };
}

// ------------------------------------------------------------------ Import
export type ImportKind = 'pob' | 'api-json' | 'app-json' | 'items' | 'link' | 'unknown';
export interface ImportResult {
  kind: ImportKind;
  kindLabel: string;
  warnings: string[];
  character?: CharacterState;
  items?: { item: Item; slot?: SlotId }[];
  diff?: StateDiff;
  applied: boolean;
  characterId?: string;
  message?: string;
  /** Build-Link, dessen Code nicht geholt werden konnte – der Benutzer kann ihn selbst öffnen und einfügen. */
  link?: { site: string; pageUrl: string; rawUrl: string };
  /** Der Inhalt wurde über einen Build-Link geholt. */
  via?: { site: string; pageUrl: string; fetchedAt: string; fromCache: boolean };
}

/** Antwort, wenn der Code hinter einem Build-Link nicht geholt werden konnte. */
export function linkFailure(link: C.BuildLink, reason: string): ImportResult {
  return { kind: 'link', kindLabel: `Build-Link (${link.site})`, warnings: [], applied: false, link: { site: link.site, pageUrl: link.pageUrl, rawUrl: link.rawUrl },
    message: `${reason} Öffne die Code-Adresse selbst im Browser, kopiere den gesamten Text und füge ihn hier ein.` };
}
const KIND_LABEL: Record<ImportKind, string> = { pob: 'Path of Building Export', 'api-json': 'Charakter-JSON der offiziellen API', 'app-json': 'Exile-Companion-Export', items: 'Item-Text', link: 'Build-Link', unknown: 'Unbekanntes Format' };

export function detect(content: string): { kind: ImportKind; json?: any } {
  const t = content.trim();
  if (!t) return { kind: 'unknown' };
  if (t.startsWith('{') || t.startsWith('[')) {
    try {
      const json = JSON.parse(t);
      if (json?.format === 'exile-companion' && json.character) return { kind: 'app-json', json };
      if (C.looksLikeApiCharacter(json)) return { kind: 'api-json', json };
      if (json?.stats && Array.isArray(json?.items) && typeof json?.name === 'string') return { kind: 'app-json', json: { character: json } };
    } catch { /* kein JSON */ }
    return { kind: 'unknown' };
  }
  if (/^<\?xml|^<PathOfBuilding/i.test(t) || C.looksLikePobCode(t)) return { kind: 'pob' };
  if (/^https?:\/\/\S+$/i.test(t)) return { kind: 'link' };
  if (C.looksLikeItemText(t)) return { kind: 'items' };
  return { kind: 'unknown' };
}

/** Übernimmt Kaufpreise/Notizen von unveränderten Items in den neuen Stand. */
function carryAnnotations(prev: CharacterState, next: CharacterState) {
  const key = (i: Item) => `${i.name}|${i.baseType}|${i.mods.map((m) => m.text).sort().join('|')}`;
  const old = new Map(prev.items.map((i) => [key(i), i]));
  for (const it of next.items) {
    const o = old.get(key(it));
    if (!o) continue;
    if (o.purchasePrice && !it.purchasePrice) it.purchasePrice = o.purchasePrice;
    if (o.note && !it.note) it.note = o.note;
    if (o.marketValue && !it.marketValue) it.marketValue = o.marketValue;
  }
}

export function importContent(input: { content: string; mode: 'new' | 'update'; characterId?: string; dryRun?: boolean; slots?: Record<number, string>; origin?: string }): ImportResult {
  const { kind, json } = detect(input.content);
  const base: ImportResult = { kind, kindLabel: KIND_LABEL[kind], warnings: [], applied: false };
  if (kind === 'unknown') {
    return { ...base, message: 'Format nicht erkannt. Unterstützt werden: Path-of-Building-Code oder -XML, Build-Links, Item-Text aus dem Spiel (Strg+C), Charakter-JSON der offiziellen API und Exile-Companion-Exporte.' };
  }
  if (kind === 'link') {
    return { ...base, message: `Diese Seite stellt keinen Path-of-Building-Code unter einer festen Adresse bereit und wird deshalb nicht abgerufen. Aufgelöst werden Build-Links von ${C.BUILD_LINK_SITES.join(', ')}. Bei Guide-Seiten wie Mobalytics: Kopiere dort den Path-of-Building-Code oder -Link und füge ihn hier ein. Als Referenz kannst du den Link im Ziel-Build hinterlegen.` };
  }
  const prevCtx = input.characterId ? ctx(input.characterId) : undefined;
  if (input.mode === 'update' && !prevCtx) throw new HttpError(400, 'Zum Aktualisieren muss ein Charakter gewählt sein.');

  if (kind === 'items') {
    const texts = C.splitItemTexts(input.content);
    const parsed = texts.map((t) => parseItem(t));
    const startState = input.mode === 'update' ? prevCtx!.state : blankState('Neuer Charakter');
    const rules = R.activeGameVersion().rules;
    const occupied = new Set<string>();
    const items = parsed.map((item, i) => {
      const slot = (input.slots?.[i] as SlotId | undefined) ?? C.defaultSlot(item, occupied);
      if (slot) occupied.add(slot);
      return { item, slot };
    });
    let next = startState;
    for (const { item, slot } of items) {
      if (!slot) { base.warnings.push(`„${item.name || item.baseType}“: kein passender Slot erkannt – bitte Slot wählen.`); continue; }
      next = C.applySwap(next, slot, { ...item, slot }, rules);
    }
    if (input.mode === 'update') base.warnings.push('Charakterwerte wurden aus den Modifikator-Unterschieden fortgeschrieben (additiv). Für exakte Werte den Charakterbogen oder einen PoB-Export nachziehen.');
    else base.warnings.push('Item-Text enthält keine Charakterwerte – bitte Level, Klasse und Werte unter „Mein Charakter“ ergänzen.');
    return finish({ ...base, items, character: next }, input, prevCtx, next, `${items.length} Item(s) eingefügt`);
  }

  let imported: CharacterState;
  if (kind === 'pob') {
    const r = C.importPob(input.content, gd);
    imported = r.character;
    base.warnings.push(...r.warnings);
  } else if (kind === 'api-json') {
    const r = C.characterFromApi(json, gd);
    imported = r.character;
    base.warnings.push(...r.warnings);
    if (prevCtx && input.mode === 'update') {
      // Die API liefert keine berechneten Werte: letzten Stand über die geänderten Slots fortschreiben
      let carried = prevCtx.state;
      const slots = new Set<string>([...prevCtx.state.items.map((i) => i.slot!), ...imported.items.map((i) => i.slot!)].filter(Boolean));
      for (const s of slots) carried = C.applySwap(carried, s as SlotId, imported.items.find((i) => i.slot === s), prevCtx.rules);
      imported = { ...imported, stats: carried.stats, customStats: prevCtx.state.customStats, multipliers: prevCtx.state.multipliers, skills: imported.skills.length ? imported.skills : prevCtx.state.skills };
      base.warnings.push('Charakterwerte wurden aus dem letzten Stand und den geänderten Items fortgeschrieben.');
    }
  } else {
    const ch = json.character as CharacterState;
    imported = { ...blankState(ch.name ?? 'Import'), ...ch, stats: { ...C.emptyStats(), ...(ch.stats ?? {}) }, multipliers: { ...C.emptyMultipliers(), ...(ch.multipliers ?? {}) }, items: (ch.items ?? []).map((i) => C.finalizeItem({ ...i, id: C.newId() }, gd)), skills: ch.skills ?? [], customStats: ch.customStats ?? [] };
  }
  if (!imported.league) imported.league = prevCtx?.state.league || R.activeGameVersion().league;
  if (prevCtx && input.mode === 'update') {
    if (!imported.name) imported.name = prevCtx.state.name;
    carryAnnotations(prevCtx.state, imported);
  }
  return finish({ ...base, character: imported }, input, prevCtx, imported, KIND_LABEL[kind]);
}

function finish(result: ImportResult, input: { mode: 'new' | 'update'; characterId?: string; dryRun?: boolean; origin?: string }, prevCtx: Ctx | undefined, next: CharacterState, label: string): ImportResult {
  if (input.mode === 'update' && prevCtx) {
    result.diff = C.diffStates(prevCtx.state, next);
    if (input.dryRun) return result;
    if (result.diff.hasChanges) {
      R.saveState(prevCtx.meta.id, next);
      R.addSnapshot(prevCtx.meta.id, 'update', `Aktualisiert: ${label}`, next, result.diff, result.kindLabel);
    }
    if (prevCtx.meta.isDemo) { /* Demo bleibt Demo */ } else R.patchCharacterMeta(prevCtx.meta.id, { origin: input.origin ?? result.kind });
    return { ...result, applied: true, characterId: prevCtx.meta.id };
  }
  if (input.dryRun) return result;
  const id = createCharacter(next, { origin: input.origin ?? result.kind, label: `Importiert: ${label}` });
  return { ...result, applied: true, characterId: id };
}

// ------------------------------------------------------------------ Ziel-Builds
export function importTargetBuild(characterId: string, content: string, name?: string, sourceRef?: string): { buildId?: string; warnings: string[]; message?: string } {
  const { kind, json } = detect(content);
  const c = ctx(characterId);
  if (kind === 'link') {
    const b: TargetBuild = { name: name || 'Referenz-Link', sourceType: 'link', sourceRef: content.trim(), targetStats: {}, items: [], skills: [], notes: 'Nur als Referenz gespeichert – diese Seite stellt keinen Path-of-Building-Code unter einer festen Adresse bereit und wird nicht abgerufen. Für den Vergleich den PoB-Code oder einen Build-Link (poe.ninja, pobb.in, Maxroll) importieren oder Zielwerte von Hand eintragen.' };
    const id = R.saveBuild(undefined, characterId, b);
    if (!c.meta.activeBuildId) R.patchCharacterMeta(characterId, { activeBuildId: id });
    return { buildId: id, warnings: [b.notes!] };
  }
  let ch: CharacterState;
  const warnings: string[] = [];
  if (kind === 'pob') { const r = C.importPob(content, gd); ch = r.character; warnings.push(...r.warnings); }
  else if (kind === 'api-json') { const r = C.characterFromApi(json, gd); ch = r.character; warnings.push(...r.warnings); }
  else if (kind === 'app-json') {
    if (json.build) { const id = R.saveBuild(undefined, characterId, { ...json.build, name: name || json.build.name }); R.patchCharacterMeta(characterId, { activeBuildId: id }); return { buildId: id, warnings }; }
    ch = json.character;
  } else return { warnings, message: 'Format nicht erkannt. Für Ziel-Builds werden Path-of-Building-Code/-XML, Charakter-JSON und Links (als Referenz) unterstützt.' };
  const b = C.characterToTargetBuild(ch, name || `${ch.ascendancy || ch.className || 'Build'} – Ziel (Level ${ch.level})`, kind === 'pob' ? 'pob' : 'manual', sourceRef?.trim() || (kind === 'pob' ? 'PoB-Export' : undefined));
  const id = R.saveBuild(undefined, characterId, b);
  R.patchCharacterMeta(characterId, { activeBuildId: id });
  return { buildId: id, warnings };
}

// ------------------------------------------------------------------ Ziel-Build aus Guide-Material (Entwurf, wird nicht gespeichert)
export interface BuildDraft { build: TargetBuild; method: 'rules' | 'claude'; model?: string; recognized: C.GuideDraft['recognized']; unrecognized: string[]; warnings: string[] }

/** Regelwerk: erkennt Slots, Items, Modifikatoren und Gems im eingefügten Text anhand der Spieldaten. */
export function draftBuildFromText(text: string, opts: { name?: string; sourceRef?: string }): BuildDraft {
  const d = C.draftBuildFromGuideText(text, gd, opts);
  return { ...d, build: normalizeBuild(d.build), method: 'rules', warnings: [] };
}

/** Prüft eine Auswertung durch Claude gegen die Spieldaten: Unbekannte Namen bleiben stehen, werden aber benannt. */
export function draftBuildFromExtraction(x: { name: string | null; class_name: string | null; ascendancy: string | null; target_level: number | null; items: { slot: string; name: string | null; base_type: string | null; mods: string[] }[]; skills: { name: string; level: number | null; supports: string[] }[]; target_stats: Record<string, number | null>; notes: string | null; unreadable: string[] }, opts: { name?: string; sourceRef?: string; model?: string }): BuildDraft {
  const warnings: string[] = [];
  const unknown: string[] = [];
  const slotOk = (s: string): s is SlotId => (C.EQUIP_SLOTS as readonly string[]).includes(s) || /^charm[1-3]$/.test(s);
  const bySlot = new Map<SlotId, C.TargetItem>();
  for (const it of x.items) {
    if (!slotOk(it.slot) || bySlot.has(it.slot)) continue;
    const unique = it.name ? gd.findUnique(it.name) : undefined;
    const base = gd.findBase(unique?.base ?? it.base_type ?? undefined);
    if (it.name && !unique) unknown.push(it.name);
    if (it.base_type && !base) unknown.push(it.base_type);
    bySlot.set(it.slot, { slot: it.slot, name: unique?.name ?? it.name ?? undefined, baseType: unique?.base ?? base?.name ?? it.base_type ?? undefined, rarity: unique ? 'unique' : undefined, requiredLevel: unique?.req, mods: it.mods.filter((m) => m.trim()).slice(0, 12).map((text) => ({ text: text.trim(), template: text.trim() })) });
  }
  const skills = x.skills.slice(0, 16).map((s) => {
    const gem = gd.findGem(s.name);
    if (!gem) unknown.push(s.name);
    const supports = s.supports.slice(0, 6).map((n) => { const g = gd.findGem(n); if (!g) unknown.push(n); return { name: g?.name ?? n }; });
    return C.newSkill(gem?.name ?? s.name, { level: s.level ? Math.min(40, Math.max(1, Math.round(s.level))) : 20, supportSlots: 5, supports });
  });
  const classOf = (asc: string | null) => Object.entries(C.CLASSES).find(([, list]) => list.some((a) => a.toLowerCase() === asc?.toLowerCase()));
  const cls = classOf(x.ascendancy);
  const className = cls?.[0] ?? Object.keys(C.CLASSES).find((c) => c.toLowerCase() === x.class_name?.toLowerCase()) ?? undefined;
  const ascendancy = cls?.[1].find((a) => a.toLowerCase() === x.ascendancy?.toLowerCase());
  const targetStats = Object.fromEntries(C.CORE_STATS.map((k) => [k, x.target_stats[k]] as const).filter(([, v]) => typeof v === 'number' && Number.isFinite(v) && (v as number) >= 0));
  if (unknown.length) warnings.push(`Nicht in den Spieldaten gefunden (Schreibweise prüfen): ${[...new Set(unknown)].slice(0, 12).join(', ')}.`);
  const build = normalizeBuild({
    name: opts.name?.trim() || x.name?.trim() || `${ascendancy ?? className ?? 'Build'} – Ziel aus Guide`, sourceType: 'guide', sourceRef: opts.sourceRef?.trim() || undefined,
    className, ascendancy, targetLevel: x.target_level && x.target_level >= 1 && x.target_level <= 100 ? Math.round(x.target_level) : undefined,
    targetStats, items: [...bySlot.values()].filter((i) => i.name || i.baseType || i.mods.length), skills,
    notes: [x.notes?.trim(), 'Entwurf: von Claude aus Guide-Material gelesen, das du selbst eingefügt hast. Alle Angaben sind nicht geprüft.'].filter(Boolean).join('\n\n'),
  });
  return {
    build, method: 'claude', model: opts.model, warnings, unrecognized: x.unreadable.slice(0, 60),
    recognized: { items: build.items.length, mods: build.items.reduce((n, i) => n + i.mods.length, 0), skills: build.skills.length, supports: build.skills.reduce((n, s) => n + s.supports.length, 0), stats: Object.keys(build.targetStats).length },
  };
}

export function normalizeBuild(b: TargetBuild): TargetBuild {
  return {
    ...b,
    name: b.name?.trim() || 'Ziel-Build',
    sourceType: b.sourceType ?? 'manual',
    targetStats: Object.fromEntries(Object.entries(b.targetStats ?? {}).filter(([, v]) => typeof v === 'number' && Number.isFinite(v))),
    items: (b.items ?? []).map((t) => ({
      ...t,
      mods: (t.mods ?? []).filter((m) => m.text?.trim()).map((m) => {
        const p = C.parseModLine(m.text);
        return { text: m.text.trim(), template: p.template, min: m.min ?? (p.values.length === 1 ? p.values[0] : undefined) };
      }),
    })),
    skills: (b.skills ?? []).filter((s) => s.name?.trim()).map((s) => C.enrichSkill({ ...C.newSkill(s.name), ...s, supports: (s.supports ?? []).filter((g) => g.name?.trim()) }, gd)),
  };
}

// ------------------------------------------------------------------ Vergleich, Kandidaten, Käufe
function priceInRef(price: Price | null | undefined, c: Ctx): { budgetTotal: number; budgetRef: string; priceInRef: number | null } {
  const b = budgetInfo(c);
  let v: number | null = null;
  if (price) {
    if (price.currency === b.ref) v = price.amount;
    else { const r = b.rates.find((x) => x.currency === price.currency && x.ref === b.ref); v = r ? price.amount * r.value : null; }
  }
  return { budgetTotal: b.total.total, budgetRef: b.ref, priceInRef: v };
}

export function evaluate(characterId: string, slot: SlotId, item: Item, price?: Price | null) {
  const c = ctx(characterId);
  const { sim, verdict } = C.evaluateCandidate(c.state, slot, { ...item, slot }, c.target, c.rules, gd, { price, ...priceInRef(price, c) });
  return { slot, slotLabel: C.slotLabel(slot), current: sim.oldItem ?? null, candidate: sim.newItem!, deltas: sim.deltas, modDiff: sim.modDiff, requirements: sim.requirements, dps: sim.dps, verdict, price: price ?? null };
}

export function slotsFor(item: Item, state: CharacterState): SlotId[] {
  switch (item.category) {
    case 'ring': return ['ring1', 'ring2'];
    case 'weapon': return ['weapon1', 'weapon2'];
    case 'shield': case 'focus': case 'quiver': case 'buckler': return ['offhand1', 'offhand2'];
    case 'charm': return [1, 2, 3].map((n) => `charm${n}` as SlotId);
    case 'jewel': { const n = state.items.filter((i) => i.category === 'jewel').length; return Array.from({ length: n + 1 }, (_, i) => `jewel${i + 1}` as SlotId); }
    case 'helmet': case 'body': case 'gloves': case 'boots': case 'belt': case 'amulet': case 'lifeFlask': case 'manaFlask': return [item.category as SlotId];
    default: return [];
  }
}

export function compareCandidates(characterId: string, slot?: string) {
  const c = ctx(characterId);
  const cands = R.listCandidates(characterId).filter((x) => !slot || x.slot === slot);
  const results = cands.map((cand) => ({ candidateId: cand.id, note: cand.note, createdAt: cand.createdAt, ...evaluate(characterId, cand.slot as SlotId, cand.item, cand.price) }));
  const order = { recommended: 0, conditional: 1, neutral: 2, 'not-recommended': 3, blocked: 4 } as const;
  const ranked = [...results].sort((a, b) => order[a.verdict.rating] - order[b.verdict.rating] || b.verdict.score - a.verdict.score);
  const best = ranked.find((r) => r.verdict.rating === 'recommended' || r.verdict.rating === 'conditional');
  return { results, ranking: ranked.map((r) => r.candidateId), bestId: best?.candidateId ?? null, equipped: c.state.items };
}

export function purchaseCandidate(characterId: string, candidateId: string, mode: 'simulate' | 'apply') {
  const cand = R.getCandidate(candidateId);
  if (!cand || cand.characterId !== characterId) throw notFound('Kandidat');
  const c = ctx(characterId);
  const slot = cand.slot as SlotId;
  const replaced = c.state.items.find((i) => i.slot === slot);
  const item: Item = { ...cand.item, slot, ...(cand.price ? { purchasePrice: cand.price } : {}) };
  if (mode === 'simulate') {
    const purchase = R.addPurchase({ characterId, slot, item, replaced, price: cand.price ?? undefined, simulated: true, applied: false, note: 'Kauf simuliert – Ausrüstung unverändert' });
    return { purchase, evaluation: evaluate(characterId, slot, cand.item, cand.price), applied: false };
  }
  const diff = equip(characterId, slot, item, `Kauf übernommen: „${item.name || item.baseType}“ (${C.slotLabel(slot)})`, 'purchase');
  const purchase = R.addPurchase({ characterId, slot, item, replaced, price: cand.price ?? undefined, simulated: false, applied: true });
  R.deleteCandidate(candidateId);
  return { purchase, diff, applied: true };
}

export function applySimulatedPurchase(purchaseId: string) {
  const p = R.getPurchase(purchaseId);
  if (!p) throw notFound('Kauf');
  if (p.applied) throw new HttpError(409, 'Dieser Kauf wurde bereits übernommen.');
  const diff = equip(p.characterId, p.slot as SlotId, p.item, `Simulierter Kauf übernommen: „${p.itemName}“`, 'purchase');
  R.markPurchaseApplied(purchaseId);
  return { diff };
}

// ------------------------------------------------------------------ Kaufplan & Path of Building
type Offer = { trader: string | null; whisper: string | null; fromPob: boolean; hasText: boolean; league: string | null };
function planInput(characterId: string) {
  const c = ctx(characterId);
  const cands = R.listCandidates(characterId);
  const b = budgetInfo(c);
  const offers: Record<string, Offer> = {};
  for (const x of cands) offers[x.id] = { trader: x.source?.trader ?? null, whisper: x.source?.whisper ?? null, fromPob: x.source?.kind === 'pob', hasText: !!x.item.rawText?.trim(), league: x.source?.league ?? null };
  return { c, offers, count: cands.length, opts: { ref: b.ref, budget: b.holdings.length ? b.total.total : null },
    cands: cands.map((x): C.PlanCandidate => ({ id: x.id, slot: x.slot as SlotId, item: x.item, price: x.price, priceInRef: priceInRef(x.price, c).priceInRef })) };
}

/** Beste Kombination aus den eingetragenen Kandidaten über alle Slots. */
export function purchasePlan(characterId: string) {
  const { c, cands, offers, count, opts } = planInput(characterId);
  return { plan: C.planPurchases(c.state, cands, c.target, c.rules, opts), offers, candidates: count, league: c.league };
}

/** Build-Profil: was beim Schaden des Builds wirkt – aus dem Ziel-Build, sonst aus dem, was der Charakter gerade spielt. */
export function buildProfile(c: Ctx): C.BuildProfile {
  return C.deriveBuildProfile(C.profileInput(c.state, c.target), gd, tree);
}

/**
 * Einkaufsliste: rechnet die gewählten Kandidaten als Ganzes durch und bewertet jede Alternative mit dem Rest der Liste.
 * Ohne eigene Wahl gilt die Empfehlung. Ziel „Lücken schließen“: der günstigste Weg ans Resistenz-Cap, sonst Schritt für Schritt,
 * was am meisten offenen Bedarf abbaut. Ziel „Schaden“ oder „Magic Find“: je Slot das beste Angebot, das keine Lücke reißt.
 */
export function shoppingList(characterId: string, chosen: string[] | null, objective: C.Objective = 'needs') {
  const { c, cands, offers, count, opts } = planInput(characterId);
  const profile = buildProfile(c);
  const mode: C.RankMode = { objective, profile, gd };
  const plan = C.planPurchases(c.state, cands, c.target, c.rules, { ...opts, limit: 1 });
  const top = objective === 'needs' && plan.baseline.resGap > 0 ? plan.combos[0] : undefined;
  const recommended = top ? top.picks.map((p) => p.candidateId) : C.greedyShoppingList(c.state, cands, c.target, c.rules, mode);
  return {
    list: C.simulateShoppingList(c.state, cands, c.target, c.rules, chosen ?? recommended, { ...opts, mode }),
    recommended, basis: top ? (top.covers ? 'covers' : 'closest') : 'greedy' as 'covers' | 'closest' | 'greedy',
    considered: plan.considered, notes: objective === 'needs' ? plan.notes : plan.notes.filter((n) => /nicht eingetragen/.test(n)), offers, candidates: count, league: c.league,
    objective, profile,
  };
}

const POB_SLOTS: Record<string, SlotId> = {
  'Weapon 1': 'weapon1', 'Weapon 2': 'offhand1', 'Weapon 1 Swap': 'weapon2', 'Weapon 2 Swap': 'offhand2', Helmet: 'helmet', 'Body Armour': 'body', Gloves: 'gloves', Boots: 'boots',
  Belt: 'belt', Amulet: 'amulet', 'Ring 1': 'ring1', 'Ring 2': 'ring2', 'Flask 1': 'lifeFlask', 'Flask 2': 'manaFlask', 'Charm 1': 'charm1', 'Charm 2': 'charm2', 'Charm 3': 'charm3',
};
const POB_SLOT_OF = Object.fromEntries(Object.entries(POB_SLOTS).map(([k, v]) => [v, k])) as Record<string, string>;

export async function pobStatus() {
  const src = R.getDataSource(pob.POB_KEY);
  const base = { available: pob.AVAILABLE, enabled: pob.AVAILABLE && !!src?.enabled, reachable: false, version: null as string | null, build: null as pob.PobStatus['build'], error: null as string | null };
  if (!base.enabled) return base;
  try { const s = await pob.status(); return { ...base, reachable: true, version: s.version, build: s.build }; }
  catch (e) { return { ...base, error: e instanceof HttpError ? e.message : 'Path of Building ist nicht erreichbar.' }; }
}

/**
 * Übernimmt als Kandidaten, was Path of Building nach einer von dir dort ausgelösten Suche an Treffern anzeigt.
 * Früher übernommene Treffer desselben Slots werden ersetzt, von Hand eingetragene Kandidaten bleiben.
 */
export async function importPobResults(characterId: string, limit: number) {
  const c = ctx(characterId);
  const data = await pob.tradeResults(limit);
  const at = new Date().toISOString();
  const slots: { slot: SlotId; slotLabel: string; pobSlot: string; imported: number; total: number }[] = [];
  const skipped: string[] = [];
  let unreadable = 0;
  for (const row of data.rows) {
    if (!row.results.length) continue;
    const slot = POB_SLOTS[row.slot];
    if (!slot) { skipped.push(`${row.label}: ${row.results.length} Treffer nicht übernommen – diesen Slot (z. B. Juwelen-Sockel) kennt der Kaufplan noch nicht.`); continue; }
    const parsed: { item: Item; r: pob.PobTradeResult }[] = [];
    for (const r of row.results) {
      try {
        const item = C.parsePobItemText(r.item, gd, 'pob');
        if ((!item.baseType && !item.name) || (item.category === 'other' && !item.mods.length)) { unreadable++; continue; }
        parsed.push({ item: { ...item, slot }, r });
      } catch { unreadable++; }
    }
    if (!parsed.length) continue;
    R.deleteImportedCandidates(characterId, slot);
    // Rückwärts einfügen: die Liste zeigt neueste zuerst, so bleibt die Reihenfolge aus Path of Building erhalten.
    for (const { item, r } of [...parsed].reverse()) {
      const price = r.amount != null && r.amount > 0 && r.currency ? { amount: r.amount, currency: r.currency.trim().toLowerCase() } : null;
      R.addCandidate(characterId, slot, item, price, `Aus Path of Building${r.trader ? ` · Verkäufer ${r.trader}` : ''}`.slice(0, 300),
        { kind: 'pob', pobSlot: row.slot, trader: r.trader ?? null, whisper: r.whisper ?? null, tradeId: r.id ?? null, rank: r.rank ?? null, league: data.league, at });
    }
    slots.push({ slot, slotLabel: C.slotLabel(slot), pobSlot: row.slot, imported: parsed.length, total: row.total });
  }
  const notes = [...skipped];
  if (unreadable) notes.push(unreadable === 1 ? '1 Treffer konnte nicht gelesen werden und fehlt.' : `${unreadable} Treffer konnten nicht gelesen werden und fehlen.`);
  if (data.league && c.league && data.league.toLowerCase() !== c.league.toLowerCase()) notes.push(`Die Suche in Path of Building lief in der Liga „${data.league}“, dein Charakter steht hier in „${c.league}“.`);
  if (!data.rows.some((r) => r.results.length)) notes.push('Path of Building zeigt gerade keine Treffer. Öffne dort „Trade for these items“ und starte je Slot die Suche.');
  return { imported: slots.reduce((s, x) => s + x.imported, 0), slots, notes, league: data.league, at };
}

/** Lässt Path of Building durchrechnen, was sich mit diesen Kandidaten zusammen ändert. Bezugspunkt ist der dort geöffnete Build. */
export async function pobSimulate(characterId: string, candidateIds: string[]) {
  const cands = candidateIds.map((id) => R.getCandidate(id)).filter((x): x is R.CandidateRow => !!x && x.characterId === characterId);
  if (cands.length !== candidateIds.length) throw notFound('Kandidat');
  const usable = cands.filter((x) => x.item.rawText?.trim());
  const missing = cands.filter((x) => !x.item.rawText?.trim()).map((x) => x.item.name || x.item.baseType || C.slotLabel(x.slot as SlotId));
  if (!usable.length) throw new HttpError(400, 'Für diese Items liegt kein Item-Text vor – Path of Building kann sie so nicht rechnen.');
  const state = await pob.status();
  if (!state.build) throw new HttpError(409, 'In Path of Building ist kein Build geöffnet.');
  const sim = await pob.simulate(usable.map((x) => ({ text: x.item.rawText!, slot: x.source?.pobSlot ?? POB_SLOT_OF[x.slot] })));
  return { build: state.build, stats: sim.stats, placed: sim.placed, unsupported: sim.unsupported, missing, at: new Date().toISOString() };
}

const RANK_STATS = ['FullDPS', 'TotalEHP', 'Life', 'EnergyShield'] as const;
/**
 * Lässt Path of Building die Alternativen eines Slots einzeln durchrechnen – jeweils zusammen mit dem Rest der Einkaufsliste.
 * Die Prozentwerte vergleichen „Rest der Liste + dieses Item“ mit „Rest der Liste“ im dort geöffneten Build.
 */
export async function pobRank(characterId: string, contextIds: string[], optionIds: string[]) {
  const load = (ids: string[]) => {
    const rows = ids.map((id) => R.getCandidate(id)).filter((x): x is R.CandidateRow => !!x && x.characterId === characterId);
    if (rows.length !== ids.length) throw notFound('Kandidat');
    return rows;
  };
  const options = load(optionIds);
  const slot = options[0]!.slot;
  if (options.some((x) => x.slot !== slot)) throw new HttpError(400, 'Die Alternativen müssen zum selben Slot gehören.');
  const rest = load(contextIds).filter((x) => x.slot !== slot);
  const name = (x: R.CandidateRow) => x.item.name || x.item.baseType || C.slotLabel(x.slot as SlotId);
  const text = (x: R.CandidateRow) => ({ text: x.item.rawText!, slot: x.source?.pobSlot ?? POB_SLOT_OF[x.slot] });
  const usable = (x: R.CandidateRow) => !!x.item.rawText?.trim();
  const missing = [...rest, ...options].filter((x) => !usable(x)).map(name);
  if (!options.some(usable)) throw new HttpError(400, 'Für diese Items liegt kein Item-Text vor – Path of Building kann sie so nicht rechnen.');
  const state = await pob.status();
  if (!state.build) throw new HttpError(409, 'In Path of Building ist kein Build geöffnet.');
  const ctxItems = rest.filter(usable).map(text);
  const base = ctxItems.length ? (await pob.simulate(ctxItems)).stats : null;
  const results: { candidateId: string; pct: Record<string, number | null>; unsupported: boolean }[] = [];
  for (const o of options.filter(usable)) {
    const sim = await pob.simulate([...ctxItems, text(o)]);
    const pct: Record<string, number | null> = {};
    for (const k of RANK_STATS) {
      const from = base ? base[k]?.after : sim.stats[k]?.before;
      const to = sim.stats[k]?.after;
      pct[k] = from != null && to != null && from > 0 ? Math.round((to / from - 1) * 1000) / 10 : null;
    }
    results.push({ candidateId: o.id, pct, unsupported: sim.unsupported.length > 0 });
  }
  return { build: state.build, slot, withList: rest.filter(usable).map(name), results, missing, at: new Date().toISOString() };
}

// ------------------------------------------------------------------ Trade
export function tradeLink(filter: C.TradeFilterSpec) {
  const settings = R.getSettings();
  const link = C.buildTradeLink(filter, settings.tradeLinkMode);
  return { filter, link, sections: C.describeFilter(filter), mode: settings.tradeLinkMode };
}
export function interpretTrade(characterId: string, text: string) {
  const c = ctx(characterId);
  const intent = C.parseTradeRequest(text);
  const out = C.filterFromIntent(intent, { state: c.state, target: c.target, rules: c.rules, gd, league: c.league });
  if (intent.category === 'tablet') {
    const t = c.rules.tablet.types.find((x) => x.mechanic === intent.tabletType || x.name.startsWith(intent.tabletType ?? '~'));
    const extra = intent.wanted.map((w) => w.template);
    const tf = C.tabletFilter(gd, c.league, t?.id ?? 'common', t?.name ?? 'Tablet', extra, []);
    if (tf.filter.groups[0]!.filters.length) {
      out.filter.groups = [{ type: 'and', filters: intent.wanted.map((w) => C.mapStat(gd, w.template, 'gewünscht')) }, { type: 'count', min: 1, label: 'passend zum Tablet-Typ (optional)', filters: tf.filter.groups[0]!.filters.filter((f) => !extra.includes(f.text)) }].filter((g) => g.filters.length) as C.TradeStatGroup[];
      if (!out.filter.groups.length) out.filter.groups = [{ type: 'and', filters: [] }];
    }
  }
  return { intent, explanation: out.explanation, recommendation: out.recommendation ?? null, ...tradeLink(out.filter) };
}

// ------------------------------------------------------------------ Budget, Leveling, Farming
export function budgetPlan(characterId: string, opts: C.BudgetOptions & { maxAmount?: number } = {}) {
  const c = ctx(characterId);
  const b = budgetInfo(c);
  const a = analysis(characterId);
  // Ein ausdrücklich genannter Höchstbetrag gilt wie genannt – auch wenn weniger hinterlegt ist (die Antwort weist darauf hin)
  const total = opts.maxAmount ?? b.total.total;
  const plan = C.planBudget(a.optimizer.recommendations.filter((r) => r.status === 'open'), total, b.ref, opts);
  return { ...b, plan, planned: total, recommendations: a.optimizer.recommendations };
}

export function leveling(characterId: string, targetLevel?: number, assessment?: Partial<C.SelfAssessment>) {
  const c = ctx(characterId);
  const a = { ...c.meta.assessment, ...(assessment ?? {}) };
  if (assessment) R.patchCharacterMeta(characterId, { assessment: a });
  if (targetLevel && targetLevel !== c.meta.targetLevel) R.patchCharacterMeta(characterId, { targetLevel });
  const tl = targetLevel ?? c.meta.targetLevel ?? Math.min(c.rules.levelCap, c.state.level < 75 ? 75 : c.state.level < 90 ? 90 : 100);
  const endgame = C.buildProgress(c.state, c.target, c.rules, gd).find((p) => p.id === 'endgame');
  const plan = C.levelingPlan({ state: c.state, target: c.target, rules: c.rules, gd, targetLevel: tl, assessment: a, endgame, league: c.league });
  return { plan, assessment: a, endgame, links: { waystone: tradeLink(plan.waystone.filter), tablets: plan.tablets.map((t) => tradeLink(t.filter)) } };
}

export function farming(characterId: string, assessment?: Partial<C.SelfAssessment>) {
  const c = ctx(characterId);
  const a = { ...c.meta.assessment, ...(assessment ?? {}) };
  if (assessment) R.patchCharacterMeta(characterId, { assessment: a });
  const strategies = C.farmingStrategies({ state: c.state, target: c.target, rules: c.rules, gd, assessment: a, league: c.league });
  return { strategies, assessment: a, templates: R.listFarmingTemplates() };
}

// ------------------------------------------------------------------ Demo-Modus
export function loadDemo(): string {
  const existing = R.listCharacters().find((x) => x.isDemo);
  if (existing) { R.setActiveCharacterId(existing.id); return existing.id; }
  const rules = R.activeGameVersion().rules;
  const id = createCharacter(C.buildDemoCharacter(gd, rules), { isDemo: true, origin: 'demo', label: 'Demo-Charakter geladen' });
  const buildId = R.saveBuild(undefined, id, C.buildDemoTarget(gd, rules));
  R.patchCharacterMeta(id, { activeBuildId: buildId, targetLevel: 90 });
  R.saveHoldings(id, C.DEMO_BUDGET);
  for (const cand of C.DEMO_CANDIDATE_TEXTS) R.addCandidate(id, 'gloves', C.parseItemText(cand.text, gd, 'demo'), { amount: cand.price[0], currency: cand.price[1] }, cand.note);
  return id;
}
export function removeDemo() {
  for (const ch of R.listCharacters().filter((x) => x.isDemo)) R.deleteCharacter(ch.id);
}

export function exportCharacter(characterId: string) {
  const c = ctx(characterId);
  return { format: 'exile-companion', version: 1, exportedAt: new Date().toISOString(), gameVersion: c.rules.version, league: c.league, character: c.state, build: c.target ?? null };
}

// ------------------------------------------------------------------ Manuelle Item-Eingabe
export interface ItemDraft {
  id?: string; name?: string; baseType?: string; category?: C.ItemCategory; rarity?: C.Rarity; itemLevel?: number | null; quality?: number | null;
  corrupted?: boolean; sockets?: number | null; runes?: string[]; requirements?: C.Requirements; props?: C.ItemProps;
  mods?: { kind?: C.ModKind; text: string }[]; purchasePrice?: Price | null; note?: string | null;
}
export function slotCategory(slot: string): C.ItemCategory {
  if (/^ring/.test(slot)) return 'ring';
  if (/^weapon/.test(slot)) return 'weapon';
  if (/^offhand/.test(slot)) return 'focus';
  if (/^jewel/.test(slot)) return 'jewel';
  if (/^charm/.test(slot)) return 'charm';
  if (/^rune/.test(slot)) return 'other';
  return (['helmet', 'body', 'gloves', 'boots', 'belt', 'amulet', 'lifeFlask', 'manaFlask'] as const).find((c) => c === slot) ?? 'other';
}
/** Baut aus Formularwerten ein vollständiges Item; Modifikatoren werden wie beim Text-Import gegen die Spieldaten erkannt. */
export function itemFromDraft(d: ItemDraft, slot: SlotId): Item {
  const base = gd.findBase(d.baseType);
  const category = d.category ?? gd.categoryOfBase(base) ?? slotCategory(slot);
  const item: Item = {
    ...C.emptyItem(slot, category),
    name: d.name?.trim() ?? '', baseType: d.baseType?.trim() ?? '', rarity: d.rarity ?? 'rare',
    requirements: { ...(base ? { level: base.req.level || undefined, str: base.req.str || undefined, dex: base.req.dex || undefined, int: base.req.int || undefined } : {}), ...(d.requirements ?? {}) },
    props: d.props ?? {},
    mods: (d.mods ?? []).filter((m) => m.text?.trim()).map((m) => C.modFromText(m.text.trim(), m.kind ?? 'explicit')),
  };
  if (d.itemLevel) item.itemLevel = d.itemLevel;
  if (d.quality) item.quality = d.quality;
  if (d.corrupted) item.corrupted = true;
  if (d.sockets) item.sockets = d.sockets;
  if (d.runes?.length) item.runes = d.runes.filter(Boolean);
  if (d.purchasePrice) item.purchasePrice = d.purchasePrice;
  if (d.note) item.note = d.note;
  return C.finalizeItem(item, gd);
}
