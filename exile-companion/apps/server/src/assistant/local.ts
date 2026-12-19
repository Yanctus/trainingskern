// Lokaler Assistent ohne Sprachmodell: erkennt die Absicht einer Frage an Schlüsselwörtern, ruft dieselben
// Werkzeuge auf wie der Claude-Assistent und formuliert die Antwort ausschließlich aus deren Ergebnissen.
import * as C from '@exile/core';
import { runTool, type Card } from './tools.ts';
import type { AssistantReply } from './claude.ts';

type Any = Record<string, any>;
const has = (t: string, ...words: string[]) => words.some((w) => t.includes(w));
const bullet = (lines: string[]) => lines.filter(Boolean).map((l) => `• ${l}`).join('\n');
const FARM_WORDS: [string, string[]][] = [
  ['breach', ['breach']], ['abyss', ['abyss']], ['delirium', ['delirium']], ['ritual', ['ritual']], ['expedition', ['expedition']],
  ['boss', ['boss']], ['waystone', ['waystone farm', 'waystones farm', 'waystone-farm']], ['divine', ['divine farm', 'divine orb', 'divines farm']],
  ['currency', ['currency', 'währung']], ['xp', ['xp', 'erfahrung', 'exp ']],
];

const PRIO: Record<string, string> = { critical: 'kritisch', high: 'hoch', medium: 'mittel', low: 'niedrig' };

class Run {
  cards: Card[] = [];
  calls: string[] = [];
  constructor(private characterId: string) {}
  tool(name: string, input: Any = {}): Any {
    const out = runTool(this.characterId, name, input);
    this.calls.push(name);
    if (out.card) this.cards.push(out.card);
    return out.result as Any;
  }
}

function overviewText(o: Any): string[] {
  const lines: string[] = [];
  const res = (o.resistances as Any[]).filter((r) => r.missing_to_cap > 0);
  if (res.length) lines.push(`Resistenzen unter dem Cap: ${res.map((r) => `${r.name} ${r.total} % (es fehlen ${r.missing_to_cap})`).join(', ')}.`);
  else lines.push('Alle Resistenzen, die bekannt sind, liegen am Cap.');
  const attr = (o.attributes as Any[]).filter((a) => a.missing > 0);
  if (attr.length) lines.push(`Attribute: ${attr.map((a) => `${a.name} fehlen ${a.missing} (höchste Anforderung: ${a.highest_requirement_from ?? 'unbekannt'})`).join(', ')}.`);
  const sp = o.spirit as Any;
  if (sp?.missing > 0) lines.push(`Spirit: ${sp.reserved} reserviert bzw. benötigt bei ${sp.available ?? 'unbekannt'} verfügbar – es fehlen ${sp.missing}.`);
  return lines;
}

function recLines(recs: Any[]): string {
  return recs.map((r, i) => `${i + 1}. ${r.slot} – ${r.title} (Priorität ${PRIO[r.priority as string] ?? r.priority})\n   ${r.reasons.slice(0, 2).join(' ')}${r.expected_minimum.length ? `\n   Erwartete Mindestverbesserung: ${r.expected_minimum.slice(0, 4).join(', ')}` : ''}`).join('\n');
}

