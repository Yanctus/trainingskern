// Browser-Fassung der Verbindung zu Path of Building: Im Browser gibt es sie nicht.
// Path of Building läuft als Programm auf deinem Rechner; nur die lokale Installation von Exile Companion erreicht es.
import { HttpError } from '../../../server/src/services.ts';

export const POB_KEY = 'pob-bridge';
export const AVAILABLE = false;
export const UNAVAILABLE = 'Path of Building lässt sich nur in der lokalen Installation anbinden.';
export const POB_STATS = [] as const;

export type PobTradeResult = { rank?: number; selected?: boolean; amount?: number | null; currency?: string | null; priceType?: string | null; item: string; whisper?: string | null; trader?: string | null; weight?: number | null; id?: string | null };
export interface PobTradeRows { league: string | null; rows: { row: number; slot: string; label: string; unique: boolean; total: number; results: PobTradeResult[] }[] }
export interface PobSimulation { stats: Record<string, { before: number | null; after: number | null; pct: number | null }>; placed: { slot: string; item: string }[]; unsupported: { slot: string; lines: string[] }[] }
export interface PobStatus { reachable: true; version: string | null; build: { name: string; className: string | null; ascendancy: string | null; level: number | null } | null }

const no = (): never => { throw new HttpError(409, UNAVAILABLE); };
export async function tradeResults(_limit = 20): Promise<PobTradeRows> { return no(); }
export async function simulate(_items: { text: string; slot?: string }[]): Promise<PobSimulation> { return no(); }
export async function status(): Promise<PobStatus> { return no(); }
