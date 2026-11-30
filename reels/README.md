# Reels-Kurzfassungen

Baut aus einem vorhandenen Übungsvideo eine Kurzfassung von 27 bis 30 Sekunden:

1. Hook im ersten Bild, die Übung läuft sofort
2. drei bis vier Schritte, auf die Stimme geschnitten
3. Pinsel-Transition
4. Karte „Mehr auf trainingskern.de“ mit drei Punkten
5. Logo-Outro

## Ablauf

1. Quellvideo (720×1280) nach `src/` legen. Der Ordner wird nicht eingecheckt.
2. Video in `videos.json` beschreiben: Hook, Altersklasse, Sprechtext je Abschnitt (`say`),
   Einblendung (`caption`) und der passende Ausschnitt im Quellvideo in Sekunden (`src`).
3. Stimme erzeugen (ElevenLabs, Stimme und Einstellungen stehen in `videos.json`):
   `python3 tts.py <id>`
4. Video rendern: `node build.js <id>`

Das Ergebnis liegt in `out/<id>.mp4`, das erste Bild als `out/<id>_cover.jpg`.

## Gemeinsame Bausteine

- `teaser` in `videos.json`: Sprechzeile, Überschrift, Punkte und Fußzeile der Karte. Gilt für alle Videos.
  Aufnahme dafür: `python3 tts.py teaser`. Jeder Punkt erscheint, sobald sein Stichwort (`at`) gesprochen wird.
- `assets/ink/`: Pinsel-Transition als transparente Bilder. `assets/outro.mp4`: Logo-Outro mit Originalton.
  Beides stammt aus dem Balljäger-Reel und lässt sich mit `python3 make_assets.py` neu ausschneiden.
- `music` in `videos.json`: Musikbett (`file`) und Lautstärke (`volume`). Die Musik weicht der Stimme automatisch aus.
  `assets/music.mp3` ist ein selbst erzeugter, lizenzfreier Beat (`python3 make_music.py`).
  Eigene Musik: Datei unter demselben Namen ablegen oder den Pfad in `videos.json` ändern.
- `save_prompt`: auf `true` setzen, dann kommt vor der Karte der gesprochene Speichern-Aufruf (rund 3 Sekunden länger).
- Ohne `teaser`, `transition` oder `outro_clip` entfällt der jeweilige Teil.

## Hinweise

- Nachlaufende Atmer am Ende der Karten-Aufnahme werden automatisch abgeschnitten (`voice_end` in `audio/*.json`).
- `tts.py` verbraucht ElevenLabs-Zeichen. Ohne ID überspringt es Videos, für die es schon eine Aufnahme gibt.
- Die Schnittzeiten der Abschnitte kommen aus den Zeitstempeln der Sprachaufnahme (`audio/<id>.json`).
- Der Platz wird aus dem Quellvideo ausgeschnitten (`CROP` in `build.js`) und auf 1080 Pixel Breite vergrößert.
  Mit den Original-Renderings statt der Instagram-Fassungen wird das Bild schärfer; das gilt auch für das Outro.
- Voraussetzungen: Node mit Playwright (Chromium), ffmpeg, Python 3 mit numpy und Pillow, curl.
