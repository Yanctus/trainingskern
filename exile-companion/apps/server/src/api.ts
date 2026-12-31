// REST-API. Jede Route prüft die Eingabe (zod), ruft die Fachlogik auf und liefert JSON.
// Die API bindet nur an 127.0.0.1 und kennt genau einen lokalen Benutzer.
import express, { type Request, type Response, type NextFunction, type Router } from 'express';
import { z } from 'zod';
import * as C from '@exile/core';
import * as R from './repo.ts';
import * as S from './services.ts';
import { HttpError } from './services.ts';
import { setSecret, deleteSecret, secretInfo } from './crypto.ts';
import * as poe from './sources/poeApi.ts';
import { refreshRates } from './sources/ninja.ts';
import { fetchBuildCode } from './sources/buildSites.ts';
import * as pob from './sources/pobBridge.ts';
import { APP_VERSION } from './sources/http.ts';
import { AI_SECRET, aiStatus, describeAiError, extractGuide, extractScreenshot } from './assistant/claude.ts';
import { chat } from './assistant/chat.ts';

// Deutsche Texte für die häufigsten Prüf-Fehler
z.setErrorMap((issue, ctx) => {
  switch (issue.code) {
    case 'invalid_type': return { message: issue.received === 'undefined' ? 'fehlt' : 'hat den falschen Typ' };
    case 'too_small': return { message: issue.type === 'string' ? (issue.minimum === 1 ? 'darf nicht leer sein' : `braucht mindestens ${issue.minimum} Zeichen`) : `muss mindestens ${issue.minimum} sein` };
    case 'too_big': return { message: issue.type === 'string' ? `darf höchstens ${issue.maximum} Zeichen haben` : `darf höchstens ${issue.maximum} sein` };
    case 'invalid_enum_value': return { message: `muss einer dieser Werte sein: ${issue.options.join(', ')}` };
    default: return { message: ctx.defaultError };
  }
});

type Handler = (req: Request, res: Response) => unknown | Promise<unknown>;
const h = (fn: Handler) => async (req: Request, res: Response, next: NextFunction) => {
  try {
    const out = await fn(req, res);
    if (!res.headersSent) res.json(out ?? { ok: true });
  } catch (e) { next(e); }
};
const body = <T extends z.ZodTypeAny>(schema: T, req: Request): z.infer<T> => {
  const r = schema.safeParse(req.body ?? {});
  if (!r.success) throw new HttpError(400, `Ungültige Eingabe: ${r.error.issues.map((i) => `${i.path.join('.') || 'Daten'} – ${i.message}`).join('; ')}`);
  return r.data;
};
const id = (req: Request, name = 'id') => String(req.params[name]);
const need = <T>(v: T | undefined | null, what: string): T => { if (v == null) throw new HttpError(404, `${what} nicht gefunden.`); return v; };
const charId = (req: Request) => { const cid = id(req); need(R.getCharacterMeta(cid), 'Charakter'); return cid; };

const zPrice = z.object({ amount: z.number().positive().max(1e9), currency: z.string().min(1).max(24) });
const zSlot = z.string().regex(/^[a-zA-Z]+\d{0,2}$/).max(16);
const zAssessment = z.object({ clearSpeed: z.enum(['slow', 'medium', 'fast']), survivability: z.enum(['low', 'medium', 'high']), irradiatedUnlocked: z.boolean(), overseerUnlocked: z.boolean() }).partial();
const zNum = z.number().finite();
const zDraft = z.object({
  name: z.string().max(120).optional(), baseType: z.string().max(120).optional(), category: z.string().max(24).optional(), rarity: z.enum(['normal', 'magic', 'rare', 'unique']).optional(),
  itemLevel: zNum.int().min(1).max(100).nullish(), quality: zNum.min(0).max(40).nullish(), corrupted: z.boolean().optional(), sockets: zNum.int().min(0).max(6).nullish(),
  runes: z.array(z.string().max(80)).max(6).optional(), requirements: z.record(zNum).optional(), props: z.record(z.any()).optional(),
  mods: z.array(z.object({ kind: z.enum(['implicit', 'explicit', 'rune', 'enchant']).optional(), text: z.string().max(240) })).max(40).optional(),
  purchasePrice: zPrice.nullish(), note: z.string().max(500).nullish(),
});
const zItemInput = z.object({ text: z.string().max(20_000).optional(), draft: zDraft.optional(), item: z.any().optional() });

/** Item aus Text, Formular-Entwurf oder bereits geparstem Objekt. */
function itemFrom(input: z.infer<typeof zItemInput>, slot: C.SlotId): C.Item {
  if (input.text?.trim()) return S.parseItem(input.text);
  if (input.draft) return S.itemFromDraft(input.draft as S.ItemDraft, slot);
  if (input.item && typeof input.item === 'object' && Array.isArray(input.item.mods) && typeof input.item.baseType === 'string') return C.finalizeItem({ ...input.item, id: input.item.id ?? C.newId() } as C.Item, S.gd);
  throw new HttpError(400, 'Kein Item übergeben (Text, Formular oder Item-Objekt).');
}

