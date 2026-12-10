# Start für Helfer: 32 neue Aufwärmübungen (UE-493 bis UE-524), Stand 10.12.2026

Norman will für die Saisonpläne echte Aufwärmübungen im Sinne des DFB: altersübergreifend, abwechslungsreich, gut erklärt.
Es gibt KEIN Original und keine Rohdaten. Du baust nach der Beschreibung unten. Arbeitsverzeichnis: /home/user/trainingskern/werkzeuge.

## Zuerst lesen (in dieser Reihenfolge)
1. anleitung/AUFTRAG.md (Ablauf, Prüfwerkzeuge, Tafel-Regeln). Die Schritte mit import/, szene, vorgaben, Dubletten und
   Schritt 5c (einblenden) entfallen hier.
2. anleitung/ZUSATZ_U15.md (Sprechtexte wie ein Trainer am Platz) und anleitung/ZUSATZ_U18.md (Fußballsprache, Prüfen).
3. anleitung/START_U18.md: Hochladen a) bis d), „Aus dem Probelauf“ (gilt alles auch hier).
4. bau/hilfe.py. Sprach-Vorbilder: `python3 werkbank.py lesen UE-300 UE-387 /tmp/claude-0/v<NNN>.json` (say-Texte lesen).
   Technik-Vorbild für ein Aufwärmen mit vielen Figuren: `python3 werkbank.py lesen UE-178 UE-025 /tmp/claude-0/w<NNN>.json`.

## Was ein DFB-Aufwärmen ausmacht (Inhalt jeder Übung)
- Alle gleichzeitig in Bewegung, möglichst jeder mit Ball. Keine Schlangen, kein Warten, niemand scheidet aus.
- In einer Minute erklärt. Startet locker, wird stufenweise schneller, dazwischen lockere Erholung.
- Spiel und Wettkampf (Punkte, Teams), wo es passt.
- Grundform so einfach, dass sie ab U9 klappt. Die zwei Fassungen machen sie schwerer: Fassung 2 ist für die Älteren
  (U15 bis U18+). Im say der Fassung natürlich sagen, z. B. „Und jetzt die zweite Steigerung, für die Älteren: …“.
- Der letzte Eintrag in `organisation` („Wertung/Wechsel: …“) nennt auch die Anpassung fürs Alter (z. B. „Jüngere: größeres
  Feld, mehr Zeit. Ältere: Fassung zwei.“).

## Felder (für alle 32 gleich, sofern unten nichts anderes steht)
- `age_groups`: ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"]
- `altersbereiche`: ["U9-U11", "U12-U14", "U15-U17", "U18+"]
- `focuses`: genau wie unten angegeben, immer mit "Erwärmung" zuerst.
- `duration_minutes`: 15. `kind` wie unten. `players_min`/`players_max` wie unten. `field_size` wie unten (Meter-Regel).
- `"hidden": True, "wartet_auf_ton": True, "access": "abo"`. Kein tags-Feld.
- Genau 2 Fassungen, Label nur "Coaching-Punkt" oder "Steigerung" (unten steht, welche).
- Titel genau wie unten (geprüft: eindeutig, höchstens 32 Zeichen).

## Sprache (zusätzlich zu ZUSATZ_U18.md)
- Die Übungen sind für alle Altersstufen: immer „die Spieler“, nie „die Kinder“. Einfach, warm, nicht kindlich.
- Keine Positionen (es gibt keine): nach Rolle oder Ort benennen („der Ballführende“, „sein Partner“, „der Fänger“,
  „die Roten“, „der Erste in der Gasse“). Nie „Spieler acht“, nie „die Acht“.
- Fangen = berühren („fangen“, nie „abschlagen“). Niemand scheidet aus: das in Text und Ablauf so lösen.
- Erklären wie am Platz, mit Bild im Kopf: was man aufbaut, was alle gleichzeitig machen, was der Trainer ruft, wie es
  schneller wird. Jeder Satz passt zu dem, was im Schritt zu sehen ist.
