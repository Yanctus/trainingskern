import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 85-P10 (U18+, Woche 37 Phase 1). Spielaufbau im 4-2-3-1: Viererkette plus Doppelsechs gegen ein 2-3-1 auf 40 x 30
# Yards (37 x 27 m, gerundet 35 x 25 m) mit sechs Minitoren, drei auf jeder Grundlinie. Lage wie im PDF (Neon baut von
# unten nach oben auf), nichts gedreht oder gespiegelt: Feld x 16-79, y 4-51. Die zwei gepunkteten Querlinien des
# Originals haben keine erklärte Aufgabe und sind weggelassen.
# Teams: Aufbau (PDF pink, Video rot) = Team Neon. Nummern passend zur Sprache: im Original tragen die Innenverteidiger
# 5 und 6 und die Mittelfeldspieler 4 und 8; hier Innenverteidiger 5 (links) und 4 (rechts, im PDF die 6), Sechser 6
# (im PDF die 4) und Achter 8, Außenverteidiger 3 und 2. Verteidiger (PDF navy, Video blau) = Team Rot, plus zehn:
# Neuner 19, dahinter 17, Zehner 20, 21, ganz vorn 18 und 16 (im Text „die beiden roten Sechser“). Ein Trainer statt
# zwei, unten links neben dem Feld. Positionen auf ein Raster gelegt (3D-Abstand), Reihen wie im PDF.
# Ablauf Grundform nach PDF-Skizze: rechter Innenverteidiger -> Außenverteidiger -> Achter -> diagonal zurück auf den
# linken Innenverteidiger -> steil zwischen die Linien auf den Sechser -> durchstecken auf den Linksaußenverteidiger,
# Abschluss ins Minitor. Wertung aus dem Original (Rot muss nach Ballgewinn in drei Pässen abschließen), dazu je Treffer
# ein Punkt (ergänzt).
# Fassungen: Key Coaching Point 1 (Abpraller im Mittelfeld auf den anderen Innenverteidiger, dann raus auf den freien
# Außenverteidiger) und Ton 0:32-0:44 / Video („full back midfielder 1-2 combo“: Doppelpass von Außenverteidiger und Achter
# um den roten Flügel herum). Key Coaching Point 2 (Direktpässe unter Druck) und Rotationen nur in den coaching_points.
# Sichtkegel: Original „Awareness of space in behind the defensive lines - Scanning“ -> Annehmen und Aufdrehen beim
# Sechser in der Grundform; in Fassung 1 schaut der Sechser zum Passgeber und schwenkt vor dem Direktpass zum anderen
# Innenverteidiger. Kein Zweikampf ausgespielt. Keine Dublette: UE-452 (84-P7, Aufbau zu dritt), UE-429, UE-430, UE-464
# sind andere Formen.
FX0, FX1, FY0, FY1 = 16, 79, 4, 51
T = P("T", "c", 10, 55.3, "T")
ERSATZ = [B("s1", 13.5, 55.8), B("s2", 16, 55.8)]
POS = {"r18": (38, 10), "r16": (58, 10), "r17": (26.5, 26), "n6": (36, 27.5), "r20": (45, 26), "n8": (60, 27.5),
       "r21": (69.5, 26), "n3": (18, 36), "n2": (78, 37), "n5": (34, 44), "r19": (47, 44), "n4": (60, 44)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, y=None):
    x, y = (POS[p] if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def kurz(von, nach, l=20):
    dx, dy = nach[0] - von[0], nach[1] - von[1]; f = min(1, l / (dx * dx + dy * dy) ** 0.5)
    return [round(von[0] + dx * f, 1), round(von[1] + dy * f, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
TORE = [{"x": x, "y": FY0, "side": "top"} for x in (24, 47.5, 71)] + [{"x": x, "y": FY1, "side": "bottom"} for x in (24, 47.5, 71)]
DIMS = dims(FX0, FX1, FY0, FY1, "35 m", "25 m")
R21a = (74, 30)        # der rote Flügel geht auf den Außenverteidiger
R20a = (52, 27)        # der rote Zehner schiebt zum Ball
R19a = (54, 41.5)      # der rote Neuner schiebt mit
N3a = (22, 13)         # dort bekommt der linke Außenverteidiger den Ball hinter dem Roten
# Fassung 1: Abpraller im Mittelfeld
R19b = (40, 41.5)
N2b = (78, 22)
# Fassung 2: Doppelpass außen
R21c = (75, 31)
N8c = (66, 36)
N2c = (78.5, 20)
N2d = (73, 9)

u = {"title": "Aufbau auf sechs Minitore", "code": "UE-481", "kind": "Spielform",
 "focuses": ["Passspiel", "Zusammenspiel", "Ballannahme"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 12, "players_max": 12,
 "field_size": "35 x 25 m",
 "description": "Spielaufbau im Vier-zwei-drei-eins. Team Neon baut mit Viererkette und Doppelsechs gegen sechs Rote auf, die wie im Vier-zwei-drei-eins stehen. Neon lässt den Ball geduldig laufen, zieht Rot auf eine Seite und spielt dann steil zwischen die Linien. Ziel sind drei Minitore vorn, erobert Rot den Ball, muss es nach spätestens drei Pässen in eines der drei Minitore hinten treffen.",
 "organisation": ["Aufbauen: Ein Feld von 35 mal 25 Metern. Auf jeder Grundlinie stehen drei Minitore.",
  "Verteilen: Team Neon mit zwei Innenverteidigern, zwei Außenverteidigern, Sechser und Achter. Team Rot mit einem Neuner vorn, dahinter drei Spielern und zwei Sechsern. Der Trainer steht mit Bällen neben dem Feld.",
  "Ablauf: Neon beginnt hinten und spielt sich geduldig durch die Reihen von Rot. Rot steht kompakt, schiebt mit dem Ball und presst, wenn es passt.",
  "Wertung: Jeder Treffer in ein Minitor vorn gibt einen Punkt für Team Neon. Erobert Rot den Ball und trifft nach spätestens drei Pässen, gibt das einen Punkt für Team Rot. Nach jedem Treffer und jedem Aus beginnt Neon wieder hinten."],
 "organisation_show": ORG,
 "coaching_points": ["Kopf hoch, wo ist hinter der Reihe Platz?", "Rot auf eine Seite ziehen, dann rüber", "Unter Druck direkt spielen", "Rotieren und Platz für den Nebenmann machen"],
 "materials": ["6 Minitore", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Aufbau auf sechs Minitore. Team Neon baut mit Viererkette und Doppelsechs auf, sechs Rote stehen dagegen. Neon will durch die Reihen von Rot und vorn in ein Minitor treffen.",
 "board": {"lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [B("b1", *fu("n4"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Raus zum Außenverteidiger", "Der rechte Innenverteidiger spielt raus zum Außenverteidiger. Der rote Flügel schiebt sofort rüber.",
     ps("b1", fu("n2"), delay=1.6), mv("r21", list(R21a), delay=3.6)),
   S("Über den Achter zurück auf links", "Der Ball geht rein zum Achter. Rot schiebt mit zum Ball. Und der Achter spielt diagonal zurück auf den linken Innenverteidiger.",
     ps("b1", fu("n8"), delay=0.4), mv("r20", list(R20a), delay=2.2), mv("r19", list(R19a), delay=2.4), ps("b1", fu("n5"), delay=4.6)),
   S("Steil in den Sechser, Blick zum Ball", "Jetzt ist die Mitte offen. Der Sechser steht zwischen den Linien, schaut zum Ball, und der kommt steil.",
     bl("n6", fu("n5"), delay=1.6), ps("b1", fu("n6"), delay=3.4)),
   S("Aufdrehen, durchstecken", "Mit der Annahme dreht er auf. Der linke Außenverteidiger startet hinter den Roten, und der Ball kommt in seinen Lauf.",
     bl("n6", kurz(POS["n6"], fu(N3a)), von=fu("n5"), dauer=1.3), drehen("n6", fu(N3a), delay=0.4), mv("n3", list(N3a), delay=1.6),
     ps("b1", fu(N3a), delay=3.6)),
   S("Abschluss ins Minitor: Punkt", "Er schiebt ins Minitor. Das gibt einen Punkt für Team Neon. Danach beginnt Neon wieder hinten.",
     dr("n3", "b1", [23, 8.5], delay=0.3), ps("b1", [24, 4.4], after=True))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Presst der Neuner, prallt der Ball im Mittelfeld auf den anderen Innenverteidiger.", "Abpraller im Mittelfeld",
    "Läuft der rote Neuner den Innenverteidiger an, spielt der in den Sechser. Der lässt den Ball direkt auf den anderen Innenverteidiger prallen. Damit ist der Neuner aus dem Spiel, und von dort geht der Ball raus auf den freien Außenverteidiger.",
    sp(), [B("b1", *fu("n5"))] + ERSATZ,
    [S("Der Neuner presst, Ball in den Sechser", "Der rote Neuner läuft den linken Innenverteidiger an. Der Sechser schaut zum Ball und wird angespielt.",
       mv("r19", list(R19b), delay=0.4), bl("n6", fu("n5"), delay=2.6), ps("b1", fu("n6"), delay=3.6)),
     S("Direkt auf den anderen Innenverteidiger", "Der Sechser hat den anderen Innenverteidiger gesehen und lässt den Ball direkt zu ihm prallen. Der Neuner ist aus dem Spiel.",
       bl("n6", kurz(POS["n6"], fu("n4")), von=fu("n5"), dauer=1.0, delay=1.4), ps("b1", fu("n4"), after=True)),
     S("Raus auf den Freien", "Von dort raus auf den Außenverteidiger. Der hat Platz und dribbelt die Linie hoch.",
       ps("b1", fu("n2"), delay=0.6), dr("n2", "b1", list(N2b), delay=2.6))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Außenverteidiger und Achter spielen den roten Flügel mit einem Doppelpass aus.", "Doppelpass am Flügel",
    "Läuft der rote Flügel den Außenverteidiger an, kommt der Achter nach außen. Zwei gegen einen. Der Außenverteidiger spielt den Achter an und startet sofort die Linie hoch. Der Achter spielt direkt zurück in seinen Lauf, hinter den Roten.",
    sp(), [B("b1", *fu("n2"))] + ERSATZ,
    [S("Der Flügel presst, der Achter kommt", "Der rote Flügel läuft den Außenverteidiger an. Der Achter kommt nach außen, jetzt sind's zwei gegen einen. Der Ball geht zu ihm.",
       mv("r21", list(R21c), delay=0.4), mv("n8", list(N8c), delay=2.4), ps("b1", fu(N8c), delay=4.6)),
     S("Doppelpass hinter den Roten", "Der Außenverteidiger startet sofort die Linie hoch. Der Achter spielt direkt zurück in den Lauf.",
       mv("n2", list(N2c), delay=0.4), ps("b1", fu(N2c), delay=1.6)),
     S("Abschluss ins Minitor: Punkt", "Er zieht nach innen und schiebt ins Minitor. Punkt für Team Neon.",
       dr("n2", "b1", list(N2d), delay=0.3), ps("b1", [71, 4.4], after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