function bootstrap() {
  const gv = R.activeGameVersion();
  const characters = R.listCharacters();
  let active = R.getActiveCharacterId();
  if (active && !characters.some((c) => c.id === active)) { active = characters[0]?.id ?? null; R.setActiveCharacterId(active); }
  return {
    appVersion: APP_VERSION, settings: R.getSettings(), characters, activeCharacterId: active, gameVersion: gv, gameVersions: R.listGameVersions(),
    gamedata: S.raw.meta, ai: aiStatus(), aiKey: secretInfo(AI_SECRET), poe: poe.status(), dataSources: R.listDataSources(),
    classes: C.CLASSES, slots: C.EQUIP_SLOTS.map((s) => ({ id: s, label: C.slotLabel(s) })), statLabels: C.STAT_LABELS, ruleLabels: C.RULE_LABELS,
  };
}

export function createApi(port: number): Router {
  const r = express.Router();
  r.use(express.json({ limit: '12mb' }));

  // ---------------------------------------------------------------- Start, Demo
  r.get('/bootstrap', h(() => bootstrap()));
  r.post('/demo/load', h(() => ({ characterId: S.loadDemo() })));
  r.delete('/demo', h(() => { S.removeDemo(); return bootstrap(); }));

  // ---------------------------------------------------------------- Charaktere
  r.get('/characters', h(() => R.listCharacters()));
  r.post('/characters', h((req) => {
    const b = body(z.object({ name: z.string().trim().min(1).max(60), className: z.string().max(40).default(''), ascendancy: z.string().max(40).default(''), level: zNum.int().min(1).max(100).default(1), league: z.string().max(60).optional() }), req);
    const state = S.blankState(b.name, b.className, b.ascendancy, b.level);
    if (b.league) state.league = b.league;
    return { characterId: S.createCharacter(state, { origin: 'manual' }) };
  }));
  r.post('/characters/:id/activate', h((req) => { R.setActiveCharacterId(charId(req)); return { ok: true }; }));
  r.delete('/characters/:id', h((req) => { R.deleteCharacter(charId(req)); return bootstrap(); }));
  r.get('/characters/:id/analysis', h((req) => S.analysis(charId(req))));
  r.get('/characters/:id/export', h((req) => S.exportCharacter(charId(req))));
  r.patch('/characters/:id', h((req) => {
    const cid = charId(req);
    const zStat = z.object({ value: zNum.nullable(), provenance: z.enum(['exact', 'calculated', 'estimated', 'unknown']).optional() });
    const b = body(z.object({
      sheet: z.object({
        name: z.string().trim().min(1).max(60), className: z.string().max(40), ascendancy: z.string().max(40), level: zNum.int().min(1).max(100), league: z.string().max(60),
        stats: z.record(zStat), customStats: z.array(z.object({ key: z.string().max(40), label: z.string().trim().min(1).max(80), value: zNum, unit: z.string().max(12).optional(), category: z.enum(['offense', 'defense']), provenance: z.enum(['exact', 'calculated', 'estimated', 'unknown']).default('exact'), source: z.string().max(80).optional() })).max(40),
        multipliers: z.record(zNum.nullable()), tree: z.any(),
      }).partial().optional(),
      activeBuildId: z.string().nullable().optional(), targetLevel: zNum.int().min(1).max(100).nullable().optional(), assessment: zAssessment.optional(),
    }), req);
    let diff: C.StateDiff | null = null;
    if (b.sheet) {
      const cur = S.ctx(cid).state;
      const stats = b.sheet.stats ? Object.fromEntries(Object.entries(b.sheet.stats).map(([k, v]) => [k, { value: v.value, provenance: v.value === null ? 'unknown' : v.provenance ?? 'exact', source: 'manuell' }])) : undefined;
      diff = S.updateCharacterSheet(cid, { ...b.sheet, ...(stats ? { stats: stats as any } : {}), multipliers: b.sheet.multipliers ? { ...cur.multipliers, ...(b.sheet.multipliers as any) } : undefined } as any);
    }
    if (b.activeBuildId !== undefined || b.targetLevel !== undefined || b.assessment) {
      const meta = need(R.getCharacterMeta(cid), 'Charakter');
      R.patchCharacterMeta(cid, { ...(b.activeBuildId !== undefined ? { activeBuildId: b.activeBuildId } : {}), ...(b.targetLevel !== undefined ? { targetLevel: b.targetLevel } : {}), ...(b.assessment ? { assessment: { ...meta.assessment, ...b.assessment } } : {}) });
    }
    return { diff };
  }));

  // ---------------------------------------------------------------- Import
  r.post('/import', h(async (req) => {
    const b = body(z.object({ content: z.string().min(1).max(4_000_000), mode: z.enum(['new', 'update']), characterId: z.string().optional(), dryRun: z.boolean().default(false), slots: z.record(z.string()).optional() }), req);
    if (b.mode === 'update') need(b.characterId && R.getCharacterMeta(b.characterId), 'Charakter');
    // Build-Link (poe.ninja, pobb.in, Maxroll …): Code unter der Adresse holen, die auch Path of Building nutzt.
    const link = C.resolveBuildLink(b.content);
    if (link) {
      const got = await fetchBuildCode(link);
      if (!got.ok) return S.linkFailure(link, got.reason);
      return { ...S.importContent({ ...(b as any), content: got.code, origin: `link:${link.site}` }), via: { site: link.site, pageUrl: link.pageUrl, fetchedAt: got.fetchedAt, fromCache: got.fromCache } };
    }
    return S.importContent(b as any);
  }));
  r.post('/items/parse', h((req) => {
    const b = body(z.object({ text: z.string().min(1).max(200_000) }), req);
    return { items: C.splitItemTexts(b.text).map((t) => { try { return { item: S.parseItem(t) }; } catch (e: any) { return { error: e.message as string, text: t.slice(0, 200) }; } }) };
  }));

  // ---------------------------------------------------------------- Screenshots & Anhänge
  r.get('/characters/:id/attachments', h((req) => R.listAttachments(charId(req))));
  r.post('/characters/:id/attachments', h((req) => {
    const cid = charId(req);
    const b = body(z.object({ filename: z.string().min(1).max(200), mime: z.string().regex(/^image\/(png|jpeg|webp|gif)$/, 'nur PNG, JPEG, WebP oder GIF'), dataBase64: z.string().min(8).max(11_000_000), purpose: z.enum(['character', 'item', 'build', 'skills']).default('character'), buildId: z.string().nullish(), note: z.string().max(500).nullish() }), req);
    const data = Buffer.from(b.dataBase64, 'base64');
    if (data.length > 8 * 1024 * 1024) throw new HttpError(413, 'Das Bild ist größer als 8 MB.');
    return R.addAttachment({ characterId: cid, buildId: b.buildId ?? null, purpose: b.purpose, filename: b.filename, mime: b.mime, data, note: b.note ?? undefined });
  }));
  r.get('/attachments/:id/data', h((req, res) => {
    const a = need(R.getAttachmentData(id(req)), 'Anhang');
    res.setHeader('Content-Type', a.mime);
    res.setHeader('Cache-Control', 'private, max-age=3600');
    res.send(Buffer.from(a.data));
  }));
  r.delete('/attachments/:id', h((req) => { R.deleteAttachment(id(req)); }));
  r.post('/attachments/:id/extract', h(async (req) => {
    const meta = need(R.getAttachment(id(req)), 'Anhang');
    const a = need(R.getAttachmentData(id(req)), 'Anhang');
    const ai = aiStatus();
    if (!ai.configured || !ai.enabled) throw new HttpError(409, 'Für die automatische Auswertung von Screenshots ist ein Claude-API-Schlüssel nötig (Einstellungen → KI-Assistent). Ohne Schlüssel bleibt der Screenshot als Referenz gespeichert und du überträgst die Werte von Hand.');
    try {
      const { extraction, model } = await extractScreenshot(a.data, a.mime);
      let item: C.Item | null = null;
      let itemError: string | null = null;
      if (extraction.item_text) { try { item = S.parseItem(extraction.item_text); } catch (e: any) { itemError = e.message; } }
      const result = { ...extraction, item, itemError, model, extractedAt: new Date().toISOString(), provenance: 'estimated' as const, hint: 'Aus dem Bild gelesen – bitte vor dem Übernehmen prüfen.' };
      R.setAttachmentExtraction(meta.id, result);
      R.markDataSource('anthropic', { ok: true });
      return result;
    } catch (e) {
      if (e instanceof HttpError) throw e;
      const msg = describeAiError(e);
      R.markDataSource('anthropic', { ok: false, error: msg });
      throw new HttpError(502, msg);
    }
  }));

  // ---------------------------------------------------------------- Ausrüstung
  r.put('/characters/:id/equipment/:slot', h((req) => {
    const cid = charId(req);
    const slot = zSlot.parse(req.params.slot) as C.SlotId;
    return { diff: S.equip(cid, slot, itemFrom(body(zItemInput, req), slot)) };
  }));
  r.delete('/characters/:id/equipment/:slot', h((req) => ({ diff: S.equip(charId(req), zSlot.parse(req.params.slot) as C.SlotId, undefined) })));
  r.patch('/characters/:id/equipment/:slot/annotation', h((req) => {
    const b = body(z.object({ purchasePrice: zPrice.nullable().optional(), note: z.string().max(500).nullable().optional(), marketValue: zPrice.extend({ source: z.string().min(1).max(120), at: z.string().max(40) }).nullable().optional() }), req);
    S.annotateItem(charId(req), zSlot.parse(req.params.slot), b);
  }));
  r.post('/characters/:id/simulate', h((req) => {
    const b = body(zItemInput.extend({ slot: zSlot.optional(), price: zPrice.nullish() }), req);
    const cid = charId(req);
    const probe = itemFrom(b, (b.slot ?? 'helmet') as C.SlotId);
    const options = S.slotsFor(probe, S.ctx(cid).state);
    const slot = (b.slot ?? options[0]) as C.SlotId | undefined;
    if (!slot) throw new HttpError(400, 'Für dieses Item konnte kein Slot bestimmt werden. Bitte Slot auswählen.');
    return { ...S.evaluate(cid, slot, probe, b.price ?? null), slotOptions: options.map((s) => ({ id: s, label: C.slotLabel(s) })) };
  }));
  r.post('/characters/:id/equipment-sets', h((req) => ({ snapshotId: S.saveEquipmentSet(charId(req), body(z.object({ label: z.string().trim().max(80).default('') }), req).label) })));

  // ---------------------------------------------------------------- Historie
  r.get('/characters/:id/history', h((req) => {
    const cid = charId(req);
    return { snapshots: R.listSnapshots(cid), purchases: R.listPurchases(cid) };
  }));
  r.get('/snapshots/:id', h((req) => need(R.getSnapshotState(id(req)), 'Stand')));
  r.post('/snapshots/:id/restore', h((req) => S.restoreSnapshot(id(req), body(z.object({ mode: z.enum(['all', 'equipment']).default('all') }), req).mode)));
  r.delete('/snapshots/:id', h((req) => { R.deleteSnapshot(id(req)); }));

  // ---------------------------------------------------------------- Kandidaten & Käufe
  r.get('/characters/:id/candidates', h((req) => S.compareCandidates(charId(req), typeof req.query.slot === 'string' && req.query.slot ? req.query.slot : undefined)));
  r.post('/characters/:id/candidates', h((req) => {
    const cid = charId(req);
    const b = body(zItemInput.extend({ slot: zSlot.optional(), price: zPrice.nullish(), note: z.string().max(300).nullish() }), req);
    const added: R.CandidateRow[] = [];
    const texts = b.text?.trim() ? C.splitItemTexts(b.text) : [undefined];
    for (const t of texts) {
      const item = itemFrom(t ? { text: t } : b, (b.slot ?? 'helmet') as C.SlotId);
      const slot = b.slot ?? S.slotsFor(item, S.ctx(cid).state)[0];
      if (!slot) throw new HttpError(400, `Für „${item.name || item.baseType || 'das Item'}“ konnte kein Slot bestimmt werden. Bitte Slot auswählen.`);
      added.push(R.addCandidate(cid, slot, item, b.price ?? null, b.note ?? null));
    }
    return { added };
  }));
  r.patch('/candidates/:id', h((req) => {
    need(R.getCandidate(id(req)), 'Kandidat');
    R.updateCandidate(id(req), body(z.object({ slot: zSlot.optional(), price: zPrice.nullable().optional(), note: z.string().max(300).nullable().optional() }), req));
  }));
  r.delete('/candidates/:id', h((req) => { R.deleteCandidate(id(req)); }));
  r.post('/characters/:id/candidates/:cid/purchase', h((req) => S.purchaseCandidate(charId(req), id(req, 'cid'), body(z.object({ mode: z.enum(['simulate', 'apply']) }), req).mode)));
  r.get('/characters/:id/purchase-plan', h((req) => S.purchasePlan(charId(req))));
  r.post('/characters/:id/shopping-list', h((req) => { const b = body(z.object({ chosen: z.array(z.string().min(1).max(60)).max(24).nullable().default(null), objective: z.enum(['needs', 'damage', 'rarity']).default('needs') }), req); return S.shoppingList(charId(req), b.chosen, b.objective); }));
  r.get('/pob/status', h(() => S.pobStatus()));
  r.post('/characters/:id/pob/rank', h((req) => { const b = body(z.object({ context: z.array(z.string().min(1).max(60)).max(16).default([]), options: z.array(z.string().min(1).max(60)).min(1).max(8) }), req); return S.pobRank(charId(req), b.context, b.options); }));
  r.post('/characters/:id/pob/import', h((req) => S.importPobResults(charId(req), body(z.object({ limit: z.number().int().min(1).max(50).default(15) }), req).limit)));
  r.post('/characters/:id/pob/simulate', h((req) => S.pobSimulate(charId(req), body(z.object({ candidateIds: z.array(z.string().min(1).max(60)).min(1).max(16) }), req).candidateIds)));
  r.post('/purchases/:id/apply', h((req) => S.applySimulatedPurchase(id(req))));
  r.delete('/purchases/:id', h((req) => { R.deletePurchase(id(req)); }));

  // ---------------------------------------------------------------- Ziel-Builds
  r.get('/characters/:id/builds', h((req) => R.listBuilds(charId(req))));
  r.post('/characters/:id/builds', h((req) => {
    const cid = charId(req);
    const b = body(z.object({ build: z.object({ name: z.string().max(120) }).passthrough(), activate: z.boolean().default(true) }), req);
    const buildId = R.saveBuild(undefined, cid, S.normalizeBuild(b.build as unknown as C.TargetBuild));
    if (b.activate) R.patchCharacterMeta(cid, { activeBuildId: buildId });
    return { buildId };
  }));
  r.post('/characters/:id/builds/import', h(async (req) => {
    const b = body(z.object({ content: z.string().min(1).max(4_000_000), name: z.string().max(120).optional(), sourceRef: z.string().max(500).optional() }), req);
    const id = charId(req);
    const link = C.resolveBuildLink(b.content);
    if (link) {
      const got = await fetchBuildCode(link);
      if (!got.ok) { const f = S.linkFailure(link, got.reason); return { warnings: [], message: f.message, link: f.link }; }
      return { ...S.importTargetBuild(id, got.code, b.name, b.sourceRef || link.pageUrl), via: { site: link.site, pageUrl: link.pageUrl, fetchedAt: got.fetchedAt, fromCache: got.fromCache } };
    }
    return S.importTargetBuild(id, b.content, b.name, b.sourceRef);
  }));
  // Entwurf aus Guide-Material, das der Benutzer selbst kopiert hat. Die Guide-Seite wird nie abgerufen; gespeichert wird erst im Editor.
  r.post('/characters/:id/builds/draft', h(async (req) => {
    charId(req);
    const b = body(z.object({
      text: z.string().max(60_000).default(''), name: z.string().max(120).optional(), sourceRef: z.string().max(500).optional(), useAi: z.boolean().default(false),
      images: z.array(z.object({ mime: z.string().max(40), dataBase64: z.string().max(11_200_000) })).max(3).default([]),
    }), req);
    const opts = { name: b.name, sourceRef: b.sourceRef };
    if (!b.useAi) {
      if (!b.text.trim()) throw new HttpError(400, 'Füge zuerst Text aus dem Guide ein.');
      return S.draftBuildFromText(b.text, opts);
    }
    if (!b.text.trim() && !b.images.length) throw new HttpError(400, 'Füge Text aus dem Guide ein oder wähle Screenshots.');
    const ai = aiStatus();
    if (!ai.configured || !ai.enabled) throw new HttpError(409, 'Claude ist nicht eingerichtet. Ohne Claude erkennt die App eingefügten Text nach festen Regeln.');
    try {
      const { extraction, model } = await extractGuide(b.text, b.images.map((i) => ({ mime: i.mime, data: new Uint8Array(Buffer.from(i.dataBase64, 'base64')) })));
      R.markDataSource('anthropic', { ok: true });
      return S.draftBuildFromExtraction(extraction, { ...opts, model });
    } catch (e) {
      if (e instanceof HttpError) throw e;
      const msg = describeAiError(e);
      R.markDataSource('anthropic', { ok: false, error: msg });
      throw new HttpError(502, msg);
    }
  }));
  r.post('/characters/:id/builds/from-current', h((req) => {
    const cid = charId(req);
    const c = S.ctx(cid);
    const name = body(z.object({ name: z.string().max(120).optional() }), req).name || `${c.state.name} – aktueller Stand als Ziel`;
    const buildId = R.saveBuild(undefined, cid, C.characterToTargetBuild(c.state, name, 'manual'));
    return { buildId };
  }));
  r.put('/builds/:id', h((req) => {
    const row = need(R.getBuild(id(req)), 'Ziel-Build');
    const b = body(z.object({ build: z.object({ name: z.string().max(120) }).passthrough() }), req);
    R.saveBuild(row.id, need(row.characterId, 'Charakter'), S.normalizeBuild(b.build as unknown as C.TargetBuild));
  }));
  r.delete('/builds/:id', h((req) => { R.deleteBuild(id(req)); }));
  r.patch('/recommendations/:id', h((req) => { R.setRecommendationStatus(id(req), body(z.object({ status: z.enum(['open', 'done', 'dismissed']) }), req).status); }));

  // ---------------------------------------------------------------- Trade
  const zFilter = z.object({ league: z.string().max(60), groups: z.array(z.any()).max(8) }).passthrough();
  r.post('/characters/:id/trade/interpret', h((req) => S.interpretTrade(charId(req), body(z.object({ text: z.string().trim().min(2).max(400) }), req).text)));
  r.post('/trade/link', h((req) => S.tradeLink(body(z.object({ filter: zFilter }), req).filter as unknown as C.TradeFilterSpec)));
  r.post('/characters/:id/trade/from-item', h((req) => {
    const cid = charId(req);
    const c = S.ctx(cid);
    const b = body(z.object({ slot: zSlot }), req);
    const item = need(c.state.items.find((i) => i.slot === b.slot), 'Item');
    return S.tradeLink(C.filterFromItem(item, S.gd, c.league));
  }));
  r.post('/trade/relax', h((req) => S.tradeLink(C.relaxFilter(body(z.object({ filter: zFilter }), req).filter as unknown as C.TradeFilterSpec))));
  r.get('/trade/stats', h((req) => {
    const q = String(req.query.q ?? '').trim();
    return q.length < 2 ? [] : S.gd.searchTradeStats(q, 40);
  }));
  r.get('/trade/profiles', h(() => R.listTradeProfiles()));
  r.post('/trade/profiles', h((req) => {
    const b = body(z.object({ id: z.string().optional(), characterId: z.string().nullish(), name: z.string().trim().min(1).max(80), requestText: z.string().max(400).nullish(), filter: zFilter }), req);
    return R.saveTradeProfile(b.id, { characterId: b.characterId ?? null, name: b.name, requestText: b.requestText ?? null, filter: b.filter as unknown as C.TradeFilterSpec });
  }));
  r.delete('/trade/profiles/:id', h((req) => { R.deleteTradeProfile(id(req)); }));

  // ---------------------------------------------------------------- Budget
  const budgetView = (cid: string, opts: C.BudgetOptions & { maxAmount?: number } = {}) => {
    const b = S.budgetPlan(cid, opts);
    return { holdings: b.holdings, rates: b.rates, ref: b.ref, total: b.total, league: b.league, plan: b.plan, planned: b.planned, ninja: { enabled: R.getSettings().ninjaEnabled, source: R.getDataSource('poe-ninja') ?? null } };
  };
  const zPlanOpts = z.object({ maxAmount: zNum.positive().optional(), reserveShare: zNum.min(0).max(0.9).optional(), priceAssumptions: z.record(zNum.positive()).optional(), maxSingleShare: zNum.min(0.1).max(1).optional(), includeLow: z.boolean().optional() });
  r.post('/characters/:id/budget', h((req) => budgetView(charId(req), body(zPlanOpts, req))));
  r.put('/characters/:id/budget/holdings', h((req) => {
    const cid = charId(req);
    const b = body(z.object({ holdings: z.array(z.object({ currency: z.string().trim().min(1).max(24).transform((s) => s.toLowerCase()), amount: zNum.min(0).max(1e9) })).max(30) }), req);
    R.saveHoldings(cid, b.holdings.filter((x) => x.amount > 0));
    return budgetView(cid);
  }));
  r.put('/rates', h((req) => {
    const b = body(z.object({ league: z.string().min(1).max(60), currency: z.string().trim().min(1).max(24).transform((s) => s.toLowerCase()), ref: z.string().trim().min(1).max(24).transform((s) => s.toLowerCase()), value: zNum.positive().max(1e9) }), req);
    if (b.currency === b.ref) throw new HttpError(400, 'Währung und Referenzwährung sind identisch.');
    R.saveRate(b.league, { currency: b.currency, ref: b.ref, value: b.value, source: 'manuell', fetchedAt: new Date().toISOString() });
    return R.getRates(b.league);
  }));
  r.delete('/rates', h((req) => {
    const b = body(z.object({ league: z.string(), currency: z.string(), ref: z.string() }), req);
    R.deleteRate(b.league, b.currency, b.ref);
    return R.getRates(b.league);
  }));
  r.post('/rates/refresh', h(async (req) => {
    const b = body(z.object({ league: z.string().min(1).max(60), force: z.boolean().default(false) }), req);
    if (!R.getSettings().ninjaEnabled) throw new HttpError(409, 'poe.ninja ist deaktiviert. Aktiviere die Quelle unter Einstellungen → Datenquellen oder trage Kurse von Hand ein.');
    return refreshRates(b.league, b.force);
  }));

  // ---------------------------------------------------------------- Leveling & Farming
  r.post('/characters/:id/leveling', h((req) => {
    const b = body(z.object({ targetLevel: zNum.int().min(2).max(100).optional(), assessment: zAssessment.optional() }), req);
    return S.leveling(charId(req), b.targetLevel, b.assessment);
  }));
  r.post('/characters/:id/farming', h((req) => {
    const cid = charId(req);
    const out = S.farming(cid, body(z.object({ assessment: zAssessment.optional() }), req).assessment);
    return { ...out, strategies: out.strategies.map((s) => ({ ...s, links: { waystone: S.tradeLink(s.waystone.filter), tablets: s.tablets.map((t) => S.tradeLink(t.filter)) } })) };
  }));
  r.post('/farming/templates', h((req) => {
    const b = body(z.object({ id: z.string().optional(), name: z.string().trim().min(1).max(80), type: z.string().max(24), notes: z.string().max(2000).nullish(), data: z.any() }), req);
    return R.saveFarmingTemplate(b.id, { name: b.name, type: b.type, notes: b.notes ?? null, data: b.data });
  }));
  r.delete('/farming/templates/:id', h((req) => { R.deleteFarmingTemplate(id(req)); }));

  // ---------------------------------------------------------------- Skills
  r.put('/characters/:id/skills', h((req) => {
    const zGem = z.object({ name: z.string().max(80), level: zNum.int().min(1).max(40).optional() }).passthrough();
    const b = body(z.object({ skills: z.array(z.object({ name: z.string().trim().min(1).max(80), level: zNum.int().min(1).max(40).default(1), quality: zNum.min(0).max(40).default(0), supportSlots: zNum.int().min(0).max(6).default(2), supports: z.array(zGem).max(6).default([]), weaponSet: z.any().optional(), enabled: z.boolean().default(true) }).passthrough()).max(40) }), req);
    return { diff: S.saveSkills(charId(req), b.skills as unknown as C.SkillSetup[]) };
  }));
  r.get('/gems', h((req) => {
    const q = String(req.query.q ?? '').trim();
    const support = req.query.support === '1' ? true : req.query.support === '0' ? false : undefined;
    return S.gd.searchGems(q, support, 25).map((g) => ({ name: g.name, support: g.support, tags: g.tags, tier: g.tier, maxLevel: g.maxLevel, spirit: g.support ? 0 : S.gd.gemSpiritCost(g, 20), req: { str: g.str, dex: g.dex, int: g.int } }));
  }));

  // ---------------------------------------------------------------- Spieldaten für die manuelle Eingabe
  // Passive Tree (Knoten, Lage, Verbindungen) – ändert sich nur mit den Spieldaten.
  r.get('/gamedata/tree', h(() => S.raw.tree));
  r.get('/gamedata/bases', h((req) => {
    const q = String(req.query.q ?? '').trim().toLowerCase();
    const cat = String(req.query.category ?? '');
    return S.gd.bases.filter((b) => (!cat || S.gd.categoryOfBase(b) === cat) && (!q || b.name.toLowerCase().includes(q))).slice(0, 40).map((b) => ({ name: b.name, type: b.type, category: S.gd.categoryOfBase(b), req: b.req }));
  }));
  r.get('/gamedata/mods', h((req) => {
    const base = String(req.query.base ?? '');
    const category = String(req.query.category ?? 'other') as C.ItemCategory;
    const ilvl = Math.min(100, Math.max(1, Number(req.query.ilvl) || 100));
    const tags = S.gd.itemTags(base || undefined, category);
    return S.gd.rollableFamilies(tags, ilvl).map((f) => ({ group: f.group, affix: f.affix, templates: f.templates, tiers: f.tiers.length, top: f.tiers[f.tiers.length - 1], lowest: f.tiers[0] }));
  }));

  // ---------------------------------------------------------------- Einstellungen, Datenquellen, Spielversionen
  r.get('/settings', h(() => ({ settings: R.getSettings(), ai: aiStatus(), aiKey: secretInfo(AI_SECRET), poe: poe.status(), redirectUri: poe.redirectUri(port) })));
  r.patch('/settings', h((req) => {
    const b = body(z.object({
      tradeLinkMode: z.enum(['q-param', 'path-gzip', 'none']), referenceCurrency: z.string().trim().min(1).max(24).transform((s) => s.toLowerCase()), aiModel: z.string().trim().regex(/^claude-[a-z0-9-]+$/, 'Modell-ID wie „claude-opus-5-5“').max(60),
      aiEnabled: z.boolean(), poeClientId: z.string().trim().max(80), poeContact: z.string().trim().max(120), ninjaEnabled: z.boolean(), pobEnabled: z.boolean(),
    }).partial(), req);
    const s = R.saveSettings(b);
    if (b.ninjaEnabled !== undefined) R.setDataSourceEnabled('poe-ninja', b.ninjaEnabled);
    return { settings: s, ai: aiStatus() };
  }));
  r.put('/secrets/anthropic', h((req) => {
    const b = body(z.object({ value: z.string().trim().min(20).max(400) }), req);
    setSecret(AI_SECRET, b.value);
    return { aiKey: secretInfo(AI_SECRET), ai: aiStatus() };
  }));
  r.delete('/secrets/anthropic', h(() => { deleteSecret(AI_SECRET); return { aiKey: secretInfo(AI_SECRET), ai: aiStatus() }; }));
  r.get('/datasources', h(() => R.listDataSources()));
  r.patch('/datasources/:key', h((req) => {
    const key = id(req, 'key');
    need(R.getDataSource(key), 'Datenquelle');
    const enabled = body(z.object({ enabled: z.boolean() }), req).enabled;
    if (!['poe-api', 'poe-ninja', 'anthropic', 'pob-bridge'].includes(key)) throw new HttpError(400, 'Diese Quelle ist lokal und lässt sich nicht abschalten.');
    if (key === 'pob-bridge' && enabled && !pob.AVAILABLE) throw new HttpError(409, pob.UNAVAILABLE);
    R.setDataSourceEnabled(key, enabled);
    if (key === 'poe-ninja') R.saveSettings({ ninjaEnabled: enabled });
    if (key === 'anthropic') R.saveSettings({ aiEnabled: enabled });
    if (key === 'pob-bridge') R.saveSettings({ pobEnabled: enabled });
    return R.listDataSources();
  }));
  r.get('/game-versions', h(() => R.listGameVersions()));
  r.post('/game-versions', h((req) => {
    const b = body(z.object({ id: z.string().optional(), version: z.string().trim().min(1).max(24), patch: z.string().max(24).optional(), league: z.string().trim().min(1).max(60), rules: z.object({ version: z.string() }).passthrough(), activate: z.boolean().default(false) }), req);
    return R.saveGameVersion(b.id, { version: b.version, patch: b.patch, league: b.league, rules: { ...C.DEFAULT_RULES, ...(b.rules as unknown as C.GameRules), version: b.version, league: b.league }, activate: b.activate });
  }));
  r.post('/game-versions/:id/reset-rules', h((req) => {
    const gv = need(R.listGameVersions().find((g) => g.id === id(req)), 'Spielversion');
    return R.saveGameVersion(gv.id, { version: gv.version, patch: gv.patch ?? undefined, league: gv.league, rules: { ...C.DEFAULT_RULES, version: gv.version, league: gv.league } });
  }));

  // ---------------------------------------------------------------- Offizielle API (OAuth)
  r.post('/oauth/poe/start', h(() => poe.startAuth(port)));
  r.get('/oauth/poe/callback', async (req, res) => {
    const page = (title: string, text: string) => res.status(200).type('html').send(`<!doctype html><meta charset="utf-8"><title>Exile Companion</title><body style="background:#15161a;color:#e8e4da;font:16px system-ui;display:grid;place-items:center;height:100vh;margin:0"><div style="max-width:32rem;padding:2rem"><h1 style="font-size:1.25rem;color:#c9a55c">${title}</h1><p>${text}</p><p><a style="color:#8fc7e8" href="/einstellungen">Zurück zu Exile Companion</a></p></div></body>`);
    try {
      if (typeof req.query.error === 'string') return page('Anmeldung abgebrochen', 'Die Anmeldung bei Path of Exile wurde nicht abgeschlossen.');
      await poe.finishAuth(String(req.query.code ?? ''), String(req.query.state ?? ''));
      page('Verbunden', 'Dein Path-of-Exile-Konto ist verbunden. Du kannst dieses Fenster schließen.');
    } catch (e: any) {
      page('Anmeldung fehlgeschlagen', e instanceof HttpError ? e.message : 'Die Anmeldung konnte nicht abgeschlossen werden.');
    }
  });
  r.post('/oauth/poe/disconnect', h(() => { poe.disconnect(); return poe.status(); }));
  r.get('/poe/characters', h(async (req) => poe.listCharacters(req.query.force === '1')));
  r.post('/poe/characters/import', h(async (req) => {
    const b = body(z.object({ name: z.string().min(1).max(60), mode: z.enum(['new', 'update']), characterId: z.string().optional(), dryRun: z.boolean().default(false) }), req);
    const fetched = await poe.getCharacter(b.name, !b.dryRun);
    const result = S.importContent({ content: JSON.stringify(fetched.data), mode: b.mode, characterId: b.characterId, dryRun: b.dryRun, origin: 'api' });
    if (result.applied && result.characterId) R.patchCharacterMeta(result.characterId, { apiName: b.name });
    return { ...result, fetchedAt: fetched.fetchedAt, fromCache: fetched.fromCache, stale: fetched.stale };
  }));

  // ---------------------------------------------------------------- Assistent
  r.get('/characters/:id/chat', h((req) => { const cid = charId(req); return { messages: R.listChat(cid), pending: R.listPendingActions(cid), ai: aiStatus() }; }));
  r.post('/characters/:id/chat', h(async (req) => chat(charId(req), body(z.object({ text: z.string().trim().min(1).max(12_000) }), req).text)));
  r.delete('/characters/:id/chat', h((req) => { R.clearChat(charId(req)); }));
  r.post('/pending/:id/confirm', h((req) => {
    const a = need(R.getPendingAction(id(req)), 'Vorschlag');
    if (a.status !== 'pending') throw new HttpError(409, 'Dieser Vorschlag wurde bereits bearbeitet.');
    if (a.kind !== 'equip') throw new HttpError(400, 'Unbekannte Art von Vorschlag.');
    const diff = S.equip(a.characterId, a.payload.slot, a.payload.item, `Vorschlag des Assistenten bestätigt: „${a.payload.item.name || a.payload.item.baseType}“`, 'assistant');
    R.resolvePendingAction(a.id, 'confirmed');
    return { diff };
  }));
  r.post('/pending/:id/reject', h((req) => {
    const a = need(R.getPendingAction(id(req)), 'Vorschlag');
    if (a.status === 'pending') R.resolvePendingAction(a.id, 'rejected');
  }));

  // ---------------------------------------------------------------- Fehlerbehandlung
  r.use((_req, _res, next) => next(new HttpError(404, 'Unbekannter API-Pfad.')));
  r.use((err: any, _req: Request, res: Response, _next: NextFunction) => {
    if (err instanceof z.ZodError) return void res.status(400).json({ error: 'Ungültige Eingabe.' });
    if (err instanceof HttpError) return void res.status(err.status).json({ error: err.message });
    if (err?.type === 'entity.too.large') return void res.status(413).json({ error: 'Die Daten sind zu groß.' });
    if (err?.type === 'entity.parse.failed') return void res.status(400).json({ error: 'Die Anfrage enthält kein gültiges JSON.' });
    console.error('[api]', err);
    res.status(500).json({ error: 'Interner Fehler. Details stehen im Server-Protokoll.' });
  });
  return r;
}
