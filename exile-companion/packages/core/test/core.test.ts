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
