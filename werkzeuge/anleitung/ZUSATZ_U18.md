# Zusatz für den Plan U18+ (gilt zusätzlich zu AUFTRAG.md und ZUSATZ_U15.md, geht bei Widerspruch vor)

Stand 9.12.2026. Neu gegenüber U15-U17: Altersfelder, Fußballsprache in den Texten, Dummys, Zweikampf-Bewegungen.

## Plan
- Überall `TK_PLAN=u18`. `vorgaben` NICHT benutzen.
  `age_groups` immer `["A-Jugend", "Amateure"]`, `altersbereiche` immer `["U18+"]`.
  `duration_minutes`: Warm Up / WU 10, sonst 15.
- Quelle im Bericht: „(U18+, Woche X)“. Übungen aus Pre-Season-Wochen bekommen `"tags": ["Vorbereitung"]`.
- Tore mit Torwart: `"size": "gross"`.
- Einheit bleibt ausgeblendet: `"hidden": True, "wartet_auf_ton": True`, `"access": "abo"` (Schritt 5c aus AUFTRAG.md entfällt).
- Niveau: A-Jugend und Erwachsene. Nie „Kinder“, immer „die Spieler“. Sprache einfach, aber nicht kindlich.

## Fremdes Material nicht kopieren (feste Regel des Inhabers)
Das Original ist nur die Vorlage für Aufbau und Ablauf. Alle Texte sind eigene deutsche Texte, kein Satz-für-Satz-Übersetzen.
Eigener Titel (keine Übersetzung des Originaltitels). Der Name des Anbieters und der Originaltitel stehen in keinem Feld der Einheit.
Im Kommentarkopf des Bauskripts nur die Kennung (z. B. „PS-116, U18+, Woche 1“) und was vom Original abweicht.

## Sprechtexte und alle anderen Texte: Fußballsprache (Inhaber, 9.12.2026, ersetzt „Spieler sieben“)
Gilt für `say_intro`, `say`, `label`, `title`, `text`, `description`, `organisation`, `coaching_points`.
- **Nie „Spieler acht“ und nie „die Acht“.** Stattdessen so, wie man am Platz redet:
  - Hat der Spieler in der Übung wirklich diese Rolle (Spielaufbau, Pressing, Spielformen mit Formation): Positionsname.
    6 = der Sechser, 8 = der Achter, 9 = der Neuner, 10 = der Zehner, 4/5 = der Innenverteidiger, 2/3 = der Außenverteidiger,
    7/11 = der Rechtsaußen / der Linksaußen / der Flügelspieler (nie „der Siebener“, nie „der Elfer“), 1 = der Torwart.
  - Ist die Nummer keine Position (Passzirkel, Rondo, Stationen, Läufe): nach Rolle oder Ort benennen: „der Erste“, „der Nächste“,
    „der Passgeber“, „der Mann an der Leiter“, „der Rote unten“, „der Neon-Spieler an der Mittellinie“, „sein Partner“,
    „der Verteidiger“, „der Ballführende“. Wo es passt, darf auch hier „der Neuner“ stehen, wenn die Figur die 9 trägt und
    man sie so am schnellsten findet (Vorbild UE-300).
  - Gegenspieler: „der rote Neuner“, „der Rote, der presst“, „der linke Verteidiger von Rot“.
  - Nur wenn es sonst nicht eindeutig ist, einmal mit Nummer: „ihr Zehner, Spieler zwanzig“.
- Teams: „Team Neon“, „Team Rot“, im Fluss auch „Neon“, „die Roten“. Neutrale: „Springer“. Drittes Team: „das dritte Team“.
- Ergebnis als Satz: „Das gibt einen Punkt für Team Neon.“ oder kurz „Punkt für Team Neon.“ Nie „das gibt ein Tor“.
- Wie frei eingesprochen (VERTONUNG.md Teil C, ZUSATZ_U15.md): kurze Sätze, „geht's“, „gibt's“, „Jetzt“, „Sofort“, „Und dann?“,
  keine Floskeln, keine Gedankenstriche, Zahlen ausgeschrieben, keine englischen Fachwörter, wenn es ein deutsches gibt.
- Jeder Satz passt zu dem, was in genau diesem Schritt zu sehen ist (Timing).
- Die festen Anfänge bleiben: say_intro beginnt mit dem Titel; Fassungen „Jetzt zum Coaching-Punkt: …“, „Der zweite
  Coaching-Punkt: …“, „Und jetzt die Steigerung: …“, „Und jetzt die zweite Steigerung: …“. Letzter Grundform-Schritt sagt das
  Ergebnis und wer danach dran ist.
