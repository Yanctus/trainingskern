// Ersatz für node:sqlite: dieselbe kleine Schnittstelle (exec, prepare → run/all/get) über sql.js, eine SQLite-Portierung für den Browser.
import initSqlJs from 'sql.js/dist/sql-asm-memory-growth.js';
import { loadBytes, saveBytes } from '../persist.ts';

const SQL = await initSqlJs();
const stored = await loadBytes();
type Param = string | number | null | Uint8Array;
const bind = (params: unknown[]): Param[] => params.map((p) => (typeof p === 'bigint' ? Number(p) : (p as Param)));

export class DatabaseSync {
  private db: any;
  private depth = 0;
  private dirty = false;
  private timer: ReturnType<typeof setTimeout> | undefined;

  constructor(_file?: string) {
    try { this.db = stored ? new SQL.Database(stored) : new SQL.Database(); }
    catch { this.db = new SQL.Database(); } // gespeicherter Stand nicht lesbar: leer beginnen statt gar nicht zu starten
  }

  exec(sql: string): void {
    const s = sql.trim().toUpperCase();
    if (s === 'BEGIN') this.depth++;
    this.db.exec(sql);
    if (s === 'COMMIT' || s === 'ROLLBACK') this.depth = Math.max(0, this.depth - 1);
    if (!/^(BEGIN|PRAGMA)/.test(s)) this.changed();
  }

  prepare(sql: string) {
    const rows = (params: unknown[]) => {
      const st = this.db.prepare(sql);
      try { st.bind(bind(params)); const out: any[] = []; while (st.step()) out.push(st.getAsObject()); return out; }
      finally { st.free(); }
    };
    return {
      run: (...params: unknown[]) => { this.db.run(sql, bind(params)); this.changed(); return { changes: this.db.getRowsModified() as number }; },
      all: (...params: unknown[]) => rows(params),
      get: (...params: unknown[]) => rows(params)[0],
    };
  }

  /** Schreibt den Stand kurz nach der letzten Änderung in den Browser-Speicher – nie mitten in einer Transaktion. */
  private changed(): void {
    this.dirty = true;
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.flush(), 400);
  }
  private flush(): void {
    if (!this.dirty) return;
    if (this.depth > 0) return void this.changed();
    this.dirty = false;
    const bytes: Uint8Array = this.db.export();
    this.db.exec('PRAGMA foreign_keys = ON;'); // export() öffnet die Datenbank neu und setzt PRAGMAs zurück
    void saveBytes(bytes);
  }
}