- Keine Herkunftsangaben (DFB, FIFA) in irgendeinem Feld. Alle Texte sind eigene Texte.

## Tafel
- Viele Spieler: zeige 6 bis 12 Figuren, die übrigen nur im Text („Hier siehst du acht Spieler, es dürfen gern mehr sein.“).
  Reicht der Platz nicht: `"massstab": "gross"`. 3D-Abstand wie gehabt (pruefen meldet es).
- Wenn alle gleichzeitig etwas tun, das gleichzeitig zeigen (mehrere Bewegungen mit gleichem delay im selben Schritt).
- Genau ein Trainer `P("T","c",x,y,"T")` mit zwei Ersatzbällen, am Rand.
- Teams: Einzelspieler ohne Team-Zuordnung als Team Neon zeichnen; bei Paaren Neon gegen Rot; drittes Team Blau ("d").
- Geräte nur, wenn sie im Text stehen, und umgekehrt. Reifen/Inseln = `ring()`, Minihürden = "huerde".
- Grundform 3 bis 6 Schritte. Letzter Grundform-Schritt sagt das Ergebnis (Punkt/Ziel) und wie es weitergeht.

## Prüfen und Hochladen
Genau wie START_U18.md (pruefen 0/0, passbahn 0, blickpruefung 0, zeit plausibel, blatt EINMAL ansehen, grep-Textprüfung aus
ZUSATZ_U18.md, create → $set → lesen → vergleichen 0 Abweichungen, ueNNN.json nach bau/). Zwischendateien in /tmp/claude-0/
mit deinem Code im Namen. Sparsam: kein Video, keine zusätzlichen Bilder außer dem einen Blatt pro Übung.

Rückmeldung: je Übung eine Zeile an `/tmp/claude-0/-home-user-trainingskern/1b229cea-2a17-5087-b4c8-1331df587edd/scratchpad/aufw/zeilen.txt`
anhängen: `UE-NNN | Titel | https://trainingskern.de/einheiten/<id> | Prüfergebnis | Annahmen |`
und je eine runden.js-Zeile an `…/scratchpad/aufw/runden.txt`:
`  "UE-NNN": { ablauf: "…", punkte: "… gibt einen Punkt …" (oder ziel: "…"), wechsel: "…" },`
Nur anhängen (`>>`). An mich nur: Codes, Prüfergebnis in einem Satz, echte Probleme.

Verboten: Tonaufnahme starten, veröffentlichen, git commit/push, Einheiten löschen oder einblenden, andere Einheiten ändern,
BERICHT.md und die App anfassen, Nachrichten an irgendwen.

## Die 32 Übungen

### Dribbling
**UE-493 „Ampel-Dribbling“** · Übungsform · Erwärmung, Dribbling, Koordination · 20 x 20 m · 6-20 Spieler
Jeder dribbelt frei im Feld. Der Trainer ruft Farben: „Grün“ = mit Tempo dribbeln, „Gelb“ = Richtung wechseln (Ball mit der
Sohle zurückziehen und weg), „Rot“ = Ball mit der Sohle stoppen, Fuß drauf, Kopf hoch. Wer bei Rot nicht sofort steht, macht
fünf schnelle Sohlenkontakte und ist wieder dabei. Start locker, die Zurufe kommen immer schneller.
F1 Steigerung: neue Farbe „Blau“ = Übersteiger und in die andere Richtung. F2 Steigerung (Ältere): nur der schwache Fuß; nach
„Rot“ sofort fünf Meter Antritt mit Ball.

**UE-494 „Auf Pfiff den Ball tauschen“** · Übungsform · Erwärmung, Dribbling · 20 x 20 m · 6-20 Spieler
Jeder dribbelt. Auf Pfiff lässt jeder seinen Ball liegen (Sohle drauf, stoppen) und läuft zu einem anderen freien Ball, dribbelt
mit dem weiter. Ziel: Nie zum selben Ball zurück, schnell wieder in Bewegung.
F1 Steigerung: Der Trainer nimmt bei jedem Pfiff einen Ball weg; wer keinen Ball erwischt, holt sich einen beim Trainer
(niemand scheidet aus). F2 Steigerung (Ältere): vor dem Tausch eine Finte am liegenden Ball, Ballübernahme nur mit dem schwachen Fuß.

