// Persistenz: SQLite über das in Node eingebaute node:sqlite. Nur dieses Modul und repo.ts sprechen SQL.
import { DatabaseSync } from 'node:sqlite';
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
export const DATA_DIR = process.env.EXILE_DATA_DIR ? path.resolve(process.env.EXILE_DATA_DIR) : path.resolve(here, '../data');

const SCHEMA = `
CREATE TABLE IF NOT EXISTS users (
  id TEXT PRIMARY KEY, display_name TEXT NOT NULL, settings_json TEXT NOT NULL DEFAULT '{}', active_character_id TEXT, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS game_versions (
  id TEXT PRIMARY KEY, version TEXT NOT NULL, patch TEXT, league TEXT NOT NULL, is_active INTEGER NOT NULL DEFAULT 0,
  rules_json TEXT NOT NULL, gamedata_json TEXT NOT NULL DEFAULT '{}', created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS data_sources (
  key TEXT PRIMARY KEY, name TEXT NOT NULL, kind TEXT NOT NULL, description TEXT NOT NULL, verification TEXT NOT NULL,
  enabled INTEGER NOT NULL DEFAULT 1, status TEXT NOT NULL DEFAULT 'unknown', last_success_at TEXT, last_checked_at TEXT, last_error TEXT,
  rate_limit_json TEXT, docs_url TEXT
);
CREATE TABLE IF NOT EXISTS characters (
  id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), name TEXT NOT NULL, class_name TEXT NOT NULL DEFAULT '', ascendancy TEXT NOT NULL DEFAULT '',
  level INTEGER NOT NULL DEFAULT 1, league TEXT NOT NULL DEFAULT '', is_demo INTEGER NOT NULL DEFAULT 0, origin TEXT NOT NULL DEFAULT 'manual',
  active_build_id TEXT, target_level INTEGER, stats_json TEXT NOT NULL, custom_stats_json TEXT NOT NULL DEFAULT '[]', multipliers_json TEXT NOT NULL,
  assessment_json TEXT NOT NULL DEFAULT '{}', game_version_id TEXT, api_name TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS character_snapshots (
  id TEXT PRIMARY KEY, character_id TEXT NOT NULL REFERENCES characters(id) ON DELETE CASCADE, created_at TEXT NOT NULL, kind TEXT NOT NULL,
  label TEXT NOT NULL, source TEXT NOT NULL DEFAULT '', summary_json TEXT NOT NULL DEFAULT '[]', state_json TEXT NOT NULL, diff_json TEXT
);
CREATE TABLE IF NOT EXISTS builds (
  id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), character_id TEXT REFERENCES characters(id) ON DELETE CASCADE, name TEXT NOT NULL,
  source_type TEXT NOT NULL, source_ref TEXT, class_name TEXT, ascendancy TEXT, target_level INTEGER, target_stats_json TEXT NOT NULL DEFAULT '{}',
  target_custom_json TEXT NOT NULL DEFAULT '[]', items_json TEXT NOT NULL DEFAULT '[]', notes TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS equipped_items (
  id TEXT PRIMARY KEY, character_id TEXT NOT NULL REFERENCES characters(id) ON DELETE CASCADE, slot TEXT, position INTEGER NOT NULL DEFAULT 0,
  name TEXT NOT NULL, base_type TEXT NOT NULL, item_class TEXT, category TEXT NOT NULL, rarity TEXT NOT NULL, item_level INTEGER, quality INTEGER,
  corrupted INTEGER, sockets INTEGER, req_json TEXT NOT NULL DEFAULT '{}', runes_json TEXT, props_json TEXT NOT NULL DEFAULT '{}',
  purchase_price_json TEXT, market_value_json TEXT, raw_text TEXT, origin TEXT NOT NULL, note TEXT
);
CREATE TABLE IF NOT EXISTS item_modifiers (
  id INTEGER PRIMARY KEY AUTOINCREMENT, item_id TEXT NOT NULL REFERENCES equipped_items(id) ON DELETE CASCADE, position INTEGER NOT NULL,
  kind TEXT NOT NULL, text TEXT NOT NULL, template TEXT NOT NULL, values_json TEXT NOT NULL, affix TEXT, mod_group TEXT, tier_json TEXT, trade_hash TEXT, flags_json TEXT
);
CREATE TABLE IF NOT EXISTS skills (
  id TEXT PRIMARY KEY, owner_type TEXT NOT NULL, owner_id TEXT NOT NULL, position INTEGER NOT NULL, name TEXT NOT NULL, level INTEGER NOT NULL, quality INTEGER NOT NULL,
  support_slots INTEGER NOT NULL, spirit_cost INTEGER NOT NULL, req_str INTEGER NOT NULL, req_dex INTEGER NOT NULL, req_int INTEGER NOT NULL, req_level INTEGER NOT NULL,
  weapon_set TEXT NOT NULL, enabled INTEGER NOT NULL, is_main INTEGER NOT NULL DEFAULT 0, note TEXT
);
CREATE TABLE IF NOT EXISTS support_gems (
  id INTEGER PRIMARY KEY AUTOINCREMENT, skill_id TEXT NOT NULL REFERENCES skills(id) ON DELETE CASCADE, position INTEGER NOT NULL, name TEXT NOT NULL,
  level INTEGER, req_str INTEGER, req_dex INTEGER, req_int INTEGER
);
CREATE TABLE IF NOT EXISTS passive_trees (
  id INTEGER PRIMARY KEY AUTOINCREMENT, owner_type TEXT NOT NULL, owner_id TEXT NOT NULL, tree_version TEXT, class_id TEXT, ascendancy TEXT,
  nodes_json TEXT NOT NULL DEFAULT '[]', url TEXT, notes TEXT, stages_json TEXT, UNIQUE(owner_type, owner_id)
);
CREATE TABLE IF NOT EXISTS upgrade_recommendations (
  id TEXT PRIMARY KEY, character_id TEXT NOT NULL REFERENCES characters(id) ON DELETE CASCADE, build_id TEXT, slot TEXT NOT NULL, priority TEXT NOT NULL,
  score REAL NOT NULL, title TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open', data_json TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS trade_search_profiles (
  id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), character_id TEXT, name TEXT NOT NULL, request_text TEXT, filter_json TEXT NOT NULL,
  created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS farming_strategies (
  id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), name TEXT NOT NULL, type TEXT NOT NULL, notes TEXT, data_json TEXT NOT NULL,
  created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS currency_budgets (
  character_id TEXT NOT NULL REFERENCES characters(id) ON DELETE CASCADE, currency TEXT NOT NULL, amount REAL NOT NULL, updated_at TEXT NOT NULL,
  PRIMARY KEY (character_id, currency)
);
CREATE TABLE IF NOT EXISTS currency_rates (
  league TEXT NOT NULL, currency TEXT NOT NULL, ref TEXT NOT NULL, value REAL NOT NULL, source TEXT NOT NULL, fetched_at TEXT NOT NULL,
  PRIMARY KEY (league, currency, ref)
);
CREATE TABLE IF NOT EXISTS purchase_history (
  id TEXT PRIMARY KEY, character_id TEXT NOT NULL REFERENCES characters(id) ON DELETE CASCADE, created_at TEXT NOT NULL, slot TEXT, item_name TEXT NOT NULL,
  item_json TEXT NOT NULL, replaced_json TEXT, price_amount REAL, price_currency TEXT, simulated INTEGER NOT NULL DEFAULT 0, applied INTEGER NOT NULL DEFAULT 0, note TEXT
);
CREATE TABLE IF NOT EXISTS candidate_items (
  id TEXT PRIMARY KEY, character_id TEXT NOT NULL REFERENCES characters(id) ON DELETE CASCADE, slot TEXT NOT NULL, item_json TEXT NOT NULL,
  price_json TEXT, note TEXT, created_at TEXT NOT NULL, source_json TEXT
);
CREATE TABLE IF NOT EXISTS chat_messages (
  id TEXT PRIMARY KEY, character_id TEXT NOT NULL REFERENCES characters(id) ON DELETE CASCADE, role TEXT NOT NULL, content TEXT NOT NULL,
  meta_json TEXT NOT NULL DEFAULT '{}', created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pending_actions (
  id TEXT PRIMARY KEY, character_id TEXT NOT NULL REFERENCES characters(id) ON DELETE CASCADE, kind TEXT NOT NULL, summary TEXT NOT NULL,
  payload_json TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', origin TEXT NOT NULL DEFAULT 'assistant', created_at TEXT NOT NULL, resolved_at TEXT
);
CREATE TABLE IF NOT EXISTS secrets (key TEXT PRIMARY KEY, iv TEXT NOT NULL, tag TEXT NOT NULL, ciphertext TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS api_cache (key TEXT PRIMARY KEY, fetched_at TEXT NOT NULL, expires_at TEXT NOT NULL, body TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS attachments (
  id TEXT PRIMARY KEY, character_id TEXT, build_id TEXT, purpose TEXT NOT NULL, filename TEXT NOT NULL, mime TEXT NOT NULL, data BLOB NOT NULL,
  note TEXT, extraction_json TEXT, created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_items_char ON equipped_items(character_id);
CREATE INDEX IF NOT EXISTS idx_mods_item ON item_modifiers(item_id);
CREATE INDEX IF NOT EXISTS idx_skills_owner ON skills(owner_type, owner_id);
CREATE INDEX IF NOT EXISTS idx_snap_char ON character_snapshots(character_id, created_at);
`;

