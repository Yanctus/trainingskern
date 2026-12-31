import { describe, expect, it } from 'vitest';
import { strFromU8, strToU8, zlibSync } from 'fflate';
import { loadRawGameData } from '@exile/gamedata';
import * as C from '../src/index.ts';

const gd = new C.GameData(loadRawGameData());
const rules = C.DEFAULT_RULES;
const demo = () => C.buildDemoCharacter(gd, rules);
const target = () => C.buildDemoTarget(gd, rules);

describe('Item-Parser', () => {
  const text = `Item Class: Gloves
Rarity: Rare
Tempest Clutch
Grim Gloves
--------
Energy Shield: 118 (augmented)
--------
Requirements:
Level: 65
Int: 80
--------
Item Level: 75
--------
+41 to maximum Energy Shield
+82 to maximum Life
+37% to Lightning Resistance
--------
Corrupted`;
  it('liest Kopf, Anforderungen, Eigenschaften und Modifikatoren', () => {
    const it = C.parseItemText(text, gd);
    expect(it.name).toBe('Tempest Clutch');
    expect(it.baseType).toBe('Grim Gloves');
    expect(it.category).toBe('gloves');
    expect(it.rarity).toBe('rare');
    expect(it.itemLevel).toBe(75);
    expect(it.requirements).toMatchObject({ level: 65, int: 80 });
    expect(it.props.energyShield).toBe(118);
    expect(it.corrupted).toBe(true);
    expect(it.mods).toHaveLength(3);
  });
  it('erkennt Affix-Art, Stufe und Trade-ID aus den Spieldaten', () => {
    const it = C.parseItemText(text, gd);
    const life = it.mods.find((m) => m.template === '# to maximum Life')!;
    expect(life.affix).toBe('prefix');
    expect(life.tier!.rank).toBeGreaterThan(1);
    expect(life.tier!.rank).toBeLessThanOrEqual(life.tier!.of);
    expect(life.tradeHash).toBe('3299347043');
    const res = it.mods.find((m) => m.template === '#% to Lightning Resistance')!;
    expect(res.affix).toBe('suffix');
    expect(res.values).toEqual([37]);
  });
  it('liest die erweiterte Kopie mit Tier-Kopfzeilen', () => {
    const adv = `Item Class: Rings\nRarity: Rare\nStorm Loop\nTopaz Ring\n--------\nItem Level: 67\n--------\n{ Implicit Modifier }\n+28% to Lightning Resistance (implicit)\n--------\n{ Prefix Modifier "Stalwart" (Tier: 5) — Life }\n+41 to maximum Life\n{ Suffix Modifier "of the Kiln" (Tier: 5) }\n+25% to Fire Resistance`;
    const it = C.parseItemText(adv, gd);
    expect(it.mods.filter((m) => m.kind === 'implicit')).toHaveLength(1);
    const life = it.mods.find((m) => m.template === '# to maximum Life')!;
    expect(life.affix).toBe('prefix');
    expect(life.tier?.ingame).toBe(5);
  });
  it('trennt mehrere eingefügte Items', () => {
    expect(C.splitItemTexts(`${text}\n\n\n${text}`).length).toBe(2);
    expect(C.looksLikeItemText(text)).toBe(true);
    expect(C.looksLikeItemText('hallo')).toBe(false);
  });
});

describe('Charakterwerte und Tausch-Simulation', () => {
  it('berechnet fehlende Resistenzen, Überschuss und Spirit', () => {
    const st = demo();
    const res = Object.fromEntries(C.resistances(st, rules).map((r) => [r.key, r]));
    expect(res.lightningRes!.missing).toBe(24);
    expect(res.coldRes!.missing).toBe(7);
    expect(res.fireRes!.overcap).toBe(16);
    const sp = C.spiritInfo(st);
    expect(sp.reserved).toBe(130);
    expect(sp.missing).toBe(15);
  });
  it('simuliert einen Handschuh-Tausch additiv und verändert den Zustand nicht', () => {
    const st = demo();
    const cand = C.parseItemText(C.DEMO_CANDIDATE_TEXTS[0]!.text, gd);
    const sim = C.simulateSwap(st, 'gloves', cand, rules);
    const d = Object.fromEntries(sim.deltas.map((x) => [x.key, x]));
    expect(d.lightningRes!.delta).toBe(37 - 18);
    expect(d.lightningRes!.provenance).toBe('calculated');
    expect(d.int!.delta).toBe(21 - 12);
    expect(d.life!.delta).toBeGreaterThanOrEqual(82 - 45);
    expect(sim.dps.provenance).toBe('unknown');
    expect(st.items.find((i) => i.slot === 'gloves')!.name).toBe('Hollow Grasp');
    expect(st.stats.lightningRes.value).toBe(51);
    const applied = C.applySwap(st, 'gloves', cand, rules);
    expect(applied.stats.lightningRes.value).toBe(70);
    expect(applied.items.find((i) => i.slot === 'gloves')!.name).toBe('Tempest Clutch');
  });
  it('erkennt Änderungen zwischen zwei Ständen', () => {
    const a = demo();
    const b = C.applySwap(a, 'gloves', C.parseItemText(C.DEMO_CANDIDATE_TEXTS[0]!.text, gd), rules);
    b.level = 73;
    const diff = C.diffStates(a, b);
    expect(diff.hasChanges).toBe(true);
    expect(diff.levelChange).toEqual({ before: 72, after: 73 });
    expect(diff.itemChanges.some((c) => c.slot === 'gloves')).toBe(true);
    expect(C.diffStates(a, demo()).itemChanges).toHaveLength(0);
  });
});

describe('Gear-Optimizer', () => {
  it('gewichtet fehlende Lightning Resistance und fehlenden Spirit', () => {
    const r = C.optimize({ state: demo(), target: target(), rules, gd });
    const spirit = r.needs.find((n) => n.key === 'spirit')!;
    expect(spirit.gap).toBe(15);
    expect(spirit.blocker).toBe(true);
    expect(r.needs.find((n) => n.key === 'lightningRes')!.gap).toBe(24);
    expect(r.needs.some((n) => n.key === 'fireRes')).toBe(false);
    const top = r.recommendations[0]!;
    expect(top.priority).toBe('critical');
    expect(top.profile.some((p) => p.template === '# to Spirit')).toBe(true);
    const gloves = r.recommendations.find((x) => x.slot === 'gloves')!;
    expect(gloves.profile.some((p) => p.template === '#% to Lightning Resistance' && p.essential)).toBe(true);
  });
  it('erfindet keine DPS- oder Preiswerte', () => {
    const r = C.optimize({ state: demo(), target: target(), rules, gd });
    for (const rec of r.recommendations) {
      expect(rec.unknowns.join(' ')).toMatch(/DPS/);
      expect(rec.cost.cap).toBeNull();
      expect(rec.expected.every((d) => ['calculated', 'estimated', 'exact'].includes(d.provenance))).toBe(true);
    }
  });
  it('empfiehlt ohne Lücke nichts', () => {
    const st = demo();
    for (const k of ['fireRes', 'coldRes', 'lightningRes'] as const) st.stats[k] = { value: 75, provenance: 'exact' };
    st.stats.spirit = { value: 200, provenance: 'exact' };
    const r = C.optimize({ state: st, rules, gd });
    expect(r.recommendations.filter((x) => x.priority === 'critical')).toHaveLength(0);
  });
});