**UE-495 „Ball auf die Insel“** · Spielform · Erwärmung, Dribbling · 20 x 20 m · 6-16 Spieler
Im Feld liegen Reifen (Inseln), einer weniger als Spieler. Alle dribbeln um die Inseln. Auf Pfiff stoppt jeder seinen Ball
in einem freien Reifen. Wer keine Insel findet, holt sich einen Punkt „Zusatzaufgabe“: einmal ums Feld dribbeln, dann wieder
mitspielen. Wer nie eine Zusatzaufgabe hatte, gewinnt.
F1 Steigerung: Stoppen nur mit der Sohle, dann mit dem Fuß auf dem Ball stehen bleiben. F2 Steigerung (Ältere): zwei Inseln
weniger, Dribbling nur mit Außenseite.

**UE-496 „Durch möglichst viele Tore“** · Übungsform · Erwärmung, Dribbling · 25 x 25 m · 6-20 Spieler
Im Feld stehen acht Hütchentore (2 m breit). Jeder dribbelt in einer Minute durch so viele Tore wie möglich, nie zweimal
hintereinander durch dasselbe. Jeder zählt mit. Dann eine Minute locker, dann die eigene Bestzahl knacken.
F1 Steigerung: Nach jedem Tor eine Drehung um 180 Grad. F2 Steigerung (Ältere): durchs Tor nur mit dem schwachen Fuß, danach
Antritt zum nächsten Tor.

### 1 gegen 1
**UE-497 „Touchdown zu zweit“** · Spielform · Erwärmung, 1 gegen 1, Dribbling · Gassen 10 x 6 m · 4-20 Spieler (Paare)
Paare in Gassen nebeneinander (zeige zwei oder drei Gassen). Der Angreifer (Neon) dribbelt von der Mitte los und will den Ball
auf der Endlinie hinter dem Verteidiger (Rot) stoppen: Touchdown, Punkt. Der Verteidiger steht ihm gegenüber und spiegelt nur,
erst mit halbem Tempo. Nach drei Versuchen Rollen tauschen.
F1 Steigerung: Der Verteidiger darf den Ball spielen. F2 Steigerung (Ältere): Zwei Endlinien links und rechts, der Angreifer
wählt, Täuschung Pflicht.

**UE-498 „Zwanzig Sekunden abschirmen“** · Übungsform · Erwärmung, 1 gegen 1, Dribbling · Quadrate 5 x 5 m · 4-20 Spieler
Paare in kleinen Quadraten. Der Ballführende schirmt den Ball zwanzig Sekunden mit dem Körper ab, der Partner versucht
locker, an den Ball zu kommen (erst halbe Kraft). Hält er ihn zwanzig Sekunden: Punkt. Dann Rollen tauschen.
F1 Coaching-Punkt: Körper zwischen Gegner und Ball, Arm leicht aus, Ball am fernen Fuß. F2 Steigerung (Ältere): volle Kraft,
nach den zwanzig Sekunden ein Antritt aus dem Quadrat.

**UE-499 „Torwechsel im Eins gegen Eins“** · Spielform · Erwärmung, 1 gegen 1 · Felder 12 x 10 m · 4-20 Spieler (Paare)
Paare in kleinen Feldern mit je einem Hütchentor an jeder Seite. Wer den Ball hat, dribbelt durch das Tor des anderen: Punkt.
Erste Runde mit halbem Tempo, dann Dreiviertel, dann volle Kraft. Nach jeder Runde neuer Partner.
F1 Steigerung: Nach einem Punkt bekommt der andere sofort den Ball. F2 Steigerung (Ältere): Tor nur gültig nach Finte; nach
dem Punkt zehn Sekunden Ball halten.

