// Lädt die generierten Spieldaten (siehe scripts/build.mjs). Reines Daten-Paket ohne Logik.
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = path.join(path.dirname(fileURLToPath(import.meta.url)), 'data');
const load = (name) => JSON.parse(readFileSync(path.join(dir, name), 'utf8'));

let cache = null;
/** @returns {{meta:any, mods:any[], bases:any[], gems:any[], tradeStats:any[], uniques:any[], tree:any}} */
export function loadRawGameData() {
  if (!cache) {
    cache = {
      meta: load('meta.json'),
      mods: load('mods.json'),
      bases: load('bases.json'),
      gems: load('gems.json'),
      tradeStats: load('trade-stats.json'),
      uniques: load('uniques.json'),
      tree: load('tree.json'),
    };
  }
  return cache;
}
