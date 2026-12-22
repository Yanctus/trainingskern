// Ersatz für node:fs, node:path und node:url. Der Server-Code ruft sie nur beim Anlegen des Datenordners auf; im Browser gibt es keinen.
export const mkdirSync = () => undefined;
export const existsSync = () => false;
export const readFileSync = (): never => { throw new Error('Dateizugriff gibt es in der Browser-Ausgabe nicht.'); };
export const writeFileSync = () => undefined;
export const chmodSync = () => undefined;
export const fileURLToPath = (u: string | URL) => String(u);
const join = (...p: string[]) => p.filter(Boolean).join('/');
export const resolve = join;
export const dirname = (p: string) => p.replace(/\/[^/]*$/, '');
export { join };
export default { mkdirSync, existsSync, readFileSync, writeFileSync, chmodSync, fileURLToPath, join, resolve, dirname };
