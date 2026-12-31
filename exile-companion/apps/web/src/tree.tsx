// Karte des Passive Tree: der ganze Baum auf einer Zeichenfläche, zum Verschieben und Zoomen.
// Gezeichnet werden die Knoten und Verbindungen aus den Spieldaten; Farbe und Form eines Knotens kommen aus dem
// Abgleich mit dem Ziel-Build (vergeben, als Nächstes, offen, nicht im Ziel-Build). Verbindungen sind gerade Linien –
// die Karte ist eine vereinfachte Darstellung, kein Nachbau der Ansicht im Spiel.
import { useEffect, useMemo, useRef, useState } from 'react';
import { Maximize2, Minus, Plus } from 'lucide-react';
import type * as C from '@exile/core';
import { NODE_KIND_LABEL } from '@exile/core/tree';
import { Button } from './ui.tsx';

export type NodeState = 'allocated' | 'next' | 'open' | 'extra' | 'rest';
/** Welche Knoten wie hervorgehoben werden. `next` sind die Punkte des nächsten Schritts. */
export interface TreeMarks { allocated: Set<number>; target: Set<number>; next: Set<number>; extra: Set<number> }

export const NODE_STATE_LABEL: Record<NodeState, string> = { allocated: 'vergeben', next: 'als Nächstes', open: 'offen im Ziel-Build', extra: 'vergeben, nicht im Ziel-Build', rest: 'nicht vergeben' };
const LEGEND: NodeState[] = ['allocated', 'next', 'open', 'extra'];

/** Radius eines Knotens in Baum-Einheiten. */
const RADIUS: Record<C.TreeNodeKind, number> = { small: 26, attribute: 26, notable: 44, keystone: 64, jewel: 44, classStart: 90, ascStart: 60 };
const K_MIN = 0.012;
const K_MAX = 0.6;
const PAD = 700;
const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));

interface View { x: number; y: number; k: number }
interface TipState { id: number; x: number; y: number; below: boolean; pinned: boolean }