- Stilvorbilder in der Datenbank (so klingen die Texte jetzt): `python3 werkbank.py lesen UE-300 UE-301 UE-387 /tmp/claude-0/v<NNN>.json`
  und dort `say_intro` und alle `say` lesen. Die Bauskripte bau/ue3xx.py zeigen noch den ALTEN Wortlaut („Spieler acht“): nur für
  die Technik als Vorbild nehmen, nicht für die Sprache.
- Die Rückennummern auf den Figuren bleiben (Label „8“). Sie sollen zur Sprache passen: Wer „der Sechser“ heißt, trägt die 6.
  Nummern über beide Teams eindeutig; Team Rot bei Doppelten neu nummerieren (z. B. plus zehn) und über die Rolle ansprechen.

## Dummys (Inhaber, 9.12.2026: „Wenn von Dummys die Rede ist, müssen Dummys zu sehen sein“)
Freistoß-Puppen (mannequin, dummy) immer als `C(x, y, shape="dummy")` (Farbe orange, `c="neon"` möglich), nie als Stange oder
Hütchen. Im Text heißt es „Dummy“. Stangen (poles) bleiben `shape="stange"`. Steht im Text ein Gerät, muss es auf der Tafel sein,
und umgekehrt: kein Gerät im Text nennen, das nicht gezeichnet ist.

## Zweikampf um den Ball (neu in der App, bau/hilfe.py)
- `spitzeln(who, ball, to)`: who sticht dem Ballführenden den Ball weg, der Ball rollt frei nach `to` (z. B. ins Aus).
- `abnehmen(who, ball, to=None)`: who gewinnt den Ball im Zweikampf. Mit `to` dribbelt er gleich dorthin; ohne `to` bleibt er
  stehen und der nächste Schritt geht mit `dr(who, ball, …)` oder `ps(ball, …)` weiter.
- Den Lauf zum Ball NICHT zusätzlich als `mv()` und den Ball NICHT zusätzlich als `ps()` eintragen.
- Nur bei einem echten Zweikampf am Ballführenden („erobert den Ball“, „gewinnt den Zweikampf“, „nimmt ihm den Ball ab“).
  Abgefangene Pässe (Verteidiger läuft in die Passbahn) und freie Bälle nach schlechter Annahme bleiben `mv()` + `ps()`.
- Wer den Ball verliert, wird von der App selbst ein Stück weggedrängt.

## Tafel
- Step-`label` höchstens 44 Zeichen, Fassungs-`title` höchstens 28 Zeichen, keine freien `labels` über Figuren.
- Großfeld quer / Halbes Feld quer / Langes Feld quer wie in AUFTRAG.md (Vorbilder bau/ue319.py, bau/ue352.py mit
  bau/halbfeld.py, bau/ue317.py). Bei 11 gegen 11 und ähnlich großen Formen: `"massstab": "gross"`.
- Sichtkegel nur beim Spieler, der danach selbst passt oder schießt; Aufdrehen mit `drehen()`; Annehmen und Aufdrehen nach
  ZUSATZ_U15.md (Vorbild bau/ue300.py).
- Meter: unter 20 m genau, ab 20 m auf Fünfer gerundet, in field_size, dims und allen Texten gleich.

## Prüfen (alles muss sauber sein, bevor hochgeladen wird)
- `python3 werkbank.py pruefen ueNNN.json` → „0 Treffer, Rest: 0“ und „Regeln: 0 Hinweise“.
- `node passbahn.mjs /tmp/claude-0/pb.mjs ueNNN.json /tmp/claude-0/pb-ueNNN.json` → „Treffer: 0“ (Ausnahme nur, wenn der Pass laut
  Text abgefangen wird).
- `node blickpruefung.mjs /tmp/claude-0/pb.mjs ueNNN.json /tmp/claude-0/b-ueNNN.json` → „Funde: 0“.
- `python3 werkbank.py blatt ueNNN.json` und `ueNNN-blatt.png` ansehen: Laufwege wie im Original, nichts verdeckt sich,
  kein Text läuft aus dem Bild.
- Eigene Textprüfung: `grep -nE "Spieler (eins|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf)|[Dd]ie (Sechs|Acht|Neun|Zehn)\b|Kinder" ueNNN.json`
  darf nichts finden (Ausnahme: eine begründete Stelle „Spieler zwanzig“).
