import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# UE-506, Aufwärmen (neu nach Beschreibung, kein Original). 25 x 25 m, quadratisch 48 x 48 Einheiten (x 26-74, y 5-53).
# Drei Paare (Passgeber Neon, Annehmer Rot), sechs Hütchentore (etwa 2 m breit). Trainer rechts am Rand.
# Sichtkegel nur im Coaching-Punkt: Der Rote steht offen, schaut erst zum Tor, dann zum Passgeber (Bereit zur Annahme), dann nimmt er mit.
def F(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
TORE = [(52, 12), (50, 30), (46, 46), (66, 20), (34, 30), (66, 46)]
def tor(x, y, n): return [C(x, y - 2, id=f"k{n}"), C(x, y + 2, id=f"k{n + 1}")]
CONES = [c for i, (x, y) in enumerate(TORE) for c in tor(x, y, 2 * i + 1)]
T = P("T", "c", 84, 12, "T")
ERSATZ = [B("s1", 87.5, 13), B("s2", 90, 13)]
START = {"n2": (30, 26), "r3": (40, 10), "n4": (70, 44), "r5": (60, 24), "n6": (28, 48), "r7": (40, 51)}
VOR = {"n2": (34, 22), "r3": (46, 12), "n4": (68, 38), "r5": (56, 30), "n6": (28, 40), "r7": (40, 46)}  # kurz vor dem Pass
def sp(pos): return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in pos.items()] + [T]
def baelle(pos): return [B("b" + i[1:], *F(pos[i])) for i in ("n2", "n4", "n6")] + ERSATZ
PAARE = [("n2", "r3", "b2", (58, 12)), ("n4", "r5", "b4", (44, 30)), ("n6", "r7", "b6", (52, 46))]  # Passgeber, Annehmer, Ball, Ziel hinter dem Tor

