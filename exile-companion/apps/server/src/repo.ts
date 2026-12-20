// Repositories: Abbildung der Domänenobjekte auf die Tabellen. Keine Fachlogik.
import { randomUUID } from 'node:crypto';
import {
  DEFAULT_RULES, emptyMultipliers, emptyStats,
  type CharacterState, type CurrencyHolding, type CurrencyRate, type GameRules, type Item, type ItemMod, type PassiveTree,
  type SelfAssessment, type SkillSetup, type StateDiff, type TargetBuild, type TradeFilterSpec, type UpgradeRecommendation, DEFAULT_ASSESSMENT,
} from '@exile/core';
import { J, P, all, get, now, run, tx } from './db.ts';

export const uid = (p: string) => `${p}_${randomUUID().replace(/-/g, '').slice(0, 16)}`;

// ------------------------------------------------------------------ User & Einstellungen
export interface Settings {
  tradeLinkMode: 'q-param' | 'path-gzip' | 'none';
  referenceCurrency: string;
  aiModel: string;
  aiEnabled: boolean;
  poeClientId: string;
  poeContact: string;
  ninjaEnabled: boolean;
  /** Verbindung zu Path of Building auf diesem Rechner (nur lokale Installation). */
  pobEnabled: boolean;
}
export const DEFAULT_SETTINGS: Settings = {
  tradeLinkMode: 'none', referenceCurrency: 'divine', aiModel: 'claude-opus-5-5', aiEnabled: true, poeClientId: '', poeContact: '', ninjaEnabled: false, pobEnabled: false,
};
export const USER_ID = 'local';

export function ensureUser() {
  if (!get('SELECT id FROM users WHERE id = ?', USER_ID)) {
    run('INSERT INTO users(id, display_name, settings_json, created_at) VALUES(?,?,?,?)', USER_ID, 'Lokaler Benutzer', J(DEFAULT_SETTINGS), now());
  }
}
export function getSettings(): Settings {
  const row = get<{ settings_json: string }>('SELECT settings_json FROM users WHERE id = ?', USER_ID);
  return { ...DEFAULT_SETTINGS, ...P<Partial<Settings>>(row?.settings_json, {}) };
}
export function saveSettings(patch: Partial<Settings>): Settings {
  const s = { ...getSettings(), ...patch };
  run('UPDATE users SET settings_json = ? WHERE id = ?', J(s), USER_ID);
  return s;
}
export const getActiveCharacterId = () => get<{ active_character_id: string | null }>('SELECT active_character_id FROM users WHERE id = ?', USER_ID)?.active_character_id ?? null;
export const setActiveCharacterId = (id: string | null) => void run('UPDATE users SET active_character_id = ? WHERE id = ?', id, USER_ID);

// ------------------------------------------------------------------ Spielversionen
export interface GameVersionRow { id: string; version: string; patch: string | null; league: string; isActive: boolean; rules: GameRules; gamedata: any; updatedAt: string }
const gvRow = (r: any): GameVersionRow => ({ id: r.id, version: r.version, patch: r.patch, league: r.league, isActive: !!r.is_active, rules: { ...DEFAULT_RULES, ...P(r.rules_json, DEFAULT_RULES) }, gamedata: P(r.gamedata_json, {}), updatedAt: r.updated_at });
export function ensureGameVersion(gamedataMeta: unknown) {
  if (!get('SELECT id FROM game_versions LIMIT 1')) {
    run('INSERT INTO game_versions(id, version, patch, league, is_active, rules_json, gamedata_json, created_at, updated_at) VALUES(?,?,?,?,1,?,?,?,?)',
      uid('gv'), DEFAULT_RULES.version, DEFAULT_RULES.version, DEFAULT_RULES.league, J(DEFAULT_RULES), J(gamedataMeta), now(), now());
  } else {
    run('UPDATE game_versions SET gamedata_json = ? WHERE is_active = 1', J(gamedataMeta));
  }
}
export const listGameVersions = () => all('SELECT * FROM game_versions ORDER BY created_at').map(gvRow);
export function activeGameVersion(): GameVersionRow {
  const r = get('SELECT * FROM game_versions WHERE is_active = 1') ?? get('SELECT * FROM game_versions LIMIT 1');
  return gvRow(r);
}
export function saveGameVersion(id: string | undefined, data: { version: string; patch?: string; league: string; rules: GameRules; activate?: boolean }): GameVersionRow {
  return tx(() => {
    const gid = id ?? uid('gv');
    const rules = { ...data.rules, version: data.version, league: data.league };
    if (id) run('UPDATE game_versions SET version=?, patch=?, league=?, rules_json=?, updated_at=? WHERE id=?', data.version, data.patch ?? null, data.league, J(rules), now(), id);
    else run('INSERT INTO game_versions(id, version, patch, league, is_active, rules_json, gamedata_json, created_at, updated_at) VALUES(?,?,?,?,0,?,?,?,?)', gid, data.version, data.patch ?? null, data.league, J(rules), J(activeGameVersion().gamedata), now(), now());
    if (data.activate) { run('UPDATE game_versions SET is_active = 0'); run('UPDATE game_versions SET is_active = 1 WHERE id = ?', gid); }
    return gvRow(get('SELECT * FROM game_versions WHERE id = ?', gid));
  });
}

