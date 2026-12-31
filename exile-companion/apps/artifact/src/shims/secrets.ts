// Ersatz für apps/server/src/crypto.ts: In der Browser-Ausgabe werden keine Schlüssel oder Zugangsdaten gespeichert.
import { HttpError } from '../../../server/src/services.ts';

export function setSecret(_name: string, _value: string): void {
  throw new HttpError(400, 'Die Browser-Ausgabe speichert keine Schlüssel oder Zugangsdaten. Nutze dafür die lokale Installation (npm start).');
}
export const getSecret = (_name: string): string | undefined => undefined;
export const hasSecret = (_name: string) => false;
export const deleteSecret = (_name: string) => undefined;
export const secretInfo = (_name: string): { set: boolean; updatedAt?: string } => ({ set: false });
