// Passive Tree: Abgleich der vergebenen Punkte mit dem Ziel-Build und eine gültige Reihenfolge für die nächsten Punkte.
// Rein deterministisch: Die Reihenfolge ergibt sich aus den Verbindungen im Baum (jeder Punkt grenzt an einen bereits
// vergebenen) – sie stammt nicht aus dem Guide und bewertet keine Stärke.
import type { PassiveTree } from './types.ts';

export type TreeNodeKind = 'small' | 'notable' | 'keystone' | 'jewel' | 'attribute' | 'classStart' | 'ascStart';
export interface TreeNode { id: number; x: number; y: number; kind: TreeNodeKind; name: string; stats: string[]; out: number[]; asc?: string; classes?: string[] }
export interface TreeClass { name: string; start: number | null; ascendancies: { name: string; start: number | null }[] }
export interface TreeData { version: string; bounds: { minX: number; minY: number; maxX: number; maxY: number }; classes: TreeClass[]; nodes: TreeNode[] }

export interface TreeIndex { data: TreeData; byId: Map<number, TreeNode>; adj: Map<number, number[]> }

/** Baut Nachschlagetabellen; Verbindungen gelten in beide Richtungen. Zwischen Hauptbaum und Ascendancy gibt es keinen Weg. */
export function indexTree(data: TreeData): TreeIndex {
  const byId = new Map(data.nodes.map((n) => [n.id, n]));
  const adj = new Map<number, number[]>(data.nodes.map((n) => [n.id, []]));
  for (const n of data.nodes) {
    for (const o of n.out) {
      const m = byId.get(o);
      if (!m || (n.asc ?? '') !== (m.asc ?? '')) continue;
      adj.get(n.id)!.push(o);
      adj.get(o)!.push(n.id);
    }
  }
  return { data, byId, adj };
}

/** Startknoten, die nicht als vergebene Punkte zählen. */
const isStart = (n: TreeNode) => n.kind === 'classStart' || n.kind === 'ascStart';

export interface PassiveStage { title: string; nodes: number[] }
export interface PlanStep {
  id: number; name: string; kind: TreeNodeKind; stats: string[]; asc?: string;
  /** Größerer Knoten (Notable, Keystone, Jewel Socket), zu dem dieser Schritt führt – fehlt bei losen kleinen Punkten. */
  goal?: { id: number; name: string; kind: TreeNodeKind };
  /** false: vom vergebenen Teil aus nicht über Ziel-Punkte erreichbar. */
  connected: boolean;
}
export interface PassivePlan {
  treeVersion: string;
  /** Abschnitte des Ziel-Builds in der Reihenfolge des Builds. */
  stages: { title: string; total: number; allocated: number; missing: number }[];
  /** Abschnitt, für den `next` gilt: der gewählte, sonst der erste mit offenen Punkten; -1, wenn alle erfüllt sind. */
  stageIndex: number;
  /** Offene Punkte des aktuellen Abschnitts in einer vergebbaren Reihenfolge. */
  next: PlanStep[];
  /** Vergebene Punkte, die im letzten Abschnitt des Ziel-Builds nicht vorkommen. */
  extra: number[];
  allocated: number;
  /** IDs aus Charakter oder Ziel-Build, die in den Baumdaten fehlen (z. B. anderer Patch). */
  unknown: number;
  notes: string[];
}

/** Abschnitte eines Ziel-Builds: mehrere Tree-Specs (z. B. „Level 30“, „Endgame“) oder der eine Baum. */
export function stagesOf(tree: PassiveTree | undefined): PassiveStage[] {
  if (!tree) return [];
  if (tree.stages?.length) return tree.stages.filter((s) => s.nodes.length);
  return tree.nodes.length ? [{ title: 'Ziel-Build', nodes: tree.nodes }] : [];
}

function startNodes(ix: TreeIndex, className?: string, ascendancy?: string): number[] {
  const cls = ix.data.classes.find((c) => c.name.toLowerCase() === (className ?? '').toLowerCase()) ?? ix.data.classes.find((c) => c.ascendancies.some((a) => a.name.toLowerCase() === (ascendancy ?? '').toLowerCase()));
  if (!cls) return [];
  const asc = cls.ascendancies.find((a) => a.name.toLowerCase() === (ascendancy ?? '').toLowerCase());
  return [cls.start, asc?.start ?? null].filter((x): x is number => x != null);
}

/**
 * Vergleicht die vergebenen Punkte mit den Abschnitten des Ziel-Builds.
 * Reihenfolge: immer das nächstgelegene größere Ziel (Notable, Keystone, Jewel Socket) samt dem Weg dorthin; danach übrige Punkte.
 */
