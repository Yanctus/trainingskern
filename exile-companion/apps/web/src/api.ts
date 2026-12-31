// API-Client: ein Ort für alle Aufrufe an den lokalen Server, plus die Hooks, die Seiten verwenden.
import { useEffect, useState } from 'react';
import { useMutation, useQuery, useQueryClient, type QueryKey } from '@tanstack/react-query';
import type * as C from '@exile/core';

export class ApiError extends Error {
  constructor(public status: number, message: string) { super(message); }
}

/** Die Browser-Ausgabe (apps/artifact) beantwortet Aufrufe im selben Fenster statt über HTTP und trägt sich hier ein. */
export const transport: {
  local?: (method: string, path: string, body?: unknown) => Promise<{ status: number; data: any; type: string }>;
  /** Bietet die einbettende Seite das Speichern von Dateien an, trägt sie es hier ein. `unavailable`: stattdessen kopieren. */
  save?: (filename: string, text: string) => Promise<'saved' | 'declined' | 'unavailable'>;
} = {};

export async function api<T = any>(path: string, opts: { method?: string; body?: unknown } = {}): Promise<T> {
  if (transport.local) {
    const r = await transport.local(opts.method ?? (opts.body !== undefined ? 'POST' : 'GET'), path, opts.body);
    if (r.status >= 400) throw new ApiError(r.status, r.data?.error ?? `Fehler ${r.status}`);
    return r.data as T;
  }
  let res: Response;
  try {
    res = await fetch(`/api${path}`, {
      method: opts.method ?? (opts.body !== undefined ? 'POST' : 'GET'),
      headers: opts.body !== undefined ? { 'Content-Type': 'application/json' } : undefined,
      body: opts.body !== undefined ? JSON.stringify(opts.body) : undefined,
    });
  } catch {
    throw new ApiError(0, 'Der lokale Server ist nicht erreichbar. Läuft „npm run dev“ bzw. „npm start“?');
  }
  const data = res.headers.get('content-type')?.includes('json') ? await res.json() : null;
  if (!res.ok) throw new ApiError(res.status, data?.error ?? `Fehler ${res.status}`);
  return data as T;
}