// ------------------------------------------------------------------ Charaktere
export interface CharacterMeta {
  id: string; name: string; className: string; ascendancy: string; level: number; league: string; isDemo: boolean; origin: string;
  activeBuildId: string | null; targetLevel: number | null; assessment: SelfAssessment; apiName: string | null; createdAt: string; updatedAt: string;
}
const metaRow = (r: any): CharacterMeta => ({
  id: r.id, name: r.name, className: r.class_name, ascendancy: r.ascendancy, level: r.level, league: r.league, isDemo: !!r.is_demo, origin: r.origin,
  activeBuildId: r.active_build_id, targetLevel: r.target_level, assessment: { ...DEFAULT_ASSESSMENT, ...P(r.assessment_json, {}) }, apiName: r.api_name,
  createdAt: r.created_at, updatedAt: r.updated_at,
});
export const listCharacters = () => all('SELECT * FROM characters WHERE user_id = ? ORDER BY updated_at DESC', USER_ID).map(metaRow);
export function getCharacterMeta(id: string): CharacterMeta | undefined {
  const r = get('SELECT * FROM characters WHERE id = ?', id);
  return r ? metaRow(r) : undefined;
}

function insertItems(characterId: string, items: Item[]) {
  items.forEach((it, pos) => {
    const id = uid('it');
    run(
      `INSERT INTO equipped_items(id, character_id, slot, position, name, base_type, item_class, category, rarity, item_level, quality, corrupted, sockets,
        req_json, runes_json, props_json, purchase_price_json, market_value_json, raw_text, origin, note) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)`,
      id, characterId, it.slot ?? null, pos, it.name, it.baseType, it.itemClass ?? null, it.category, it.rarity, it.itemLevel ?? null, it.quality ?? null,
      it.corrupted === undefined ? null : it.corrupted ? 1 : 0, it.sockets ?? null, J(it.requirements), it.runes ? J(it.runes) : null, J(it.props),
      it.purchasePrice ? J(it.purchasePrice) : null, it.marketValue ? J(it.marketValue) : null, it.rawText ?? null, it.origin, it.note ?? null,
    );
    it.mods.forEach((m, mp) => {
      const flags = { crafted: m.crafted, fractured: m.fractured, desecrated: m.desecrated, approximate: m.approximate };
      run('INSERT INTO item_modifiers(item_id, position, kind, text, template, values_json, affix, mod_group, tier_json, trade_hash, flags_json) VALUES(?,?,?,?,?,?,?,?,?,?,?)',
        id, mp, m.kind, m.text, m.template, J(m.values), m.affix ?? null, m.group ?? null, m.tier ? J(m.tier) : null, m.tradeHash ?? null, J(flags));
    });
  });
}
function loadItems(characterId: string): Item[] {
  const mods = all('SELECT m.* FROM item_modifiers m JOIN equipped_items i ON i.id = m.item_id WHERE i.character_id = ? ORDER BY m.item_id, m.position', characterId);
  const byItem = new Map<string, ItemMod[]>();
  for (const m of mods) {
    const flags = P<Partial<ItemMod>>(m.flags_json, {});
    const mod: ItemMod = { kind: m.kind, text: m.text, template: m.template, values: P(m.values_json, []), ...(m.affix ? { affix: m.affix } : {}), ...(m.mod_group ? { group: m.mod_group } : {}), ...(m.tier_json ? { tier: P(m.tier_json, undefined as any) } : {}), ...(m.trade_hash ? { tradeHash: m.trade_hash } : {}) };
    for (const k of ['crafted', 'fractured', 'desecrated', 'approximate'] as const) if (flags[k]) mod[k] = true;
    (byItem.get(m.item_id) ?? byItem.set(m.item_id, []).get(m.item_id)!).push(mod);
  }
  return all('SELECT * FROM equipped_items WHERE character_id = ? ORDER BY position', characterId).map((r): Item => ({
    id: r.id, ...(r.slot ? { slot: r.slot } : {}), name: r.name, baseType: r.base_type, ...(r.item_class ? { itemClass: r.item_class } : {}), category: r.category, rarity: r.rarity,
    ...(r.item_level != null ? { itemLevel: r.item_level } : {}), requirements: P(r.req_json, {}), ...(r.quality != null ? { quality: r.quality } : {}),
    ...(r.corrupted != null ? { corrupted: !!r.corrupted } : {}), ...(r.sockets != null ? { sockets: r.sockets } : {}), ...(r.runes_json ? { runes: P(r.runes_json, []) } : {}),
    props: P(r.props_json, {}), mods: byItem.get(r.id) ?? [], ...(r.purchase_price_json ? { purchasePrice: P(r.purchase_price_json, undefined as any) } : {}),
    ...(r.market_value_json ? { marketValue: P(r.market_value_json, undefined as any) } : {}), ...(r.raw_text ? { rawText: r.raw_text } : {}), origin: r.origin, ...(r.note ? { note: r.note } : {}),
  }));
}
function insertSkills(ownerType: 'character' | 'build', ownerId: string, skills: SkillSetup[]) {
  skills.forEach((s, pos) => {
    const id = uid('sk');
    run('INSERT INTO skills(id, owner_type, owner_id, position, name, level, quality, support_slots, spirit_cost, req_str, req_dex, req_int, req_level, weapon_set, enabled, is_main, note) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
      id, ownerType, ownerId, pos, s.name, s.level, s.quality, s.supportSlots, s.spiritCost, s.reqStr, s.reqDex, s.reqInt, s.reqLevel, String(s.weaponSet), s.enabled ? 1 : 0, s.isMain ? 1 : 0, s.note ?? null);
    s.supports.forEach((g, gp) => run('INSERT INTO support_gems(skill_id, position, name, level, req_str, req_dex, req_int) VALUES(?,?,?,?,?,?,?)', id, gp, g.name, g.level ?? null, g.reqStr ?? null, g.reqDex ?? null, g.reqInt ?? null));
  });
}
function loadSkills(ownerType: 'character' | 'build', ownerId: string): SkillSetup[] {
  const gems = all('SELECT g.* FROM support_gems g JOIN skills s ON s.id = g.skill_id WHERE s.owner_type = ? AND s.owner_id = ? ORDER BY g.skill_id, g.position', ownerType, ownerId);
  return all('SELECT * FROM skills WHERE owner_type = ? AND owner_id = ? ORDER BY position', ownerType, ownerId).map((r): SkillSetup => ({
    id: r.id, name: r.name, level: r.level, quality: r.quality, supportSlots: r.support_slots, spiritCost: r.spirit_cost, reqStr: r.req_str, reqDex: r.req_dex, reqInt: r.req_int,
    reqLevel: r.req_level, weaponSet: r.weapon_set === 'both' ? 'both' : (Number(r.weapon_set) as 1 | 2), enabled: !!r.enabled, ...(r.is_main ? { isMain: true } : {}), ...(r.note ? { note: r.note } : {}),
    supports: gems.filter((g) => g.skill_id === r.id).map((g) => ({ name: g.name, ...(g.level != null ? { level: g.level } : {}), ...(g.req_str != null ? { reqStr: g.req_str } : {}), ...(g.req_dex != null ? { reqDex: g.req_dex } : {}), ...(g.req_int != null ? { reqInt: g.req_int } : {}) })),
  }));
}
function deleteSkills(ownerType: string, ownerId: string) { run('DELETE FROM skills WHERE owner_type = ? AND owner_id = ?', ownerType, ownerId); }
function saveTree(ownerType: string, ownerId: string, tree: PassiveTree | undefined) {
  run('DELETE FROM passive_trees WHERE owner_type = ? AND owner_id = ?', ownerType, ownerId);
  if (tree) run('INSERT INTO passive_trees(owner_type, owner_id, tree_version, class_id, ascendancy, nodes_json, url, notes, stages_json) VALUES(?,?,?,?,?,?,?,?,?)', ownerType, ownerId, tree.treeVersion ?? null, tree.classId ?? null, tree.ascendancy ?? null, J(tree.nodes ?? []), tree.url ?? null, tree.notes ?? null, tree.stages?.length ? J(tree.stages) : null);
}
function loadTree(ownerType: string, ownerId: string): PassiveTree | undefined {
  const r = get('SELECT * FROM passive_trees WHERE owner_type = ? AND owner_id = ?', ownerType, ownerId);
  if (!r) return undefined;
  return { ...(r.tree_version ? { treeVersion: r.tree_version } : {}), ...(r.class_id ? { classId: r.class_id } : {}), ...(r.ascendancy ? { ascendancy: r.ascendancy } : {}), nodes: P(r.nodes_json, []), ...(r.url ? { url: r.url } : {}), ...(r.notes ? { notes: r.notes } : {}), ...(r.stages_json ? { stages: P(r.stages_json, []) } : {}) };
}

