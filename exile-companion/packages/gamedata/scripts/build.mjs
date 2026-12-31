#!/usr/bin/env node
// Wandelt die Spieldaten aus Path of Building (PoE2) in kompakte, versionierte JSON-Dateien um.
//
// Quelle:  https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2 (MIT-Lizenz,
//          Spieldaten © Grinding Gear Games). Die Trade-Stat-Liste in dieser Quelle stammt
//          laut Dateikopf aus https://www.pathofexile.com/api/trade2/data/stats.
//
// Aufruf:  node packages/gamedata/scripts/build.mjs --pob <Pfad zu einem lokalen PoB-PoE2-Checkout>
//          node packages/gamedata/scripts/build.mjs --ref <branch|commit>   (lädt von raw.githubusercontent.com)
//
// Es werden keine Daten erfunden: Was sich nicht eindeutig lesen lässt, wird ausgelassen.

import { readFile, writeFile, mkdir, readdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import luaparse from 'luaparse';

const here = path.dirname(fileURLToPath(import.meta.url));
const outDir = path.resolve(here, '../data');
const args = process.argv.slice(2);
const argOf = (name) => {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1] : undefined;
};
const pobDir = argOf('--pob');
const ref = argOf('--ref') ?? 'dev';
const REPO = 'PathOfBuildingCommunity/PathOfBuilding-PoE2';

const BASE_FILES = [
  'amulet', 'axe', 'belt', 'body', 'boots', 'bow', 'claw', 'crossbow', 'dagger', 'flail', 'flask', 'focus',
  'gloves', 'helmet', 'jewel', 'mace', 'quiver', 'ring', 'sceptre', 'shield', 'spear', 'staff', 'sword',
  'talisman', 'traptool', 'wand',
];
const SKILL_FILES = ['act_dex', 'act_int', 'act_str', 'sup_dex', 'sup_int', 'sup_str', 'other', 'minion'];

