# Reels-Kurzfassungen

Baut aus einem vorhandenen Übungsvideo eine Kurzfassung nach dem neuen Bauplan:
Hook im ersten Bild, drei bis vier Schritte, Speichern-Aufruf, Schlusskarte mit Website, 23 bis 26 Sekunden.

## Ablauf

1. Quellvideo (720×1280) nach `src/` legen. Der Ordner wird nicht eingecheckt.
2. Video in `videos.json` beschreiben: Hook, Altersklasse, Sprechtext je Abschnitt (`say`),
   Einblendung (`caption`) und der passende Ausschnitt im Quellvideo in Sekunden (`src`).
3. Stimme erzeugen (ElevenLabs, Stimme und Einstellungen stehen in `videos.json`):
   `python3 tts.py <id>`
4. Video rendern: `node build.js <id>`

Das Ergebnis liegt in `out/<id>.mp4`, das erste Bild als `out/<id>_cover.jpg`.

## Hinweise

- Die Schlusskarte (Text und Sprechzeile) steht einmal unter `outro` in `videos.json` und gilt für alle Videos.
  Aufnahme dafür: `python3 tts.py outro`. Ohne `outro` endet das Video nach dem Speichern-Aufruf.

- `tts.py` verbraucht ElevenLabs-Zeichen. Ohne ID überspringt es Videos, für die es schon eine Aufnahme gibt.
- Die Schnittzeiten der Abschnitte kommen aus den Zeitstempeln der Sprachaufnahme (`audio/<id>.json`).
- Der Platz wird aus dem Quellvideo ausgeschnitten (`CROP` in `build.js`) und auf 1080 Pixel Breite vergrößert.
  Mit den Original-Renderings statt der Instagram-Fassungen wird das Bild schärfer.
- Voraussetzungen: Node mit Playwright (Chromium), ffmpeg, Python 3, curl.
