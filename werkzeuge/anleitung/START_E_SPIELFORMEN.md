# Start für Helfer: 11 neue Spielformen für die E-Jugend (UE-525 bis UE-535), Stand 11.12.2026

Norman braucht für die E-Jugend (U9-U11) mehr echte Spielformen im DFB-Sinn. Vorlage ist nur die Struktur aus öffentlichen
Lehrunterlagen eines Landesverbands; es gibt KEINE Rohdaten. Du baust nach der Beschreibung unten, alle Texte sind eigene Texte.
Arbeitsverzeichnis: /home/user/trainingskern/werkzeuge.

## Zuerst lesen (in dieser Reihenfolge)
1. anleitung/AUFTRAG.md (Ablauf, Prüfwerkzeuge, Tafel-Regeln). Die Schritte mit import/, szene, vorgaben, Dubletten und
   Schritt 5c (einblenden) entfallen.
2. anleitung/ZUSATZ_U15.md (Sprechtexte wie ein Trainer am Platz) und anleitung/ZUSATZ_U18.md (Fußballsprache, Prüfen).
3. anleitung/START_U18.md: Hochladen a) bis d) und „Aus dem Probelauf“ (gilt alles auch hier).
4. bau/hilfe.py. Technik-Vorbilder: UE-009 per `python3 werkbank.py lesen UE-009 /tmp/claude-0/x<NNN>.json` (3 gegen 3 auf vier Tore), bau/ue514.py (viele Figuren gleichzeitig),
   bau/ue354.py (Zonen, drei Teams), bau/ue317.py (langes Feld quer). Sprach-Vorbilder:
   `python3 werkbank.py lesen UE-497 UE-499 UE-514 /tmp/claude-0/v<NNN>.json` (say-Texte lesen).

## Was eine Spielform hier ausmacht (Inhalt jeder Übung)
- Echte Spielform: alle spielen gleichzeitig, es gibt Gegner und ein Ziel (Tore, Linien), die Spieler entscheiden selbst.
  Keine Schlangen, kein Warten, niemand scheidet aus (wer kurz raus muss, kommt nach klarer Regel sofort zurück).
- In einer Minute erklärt. Die Grundform klappt ab U9. Die zwei Fassungen machen sie schwerer oder setzen einen Schwerpunkt.
- Der letzte Eintrag in `organisation` („Wertung/Wechsel: …“) nennt auch die Anpassung (z. B. „Jüngere: größeres Feld.
  Stärkere: Fassung zwei.“).

## Felder (für alle 11 gleich, sofern unten nichts anderes steht)
- `age_groups`: ["F-Jugend", "E-Jugend", "D-Jugend"]; `altersbereiche`: ["U9-U11"]
- `kind`: "Spielform". `focuses` genau wie unten. `duration_minutes`: 15. `players_min`/`players_max` und `field_size` wie unten.
- `"hidden": True, "wartet_auf_ton": True, "access": "abo"`. Kein tags-Feld.
- Genau 2 Fassungen, Label nur "Coaching-Punkt" oder "Steigerung" (unten steht, welche). Fassungstitel höchstens 28 Zeichen.
- Titel genau wie unten (geprüft: eindeutig, höchstens 32 Zeichen).
- description 3-4 Sätze, organisation genau 4 Einträge, genau 4 coaching_points, materials passend zur Tafel.

## Funino-Grundfeld (für UE-530 bis UE-534)
- Feld 25 x 20 m HOCHKANT (25 m Länge von oben nach unten, 20 m Breite). Je zwei Minitore an der oberen und an der unteren
  Grundlinie, nahe den Ecken (etwa ein Viertel der Breite vom Pfosten zur Seitenlinie). Kein Torwart.
- Vor jeder Grundlinie eine Schusszone von 6 m Tiefe als gestrichelte Linie quer übers Feld. Ein Tor zählt nur, wenn aus der
  Schusszone geschossen wird. Ausball: der Gegner dribbelt ein (kein Einwurf).
- 3 gegen 3: Team Neon greift die beiden Tore oben an, Team Rot die beiden unten (sofern unten nichts anderes steht).
- Im Text heißt die Form beim ersten Mal „Funino, also drei gegen drei auf vier Minitore“, danach einfach „Funino“.

