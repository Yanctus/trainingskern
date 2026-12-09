// Bewegungsdauer je Schritt gegen die ungefähre Satzlänge (17 Zeichen je Sekunde).
// Aufruf: node zeit.mjs /tmp/claude-0/pb.mjs bau/ueNNN.json
import fs from "node:fs";
const pb = await import(process.argv[2]);
const e = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const story = pb.buildStory(e);
story.chapters.forEach((ch) => {
  console.log("==", ch.label);
  ch.play.steps.forEach((s, i) => {
    const bew = s.t1 - s.t0, satz = (s.say || "").length / 17;
    const hinweis = bew > satz + 1.5 ? "  <- Bewegung länger als der Satz" : "";
    console.log(` ${i + 1} Bewegung ${bew.toFixed(1)} s | Satz ${satz.toFixed(1)} s | ${s.label}${hinweis}`);
  });
});