export function createCharacter(state: CharacterState, opts: { isDemo?: boolean; origin?: string; apiName?: string } = {}): string {
  return tx(() => {
    const id = uid('ch');
    run(`INSERT INTO characters(id, user_id, name, class_name, ascendancy, level, league, is_demo, origin, stats_json, custom_stats_json, multipliers_json, game_version_id, api_name, created_at, updated_at)
         VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)`,
      id, USER_ID, state.name, state.className, state.ascendancy, state.level, state.league, opts.isDemo ? 1 : 0, opts.origin ?? 'manual', J(state.stats), J(state.customStats), J(state.multipliers), activeGameVersion().id, opts.apiName ?? null, now(), now());
    insertItems(id, state.items);
    insertSkills('character', id, state.skills);
    saveTree('character', id, state.tree);
    return id;
  });
}
export function loadState(id: string): CharacterState | undefined {
  const r = get('SELECT * FROM characters WHERE id = ?', id);
  if (!r) return undefined;
  return {
    name: r.name, className: r.class_name, ascendancy: r.ascendancy, level: r.level, league: r.league,
    stats: { ...emptyStats(), ...P(r.stats_json, {}) }, customStats: P(r.custom_stats_json, []), multipliers: { ...emptyMultipliers(), ...P(r.multipliers_json, {}) },
    items: loadItems(id), skills: loadSkills('character', id), tree: loadTree('character', id),
  };
}
export function saveState(id: string, state: CharacterState): void {
  tx(() => {
    run('UPDATE characters SET name=?, class_name=?, ascendancy=?, level=?, league=?, stats_json=?, custom_stats_json=?, multipliers_json=?, updated_at=? WHERE id=?',
      state.name, state.className, state.ascendancy, state.level, state.league, J(state.stats), J(state.customStats), J(state.multipliers), now(), id);
    run('DELETE FROM equipped_items WHERE character_id = ?', id);
    insertItems(id, state.items);
    deleteSkills('character', id);
    insertSkills('character', id, state.skills);
    saveTree('character', id, state.tree);
  });
}
export function patchCharacterMeta(id: string, patch: { activeBuildId?: string | null; targetLevel?: number | null; assessment?: SelfAssessment; apiName?: string | null; origin?: string }) {
  if ('activeBuildId' in patch) run('UPDATE characters SET active_build_id = ? WHERE id = ?', patch.activeBuildId ?? null, id);
  if ('targetLevel' in patch) run('UPDATE characters SET target_level = ? WHERE id = ?', patch.targetLevel ?? null, id);
  if (patch.assessment) run('UPDATE characters SET assessment_json = ? WHERE id = ?', J(patch.assessment), id);
  if ('apiName' in patch) run('UPDATE characters SET api_name = ? WHERE id = ?', patch.apiName ?? null, id);
  if (patch.origin) run('UPDATE characters SET origin = ? WHERE id = ?', patch.origin, id);
}
export function deleteCharacter(id: string) {
  tx(() => {
    for (const b of all<{ id: string }>('SELECT id FROM builds WHERE character_id = ?', id)) deleteBuild(b.id);
    deleteSkills('character', id);
    run('DELETE FROM passive_trees WHERE owner_type = ? AND owner_id = ?', 'character', id);
    run('DELETE FROM characters WHERE id = ?', id);
    if (getActiveCharacterId() === id) setActiveCharacterId(listCharacters()[0]?.id ?? null);
  });
}

