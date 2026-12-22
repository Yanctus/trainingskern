// Serverstart: Datenbank vorbereiten, Datenquellen registrieren, API und (falls gebaut) die Oberfläche ausliefern.
import express from 'express';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import * as R from './repo.ts';
import { raw } from './services.ts';
import { registerDataSources } from './sources/http.ts';
import { createApi } from './api.ts';

const PORT = Number(process.env.PORT) || 4317;
const HOST = process.env.EXILE_HOST || '127.0.0.1';

R.ensureUser();
R.ensureGameVersion(raw.meta);
registerDataSources(raw.meta);

const app = express();
app.disable('x-powered-by');
// Nur Anfragen der eigenen Oberfläche: schützt die lokale API vor fremden Webseiten im selben Browser
app.use('/api', (req, res, next) => {
  const origin = req.headers.origin;
  if (origin && !/^https?:\/\/(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/.test(origin)) return void res.status(403).json({ error: 'Anfrage von fremder Herkunft abgelehnt.' });
  res.setHeader('Cache-Control', 'no-store');
  next();
});
app.use('/api', createApi(PORT));

const dist = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../web/dist');
if (existsSync(path.join(dist, 'index.html'))) {
  app.use(express.static(dist, { index: false, maxAge: '1h' }));
  app.get(/^(?!\/api\/).*/, (_req, res) => res.sendFile(path.join(dist, 'index.html')));
}

app.listen(PORT, HOST, () => {
  console.log(`Exile Companion läuft auf http://${HOST}:${PORT}`);
});
