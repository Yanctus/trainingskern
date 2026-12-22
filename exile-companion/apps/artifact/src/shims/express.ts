// Ersatz für express im Browser: derselbe Router-Aufbau (use, get, post, put, patch, delete), aber Aufrufe kommen aus dem Fenster statt über HTTP.
type Next = (err?: unknown) => void;
type Fn = (...args: any[]) => unknown;
interface Layer { method?: string; re?: RegExp; keys?: string[]; fn: Fn }
export interface LocalResponse { status: number; data: unknown; type: string }

function compile(path: string): { re: RegExp; keys: string[] } {
  const keys: string[] = [];
  const src = path.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/:(\w+)/g, (_m, k: string) => { keys.push(k); return '([^/]+)'; });
  return { re: new RegExp(`^${src}/?$`), keys };
}

export function Router() {
  const layers: Layer[] = [];
  const r: any = { use: (fn: Fn) => { layers.push({ fn }); return r; } };
  for (const m of ['get', 'post', 'put', 'patch', 'delete']) r[m] = (path: string, fn: Fn) => { layers.push({ method: m.toUpperCase(), ...compile(path), fn }); return r; };

  /** Führt eine Anfrage durch die Schichten: Routen in Reihenfolge, Fehler an die Fehlerbehandlung (vier Parameter). */
  r.handle = async (method: string, url: string, body: unknown): Promise<LocalResponse> => {
    const u = new URL(url, 'http://local');
    const out: LocalResponse = { status: 200, data: undefined, type: 'json' };
    const res: any = {
      headersSent: false,
      status(code: number) { out.status = code; return res; },
      type(t: string) { out.type = t; return res; },
      setHeader(name: string, value: string) { if (name.toLowerCase() === 'content-type') out.type = value; return res; },
      json(data: unknown) { out.data = data === undefined ? undefined : JSON.parse(JSON.stringify(data)); res.headersSent = true; return res; },
      send(data: unknown) { out.data = data; res.headersSent = true; return res; },
    };
    const req: any = { method, path: u.pathname, url, params: {}, query: Object.fromEntries(u.searchParams), body: body === undefined ? undefined : JSON.parse(JSON.stringify(body)), headers: {} };
    let err: unknown;
    let failed = false;
    for (const layer of layers) {
      if (res.headersSent) break;
      const isErrorHandler = layer.fn.length === 4;
      if (failed !== isErrorHandler) continue;
      if (layer.re) {
        if (layer.method !== method) continue;
        const m = layer.re.exec(u.pathname);
        if (!m) continue;
        req.params = Object.fromEntries(layer.keys!.map((k, i) => [k, decodeURIComponent(m[i + 1]!)]));
      }
      const next: Next = (e) => { if (e !== undefined) { err = e; failed = true; } };
      try { await (failed ? layer.fn(err, req, res, next) : layer.fn(req, res, next)); }
      catch (e) { err = e; failed = true; }
    }
    if (!res.headersSent) { out.status = 500; out.data = { error: 'Interner Fehler.' }; }
    return out;
  };
  return r;
}

const express: any = () => { throw new Error('In der Browser-Ausgabe gibt es keinen HTTP-Server.'); };
express.Router = Router;
express.json = () => (_req: unknown, _res: unknown, next: Next) => next();
export default express;