// ------------------------------------------------------------------ Snapshots (Historie, gespeicherte Ausrüstungsstände)
export interface SnapshotRow { id: string; characterId: string; createdAt: string; kind: string; label: string; source: string; summary: string[]; diff: StateDiff | null }
export function addSnapshot(characterId: string, kind: string, label: string, state: CharacterState, diff?: StateDiff | null, source = ''): string {
  const id = uid('sn');
  run('INSERT INTO character_snapshots(id, character_id, created_at, kind, label, source, summary_json, state_json, diff_json) VALUES(?,?,?,?,?,?,?,?,?)',
    id, characterId, now(), kind, label, source, J(diff?.summary ?? []), J(state), diff ? J(diff) : null);
  return id;
}
export const listSnapshots = (characterId: string, kind?: string): SnapshotRow[] =>
  all(`SELECT id, character_id, created_at, kind, label, source, summary_json, diff_json FROM character_snapshots WHERE character_id = ? ${kind ? 'AND kind = ?' : ''} ORDER BY created_at DESC, rowid DESC`, ...(kind ? [characterId, kind] : [characterId]))
    .map((r) => ({ id: r.id, characterId: r.character_id, createdAt: r.created_at, kind: r.kind, label: r.label, source: r.source, summary: summaryLines(P(r.summary_json, [])), diff: P(r.diff_json, null) }));
/** Die Zusammenfassung eines Vergleichs ist ein Satz; ältere Einträge können bereits eine Liste sein. */
const summaryLines = (v: unknown): string[] => (Array.isArray(v) ? v.map(String) : typeof v === 'string' && v.trim() ? [v] : []);
export function getSnapshotState(id: string): { characterId: string; label: string; state: CharacterState } | undefined {
  const r = get('SELECT character_id, label, state_json FROM character_snapshots WHERE id = ?', id);
  return r ? { characterId: r.character_id, label: r.label, state: P(r.state_json, undefined as any) } : undefined;
}
export const deleteSnapshot = (id: string) => void run('DELETE FROM character_snapshots WHERE id = ?', id);