// ---------------------------------------------------------------- Typen der Server-Antworten
export interface Settings { tradeLinkMode: 'q-param' | 'path-gzip' | 'none'; referenceCurrency: string; aiModel: string; aiEnabled: boolean; poeClientId: string; poeContact: string; ninjaEnabled: boolean; pobEnabled: boolean }
export interface CharacterMeta { id: string; name: string; className: string; ascendancy: string; level: number; league: string; isDemo: boolean; origin: string; activeBuildId: string | null; targetLevel: number | null; assessment: C.SelfAssessment; apiName: string | null; createdAt: string; updatedAt: string }
export interface DataSource { key: string; name: string; kind: string; description: string; verification: string; enabled: boolean; status: string; lastSuccessAt: string | null; lastCheckedAt: string | null; lastError: string | null; rateLimit: any; docsUrl: string | null }
export interface GameVersion { id: string; version: string; patch: string | null; league: string; isActive: boolean; rules: C.GameRules; gamedata: any; updatedAt: string }
/** `host`: Claude kommt über die Seite, in der die Browser-Ausgabe läuft (Konto des Betrachters), nicht über einen API-Schlüssel. */
export interface AiStatus { configured: boolean; enabled: boolean; source: 'stored' | 'environment' | 'host' | 'none'; model: string }
export interface Bootstrap {
  appVersion: string; settings: Settings; characters: CharacterMeta[]; activeCharacterId: string | null; gameVersion: GameVersion; gameVersions: GameVersion[];
  gamedata: any; ai: AiStatus; aiKey: { set: boolean; updatedAt?: string }; poe: { connected: boolean; username?: string; expiresAt?: string }; dataSources: DataSource[];
  classes: Record<string, string[]>; slots: { id: string; label: string }[]; statLabels: Record<string, string>; ruleLabels: Record<string, string>;
}
export type Rec = C.UpgradeRecommendation & { status: 'open' | 'done' | 'dismissed' };
export interface Todo { id: string; priority: string; area: string; title: string; detail: string; link?: string }
export interface Analysis {
  meta: CharacterMeta; state: C.CharacterState; gameVersion: GameVersion; league: string;
  derived: {
    resistances: { key: string; label: string; total: number | null; cap: number; effective: number | null; missing: number; overcap: number; provenance: C.Provenance }[];
    attributes: { key: string; label: string; current: number | null; required: number; missing: number; driver?: string }[];
    spirit: { available: number | null; reserved: number; missing: number; free: number | null; skills: { name: string; cost: number; weaponSet: unknown }[]; provenance: C.Provenance };
    gearTotals: Record<string, number>;
    offense: Contribution[]; defenseExtra: Contribution[]; itemImpact: Record<string, C.StatDelta[]>;
  };
  target: { id: string; build: C.TargetBuild } | null; builds: { id: string; name: string; sourceType: string; updatedAt: string }[];
  comparison: SlotComparison[];
  /** Nächste Punkte im Passive Tree je Etappe des Ziel-Builds; null ohne Ziel-Baum. */
  passives: C.PassivePlan | null;
  optimizer: { needs: C.Need[]; recommendations: Rec[]; skipped: { slot: string; slotLabel: string; reason: string }[]; notes: string[]; scoring: string[] };
  top3: Rec[]; progress: ProgressCat[]; todos: Todo[]; skillIssues: C.SkillIssue[]; buildProfile: C.BuildProfile;
  budget: { holdings: C.CurrencyHolding[]; rates: C.CurrencyRate[]; ref: string; total: BudgetTotal; league: string };
  lastChange: Snapshot | null; pendingActions: PendingAction[];
}
export interface Contribution { key: string; label: string; total: number; bySlot: { slot: string; slotLabel: string; item: string; value: number }[] }
export interface SlotComparison { slot: string; slotLabel: string; current?: C.Item; target?: C.TargetItem; status: string; missingMods: { text: string; min?: number }[]; deviating: { text: string; current: number; target: number }[]; fulfilled: { text: string }[]; improvements: C.StatDelta[]; requiredLevel?: number; usableNow: boolean; cost: string; transitionHint?: string }
export interface ProgressCat { id: string; label: string; criteria: { label: string; met: boolean | null; detail: string }[]; met: number; total: number; unknown: number; status: string; note?: string }
export interface BudgetTotal { ref: string; total: number; lines: { currency: string; amount: number; rate: number | null; value: number | null }[]; unconverted: string[] }
export interface Snapshot { id: string; characterId: string; createdAt: string; kind: string; label: string; source: string; summary: string[]; diff: C.StateDiff | null }
export interface PendingAction { id: string; characterId: string; kind: string; summary: string; payload: any; status: string; createdAt: string }
export interface Evaluation { slot: string; slotLabel: string; current: C.Item | null; candidate: C.Item; deltas: C.StatDelta[]; modDiff: { template: string; text: string; old: number | null; new: number | null; delta: number | null }[]; requirements: { ok: boolean; label: string; detail: string }[]; dps: { provenance: string; note: string }; verdict: C.Verdict; price: C.Price | null; candidateId?: string; note?: string | null; slotOptions?: { id: string; label: string }[] }
export interface TradeView { filter: C.TradeFilterSpec; link: C.TradeLink; sections: { section: string; lines: string[] }[]; mode: string }
export interface TradeInterpretation extends TradeView { intent: C.TradeIntent; explanation: string[]; recommendation: C.UpgradeRecommendation | null }
export interface ChatMessage { id: string; role: 'user' | 'assistant'; content: string; meta: { mode?: 'claude' | 'local'; model?: string; cards?: ChatCard[]; notice?: string }; createdAt: string }
export interface ChatCard { type: string; title: string; data: any; link?: string }

// ---------------------------------------------------------------- Hooks
/** Kaufplan über mehrere Slots samt Angaben zu den Angeboten (Verkäufer, Whisper), soweit sie aus Path of Building stammen. */
export interface PurchasePlanView { plan: C.PurchasePlan; offers: Record<string, { trader: string | null; whisper: string | null; fromPob: boolean; hasText: boolean; league: string | null }>; candidates: number; league: string }
type Offer = { trader: string | null; whisper: string | null; fromPob: boolean; hasText: boolean; league: string | null };
export interface ShoppingListView { list: C.ShoppingList; recommended: string[]; basis: 'covers' | 'closest' | 'greedy'; considered: number; notes: string[]; offers: Record<string, Offer>; candidates: number; league: string; objective: C.Objective; profile: C.BuildProfile }
export interface PobRank { build: NonNullable<PobStatus['build']>; slot: string; withList: string[]; results: { candidateId: string; pct: Record<string, number | null>; unsupported: boolean }[]; missing: string[]; at: string }
export interface PobStatus { available: boolean; enabled: boolean; reachable: boolean; version: string | null; build: { name: string; className: string | null; ascendancy: string | null; level: number | null } | null; error: string | null }
export interface PobImport { imported: number; slots: { slot: string; slotLabel: string; pobSlot: string; imported: number; total: number }[]; notes: string[]; league: string | null; at: string }
export interface PobSimulation { build: NonNullable<PobStatus['build']>; stats: Record<string, { before: number | null; after: number | null; pct: number | null }>; placed: { slot: string; item: string }[]; unsupported: { slot: string; lines: string[] }[]; missing: string[]; at: string }
export const keys = {
  bootstrap: ['bootstrap'] as QueryKey,
  analysis: (id: string) => ['character', id, 'analysis'] as QueryKey,
  character: (id: string) => ['character', id] as QueryKey,
};