## NEU: Zonen bemaßen (Norman, 11.12.2026)
Zonen, die für die Regel wichtig sind (Schusszone, Endzone, Mittelzone, Ruhezone), bekommen zusätzlich zu den zwei Feld-Maßlinien
(`dims()` aus hilfe.py: Länge unten, Breite rechts) EINE eigene Maßlinie mit ihrer Tiefe, z. B. „6 m“:
- Liegt die Zone quer übers Feld (Grenze waagrecht): senkrechte Maßlinie LINKS außen neben dem Feld (x etwa Feldrand minus 5),
  genau von der Grundlinie bis zur Zonenlinie. Bei zwei gleichen Zonen BEIDE bemaßen (Norman, 11.12.2026).
- Liegt die Zone längs (Grenze senkrecht, z. B. Mittelzone im langen Feld quer): waagrechte Maßlinie OBEN über dem Feld
  (y etwa Feldrand minus 2,5), genau über die Zone.
- Die Zonenlinie muss metergenau liegen (6 m von 25 m Länge = 24 % der Feldlänge auf der Tafel).
- Maßlinien dürfen keine Figur, kein Tor und keine andere Maßlinie berühren; der Trainer und seine Ersatzbälle stehen
  dann unten links oder rechts, nicht neben der Zonen-Maßlinie. `pruefen` meldet Berührungen mit Spielern; Tore selbst prüfen.
- Oben über dem Feld nur, wenn keine Figur direkt unter der Zahl steht (in 3D verdeckt sie sonst die Zahl).
- Mehrere Teilmaße in einer Reihe müssen zusammen genau das Gesamtmaß ergeben (0,5-m-Schritte, z. B. 6,5 + 7 + 6,5 m bei 20 m).
- Nur echte Zonen bemaßen: das Spielfeld zwischen zwei Endzonen bekommt KEIN eigenes Maß (es ist keine Zone).
- Zwei waagrechte Maßlinien übereinander mindestens 5 Einheiten auseinander, wenn die Zahlen übereinander liegen
  (sonst laufen sie in 3D ineinander). Lieber das kurze Maß innen an den Feldrand oder versetzt neben die Gesamtzahl.

## Sprache (zusätzlich zu ZUSATZ_U18.md)
- „die Spieler“, nicht „die Kinder“. Einfach, warm, nicht kindlich. Keine Positionen: nach Rolle oder Ort benennen („der
  Ballführende“, „sein Partner“, „der Verteidiger“, „der Rote unten links“, „das dritte Team“). Nie „Spieler acht“.
- Keine Herkunftsangaben (Verband, DFB) in irgendeinem Feld.
- Jeder Satz passt zu dem, was im Schritt zu sehen ist. Letzter Grundform-Schritt sagt das Ergebnis und wie es weitergeht.
- „Funino“ ist ein Fachwort, das Trainer kennen; es darf in Titel und Text stehen.

## Tafel
- Genau ein Trainer `P("T","c",x,y,"T")` mit zwei Ersatzbällen, am Rand. Bei vielen Spielern zeige alle, die spielen
  (Funino: alle sechs), mit `"massstab": "gross"`, wenn der Platz sonst nicht reicht.
- Teams: Neon "a", Rot "b", Blau "d", Pink "e". Minitore: `{"x":…,"y":…,"side":"top"|"bottom"|"left"|"right"}`.
- Stangentor = zwei `C(x, y, shape="stange")`. Hütchentor = zwei Hütchen. Hütchenfarben nur "orange" oder "neon".
- Bälle am Rand (Balldepot) als Bälle zeichnen, wenn der Text sie nennt.
- Grundform 3 bis 5 Schritte. Wenn alle gleichzeitig spielen, mehrere Bewegungen parallel zeigen (gleiche delay).
- Zweikampf mit `abnehmen()`/`spitzeln()` wie in ZUSATZ_U18.md.