describe('Trade-Filter', () => {
  it('versteht Suchwünsche in natürlicher Sprache', () => {
    const a = C.parseTradeRequest('Suche mir bessere Handschuhe für maximal 10 Divine.');
    expect(a.category).toBe('gloves');
    expect(a.maxPrice).toBe(10);
    expect(a.currency).toBe('divine');
    const b = C.parseTradeRequest('Ich brauche einen Ring mit Lightning Resistance und Cold Damage.');
    expect(b.category).toBe('ring');
    expect(b.wanted.map((w) => w.label).join(' ')).toMatch(/Lightning Resistance/);
    const c = C.parseTradeRequest('Finde mir günstige Übergangsschuhe bis Level 75.');
    expect(c.category).toBe('boots');
    expect(c.maxRequiredLevel).toBe(75);
    const d = C.parseTradeRequest('Suche mir Breach Tablets mit maximalem XP-Bonus.');
    expect(d.category).toBe('tablet');
    expect(d.tabletType).toBe('Breach');
    expect(d.wanted.some((w) => /Experience/.test(w.template))).toBe(true);
  });
  it('baut eine gültige Abfrage mit AND- und COUNT-Gruppen, Preis und Level', () => {
    const f = C.emptyFilter('Conquerors of Wraeclast');
    f.category = 'armour.gloves';
    f.price = { max: 10, currency: 'divine' };
    f.requiredLevel = { max: 72 };
    f.corrupted = false;
    f.groups = [
      { type: 'and', filters: [C.statFilter(gd, '#% to Lightning Resistance', { min: 30 })] },
      { type: 'count', min: 1, filters: [C.statFilter(gd, '# to maximum Life', { min: 80 }), { text: 'Unbekannter Mod', min: 1 }] },
    ];
    const { query, skipped } = C.toTradeQuery(f);
    expect(query.status.option).toBe('securable');
    expect(query.stats[0].type).toBe('and');
    expect(query.stats[0].filters[0]).toMatchObject({ id: 'explicit.stat_1671376347', value: { min: 30 } });
    expect(query.stats[1]).toMatchObject({ type: 'count', value: { min: 1 } });
    expect(query.filters.trade_filters.filters.price).toMatchObject({ option: 'divine', max: 10 });
    expect(query.filters.req_filters.filters.lvl).toEqual({ max: 72 });
    expect(query.filters.misc_filters.filters.corrupted.option).toBe('false');
    expect(skipped).toHaveLength(1);
    const link = C.buildTradeLink(f, 'q-param');
    expect(link.plainUrl).toBe('https://www.pathofexile.com/trade2/search/poe2/Conquerors+of+Wraeclast');
    expect(link.deepUrl!.startsWith(link.plainUrl + '?q=')).toBe(true);
    expect(JSON.parse(decodeURIComponent(link.deepUrl!.split('?q=')[1]!)).query.stats).toHaveLength(2);
    expect(C.buildTradeLink(f, 'none').deepUrl).toBeUndefined();
    expect(C.describeFilter(f).length).toBeGreaterThan(1);
  });
  it('lockert Filter in eine COUNT-Gruppe', () => {
    const r = C.optimize({ state: demo(), target: target(), rules, gd }).recommendations.find((x) => x.slot === 'gloves')!;
    const relaxed = C.relaxFilter(r.tradeFilter);
    expect(relaxed.groups.some((g) => g.type === 'count')).toBe(true);
    expect(relaxed.groups.find((g) => g.type === 'and')!.filters.every((f) => f.essential)).toBe(true);
  });
  it('setzt einen Wunsch mit Budget in einen Filter um', () => {
    const intent = C.parseTradeRequest('Suche mir bessere Handschuhe für maximal 10 Divine.');
    const out = C.filterFromIntent(intent, { state: demo(), target: target(), rules, gd });
    expect(out.filter.category).toBe('armour.gloves');
    expect(out.filter.price).toMatchObject({ max: 10, currency: 'divine' });
    expect(out.filter.groups[0]!.filters.length).toBeGreaterThan(0);
  });
});

describe('Budget', () => {
  it('rechnet Währungen nur mit hinterlegten Kursen um und verteilt auf mehrere Upgrades', () => {
    const rates: C.CurrencyRate[] = [{ currency: 'exalted', value: 0.01, ref: 'divine', source: 'manuell', fetchedAt: '2026-12-19T00:00:00Z' }];
    const total = C.budgetTotal(C.DEMO_BUDGET, rates, 'divine');
    expect(total.total).toBeCloseTo(6 + 1.4, 5);
    expect(total.unconverted).toEqual(['chaos']);
    const recs = C.optimize({ state: demo(), target: target(), rules, gd }).recommendations;
    const plan = C.planBudget(recs, total.total, 'divine');
    expect(plan.entries.filter((e) => e.included).length).toBeGreaterThan(1);
    const spent = plan.entries.filter((e) => e.included).reduce((s, e) => s + e.amount, 0);
    expect(spent).toBeLessThanOrEqual(total.total + 1e-6);
  });
});