// ------------------------------------------------------------------ Builds (Ziel-Builds)
export interface BuildRow { id: string; characterId: string | null; createdAt: string; updatedAt: string; build: TargetBuild }
function buildRow(r: any): BuildRow {
  return {
    id: r.id, characterId: r.character_id, createdAt: r.created_at, updatedAt: r.updated_at,
    build: {
      name: r.name, sourceType: r.source_type, ...(r.source_ref ? { sourceRef: r.source_ref } : {}), ...(r.class_name ? { className: r.class_name } : {}), ...(r.ascendancy ? { ascendancy: r.ascendancy } : {}),
      ...(r.target_level != null ? { targetLevel: r.target_level } : {}), targetStats: P(r.target_stats_json, {}), targetCustomStats: P(r.target_custom_json, []), items: P(r.items_json, []),
      skills: loadSkills('build', r.id), tree: loadTree('build', r.id), ...(r.notes ? { notes: r.notes } : {}),
    },
  };
}
export const listBuilds = (characterId: string) => all('SELECT * FROM builds WHERE character_id = ? ORDER BY updated_at DESC', characterId).map(buildRow);
export function getBuild(id: string): BuildRow | undefined {
  const r = get('SELECT * FROM builds WHERE id = ?', id);
  return r ? buildRow(r) : undefined;
}
export function saveBuild(id: string | undefined, characterId: string, b: TargetBuild): string {
  return tx(() => {
    const bid = id ?? uid('bd');
    const vals = [b.name, b.sourceType, b.sourceRef ?? null, b.className ?? null, b.ascendancy ?? null, b.targetLevel ?? null, J(b.targetStats ?? {}), J(b.targetCustomStats ?? []), J(b.items ?? []), b.notes ?? null];
    if (id) run('UPDATE builds SET name=?, source_type=?, source_ref=?, class_name=?, ascendancy=?, target_level=?, target_stats_json=?, target_custom_json=?, items_json=?, notes=?, updated_at=? WHERE id=?', ...vals, now(), id);
    else run('INSERT INTO builds(id, user_id, character_id, name, source_type, source_ref, class_name, ascendancy, target_level, target_stats_json, target_custom_json, items_json, notes, created_at, updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', bid, USER_ID, characterId, ...vals, now(), now());
    deleteSkills('build', bid);
    insertSkills('build', bid, b.skills ?? []);
    saveTree('build', bid, b.tree);
    return bid;
  });
}
export function deleteBuild(id: string) {
  tx(() => {
    deleteSkills('build', id);
    run('DELETE FROM passive_trees WHERE owner_type = ? AND owner_id = ?', 'build', id);
    run('UPDATE characters SET active_build_id = NULL WHERE active_build_id = ?', id);
    run('DELETE FROM attachments WHERE build_id = ?', id);
    run('DELETE FROM builds WHERE id = ?', id);
  });
}

// ------------------------------------------------------------------ Empfehlungen
export interface RecommendationRow { id: string; status: 'open' | 'done' | 'dismissed'; createdAt: string; rec: UpgradeRecommendation }
/** Ersetzt die offenen Empfehlungen; Status „erledigt/verworfen“ bleibt je Slot erhalten, solange der Titel gleich bleibt. */
export function syncRecommendations(characterId: string, buildId: string | null, recs: UpgradeRecommendation[]): RecommendationRow[] {
  return tx(() => {
    const old = all('SELECT id, slot, title, status, created_at FROM upgrade_recommendations WHERE character_id = ?', characterId);
    run('DELETE FROM upgrade_recommendations WHERE character_id = ?', characterId);
    return recs.map((rec) => {
      const prev = old.find((o) => o.slot === rec.slot && o.title === rec.title);
      const id = prev?.id ?? rec.id;
      const status = (prev?.status ?? 'open') as RecommendationRow['status'];
      const createdAt = prev?.created_at ?? now();
      run('INSERT INTO upgrade_recommendations(id, character_id, build_id, slot, priority, score, title, status, data_json, created_at, updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)',
        id, characterId, buildId, rec.slot, rec.priority, rec.score, rec.title, status, J({ ...rec, id }), createdAt, now());
      return { id, status, createdAt, rec: { ...rec, id } };
    });
  });
}
export const setRecommendationStatus = (id: string, status: string) => void run('UPDATE upgrade_recommendations SET status = ?, updated_at = ? WHERE id = ?', status, now(), id);

// ------------------------------------------------------------------ Trade-Profile
export interface TradeProfile { id: string; characterId: string | null; name: string; requestText: string | null; filter: TradeFilterSpec; createdAt: string; updatedAt: string }
const tpRow = (r: any): TradeProfile => ({ id: r.id, characterId: r.character_id, name: r.name, requestText: r.request_text, filter: P(r.filter_json, undefined as any), createdAt: r.created_at, updatedAt: r.updated_at });
export const listTradeProfiles = () => all('SELECT * FROM trade_search_profiles WHERE user_id = ? ORDER BY updated_at DESC', USER_ID).map(tpRow);
export function saveTradeProfile(id: string | undefined, d: { characterId?: string | null; name: string; requestText?: string | null; filter: TradeFilterSpec }): TradeProfile {
  const pid = id ?? uid('tp');
  if (id) run('UPDATE trade_search_profiles SET name=?, request_text=?, filter_json=?, updated_at=? WHERE id=?', d.name, d.requestText ?? null, J(d.filter), now(), id);
  else run('INSERT INTO trade_search_profiles(id, user_id, character_id, name, request_text, filter_json, created_at, updated_at) VALUES(?,?,?,?,?,?,?,?)', pid, USER_ID, d.characterId ?? null, d.name, d.requestText ?? null, J(d.filter), now(), now());
  return tpRow(get('SELECT * FROM trade_search_profiles WHERE id = ?', pid));
}
export const deleteTradeProfile = (id: string) => void run('DELETE FROM trade_search_profiles WHERE id = ?', id);