## Prüfen und Hochladen
Genau wie START_U18.md: pruefen 0/0, passbahn 0, blickpruefung 0, `node zeit.mjs` plausibel, Blatt EINMAL ansehen
(`python3 werkbank.py blatt ueNNN.json`, dann ueNNN-blatt.png), grep-Textprüfung aus ZUSATZ_U18.md, create → $set → lesen →
vergleichen 0 Abweichungen, ueNNN.json nach bau/, Bauskript bau/ueNNN.py. Zwischendateien in /tmp/claude-0/ mit deinem Code
im Namen. Sparsam: kein Video, keine zusätzlichen Bilder außer dem einen Blatt pro Übung.

Rückmeldung: je Übung eine Zeile an `/tmp/claude-0/-home-user-trainingskern/1b229cea-2a17-5087-b4c8-1331df587edd/scratchpad/espf/zeilen.txt`
anhängen: `UE-NNN | Titel | https://trainingskern.de/einheiten/<id> | Prüfergebnis | Annahmen |`
und je eine runden.js-Zeile an `…/scratchpad/espf/runden.txt`:
`  "UE-NNN": { ablauf: "…", punkte: "… gibt einen Punkt …" (oder ziel: "…"), wechsel: "…" },`
Nur anhängen (`>>`). An mich nur: Codes, Prüfergebnis in einem Satz, echte Probleme.

Verboten: Tonaufnahme starten, veröffentlichen, git commit/push, Einheiten löschen oder einblenden, andere Einheiten ändern,
Trainingspläne ändern, BERICHT.md, CLAUDE.md und die App anfassen, Nachrichten an irgendwen.

## Die 11 Spielformen

**UE-525 „Alle Duelle in einem Feld“** · 1 gegen 1, Dribbling, Umschalten · 25 x 20 m · 4-16 Spieler (Paare)
Feld hochkant, je zwei Minitore oben und unten. Alle Paare spielen GLEICHZEITIG im selben Feld 1 gegen 1, jeder nur gegen
seinen festen Partner. Team Neon greift die Tore oben an, Team Rot die Tore unten. Weil alle Duelle durcheinanderlaufen, muss
jeder den Kopf heben. Geht der Ball ins Aus oder ins Tor, holt sich der andere des Paares sofort einen neuen Ball von den Bällen
am Seitenrand und greift an. Jeder Treffer gibt einen Punkt. Nach einer Minute neuer Partner. Zeige drei Paare.
F1 Steigerung „Über Kreuz“: Neon greift das Tor oben links und unten rechts an, Rot oben rechts und unten links (Tore mit
neonfarbenen bzw. orangen Hütchen markieren). F2 Steigerung: Alle vier Tore sind offen, und wer trifft, bleibt am Ball und
greift sofort ein anderes Tor an.

**UE-526 „Einer gegen zwei vom Balldepot“** · Dribbling, 1 gegen 1, Umschalten · 20 x 20 m · 3-12 Spieler (Dreier)
Ein Feld je Dreiergruppe (zeige eins, „hier siehst du ein Feld, bei mehr Spielern baust du weitere daneben“). In der Mitte ein
Balldepot (vier, fünf Bälle in einem kleinen Hütchenkreis), oben und unten je zwei Minitore, davor je eine Schusszone von
5 m (gestrichelt, bemaßen). Ein Angreifer (Neon) holt sich einen Ball aus dem Depot und dribbelt auf eine Seite seiner Wahl;
auf jeder Seite wartet ein Verteidiger (Rot) in seiner Hälfte. Ein Tor aus der Schusszone gibt einen Punkt. Erobert ein
Verteidiger den Ball, hat er fünf Sekunden für ein Kontertor auf der anderen Seite: auch das gibt einen Punkt. Danach sofort
der nächste Ball aus dem Depot. Nach vier Angriffen wechselt der Angreifer (Rollen rotieren, keiner wartet).
F1 Steigerung: Beide Verteidiger dürfen überall verteidigen (echtes eins gegen zwei). F2 Steigerung: Der Angreifer hat nur
acht Sekunden vom Depot bis zum Abschluss.

