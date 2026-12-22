// Ersatz für node:crypto im Browser. Verschlüsselung und Hashes für OAuth gibt es hier bewusst nicht:
// Die Browser-Ausgabe speichert keine Geheimnisse und spricht keine Online-Quelle an.
import { Bytes } from './buffer.ts';

/** Wird von backend.ts auf einen Fehler gesetzt, den die API als verständliche Meldung weitergibt. */
export const errors = { make: (message: string): Error => new Error(message) };
const unavailable = (): never => { throw errors.make('Das gibt es nur in der lokalen Installation (npm start): Die Browser-Ausgabe speichert keine Zugangsdaten und erreicht keine Online-Quellen.'); };
export const randomUUID = (): string => globalThis.crypto.randomUUID();
export const randomBytes = (n: number): Bytes => { const b = new Bytes(n); globalThis.crypto.getRandomValues(b); return b; };
export const createHash = unavailable;
export const createCipheriv = unavailable;
export const createDecipheriv = unavailable;
export default { randomUUID, randomBytes, createHash, createCipheriv, createDecipheriv };