export function passivePlan(ix: TreeIndex, current: number[], stages: PassiveStage[], who: { className?: string; ascendancy?: string; /** Abschnitt, für den die Reihenfolge berechnet wird (Standard: der erste mit offenen Punkten). */ stage?: number } = {}): PassivePlan {
  const known = (ids: number[]) => ids.filter((id) => ix.byId.has(id));
  const starts = startNodes(ix, who.className, who.ascendancy);
  const cur = new Set(known(current));
  const have = new Set([...cur, ...starts]);
  const counted = (ids: Iterable<number>) => [...ids].filter((id) => { const n = ix.byId.get(id); return n && !isStart(n); });
  let unknown = current.length - known(current).length;
  const notes: string[] = [];

  const stageInfo = stages.map((s) => {
    const ids = known(s.nodes);
    unknown += s.nodes.length - ids.length;
    const target = counted(ids);
    const got = target.filter((id) => cur.has(id)).length;
    return { title: s.title, total: target.length, allocated: got, missing: target.length - got };
  });
  const stageIndex = who.stage != null && stageInfo[who.stage] ? who.stage : stageInfo.findIndex((s) => s.missing > 0);
  const last = stages.at(-1);
  const finalSet = new Set(last ? known(last.nodes) : []);
  const extra = last ? counted(cur).filter((id) => !finalSet.has(id)) : [];

  const next: PlanStep[] = [];
  if (stageIndex >= 0) {
    const target = new Set(known(stages[stageIndex]!.nodes));
    const missing = new Set(counted(target).filter((id) => !cur.has(id)));
    const reach = new Set(have);
    const step = (id: number, goal: TreeNode | undefined, connected: boolean): PlanStep => {
      const n = ix.byId.get(id)!;
      return { id, name: n.name, kind: n.kind, stats: n.stats, asc: n.asc, connected, goal: goal ? { id: goal.id, name: goal.name, kind: goal.kind } : undefined };
    };
    const big = (n: TreeNode) => n.kind === 'notable' || n.kind === 'keystone' || n.kind === 'jewel';
    // Breitensuche vom vergebenen Teil aus, nur über offene Ziel-Punkte.
    while (missing.size) {
      const prev = new Map<number, number>();
      const queue: number[] = [];
      for (const id of reach) for (const o of ix.adj.get(id) ?? []) if (missing.has(o) && !prev.has(o)) { prev.set(o, -1); queue.push(o); }
      queue.sort((a, b) => a - b);
      let found: number | undefined;
      const order: number[] = [];
      for (let i = 0; i < queue.length; i++) {
        const id = queue[i]!;
        order.push(id);
        if (found === undefined && big(ix.byId.get(id)!)) { found = id; break; }
        for (const o of [...(ix.adj.get(id) ?? [])].sort((a, b) => a - b)) if (missing.has(o) && !prev.has(o)) { prev.set(o, id); queue.push(o); }
      }
      if (!order.length) break; // Rest ist nicht verbunden
      if (found !== undefined) {
        const path: number[] = [];
        for (let id = found; id !== -1; id = prev.get(id)!) path.unshift(id);
        const goal = ix.byId.get(found)!;
        for (const id of path) { next.push(step(id, goal, true)); missing.delete(id); reach.add(id); }
      } else {
        // Kein größeres Ziel mehr erreichbar: übrige verbundene Punkte in Suchreihenfolge.
        for (const id of order) { next.push(step(id, undefined, true)); missing.delete(id); reach.add(id); }
      }
    }
    const loose = [...missing].sort((a, b) => a - b);
    for (const id of loose) next.push(step(id, undefined, false));
    if (loose.length) notes.push(`${loose.length === 1 ? '1 Punkt des Ziel-Builds ist' : `${loose.length} Punkte des Ziel-Builds sind`} von deinen vergebenen Punkten aus nicht über Ziel-Punkte erreichbar – dein Weg weicht vermutlich vom Ziel-Build ab.`);
    if (!starts.length) notes.push('Klasse nicht erkannt: Der Startpunkt im Baum ist unbekannt, die Reihenfolge beginnt bei deinen vergebenen Punkten.');
  }
  if (unknown) notes.push(`${unknown} Knoten-IDs stehen nicht in den Baumdaten (Version ${ix.data.version}) – der Build stammt vermutlich aus einem anderen Patch.`);
  return { treeVersion: ix.data.version, stages: stageInfo, stageIndex, next, extra, allocated: counted(cur).length, unknown, notes };
}

/** Schritte, die zum selben größeren Knoten führen; ohne `goal`: lose Punkte (verbunden oder nicht). */
export interface PlanGroup { goal?: PlanStep['goal']; connected: boolean; steps: PlanStep[] }

/** Fasst aufeinanderfolgende Schritte mit demselben Ziel zusammen – die Reihenfolge bleibt erhalten. */
export function groupSteps(next: PlanStep[]): PlanGroup[] {
  const groups: PlanGroup[] = [];
  for (const s of next) {
    const last = groups.at(-1);
    if (last && last.goal?.id === s.goal?.id && last.connected === s.connected) last.steps.push(s);
    else groups.push({ goal: s.goal, connected: s.connected, steps: [s] });
  }
  return groups;
}

export const NODE_KIND_LABEL: Record<TreeNodeKind, string> = { small: 'Passive', notable: 'Notable', keystone: 'Keystone', jewel: 'Jewel Socket', attribute: 'Attribute', classStart: 'Klassenstart', ascStart: 'Ascendancy-Start' };