**UE-527 „Vier Dribbeltore, 4 gegen 4“** · Dribbling, 1 gegen 1, Zusammenspiel · 25 x 25 m · 8-10 Spieler
4 gegen 4 ohne Torwart. Im Feld stehen vier Stangentore (je 4 m breit), eins nahe jeder Seite, schräg versetzt. Beide Teams
dürfen durch jedes Tor dribbeln, aus beiden Richtungen. Ein Punkt zählt nur per Dribbling durchs Tor, nicht per Pass. Danach
bleibt das Team am Ball und sucht das nächste Tor, aber nie zweimal hintereinander dasselbe.
F1 Steigerung: Wer vor dem Durchdribbeln eine Finte macht, holt zwei Punkte. F2 Steigerung: Erst drei Pässe im Team, dann darf
gedribbelt werden.

**UE-528 „Erst Hütchentor, dann Minitor“** · Dribbling, Passspiel, Zusammenspiel · 20 x 20 m · 6-8 Spieler
3 gegen 3 auf vier Minitore (zwei oben, zwei unten; Neon greift oben an, Rot unten). In der Mitte des Feldes stehen vier kleine
Hütchentore. Die Minitore sind erst „offen“, wenn das Team am Ball durch ein Hütchentor gedribbelt oder gepasst hat (beim Pass
muss ein Mitspieler hinter dem Tor annehmen). Dann gibt ein Treffer einen Punkt. Nach jedem Ballverlust beginnt es von vorn.
F1 Steigerung: Zwei verschiedene Hütchentore vor dem Abschluss: der Treffer zählt doppelt. F2 Steigerung: Nur ein Pass durchs
Hütchentor öffnet die Tore, Dribbeln reicht nicht.

**UE-529 „Doppeltes 2 gegen 2“** · Dribbling, Passspiel, 1 gegen 1 · 20 x 20 m · 8 Spieler (vier Paare)
Zwei Spiele gleichzeitig in einem Feld: Neon gegen Rot und Blau gegen Pink, jeweils 2 gegen 2, jedes Spiel mit eigenem Ball.
Im Feld stehen vier Hütchentore (2 m breit), die allen gehören. Ein Punkt: durch ein Hütchentor dribbeln ODER durch ein Tor
passen, und der Mitspieler nimmt dahinter an. Danach geht es zum nächsten Tor weiter. Wer kollidiert, muss Kopf hoch spielen.
Nach zwei Minuten neue Gegner (Neon gegen Blau, Rot gegen Pink).
F1 Steigerung: Nur noch Passtore zählen. F2 Steigerung: Nie zweimal hintereinander durch dasselbe Tor.

**UE-530 „Funino über Kreuz“** · Zusammenspiel, Torschuss, Umschalten · 25 x 20 m · 6-8 Spieler
Funino-Grundfeld, 3 gegen 3. Jedes Team greift zwei DIAGONAL gegenüberliegende Tore an und verteidigt die anderen zwei:
Neon trifft ins Tor oben links und unten rechts (neonfarbene Hütchen daneben), Rot oben rechts und unten links (orange
Hütchen). Tore nur aus der Schusszone. Treffer gibt einen Punkt, danach dribbelt das andere Team von seinem Tor aus an.
F1 Steigerung: Alle vier Tore zählen für beide Teams, nur nicht das Tor, in das zuletzt getroffen wurde. F2 Steigerung: Nach
einem Treffer bleibt das Team am Ball und greift sofort die beiden anderen Tore an.

**UE-531 „Funino mit umgedrehten Toren“** · Dribbling, Torschuss, Zusammenspiel · 25 x 20 m · 6-8 Spieler
Funino-Grundfeld, 3 gegen 3, aber die vier Minitore stehen AUF der Schusszonenlinie und zeigen mit der Öffnung zur Grundlinie.
Wer treffen will, muss also hinter das Tor dribbeln oder einen Mitspieler hinter dem Tor anspielen. Treffer gibt einen Punkt.
Ausball: der Gegner dribbelt ein.
F1 Steigerung: Treffer mit dem ersten Kontakt nach einem Pass zählen doppelt. F2 Steigerung: Jedes Team greift nur noch zwei
diagonal gegenüberliegende Tore an.

