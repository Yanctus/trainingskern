// Skill- und Support-Gem-Logik: Anreicherung aus Spieldaten und Soll/Ist-Analyse.
import type { GameData } from './gamedata.ts';
import { newId } from './itemParser.ts';
import { attributeNeeds, spiritInfo } from './stats.ts';
import type { CharacterState, SkillSetup, SupportGem, TargetBuild } from './types.ts';

export function newSkill(name: string, partial: Partial<SkillSetup> = {}): SkillSetup {
  return {
    id: newId('sk'), name, level: 1, quality: 0, supportSlots: 2, supports: [], spiritCost: 0,
    reqStr: 0, reqDex: 0, reqInt: 0, reqLevel: 0, weaponSet: 'both', enabled: true, ...partial,
  };
}

/** Füllt Anforderungen und Spirit-Kosten aus den Spieldaten – nur wo die Gemme eindeutig gefunden wird. */
export function enrichSkill(skill: SkillSetup, gd: GameData, opts: { overwrite?: boolean } = {}): SkillSetup {
  const gem = gd.findGem(skill.name);
  if (!gem || gem.support) return skill;
  const req = gd.gemAttributeRequirement(gem, skill.level);
  const out = { ...skill };
  const set = <K extends 'reqStr' | 'reqDex' | 'reqInt' | 'reqLevel' | 'spiritCost'>(k: K, v: number) => {
    if (opts.overwrite || !out[k]) out[k] = v;
  };
  set('reqStr', req.str);
  set('reqDex', req.dex);
  set('reqInt', req.int);
  set('reqLevel', gd.gemLevelRequirement(gem, skill.level));
  set('spiritCost', gd.gemSpiritCost(gem, skill.level));
  out.supports = out.supports.map((s) => enrichSupport(s, gd));
  return out;
}

export function enrichSupport(s: SupportGem, gd: GameData): SupportGem {
  return { ...s, name: s.name.replace(/ Support$/, '') };
}

export interface SkillIssue {
  severity: 'critical' | 'warning' | 'info';
  skill?: string;
  kind: 'missing-skill' | 'missing-support' | 'extra-support' | 'requirement' | 'weapon-set' | 'spirit' | 'attribute' | 'level' | 'slots' | 'synergy';
  text: string;
  /** Konkreter nächster Schritt. */
  todo: string;
}

const norm = (s: string) => s.toLowerCase().replace(/ support$/, '').trim();

