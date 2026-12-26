// Genaue Ballprüfung mit dem echten Abspielcode der App (auch Übungen mit Drehen, Abnehmen, Auswahl).
// Läuft nur in der Base44-Sandbox der App, vorher dort den Abspielcode bündeln:
//   ./node_modules/.bin/esbuild src/lib/playbook.js --bundle --format=esm --alias:@=./src --outfile=/tmp/pb.mjs
// Aufruf: node ballpruefung-app.mjs einheiten.json   → Code | Fassung | Schritt | Ball | „früh“ Sekunden oder „fern“ nächster Spieler, Abstand
// Gewollte „fern“-Funde (Ersatzball, Abpraller) stehen in BERICHT.md.
import fs from "node:fs";
const pb = await import("/tmp/pb.mjs");
const funde = [];
const abstand = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const ort = (k, t) => {
  let g;
  for (const s of k.segs) { if (s.t0 <= t) g = s; else break; }
  if (!g) return k.start;
  if (t >= g.t1) return g.to;
  const p = (g.ez || ((x) => x))((t - g.t0) / (g.t1 - g.t0)), q = 1 - p;
  return [0, 1].map((i) => q * q * g.from[i] + 2 * q * p * g.c[i] + p * p * g.to[i]);
};
for (const e of JSON.parse(fs.readFileSync(process.argv[2], "utf8"))) {
  if (!e.board || e.kind === "Taktik") continue;
  for (const ch of pb.buildStory(e).chapters) for (const b of ch.play.ids.balls) {
    const s = ch.play.tracks[b].segs;
    for (let i = 0; i < s.length; i++) {
      const wo = [e.code, ch.label, ch.play.steps.findIndex((x) => s[i].t0 <= x.t1 + 0.01) + 1, b];
      if (i && s[i - 1].t1 - s[i].t0 > 0.05) funde.push([...wo, "früh " + (s[i - 1].t1 - s[i].t0).toFixed(2)]);
      const nah = ch.play.ids.players.map((q) => [abstand(ort(ch.play.tracks[q], s[i].t0), s[i].from), q]).sort((x, y) => x[0] - y[0])[0];
      if (nah && nah[0] > 4) funde.push([...wo, `fern ${nah[1]} ${nah[0].toFixed(1)}`]);
    }
  }
}
console.log(funde.length, "Funde");
for (const f of funde) console.log(f.join(" | "));