export function TreeMap({ tree, marks, className, ascendancy, focus, label }: { tree: C.TreeData; marks: TreeMarks; className?: string; ascendancy?: string; /** Knoten, auf den die Karte springt; `n` unterscheidet zwei Sprünge zum selben Knoten. */ focus?: { id: number; n: number } | null; label: string }) {
  const wrap = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const view = useRef<View>({ x: 0, y: 0, k: 0.03 });
  const size = useRef({ w: 0, h: 0 });
  const [tip, setTip] = useState<TipState | null>(null);
  /** Bis zu diesem Zeitpunkt gilt Scrollen als eigener Sprung zur Karte und lässt den Hinweis stehen. */
  const quiet = useRef(0);
  // Die Zeichnung liest die Markierungen über diese Referenz: Ein Etappenwechsel zeichnet neu, ohne den Ausschnitt zu verändern.
  const marksRef = useRef(marks);
  marksRef.current = marks;
  const api = useRef({ draw: () => {}, fit: () => {}, zoom: (_f: number, _at?: { x: number; y: number }) => {}, center: (_id: number) => {} });

  // Sichtbar sind der Hauptbaum und die Ascendancy des Charakters.
  const model = useMemo(() => {
    const asc = (ascendancy ?? '').toLowerCase();
    const nodes = tree.nodes.filter((n) => !n.asc || n.asc.toLowerCase() === asc);
    const byId = new Map(nodes.map((n) => [n.id, n]));
    const edges: [C.TreeNode, C.TreeNode][] = [];
    for (const n of nodes) for (const o of n.out) { const m = byId.get(o); if (m && (n.asc ?? '') === (m.asc ?? '')) edges.push([n, m]); }
    const cls = tree.classes.find((c) => c.name.toLowerCase() === (className ?? '').toLowerCase()) ?? tree.classes.find((c) => asc && c.ascendancies.some((a) => a.name.toLowerCase() === asc));
    const starts = new Set([cls?.start, cls?.ascendancies.find((a) => a.name.toLowerCase() === asc)?.start].filter((x): x is number => x != null));
    return { nodes, byId, edges, starts };
  }, [tree, className, ascendancy]);

  const stateOf = (id: number): NodeState => { const m = marksRef.current; return m.extra.has(id) ? 'extra' : m.allocated.has(id) ? 'allocated' : m.next.has(id) ? 'next' : m.target.has(id) ? 'open' : 'rest'; };
  const nameOf = (n: C.TreeNode) => (n.kind === 'classStart' ? (n.classes ?? []).join(' / ') || 'Klassenstart' : n.name);

  // Zeichnen, Einpassen und Zoomen lesen immer den aktuellen Stand; die Ereignisse unten rufen sie über `api` auf.
  useEffect(() => {
    const el = canvas.current;
    const g = el?.getContext('2d');
    if (!el || !g) return;
    const cs = getComputedStyle(el);
    const token = (name: string) => cs.getPropertyValue(name).trim();
    const col = { gold: token('--gold'), goldBright: token('--gold-bright'), ice: token('--ice'), iceDim: token('--ice-dim'), warn: token('--warn'), line: token('--line-strong'), faint: token('--text-faint'), text: token('--text-muted'), bg: token('--bg-sunken') };
    const fontPx = parseFloat(token('--fs-2xs')) * parseFloat(getComputedStyle(document.documentElement).fontSize || '16');
    const font = `500 ${fontPx}px ${token('--font-text')}`;
    let raf = 0;

    const paint = () => {
      raf = 0;
      const { w, h } = size.current;
      const { x, y, k } = view.current;
      if (!w || !h) return;
      const X = (wx: number) => (wx - x) * k + w / 2;
      const Y = (wy: number) => (wy - y) * k + h / 2;
      const seen = (n: C.TreeNode, m = 80) => { const sx = X(n.x); const sy = Y(n.y); return sx > -m && sx < w + m && sy > -m && sy < h + m; };
      const marks = marksRef.current;
      const taken = (id: number) => marks.allocated.has(id) || model.starts.has(id);
      const planned = (id: number) => taken(id) || marks.target.has(id);
      g.clearRect(0, 0, w, h);
      g.lineCap = 'round';

      // Verbindungen: erst der ganze Baum, dann der Weg des Ziel-Builds, dann der vergebene Teil.
      const lines = (pick: (a: number, b: number) => boolean, color: string, width: number, alpha: number) => {
        g.beginPath();
        for (const [a, b] of model.edges) { if (!pick(a.id, b.id) || (!seen(a, 400) && !seen(b, 400))) continue; g.moveTo(X(a.x), Y(a.y)); g.lineTo(X(b.x), Y(b.y)); }
        g.strokeStyle = color; g.lineWidth = width; g.globalAlpha = alpha; g.stroke();
      };
      lines((a, b) => !(planned(a) && planned(b)), col.line, 1, 0.55);
      lines((a, b) => planned(a) && planned(b) && !(taken(a) && taken(b)), col.iceDim, Math.max(1.25, 12 * k), 0.9);
      lines((a, b) => taken(a) && taken(b), col.gold, Math.max(1.5, 16 * k), 0.95);

      const radius = (n: C.TreeNode, min: number) => Math.max(RADIUS[n.kind] * k, min);
      const disc = (n: C.TreeNode, r: number) => { const sx = X(n.x); const sy = Y(n.y); g.moveTo(sx + r, sy); g.arc(sx, sy, r, 0, 6.2832); };
      // Übrige Knoten in einem Zug.
      g.beginPath();
      for (const n of model.nodes) if (seen(n) && stateOf(n.id) === 'rest' && n.kind !== 'classStart' && n.kind !== 'ascStart') disc(n, radius(n, 0.9));
      g.fillStyle = col.faint; g.globalAlpha = 0.5; g.fill();
      // Startpunkte als Ringe; der eigene in Gold.
      for (const n of model.nodes) {
        if ((n.kind !== 'classStart' && n.kind !== 'ascStart') || !seen(n)) continue;
        g.beginPath(); disc(n, radius(n, 3));
        g.strokeStyle = model.starts.has(n.id) ? col.goldBright : col.faint; g.globalAlpha = model.starts.has(n.id) ? 1 : 0.6; g.lineWidth = Math.max(1.25, 10 * k); g.stroke();
      }
      // Hervorgehobene Knoten: Farbe und Form je Zustand.
      g.globalAlpha = 1;
      for (const st of ['open', 'allocated', 'extra', 'next'] as const) {
        for (const n of model.nodes) {
          if (!seen(n) || stateOf(n.id) !== st || n.kind === 'classStart' || n.kind === 'ascStart') continue;
          const r = radius(n, 2.2);
          const sx = X(n.x); const sy = Y(n.y);
          const stroke = Math.max(1.25, r * 0.28);
          g.beginPath();
          if (st === 'allocated') { disc(n, r); g.fillStyle = col.gold; g.fill(); }
          else if (st === 'open') { disc(n, r); g.fillStyle = col.bg; g.fill(); g.strokeStyle = col.ice; g.lineWidth = stroke; g.stroke(); }
          else if (st === 'extra') { g.rect(sx - r, sy - r, 2 * r, 2 * r); g.fillStyle = col.bg; g.fill(); g.strokeStyle = col.warn; g.lineWidth = stroke; g.stroke(); }
          else { disc(n, r); g.fillStyle = col.ice; g.fill(); g.beginPath(); disc(n, r + Math.max(3, r * 0.55)); g.strokeStyle = col.ice; g.lineWidth = Math.max(1, stroke * 0.7); g.stroke(); }
        }
      }
      // Namen größerer Knoten, sobald nah genug herangezoomt ist.
      if (k >= 0.14) {
        g.font = font; g.textAlign = 'center'; g.textBaseline = 'top'; g.lineJoin = 'round';
        // Hervorgehobene Knoten zuerst; ein Name, der einen schon gesetzten überdecken würde, entfällt.
        const order: NodeState[] = ['next', 'open', 'allocated', 'extra', 'rest'];
        const placed: [number, number, number, number][] = [];
        for (const want of order) {
          if (want === 'rest' && k < 0.26) continue;
          for (const n of model.nodes) {
            if (!seen(n) || (n.kind !== 'notable' && n.kind !== 'keystone') || stateOf(n.id) !== want) continue;
            const sx = X(n.x); const sy = Y(n.y) + radius(n, 2.2) + (want === 'next' ? 10 : 6);
            const half = g.measureText(n.name).width / 2 + 4;
            const box: [number, number, number, number] = [sx - half, sy, sx + half, sy + fontPx + 4];
            if (placed.some((b) => box[0] < b[2] && box[2] > b[0] && box[1] < b[3] && box[3] > b[1])) continue;
            placed.push(box);
            g.globalAlpha = 1; g.strokeStyle = col.bg; g.lineWidth = 3; g.strokeText(n.name, sx, sy);
            g.fillStyle = want === 'rest' ? col.faint : col.text; g.fillText(n.name, sx, sy);
          }
        }
      }
      g.globalAlpha = 1;
    };
    const draw = () => { if (!raf) raf = requestAnimationFrame(paint); };

    const fit = () => {
      const { w, h } = size.current;
      if (!w || !h) return;
      // Eingepasst wird der Hauptbaum; die Ascendancy liegt weit außen am Rand und bliebe sonst der Maßstab.
      let pts = [...new Set([...marksRef.current.allocated, ...marksRef.current.target, ...model.starts])].map((id) => model.byId.get(id)).filter((n): n is C.TreeNode => !!n && !n.asc);
      if (pts.length < 2) pts = model.nodes.filter((n) => !n.asc);
      let minX = Infinity; let minY = Infinity; let maxX = -Infinity; let maxY = -Infinity;
      for (const n of pts) { minX = Math.min(minX, n.x); minY = Math.min(minY, n.y); maxX = Math.max(maxX, n.x); maxY = Math.max(maxY, n.y); }
      view.current = { x: (minX + maxX) / 2, y: (minY + maxY) / 2, k: clamp(Math.min(w / (maxX - minX + 2 * PAD), h / (maxY - minY + 2 * PAD)), K_MIN, K_MAX) };
      draw();
    };
    const zoom = (f: number, at?: { x: number; y: number }) => {
      const { w, h } = size.current;
      const v = view.current;
      const k = clamp(v.k * f, K_MIN, K_MAX);
      const px = (at?.x ?? w / 2) - w / 2; const py = (at?.y ?? h / 2) - h / 2;
      // Der Punkt unter dem Zeiger bleibt an seiner Stelle.
      view.current = { x: v.x + px / v.k - px / k, y: v.y + py / v.k - py / k, k };
      draw();
    };
    const center = (id: number) => {
      const n = model.byId.get(id);
      if (!n) return;
      view.current = { x: n.x, y: n.y, k: Math.max(view.current.k, 0.2) };
      draw();
    };
    api.current = { draw, fit, zoom, center };

    const resize = () => {
      const r = el.getBoundingClientRect();
      const first = !size.current.w;
      const dpr = Math.min(devicePixelRatio || 1, 2);
      size.current = { w: r.width, h: r.height };
      el.width = Math.round(r.width * dpr); el.height = Math.round(r.height * dpr);
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      if (first) fit(); else draw();
    };
    const ro = new ResizeObserver(resize);
    ro.observe(el);
    // Strg + Mausrad zoomt; ohne Strg scrollt die Seite wie gewohnt.
    const onWheel = (e: WheelEvent) => {
      if (!e.ctrlKey && !e.metaKey) return;
      e.preventDefault();
      const r = el.getBoundingClientRect();
      zoom(Math.exp(-e.deltaY * 0.0022), { x: e.clientX - r.left, y: e.clientY - r.top });
      setTip(null);
    };
    el.addEventListener('wheel', onWheel, { passive: false });
    size.current = { w: 0, h: 0 };
    resize();
    return () => { ro.disconnect(); el.removeEventListener('wheel', onWheel); cancelAnimationFrame(raf); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [model]);

  // Andere Markierungen (z. B. eine andere Etappe): neu zeichnen, Ausschnitt behalten, Hinweis schließen.
  useEffect(() => { api.current.draw(); setTip(null); }, [marks]);

  useEffect(() => {
    if (!focus) return;
    api.current.center(focus.id);
    // Erst die Karte ins Bild holen, dann den Hinweis am (nun mittigen) Knoten anheften.
    quiet.current = performance.now() + 300;
    wrap.current?.scrollIntoView({ block: 'center', behavior: 'auto' });
    const r = canvas.current?.getBoundingClientRect();
    const t = r ? hit(r.left + r.width / 2, r.top + r.height / 2) : null;
    setTip(t && t.id === focus.id ? { ...t, pinned: true } : null);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [focus?.n]);

  /** Knoten unter einem Punkt der Zeichenfläche (Bildschirm-Koordinaten). */
  const hit = (clientX: number, clientY: number): TipState | null => {
    const r = canvas.current?.getBoundingClientRect();
    if (!r) return null;
    const { x, y, k } = view.current;
    const px = clientX - r.left; const py = clientY - r.top;
    let best: C.TreeNode | null = null; let bestD = Infinity;
    for (const n of model.nodes) {
      const sx = (n.x - x) * k + r.width / 2; const sy = (n.y - y) * k + r.height / 2;
      const d = Math.hypot(sx - px, sy - py);
      if (d < Math.max(10, RADIUS[n.kind] * k + 4) && d < bestD) { best = n; bestD = d; }
    }
    if (!best) return null;
    const sx = r.left + (best.x - x) * k + r.width / 2; const sy = r.top + (best.y - y) * k + r.height / 2;
    const rad = Math.max(RADIUS[best.kind] * k, 3) + 10;
    const below = sy - rad < 180;
    return { id: best.id, x: clamp(sx, 168, innerWidth - 168), y: below ? sy + rad : sy - rad, below, pinned: false };
  };

  // Ziehen verschiebt, zwei Finger zoomen, ein Klick heftet den Hinweis an.
  const pointers = useRef(new Map<number, { x: number; y: number }>());
  const drag = useRef({ moved: 0, pinch: 0 });
  const onDown = (e: React.PointerEvent<HTMLCanvasElement>) => {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    e.currentTarget.setPointerCapture(e.pointerId);
    pointers.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
    drag.current.moved = 0;
    if (pointers.current.size === 2) { const [a, b] = [...pointers.current.values()]; drag.current.pinch = Math.hypot(a!.x - b!.x, a!.y - b!.y); }
  };
  const onMove = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const p = pointers.current.get(e.pointerId);
    if (!p) { if (e.pointerType === 'mouse' && !tip?.pinned) setTip(hit(e.clientX, e.clientY)); return; }
    const dx = e.clientX - p.x; const dy = e.clientY - p.y;
    pointers.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pointers.current.size === 2) {
      const [a, b] = [...pointers.current.values()];
      const d = Math.hypot(a!.x - b!.x, a!.y - b!.y);
      const r = e.currentTarget.getBoundingClientRect();
      if (drag.current.pinch > 0 && d > 0) api.current.zoom(d / drag.current.pinch, { x: (a!.x + b!.x) / 2 - r.left, y: (a!.y + b!.y) / 2 - r.top });
      drag.current.pinch = d; drag.current.moved = 99;
      setTip(null);
      return;
    }
    drag.current.moved += Math.abs(dx) + Math.abs(dy);
    const v = view.current;
    view.current = { ...v, x: v.x - dx / v.k, y: v.y - dy / v.k };
    if (drag.current.moved > 4) setTip(null);
    api.current.draw();
  };
  const onUp = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const was = pointers.current.delete(e.pointerId);
    drag.current.pinch = 0;
    if (!was || drag.current.moved > 4 || pointers.current.size) return;
    const t = hit(e.clientX, e.clientY);
    setTip(t ? { ...t, pinned: true } : null);
  };
  const onCancel = (e: React.PointerEvent<HTMLCanvasElement>) => { pointers.current.delete(e.pointerId); drag.current.pinch = 0; };
  const onKey = (e: React.KeyboardEvent<HTMLCanvasElement>) => {
    const step = 80 / view.current.k;
    const move: Record<string, [number, number]> = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step] };
    if (move[e.key]) { e.preventDefault(); view.current = { ...view.current, x: view.current.x + move[e.key]![0], y: view.current.y + move[e.key]![1] }; api.current.draw(); setTip(null); }
    else if (e.key === '+' || e.key === '=') { e.preventDefault(); api.current.zoom(1.3); setTip(null); }
    else if (e.key === '-') { e.preventDefault(); api.current.zoom(1 / 1.3); setTip(null); }
    else if (e.key === '0') { e.preventDefault(); api.current.fit(); setTip(null); }
    else if (e.key === 'Escape') setTip(null);
  };

  // Der Hinweis hängt am Fenster: Scrollt die Seite, stimmt seine Lage nicht mehr – dann verschwindet er.
  const shown = !!tip;
  useEffect(() => {
    if (!shown) return;
    const off = () => { if (performance.now() > quiet.current) setTip(null); };
    addEventListener('scroll', off, { capture: true, passive: true });
    return () => removeEventListener('scroll', off, { capture: true });
  }, [shown]);

  const node = tip ? model.byId.get(tip.id) : undefined;
  const st = node ? stateOf(node.id) : 'rest';
  return (
    <div className="tree-map" ref={wrap}>
      <canvas ref={canvas} className="tree-canvas" role="application" aria-roledescription="Karte" tabIndex={0} aria-label={`${label} Pfeiltasten verschieben, Plus und Minus zoomen, 0 passt den Baum ein.`}
        onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onCancel} onPointerLeave={() => { if (!tip?.pinned) setTip(null); }} onDoubleClick={(e) => { const r = e.currentTarget.getBoundingClientRect(); api.current.zoom(1.6, { x: e.clientX - r.left, y: e.clientY - r.top }); setTip(null); }} onKeyDown={onKey} />
      <div className="tree-tools">
        <Button size="sm" variant="ghost" iconOnly icon={<Plus />} onClick={() => { api.current.zoom(1.4); setTip(null); }}>Hineinzoomen</Button>
        <Button size="sm" variant="ghost" iconOnly icon={<Minus />} onClick={() => { api.current.zoom(1 / 1.4); setTip(null); }}>Herauszoomen</Button>
        <Button size="sm" variant="ghost" iconOnly icon={<Maximize2 />} onClick={() => { api.current.fit(); setTip(null); }}>Baum einpassen</Button>
      </div>
      {node && tip && (
        <span className={`tip-body tree-tip${tip.below ? ' below' : ''}`} role="status" style={{ left: tip.x, top: tip.y }}>
          <strong className="en" lang="en">{nameOf(node)}</strong>
          <span className="tree-tip-meta"><span className="en" lang="en">{NODE_KIND_LABEL[node.kind]}</span>{node.kind !== 'classStart' && node.kind !== 'ascStart' ? ` · ${NODE_STATE_LABEL[st]}` : ''}</span>
          {node.stats.slice(0, 6).map((s, i) => <span key={i} className="en" lang="en">{s}</span>)}
        </span>
      )}
      <div className="tree-legend">
        <ul className="sky-legend" aria-label="Legende">
          {LEGEND.map((s) => <li key={s}><span className={`tree-key tree-key-${s}`} aria-hidden />{NODE_STATE_LABEL[s]}</li>)}
        </ul>
        <p className="xs faint">Ziehen verschiebt die Karte. Strg + Mausrad oder zwei Finger zoomen.</p>
      </div>
    </div>
  );
}
