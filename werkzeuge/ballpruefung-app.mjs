// Genaue Ballprüfung mit dem echten Abspielcode der App (auch Übungen mit Drehen, Abnehmen, Auswahl).
// Läuft nur in der Base44-Sandbox der App, vorher dort den Abspielcode bündeln:
//   ./node_modules/.bin/esbuild src/lib/playbook.js --bundle --format=esm --alias:@=./src --outfile=/tmp/pb.mjs
// Aufruf: node ballpruefung-app.mjs einheiten.json   → Code | Fassung | Schritt | Ball | Sekunden zu früh
import fs from "node:fs";
const pb = await import("/tmp/pb.mjs");
const funde = [];
for (const e of JSON.parse(fs.readFileSync(process.argv[2], "utf8"))) {
  if (!e.board || e.kind === "Taktik") continue;
  for (const ch of pb.buildStory(e).chapters) for (const b of ch.play.ids.balls) {
    const s = ch.play.tracks[b].segs;
    for (let i = 1; i < s.length; i++) {
      const d = s[i - 1].t1 - s[i].t0;
      if (d > 0.05) funde.push([e.code, ch.label, ch.play.steps.findIndex((x) => s[i].t0 <= x.t1 + 0.01) + 1, b, d.toFixed(2)]);
    }
  }
}
console.log(funde.length, "Bälle starten zu früh");
for (const f of funde) console.log(f.join(" | "));
