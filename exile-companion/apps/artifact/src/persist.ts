// Hält die Datenbank der Browser-Ausgabe im Browser fest (IndexedDB). Fehlt der Speicher oder verweigert er, läuft die App nur im Arbeitsspeicher.
const NAME = 'exile-companion';
const STORE = 'state';
const KEY = 'sqlite-v1';

function open(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(NAME, 1);
    req.onupgradeneeded = () => req.result.createObjectStore(STORE);
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}
export const storage = { available: true };

export async function loadBytes(): Promise<Uint8Array | null> {
  try {
    const db = await open();
    return await new Promise((resolve, reject) => {
      const req = db.transaction(STORE).objectStore(STORE).get(KEY);
      req.onsuccess = () => resolve(req.result instanceof Uint8Array ? req.result : null);
      req.onerror = () => reject(req.error);
    });
  } catch { storage.available = false; return null; }
}
export async function saveBytes(bytes: Uint8Array): Promise<void> {
  try {
    const db = await open();
    await new Promise<void>((resolve, reject) => {
      const t = db.transaction(STORE, 'readwrite');
      t.objectStore(STORE).put(bytes, KEY);
      t.oncomplete = () => resolve();
      t.onerror = () => reject(t.error);
    });
  } catch { storage.available = false; }
}
export async function clearBytes(): Promise<void> {
  try { const db = await open(); await new Promise<void>((resolve) => { const t = db.transaction(STORE, 'readwrite'); t.objectStore(STORE).delete(KEY); t.oncomplete = () => resolve(); t.onerror = () => resolve(); }); } catch { /* nichts zu löschen */ }
}
