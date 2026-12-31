// Startet die Fachlogik des Servers im Browser: gleiche Routen, gleiche Datenbank-Tabellen, gleiche Berechnungen.
// Anfragen der Oberfläche landen über transport.local direkt im Router, ohne Netzwerk.
import './shims/buffer.ts';
import * as R from '../../server/src/repo.ts';
import { HttpError, raw } from '../../server/src/services.ts';
import { errors } from './shims/crypto.ts';
import { registerDataSources } from '../../server/src/sources/http.ts';
import { createApi } from '../../server/src/api.ts';
import { transport } from '../../web/src/api.ts';
import { storage } from './persist.ts';
import { connectClaude, host } from './shims/claude.ts';

errors.make = (message) => new HttpError(400, message);
R.ensureUser();
R.ensureGameVersion(raw.meta);
registerDataSources(raw.meta);
const router = createApi(0) as any;

transport.local = async (method, path, body) => {
  const r = await router.handle(method, path, body);
  return { status: r.status, data: r.data, type: r.type };
};

/** Meldet der Oberfläche, wenn die einbettende Seite etwas freigibt oder zurückzieht (Claude, Datei-Export). */
export const hostFeatures = { onChange: () => {} };
host.changed = () => hostFeatures.onChange();

// Beides klärt sich erst nach dem Start und kann fehlen: Dann antwortet der lokale Assistent, und der Export geht in die Zwischenablage.
void connectClaude();
void (async () => {
  try {
    const downloads = await (globalThis as any).claude?.use?.('downloads');
    if (!downloads) return;
    transport.save = async (filename, text) => {
      try { await downloads.save({ filename, data: text }); return 'saved'; }
      catch (e: any) { return e?.code === 'declined' ? 'declined' : 'unavailable'; }
    };
  } catch { /* ohne Speichern-Funktion bleibt die Zwischenablage */ }
})();
export { storage };