### Passspiel
**UE-500 „Pass durchs Hütchentor“** · Spielform · Erwärmung, Passspiel · 25 x 25 m · 6-20 Spieler (Paare, ein Ball)
Viele Hütchentore im Feld. Paare bewegen sich frei und passen sich den Ball durch ein Tor zu: Punkt. Nie zweimal durch dasselbe
Tor. Welches Paar hat nach zwei Minuten die meisten Punkte?
F1 Steigerung: höchstens zwei Kontakte. F2 Steigerung (Ältere): Ein Paar ohne Ball stellt Tore zu (passiv, nur durch Stellen).

**UE-501 „Ball hin, Ball zurück, weiter“** · Übungsform · Erwärmung, Passspiel, Ballannahme · 20 x 20 m · 8-20 Spieler
Die Hälfte hat einen Ball (Neon), die andere nicht (Rot). Alle bewegen sich. Neon spielt einen freien Roten an, der lässt
prallen, Neon nimmt mit und sucht den nächsten. Nach einer Minute tauschen.
F1 Steigerung: Der Rote nimmt an und behält den Ball, Neon wird zum Anspieler (Rollen wechseln fließend). F2 Steigerung
(Ältere): Der Rote schaut vor dem Pass über die Schulter (Sichtkegel), alles direkt, Pässe mit dem schwachen Fuß.

**UE-502 „Passen nach Farben“** · Übungsform · Erwärmung, Passspiel, Zusammenspiel · 20 x 20 m · 9-18 Spieler
Drei Farben (Neon, Blau, Rot, je drei). Alle bewegen sich, ein Ball läuft immer Neon → Blau → Rot → Neon. Nach dem Pass
sofort neu anbieten.
F1 Steigerung: ein zweiter Ball. F2 Steigerung (Ältere): Auf Zuruf „andersrum“ dreht sich die Reihenfolge, zwei Kontakte.

**UE-503 „Die Raute wandert mit“** · Übungsform · Erwärmung, Passspiel, Zusammenspiel · 40 x 20 m · 8-20 Spieler (Vierer)
Vierergruppen bilden eine Raute und ziehen passend über die ganze Länge, am Ende drehen sie um. Der Ball geht über alle vier.
Zeige zwei Rauten.
F1 Steigerung: zwei Bälle pro Raute. F2 Steigerung (Ältere): direkt spielen, auf Zuruf wird aus der Raute ein Quadrat.

### Ballannahme
**UE-504 „Zuwerfen und sauber annehmen“** · Übungsform · Erwärmung, Ballannahme · Paare, 8 m Abstand · 4-20 Spieler
Paare. Einer wirft den Ball, der andere nimmt an: erst Innenseite, dann Oberschenkel, dann Brust, und spielt flach zurück.
Nach zehn Würfen tauschen.
F1 Steigerung: Annahme an einem Hütchen vorbei in eine Richtung. F2 Steigerung (Ältere): seitlich und höher werfen, direkt
volley zurück in die Hände.

**UE-505 „Hochwerfen und mitnehmen“** · Übungsform · Erwärmung, Ballannahme, Koordination · 20 x 20 m · 6-20 Spieler
Jeder hat einen Ball, dribbelt, wirft ihn sich hoch, nimmt ihn im Laufen mit (Fuß, Oberschenkel) und dribbelt weiter zum
nächsten Hütchen. Eigene Bestleistung: wie oft gelingt es in einer Minute ohne Fehler?
F1 Steigerung: zwei Kontakte in der Luft, dann mitnehmen. F2 Steigerung (Ältere): nach der Annahme sofort Richtungswechsel.

**UE-506 „Erster Kontakt durchs Tor“** · Übungsform · Erwärmung, Ballannahme, Passspiel · 25 x 25 m · 6-20 Spieler (Paare)
Viele Hütchentore. Paare wandern durchs Feld. Der Passgeber spielt so, dass der Partner mit dem ersten Kontakt durch ein Tor
neben sich mitnehmen kann. Gelungen: Punkt. Dann tauschen die Rollen.
F1 Coaching-Punkt: offen stehen, Kopf hoch vor dem Pass, mit dem fernen Fuß annehmen. F2 Steigerung (Ältere): Mitnahme nur
in die Richtung, die der Partner ruft.