**UE-532 „Wer trifft, macht Pause“** · Zusammenspiel, Umschalten, Verteidigen · 25 x 20 m · 6-8 Spieler
Funino, 3 gegen 3. Wer ein Tor schießt, geht sofort hinter die eigene Grundlinie und wartet dort: Sein Team spielt in
Unterzahl. Trifft das andere Team, darf er wieder rein, und dafür geht der Torschütze des anderen Teams raus. Treffer gibt
einen Punkt. So muss die Mannschaft in Führung lernen, auch zu zweit gegen drei gut zu verteidigen. Zeige auf der Tafel einen
Treffer, den Gang hinter die Grundlinie und das Spiel zwei gegen drei.
F1 Steigerung: Tore in Unterzahl zählen doppelt. F2 Steigerung: 4 gegen 4 auf demselben Feld.

**UE-533 „Konter vom Rand“** · Umschalten, Dribbling, Zusammenspiel · 25 x 20 m · 6-8 Spieler
Funino, 3 gegen 3. Rund ums Feld liegen viele Bälle. Fällt ein Tor, holt sich ein Spieler des Teams, das den Gegentreffer
bekommen hat, sofort irgendeinen Ball vom Rand und dribbelt ins Feld: Konter. Die Torschützen müssen sofort umschalten und
verteidigen. Treffer gibt einen Punkt. Ausball: der Gegner dribbelt einen Ball vom Rand ein.
F1 Steigerung: Wer einen Ball ins Aus spielt, holt ihn selbst zurück und legt ihn an den Rand, sein Team spielt so lange in
Unterzahl. F2 Coaching-Punkt: Nach dem eigenen Treffer sofort zurück und die Mitte zumachen, nicht jubeln und stehen bleiben.

**UE-534 „Hilf im Nachbarfeld“** · Umschalten, Verteidigen, Zusammenspiel · 2 Felder je 20 x 20 m (zusammen 40 x 20 m, langes
Feld QUER mit zwei Feldern nebeneinander) · 12 Spieler
Zwei Funino-Felder nebeneinander, eine Linie dazwischen (Minitore je Feld an den langen Seiten oben und unten; keine
Schusszonen, damit die Tafel lesbar bleibt). Zwei Teams zu sechst, je drei in jedem Feld: 3 gegen 3 in beiden Feldern. Jeder
darf JEDERZEIT ins Nachbarfeld wechseln, um dort beim Angreifen oder Verteidigen zu helfen: Dann ist dort Überzahl und im
eigenen Feld Unterzahl. Treffer gibt einen Punkt, die Punkte beider Felder zählen zusammen. Zeige alle zwölf mit
`"massstab": "gross"` und einen Wechsel ins Nachbarfeld.
F1 Steigerung: Wechseln nur, wenn das eigene Team im eigenen Feld nicht am Ball ist. F2 Steigerung: Ein Tor von einem Spieler,
der gerade gewechselt hat, zählt doppelt.

**UE-535 „Drei Teams, eine Ruhezone“** · Umschalten, Zusammenspiel, Verteidigen · 35 x 20 m (langes Feld QUER) · 9 Spieler
Drei Teams zu dritt (Neon, Rot, Blau). Feld quer, in der Mitte eine Ruhezone von 6 m (gestrichelt, bemaßen, OBEN über dem
Feld). Links und rechts je zwei Minitore auf der kurzen Seite. Neon startet mit Ball in der Ruhezone und greift eine Seite an,
die dort von Rot verteidigt wird; Blau wartet in der anderen Hälfte. In der Ruhezone darf niemand angegriffen werden. Trifft
Neon, gibt das einen Punkt, Neon holt einen neuen Ball und greift sofort die andere Seite an (gegen Blau). Erobert Rot den
Ball, muss Rot erst in die Ruhezone kommen und greift dann die andere Seite an, Neon versucht das vorher zu verhindern und
verteidigt danach diese Hälfte.
F1 Coaching-Punkt: Nach dem Ballgewinn sofort raus aus dem Gedränge und in die Ruhezone. F2 Steigerung: In der Ruhezone darf
ein Team höchstens drei Sekunden bleiben.
