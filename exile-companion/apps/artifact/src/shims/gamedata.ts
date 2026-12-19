// Ersatz für @exile/gamedata: lädt die Spieldaten als eigene Dateien der Seite, statt sie von der Platte zu lesen.
import metaUrl from '../../../../packages/gamedata/data/meta.json?url';
import modsUrl from '../../../../packages/gamedata/data/mods.json?url';
import basesUrl from '../../../../packages/gamedata/data/bases.json?url';
import gemsUrl from '../../../../packages/gamedata/data/gems.json?url';
import tradeStatsUrl from '../../../../packages/gamedata/data/trade-stats.json?url';
import uniquesUrl from '../../../../packages/gamedata/data/uniques.json?url';

const load = async (url: string) => { const r = await fetch(url); if (!r.ok) throw new Error(`Spieldaten konnten nicht geladen werden (${r.status}).`); return r.json(); };
const [meta, mods, bases, gems, tradeStats, uniques] = await Promise.all([metaUrl, modsUrl, basesUrl, gemsUrl, tradeStatsUrl, uniquesUrl].map(load));
const cache = { meta, mods, bases, gems, tradeStats, uniques };
export const loadRawGameData = () => cache;
