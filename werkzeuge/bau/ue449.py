import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 49-P7 (U18+, Woche 17 Phase 3). Feld 25 x 40 Yards = 23 x 37 m, gerundet 25 x 35 m.
# LANGES FELD QUER (Vorbild ue317.py): PDF (Tor oben) um 90 Grad im Uhrzeigersinn gedreht, nicht gespiegelt: Tor rechts,
# Start links. Feld x 12-86, y 4-51 (in der Länge etwas mehr gestreckt als in der Breite). Nur die Längen-Maßlinie unten.
# Großes Tor mit neutralem Torwart (k1, TW). Drei Dummys wie im PDF: einer am Zehner, je einer an den beiden Spitzen.
# Nummern passend zur Sprache: PDF 8 = der Achter (Start mit Ball), 10 = der Zehner (Doppelpass), 9 = der Neuner (startet in
# die Tiefe und schließt ab), PDF 17 -> 11, im Text „die zweite Spitze“ bzw. „sein Sturmpartner“ (nie „der Elfer“).
# Wartende: zwei von vier auf der Tafel (14, 15 hinter der Startlinie), der Rest nur im Text. Ein Trainer statt zwei, an der
# Seite nahe dem Start (spielt nicht mit).
# Ablauf nach PDF, Ton und Video (0:05-0:51): Doppelpass am ersten Dummy, Pass in die zweite Spitze, die sich vom Dummy
# abdrückt und kurz kommt, Steilpass in den Lauf des Neuners hinter seinen Dummy, Abschluss. Danach rückt jeder eine Station
# weiter. Seitenwechsel nur im Text. Eine Wertung gibt es nicht (Passmuster), im letzten Schritt das Ziel und wer dran ist.
# Fassungen: Key Coaching Point (Arm einsetzen, abdrücken, Timing des Laufs) als Coaching-Punkt, Progression (diagonaler
# Pass auf den Neuner, Doppelpass zwischen den Spitzen um den Dummy) als Steigerung.
# Sichtkegel: Ton „the strike partner must scan“ -> nach der Regel bekommt der Passgeber den Kegel (die zweite Spitze vor
# dem Steilpass); „Head up to see GK's position before finishing“ -> der Neuner vor dem Abschluss.
# Kein Zweikampf (nur Dummys). Keine Dublette: UE-100 (49-P3, Slalom und Doppelpass), UE-441, UE-396.
FX0, FX1, FY0, FY1 = 12, 86, 4, 51
MY = (FY0 + FY1) / 2
T = P("T", "c", 22, 55.3, "T")
ERSATZ = [B("s1", 25.5, 55.8), B("s2", 28, 55.8)]
POS = {"k1": (83, 27.5), "n11": (58, 36), "n9": (49, 18.5), "n10": (30, 22.5), "n8": (12.5, 31),
       "n14": (4, 21), "n15": (4, 41)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i[0] == "k" else P(i, "a", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p):
    x, y = POS[p] if isinstance(p, str) else p
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
TORE = [{"x": FX1, "y": MY, "side": "right", "size": "gross"}]
CONES = [C(12, 26.5), C(63, 35.5, shape="dummy"), C(55, 19.5, shape="dummy"), C(34, 27.5, shape="dummy")]
DIMS = dims(FX0, FX1, FY0, FY1, "35 m", "25 m")[:1]  # rechts steht das Tor, die Breite steht in field_size
SET = (24.5, 33)      # dort nimmt der Achter die Ablage an
KURZ = (47, 36)       # dort kommt die zweite Spitze kurz
TIEF = (64.5, 18)     # dort bekommt der Neuner den Steilpass
TW = [82, 26.5]       # Blick zum Torwart
ECK = [86, 23.5]      # Abschluss ins kurze Eck
def steil():
    return [mv("n9", [50, 12], delay=0.8), mv("n9", list(TIEF), after=True), bl("n11", list(TIEF), delay=4.0), ps("b1", fu(TIEF), after=True)]

u = {"title": "Sturmduo spielt sich frei", "code": "UE-449", "kind": "Übungsform",
 "focuses": ["Zusammenspiel", "Passspiel", "Torschuss"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 8, "players_max": 12,
 "field_size": "25 x 35 m",
 "description": "Ein Passmuster für die beiden Spitzen. Nach einem Doppelpass im Mittelfeld kommt die zweite Spitze kurz und lässt sich anspielen, der Neuner läuft hinter seinen Dummy und bekommt den Steilpass. Dann geht es aufs große Tor mit Torwart. Trainiert werden Abdrücken vom Gegner, das Timing der Läufe und der Abschluss.",
 "organisation": ["Aufbauen: Ein Feld von 35 mal 25 Metern mit einem großen Tor und Torwart an einem Ende. Ein Dummy steht im Mittelfeld, zwei Dummys weiter vorn versetzt, je einer für jede Spitze. Ein Hütchen markiert den Start.",
  "Verteilen: Der Achter steht mit Ball am Start, der Zehner am ersten Dummy. Vorn stehen der Neuner und die zweite Spitze vor ihren Dummys. Die anderen warten mit Bällen hinter dem Start, der Trainer steht an der Seite.",
  "Ablauf: Doppelpass zwischen Achter und Zehner. Die zweite Spitze drückt sich vom Dummy ab, kommt kurz und wird angespielt. Sie spielt direkt steil in den Lauf des Neuners hinter seinen Dummy, und der Neuner schließt ab.",
  "Wechsel: Nach jeder Aktion rückt jeder eine Station weiter, vom Start zum Zehner, dann zur zweiten Spitze und zum Neuner. Der Neuner stellt sich hinten wieder an. Ab und zu die Seite wechseln."],
 "organisation_show": ORG,
 "coaching_points": ["Arm rein, abdrücken, kurz kommen", "Mit ein oder zwei Kontakten spielen", "Erst starten, wenn der Ball kommt", "Kopf hoch, wo steht der Torwart?"],
 "materials": ["1 großes Tor", "3 Dummys", "1 Hütchen", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Sturmduo spielt sich frei. Zwei Mittelfeldspieler, zwei Spitzen und ein Torwart. Einer der beiden Stürmer kommt kurz, der andere geht in die Tiefe. Die Dummys spielen die Verteidiger.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n8"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Doppelpass am ersten Dummy", "Der Achter spielt flach auf den Zehner am ersten Dummy und geht sofort nach. Der Zehner lässt direkt prallen, genau in seinen Lauf.",
     ps("b1", fu("n10"), delay=0.4), mv("n8", list(SET), delay=2.0), ps("b1", fu(SET), delay=4.6)),
   S("Zweite Spitze drückt ab und kommt kurz", "Vorn arbeitet die zweite Spitze. Erst mit dem Arm an den Dummy, als wäre es der Verteidiger. Dann drückt sie sich ab und kommt kurz. Der Achter spielt ihr den Ball flach in den Fuß.",
     mv("n11", [60.5, 36], delay=1.6), mv("n11", list(KURZ), after=True), ps("b1", fu(KURZ), delay=7.6)),
   S("Steil in den Lauf des Neuners", "Jetzt geht der Neuner vom Dummy weg und startet in seinen Rücken. Die zweite Spitze schaut kurz hoch und spielt direkt in den Lauf.",
     *steil()),
   S("Kopf hoch, Abschluss ins kurze Eck", "Vor dem Abschluss hebt der Neuner den Kopf. Wo steht der Torwart? Dann flach ins kurze Eck. Danach rückt jeder eine Station weiter, und der Nächste startet mit dem Ball.",
     bl("n9", TW, delay=0.3), ps("b1", ECK, after=True))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Die zweite Spitze nimmt den Arm, und der Neuner startet erst, wenn der Ball kommt.", "Abdrücken und starten",
    "Die zweite Spitze geht erst ganz an den Verteidiger ran und spürt ihn mit dem Arm. Dann ein kurzer, harter Stoß ab, und sie hat den Meter für die Annahme. Der Neuner läuft nicht zu früh. Er startet, wenn der Ball zur zweiten Spitze unterwegs ist, und läuft so, dass er nicht im Abseits stünde.",
    sp(n8=(21, 34)), [B("b1", *fu((21, 34)))] + ERSATZ,
    [S("Arm an den Dummy, dann abdrücken", "Die zweite Spitze geht an den Dummy und spürt ihn mit dem Arm. Kurzer Druck, dann stößt sie sich ab und kommt kurz. Jetzt kommt der Ball.",
       mv("n11", [60.5, 36], delay=0.6), mv("n11", list(KURZ), after=True), ps("b1", fu(KURZ), delay=5.4)),
     S("Neuner startet, wenn der Ball kommt", "Der Neuner hat gewartet. Erst jetzt geht er vom Dummy weg und läuft in den Raum dahinter. Die zweite Spitze schaut hoch und spielt in den Lauf.",
       *steil()),
     S("Kopf hoch, Abschluss", "Der Neuner nimmt mit dem ersten Kontakt mit. Kopf hoch, kurz zum Torwart schauen, und flach ins kurze Eck.",
       bl("n9", TW, delay=1.4), ps("b1", ECK, after=True))]),
  V("Steigerung", "Und jetzt die Steigerung: Der Achter spielt diagonal auf den Neuner, und die Spitzen spielen einen Doppelpass.", "Direkt zwischen den Spitzen",
    "Nach dem Doppelpass im Mittelfeld geht der Ball diesmal diagonal auf den Neuner. Der spielt direkt seinen Sturmpartner an und läuft um seinen Dummy herum in die Tiefe. Der Ball kommt sofort zurück. So wird das Spiel schneller, und die beiden Spitzen müssen sich blind verstehen.",
    sp(n11=(53, 37)), [B("b1", *fu("n8"))] + ERSATZ,
    [S("Doppelpass, dann diagonal auf den Neuner", "Wieder beginnt alles mit dem Doppelpass am ersten Dummy. Der Achter nimmt den Ball mit und spielt diesmal sofort diagonal auf den Neuner.",
       ps("b1", fu("n10"), delay=0.4), mv("n8", [27, 40], delay=1.6), ps("b1", fu((27, 40)), delay=3.8), ps("b1", fu("n9"), after=True)),
     S("Doppelpass zwischen den Spitzen", "Sein Sturmpartner steht etwas tiefer. Der Neuner spielt ihn direkt an und läuft sofort weiter, um den Dummy herum. Der Ball kommt mit dem ersten Kontakt zurück in seinen Lauf.",
       ps("b1", fu((53, 37)), delay=0.4), mv("n9", [52, 12], delay=1.4), mv("n9", [69, 22], after=True), ps("b1", fu((69, 22)), delay=5.0)),
     S("Kopf hoch, Abschluss", "Kopf hoch, kurz zum Torwart schauen, und flach ins kurze Eck. Danach rückt wieder jeder eine Station weiter.",
       bl("n9", TW, delay=0.3), ps("b1", ECK, after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