export const useBootstrap = () => useQuery({ queryKey: keys.bootstrap, queryFn: () => api<Bootstrap>('/bootstrap') });
/** Passive Tree der Spieldaten (Knoten, Verbindungen, Klassenstarts); ändert sich zur Laufzeit nicht. */
export const useTree = () => useQuery({ queryKey: ['gamedata', 'tree'], queryFn: () => api<C.TreeData>('/gamedata/tree'), staleTime: Infinity, gcTime: Infinity });
export const useAnalysis = (id: string) => useQuery({ queryKey: keys.analysis(id), queryFn: () => api<Analysis>(`/characters/${id}/analysis`) });
/** Lädt Daten eines Charakters; wird nach jeder Änderung am Charakter automatisch erneuert. */
export function useCharQuery<T>(id: string, name: string, fn: () => Promise<T>, extra: unknown[] = [], opts: { saves?: boolean } = {}) {
  // Ändern sich nur die Parameter derselben Abfrage, bleibt das letzte Ergebnis stehen, bis das neue da ist:
  // Eingabefelder auf der Seite behalten so Fokus und Inhalt.
  return useQuery({ queryKey: ['character', id, name, ...extra], queryFn: fn,
    // Abfragen, die ihre Parameter beim Charakter speichern (Ziel-Level, Einschätzung), werden nie aus dem Zwischenspeicher bedient:
    // sonst bliebe nach dem Zurückwechseln auf einen früheren Wert der zuletzt gesendete gespeichert.
    ...(opts.saves ? { staleTime: 0, gcTime: 0 } : {}),
    placeholderData: (prev, prevQuery) => (prevQuery?.queryKey[1] === id && prevQuery.queryKey[2] === name ? prev : undefined) });
}

/** Adresse eines gespeicherten Bildes. In der Browser-Ausgabe gibt es keine HTTP-Adresse: dort wird das Bild aus der Datenbank geholt. */
export function useAttachmentUrl(id: string): string | undefined {
  const [url, setUrl] = useState<string | undefined>(transport.local ? undefined : `/api/attachments/${id}/data`);
  useEffect(() => {
    if (!transport.local) return;
    let alive = true;
    let made: string | undefined;
    transport.local('GET', `/attachments/${id}/data`).then((r) => { if (!alive || r.status >= 400) return; made = URL.createObjectURL(new Blob([r.data], { type: r.type })); setUrl(made); }, () => {});
    return () => { alive = false; if (made) URL.revokeObjectURL(made); };
  }, [id]);
  return url;
}

/** Gibt einen Wert erst weiter, wenn er sich kurz nicht geändert hat – so lösen Zwischenstände beim Tippen keine Anfrage aus. */
export function useDebounced<T>(value: T, ms = 350): T {
  const [v, setV] = useState(value);
  const key = JSON.stringify(value);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => { const t = setTimeout(() => setV(value), ms); return () => clearTimeout(t); }, [key, ms]);
  return v;
}

/** Änderung mit Fehleranzeige; erneuert danach die Daten des Charakters (und auf Wunsch den Startzustand). */
export function useAct<TVars = void, TOut = any>(fn: (vars: TVars) => Promise<TOut>, opts: { refresh?: 'character' | 'all' | 'none'; characterId?: string; onDone?: (out: TOut, vars: TVars) => void } = {}) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: fn,
    onSuccess: async (out, vars) => {
      const mode = opts.refresh ?? 'character';
      if (mode === 'all') {
        // Erst den Startzustand erneuern: Wechselt oder verschwindet der aktive Charakter, hängen seine Abfragen danach nicht mehr im Baum.
        await qc.refetchQueries({ queryKey: keys.bootstrap });
        await new Promise((r) => setTimeout(r));
        await qc.invalidateQueries({ predicate: (q) => q.queryKey[0] !== keys.bootstrap[0] });
      }
      else if (mode === 'character') await Promise.all([qc.invalidateQueries({ queryKey: ['character'] }), qc.invalidateQueries({ queryKey: keys.bootstrap })]);
      opts.onDone?.(out, vars);
    },
  });
}