export function analyzeSkills(state: CharacterState, target: TargetBuild | undefined, gd: GameData): SkillIssue[] {
  const issues: SkillIssue[] = [];
  // Anforderungen der aktuellen Skills
  for (const skill of state.skills.filter((s) => s.enabled)) {
    if (skill.reqLevel > state.level) {
      issues.push({ severity: 'critical', skill: skill.name, kind: 'level', text: `${skill.name} (Level ${skill.level}) benötigt Charakterlevel ${skill.reqLevel}.`, todo: `Bis Level ${skill.reqLevel} leveln oder die Gemme auf niedrigerem Level nutzen.` });
    }
    if (skill.supports.length > skill.supportSlots) {
      issues.push({ severity: 'warning', skill: skill.name, kind: 'slots', text: `${skill.name}: ${skill.supports.length} Support Gems eingetragen, aber nur ${skill.supportSlots} Slots.`, todo: `Weitere Support-Slots freischalten (Jeweller's Orb) oder einen Support entfernen.` });
    }
    const dup = skill.supports.map((s) => norm(s.name));
    for (const other of state.skills) {
      if (other.id === skill.id || !other.enabled) continue;
      for (const s of other.supports) {
        if (dup.includes(norm(s.name)) && skill.id < other.id) {
          issues.push({ severity: 'warning', skill: skill.name, kind: 'requirement', text: `Support Gem „${s.name}“ steckt in ${skill.name} und ${other.name}. Im Spiel prüfen, ob dieselbe Support-Gemme mehrfach verwendet werden darf.`, todo: `Einen der beiden Supports ersetzen, falls das Spiel die Doppelverwendung nicht zulässt.` });
        }
      }
    }
    const gem = gd.findGem(skill.name);
    if (gem && !gem.support) {
      for (const sup of skill.supports) {
        const sg = gd.findGem(sup.name) ?? gd.findGem(`${sup.name} Support`);
        if (sg?.support && sg.requireTypes?.length && gem.types?.length) {
          // requireTypes ist eine ODER-Liste (Sonderoperatoren ausgenommen)
          const req = sg.requireTypes.filter((t) => !['AND', 'OR', 'NOT'].includes(t));
          const hasOps = sg.requireTypes.some((t) => ['AND', 'NOT'].includes(t));
          if (!hasOps && req.length && !req.some((t) => gem.types!.includes(t))) {
            issues.push({ severity: 'warning', skill: skill.name, kind: 'requirement', text: `${sup.name} unterstützt laut Spieldaten nur Skills der Typen ${req.join(', ')} – ${skill.name} hat keinen davon.`, todo: `${sup.name} bei ${skill.name} durch einen passenden Support ersetzen.` });
          }
        }
      }
    }
  }
  // Attribute
  for (const need of attributeNeeds(state)) {
    if (need.missing && need.missing > 0) {
      issues.push({ severity: 'critical', kind: 'attribute', text: `Es fehlen ${need.missing} ${need.label} (${need.current} / ${need.required}) für ${need.driver}.`, todo: `${need.missing} ${need.label} über Ausrüstung oder Passivbaum ergänzen.` });
    }
  }
  // Spirit
  const sp = spiritInfo(state);
  if (sp.missing && sp.missing > 0) {
    issues.push({ severity: 'critical', kind: 'spirit', text: `Spirit reicht nicht: ${sp.reserved} reserviert, ${sp.available} verfügbar – es fehlen ${sp.missing}.`, todo: `${sp.missing} Spirit ergänzen (Sceptre, Body Armour/Amulet mit „+# to Spirit“) oder einen persistenten Skill deaktivieren.` });
  }
  if (!target) return issues;

  // Vergleich mit dem Ziel-Build
  const current = new Map(state.skills.map((s) => [norm(s.name), s]));
  for (const ts of target.skills.filter((s) => s.enabled)) {
    const cs = current.get(norm(ts.name));
    if (!cs) {
      const lvlNote = ts.reqLevel > state.level ? ` (ab Charakterlevel ${ts.reqLevel})` : '';
      issues.push({ severity: 'warning', skill: ts.name, kind: 'missing-skill', text: `Skill „${ts.name}“ aus dem Ziel-Build fehlt${lvlNote}.`, todo: `${ts.name} besorgen und einsetzen${lvlNote}.` });
      continue;
    }
    const have = new Set(cs.supports.map((s) => norm(s.name)));
    const want = new Set(ts.supports.map((s) => norm(s.name)));
    for (const sup of ts.supports) {
      if (!have.has(norm(sup.name))) issues.push({ severity: 'warning', skill: ts.name, kind: 'missing-support', text: `${ts.name}: Support Gem „${sup.name}“ fehlt.`, todo: `${sup.name} in ${ts.name} einsetzen.` });
    }
    for (const sup of cs.supports) {
      if (!want.has(norm(sup.name))) issues.push({ severity: 'info', skill: ts.name, kind: 'extra-support', text: `${ts.name}: „${sup.name}“ ist nicht Teil des Ziel-Builds.`, todo: `Prüfen, ob ${sup.name} durch einen Ziel-Support ersetzt werden soll.` });
    }
    if (ts.supports.length > cs.supportSlots) {
      issues.push({ severity: 'warning', skill: ts.name, kind: 'slots', text: `${ts.name}: Ziel-Build nutzt ${ts.supports.length} Supports, verfügbar sind ${cs.supportSlots} Slots.`, todo: `${ts.supports.length - cs.supportSlots} weiteren Support-Slot für ${ts.name} freischalten.` });
    }
    if (ts.weaponSet !== cs.weaponSet) {
      const lbl = (w: SkillSetup['weaponSet']) => (w === 'both' ? 'beide Sets' : `Weapon Set ${w}`);
      issues.push({ severity: 'warning', skill: ts.name, kind: 'weapon-set', text: `${ts.name} ist ${lbl(cs.weaponSet)} zugewiesen, der Ziel-Build sieht ${lbl(ts.weaponSet)} vor.`, todo: `Weapon-Set-Zuweisung von ${ts.name} auf ${lbl(ts.weaponSet)} ändern.` });
    }
    if (ts.level > cs.level) {
      issues.push({ severity: 'info', skill: ts.name, kind: 'level', text: `${ts.name}: Gem Level ${cs.level}, Ziel ${ts.level}.`, todo: `${ts.name} auf Level ${ts.level} bringen.` });
    }
  }
  // Spirit/Attribute mit den noch fehlenden Ziel-Skills
  const missingTargetSkills = target.skills.filter((s) => s.enabled && !current.has(norm(s.name)));
  if (missingTargetSkills.length) {
    const spT = spiritInfo(state, missingTargetSkills);
    if (spT.missing && spT.missing > 0 && spT.missing !== sp.missing) {
      issues.push({ severity: 'warning', kind: 'spirit', text: `Für den vollständigen Ziel-Build werden ${spT.reserved} Spirit reserviert – es fehlen dann ${spT.missing}.`, todo: `${spT.missing} Spirit einplanen, bevor die fehlenden persistenten Skills aktiviert werden.` });
    }
    for (const need of attributeNeeds(state, missingTargetSkills)) {
      const now = attributeNeeds(state).find((n) => n.key === need.key)!;
      if (need.missing && need.missing > (now.missing ?? 0)) {
        issues.push({ severity: 'warning', kind: 'attribute', text: `Für ${need.driver} aus dem Ziel-Build fehlen ${need.missing} ${need.label}.`, todo: `${need.missing} ${need.label} einplanen.` });
      }
    }
  }
  return issues;
}

