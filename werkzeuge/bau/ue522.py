import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Neues Aufwärmen (Auftrag START_AUFWAERMEN.md, kein Original). Zwei Felder je 15 x 15 m nebeneinander, zusammen 30 x 15 m,
# LANGES FELD QUER (x 10-90, y 8-48; 2,67 Einheiten je Meter waagrecht, senkrecht 40 Einheiten für 15 m, fast gleich).
# Vier von Team Neon gegen zwei Rote. Trainer unten an der Grenze der Felder mit dem nächsten Ball und zwei Ersatzbällen.
# Kein Sichtkegel (kein Scannen im Text). Kein Zweikampf. Fassung 1: Rollentausch gezeigt über die Laufwege (Rote nach außen,
# zwei von Neon in die Mitte), die Farben bleiben.
T = P("T", "c", 54, 55, "T")
NEU = B("b2", 57.5, 55.6)
ERSATZ = [B("s1", 60.5, 55.6), B("s2", 63.5, 55.6)]
POS = {"n1": (16, 14), "n2": (43, 11), "n3": (44, 42), "n4": (16, 45), "r11": (25, 30), "r12": (34, 26)}
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sp(): return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in POS.items()] + [T]
BAELLE = [B("b1", *fu(*POS["n1"])), NEU] + ERSATZ
LINES = [rect(10, 8, 40, 40), rect(50, 8, 40, 40)]
CONES = [C(10, 8), C(50, 8), C(90, 8), C(10, 48), C(50, 48), C(90, 48)]
DIMS = [{"x1": 10, "y1": 58.6, "x2": 90, "y2": 58.6, "text": "30 m"}, {"x1": 96, "y1": 8, "x2": 96, "y2": 48, "text": "15 m"}]
# Ziele im zweiten Feld
B_POS = {"n1": (58, 14), "n2": (84, 12), "n3": (84, 42), "n4": (58, 44), "r11": (66, 26), "r12": (75, 32)}
def rueber(pos, delay=1.8):
    return [mv(i, list(pos[i]), delay=delay) for i in pos]

u = {"title": "Auf Pfiff ins andere Feld", "code": "UE-522", "kind": "Spielform",
 "focuses": ["Erwärmung", "Umschalten", "Zusammenspiel"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 8, "players_max": 12,
 "field_size": "2 Felder je 15 x 15 m",
 "description": "Zwei Felder liegen nebeneinander. Im ersten Feld halten vier von Team Neon den Ball gegen zwei Rote. Auf Pfiff spielt der Trainer einen neuen Ball ins andere Feld, alle sprinten hinüber, und dort geht es sofort weiter. Acht Pässe hintereinander geben einen Punkt.",
 "organisation": ["Aufbauen: Zwei Felder von je 15 mal 15 Metern direkt nebeneinander, die Ecken mit Hütchen markiert.",
  "Verteilen: Vier von Team Neon und zwei Rote im ersten Feld, ein Ball. Der Trainer steht an der Grenze der beiden Felder mit vielen Bällen. Bei mehr Spielern wird es fünf gegen drei bis acht gegen vier.",
  "Ablauf: Neon passt, die Roten jagen den Ball. Auf Pfiff spielt der Trainer einen neuen Ball ins andere Feld. Alle sprinten hinüber, und es geht ohne Pause weiter. Der alte Ball bleibt liegen.",
  "Wertung/Wechsel: Acht Pässe hintereinander geben einen Punkt für Team Neon. Nach zwei Minuten verteidigen zwei andere. Jüngere: sechs Pässe reichen, fünf gegen zwei. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Auf Pfiff sofort los, nicht zuschauen", "Drüben schnell breit machen", "Der erste Pass im neuen Feld sitzt", "Rote: sofort auf den neuen Ball"],
 "materials": ["6 Hütchen", "Viele Bälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Auf Pfiff ins andere Feld. Vier gegen zwei auf Ballhalten, und auf Pfiff geht es mit einem neuen Ball sofort im Feld daneben weiter.",
 "board": {"lines": LINES, "cones": CONES, "goals": [], "players": sp(), "balls": BAELLE,
  "steps": [
   S("Erstes Feld: vier gegen zwei", "Im ersten Feld hält Team Neon den Ball, vier gegen zwei Rote. Jeder Pass wird laut gezählt.",
     ps("b1", fu(*POS["n2"]), delay=0.6), mv("r12", [38, 18], after=True), ps("b1", fu(*POS["n3"]), after=True)),
   S("Pfiff: neuer Ball, alle rüber", "Pfiff! Der Trainer spielt einen neuen Ball ins andere Feld. Alle lassen den alten Ball liegen und sprinten rüber.",
     *rueber(B_POS, delay=1.8), ps("b2", fu(*B_POS["n4"]), delay=2.6)),
   S("Sofort weiter: acht Pässe, Punkt", "Drüben geht's ohne Pause weiter. Schafft Neon acht Pässe hintereinander, gibt das einen Punkt. Beim nächsten Pfiff geht's zurück ins erste Feld.",
     ps("b2", fu(*B_POS["n1"]), delay=0.4), mv("r11", [63, 20], delay=1.4), ps("b2", fu(*B_POS["n2"]), after=True))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Auf Pfiff wechseln auch die Rollen.", "Pfiff: auch Rollen tauschen",
    "Beim Pfiff ändert sich mehr als das Feld. Die beiden Roten spielen drüben mit, zwei von Neon gehen in die Mitte und verteidigen. Jeder muss auf dem Weg hinüber schon wissen, welche Aufgabe er gleich hat.",
    sp(), BAELLE,
    [S("Pfiff: rüber und Rollen tauschen", "Pfiff! Der neue Ball kommt ins andere Feld. Die Roten laufen nach außen und spielen jetzt mit. Zwei von Neon gehen in die Mitte.",
       mv("r11", [58, 14], delay=1.8), mv("r12", [84, 42], delay=1.8), mv("n2", [84, 12], delay=1.8), mv("n3", [58, 44], delay=1.8),
       mv("n1", [68, 28], delay=4.4), mv("n4", [76, 24], delay=4.4), ps("b2", fu(58, 44), delay=3.0)),
     S("Die neuen Verteidiger jagen", "Jetzt jagen die zwei von Neon den Ball. Die anderen spielen sich frei. Acht Pässe in Folge, und das gibt wieder einen Punkt.",
       ps("b2", fu(58, 14), delay=0.4), mv("n1", [63, 20], delay=1.0), ps("b2", fu(84, 12), after=True))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Höchstens zwei Kontakte.", "Höchstens zwei Kontakte",
    "Jeder darf den Ball nur noch zweimal berühren: annehmen und abspielen. Auch nach dem Wechsel ins andere Feld gilt das ab dem ersten Ball. Neon muss sich früher anbieten, damit der Pass sofort kommen kann.",
    sp(), BAELLE,
    [S("Annehmen, abspielen, fertig", "Ein Kontakt zum Annehmen, einer zum Abspielen. Mehr ist nicht erlaubt.",
       ps("b1", fu(*POS["n2"]), delay=0.4), dr("n2", "b1", [43, 16], after=True), ps("b1", fu(*POS["n3"]), after=True)),
     S("Pfiff: drüben auch zwei Kontakte", "Pfiff, alle rüber. Der neue Ball kommt, und auch hier geht's mit zwei Kontakten weiter.",
       *rueber(B_POS, delay=0.8), ps("b2", fu(*B_POS["n4"]), delay=1.6), ps("b2", fu(*B_POS["n1"]), after=True))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