**UE-507 „Annehmen im Kreis“** · Übungsform · Erwärmung, Ballannahme, Passspiel · Kreis 15 m · 9-15 Spieler
Außen ein Kreis aus sechs Spielern, drei davon mit Ball. Innen drei Spieler: holen sich einen Pass von außen, nehmen an,
drehen und spielen zu einem Außenspieler ohne Ball. Nach einer Minute tauschen innen und außen.
F1 Steigerung: Annahme nur mit dem Fuß, der weiter vom Passgeber weg ist. F2 Steigerung (Ältere): direkt weiterspielen erlaubt,
vor der Annahme Schulterblick (Sichtkegel).

**UE-515 „Fußballtennis zu zweit“** · Spielform · Erwärmung, Ballannahme, Zusammenspiel · Felder 10 x 6 m · 4-16 Spieler
Zwei gegen zwei, eine Hütchenreihe in der Mitte ist das Netz. Der Ball darf einmal aufspringen, höchstens drei Kontakte im
Team, dann muss er rüber. Fehler gibt einen Punkt für das andere Team. Zeige ein Feld.
F1 Steigerung: kein Aufsetzer mehr erlaubt beim Zuspiel im Team. F2 Steigerung (Ältere): rüber nur mit Kopf oder Volley.

### Zusammenspiel
**UE-508 „Handball mit Kopfballtor“** · Spielform · Erwärmung, Zusammenspiel · 25 x 20 m · 8-16 Spieler
Zwei Teams, zwei Minitore. Gespielt wird mit der Hand: werfen, fangen, höchstens drei Schritte mit Ball. Ein Tor zählt nur
per Kopf oder Volley nach einem Wurf vom Mitspieler. Treffer gibt einen Punkt.
F1 Steigerung: Abwurf nur noch flach (rollen), Tor per Fuß direkt. F2 Steigerung (Ältere): nach dem Fangen höchstens zwei
Sekunden, dann muss der Ball weg.

**UE-509 „Zehn Pässe im Team“** · Spielform · Erwärmung, Zusammenspiel, Passspiel · 20 x 20 m · 8-16 Spieler
Zwei Teams, ein Ball. Wer den Ball hat, spielt ihn sich im Team zu; zehn Pässe hintereinander geben einen Punkt. Am Anfang
verteidigt das andere Team nur durch Stellen und Abfangen, ohne Zweikampf (Aufwärmtempo).
F1 Steigerung: normaler Zweikampf erlaubt. F2 Steigerung (Ältere): höchstens zwei Kontakte, nach dem Punkt bleibt der Ball beim Team.

**UE-510 „Ballfangen ohne Laufen“** · Spielform · Erwärmung, Zusammenspiel, Bewegung · 20 x 20 m · 8-16 Spieler
Drei Fänger (Neon) haben einen Ball in der Hand. Wer den Ball hält, darf nicht laufen, nur werfen. Gefangen ist, wen ein Fänger
mit dem Ball in der Hand berührt. Wer gefangen wird, tauscht mit dem Fänger die Rolle (niemand scheidet aus). Punkt für
jeden Fang.
F1 Steigerung: Fänger werfen nur noch Bodenpässe mit der Hand. F2 Steigerung (Ältere): vier Fänger, kleineres Feld, nach dem
Fangen höchstens zwei Sekunden bis zum nächsten Wurf.

**UE-511 „Das Dreieck zieht mit“** · Übungsform · Erwärmung, Zusammenspiel, Passspiel · 30 x 20 m · 6-18 Spieler (Dreier)
Dreiergruppen ziehen übers Feld und halten mit Pässen immer ein Dreieck: Wer passt, sucht sich sofort einen neuen Platz, damit
wieder ein Dreieck entsteht. Zeige zwei Gruppen.
F1 Steigerung: ein passiver Störer pro zwei Gruppen. F2 Steigerung (Ältere): direkt, der Störer darf abfangen.