u = {"title": "Erster Kontakt durchs Tor", "code": "UE-506", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Ballannahme", "Passspiel"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 6, "players_max": 20,
 "field_size": "25 x 25 m",
 "description": "Paare wandern mit einem Ball durchs Feld, in dem viele kleine Hütchentore stehen. Der Partner stellt sich neben ein Tor, und der Pass kommt so, dass er den Ball mit dem ersten Kontakt durch das Tor mitnehmen kann. Gelingt das, gibt es einen Punkt für das Paar. Danach tauschen die Rollen, und es geht zum nächsten Tor.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 25 Metern, darin viele kleine Hütchentore, jedes etwa zwei Meter breit.",
  "Verteilen: Paare mit je einem Ball, hier drei Paare. Der Neon-Spieler passt, sein roter Partner nimmt an. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Der Rote stellt sich neben ein freies Tor. Der Neon-Spieler passt so, dass der erste Kontakt den Ball durch das Tor mitnimmt. Dann tauschen die Rollen, und das Paar sucht sich das nächste Tor.",
  "Wertung: Jede gelungene Mitnahme durchs Tor gibt einen Punkt für das Paar. Welches Paar hat nach zwei Minuten die meisten? Jüngere: breitere Tore, zwei Kontakte erlaubt. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Offen stehen, Ball und Tor im Blick", "Kopf hoch vor dem Pass", "Mit dem fernen Fuß annehmen", "Der erste Kontakt geht schon in die neue Richtung"],
 "materials": ["12 Hütchen für sechs Tore", "1 Ball pro Paar", "Ersatzbälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Erster Kontakt durchs Tor. Zu zweit, ein Ball, viele kleine Tore. Der Pass kommt, und schon der erste Kontakt nimmt den Ball durchs Tor mit.",
 "board": {"lines": [rect(26, 5, 48, 48)], "goals": [], "cones": CONES, "players": sp(START), "balls": baelle(START),
  "steps": [
   S("Paare wandern, jeder sucht ein Tor",
     "Hier siehst du drei Paare, es dürfen gern mehr sein. Im Feld stehen viele kleine Hütchentore. Der Rote stellt sich neben ein freies Tor, sein Partner dribbelt in Position.",
     dr("n2", "b2", list(VOR["n2"])), mv("r3", list(VOR["r3"]), delay=0.1), dr("n4", "b4", list(VOR["n4"]), delay=0.2),
     mv("r5", list(VOR["r5"]), delay=0.1), dr("n6", "b6", list(VOR["n6"]), delay=0.15), mv("r7", list(VOR["r7"]), delay=0.2)),
   S("Erster Kontakt durchs Tor",
     "Jetzt kommt der Pass, genau in den Fuß. Mit dem ersten Kontakt nimmt der Rote den Ball durch das Tor neben sich mit.",
     *[m for k, (a, b, ball, ziel) in enumerate(PAARE) for m in (ps(ball, F(VOR[b]), delay=round(0.2 * k, 2)), dr(b, ball, list(ziel), after=True))]),
   S("Punkt, dann tauschen die Rollen",
     "Durchs Tor mitgenommen, das gibt einen Punkt für das Paar. Dann tauschen die Rollen. Der Neon-Spieler sucht sich das nächste freie Tor, und sein Partner passt.",
     mv("n2", [60, 20]), mv("n4", [60, 46], delay=0.15), mv("n6", [28, 30], delay=0.3))],
  "dims": dims(26, 74, 5, 53, "25 m", "25 m", rx=20)},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Offen stehen, Kopf hoch vor dem Pass, und mit dem fernen Fuß annehmen.",
    "Offen stehen, ferner Fuß",
    "Der Annehmer steht seitlich, so sieht er den Ball und das Tor gleichzeitig. Kurz bevor der Pass kommt, geht der Kopf hoch: Ist das Tor frei? Angenommen wird mit dem Fuß, der weiter vom Ball weg ist. So geht der erste Kontakt schon in die neue Richtung.",
    sp(VOR), baelle(VOR),
    [S("Offen stehen, den Ball kommen sehen",
       "Der Rote steht seitlich, so sieht er Ball und Tor. Kurz schaut er zum Tor, dann zum Passgeber. Jetzt kommt der Pass.",
       *[m for k, (a, b, ball, ziel) in enumerate(PAARE) for m in (bl(b, list(VOR[a]), von=list(TORE[k]), dauer=1.3, delay=round(0.2 * k, 2)), ps(ball, F(VOR[b]), after=True))]),
     S("Mit dem fernen Fuß durchs Tor",
       "Angenommen wird mit dem Fuß, der weiter vom Ball weg ist. So geht der erste Kontakt gleich durch das Tor hindurch.",
       *[dr(b, ball, list(ziel), delay=round(0.2 * k, 2)) for k, (a, b, ball, ziel) in enumerate(PAARE)])]),
  V("Steigerung", "Und jetzt die Steigerung, für die Älteren: Die Richtung der Mitnahme ruft der Partner.",
    "Richtung auf Zuruf",
    "Neben dem Annehmer stehen jetzt zwei Tore, eins auf jeder Seite. Kurz vor der Annahme ruft der Passgeber links oder rechts. Nur die Mitnahme durch das gerufene Tor gibt einen Punkt. So muss der Annehmer bis zuletzt offen bleiben.",
    sp(VOR), baelle(VOR),
    [S("Pass, und der Partner ruft",
       "Der Pass ist unterwegs, und kurz vor der Annahme ruft der Neon-Spieler die Richtung. Links oder rechts.",
       *[ps(ball, F(VOR[b]), delay=round(0.2 * k, 2)) for k, (a, b, ball, ziel) in enumerate(PAARE)]),
     S("Mitnahme in die gerufene Richtung",
       "Genau dorthin geht der erste Kontakt, durch das gerufene Tor. Nur dann gibt's den Punkt.",
       dr("r3", "b2", [34, 12]), dr("r5", "b4", [67, 25], delay=0.2), dr("r7", "b6", [52, 46], delay=0.4))],
    cones=CONES + tor(40, 12, 13) + tor(62, 27, 15))]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