export function askLocal(characterId: string, text: string): AssistantReply {
  const run = new Run(characterId);
  const t = ` ${text.toLowerCase()} `;
  const parts: string[] = [];
  const done = (): AssistantReply => ({ text: parts.filter(Boolean).join('\n\n'), cards: run.cards, mode: 'local', toolCalls: run.calls });

  // 1) Eingefügtes Item → Simulation
  if (C.looksLikeItemText(text)) {
    const e = run.tool('evaluate_item', { item_text: text });
    if (e.error) parts.push(`Das Item konnte ich nicht auswerten: ${e.error}`);
    else {
      parts.push(`${e.slot}: ${e.verdict}. ${e.headline}`);
      if (e.stat_changes.length) parts.push(`Änderungen gegenüber dem ausgerüsteten Item:\n${bullet(e.stat_changes.slice(0, 10))}`);
      const bad = (e.requirements_after_swap as string[]).filter((r) => r.startsWith('NICHT'));
      if (bad.length) parts.push(`Nach dem Tausch nicht mehr erfüllt:\n${bullet(bad)}`);
      parts.push(`${e.damage} An der gespeicherten Ausrüstung habe ich nichts geändert – übernehmen kannst du das Item auf der Seite Item-Vergleich.`);
    }
    return done();
  }

  // 2) Vergleich der beiden Ringe / zweier ausgerüsteter Items
  if (has(t, 'ring') && has(t, 'vergleich', 'besser', 'welcher', 'beiden')) {
    const eq = run.tool('get_equipment');
    const rings = (eq.items as Any[]).filter((i) => i.slot?.startsWith('Ring'));
    if (rings.length < 2) parts.push('Es sind nicht zwei Ringe ausgerüstet – ein Vergleich ist erst möglich, wenn beide Slots belegt sind.');
    else {
      parts.push('Beitrag der beiden Ringe (berechnet als Verlust, wenn der Ring fehlen würde):');
      for (const r of rings) parts.push(`${r.slot} – ${r.name || r.base}\n${bullet([`Modifikatoren: ${r.mods.join(' · ')}`, `Fehlt ohne ihn: ${r.contribution_if_removed.join(', ') || 'keine berechenbaren Werte'}`])}`);
      const rec = run.tool('get_recommendations', { limit: 8 }).recommendations as Any[];
      const ringRec = rec.find((x) => x.slot.startsWith('Ring'));
      parts.push(ringRec ? `Der Optimizer würde zuerst „${ringRec.slot}“ ersetzen: ${ringRec.reasons[0]}` : 'Der Optimizer sieht bei keinem der beiden Ringe ein lohnendes Upgrade.');
    }
    return done();
  }

  // 3) Spirit
  if (has(t, 'spirit')) {
    const o = run.tool('get_overview');
    const s = run.tool('get_skill_analysis');
    const sp = o.spirit as Any;
    parts.push(sp.missing > 0
      ? `Dir fehlen ${sp.missing} Spirit: deine Skills benötigen ${sp.reserved}, verfügbar sind ${sp.available ?? 'unbekannt'}.`
      : `Dein Spirit reicht: ${sp.reserved} benötigt, ${sp.available ?? 'unbekannt'} verfügbar.`);
    const users = (s.skills as Any[]).filter((k) => k.spirit > 0).map((k) => `${k.name}: ${k.spirit} Spirit${k.enabled ? '' : ' (derzeit deaktiviert)'}`);
    if (users.length) parts.push(`Spirit-Verbraucher:\n${bullet(users)}`);
    const todo = (s.issues as Any[]).filter((i) => i.kind === 'spirit').map((i) => i.todo);
    if (todo.length) parts.push(`Was du tun kannst:\n${bullet(todo)}`);
    if (sp.missing > 0) {
      const rec = (run.tool('get_recommendations', { limit: 8 }).recommendations as Any[]).filter((r) => r.search_profile.some((p: string) => /spirit/i.test(p)));
      if (rec.length) parts.push(`Passende Upgrades aus dem Optimizer:\n${recLines(rec.slice(0, 2))}`);
      // Die Karte zeigt nur, was die Antwort nennt – nicht alle offenen Empfehlungen.
      const card = run.cards.find((c) => c.type === 'recommendations');
      if (card) {
        card.data = (card.data as Any[]).filter((r) => (r.profile as Any[]).some((p) => /spirit/i.test(String(p.text)))).slice(0, 2);
        if (!(card.data as Any[]).length) run.cards = run.cards.filter((c) => c !== card);
      }
    }
    return done();
  }

  // 3b) Passive Tree („Was skille ich als Nächstes?“) – vor den Skills, weil „skillen“ sonst dort landet
  if (has(t, 'passiv', 'talent', 'skillbaum', 'tree', 'skille', 'baum')) {
    const p = run.tool('get_passive_plan');
    if (!p.available) parts.push(String(p.reason));
    else if (!p.current_stage) parts.push('Alle Punkte deines Ziel-Builds sind vergeben.');
    else {
      parts.push(`Etappe „${p.current_stage}“: noch ${p.open_points_in_stage} ${p.open_points_in_stage === 1 ? 'Punkt' : 'Punkte'} offen. Als Nächstes:`);
      parts.push(bullet((p.next_goals as Any[]).map((g) => g.goal ? `${g.goal} (${g.kind}) – ${g.points} ${g.points === 1 ? 'Punkt' : 'Punkte'}${g.points > 1 ? `: ${(g.path as string[]).join(' → ')}` : ''}` : `${g.points} ${g.points === 1 ? 'einzelner Punkt' : 'einzelne Punkte'}: ${(g.path as string[]).join(', ')}`)));
      parts.push('Die Reihenfolge ist aus den Verbindungen im Baum berechnet, nicht aus dem Guide abgelesen.');
      if ((p.notes as string[]).length) parts.push(bullet(p.notes as string[]));
    }
    return done();
  }

  // 4) Support Gems / Skills
  if (has(t, 'support', 'gem', 'skill')) {
    const s = run.tool('get_skill_analysis');
    const issues = s.issues as Any[];
    if (!issues.length) parts.push('Bei Skills und Support Gems finde ich aktuell keine offenen Punkte.');
    else {
      const missing = issues.filter((i) => i.kind === 'missing-support' || i.kind === 'missing-skill');
      if (has(t, 'fehl') && missing.length) parts.push(`Gegenüber dem Ziel-Build fehlen:\n${bullet(missing.map((i) => i.problem))}`);
      else parts.push(`Offene Punkte bei Skills und Support Gems:\n${bullet(issues.slice(0, 8).map((i) => i.problem))}`);
      parts.push(`To-do:\n${bullet([...new Set(issues.slice(0, 6).map((i) => i.todo as string))])}`);
    }
    return done();
  }

  // 5) Konkreter Waystone-Tier („Kann ich T15 laufen?“)
  const tierMatch = t.match(/\bt(?:ier)?\s?(\d{1,2})\b/);
  if (tierMatch && has(t, 'kann', 'schaff', 'laufen', 'bereit', 'spielen', 'map')) {
    const tier = Number(tierMatch[1]);
    const p = run.tool('get_leveling_plan');
    const o = run.tool('get_overview');
    const endgame = (o.progress as Any[]).find((x) => x.category.startsWith('Endgame'));
    const open = endgame?.open ?? [];
    parts.push(tier <= p.recommended_tier
      ? `Tier ${tier} liegt innerhalb meiner Empfehlung (Tier ${p.recommended_tier}).`
      : `Tier ${tier} liegt über meiner Empfehlung (Tier ${p.recommended_tier}).`);
    parts.push(bullet(p.reasons));
    if (open.length) parts.push(`Offene Kriterien der Endgame-Bereitschaft:\n${bullet(open)}`);
    const warn = (p.warnings as Any[]).slice(0, 4).map((w) => `${w.mod}: ${w.why}`);
    if (warn.length) parts.push(`Diese Waystone-Modifikatoren sind für deinen Build riskant:\n${bullet(warn)}`);
    parts.push('Ob dein Schaden reicht, kann die App nicht berechnen – das fließt nur über deine Selbsteinschätzung auf der Seite Leveling ein.');
    return done();
  }

  // 6) Farming
  if (has(t, 'farm')) {
    const type = FARM_WORDS.find(([, words]) => has(t, ...words))?.[0] ?? 'xp';
    const s = run.tool('get_farming_strategy', { type });
    if (s.error) parts.push(s.error);
    else {
      parts.push(`${s.name}: ${s.goal}`);
      parts.push(bullet([`Empfohlen ab Level ${s.recommended_level}${s.level_ok ? '' : ' – noch nicht erreicht'}`, `Schwierigkeit: ${s.difficulty}`, `Waystones: ${s.waystones}`, ...(s.tablets as Any[]).map((x) => `Tablet ${x.slot}: ${x.tablet}${x.wanted_mods.length ? ` (${x.wanted_mods.slice(0, 2).join(', ')})` : ''}`)]));
      if (s.risks?.length) parts.push(`Risiken:\n${bullet(s.risks.slice(0, 4))}`);
      parts.push('Die Trade-Filter für Waystones und Tablets findest du in der Karte unten bzw. auf der Seite Farming. Erträge kann die App nicht beziffern.');
    }
    return done();
  }

  // 7) Suchwunsch → Trade-Filter
  if (has(t, 'such', 'finde', 'brauche', 'kaufen', 'trade')) {
    const r = run.tool('build_trade_search', { request: text });
    parts.push(`Ich habe einen Filter vorbereitet. Verstanden: ${(r.understood as string[]).join(', ') || 'nichts Konkretes'}.`);
    if (r.not_understood?.length) parts.push(`Nicht zugeordnet: ${r.not_understood.join(', ')}.`);
    if (r.explanation?.length) parts.push(bullet(r.explanation.slice(0, 6)));
    parts.push('Angebote ruft die App nicht ab – du öffnest die Suche selbst auf der offiziellen Handelsseite (Karte unten).');
    return done();
  }

  // 8) Budget / „für maximal X Divine“
  const budgetMatch = t.match(/(\d+(?:[.,]\d+)?)\s*(divine|div|exalted|ex|chaos)\b/);
  if (budgetMatch || has(t, 'budget', 'lohnt')) {
    const b = run.tool('plan_budget', budgetMatch ? { max_amount: Number(budgetMatch[1]!.replace(',', '.')) } : {});
    const inc = (b.plan as Any[]).filter((e) => e.included);
    parts.push(inc.length
      ? `Mit ${budgetMatch ? `${budgetMatch[1]} ${b.reference_currency}` : `deinem Budget von ${b.budget_total} ${b.reference_currency}`} würde ich so planen:\n${bullet(inc.map((e) => `${e.upgrade} – bis ${e.amount} ${b.reference_currency} (${e.basis})`))}`
      : 'Mit diesem Betrag lässt sich kein Upgrade einplanen.');
    if (b.exceeds_holdings) parts.push(`Hinterlegt sind umgerechnet nur ${b.budget_total} ${b.reference_currency}${b.not_converted?.length ? ` (nicht umrechenbar ohne Kurs: ${b.not_converted.join(', ')})` : ''} – der Plan rechnet mit dem genannten Betrag.`);
    parts.push('Marktpreise für seltene Items kennt die App nicht: Die Beträge sind Obergrenzen für deine Suche, keine Preise.');
    return done();
  }

  // 9) Leveling / XP
  if (has(t, 'level', 'xp', 'erfahrung', 'waystone', 'tablet', 'atlas')) {
    const p = run.tool('get_leveling_plan');
    parts.push(`Für Level ${p.level} → ${p.target_level} empfehle ich Waystones Tier ${p.recommended_tier} (${p.waystone.modifiers} Modifikatoren, ${p.waystone.tablet_slots} Tablet-Slot${p.waystone.tablet_slots === 1 ? '' : 's'}).`);
    parts.push(bullet(p.reasons));
    if (p.tablets.length) parts.push(`Tablets:\n${bullet((p.tablets as Any[]).map((x) => `Slot ${x.slot}: ${x.tablet} – ${x.why}`))}`);
    const warn = (p.warnings as Any[]).slice(0, 3).map((w) => `${w.mod}: ${w.why}`);
    if (warn.length) parts.push(`Meiden:\n${bullet(warn)}`);
    return done();
  }

  // 10) Defensive / Resistenzen / Attribute
  if (has(t, 'defensiv', 'resist', 'überleb', 'sterbe', 'problem', 'attribut', 'life', 'leben', 'energy shield')) {
    const o = run.tool('get_overview');
    const needs = (o.open_needs as Any[]);
    parts.push(needs.length ? `Dein größtes offenes Problem: ${needs[0].what} (${needs[0].gap}) – ${needs[0].why}` : 'Die App findet aktuell keinen offenen Bedarf bei Resistenzen, Attributen oder Spirit.');
    parts.push(bullet(overviewText(o)));
    const rec = run.tool('get_recommendations', { limit: 2 }).recommendations as Any[];
    if (rec.length) parts.push(`Die passenden nächsten Schritte:\n${recLines(rec)}`);
    return done();
  }

  // 11) Nächste Verbesserung (Standard für alles rund um Upgrades)
  if (has(t, 'verbesser', 'upgrade', 'nächste', 'als nächstes', 'empfehl', 'optimi')) {
    const r = run.tool('get_recommendations', { limit: 3 });
    const recs = r.recommendations as Any[];
    parts.push(recs.length ? `Das würde ich als Nächstes angehen:\n${recLines(recs)}` : 'Der Optimizer findet aktuell kein Upgrade, das die Mindestschwelle erreicht.');
    parts.push('Schadenswerte berechnet die App nicht; die Reihenfolge ergibt sich aus fehlendem Spirit, Attributen, Resistenzen und den Vorgaben deines Ziel-Builds.');
    return done();
  }

  // 12) Keine Absicht erkannt
  const o = run.tool('get_overview');
  parts.push('Ich arbeite gerade ohne Sprachmodell und verstehe nur feste Fragetypen. Zu deinem Charakter kann ich sagen:');
  parts.push(bullet(overviewText(o)));
  parts.push('Frag mich zum Beispiel nach dem nächsten Upgrade, fehlendem Spirit, fehlenden Support Gems, einem Waystone-Tier („Kann ich T15 laufen?“), einem Farming-Setup oder gib einen Suchwunsch ein. Mit einem Claude-API-Schlüssel (Einstellungen) beantworte ich auch frei formulierte Fragen.');
  return done();
}
