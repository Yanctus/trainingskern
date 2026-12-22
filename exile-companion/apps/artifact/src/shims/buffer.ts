// Kleinster Ersatz für Node's Buffer: genau die Aufrufe, die der Server-Code nutzt (from, toString, length).
const B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';

export class Bytes extends Uint8Array {
  toString(encoding: string = 'utf8'): string {
    if (encoding === 'base64') {
      let out = '';
      for (let i = 0; i < this.length; i += 3) {
        const a = this[i]!, b = this[i + 1], c = this[i + 2];
        out += B64[a >> 2]! + B64[((a & 3) << 4) | ((b ?? 0) >> 4)]! + (b === undefined ? '=' : B64[((b & 15) << 2) | ((c ?? 0) >> 6)]!) + (c === undefined ? '=' : B64[c & 63]!);
      }
      return out;
    }
    if (encoding === 'hex') return Array.from(this, (x) => x.toString(16).padStart(2, '0')).join('');
    return new TextDecoder().decode(this);
  }
}

export const Buffer = {
  from(value: string | ArrayBuffer | ArrayLike<number>, encoding?: string): Bytes {
    if (typeof value === 'string') {
      if (encoding === 'base64') { const bin = atob(value.replace(/\s+/g, '')); const out = new Bytes(bin.length); for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i); return out; }
      return new Bytes(new TextEncoder().encode(value));
    }
    return new Bytes(value as ArrayLike<number>);
  },
  concat(parts: Uint8Array[]): Bytes { const out = new Bytes(parts.reduce((n, p) => n + p.length, 0)); let o = 0; for (const p of parts) { out.set(p, o); o += p.length; } return out; },
  isBuffer: (v: unknown) => v instanceof Uint8Array,
};
(globalThis as any).Buffer ??= Buffer;