/** Synergie-Hinweise: nur belegbare Aussagen aus den Tags der Spieldaten. */
export function synergyHints(state: CharacterState, gd: GameData): SkillIssue[] {
  const out: SkillIssue[] = [];
  const tagCount = new Map<string, string[]>();
  for (const s of state.skills.filter((x) => x.enabled)) {
    const gem = gd.findGem(s.name);
    for (const t of gem?.tags ?? []) {
      if (!['fire', 'cold', 'lightning', 'chaos', 'physical', 'minion', 'projectile', 'melee'].includes(t)) continue;
      tagCount.set(t, [...(tagCount.get(t) ?? []), s.name]);
    }
  }
  const SKILL_LEVEL_MOD: Record<string, string> = {
    fire: '+# to Level of all Fire Spell Skills', cold: '+# to Level of all Cold Spell Skills',
    lightning: '+# to Level of all Lightning Spell Skills', chaos: '+# to Level of all Chaos Spell Skills',
    minion: '+# to Level of all Minion Skills', projectile: '+# to Level of all Projectile Skills', melee: '+# to Level of all Melee Skills',
  };
  for (const [tag, names] of tagCount) {
    if (names.length >= 2 && SKILL_LEVEL_MOD[tag]) {
      out.push({ severity: 'info', kind: 'synergy', text: `${names.length} aktive Skills tragen den Tag „${tag}“ (${names.join(', ')}). Der Modifikator „${SKILL_LEVEL_MOD[tag]}“ wirkt auf alle davon, die Spells bzw. vom passenden Typ sind.`, todo: `Bei Waffen/Amuletten auf „${SKILL_LEVEL_MOD[tag]}“ achten.` });
    }
  }
  return out;
}