let db: DatabaseSync | undefined;

export function openDb(file?: string): DatabaseSync {
  if (db) return db;
  const target = file ?? path.join(DATA_DIR, 'exile-companion.sqlite');
  if (target !== ':memory:') mkdirSync(path.dirname(target), { recursive: true });
  db = new DatabaseSync(target);
  db.exec('PRAGMA journal_mode = WAL; PRAGMA foreign_keys = ON;');
  db.exec(SCHEMA);
  // Spalten, die nach der ersten Fassung dazukamen (bestehende Datenbanken behalten ihre Daten).
  const addColumn = (table: string, column: string) => {
    if (!(db!.prepare(`PRAGMA table_info(${table})`).all() as { name: string }[]).some((c) => c.name === column)) db!.exec(`ALTER TABLE ${table} ADD COLUMN ${column} TEXT`);
  };
  addColumn('passive_trees', 'stages_json');
  addColumn('candidate_items', 'source_json');
  return db;
}

export const now = () => new Date().toISOString();
export const J = (v: unknown) => JSON.stringify(v ?? null);
export function P<T>(s: unknown, fallback: T): T {
  if (typeof s !== 'string' || !s) return fallback;
  try { return (JSON.parse(s) as T) ?? fallback; } catch { return fallback; }
}

/** Führt fn in einer Transaktion aus (verschachtelte Aufrufe laufen in der äußeren mit). */
let depth = 0;
export function tx<T>(fn: () => T): T {
  const d = openDb();
  if (depth > 0) return fn();
  d.exec('BEGIN');
  depth++;
  try {
    const out = fn();
    d.exec('COMMIT');
    return out;
  } catch (e) {
    d.exec('ROLLBACK');
    throw e;
  } finally {
    depth--;
  }
}

type Param = string | number | bigint | null | Uint8Array;
const clean = (params: unknown[]): Param[] => params.map((p) => (p === undefined ? null : typeof p === 'boolean' ? (p ? 1 : 0) : (p as Param)));
export const run = (sql: string, ...params: unknown[]) => openDb().prepare(sql).run(...clean(params));
export const all = <T = any>(sql: string, ...params: unknown[]) => openDb().prepare(sql).all(...clean(params)) as T[];
export const get = <T = any>(sql: string, ...params: unknown[]) => openDb().prepare(sql).get(...clean(params)) as T | undefined;