### Torschuss
**UE-512 „Den Zielball treffen“** · Spielform · Erwärmung, Torschuss, Passspiel · 25 x 20 m · 8-16 Spieler
In der Mitte liegt ein Zielball. Zwei Teams an den beiden Längsseiten, jeder mit Ball. Alle schießen flach auf den Zielball
und wollen ihn über die Linie des anderen Teams treiben: Punkt. Bälle holt man selbst zurück, dann wieder schießen.
F1 Steigerung: nur mit dem schwachen Fuß. F2 Steigerung (Ältere): Schüsse nur nach einem kurzen Dribbling und aus der Bewegung.

**UE-513 „Einschießen durchs Partnertor“** · Übungsform · Erwärmung, Torschuss, Passspiel · Paare, 8 bis 16 m · 4-20 Spieler
Paare stehen sich gegenüber, vor jedem ein Hütchentor (zwei Meter breit). Flach und genau durch das Tor des Partners schießen,
der nimmt an und schießt zurück. Treffer = Punkt. Alle zwei Minuten wächst der Abstand: acht, zwölf, sechzehn Meter.
F1 Steigerung: mit Spann statt Innenseite. F2 Steigerung (Ältere): direkt zurück, ohne Annahme.

**UE-514 „Auf Zuruf ins richtige Tor“** · Spielform · Erwärmung, Torschuss, Dribbling · 25 x 25 m · 6-16 Spieler
Vier Minitore, eins an jeder Seite, nummeriert eins bis vier. Alle dribbeln in der Mitte. Der Trainer ruft eine Zahl, alle
schießen so schnell wie möglich in dieses Tor. Wer trifft, holt sich einen Punkt. Ball holen, weiter dribbeln.
F1 Steigerung: Zwei Zahlen: in eines der beiden. F2 Steigerung (Ältere): Zahl gerufen = genau dieses Tor NICHT, eines der anderen.

### Verteidigen
**UE-516 „Spiegeln im Abwehrstand“** · Übungsform · Erwärmung, Verteidigen, 1 gegen 1 · Gassen 5 m breit · 4-20 Spieler (Paare)
Paare zwischen zwei Hütchen. Der Angreifer bewegt sich seitlich hin und her, der Verteidiger spiegelt im Abwehrstand: seitlich,
leicht in den Knien, Füße nicht kreuzen. Dreißig Sekunden, dann tauschen.
F1 Steigerung: Der Angreifer dribbelt mit Ball. F2 Steigerung (Ältere): Auf Pfiff sprintet der Angreifer zur Linie, der
Verteidiger fängt ihn vorher (fangen = berühren).

**UE-517 „Die Tore bewachen“** · Spielform · Erwärmung, Verteidigen, Dribbling · 25 x 25 m · 8-20 Spieler
Sechs Hütchentore. Drei Wächter (Rot, ohne Ball) dürfen sich in jedes Tor stellen, der Rest (Neon) dribbelt und will durch
freie Tore. Jedes Tor gibt einen Punkt. Nach einer Minute wechseln die Wächter.
F1 Steigerung: Wächter dürfen den Ball wegspitzeln. F2 Steigerung (Ältere): Nur Tore mit dem schwachen Fuß zählen, ein Wächter mehr.

**UE-518 „Kettenfangen“** · Spielform · Erwärmung, Verteidigen, Bewegung · 20 x 20 m · 8-20 Spieler
Ein Fänger. Wen er fängt (berührt), der fasst ihn an der Hand: Sie bilden eine Kette und fangen gemeinsam. Bei vier teilt sich
die Kette in zwei Paare. Wer zuletzt übrig ist, ist der neue Fänger. Die Kette muss zusammenarbeiten und Wege zustellen.
F1 Steigerung: Die Läufer dribbeln mit Ball. F2 Steigerung (Ältere): kleineres Feld, Läufer mit Ball, gefangen ist auch, wer den
Ball verliert.