describe('Path-of-Building-Import', () => {
  it('liest einen Export-Code mit Werten, Items und Skills', () => {
    const xml = `<?xml version="1.0" encoding="UTF-8"?><PathOfBuilding2><Build level="80" className="Sorceress" ascendClassName="Stormweaver" mainSocketGroup="1">
<PlayerStat stat="Life" value="1500"/><PlayerStat stat="EnergyShield" value="3000"/><PlayerStat stat="Spirit" value="130"/><PlayerStat stat="Int" value="210"/>
<PlayerStat stat="LightningResist" value="75"/><PlayerStat stat="LightningResistOverCap" value="12"/></Build>
<Skills activeSkillSet="1"><SkillSet id="1"><Skill enabled="true"><Gem nameSpec="Arc" level="18" quality="0" enabled="true"/><Gem nameSpec="Controlled Destruction" level="1" quality="0" enabled="true"/></Skill></SkillSet></Skills>
<Items activeItemSet="1"><Item id="1">Rarity: RARE
Storm Loop
Topaz Ring
LevelReq: 16
Implicits: 1
+28% to Lightning Resistance
+41 to maximum Life</Item><ItemSet id="1"><Slot name="Ring 1" itemId="1"/></ItemSet></Items>
<Tree activeSpec="1"><Spec treeVersion="0_4" nodes="1,2,3"><URL>https://example.invalid/tree</URL></Spec></Tree></PathOfBuilding2>`;
    const code = Buffer.from(zlibSync(strToU8(xml))).toString('base64').replace(/\+/g, '-').replace(/\//g, '_');
    expect(C.looksLikePobCode(code)).toBe(true);
    expect(strFromU8(strToU8(C.decodePobCode(code)))).toContain('PathOfBuilding2');
    const imp = C.importPob(code, gd);
    expect(imp.character.level).toBe(80);
    expect(imp.character.ascendancy).toBe('Stormweaver');
    expect(imp.character.stats.life.value).toBe(1500);
    expect(imp.character.stats.lightningRes.value).toBe(87);
    const ring = imp.character.items.find((i) => i.slot === 'ring1')!;
    expect(ring.baseType).toBe('Topaz Ring');
    expect(ring.mods.find((m) => m.kind === 'implicit')!.template).toBe('#% to Lightning Resistance');
    expect(imp.character.skills[0]!.name).toBe('Arc');
    expect(imp.character.skills[0]!.supports[0]!.name).toBe('Controlled Destruction');
    expect(imp.character.tree!.nodes).toEqual([1, 2, 3]);
  });
});

describe('Skills, Fortschritt, Leveling, Farming', () => {
  it('findet fehlende Supports und Spirit-Probleme', () => {
    const issues = C.analyzeSkills(demo(), target(), gd);
    expect(issues.some((i) => i.kind === 'missing-support' && /Elemental Focus/.test(i.todo))).toBe(true);
    expect(issues.some((i) => i.kind === 'spirit')).toBe(true);
  });
  it('leitet den Fortschritt aus zählbaren Kriterien ab', () => {
    const cats = C.buildProgress(demo(), target(), rules, gd);
    expect(cats).toHaveLength(10);
    for (const c of cats) {
      const known = c.criteria.filter((x) => x.met !== null);
      expect(c.total).toBe(known.length);
      expect(c.met).toBe(known.filter((x) => x.met).length);
      expect(c).not.toHaveProperty('percent');
    }
    const todos = C.buildTodos(demo(), target(), C.optimize({ state: demo(), target: target(), rules, gd }).recommendations, rules, gd);
    expect(todos.length).toBeGreaterThan(3);
  });
  it('rechnet den XP-Multiplikator nach der PoB-Formel', () => {
    expect(C.xpMultiplier(72, 72, rules)).toBe(1);
    expect(C.xpMultiplier(90, 70, rules)).toBeLessThan(0.1);
    expect(C.xpMultiplier(95, 80, rules)).toBeCloseTo(Math.pow(100 / (100 + Math.pow(10.3, 2.5)), 1.5) * (1 / 1.1) * 0.935, 6);
    expect(C.tabletSlotsFor(2, rules)).toBe(1);
    expect(C.tabletSlotsFor(4, rules)).toBe(2);
    expect(C.tabletSlotsFor(6, rules)).toBe(3);
  });
  it('erstellt einen Leveling-Plan mit Sicherheitsabschlag und echten Trade-IDs', () => {
    const st = demo();
    const endgame = C.buildProgress(st, target(), rules, gd).find((c) => c.id === 'endgame');
    const plan = C.levelingPlan({ state: st, target: target(), rules, gd, targetLevel: 90, assessment: C.DEFAULT_ASSESSMENT, endgame });
    expect(plan.recommendedTier).toBeLessThanOrEqual(plan.bestXpTier);
    expect(plan.tierTable.filter((r) => r.recommended)).toHaveLength(1);
    expect(plan.tablets.length).toBe(plan.waystone.tabletSlots);
    expect(plan.tablets[0]!.wantedMods.find((m) => /Experience gain in Map/.test(m.text))!.id).toBe('explicit.stat_57434274');
    expect(plan.warnings[0]!.severity).toBe('high');
    expect(plan.waystone.filter.waystoneTier).toEqual({ min: plan.recommendedTier, max: plan.recommendedTier });
  });
  it('liefert alle zehn Farming-Strategien ohne erfundene Kosten', () => {
    const s = C.farmingStrategies({ state: demo(), target: target(), rules, gd, assessment: C.DEFAULT_ASSESSMENT });
    expect(s.map((x) => x.type)).toEqual(['xp', 'divine', 'currency', 'breach', 'abyss', 'delirium', 'ritual', 'expedition', 'boss', 'waystone']);
    for (const x of s) {
      expect(x.tablets.length).toBeGreaterThan(0);
      expect(x.investment.cost).toMatch(/Nicht bezifferbar/);
      expect(x.waystone.filter.category).toBe('map.waystone');
    }
    expect(s.find((x) => x.type === 'breach')!.tablets[0]!.mods.some((m) => /Breach/.test(m.text) && m.id)).toBe(true);
  });
});

describe('Ziel-Build aus Guide-Text', () => {
  const text = `Stormweaver Arc – Endgame
Helmet
Skycrown Tiara
+90 to maximum Life
+35% to Lightning Resistance
Ring: Dream Fragments
Ring
+30% to Cold Resistance
Arc - Elemental Focus - Controlled Destruction
Maximum Life: 2,400
Spirit: 130
Play it fast and stay mobile.`;
  it('erkennt Slots, Items, Modifikatoren, Skills und Zielwerte anhand der Spieldaten', () => {
    const d = C.draftBuildFromGuideText(text, gd, { sourceRef: 'https://example.com/guide' });
    expect(d.build.sourceType).toBe('guide');
    expect(d.build.sourceRef).toBe('https://example.com/guide');
    expect(d.build.ascendancy).toBe('Stormweaver');
    expect(d.build.className).toBe('Sorceress');
    const helmet = d.build.items.find((i) => i.slot === 'helmet')!;
    expect(helmet.baseType).toBe('Skycrown Tiara');
    expect(helmet.mods.map((m) => m.template)).toEqual(['# to maximum Life', '#% to Lightning Resistance']);
    expect(d.build.items.find((i) => i.slot === 'ring1')?.name).toBe('Dream Fragments');
    expect(d.build.items.find((i) => i.slot === 'ring2')?.mods).toHaveLength(1);
    expect(d.build.skills).toHaveLength(1);
    expect(d.build.skills[0]!.name).toBe('Arc');
    expect(d.build.skills[0]!.supports.map((s) => s.name)).toEqual(['Elemental Focus', 'Controlled Destruction']);
    expect(d.build.targetStats).toMatchObject({ life: 2400, spirit: 130 });
    expect(d.recognized).toMatchObject({ items: 2, mods: 3, skills: 1, supports: 2, stats: 2 });
  });
  it('gibt nicht zuordenbare Zeilen unverändert zurück statt zu raten', () => {
    const d = C.draftBuildFromGuideText(text, gd);
    expect(d.unrecognized).toContain('Play it fast and stay mobile.');
    expect(d.build.items.every((i) => i.mods.every((m) => m.text !== 'Play it fast and stay mobile.'))).toBe(true);
  });
});

describe('Passive Tree', () => {
  // Kleiner Baum: Start 1 – 2 – 3(Notable) und 2 – 4 – 5(Keystone); 9 ist nicht verbunden; 20/21 gehören zur Ascendancy.
  const data: C.TreeData = {
    version: 'test', bounds: { minX: 0, minY: 0, maxX: 10, maxY: 10 },
    classes: [{ name: 'Sorceress', start: 1, ascendancies: [{ name: 'Stormweaver', start: 20 }] }],
    nodes: [
      { id: 1, x: 0, y: 0, kind: 'classStart', name: 'Start', stats: [], out: [2, 20], classes: ['Sorceress'] },
      { id: 2, x: 1, y: 0, kind: 'small', name: 'A', stats: ['+5 to Intelligence'], out: [3, 4] },
      { id: 3, x: 2, y: 0, kind: 'notable', name: 'Big', stats: [], out: [] },
      { id: 4, x: 1, y: 1, kind: 'small', name: 'B', stats: [], out: [5] },
      { id: 5, x: 1, y: 2, kind: 'keystone', name: 'Key', stats: [], out: [] },
      { id: 9, x: 9, y: 9, kind: 'small', name: 'Far', stats: [], out: [] },
      { id: 20, x: 5, y: 5, kind: 'ascStart', name: 'Stormweaver', stats: [], out: [21], asc: 'Stormweaver' },
      { id: 21, x: 5, y: 6, kind: 'notable', name: 'Asc', stats: [], out: [], asc: 'Stormweaver' },
    ],
  };
  const ix = C.indexTree(data);

  it('liefert die nächsten Punkte in vergebbarer Reihenfolge, das nächste größere Ziel zuerst', () => {
    const plan = C.passivePlan(ix, [], [{ title: 'Ziel', nodes: [2, 3, 4, 5, 21] }], { className: 'Sorceress', ascendancy: 'Stormweaver' });
    expect(plan.stageIndex).toBe(0);
    expect(plan.stages[0]).toMatchObject({ total: 5, allocated: 0, missing: 5 });
    expect(plan.next.map((s) => s.id)).toEqual([21, 2, 3, 4, 5]);
    expect(plan.next[1]!.goal?.name).toBe('Big');
    expect(plan.next.every((s) => s.connected)).toBe(true);
    // Jeder Schritt grenzt an einen bereits vergebenen Punkt oder Startknoten.
    const have = new Set([1, 20]);
    for (const s of plan.next) { expect((ix.adj.get(s.id) ?? []).some((o) => have.has(o))).toBe(true); have.add(s.id); }
  });

  it('wählt den ersten offenen Abschnitt, zählt Abweichungen und rät nichts bei unverbundenen oder unbekannten Punkten', () => {
    const stages = [{ title: 'Früh', nodes: [2, 3] }, { title: 'Endgame', nodes: [2, 3, 9, 777] }];
    const plan = C.passivePlan(ix, [2, 3, 4], stages, { className: 'Sorceress' });
    expect(plan.stageIndex).toBe(1);
    expect(plan.stages.map((s) => s.missing)).toEqual([0, 1]);
    expect(plan.next).toHaveLength(1);
    expect(plan.next[0]).toMatchObject({ id: 9, connected: false });
    expect(plan.extra).toEqual([4]);
    expect(plan.unknown).toBe(1);
    expect(plan.notes.join(' ')).toMatch(/anderen Patch/);
    expect(C.passivePlan(ix, [2, 3], [{ title: 'Früh', nodes: [2, 3] }]).stageIndex).toBe(-1);
  });

  it('übernimmt mehrere Bäume eines PoB-Builds als Abschnitte', () => {
    const xml = `<?xml version="1.0" encoding="UTF-8"?><PathOfBuilding2><Build level="40" className="Sorceress" ascendClassName="Stormweaver"></Build>
<Tree activeSpec="2"><Spec title="Level 20" treeVersion="1_0" nodes="2,3"></Spec><Spec title="Endgame" treeVersion="1_0" nodes="2,3,4,5"></Spec></Tree></PathOfBuilding2>`;
    const tree = C.importPob(xml, gd).character.tree;
    expect(tree?.nodes).toEqual([2, 3, 4, 5]);
    expect(tree?.stages?.map((s) => s.title)).toEqual(['Level 20', 'Endgame']);
    expect(C.stagesOf(tree)).toHaveLength(2);
  });
});

describe('Build-Links und echter Passive Tree', () => {
  it('löst Build-Links zu den Code-Adressen auf, die Path of Building nutzt – und nichts anderes', () => {
    expect(C.resolveBuildLink('https://poe.ninja/poe2/pob/2ef32')).toMatchObject({ site: 'poe.ninja', id: '2ef32', rawUrl: 'https://poe.ninja/poe2/pob/raw/2ef32' });
    expect(C.resolveBuildLink('poe.ninja/poe2/pob/2ef32/')?.rawUrl).toBe('https://poe.ninja/poe2/pob/raw/2ef32');
    expect(C.resolveBuildLink('pob2://poeninja/2ef32')?.rawUrl).toBe('https://poe.ninja/poe2/pob/raw/2ef32');
    expect(C.resolveBuildLink('https://pobb.in/AbC_12-x')?.rawUrl).toBe('https://pobb.in/pob/AbC_12-x');
    expect(C.resolveBuildLink('https://maxroll.gg/poe2/pob/ab12cd')?.rawUrl).toBe('https://maxroll.gg/poe2/api/pob/ab12cd');
    expect(C.resolveBuildLink('https://mobalytics.gg/poe-2/builds/phylaris-duelist-swords')).toBeNull();
    expect(C.resolveBuildLink('https://poe.ninja/poe2/builds/char/foo')).toBeNull();
    expect(C.resolveBuildLink('https://poe.ninja/poe2/pob/../../etc')).toBeNull();
    expect(C.resolveBuildLink('https://evil.example/poe.ninja/poe2/pob/2ef32')).toBeNull();
    expect(C.resolveBuildLink('text mit https://poe.ninja/poe2/pob/2ef32 darin')).toBeNull();
  });

  it('plant den Demo-Baum auf den echten Baumdaten: gültige Reihenfolge, Abschnitte, Abweichung', async () => {
    const { loadRawGameData } = await import('@exile/gamedata');
    const ix = C.indexTree(loadRawGameData().tree as C.TreeData);
    expect(ix.data.nodes.length).toBeGreaterThan(4000);
    const stages = [{ title: 'Bis Level 72', nodes: C.DEMO_TREE.early }, { title: 'Endgame', nodes: C.DEMO_TREE.endgame }];
    const who = { className: 'Sorceress', ascendancy: 'Stormweaver' };
    const plan = C.passivePlan(ix, C.DEMO_TREE.current, stages, who);
    expect(plan.unknown).toBe(0);
    expect(plan.stageIndex).toBe(0);
    expect(plan.extra).toHaveLength(1);
    expect(plan.next.length).toBe(plan.stages[0]!.missing);
    expect(plan.next.every((s) => s.connected)).toBe(true);
    const cls = ix.data.classes.find((c) => c.name === 'Sorceress')!;
    const have = new Set<number>([...C.DEMO_TREE.current, cls.start!, cls.ascendancies.find((a) => a.name === 'Stormweaver')!.start!]);
    for (const s of plan.next) { expect((ix.adj.get(s.id) ?? []).some((o) => have.has(o))).toBe(true); have.add(s.id); }
    // Ein gewählter Abschnitt wird statt des ersten offenen geplant.
    const end = C.passivePlan(ix, C.DEMO_TREE.current, stages, { ...who, stage: 1 });
    expect(end.stageIndex).toBe(1);
    expect(end.next.length).toBe(end.stages[1]!.missing);
    expect(end.next.every((s) => s.connected)).toBe(true);
    // Nach dem ersten Abschnitt folgt der zweite.
    const later = C.passivePlan(ix, [...C.DEMO_TREE.current, ...C.DEMO_TREE.early], stages, who);
    expect(later.stageIndex).toBe(1);
  });
});

describe('Kaufplan über mehrere Slots', () => {
  const item = (cls: string, base: string, name: string, mods: string[], level = 60) => C.parseItemText(`Item Class: ${cls}\nRarity: Rare\n${name}\n${base}\n--------\nRequirements:\nLevel: ${level}\n--------\nItem Level: 75\n--------\n${mods.join('\n')}`, gd);
  const cand = (id: string, slot: C.SlotId, it: C.Item, divine: number | null): C.PlanCandidate => ({ id, slot, item: it, price: divine == null ? null : { amount: divine, currency: 'divine' }, priceInRef: divine });
  const offers = () => [
    cand('A', 'gloves', item('Gloves', 'Grim Gloves', 'Storm Grip', ['+45% to Lightning Resistance']), 4),
    cand('C', 'gloves', item('Gloves', 'Grim Gloves', 'Half Grip', ['+40% to Lightning Resistance', '+10% to Cold Resistance']), 1),
    cand('B', 'belt', item('Belts', 'Double Belt', 'Frost Cord', ['+19% to Fire Resistance', '+10% to Cold Resistance']), 1),
    cand('E', 'belt', item('Belts', 'Double Belt', 'Thin Cord', ['+19% to Fire Resistance', '+8% to Cold Resistance']), 0.5),
    cand('D', 'boots', item('Boots', 'Bound Sandals', 'Wide Step', ['+33% to Fire Resistance', '+21% to Cold Resistance', '+30% to Lightning Resistance']), 10),
  ];

  it('findet die günstigste Kombination, die alle Elementar-Resistenzen ans Cap bringt', () => {
    const s = demo();
    const before = JSON.stringify(s);
    const plan = C.planPurchases(s, offers(), target(), rules, { ref: 'divine', budget: 6 });
    expect(JSON.stringify(s)).toBe(before);
    expect(plan.baseline.resGap).toBe(31); // Cold 7 + Lightning 24
    expect(plan.considered).toBe(3 * 3 * 2 - 1);
    const best = plan.combos[0]!;
    expect(best.covers).toBe(true);
    expect(best.picks.map((p) => p.candidateId).sort()).toEqual(['A', 'E']);
    expect(best.cost.inRef).toBe(4.5);
    expect(best.withinBudget).toBe(true);
    expect(best.resistances.filter((r) => r.key !== 'chaosRes').every((r) => r.missing === 0)).toBe(true);
    // Der vorher schon fehlende Spirit bleibt offen, gilt aber nicht als neue Lücke
    expect(best.newIssues).toEqual([]);
    expect(best.openIssues.some((t) => t.startsWith('Spirit'))).toBe(true);
    // Deckende Kombinationen stehen vor nicht deckenden, günstigere vor teureren
    const covering = plan.combos.filter((c) => c.covers);
    expect(plan.combos.slice(0, covering.length).every((c) => c.covers)).toBe(true);
    expect(covering.map((c) => c.cost.inRef)).toEqual([...covering.map((c) => c.cost.inRef)].sort((a, b) => a - b));
    // Keine Kombination, die nur eine andere um weitere Käufe ergänzt, ohne bei den Resistenzen besser zu sein
    const all = C.planPurchases(s, offers(), target(), rules, { ref: 'divine', limit: 30 }).combos;
    for (const c of all) {
      const ids = new Set(c.picks.map((p) => p.candidateId));
      expect(all.some((k) => k !== c && k.picks.length < c.picks.length && k.picks.every((p) => ids.has(p.candidateId)) && k.resGap <= c.resGap && k.newIssues.length <= c.newIssues.length)).toBe(false);
    }
    expect(all.some((c) => c.picks.length > 1)).toBe(true);
    // Nichts in der Auswahl ist schlechter als „nichts kaufen“
    expect(all.every((c) => c.covers || c.resGap < 31)).toBe(true);
    const useless = C.planPurchases(s, [cand('Z', 'belt', item('Belts', 'Double Belt', 'Bare Cord', ['+10 to maximum Life']), 1)], target(), rules, { ref: 'divine' });
    expect(useless.combos).toEqual([]);
    expect(useless.notes.join(' ')).toContain('verkleinert die Lücke');
  });

  it('wertet neue Lücken und fehlende Preise ehrlich: nicht tragbar ist keine Lösung, ohne Preis kein Budget-Urteil', () => {
    const s = demo();
    const tooHigh = cand('X', 'gloves', item('Gloves', 'Grim Gloves', 'Later Grip', ['+45% to Lightning Resistance', '+10% to Cold Resistance'], 99), 0.1);
    const plan = C.planPurchases(s, [tooHigh], target(), rules, { ref: 'divine' });
    expect(plan.combos[0]!.covers).toBe(false);
    expect(plan.combos[0]!.newIssues.join(' ')).toContain('Level 99');
    expect(plan.notes.join(' ')).toContain('Keine Kombination');

    const noPrice = C.planPurchases(s, [...offers().filter((o) => o.id !== 'A'), cand('A', 'gloves', offers()[0]!.item, null)], target(), rules, { ref: 'divine', budget: 100, limit: 30 });
    const withA = noPrice.combos.find((c) => c.picks.some((p) => p.candidateId === 'A'))!;
    expect(withA.cost.unpriced).toBe(1);
    expect(withA.withinBudget).toBeNull();
    // Vollständig bepreiste, deckende Kombinationen stehen davor
    expect(noPrice.combos[0]!.cost.unpriced).toBe(0);
    expect(C.planPurchases(s, [], target(), rules, { ref: 'divine' }).combos).toEqual([]);
  });

  it('Einkaufsliste: bewertet jede Alternative mit dem Rest der Liste – die Rangfolge kippt, wenn woanders etwas auf der Liste steht', () => {
    const s = demo();
    const before = JSON.stringify(s);
    const list = (ids: string[]) => C.simulateShoppingList(s, offers(), target(), rules, ids, { ref: 'divine', budget: 6 });
    const gloves = (l: C.ShoppingList) => l.slots.find((x) => x.slot === 'gloves')!.options;

    const empty = list([]);
    expect(JSON.stringify(s)).toBe(before);
    expect(empty.picks).toEqual([]);
    expect(empty.coveredPct).toBe(0);
    expect(empty.withinBudget).toBeNull();
    expect(empty.baseline.needPoints).toBeGreaterThan(0);
    // Für sich allein: „Half Grip“ deckt Lightning und einen Teil Cold, „Storm Grip“ nur Lightning
    expect(gloves(empty).map((o) => o.candidateId)).toEqual(['C', 'A']);
    expect(gloves(empty)[0]!.best).toBe(true);
    expect(gloves(empty).every((o) => o.rank === o.soloRank && o.gainPct === o.soloPct && !o.onList)).toBe(true);
    expect(gloves(empty)[0]!.gainPct).toBeCloseTo((gloves(empty)[0]!.gainPoints / empty.baseline.needPoints) * 100, 0);

    // Steht ein Gürtel mit Cold Resistance auf der Liste, ist das Cold auf den Handschuhen nichts mehr wert – und kostet Lightning
    const withBelt = list(['B']);
    expect(withBelt.chosen).toEqual(['B']);
    expect(gloves(withBelt).map((o) => o.candidateId)).toEqual(['A', 'C']);
    expect(gloves(withBelt)[0]).toMatchObject({ candidateId: 'A', rank: 1, soloRank: 2, best: true, resGapAfter: 0 });
    expect(gloves(withBelt)[1]!.gainPct).toBeLessThan(gloves(withBelt)[1]!.soloPct!);
    expect(withBelt.slots.find((x) => x.slot === 'belt')!.options.find((o) => o.candidateId === 'B')!.onList).toBe(true);

    // Die ganze Liste: Resistenzen, Kosten, Budget
    const full = list(['A', 'E']);
    expect(full.covers).toBe(true);
    expect(full.resGap).toBe(0);
    expect(full.cost.inRef).toBe(4.5);
    expect(full.withinBudget).toBe(true);
    expect(full.coveredPct).toBeGreaterThan(0);
    expect(full.coveredPct).toBeLessThan(100); // Spirit und Ziel-Build bleiben offen
    expect(full.remaining.some((n) => n.key === 'spirit')).toBe(true);
    // Was die Liste schon deckt, bringt als weiteres Item nichts mehr – oder kostet sogar
    expect(full.slots.find((x) => x.slot === 'boots')!.options[0]!.best).toBe(false);

    // Unbekannte Kennungen fallen weg, je Slot gilt die letzte Wahl
    expect(list(['nope', 'A', 'C']).chosen).toEqual(['C']);
    expect(list(['A', 'D']).withinBudget).toBe(false);
  });

  it('Einkaufsliste: ohne offenen Bedarf gibt es keine Prozentwerte, und die schrittweise Liste nimmt nur, was etwas bringt', () => {
    const s = demo();
    const greedy = C.greedyShoppingList(s, offers(), target(), rules);
    expect(greedy.length).toBeGreaterThan(0);
    const l = C.simulateShoppingList(s, offers(), target(), rules, greedy, { ref: 'divine' });
    expect(l.newIssues).toEqual([]);
    expect(l.coveredPoints).toBeGreaterThan(0);
    // Kein weiteres Item aus einem freien Slot würde die Liste noch verbessern
    const free = l.slots.filter((x) => !x.options.some((o) => o.onList));
    expect(free.every((x) => !x.options[0]!.best)).toBe(true);
    expect(C.greedyShoppingList(s, [cand('Z', 'belt', item('Belts', 'Double Belt', 'Bare Cord', []), 1)], target(), rules)).toEqual([]);

    // Stehen die Resistenzen schon am Cap, zeigt der Kaufplan nur, was sie dort hält und sonst Bedarf abbaut
    const capped = offers().filter((o) => o.id === 'A' || o.id === 'E').reduce((st, o) => C.applySwap(st, o.slot, { ...o.item, slot: o.slot }, rules), s);
    const plan = C.planPurchases(capped, [...offers(), cand('Z', 'ring1', item('Rings', 'Ruby Ring', 'Bare Loop', []), 1)], target(), rules, { ref: 'divine', limit: 30 });
    expect(plan.baseline.resGap).toBe(0);
    expect(plan.combos.every((c) => c.covers && c.score > 0)).toBe(true);
    expect(plan.combos.map((c) => c.score)).toEqual([...plan.combos.map((c) => c.score)].sort((a, b) => b - a));
    expect(plan.notes.join(' ')).not.toContain('verkleinert die Lücke');

    // Ein Charakter ohne Ziel-Build, dessen Lücken wir nicht kennen: kein Bedarf → kein Prozentwert
    const bare = { ...s, items: [], skills: [], stats: {} } as unknown as C.CharacterState;
    const none = C.simulateShoppingList(bare, offers(), undefined, rules, ['A'], { ref: 'divine' });
    if (none.baseline.needPoints === 0) {
      expect(none.coveredPct).toBeNull();
      expect(none.slots.every((x) => x.options.every((o) => o.gainPct === null))).toBe(true);
    }
  });
});

describe('Build-Profil und Sortierung nach Ziel', () => {
  const tree = C.indexTree(loadRawGameData().tree as C.TreeData);
  const item = (cls: string, base: string, name: string, mods: string[], head = '') => C.parseItemText(`Item Class: ${cls}\nRarity: Rare\n${name}\n${base}\n--------\n${head}Requirements:\nLevel: 60\n--------\nItem Level: 80\n--------\n${mods.join('\n')}`, gd);
  const cand = (id: string, slot: C.SlotId, it: C.Item, divine = 1): C.PlanCandidate => ({ id, slot, item: it, price: { amount: divine, currency: 'divine' }, priceInRef: divine });
  const withMain = (name: string, extra: Partial<C.SkillSetup> = {}) => { const s = demo(); s.skills = [C.enrichSkill(C.newSkill(name, { level: 18, isMain: true, ...extra }), gd)]; return s; };
  const profileOf = (s: C.CharacterState, t?: C.TargetBuild) => C.deriveBuildProfile(C.profileInput(s, t), gd, tree);
  const keys = (p: C.BuildProfile) => ({ on: p.drivers.map((d) => d.key), off: p.ignored.map((d) => d.key) });

  it('leitet aus dem Hauptskill ab, welche Schadenswerte wirken', () => {
    // Spell (Demo-Ziel: Arc): Attack-Werte tun nichts, fremde Elemente auch nicht
    const spell = profileOf(demo(), target());
    expect(spell).toMatchObject({ usable: true, kind: 'spell', basis: 'target' });
    expect(spell.mainSkill).toMatchObject({ name: 'Arc', assumed: false });
    expect(spell.damageTypes.map((d) => d.type)).toEqual(['lightning']);
    expect(keys(spell).on).toEqual(expect.arrayContaining(['spellDamageInc', 'castSpeedInc', 'lightningDamageInc', 'lightningSpellSkillLevel', 'spellSkillLevel', 'elementalDamageInc']));
    expect(keys(spell).off).toEqual(expect.arrayContaining(['attackSpeedInc', 'attackDamageInc', 'accuracy', 'fireDamageInc', 'physDamageInc', 'minionDamageInc', 'fireSpellSkillLevel', 'meleeSkillLevel', 'flatFireAttack']));
    // Der Build nimmt Spell Damage im Baum – das steht als Beleg im Profil
    expect(spell.drivers.find((d) => d.key === 'spellDamageInc')!.treeNodes).toBeGreaterThan(0);

    // Attack mit Schwert: Spell-Werte tun nichts, Attack Speed und Melee-Level wirken
    const attack = profileOf(withMain('Cyclone'));
    expect(attack).toMatchObject({ usable: true, kind: 'attack', basis: 'character' });
    expect(attack.damageTypes).toEqual([{ type: 'physical', label: 'Physical', from: 'weapon' }]);
    expect(attack).toMatchObject({ kindLabel: 'Attack', mainSkill: { weaponSet: 'both' } });
    expect(keys(attack).on).toEqual(expect.arrayContaining(['attackSpeedInc', 'attackDamageInc', 'physDamageInc', 'meleeSkillLevel', 'critChanceInc', 'flatColdAttack', 'extraFire']));
    expect(keys(attack).off).toEqual(expect.arrayContaining(['castSpeedInc', 'spellDamageInc', 'spellSkillLevel', 'lightningSpellSkillLevel', 'minionSkillLevel', 'fireDamageInc', 'projectileSkillLevel']));
    expect(attack.drivers.find((d) => d.key === 'physDamageInc')!.applies).toBe('full');
    // Trefferchance unbekannt: Accuracy zählt halb; bei 100 % laut Path of Building gar nicht
    expect(attack.drivers.find((d) => d.key === 'accuracy')!.applies).toBe('partial');
    const capped = withMain('Cyclone');
    capped.customStats = [{ key: 'HitChance', label: 'Hit Chance', value: 100, unit: '%', category: 'offense', provenance: 'exact' }];
    expect(keys(profileOf(capped)).off).toContain('accuracy');
    // Es zählt die Trefferchance des Charakters, nicht die eines importierten Ziel-Builds
    const t = target();
    t.skills = capped.skills;
    t.targetCustomStats = capped.customStats;
    const mine = withMain('Cyclone');
    mine.customStats = [{ key: 'HitChance', label: 'Hit Chance', value: 82, unit: '%', category: 'offense', provenance: 'exact' }];
    expect(profileOf(mine, t).drivers.find((d) => d.key === 'accuracy')).toMatchObject({ applies: 'full' });
    expect(profileOf(withMain('Cyclone'), t).drivers.find((d) => d.key === 'accuracy')).toMatchObject({ applies: 'partial' });

    // Fügt der Build Feuerschaden hinzu, mischt er Schadensarten – Werte für eine einzelne Art zählen dann halb
    const mixed = withMain('Cyclone');
    // Schreibweise wie in den Spieldaten: „Fire damage to Attacks“
    mixed.items = [...mixed.items.filter((i) => i.slot !== 'gloves'), { ...item('Gloves', 'Grim Gloves', 'Ember Grip', ['Adds 10 to 20 Fire damage to Attacks']), slot: 'gloves' }];
    const m = profileOf(mixed);
    expect(m.damageTypes.map((d) => d.type)).toEqual(['physical', 'fire']);
    expect(m.drivers.find((d) => d.key === 'fireDamageInc')!.applies).toBe('partial');
    expect(m.drivers.find((d) => d.key === 'physDamageInc')!.applies).toBe('partial');

    // Minions: nur Minion-Werte
    const minion = profileOf(withMain('Skeletal Sniper'));
    expect(minion.kind).toBe('minion');
    expect(keys(minion).on.sort()).toEqual(['minionDamageInc', 'minionSkillLevel']);

    // Ohne markierten Hauptskill: der Skill mit den meisten Supports, als Annahme gekennzeichnet; Auren zählen nicht
    const guess = demo();
    guess.skills = [C.enrichSkill(C.newSkill('Herald of Ash'), gd), C.enrichSkill(C.newSkill('Cyclone', { supports: [{ name: 'Rapid Attacks I' }] }), gd)];
    expect(profileOf(guess).mainSkill).toMatchObject({ name: 'Cyclone', assumed: true });
    // Unbekannter Hauptskill oder keine Skills: kein Profil, keine Bewertung
    expect(profileOf(withMain('Kein echter Skill'))).toMatchObject({ usable: false, kind: 'unknown' });
    const none = demo(); none.skills = [];
    expect(profileOf(none)).toMatchObject({ usable: false, mainSkill: null });
  });

  it('vergibt Schadens-Punkte nur für Werte, die für den Build wirken', () => {
    const attack = profileOf(withMain('Cyclone'));
    const speed = item('Gloves', 'Grim Gloves', 'Swift Grip', ['14% increased Attack Speed', '25% increased Critical Hit Chance']);
    const caster = item('Gloves', 'Grim Gloves', 'Mage Grip', ['20% increased Cast Speed', '40% increased Spell Damage']);
    const a = C.damageFit(attack, speed, gd);
    expect(a.points).toBeGreaterThan(100);
    expect(a.parts.map((p) => p.key).sort()).toEqual(['attackSpeedInc', 'critChanceInc']);
    expect(a.parts.every((p) => p.points > 0 && p.points <= 150)).toBe(true);
    const c = C.damageFit(attack, caster, gd);
    expect(c.points).toBe(0);
    expect(c.ignored.map((x) => x.key).sort()).toEqual(['castSpeedInc', 'spellDamageInc']);
    // Derselbe Handschuh ist für einen Spell-Build genau umgekehrt zu lesen
    const spell = profileOf(demo(), target());
    expect(C.damageFit(spell, caster, gd).points).toBeGreaterThan(0);
    expect(C.damageFit(spell, speed, gd).ignored.map((x) => x.key)).toContain('attackSpeedInc');
    // Vergleich mit dem heutigen Item: nur der Unterschied zählt
    const d = C.damageDelta(attack, speed, { ...speed, mods: speed.mods.filter((x) => !/Critical/.test(x.text)) }, gd);
    expect(d.points).toBeLessThan(0);
    expect(d.parts).toHaveLength(1);
    expect(d.parts[0]).toMatchObject({ key: 'critChanceInc', value: -25 });
    expect(d.weapon).toBeNull();
    // Ohne Profil keine Punkte
    expect(C.damageFit(profileOf(withMain('Kein echter Skill')), speed, gd)).toEqual({ points: 0, parts: [], ignored: [], unrated: [] });

    // Punkte hängen an der Höhe des Werts – auch wenn er auf diesem Itemtyp gar nicht rollen kann (dann am besten Wert im Spiel)
    const lvl = (n: number) => C.damageFit(spell, item('Rings', 'Gold Ring', 'Loop', [`+${n} to Level of all Lightning Spell Skills`]), gd);
    expect(lvl(1).points).toBeGreaterThan(0);
    expect(lvl(3).points).toBeGreaterThan(lvl(1).points);
    expect(lvl(1).parts[0]!.unscaled).toBeUndefined();
    const weak = C.damageFit(attack, item('Gloves', 'Grim Gloves', 'Weak Grip', ['3% increased Attack Damage']), gd);
    const strong = C.damageFit(attack, item('Gloves', 'Grim Gloves', 'Strong Grip', ['16% increased Attack Speed']), gd);
    expect(weak.points).toBeLessThan(strong.points / 2);
    // Auch Werte, die nur über besondere Wege auf Items kommen, haben einen Vergleichswert – nichts zählt pauschal
    for (const line of ['12% increased Elemental Damage', 'Gain 10% of Damage as Extra Chaos Damage', 'Damage Penetrates 5% Elemental Resistances']) {
      const part = C.damageFit(spell, item('Rings', 'Gold Ring', 'Odd Loop', [line]), gd).parts[0]!;
      expect(part.points).toBeGreaterThan(0);
      expect(part.unscaled).toBeUndefined();
    }

    // Attack-Zeilen in der Schreibweise der Spieldaten und für Attacks eigene Crit-Werte zählen
    const quiver = C.damageFit(attack, item('Gloves', 'Grim Gloves', 'Hunter Grip', ['Adds 9 to 15 Fire damage to Attacks', '30% increased Critical Hit Chance for Attacks', '25% increased Critical Damage Bonus for Attack Damage']), gd);
    expect(quiver.parts.map((p) => p.key).sort()).toEqual(['attackCritChanceInc', 'attackCritDamageInc', 'flatFireAttack']);
    expect(C.damageFit(spell, item('Gloves', 'Grim Gloves', 'Hunter Grip', ['30% increased Critical Hit Chance for Attacks']), gd).ignored.map((x) => x.key)).toEqual(['attackCritChanceInc']);
    // „Attack and Cast Speed“ wirkt für beide Arten – gezählt wird die Hälfte, die zum Build gehört
    const both = item('Gloves', 'Grim Gloves', 'Quick Grip', ['8% increased Attack and Cast Speed']);
    expect(C.damageFit(attack, both, gd).parts.map((p) => p.key)).toEqual(['attackSpeedInc']);
    expect(C.damageFit(spell, both, gd).parts.map((p) => p.key)).toEqual(['castSpeedInc']);
    // Was nach Schaden aussieht, aber nicht eingeordnet werden kann, steht unter „nicht bewertet“ – ohne Punkte
    const odd = C.damageFit(attack, item('Gloves', 'Grim Gloves', 'Odd Grip', ['20% increased Damage with Bow Skills', '+40 to maximum Life', '10% of Damage taken Recouped as Life']), gd);
    expect(odd).toMatchObject({ points: 0, parts: [], unrated: ['20% increased Damage with Bow Skills'] });
  });

  it('rechnet den Schaden einer Waffe aus dem Item-Text und nähert ihn sonst aus Basis und Modifikatoren', () => {
    const mods = ['Adds 20 to 40 Physical Damage', '80% increased Physical Damage', 'Adds 5 to 9 Fire Damage', '10% increased Attack Speed'];
    const exact = item('Two Hand Swords', 'Corroded Longsword', 'Edge', mods, 'Physical Damage: 52-97 (augmented)\nFire Damage: 5-9 (augmented)\nCritical Hit Chance: 5.00%\nAttacks per Second: 1.43 (augmented)\n--------\n');
    // Die Eigenschaftszeile „Fire Damage“ ist kein Modifikator
    expect(exact.mods.map((x) => x.template)).not.toContain('Fire Damage: ##');
    expect(exact.mods).toHaveLength(4);
    // (52+97)/2 + (5+9)/2 = 81,5 · 1,43
    expect(C.weaponDps(exact, gd)).toEqual({ dps: 116.5, aps: 1.43, provenance: 'calculated' });
    const rough = C.weaponDps(item('Two Hand Swords', 'Corroded Longsword', 'Edge', mods), gd)!;
    expect(rough.provenance).toBe('estimated');
    expect(Math.abs(rough.dps - 116.5)).toBeLessThan(1);
    expect(C.weaponDps(item('Gloves', 'Grim Gloves', 'Grip', ['+10 to maximum Life']), gd)).toBeNull();
    // Nur bei Waffen eines Attack-Builds gibt es den Vergleich
    // Elementarschaden steht in der Eigenschaftszeile – auch ohne passenden Modifikator (z. B. durch eine Rune)
    expect(C.weaponDps(item('Two Hand Swords', 'Corroded Longsword', 'Rune Edge', [], 'Physical Damage: 10-20\nElemental Damage: 5-9 (augmented), 3-7 (augmented)\nAttacks per Second: 2.00\n--------\n'), gd)).toEqual({ dps: 54, aps: 2, provenance: 'calculated' });
    const better = item('Two Hand Swords', 'Corroded Longsword', 'Keen Edge', mods, 'Physical Damage: 60-110 (augmented)\nFire Damage: 5-9 (augmented)\nAttacks per Second: 1.50 (augmented)\n--------\n');
    const w = C.damageDelta(profileOf(withMain('Cyclone')), exact, better, gd).weapon!;
    expect(w.before!.dps).toBe(116.5);
    expect(w.after!.dps).toBe(138);
    expect(w.pct).toBe(18.5);
    expect(C.damageDelta(profileOf(demo(), target()), exact, better, gd).weapon).toBeNull();
    // Ist eine Seite nur geschätzt, gibt es beide Werte, aber keine Prozentzahl
    const guess = C.damageDelta(profileOf(withMain('Cyclone')), item('Two Hand Swords', 'Corroded Longsword', 'Edge', mods), better, gd).weapon!;
    expect(guess).toMatchObject({ pct: null, before: { provenance: 'estimated' }, after: { provenance: 'calculated' } });
    // Ein Angebot für das Waffenset, das der Hauptskill nicht benutzt, wird nicht nach Schaden bewertet
    const set1 = profileOf(withMain('Cyclone', { weaponSet: 1 }));
    expect(C.damageDelta(set1, undefined, better, gd, 'weapon2')).toMatchObject({ inactiveSet: true, points: 0, weapon: null });
    expect(C.damageDelta(set1, exact, better, gd, 'weapon1')).toMatchObject({ inactiveSet: false, weapon: { pct: 18.5 } });
  });

  it('sortiert die Rangliste nach dem gewählten Ziel und stellt dazu eine Liste zusammen', () => {
    const s = withMain('Cyclone');
    const profile = profileOf(s);
    const offers = [
      cand('RES', 'gloves', item('Gloves', 'Grim Gloves', 'Storm Grip', ['+45% to Lightning Resistance'])),
      cand('DMG', 'gloves', item('Gloves', 'Grim Gloves', 'Swift Grip', ['14% increased Attack Speed', '25% increased Critical Hit Chance', '+37% to Lightning Resistance'])),
      cand('MF', 'gloves', item('Gloves', 'Grim Gloves', 'Lucky Grip', ['20% increased Rarity of Items found', '+37% to Lightning Resistance'])),
      cand('CAST', 'gloves', item('Gloves', 'Grim Gloves', 'Mage Grip', ['20% increased Cast Speed', '+37% to Lightning Resistance'])),
    ];
    const order = (objective: C.Objective) => C.simulateShoppingList(s, offers, undefined, rules, [], { ref: 'divine', mode: { objective, profile, gd } }).slots[0]!.options;
    expect(order('needs')[0]!.candidateId).toBe('RES');
    const dmg = order('damage');
    expect(dmg[0]).toMatchObject({ candidateId: 'DMG', best: true });
    expect(dmg[0]!.damage!.points).toBeGreaterThan(100);
    // Cast Speed bringt dem Attack-Build nichts: keine Punkte, als wirkungslos ausgewiesen
    const cast = dmg.find((o) => o.candidateId === 'CAST')!;
    expect(cast.damage!.points).toBe(0);
    expect(cast.damage!.ignored.map((x) => x.key)).toEqual(['castSpeedInc']);
    const mf = order('rarity');
    expect(mf[0]).toMatchObject({ candidateId: 'MF', best: true, rarity: 20 });
    expect(mf.filter((o) => o.best)).toHaveLength(1);

    // Ein Angebot, das eine Resistenz unter das Cap zieht, steht hinter denen, die nichts kosten – bis der Rest der Liste den Verlust auffängt
    const capped = withMain('Cyclone');
    capped.items = capped.items.map((i) => (i.slot === 'gloves' ? { ...item('Gloves', 'Grim Gloves', 'Old Grip', ['+31% to Lightning Resistance', '+7% to Cold Resistance']), slot: 'gloves' as C.SlotId } : i));
    capped.stats.lightningRes = { value: 75, provenance: 'exact' };
    capped.stats.coldRes = { value: 75, provenance: 'exact' };
    const list = [
      cand('GLASS', 'gloves', item('Gloves', 'Grim Gloves', 'Glass Grip', ['16% increased Attack Speed', '30% increased Critical Hit Chance'])),
      cand('SAFE', 'gloves', item('Gloves', 'Grim Gloves', 'Safe Grip', ['6% increased Attack Speed', '+31% to Lightning Resistance', '+7% to Cold Resistance'])),
      cand('BELT', 'belt', item('Belts', 'Double Belt', 'Storm Cord', ['+40% to Lightning Resistance', '+10% to Cold Resistance'])),
    ];
    const mode: C.RankMode = { objective: 'damage', profile: profileOf(capped), gd };
    const alone = C.simulateShoppingList(capped, list, undefined, rules, [], { ref: 'divine', mode }).slots.find((x) => x.slot === 'gloves')!.options;
    expect(alone.map((o) => o.candidateId)).toEqual(['SAFE', 'GLASS']);
    expect(alone[1]!.resLoss).toBe(38);
    expect(alone[1]!.damage!.points).toBeGreaterThan(alone[0]!.damage!.points);
    const withBelt = C.simulateShoppingList(capped, list, undefined, rules, ['BELT'], { ref: 'divine', mode });
    const gloves = withBelt.slots.find((x) => x.slot === 'gloves')!.options;
    expect(gloves.map((o) => o.candidateId)).toEqual(['GLASS', 'SAFE']);
    expect(gloves[0]).toMatchObject({ resLoss: 0, best: true, rank: 1, soloRank: 2 });
    // Der Vorschlag nach Schaden nimmt nichts, was Resistenz kostet; die Punkte der Liste sind die Summe ihrer Items
    const greedy = C.greedyShoppingList(capped, list, undefined, rules, mode);
    expect(greedy).toEqual(['SAFE']);
    const both = C.simulateShoppingList(capped, list, undefined, rules, ['BELT', 'GLASS'], { ref: 'divine', mode });
    expect(both).toMatchObject({ objective: 'damage', rarity: 0, resGap: withBelt.resGap });
    expect(both.damagePoints).toBe(gloves[0]!.damage!.points);
    expect(both.weaponDamage).toEqual([]);
    expect(gloves.map((o) => o.helps)).toEqual([true, true]);
    // Steht eine Waffe auf der Liste, trägt die Liste deren eigenen Schaden vorher und nachher – er steckt nicht in den Punkten
    const head = 'Physical Damage: 60-110 (augmented)\nAttacks per Second: 1.50 (augmented)\n--------\n';
    const sword = cand('SWORD', 'weapon1', item('Two Hand Swords', 'Corroded Longsword', 'Keen Edge', [], head), 4);
    const armed = C.simulateShoppingList(capped, [...list, sword], undefined, rules, ['SWORD'], { ref: 'divine', mode });
    expect(armed.weaponDamage).toHaveLength(1);
    expect(armed.weaponDamage[0]!.after).toMatchObject({ dps: 127.5, provenance: 'calculated' });
    // Nach Magic Find schlägt die App nichts vor, wenn kein Angebot Rarity bringt
    expect(C.greedyShoppingList(capped, list, undefined, rules, { objective: 'rarity', profile: mode.profile, gd })).toEqual([]);
    // Ohne ableitbares Profil gibt es keine Schadens-Punkte – und keinen Vorschlag nach Schaden
    const blind: C.RankMode = { objective: 'damage', profile: profileOf(withMain('Kein echter Skill')), gd };
    expect(C.simulateShoppingList(capped, list, undefined, rules, [], { ref: 'divine', mode: blind }).damagePoints).toBeNull();
    expect(C.greedyShoppingList(capped, list, undefined, rules, blind)).toEqual([]);
  });

  it('Gear-Optimizer: hält Schadenswerte des Builds in der Suche, tauscht keine nicht bewertbaren Uniques und sortiert nach geringstem Verlust', () => {
    const st = withMain('Cyclone');
    st.stats.lightningRes = { value: 51, provenance: 'exact' };
    const put = (slot: C.SlotId, it: C.Item) => { st.items = st.items.filter((i) => i.slot !== slot); st.items.push({ ...it, slot }); };
    put('gloves', item('Gloves', 'Grim Gloves', 'Swift Grip', ['+2 to Level of all Projectile Skills', 'Adds 1 to 67 Lightning damage to Attacks', '16% increased Attack Speed', '34% increased Critical Hit Chance', '20% increased Cast Speed']));
    const belt = item('Belts', 'Utility Belt', 'Odd Cord', ['Legacy of Silver']);
    put('belt', { ...belt, rarity: 'unique' });
    const profile = profileOf(st);
    expect(profile.kind).toBe('attack');

    const r = C.optimize({ state: st, rules, gd, profile });
    // Ein Unique mit nicht bewertbarer Wirkung wird nicht zum Tausch vorgeschlagen – mit Begründung
    expect(r.recommendations.some((x) => x.slot === 'belt')).toBe(false);
    expect(r.skipped.find((x) => x.slot === 'belt')!.reason).toMatch(/Unique.*nicht bewerten/);

    const g = r.recommendations.find((x) => x.slot === 'gloves')!;
    // Die nötigen Werte belegen alle drei Suffixe: Der Prefix-Schadenswert bleibt Pflicht, für die beiden Suffix-Werte ist kein Platz
    expect(g.profile.filter((x) => x.affix === 'suffix')).toHaveLength(3);
    const counts = g.tradeFilter.groups.filter((x) => x.type === 'count');
    expect(counts).toHaveLength(1);
    expect(counts[0]!.min).toBe(1);
    // „Adds # to #“ wird über den Mittelwert verglichen (34 → mindestens 80 % = 28); Cast Speed und Projectile-Level wirken für Cyclone nicht
    expect(counts[0]!.filters.map((f) => [f.text, f.min])).toEqual([['Adds # to # Lightning damage to Attacks', 28]]);
    // Skill-Level bleiben voll, alles andere mindestens 80 % (aufgerundet)
    expect(C.keepMinimum('# to Level of all Projectile Skills', [2])).toBe(2);
    expect(C.keepMinimum('# to Level of all Melee Skills', [5])).toBe(5);
    expect(C.keepMinimum('#% increased Attack Speed', [16])).toBe(13);
    expect(C.keepMinimum('#% increased Attack Speed', [5])).toBe(4);
    expect(g.keeps.join(' ')).toMatch(/\(Prefixe\) – Pflicht.*Adds 1 to 67 Lightning damage to Attacks/);
    expect(g.downsides.join(' ')).toMatch(/Kein Suffix mehr frei neben den nötigen Werten: „16% increased Attack Speed“, „34% increased Critical Hit Chance“/);
    // Ein Verlust steht einmal da, nicht zusätzlich als eigene Zeile mit Zahl
    expect(g.downsides.filter((d) => /Attack Speed/.test(d))).toHaveLength(1);
    // Was die Suche festhält, steht nicht als Verlust da – was sie nicht festhalten kann, schon
    expect(g.sideEffects.some((d) => d.key === 'flatLightningAttack')).toBe(false);
    expect(g.downsides.join(' ')).toMatch(/Level of all Projectile Skills: -2/);
    const q = C.toTradeQuery(g.tradeFilter) as { query: { stats: { type: string; value?: { min?: number }; filters: unknown[] }[] } };
    expect(q.query.stats.find((x) => x.type === 'count')).toMatchObject({ value: { min: 1 } });

    // „Lockerer suchen“ wirkt auch auf die Schadenswerte: verlangte die Gruppe nur einen Wert, entfällt sie
    expect(C.relaxFilter(g.tradeFilter).groups.some((x) => x.type === 'count' && /Schadenswerte/.test(x.label ?? ''))).toBe(false);
    const two = C.relaxFilter({ ...C.emptyFilter('Standard'), groups: [{ type: 'and', filters: [] }, { type: 'count', min: 3, label: 'Schadenswerte für deinen Build (Prefixe) – alle 3', filters: counts[0]!.filters.concat(counts[0]!.filters, counts[0]!.filters) }] });
    expect(two.groups.find((x) => x.type === 'count')).toMatchObject({ min: 2, label: 'Schadenswerte für deinen Build (Prefixe) – mindestens 2 von 3' });
    // Mehrfaches Lockern: ein Label, ein Hinweis
    const again = C.relaxFilter(two);
    expect(again.groups.find((x) => x.type === 'count')).toMatchObject({ min: 1, label: 'Schadenswerte für deinen Build (Prefixe) – mindestens 1 von 3' });
    expect(again.notes.filter((n) => /COUNT-Gruppen darf ein Wert mehr fehlen/.test(n))).toHaveLength(1);
    const plainLabel = C.relaxFilter({ ...C.emptyFilter('Standard'), groups: [{ type: 'count', min: 3, label: 'mindestens 3 von 4', filters: Array(4).fill(counts[0]!.filters[0]!) }] });
    expect(plainLabel.groups[0]!.label).toBe('mindestens 2 von 4');
    expect(C.keepMinimum('#% increased Attack Speed', [0.42])).toBe(0.42);

    // Zeilen eines Uniques, die es auf seltenen Items dieser Art nicht gibt, werden nicht zur Pflicht
    const uni = withMain('Cyclone');
    uni.stats.lightningRes = { value: 51, provenance: 'exact' };
    uni.items = uni.items.filter((i) => i.slot !== 'ring2');
    uni.items.push({ ...item('Rings', 'Ruby Ring', 'Odd Loop', ['20% increased Critical Hit Chance', '12% increased Attack Speed', '+30 to maximum Life']), rarity: 'unique', slot: 'ring2' });
    const ur = C.optimize({ state: uni, rules, gd, profile: profileOf(uni) }).recommendations.find((x) => x.slot === 'ring2');
    if (ur) {
      expect(ur.tradeFilter.groups.some((x) => x.type === 'count')).toBe(false);
      expect(ur.keeps.join(' ')).not.toMatch(/Pflicht/);
      expect(ur.downsides.join(' ')).toMatch(/laut Spieldaten nicht als Prefix oder Suffix vorhanden/);
      expect(ur.loss).toBeGreaterThanOrEqual(20);
    }
    expect(gd.affixOnItem('#% increased Attack Speed', gd.itemTags('Ruby Ring', 'ring'))).toBeUndefined();
    expect(gd.affixOnItem('#% increased Attack Speed', gd.itemTags('Grim Gloves', 'gloves'))).toBe('suffix');

    // „Kritisch“ nur, wenn der Tausch eine heute bestehende Blocker-Lücke verkleinert – nicht, wenn er sie bloß nicht vergrößert
    const lowInt = demo();
    const helm = lowInt.items.find((i) => i.slot === 'helmet');
    const intNeed = () => C.computeNeeds(lowInt, undefined, rules).find((n) => n.key === 'int');
    if (helm && !intNeed()) {
      const had = lowInt.stats.int!.value ?? 0;
      for (let drop = 5; drop <= had && !intNeed(); drop += 5) lowInt.stats.int = { value: had - drop, provenance: 'exact' };
    }
    for (const rec of C.optimize({ state: lowInt, rules, gd }).recommendations) {
      if (rec.priority !== 'critical') continue;
      const before = new Map(C.computeNeeds(lowInt, undefined, rules).filter((n) => n.blocker).map((n) => [n.key, n.gap]));
      expect(rec.expected.some((d) => before.has(d.key)) || rec.kind === 'empty-slot').toBe(true);
    }

    // Ohne Profil bleibt alles wie bisher: keine Schadenswerte in der Suche
    const plain = C.optimize({ state: st, rules, gd }).recommendations.find((x) => x.slot === 'gloves')!;
    expect(plain.tradeFilter.groups.some((x) => x.type === 'count')).toBe(false);
    expect(plain.keeps.join(' ')).not.toMatch(/Schadenswerte/);

    // Bei gleicher Priorität steht vorn, wobei am wenigsten verloren geht
    for (const pr of ['critical', 'high', 'medium', 'low'] as const) {
      const losses = r.recommendations.filter((x) => x.priority === pr).map((x) => x.loss);
      expect(losses).toEqual([...losses].sort((a, b) => a - b));
    }
  });

  it('misst Werte am passenden Maßstab und benennt, was sie nicht einordnet', () => {
    const arc = profileOf(demo(), target());
    const cyc = profileOf(withMain('Cyclone'));
    const pts = (p: C.BuildProfile, it: C.Item) => C.damageFit(p, it, gd);
    // Allgemeiner Elementarschaden rollt auf Ausrüstung nicht – sein Maßstab ist dort der Wert einer einzelnen Schadensart, nicht der kleine Jewel-Wert
    const ele = pts(arc, item('Gloves', 'Sombre Gloves', 'A', ['12% increased Elemental Damage'])).parts[0]!;
    const light = pts(arc, item('Rings', 'Gold Ring', 'B', ['12% increased Lightning Damage'])).parts[0]!;
    expect(ele.points).toBe(light.points);
    expect(ele.points).toBeLessThan(50);
    // Krit-Zeilen einer Waffe wirken nur für Attacks mit dieser Waffe: keine Punkte, beim Attack-Build als „nicht bewertet“ genannt
    const mace = item('One Hand Maces', 'Wooden Club', 'C', ['+25% to Critical Damage Bonus', '30% increased Critical Hit Chance']);
    expect(pts(arc, mace)).toMatchObject({ points: 0, parts: [], unrated: [] });
    expect(pts(cyc, mace)).toMatchObject({ points: 0, parts: [] });
    expect(pts(cyc, mace).unrated).toHaveLength(2);
    // „Attack and Cast Speed“: der wirkende Teil zählt, der andere ist kein eigener Punkt „wirkt nicht“
    const both = pts(cyc, item('Rings', 'Gold Ring', 'D', ['12% increased Attack and Cast Speed']));
    expect(both.parts.map((x) => x.key)).toEqual(['attackSpeedInc']);
    expect(both.ignored).toEqual([]);
    // Verteidigung und fremde Minion-Zeilen sind kein „nicht bewertet“; bedingter Schaden ist es
    const body = item('Body Armours', 'Vile Robe', 'E', ['Hits against you have 45% reduced Critical Damage Bonus', 'Prevent +12% of Damage from Deflected Hits', 'Minions have 20% increased Critical Hit Chance']);
    expect(pts(arc, body).unrated).toEqual([]);
    const cond = item('Rings', 'Gold Ring', 'F', ['Attacks have added Physical damage equal to 3% of maximum Life', '20% increased Magnitude of Poison you inflict', '20% increased Damage while Leeching', '+30 to maximum Life']);
    expect(pts(cyc, cond).unrated).toHaveLength(3);
    // Unvollständiger Item-Text (Modifikator nennt Fire Damage, die Eigenschaftszeile fehlt) ist keine reine Rechnung mehr
    const weapon = (lines: string[]) => C.parseItemText(`Item Class: One Hand Maces\nRarity: Rare\nG\nWooden Club\n--------\nOne Hand Mace\n${lines.join('\n')}\n--------\nItem Level: 80\n--------\nAdds 10 to 20 Fire Damage`, gd);
    expect(C.weaponDps(weapon(['Physical Damage: 100-200', 'Attacks per Second: 1.30']), gd)).toMatchObject({ dps: 214.5, provenance: 'estimated' });
    expect(C.weaponDps(weapon(['Physical Damage: 100-200', 'Fire Damage: 10-20', 'Attacks per Second: 1.30']), gd)).toMatchObject({ dps: 214.5, provenance: 'calculated' });
  });
});
