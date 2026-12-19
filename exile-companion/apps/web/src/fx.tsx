// Atmosphäre und Bewegung: Funken im Hintergrund, Lichtkegel unter dem Zeiger, gleitende Marke der Navigation.
// Alles hier ist Schmuck – es trägt keine Information und steht bei „Bewegung reduzieren“ still.
import { useEffect, useRef, useState, type RefObject } from 'react';

const reduced = () => typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;

/** Treibende Funken hinter der ganzen Anwendung. Die Farben kommen aus dem Theme (--ember, --ember-2). */
export function Ambient() {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const canvas = ref.current;
    const g = canvas?.getContext('2d');
    if (!canvas || !g) return;
    let raf = 0;
    let w = 0;
    let h = 0;
    let colors = ['', ''];
    const pointer = { x: 0.5, y: 0.5 };
    const still = reduced();
    const count = Math.min(90, Math.round((innerWidth * innerHeight) / 22000));
    const sparks = Array.from({ length: count }, (_, i) => ({ x: Math.random(), y: Math.random(), r: 0.4 + Math.random() * 1.5, v: 0.004 + Math.random() * 0.016, sway: Math.random() * 6.28, depth: 0.3 + Math.random() * 0.7, tone: i % 4 === 0 ? 1 : 0 }));
    const size = () => {
      const dpr = Math.min(devicePixelRatio || 1, 1.5);
      w = innerWidth; h = innerHeight;
      canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    const tint = () => { const cs = getComputedStyle(document.documentElement); colors = [cs.getPropertyValue('--ember').trim() || '#fff', cs.getPropertyValue('--ember-2').trim() || '#fff']; };
    let last = performance.now();
    const draw = (now: number) => {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      g.clearRect(0, 0, w, h);
      for (const s of sparks) {
        if (!still) { s.y -= s.v * dt * s.depth; s.sway += dt * 0.6; if (s.y < -0.02) { s.y = 1.02; s.x = Math.random(); } }
        const x = (s.x + Math.sin(s.sway) * 0.006 + (pointer.x - 0.5) * 0.02 * s.depth) * w;
        const y = (s.y + (pointer.y - 0.5) * 0.02 * s.depth) * h;
        g.globalAlpha = (0.12 + 0.3 * s.depth) * (0.65 + 0.35 * Math.sin(s.sway * 2.3));
        g.fillStyle = colors[s.tone]!;
        g.beginPath(); g.arc(x, y, s.r * s.depth, 0, 6.2832); g.fill();
      }
      if (!still) raf = requestAnimationFrame(draw);
    };
    const start = () => { cancelAnimationFrame(raf); last = performance.now(); if (!document.hidden) raf = requestAnimationFrame(draw); };
    const onMove = (e: PointerEvent) => { pointer.x = e.clientX / (w || 1); pointer.y = e.clientY / (h || 1); };
    const onResize = () => { size(); if (still) draw(performance.now()); };
    // Wechselt der Charakter, wechselt die Stimmung: Farben neu lesen.
    const watch = new MutationObserver(() => { tint(); if (still) draw(performance.now()); });
    watch.observe(document.documentElement, { attributes: true, attributeFilter: ['data-aura'] });
    size(); tint(); start();
    if (still) draw(performance.now());
    addEventListener('resize', onResize);
    addEventListener('pointermove', onMove, { passive: true });
    document.addEventListener('visibilitychange', start);
    return () => { cancelAnimationFrame(raf); watch.disconnect(); removeEventListener('resize', onResize); removeEventListener('pointermove', onMove); document.removeEventListener('visibilitychange', start); };
  }, []);
  return <canvas ref={ref} className="ambient" aria-hidden />;
}

/** Flächen, die unter dem Zeiger aufleuchten: Die Position steht als --mx/--my an der Fläche, den Schein malt app.css. */
export function useSpotlight(selector = '.panel, .plate, .choice') {
  useEffect(() => {
    if (reduced()) return;
    const onMove = (e: PointerEvent) => {
      if (e.pointerType === 'touch') return;
      const el = (e.target as Element | null)?.closest?.<HTMLElement>(selector);
      if (!el) return;
      const r = el.getBoundingClientRect();
      el.style.setProperty('--mx', `${Math.round(e.clientX - r.left)}px`);
      el.style.setProperty('--my', `${Math.round(e.clientY - r.top)}px`);
      // Neigung für das Sternbild: -1 … 1 um die Mitte der Fläche.
      el.style.setProperty('--tx', ((e.clientX - r.left) / r.width * 2 - 1).toFixed(3));
      el.style.setProperty('--ty', ((e.clientY - r.top) / r.height * 2 - 1).toFixed(3));
    };
    addEventListener('pointermove', onMove, { passive: true });
    return () => removeEventListener('pointermove', onMove);
  }, [selector]);
}

/** Lässt die Marke der Navigation zum aktiven Eintrag gleiten. */
export function useNavIndicator(nav: RefObject<HTMLElement | null>, key: string) {
  useEffect(() => {
    const el = nav.current;
    if (!el) return;
    const place = () => {
      const active = el.querySelector<HTMLElement>('.nav-link.active');
      el.style.setProperty('--ind-y', `${active ? active.offsetTop : 0}px`);
      el.style.setProperty('--ind-h', `${active ? active.offsetHeight : 0}px`);
    };
    place();
    const t = setTimeout(place, 60);
    addEventListener('resize', place);
    return () => { clearTimeout(t); removeEventListener('resize', place); };
  }, [nav, key]);
}

/** Zählt beim ersten Erscheinen auf den Wert hoch. Gezeigt wird am Ende immer der echte Wert; ohne Bewegung sofort. */
export function useCountUp(value: number | null | undefined, ms = 900): number | null {
  const [shown, setShown] = useState<number | null>(value ?? null);
  const from = useRef<number>(0);
  useEffect(() => {
    if (value == null) { setShown(null); return; }
    if (reduced()) { setShown(value); from.current = value; return; }
    const start = performance.now();
    const a = from.current;
    let raf = 0;
    const step = (now: number) => {
      const t = Math.min(1, (now - start) / ms);
      const eased = 1 - Math.pow(1 - t, 4);
      const v = t >= 1 ? value : Math.round(a + (value - a) * eased);
      from.current = v;
      setShown(v);
      if (t < 1) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
    return () => cancelAnimationFrame(raf);
  }, [value, ms]);
  return shown;
}
