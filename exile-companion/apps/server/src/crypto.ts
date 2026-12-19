// Schutz von Geheimnissen (API-Schlüssel, OAuth-Tokens): AES-256-GCM, Schlüssel außerhalb der Datenbank.
// Geheimnisse verlassen den Server nie in Richtung Browser – die API liefert nur „gesetzt / nicht gesetzt“.
import { createCipheriv, createDecipheriv, randomBytes } from 'node:crypto';
import { chmodSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { DATA_DIR, get, now, run } from './db.ts';

let key: Buffer | undefined;
function masterKey(): Buffer {
  if (key) return key;
  const env = process.env.EXILE_SECRET_KEY;
  if (env) {
    const k = Buffer.from(env, 'base64');
    if (k.length !== 32) throw new Error('EXILE_SECRET_KEY muss 32 Byte (Base64) lang sein.');
    return (key = k);
  }
  const file = path.join(DATA_DIR, 'secret.key');
  if (!existsSync(file)) {
    mkdirSync(DATA_DIR, { recursive: true });
    writeFileSync(file, randomBytes(32).toString('base64'), { mode: 0o600 });
  }
  try { chmodSync(file, 0o600); } catch { /* z. B. Windows */ }
  return (key = Buffer.from(readFileSync(file, 'utf8').trim(), 'base64'));
}

export function setSecret(name: string, value: string): void {
  const iv = randomBytes(12);
  const c = createCipheriv('aes-256-gcm', masterKey(), iv);
  const ct = Buffer.concat([c.update(value, 'utf8'), c.final()]);
  run(
    `INSERT INTO secrets(key, iv, tag, ciphertext, updated_at) VALUES(?,?,?,?,?)
     ON CONFLICT(key) DO UPDATE SET iv=excluded.iv, tag=excluded.tag, ciphertext=excluded.ciphertext, updated_at=excluded.updated_at`,
    name, iv.toString('base64'), c.getAuthTag().toString('base64'), ct.toString('base64'), now(),
  );
}

export function getSecret(name: string): string | undefined {
  const row = get<{ iv: string; tag: string; ciphertext: string }>('SELECT iv, tag, ciphertext FROM secrets WHERE key = ?', name);
  if (!row) return undefined;
  try {
    const d = createDecipheriv('aes-256-gcm', masterKey(), Buffer.from(row.iv, 'base64'));
    d.setAuthTag(Buffer.from(row.tag, 'base64'));
    return Buffer.concat([d.update(Buffer.from(row.ciphertext, 'base64')), d.final()]).toString('utf8');
  } catch {
    return undefined; // Schlüssel passt nicht mehr – Geheimnis muss neu gesetzt werden
  }
}

export const hasSecret = (name: string) => !!get('SELECT 1 AS x FROM secrets WHERE key = ?', name);
export const deleteSecret = (name: string) => void run('DELETE FROM secrets WHERE key = ?', name);
export function secretInfo(name: string): { set: boolean; updatedAt?: string } {
  const row = get<{ updated_at: string }>('SELECT updated_at FROM secrets WHERE key = ?', name);
  return { set: !!row, updatedAt: row?.updated_at };
}