async function read(rel) {
  if (pobDir) return readFile(path.join(pobDir, rel), 'utf8');
  const url = `https://raw.githubusercontent.com/${REPO}/${ref}/${rel}`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Download fehlgeschlagen (${res.status}): ${url}`);
  return res.text();
}

// ---------------------------------------------------------------- Lua → JS
const fixStr = (s) => (s == null ? s : Buffer.from(s, 'latin1').toString('utf8'));

function evalNode(node) {
  switch (node.type) {
    case 'StringLiteral':
      return fixStr(node.value);
    case 'NumericLiteral':
      return node.value;
    case 'BooleanLiteral':
      return node.value;
    case 'NilLiteral':
      return null;
    case 'UnaryExpression':
      if (node.operator === '-') return -evalNode(node.argument);
      return null;
    case 'TableConstructorExpression': {
      const keyed = {};
      const list = [];
      let hasKeys = false;
      for (const f of node.fields) {
        if (f.type === 'TableValue') list.push(evalNode(f.value));
        else if (f.type === 'TableKeyString') {
          hasKeys = true;
          keyed[f.key.name] = evalNode(f.value);
        } else if (f.type === 'TableKey') {
          hasKeys = true;
          keyed[String(evalNode(f.key))] = evalNode(f.value);
        }
      }
      if (!hasKeys) return list;
      list.forEach((v, i) => {
        keyed[String(i + 1)] = v;
      });
      return keyed;
    }
    case 'MemberExpression':
      return `${evalNode(node.base)}.${node.identifier.name}`;
    case 'Identifier':
      return node.name;
    default:
      return null; // Funktionen, Aufrufe usw. werden nicht ausgewertet
  }
}

function parseLua(src) {
  return luaparse.parse(src, { encodingMode: 'x-user-defined', comments: false, luaVersion: '5.1' });
}

/** Datei der Form `return { ... }` */
function evalReturnTable(src) {
  const ast = parseLua(src);
  const ret = ast.body.find((s) => s.type === 'ReturnStatement');
  if (!ret) throw new Error('kein return-Statement gefunden');
  return evalNode(ret.arguments[0]);
}

/** Datei der Form `return function(itemBases) itemBases["x"] = {...} end` */
function evalBaseAssignments(src) {
  const ast = parseLua(src);
  const out = {};
  const visit = (stmts) => {
    for (const s of stmts) {
      if (s.type === 'ReturnStatement' && s.arguments[0]?.type === 'FunctionDeclaration') visit(s.arguments[0].body);
      else if (s.type === 'AssignmentStatement' && s.variables[0]?.type === 'IndexExpression') {
        out[String(evalNode(s.variables[0].index))] = evalNode(s.init[0]);
      }
    }
  };
  visit(ast.body);
  return out;
}

const listOf = (obj) => {
  // Positionswerte ("1","2",…) eines gemischten Lua-Tables als Array
  if (Array.isArray(obj)) return obj;
  const out = [];
  for (let i = 1; obj && obj[String(i)] !== undefined; i++) out.push(obj[String(i)]);
  return out;
};
const trueKeys = (obj) => (obj ? Object.keys(obj).filter((k) => obj[k] === true) : []);

// ---------------------------------------------------------------- Mods
function buildMods(table, origin) {
  const mods = [];
  for (const [id, m] of Object.entries(table)) {
    if (!m || (m.type !== 'Prefix' && m.type !== 'Suffix')) continue;
    const lines = listOf(m).filter((x) => typeof x === 'string');
    if (!lines.length) continue;
    const keys = Array.isArray(m.weightKey) ? m.weightKey : listOf(m.weightKey);
    const vals = Array.isArray(m.weightVal) ? m.weightVal : listOf(m.weightVal);
    // tradeHashes: { [hash] = { "Zeile" } } → Zuordnung Zeile → Hash
    const trade = {};
    for (const [hash, hl] of Object.entries(m.tradeHashes ?? {})) {
      for (const l of listOf(hl)) trade[l] = hash;
    }
    mods.push({
      id,
      t: m.type === 'Prefix' ? 'P' : 'S',
      affix: m.affix ?? '',
      lines,
      level: m.level ?? 1,
      group: m.group ?? id,
      wk: keys,
      wv: vals,
      tags: Array.isArray(m.modTags) ? m.modTags : listOf(m.modTags),
      trade: lines.map((l) => trade[l] ?? null),
      origin,
    });
  }
  return mods;
}

// ---------------------------------------------------------------- Skills (zeilenbasiert, robust gegen Lua-Erweiterungen)
function buildSkills(src) {
  const out = {};
  const blocks = src.split(/^skills\["/m).slice(1);
  for (const block of blocks) {
    const id = block.slice(0, block.indexOf('"'));
    const name = /^\tname = "([^"]*)"/m.exec(block)?.[1];
    if (!name) continue;
    const support = /^\tsupport = true/m.test(block);
    const levelsStart = block.indexOf('\tlevels = {');
    const levels = {};
    if (levelsStart >= 0) {
      const levelsBlock = block.slice(levelsStart, block.indexOf('\n\t},', levelsStart));
      for (const m of levelsBlock.matchAll(/\[(\d+)\] = \{([^\n]*)\}/g)) {
        const lvl = Number(m[1]);
        const req = /levelRequirement = (\d+)/.exec(m[2]);
        const spirit = /spiritReservationFlat = (\d+)/.exec(m[2]);
        levels[lvl] = [req ? Number(req[1]) : 0, spirit ? Number(spirit[1]) : 0];
      }
    }
    const skillTypes = /^\tskillTypes = \{([^\n]*)\}/m.exec(block)?.[1] ?? '';
    const types = [...skillTypes.matchAll(/SkillType\.(\w+)\] = true/g)].map((m) => m[1]);
    const requireTypes = [...(/^\trequireSkillTypes = \{([^\n]*)\}/m.exec(block)?.[1] ?? '').matchAll(/SkillType\.(\w+)/g)].map((m) => m[1]);
    out[id] = { name, support, levels, types, requireTypes };
  }
  return out;
}

// ---------------------------------------------------------------- Uniques (nur Name/Basis/Level)
function buildUniques(src, type) {
  const out = [];
  for (const m of src.matchAll(/\[\[\n([\s\S]*?)\]\]/g)) {
    const lines = m[1].split('\n');
    const name = lines[0]?.trim();
    const base = lines[1]?.trim();
    if (!name || !base) continue;
    const req = /Requires Level (\d+)/.exec(m[1]);
    out.push({ name, base, type, ...(req ? { req: Number(req[1]) } : {}) });
  }
  return out;
}

// ---------------------------------------------------------------- Main
async function main() {
  await mkdir(outDir, { recursive: true });
  let commit = ref;
  let commitDate = null;
  if (pobDir && existsSync(path.join(pobDir, '.git'))) {
    try {
      const o = execFileSync('git', ['-C', pobDir, 'log', '-1', '--format=%H %cI'], { encoding: 'utf8' }).trim();
      [commit, commitDate] = o.split(' ');
    } catch {
      /* kein git – bleibt bei ref */
    }
  }

  console.log('• Mods …');
  const mods = [
    ...buildMods(evalReturnTable(await read('src/Data/ModItem.lua')), 'item'),
    ...buildMods(evalReturnTable(await read('src/Data/ModJewel.lua')), 'jewel'),
    ...buildMods(evalReturnTable(await read('src/Data/ModCharm.lua')), 'charm'),
    ...buildMods(evalReturnTable(await read('src/Data/ModFlask.lua')), 'flask'),
  ];

  console.log('• Basen …');
  const bases = [];
  for (const f of BASE_FILES) {
    let table;
    try {
      table = evalBaseAssignments(await read(`src/Data/Bases/${f}.lua`));
    } catch (e) {
      console.warn(`  übersprungen: Bases/${f}.lua (${e.message})`);
      continue;
    }
    for (const [id, b] of Object.entries(table)) {
      if (!b?.name || !b.type) continue;
      const tags = trueKeys(b.tags);
      if (tags.includes('not_for_sale') && !tags.includes('default')) continue;
      bases.push({
        id,
        name: b.name,
        type: b.type,
        ...(b.subType ? { subType: b.subType } : {}),
        tags,
        ...(b.implicit ? { implicit: b.implicit } : {}),
        req: { level: b.req?.level ?? 0, str: b.req?.str ?? 0, dex: b.req?.dex ?? 0, int: b.req?.int ?? 0 },
        ...(b.armour ? { armour: b.armour } : {}),
        ...(b.weapon ? { weapon: b.weapon } : {}),
        ...(b.socketLimit ? { sockets: b.socketLimit } : {}),
        ...(b.quality ? { quality: b.quality } : {}),
        ...(b.spirit ? { spirit: b.spirit } : {}),
        ...(b.charm ? { charm: b.charm } : {}),
        ...(b.flask ? { flask: b.flask } : {}),
      });
    }
  }

  console.log('• Skills & Gems …');
  const skills = {};
  for (const f of SKILL_FILES) {
    try {
      Object.assign(skills, buildSkills(await read(`src/Data/Skills/${f}.lua`)));
    } catch (e) {
      console.warn(`  übersprungen: Skills/${f}.lua (${e.message})`);
    }
  }
  const gemTable = evalReturnTable(await read('src/Data/Gems.lua'));
  const gems = [];
  for (const [id, g] of Object.entries(gemTable)) {
    if (!g?.name) continue;
    const sk = skills[g.grantedEffectId];
    const support = !!g.tags?.support;
    gems.push({
      id,
      name: g.name,
      support,
      gemType: g.gemType ?? null,
      tagString: g.tagString ?? '',
      tags: trueKeys(g.tags),
      str: g.reqStr ?? 0,
      dex: g.reqDex ?? 0,
      int: g.reqInt ?? 0,
      tier: g.Tier ?? null,
      maxLevel: g.naturalMaxLevel ?? null,
      ...(g.weaponRequirements ? { weapons: g.weaponRequirements } : {}),
      ...(sk ? { levels: sk.levels, types: sk.types, ...(sk.requireTypes.length ? { requireTypes: sk.requireTypes } : {}) } : {}),
    });
  }

  console.log('• Trade-Stats …');
  const tradeGroups = evalReturnTable(await read('src/Data/TradeSiteStats.lua'));
  const tradeStats = [];
  const seen = new Set();
  for (const group of Array.isArray(tradeGroups) ? tradeGroups : listOf(tradeGroups)) {
    for (const e of Array.isArray(group.entries) ? group.entries : listOf(group.entries)) {
      if (!e?.id || !e.text) continue;
      const key = `${e.id}|${e.text}`;
      if (seen.has(key)) continue;
      seen.add(key);
      tradeStats.push({ id: e.id, text: e.text, type: e.type ?? group.id });
    }
  }

  console.log('• Uniques …');
  const uniques = [];
  for (const f of BASE_FILES) {
    try {
      uniques.push(...buildUniques(await read(`src/Data/Uniques/${f}.lua`), f));
    } catch {
      /* nicht jede Basisdatei hat Uniques */
    }
  }

  console.log('• Regeln …');
  const misc = await read('src/Data/Misc.lua');
  const dataLua = await read('src/Modules/Data.lua');
  const num = (src, re) => {
    const m = re.exec(src);
    return m ? Number(m[1]) : null;
  };
  const gameVersions = await read('src/GameVersions.lua');
  const treeVersions = [...(/treeVersionList = \{([^}]*)\}/.exec(gameVersions)?.[1] ?? '').matchAll(/"([^"]+)"/g)].map((m) => m[1]);
  const rules = {
    maxElementalResistance: num(misc, /\["base_maximum_all_resistances_%"\] = (\d+)/),
    lifePerLevel: num(misc, /\["life_per_level"\] = (\d+)/),
    manaPerLevel: num(misc, /\["mana_per_level"\] = (\d+)/),
    accuracyPerLevel: num(misc, /\["accuracy_rating_per_level"\] = (\d+)/),
    maxEnemyLevel: num(dataLua, /MaxEnemyLevel = (\d+)/),
    maxExperiencePenaltyFreeAreaLevel: num(dataLua, /maxExperiencePenaltyFreeAreaLevel = (\d+)/),
    experiencePenaltyMultiplier: num(dataLua, /experiencePenaltyMultiplier = ([\d.]+)/),
  };

  const manifest = await read('manifest.xml');
  const meta = {
    source: {
      name: 'Path of Building Community (PoE2)',
      repository: `https://github.com/${REPO}`,
      ref: commit,
      commitDate,
      pobVersion: /<Version number="([^"]+)"/.exec(manifest)?.[1] ?? null,
      license: 'MIT (Programmcode); Spieldaten © Grinding Gear Games',
      tradeStatsOrigin: 'https://www.pathofexile.com/api/trade2/data/stats (über PoB-Datei src/Data/TradeSiteStats.lua)',
    },
    generatedAt: new Date().toISOString(),
    treeVersions,
    latestTreeVersion: treeVersions.at(-1) ?? null,
    counts: { mods: mods.length, bases: bases.length, gems: gems.length, tradeStats: tradeStats.length, uniques: uniques.length },
    rules,
  };

  const write = (name, data) => writeFile(path.join(outDir, name), JSON.stringify(data));
  await write('mods.json', mods);
  await write('bases.json', bases);
  await write('gems.json', gems);
  await write('trade-stats.json', tradeStats);
  await write('uniques.json', uniques);
  await writeFile(path.join(outDir, 'meta.json'), JSON.stringify(meta, null, 2));
  console.log('Fertig:', meta.counts, '→', outDir);
  console.log('Regeln:', rules);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