**UE-519 „Lenken statt grätschen“** · Übungsform · Erwärmung, Verteidigen · 15 x 15 m · 6-12 Spieler
Vier von Team Neon passen sich im Quadrat den Ball zu und bewegen sich. Zwei Rote laufen locker an und lenken den Ball mit
einem Bogen nach außen, ohne Zweikampf. Nach sechs Pässen wechseln zwei Neue rein.
F1 Steigerung: Die Roten dürfen abfangen. F2 Steigerung (Ältere): ein dritter Roter, der absichert.

### Umschalten
**UE-520 „Farbe rufen, Fänger wechseln“** · Spielform · Erwärmung, Umschalten, Dribbling · 20 x 20 m · 8-20 Spieler
Team Neon und Team Rot dribbeln gemischt. Der Trainer ruft eine Farbe: Dieses Team lässt die Bälle liegen und fängt die
anderen, die mit Ball fliehen. Zehn Sekunden. Jeder Fang gibt einen Punkt. Dann holt jeder seinen Ball und es geht weiter.
F1 Steigerung: Die Fliehenden müssen über eine Linie dribbeln, dann sind sie sicher. F2 Steigerung (Ältere): fünf Sekunden,
kleineres Feld.

**UE-521 „Tag und Nacht mit Ball“** · Spielform · Erwärmung, Umschalten, Schnelligkeit · 20 x 15 m · 6-20 Spieler (Paare)
Paare an der Mittellinie gegenüber, zwei Meter Abstand, jeder mit Ball. Der Trainer ruft „Neon“ oder „Rot“: Das gerufene Team
dribbelt hinter seine Linie, das andere lässt den Ball liegen und will fangen. Fang = Punkt. Zeige drei Paare.
F1 Steigerung: Start aus anderen Haltungen (sitzend, Rücken zum Partner). F2 Steigerung (Ältere): Die Fänger dribbeln auch mit Ball.

**UE-522 „Auf Pfiff ins andere Feld“** · Spielform · Erwärmung, Umschalten, Zusammenspiel · 2 Felder je 15 x 15 m · 8-12 Spieler
Zwei Felder nebeneinander. In Feld A hält Team Neon (vier) den Ball gegen zwei Rote. Auf Pfiff spielt der Trainer einen neuen
Ball in Feld B: Alle sprinten rüber, es geht dort sofort weiter. Acht Pässe = Punkt.
F1 Steigerung: Auf Pfiff wechseln auch die Rollen (andere zwei verteidigen). F2 Steigerung (Ältere): höchstens zwei Kontakte.

### Verletzungsschutz (Koordination, vor allem für Ältere)
**UE-523 „Sprungparcours mit Ball“** · Übungsform · Erwärmung, Koordination, Passspiel · 3 Gassen je 15 m · 6-18 Spieler
Drei Gassen nebeneinander, in jeder vier Minihürden und am Ende ein Partner mit Ball. Beidbeinig über die Hürden, weich landen,
Knie über dem Fuß, dann Pass vom Partner annehmen und zurückspielen, locker zurück. Pro Gasse zwei bis drei Spieler,
kaum Wartezeit.
F1 Steigerung: seitlich über die Hürden. F2 Steigerung (Ältere): einbeinig springen, nach der Annahme fünf Meter Antritt.

**UE-524 „Auf einem Bein passen“** · Übungsform · Erwärmung, Koordination, Ballannahme · Paare, 6 m · 4-20 Spieler
Paare. Beide stehen auf einem Bein. Der Partner wirft, der andere spielt mit der Innenseite zurück in die Hände, ohne das
Standbein abzusetzen. Zehn Würfe, dann Bein wechseln, dann Rollen.
F1 Steigerung: flacher Pass statt Wurf, Annahme und Rückpass auf einem Bein. F2 Steigerung (Ältere): Vor jedem Pass eine
kleine einbeinige Kniebeuge.