// ------------------------------------------------------------------ Farming-Vorlagen
export interface FarmingTemplate { id: string; name: string; type: string; notes: string | null; data: any; createdAt: string; updatedAt: string }
const ftRow = (r: any): FarmingTemplate => ({ id: r.id, name: r.name, type: r.type, notes: r.notes, data: P(r.data_json, {}), createdAt: r.created_at, updatedAt: r.updated_at });
export const listFarmingTemplates = () => all('SELECT * FROM farming_strategies WHERE user_id = ? ORDER BY updated_at DESC', USER_ID).map(ftRow);
export function saveFarmingTemplate(id: string | undefined, d: { name: string; type: string; notes?: string | null; data: unknown }): FarmingTemplate {
  const fid = id ?? uid('fs');
  if (id) run('UPDATE farming_strategies SET name=?, type=?, notes=?, data_json=?, updated_at=? WHERE id=?', d.name, d.type, d.notes ?? null, J(d.data), now(), id);
  else run('INSERT INTO farming_strategies(id, user_id, name, type, notes, data_json, created_at, updated_at) VALUES(?,?,?,?,?,?,?,?)', fid, USER_ID, d.name, d.type, d.notes ?? null, J(d.data), now(), now());
  return ftRow(get('SELECT * FROM farming_strategies WHERE id = ?', fid));
}
export const deleteFarmingTemplate = (id: string) => void run('DELETE FROM farming_strategies WHERE id = ?', id);

// ------------------------------------------------------------------ Budget & Kurse
export const getHoldings = (characterId: string): CurrencyHolding[] => all('SELECT currency, amount FROM currency_budgets WHERE character_id = ? ORDER BY currency', characterId).map((r) => ({ currency: r.currency, amount: r.amount }));
export function saveHoldings(characterId: string, holdings: CurrencyHolding[]) {
  tx(() => {
    run('DELETE FROM currency_budgets WHERE character_id = ?', characterId);
    for (const h of holdings) if (h.currency && Number.isFinite(h.amount)) run('INSERT OR REPLACE INTO currency_budgets(character_id, currency, amount, updated_at) VALUES(?,?,?,?)', characterId, h.currency.toLowerCase().trim(), h.amount, now());
  });
}
export const getRates = (league: string): CurrencyRate[] => all('SELECT * FROM currency_rates WHERE league = ? ORDER BY currency', league).map((r) => ({ currency: r.currency, ref: r.ref, value: r.value, source: r.source, fetchedAt: r.fetched_at }));
export function saveRate(league: string, r: CurrencyRate) {
  run('INSERT INTO currency_rates(league, currency, ref, value, source, fetched_at) VALUES(?,?,?,?,?,?) ON CONFLICT(league, currency, ref) DO UPDATE SET value=excluded.value, source=excluded.source, fetched_at=excluded.fetched_at',
    league, r.currency.toLowerCase().trim(), r.ref, r.value, r.source, r.fetchedAt);
}
export const deleteRate = (league: string, currency: string, ref: string) => void run('DELETE FROM currency_rates WHERE league = ? AND currency = ? AND ref = ?', league, currency, ref);

// ------------------------------------------------------------------ Käufe & Kandidaten
export interface PurchaseRow { id: string; characterId: string; createdAt: string; slot: string | null; itemName: string; item: Item; replaced: Item | null; price: { amount: number; currency: string } | null; simulated: boolean; applied: boolean; note: string | null }
const puRow = (r: any): PurchaseRow => ({ id: r.id, characterId: r.character_id, createdAt: r.created_at, slot: r.slot, itemName: r.item_name, item: P(r.item_json, undefined as any), replaced: P(r.replaced_json, null), price: r.price_amount != null ? { amount: r.price_amount, currency: r.price_currency } : null, simulated: !!r.simulated, applied: !!r.applied, note: r.note });
export const listPurchases = (characterId: string) => all('SELECT * FROM purchase_history WHERE character_id = ? ORDER BY created_at DESC, rowid DESC', characterId).map(puRow);
export function addPurchase(d: { characterId: string; slot?: string; item: Item; replaced?: Item; price?: { amount: number; currency: string }; simulated: boolean; applied: boolean; note?: string }): PurchaseRow {
  const id = uid('pu');
  run('INSERT INTO purchase_history(id, character_id, created_at, slot, item_name, item_json, replaced_json, price_amount, price_currency, simulated, applied, note) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
    id, d.characterId, now(), d.slot ?? null, d.item.name || d.item.baseType, J(d.item), d.replaced ? J(d.replaced) : null, d.price?.amount ?? null, d.price?.currency ?? null, d.simulated ? 1 : 0, d.applied ? 1 : 0, d.note ?? null);
  return puRow(get('SELECT * FROM purchase_history WHERE id = ?', id));
}
export const getPurchase = (id: string) => { const r = get('SELECT * FROM purchase_history WHERE id = ?', id); return r ? puRow(r) : undefined; };
export const markPurchaseApplied = (id: string) => void run('UPDATE purchase_history SET applied = 1, simulated = 0 WHERE id = ?', id);
export const deletePurchase = (id: string) => void run('DELETE FROM purchase_history WHERE id = ?', id);

