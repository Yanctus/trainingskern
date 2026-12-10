import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 98-P9 (U18+, Woche 36 Phase 6). Funktionsspiel auf 50 x 45 Yards (46 x 41 m, gerundet 45 x 40 m): großes Tor mit
# Torwart und Strafraum oben, drei Minitore auf der Grundlinie unten, links und rechts je ein Flügelkanal. Lage wie im PDF,
# nichts gedreht oder gespiegelt: Feld x 16-80, y 4-51 (waagrecht etwas gestreckt). Die beiden gepunkteten Querlinien
# des Originals haben keine erklärte Aufgabe und sind weggelassen; der Strafraumbogen ebenso.
# Teams: Ballbesitz (PDF pink, Video gelb) = Team Neon mit acht Spielern: Innenverteidiger 4, Außenverteidiger 3 (links)
# und 2 (rechts), Zehner 10, Achter 8, Linksaußen 11, Rechtsaußen 7, Neuner 9. Verteidiger (PDF navy, Video blau) = Team
# Rot, plus zehn: Innenverteidiger 15, Außenverteidiger 12 (links aus Sicht von Neon) und 13, Sechser 16, Achter 18,
# Neuner 19. Torwart neutral. Ein Trainer statt zwei, unten rechts neben dem Feld (er spielt den Innenverteidiger an).
# Positionen gegenüber dem PDF leicht verschoben (3D-Abstand), der Neuner steht knapp vor dem Strafraum.
# Ablauf Grundform nach PDF-Skizze: Innenverteidiger -> Außenverteidiger -> Rechtsaußen im Kanal, der geht ins Eins
# gegen eins, flankt, der Neuner trifft. Wertung ergänzt: Treffer von Neon ein Punkt; erobert Rot den Ball und trifft in
# ein Minitor, ein Punkt für Rot (laut Original darf Rot auf alle drei Minitore kontern).
# Fassungen: Lösung 1 (Außenverteidiger hinterläuft innen, wenn der Verteidiger den Flügel presst; im Video spielt der
# Innenverteidiger den Flügel an, hier der Achter, damit der Pass nicht durch einen Mitspieler geht) und Lösung 2
# (gerader Pass die Linie hoch, der Linksaußen läuft diagonal hinter den Verteidiger). Lösungen 3 (Doppelpass) und 4
# (Flügel zieht nach innen, Außenverteidiger schiebt hoch) nur in den coaching_points.
# Kein Sichtkegel im Original (Text, Ton und Video geprüft). Kein Zweikampf ausgespielt (das Eins gegen eins gewinnt der
# Flügel im Dribbling). Keine Dublette: UE-458 (98-P8, Flügelwellen drei gegen zwei), UE-469 sind andere Formen.
FX0, FX1, FY0, FY1 = 16, 80, 4, 51
KL, KR = 27.6, 68.4     # Grenzen der Flügelkanäle
MX = 48
T = P("T", "c", 66, 55.3, "T")
ERSATZ = [B("s1", 69.5, 55.8), B("s2", 72, 55.8)]
POS = {"k": (48, 6.8), "r15": (39.5, 12.5), "n9": (48, 22.5), "r12": (29, 20), "r13": (67, 20),
       "n11": (19.5, 25), "n7": (76, 25), "r16": (39.5, 28.5), "r18": (57.5, 28.5), "n10": (31, 36), "n8": (66, 36),
       "r19": (48, 38.5), "n3": (22, 42), "n2": (74.5, 41), "n4": (57, 46)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i == "k" else P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, y=None):
    x, y = (POS[p] if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(KL, FY0 + 13, KL, FY1), line(KR, FY0 + 13, KR, FY1),
         rect(KL, FY0, round(KR - KL, 1), 13), rect(37.8, FY0, 20.4, 5.2)]
CONES = [C(KL, FY0), C(KR, FY0), C(KL, FY1), C(KR, FY1)]
TORE = [{"x": MX, "y": FY0, "side": "top", "size": "gross"}, {"x": 21.5, "y": FY1, "side": "bottom"},
        {"x": MX, "y": FY1, "side": "bottom"}, {"x": 74.5, "y": FY1, "side": "bottom"}]
DIMS = dims(FX0, FX1, FY0, FY1, "45 m", "40 m")
R13a = (73.5, 20)       # der rote Außenverteidiger geht in den Kanal
W7 = (78.5, 18)         # Zwischenpunkt: der Rechtsaußen geht außen vorbei
N7a = (76, 10.5)        # dort flankt er
N9a = (51, 11)          # dort kommt der Neuner an
# Fassung 1: der Außenverteidiger hinterläuft innen
R13b = (76.5, 20.5)
N2b = (66, 14)
# Fassung 2: gerader Pass, diagonaler Lauf
R12c = (20, 21)
W11 = (26, 24)
N11c = (29, 12.5)
N10c = (36, 22)

