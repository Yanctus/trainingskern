import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 23-P4 (U18+, Woche 9 Phase 2). 40 x 30 Yards = 37 x 27 m (gerundet 35 x 25 m), die lange Seite liegt wie im PDF quer,
# gespielt wird nach oben auf drei Minitore. Feld füllt die Tafel wie bei ue300.py (x 11-87, y 4-51).
# Ein Team (PDF dunkelblau -> Team Neon), vier Dummys wie im PDF (dort rot, im Video gelb) als shape "dummy".
# NUMMERN NEU, damit sie zur Fußballsprache passen (4-3-3): PDF 5 -> 5 (Innenverteidiger), 22 -> 3 und 2 -> 2
# (Außenverteidiger), 16 -> 6 (Sechser), 17 -> 8 (Achter, halblinks), 21 -> 10 (Zehner, halbrechts), 10 -> 9 (Neuner).
# Der Innenverteidiger steht wie im PDF auf der Grundlinie, hier knapp darunter (3D-Abstand zum Sechser).
# Im PDF stehen Sechser und Neuner genau vor ihrem Dummy. Hier steht der Dummy des Sechsers halblinks vor ihm und der
# Neuner links neben seinem Dummy, sonst verdecken die Figuren in 3D ihre Dummys.
# Dummys von Achter und Zehner stehen wie im Video auf Höhe der Bahnlinien (im PDF direkt über den Spielern), damit der
# Pass des Außenverteidigers sichtbar zwischen zwei Dummys durchgeht und der Laufweg nach innen frei bleibt.
# Ein Trainer statt zwei, unten an der Seitenlinie. Wartende zweite Gruppe (Video: zwei Gruppen) nur im Text.
# Grundform nach PDF, Ton und Video (0:00-0:10): 5 -> 2 -> 9 (durch die Lücke) -> Ablage auf 10 -> Minitor Mitte,
# dann dasselbe über links (5 -> 3 -> 9 -> 8). Die drei Bahnlinien zeichnet das PDF schon in der Grundform; hier kommen sie
# erst in der zweiten Steigerung dazu, weil sie erst dort eine Regel sind (Ton 0:28: „we progress by splitting the area“).
# Die äußeren Minitore stehen im Original für die Flügelstürmer (Video „through ball for winger“): im Text erklärt und in
# beiden Steigerungen bespielt.
# Fassung 1 = PDF Progression 1 (zwei Bälle gleichzeitig, der Sechser spielt mit beiden Seiten). Im Original kreuzen sich
# die zwei Eröffnungspässe (Trainer nach links, Innenverteidiger nach rechts); hier spielt jeder auf seine Seite.
# Die genaue Folge ist im Original frei („be creative“); gebaut nach dem Video (0:10-0:27): links Ablage des Sechsers auf
# den Achter, rechts Zehner -> Sechser -> steil. Annahme: Der Achter schließt ins linke Minitor ab, der Neuner in die Mitte.
# Fassung 2 = PDF Progression 2 und Key Coaching Point (vier Bahnen; Sechser und Neuner nie in derselben Mittelbahn;
# Außenverteidiger, Achter und Zehner bleiben außen). Stellung wie im PDF: Sechser rechts, Neuner links, Diagonalpass
# vom rechten Außenverteidiger. Annahme für den Abschluss: Ablage nach außen, Achter spielt ins linke Minitor.
# Die dritte Variante aus dem Video (0:50, ohne Minitore, zwei Zielspieler an der Grundlinie) ist nicht gebaut.
# Keine Wertung im Original: Ziel statt Punkte.
# Sichtkegel: Grundform und Fassung 2 ohne (Text, Ton und Video geprüft). Fassung 1: PDF „maintaining awareness of
# passing combinations and movements“; im Video nicht eingezeichnet. Nach der Sichtkegel-Regel (nur wer danach selbst
# passt, nie der Empfänger, der woanders hinschaut) liegt der Kegel beim Zehner mit dem zweiten Ball: Er schaut, ob der
# Sechser links fertig ist und rüberkommt, erst dann spielt er ihn an.
# Zweikampf: keiner (kein Gegner, nur Dummys).
# Keine Dublette: UE-371 (Passfolge um vier Dummys) hat eine andere Aufstellung, keine Minitore und eine andere Folge.
FX0, FX1, FY0, FY1 = 11, 87, 4, 51
BL, BM, BR = 30, 49, 68  # Bahnlinien (nur Fassung 2)
T = P("T", "c", 62, 55.3, "T")
ERSATZ = [B("s1", 58.5, 55.8), B("s2", 56, 55.8)]  # links vom Trainer: in Fassung 1 spielt er nach rechts
POS = {"n5": (49, 53.5), "n3": (15, 44), "n2": (83, 44), "n6": (49, 38), "n8": (26, 32), "n10": (72, 32), "n9": (45, 21.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = POS[i_or_x] if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
BAHNEN = [line(x, FY0, x, FY1) for x in (BL, BM, BR)]
TORE = [{"x": 20.5, "y": 8, "side": "top"}, {"x": 49, "y": FY0, "side": "top"}, {"x": 77.5, "y": 8, "side": "top"}]
CONES = [C(BL, 27, shape="dummy"), C(44.5, 33.5, shape="dummy"), C(BR, 27, shape="dummy"), C(49.5, 16.5, shape="dummy"),
         C(13, 48), C(85, 48)]
DIMS = dims(FX0, FX1, FY0, FY1, "35 m", "25 m", rx=93)
TOR_M, TOR_L = [49, 2.6], [20.5, 6.6]  # Ball im mittleren / im linken Minitor
N9R, N9L = (54.5, 25), (43.5, 25)      # der Neuner kommt entgegen, rechts bzw. links vom Dummy
N10I, N8I = (61, 29.5), (37, 29.5)     # Zehner / Achter rücken nach innen nach
B2 = B("b2", 45, 55)                   # der nächste Ball liegt neben dem Innenverteidiger

u = {"title": "Durch die Abwehr zum Neuner", "code": "UE-434", "kind": "Übungsform",
 "focuses": ["Passspiel", "Zusammenspiel", "Torschuss"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 7, "players_max": 14,
 "field_size": "35 x 25 m",
 "description": "Eine Passfolge aus dem Vier-drei-drei mit vier Dummys als Gegner. Der Innenverteidiger eröffnet auf einen Außenverteidiger, und der spielt flach durch die Lücke zwischen zwei Dummys auf den Neuner. Der Neuner lässt klatschen, der nachrückende Mittelfeldspieler schiebt mit der Innenseite ins Minitor ein. Danach läuft der nächste Ball über die andere Seite.",
 "organisation": ["Aufbauen: Ein Feld von 35 mal 25 Metern, die lange Seite ist die Grundlinie. Oben stehen drei Minitore, eins in der Mitte und je eins außen. Vier Dummys stehen als Gegner im Feld, zwei Hütchen markieren die Plätze der Außenverteidiger.",
  "Verteilen: Unten in der Mitte steht der Innenverteidiger mit den Bällen, an den Hütchen die beiden Außenverteidiger. Davor der Sechser, halblinks der Achter, halbrechts der Zehner und vorn der Neuner, jeder an einem Dummy. Eine zweite Gruppe wartet und löst ab. Der Trainer steht mit Bällen am Rand.",
  "Ablauf: Der Innenverteidiger eröffnet auf einen Außenverteidiger. Der spielt flach zwischen zwei Dummys durch auf den Neuner. Der Neuner legt ab, und der Zehner oder der Achter schiebt ins mittlere Minitor ein. Ein flacher Pass in ein äußeres Minitor steht für den Steckpass auf den Flügel.",
  "Wechsel: Punkte gibt es keine. Nach jedem Abschluss gehen alle zurück an ihre Dummys, und der nächste Ball läuft über die andere Seite. Nach ein paar Minuten tauschen die Gruppen, später auch die Positionen."],
 "organisation_show": ORG,
 "coaching_points": ["Scharf und flach durch die Lücke", "Erst vom Dummy lösen, dann den Ball fordern", "Ablage mit einem Kontakt, genau in den Lauf", "Mit der Innenseite einschieben, links wie rechts"],
 "materials": ["3 Minitore", "4 Dummys", "2 Hütchen", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Durch die Abwehr zum Neuner. Eine Passfolge aus dem Vier-drei-drei, die vier Dummys sind die Gegner. Der Außenverteidiger spielt flach durch die Lücke auf den Neuner. Der lässt klatschen, und der Mann aus dem Mittelfeld schiebt ins Minitor ein.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n5")), B2] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Eröffnung auf den Außenverteidiger", "Der Innenverteidiger hat hinten den Ball. Er eröffnet flach nach rechts auf den Außenverteidiger. Vorn löst sich der Neuner schon von seinem Dummy.",
     ps("b1", fu("n2"), delay=3.0), mv("n9", list(N9R), delay=6.0)),
   S("Flach durch die Lücke zum Neuner", "Jetzt der Pass durch die Abwehr. Scharf und flach zwischen den zwei Dummys durch, genau in den Fuß vom Neuner. Der Zehner rückt schon nach.",
     ps("b1", fu(*N9R), delay=2.2), mv("n10", list(N10I), delay=6.2)),
   S("Ablage und rein ins Minitor", "Der Neuner lässt mit einem Kontakt klatschen. Der Zehner läuft in den Ball und schiebt ihn mit der Innenseite flach ins mittlere Minitor.",
     ps("b1", fu(*N10I), delay=1.2), ps("b1", TOR_M, delay=5.6)),
   S("Neuer Ball, jetzt über links", "Alle gehen zurück an ihre Dummys. Der Innenverteidiger nimmt den nächsten Ball, und der geht nach links raus auf den anderen Außenverteidiger.",
     mv("n9", list(POS["n9"]), delay=0.4), mv("n10", list(POS["n10"]), delay=0.4), ps("b2", fu("n3"), delay=5.6)),
   S("Gleiche Folge, der Achter schiebt ein", "Dieselbe Folge auf der anderen Seite. Steil durch die Lücke auf den Neuner, Ablage, und diesmal schiebt der Achter ein. Punkte gibt's keine, hier zählt der saubere Ablauf. Der nächste Ball geht wieder nach rechts.",
     mv("n9", list(N9L), delay=1.4), ps("b2", fu(*N9L), delay=2.8), mv("n8", list(N8I), delay=3.6),
     ps("b2", fu(*N8I), delay=5.2), ps("b2", TOR_M, delay=6.8))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Zwei Bälle laufen gleichzeitig, und der Sechser spielt mit beiden Seiten.", "Zwei Bälle, ein Sechser",
    "Jetzt laufen zwei Bälle zur selben Zeit. Der Innenverteidiger eröffnet nach links, der Trainer nach rechts. Der Sechser spielt erst links mit, dann rechts. Dafür braucht er den Kopf oben. Er muss wissen, wo der zweite Ball gerade ist, sonst kreuzen sich Pässe und Laufwege.",
    sp(), [B("b1", *fu("n5")), B("b2", 62.6, 55.9)] + ERSATZ,
    [S("Zwei Bälle zur selben Zeit", "Der Innenverteidiger spielt nach links raus, der Trainer im selben Moment nach rechts. Beide Außenverteidiger nehmen offen an. Der Sechser bietet sich links an.",
       ps("b1", fu("n3"), delay=1.0), ps("b2", fu("n2"), delay=1.4), mv("n6", [41, 40], delay=7.4)),
     S("Links über den Sechser zum Achter", "Links spielt der Außenverteidiger den Sechser an, und der legt mit einem Kontakt ab auf den Achter. Rechts geht der zweite Ball zur selben Zeit weiter zum Zehner.",
       ps("b1", fu(41, 40), delay=1.4), ps("b1", fu("n8"), delay=4.2), ps("b2", fu("n10"), delay=7.2)),
     S("Kopf hoch: Ist der Sechser frei?", "Der Zehner nimmt den Kopf hoch. Ist der Sechser schon frei? Der kommt gerade rüber, und erst jetzt spielt ihn der Zehner an. Links steckt der Achter durch ins äußere Minitor, das ist der Pass auf den Flügel.",
       bl("n10", fu(58, 40), dauer=3.6, delay=0.6), mv("n6", [58, 40], delay=3.4), ps("b2", fu(58, 40), after=True),
       ps("b1", TOR_L, delay=7.6)),
     S("Steil auf den Neuner, Abschluss", "Vorn löst sich der Neuner vom Dummy. Der Sechser spielt steil, der Neuner dreht auf und schiebt ins mittlere Minitor ein. Beide Bälle sind durch. Alle gehen zurück, und die nächsten zwei Bälle kommen.",
       mv("n9", list(N9R), delay=0.4), ps("b2", fu(*N9R), delay=2.6), drehen("n9", TOR_M, gegen=True, delay=4.2), ps("b2", TOR_M, after=True),
       mv("n6", list(POS["n6"]), delay=9.0), mv("n9", list(POS["n9"]), delay=9.0))]),
  V("Steigerung", "Und jetzt die zweite Steigerung: Vier Bahnen, und Sechser und Neuner stehen nie in derselben.", "Sechser rechts, Neuner links",
    "Drei Linien teilen das Feld der Länge nach in vier Bahnen. Außenverteidiger, Achter und Zehner bleiben in ihrer äußeren Bahn. Sechser und Neuner dürfen in beide Mittelbahnen, aber nie in dieselbe. Zieht der Sechser nach rechts, muss der Neuner links anspielbar sein, und umgekehrt. So löst die eine Bewegung die andere aus.",
    sp(), [B("b1", *fu("n5")), B2] + ERSATZ,
    [S("Sechser rechts, also Neuner links", "Der Ball geht nach rechts zum Außenverteidiger. Der Sechser zieht in die rechte Mittelbahn. Das ist das Zeichen für den Neuner, er geht in die linke.",
       ps("b1", fu("n2"), delay=0.6), mv("n6", [58, 40], delay=3.4), mv("n9", [38, 24.5], delay=6.8)),
     S("Diagonal durch die Abwehr", "Jetzt der lange Ball diagonal durch die Abwehr. Flach an den Dummys vorbei, in den Fuß vom Neuner. Der Achter schiebt in seiner Bahn schon nach vorn.",
       ps("b1", fu(38, 24.5), delay=1.6), mv("n8", [25, 21], delay=6.0)),
     S("Raus zum Achter, Steckpass", "Der Neuner legt nach außen ab auf den Achter. Der spielt flach ins linke Minitor, das ist der Steckpass auf den Flügel. Beim nächsten Ball tauschen die beiden. Sechser links, Neuner rechts.",
       ps("b1", fu(25, 21), delay=0.8), ps("b1", TOR_L, delay=3.4),
       mv("n6", list(POS["n6"]), delay=8.0), mv("n9", list(POS["n9"]), delay=8.0), mv("n8", list(POS["n8"]), delay=8.2))],
    lines=LINES + BAHNEN)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