/** Woher ein Kandidat stammt, wenn er nicht von Hand eingetragen wurde. */
export interface CandidateSource { kind: 'pob'; pobSlot: string; trader: string | null; whisper: string | null; tradeId: string | null; rank: number | null; league: string | null; at: string }
export interface CandidateRow { id: string; characterId: string; slot: string; item: Item; price: { amount: number; currency: string } | null; note: string | null; source: CandidateSource | null; createdAt: string }
const caRow = (r: any): CandidateRow => ({ id: r.id, characterId: r.character_id, slot: r.slot, item: P(r.item_json, undefined as any), price: P(r.price_json, null), note: r.note, source: P(r.source_json, null), createdAt: r.created_at });
export const listCandidates = (characterId: string) => all('SELECT * FROM candidate_items WHERE character_id = ? ORDER BY created_at DESC, rowid DESC', characterId).map(caRow);
export const getCandidate = (id: string) => { const r = get('SELECT * FROM candidate_items WHERE id = ?', id); return r ? caRow(r) : undefined; };
export function addCandidate(characterId: string, slot: string, item: Item, price?: { amount: number; currency: string } | null, note?: string | null, source?: CandidateSource | null): CandidateRow {
  const id = uid('ca');
  run('INSERT INTO candidate_items(id, character_id, slot, item_json, price_json, note, source_json, created_at) VALUES(?,?,?,?,?,?,?,?)', id, characterId, slot, J(item), price ? J(price) : null, note ?? null, source ? J(source) : null, now());
  return getCandidate(id)!;
}
/** Entfernt die aus Path of Building übernommenen Kandidaten eines Slots (von Hand eingetragene bleiben). */
export const deleteImportedCandidates = (characterId: string, slot: string) => void run('DELETE FROM candidate_items WHERE character_id = ? AND slot = ? AND source_json IS NOT NULL', characterId, slot);
export function updateCandidate(id: string, patch: { slot?: string; price?: { amount: number; currency: string } | null; note?: string | null }) {
  if (patch.slot) run('UPDATE candidate_items SET slot = ? WHERE id = ?', patch.slot, id);
  if ('price' in patch) run('UPDATE candidate_items SET price_json = ? WHERE id = ?', patch.price ? J(patch.price) : null, id);
  if ('note' in patch) run('UPDATE candidate_items SET note = ? WHERE id = ?', patch.note ?? null, id);
}
export const deleteCandidate = (id: string) => void run('DELETE FROM candidate_items WHERE id = ?', id);

// ------------------------------------------------------------------ Chat & ausstehende Aktionen
export interface ChatMessage { id: string; role: 'user' | 'assistant'; content: string; meta: any; createdAt: string }
export const listChat = (characterId: string, limit = 200): ChatMessage[] => all('SELECT * FROM (SELECT *, rowid AS rid FROM chat_messages WHERE character_id = ? ORDER BY rowid DESC LIMIT ?) ORDER BY rid', characterId, limit).map((r) => ({ id: r.id, role: r.role, content: r.content, meta: P(r.meta_json, {}), createdAt: r.created_at }));
export function addChat(characterId: string, role: 'user' | 'assistant', content: string, meta: unknown = {}): ChatMessage {
  const id = uid('cm');
  const createdAt = now();
  run('INSERT INTO chat_messages(id, character_id, role, content, meta_json, created_at) VALUES(?,?,?,?,?,?)', id, characterId, role, content, J(meta), createdAt);
  return { id, role, content, meta, createdAt };
}
export const clearChat = (characterId: string) => void run('DELETE FROM chat_messages WHERE character_id = ?', characterId);

export interface PendingAction { id: string; characterId: string; kind: string; summary: string; payload: any; status: 'pending' | 'confirmed' | 'rejected'; origin: string; createdAt: string; resolvedAt: string | null }
const paRow = (r: any): PendingAction => ({ id: r.id, characterId: r.character_id, kind: r.kind, summary: r.summary, payload: P(r.payload_json, {}), status: r.status, origin: r.origin, createdAt: r.created_at, resolvedAt: r.resolved_at });
export const listPendingActions = (characterId: string, status = 'pending') => all('SELECT * FROM pending_actions WHERE character_id = ? AND status = ? ORDER BY created_at DESC', characterId, status).map(paRow);
export const getPendingAction = (id: string) => { const r = get('SELECT * FROM pending_actions WHERE id = ?', id); return r ? paRow(r) : undefined; };
export function addPendingAction(characterId: string, kind: string, summary: string, payload: unknown, origin = 'assistant'): PendingAction {
  const id = uid('pa');
  run('INSERT INTO pending_actions(id, character_id, kind, summary, payload_json, origin, created_at) VALUES(?,?,?,?,?,?,?)', id, characterId, kind, summary, J(payload), origin, now());
  return getPendingAction(id)!;
}
export const resolvePendingAction = (id: string, status: 'confirmed' | 'rejected') => void run('UPDATE pending_actions SET status = ?, resolved_at = ? WHERE id = ?', status, now(), id);