u = {"title": "Über den Flügelkanal zum Tor", "code": "UE-480", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Dribbling", "Torschuss"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 15, "players_max": 15,
 "field_size": "45 x 40 m",
 "description": "Acht gegen sechs vor dem großen Tor. Team Neon lässt den Ball laufen und sucht die Flügel in den Kanälen außen. Dort geht der Flügel ins Eins gegen eins oder spielt mit einem Mitspieler zusammen, um zur Flanke oder in den Strafraum zu kommen. Erobert Rot den Ball, kontert es auf drei Minitore.",
 "organisation": ["Aufbauen: Ein Feld von 45 mal 40 Metern mit großem Tor und Strafraum auf einer Seite und drei Minitoren auf der anderen. Links und rechts ist je ein schmaler Flügelkanal abgesteckt.",
  "Verteilen: Team Neon mit Innenverteidiger, zwei Außenverteidigern, Zehner, Achter, zwei Flügeln in den Kanälen und Neuner. Team Rot mit Torwart, Innenverteidiger, zwei Außenverteidigern, Sechser, Achter und Neuner. Der Trainer steht mit Bällen neben dem Feld.",
  "Ablauf: Der Trainer spielt den Innenverteidiger von Neon an. Neon lässt den Ball laufen, bis ein Flügel im Kanal frei ist. Der geht ins Eins gegen eins oder kombiniert mit Außenverteidiger oder Zehner, dann Flanke oder Abschluss.",
  "Wertung: Jeder Treffer ins große Tor gibt einen Punkt für Team Neon. Erobert Rot den Ball und trifft in eines der drei Minitore, gibt das einen Punkt für Team Rot. Danach spielt der Trainer den nächsten Ball zum Innenverteidiger."],
 "organisation_show": ORG,
 "coaching_points": ["Außen breit bleiben, den Kanal nutzen", "Presst er den Flügel? Innen hinterlaufen", "Gerader Pass, diagonaler Lauf dahinter", "Doppelpass am Verteidiger vorbei"],
 "materials": ["1 großes Tor", "3 Minitore", "Hütchen für Feld und Kanäle", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Über den Flügelkanal zum Tor. Acht gegen sechs vor dem großen Tor. Außen gibt's links und rechts einen Kanal für die Flügel. Neon sucht den Flügel und spielt ihn dort frei.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n4"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Raus zum Außenverteidiger", "Der Innenverteidiger hat den Ball und spielt raus zum Außenverteidiger auf der rechten Seite.",
     ps("b1", fu("n2"), delay=2.4)),
   S("Pass in den Kanal", "Der spielt den Rechtsaußen im Kanal an. Der rote Außenverteidiger muss raus zu ihm.",
     ps("b1", fu("n7"), delay=0.6), mv("r13", list(R13a), delay=2.4)),
   S("Eins gegen eins, dann die Flanke", "Jetzt das Eins gegen eins. Der Rechtsaußen geht außen vorbei und flankt. Der Neuner läuft in den Strafraum.",
     dr("n7", "b1", list(W7), delay=1.4), dr("n7", "b1", list(N7a), after=True), mv("n9", list(N9a), delay=3.4),
     ps("b1", fu(N9a), delay=5.0)),
   S("Abschluss: Punkt für Team Neon", "Der Neuner trifft direkt. Das gibt einen Punkt für Team Neon. Danach spielt der Trainer den nächsten Ball zum Innenverteidiger.",
     mv("k", [52.5, 7], delay=0.2), ps("b1", [43.5, 3.8], delay=0.6))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Presst der Verteidiger den Flügel, hinterläuft der Außenverteidiger innen.", "Innen hinterlaufen",
    "Bekommt der Rechtsaußen den Ball und der rote Außenverteidiger läuft ihn an, ist hinter dem Verteidiger Platz. Der Außenverteidiger von Neon startet von hinten, innen am Flügel vorbei, in diesen Raum. Der Flügel legt ihn in den Lauf, und der spielt flach in die Mitte.",
    sp(), [B("b1", *fu("n8"))] + ERSATZ,
    [S("Pass zum Flügel, der Rote presst", "Der Achter spielt den Rechtsaußen an. Sofort presst ihn der rote Außenverteidiger von vorn.",
       ps("b1", fu("n7"), delay=0.6), mv("r13", list(R13b), delay=2.6)),
     S("Innen hinterlaufen, Ball in den Lauf", "Hinter dem Roten ist jetzt Platz. Der Außenverteidiger startet von hinten innen vorbei, und der Flügel legt ihm den Ball in den Lauf.",
       mv("n2", list(N2b), delay=1.6), ps("b1", fu(N2b), delay=4.8)),
     S("Flach in die Mitte: Punkt", "Flach in die Mitte, der Neuner schiebt ein. Punkt für Team Neon.",
       mv("n9", [50, 12], delay=0.2), ps("b1", fu(50, 12), delay=0.6), mv("k", [52.5, 7], delay=1.6), ps("b1", [43.5, 3.8], after=True))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Ein gerader Pass die Linie hoch, und der Flügel läuft diagonal dahinter.", "Gerader Pass, schräger Lauf",
    "Geht der rote Außenverteidiger raus auf den Linksaußen, spielt der Außenverteidiger von Neon den Ball gerade die Linie hoch in den Raum hinter ihm. Der Linksaußen dreht sich weg und läuft diagonal hinter den Roten. Pass und Lauf müssen genau zusammenpassen.",
    sp(), [B("b1", *fu("n3"))] + ERSATZ,
    [S("Der Rote geht auf den Flügel", "Der linke Außenverteidiger von Neon hat den Ball. Der rote Außenverteidiger geht raus auf den Linksaußen.",
       mv("r12", list(R12c), delay=2.4)),
     S("Gerader Pass, diagonaler Lauf", "Jetzt der Pass gerade hoch in den Raum hinter ihm. Der Linksaußen läuft diagonal dahinter und nimmt den Ball mit.",
       mv("n11", list(W11), delay=0.6), mv("n11", list(N11c), after=True), ps("b1", fu(N11c), delay=1.8)),
     S("Zurückgelegt: Punkt für Team Neon", "Er legt zurück auf den Zehner, und der schießt ins lange Eck. Punkt für Team Neon.",
       mv("n10", list(N10c), delay=0.2), ps("b1", fu(N10c), delay=1.0), mv("k", [45, 7], delay=2.4), ps("b1", [51, 3.8], after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
