// Abbildung der offiziellen Charakter-API (GET /character/poe2/<name>) auf das interne Modell.
// Feldnamen entsprechen dem, was der PoB-Importer für PoE2 liest (charData.equipment, .jewels, .skills, .passives).
import type { GameData } from './gamedata.ts';
import { itemFromApi } from './itemParser.ts';
import { cleanText } from './modtext.ts';
import { CLASSES } from './rules.ts';
import { enrichSkill, newSkill } from './skills.ts';
import { emptyMultipliers, emptyStats } from './stats.ts';
import type { CharacterState, Item, SkillSetup } from './types.ts';

export interface ApiImport {
  character: CharacterState;
  warnings: string[];
}

const propValue = (props: any[] | undefined, name: string): string | undefined => {
  const p = (props ?? []).find((x) => cleanText(String(x.name ?? '')).toLowerCase() === name.toLowerCase());
  return p?.values?.[0]?.[0] !== undefined ? String(p.values[0][0]) : undefined;
};

export function looksLikeApiCharacter(json: any): boolean {
  const c = json?.character ?? json;
  return !!c && typeof c === 'object' && typeof c.name === 'string' && (Array.isArray(c.equipment) || typeof c.class === 'string');
}

export function characterFromApi(json: any, gd: GameData): ApiImport {
  const c = json?.character ?? json;
  if (!looksLikeApiCharacter(json)) throw new Error('Das JSON hat nicht die Form eines Charakters der offiziellen API (Felder „name“, „class“, „equipment“ erwartet).');
  const warnings: string[] = [];
  let className = String(c.class ?? '');
  let ascendancy = '';
  if (!CLASSES[className]) {
    const owner = Object.entries(CLASSES).find(([, asc]) => asc.includes(className));
    if (owner) { ascendancy = className; className = owner[0]; }
  }
  const items: Item[] = [];
  for (const d of [...(c.equipment ?? []), ...(c.jewels ?? [])]) {
    try {
      const item = itemFromApi(d, gd, 'api');
      if (item.slot) items.push(item);
    } catch (e) {
      warnings.push(`Item „${d?.name || d?.typeLine}“ konnte nicht gelesen werden: ${(e as Error).message}`);
    }
  }
  const skills: SkillSetup[] = [];
  for (const s of c.skills ?? []) {
    if (s.support) continue;
    const level = Number(/\d+/.exec(propValue(s.properties, 'Level') ?? '')?.[0] ?? 1);
    const quality = Number(/\d+/.exec(propValue(s.properties, 'Quality') ?? '')?.[0] ?? 0);
    const reservation = Number(/\d+/.exec(propValue(s.properties, 'Reservation') ?? '')?.[0] ?? 0);
    const supports = (s.socketedItems ?? []).filter((x: any) => x.support !== false).map((x: any) => ({ name: cleanText(String(x.typeLine ?? x.baseType ?? '')).replace(/ Support$/, '') }));
    const skill = newSkill(cleanText(String(s.typeLine ?? s.baseType ?? 'Unbekannter Skill')), {
      level, quality, supports,
      supportSlots: Array.isArray(s.sockets) ? s.sockets.length : Math.max(2, supports.length),
      spiritCost: /spirit/i.test(propValue(s.properties, 'Reservation') ?? '') || reservation > 0 ? reservation : 0,
    });
    skills.push(enrichSkill(skill, gd));
  }
  const hashes = Array.isArray(c.passives?.hashes) ? c.passives.hashes.map(Number).filter(Number.isFinite) : [];
  warnings.push('Die offizielle API liefert keine berechneten Charakterwerte (Life, Resistenzen …). Bitte unter „Mein Charakter“ eintragen oder einen PoB-Export importieren.');
  return {
    character: {
      name: String(c.name), className, ascendancy, level: Number(c.level ?? 1) || 1, league: String(c.league ?? ''),
      stats: emptyStats(), customStats: [], multipliers: emptyMultipliers(), items, skills,
      tree: hashes.length ? { nodes: hashes } : undefined,
    },
    warnings,
  };
}