// ------------------------------------------------------------------ Datenquellen
export interface DataSourceRow { key: string; name: string; kind: string; description: string; verification: string; enabled: boolean; status: string; lastSuccessAt: string | null; lastCheckedAt: string | null; lastError: string | null; rateLimit: any; docsUrl: string | null }
const dsRow = (r: any): DataSourceRow => ({ key: r.key, name: r.name, kind: r.kind, description: r.description, verification: r.verification, enabled: !!r.enabled, status: r.status, lastSuccessAt: r.last_success_at, lastCheckedAt: r.last_checked_at, lastError: r.last_error, rateLimit: P(r.rate_limit_json, null), docsUrl: r.docs_url });
/** Drei Quellen werden über die Einstellungen geschaltet – dort liegt die Wahrheit, nicht in der Tabelle. */
const SETTING_OF: Record<string, 'ninjaEnabled' | 'aiEnabled' | 'pobEnabled'> = { 'poe-ninja': 'ninjaEnabled', anthropic: 'aiEnabled', 'pob-bridge': 'pobEnabled' };
const withSettings = (d: DataSourceRow): DataSourceRow => (SETTING_OF[d.key] ? { ...d, enabled: getSettings()[SETTING_OF[d.key]!] } : d);
export const listDataSources = () => all('SELECT * FROM data_sources ORDER BY rowid').map(dsRow).map(withSettings);
export const getDataSource = (key: string) => { const r = get('SELECT * FROM data_sources WHERE key = ?', key); return r ? withSettings(dsRow(r)) : undefined; };
export function upsertDataSource(d: { key: string; name: string; kind: string; description: string; verification: string; docsUrl?: string; status?: string }) {
  run(`INSERT INTO data_sources(key, name, kind, description, verification, docs_url, status) VALUES(?,?,?,?,?,?,?)
       ON CONFLICT(key) DO UPDATE SET name=excluded.name, kind=excluded.kind, description=excluded.description, verification=excluded.verification, docs_url=excluded.docs_url`,
    d.key, d.name, d.kind, d.description, d.verification, d.docsUrl ?? null, d.status ?? 'unknown');
}
export function markDataSource(key: string, r: { ok: boolean; error?: string; rateLimit?: unknown; status?: string }) {
  if (r.ok) run('UPDATE data_sources SET status = ?, last_success_at = ?, last_checked_at = ?, last_error = NULL, rate_limit_json = COALESCE(?, rate_limit_json) WHERE key = ?', r.status ?? 'ok', now(), now(), r.rateLimit ? J(r.rateLimit) : null, key);
  else run('UPDATE data_sources SET status = ?, last_checked_at = ?, last_error = ?, rate_limit_json = COALESCE(?, rate_limit_json) WHERE key = ?', r.status ?? 'error', now(), r.error ?? 'Unbekannter Fehler', r.rateLimit ? J(r.rateLimit) : null, key);
}
export const setDataSourceEnabled = (key: string, enabled: boolean) => void run('UPDATE data_sources SET enabled = ? WHERE key = ?', enabled ? 1 : 0, key);

// ------------------------------------------------------------------ Cache & Anhänge
export function cacheGet<T>(key: string): { value: T; fetchedAt: string; fresh: boolean } | undefined {
  const r = get('SELECT * FROM api_cache WHERE key = ?', key);
  if (!r) return undefined;
  return { value: P<T>(r.body, undefined as any), fetchedAt: r.fetched_at, fresh: r.expires_at > now() };
}
export function cacheSet(key: string, value: unknown, ttlSeconds: number) {
  run('INSERT INTO api_cache(key, fetched_at, expires_at, body) VALUES(?,?,?,?) ON CONFLICT(key) DO UPDATE SET fetched_at=excluded.fetched_at, expires_at=excluded.expires_at, body=excluded.body',
    key, now(), new Date(Date.now() + ttlSeconds * 1000).toISOString(), J(value));
}
export const cacheDelete = (prefix: string) => void run('DELETE FROM api_cache WHERE key LIKE ?', `${prefix}%`);

export interface AttachmentRow { id: string; characterId: string | null; buildId: string | null; purpose: string; filename: string; mime: string; note: string | null; extraction: any; createdAt: string; size: number }
const atRow = (r: any): AttachmentRow => ({ id: r.id, characterId: r.character_id, buildId: r.build_id, purpose: r.purpose, filename: r.filename, mime: r.mime, note: r.note, extraction: P(r.extraction_json, null), createdAt: r.created_at, size: r.size });
const AT_COLS = 'id, character_id, build_id, purpose, filename, mime, note, extraction_json, created_at, length(data) AS size';
export const listAttachments = (characterId: string) => all(`SELECT ${AT_COLS} FROM attachments WHERE character_id = ? ORDER BY created_at DESC`, characterId).map(atRow);
export const getAttachment = (id: string) => { const r = get(`SELECT ${AT_COLS} FROM attachments WHERE id = ?`, id); return r ? atRow(r) : undefined; };
export const getAttachmentData = (id: string) => get<{ data: Uint8Array; mime: string; filename: string }>('SELECT data, mime, filename FROM attachments WHERE id = ?', id);
export function addAttachment(d: { characterId?: string | null; buildId?: string | null; purpose: string; filename: string; mime: string; data: Uint8Array; note?: string }): AttachmentRow {
  const id = uid('at');
  run('INSERT INTO attachments(id, character_id, build_id, purpose, filename, mime, data, note, created_at) VALUES(?,?,?,?,?,?,?,?,?)', id, d.characterId ?? null, d.buildId ?? null, d.purpose, d.filename, d.mime, d.data, d.note ?? null, now());
  return getAttachment(id)!;
}
export const setAttachmentExtraction = (id: string, extraction: unknown) => void run('UPDATE attachments SET extraction_json = ? WHERE id = ?', J(extraction), id);
export const deleteAttachment = (id: string) => void run('DELETE FROM attachments WHERE id = ?', id);
