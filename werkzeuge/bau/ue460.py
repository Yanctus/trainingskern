import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
# 28-P13 (U18+, Woche 25 Phase 1). Drei Felder gleichzeitig auf 80 x 50 Yards (73 x 46 m, gerundet 75 x 45 m):
# an beiden Enden Aufbau sechs gegen zwei (Torwart und fünf Feldspieler gegen zwei Spitzen), in der Mitte zwei gegen zwei
# mit Springer. Auf Pfiff nimmt der ballführende Spieler der Mitte seine zwei Spitzen mit: drei gegen zwei auf ein Tor,
# die übrigen Verteidiger sprinten zwischen den Hütchen an der Seitenlinie.
# GROSSFELD QUER (Vorbild ue319.py): Feld x 7-91, y 3-52, massstab "gross", Tore links und rechts, nur die Längen-Maßlinie.
# Gegenüber dem PDF (Feld hochkant) gegen den Uhrzeigersinn gedreht, nicht gespiegelt: PDF oben = Tafel links,
# PDF links = Tafel unten. Team Neon (PDF pink, Video rot) baut links auf und kontert nach rechts, Team Rot (PDF navy,
# Video orange) baut rechts auf. Beide Torhüter neutral (k1, k2), der Springer neutral (F).
# Die Endfelder wie im PDF: Strafraum (im PDF schmaler als echt) mit gestrichelter Verlängerung, Mittelfeld 20 x 18 m
# gestrichelt um die Mittellinie, je zwei Sprint-Hütchen an beiden Seitenlinien in jeder Hälfte.
# NUMMERN passend zur Sprache: Neon links Innenverteidiger 4 und 5 (PDF 6 und 5), Außenverteidiger 2 und 3, Sechser 6
# (PDF 4); Mitte Achter 8 und Zehner 10 (PDF 8 und 11); Spitzen rechts Neuner 9 und 11 (PDF 9 und 10).
# Rot neu nummeriert (Nummern doppelt): Innenverteidiger 14 (PDF 5), Außenverteidiger 12 und 13, Sechser 16, Achter 18
# (PDF 6 und 8), Mitte 17 und 20 (PDF 4 und 11), Spitzen links 19 und 21 (PDF 9 und 10). Im Text über die Rolle.
# Ein Trainer statt zwei bis drei, unten an der Mittellinie (er pfeift).
# Ablauf nach PDF, Ton und Video (0:08-1:23): Aufbau links, Pressing rechts, Dreieck in der Mitte, Pfiff, der Achter dribbelt
# nach rechts, drei gegen zwei gegen Innenverteidiger und Außenverteidiger (Video 1:10-1:23: orange 5 und 2 bleiben),
# die anderen drei Roten sprinten zu den Hütchen. Wertung: zehn Pässe = Punkt (PDF), Ballgewinn mit Abschluss (PDF);
# ein Treffer im Konter gibt ebenfalls einen Punkt (aus dem Sinn ergänzt). Das Original hat keine Progression.
# Fassungen: zwei Coaching-Punkte aus Ton und PDF: die Spitzen auseinanderspielen (Ton 0:25, PDF „draw in defenders to play
# through“) und zu zweit pressen und abschließen (Ton 0:41-0:53).
# Sichtkegel: im Original kein Scannen (Text, Ton und Video geprüft). In Fassung 1 Annehmen und Aufdrehen des Sechsers
# nach ZUSATZ_U15 (Kegel schwenkt vom Passgeber zum Ziel, dazu Drehpfeil).
# Zweikampf: keiner (der Ball wird in Fassung 2 abgefangen: mv + ps).
# Keine Dublette: UE-351 (28-P10, ein Aufbau gegen zwei Spitzen), UE-325 und UE-356 (drei Zonen, andere Abläufe).
T = P("T", "c", 45, 55.3, "T")
ERSATZ = [B("s1", 48.5, 55.8), B("s2", 51, 55.8)]
POS = {"k1": (10.5, 27.5), "n4": (14, 16), "n5": (14, 39), "n3": (20.5, 8), "n2": (20.5, 47), "n6": (31, 27.5),
       "r21": (24.5, 20), "r19": (24, 35),
       "n10": (42.5, 20), "n8": (41.5, 35), "f": (49, 26.5), "r20": (50.5, 38), "r17": (56.5, 22.5),
       "r16": (66.5, 20), "r18": (66.5, 35), "n11": (73, 19), "n9": (73, 33.5), "r12": (76.5, 6.5), "r13": (75.5, 47.5),
       "r14": (81.5, 36), "k2": (87.5, 27.5)}
def lab(i): return "TW" if i[0] == "k" else ("F" if i == "f" else i[1:])
def tm(i): return "t" if i[0] in "kf" else ("a" if i[0] == "n" else "b")
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, tm(i), x, y, lab(i)) for i, (x, y) in d.items()] + [T]
def fu(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
def zu(ball, who, d=None, **k): return ps(ball, fu((d or POS)[who] if isinstance(who, str) else who), **k)
FX0, FX1, FY0, FY1 = 7, 91, 3, 52
MX, MY = 49, 27.5
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1, dashed=False),
         # Strafräume und Torräume
         rect(FX0, 10.8, 19.4, 33.4), rect(FX1 - 19.4, 10.8, 19.4, 33.4), rect(FX0, 19.5, 6.2, 16), rect(FX1 - 6.2, 19.5, 6.2, 16),
         # gestrichelte Verlängerung der Endfelder
         line(26.4, 10.8, 33, 10.8), line(26.4, 44.2, 33, 44.2), line(33, 10.8, 33, 44.2),
         line(65, 10.8, 71.6, 10.8), line(65, 44.2, 71.6, 44.2), line(65, 10.8, 65, 44.2),
         # Mittelfeld
         rect(38.9, 16.6, 20.2, 21.8, dashed=True)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
CONES = [C(16, 49.8), C(40.5, 49.8), C(54, 49.8), C(77.5, 49.8), C(16, 5.4), C(40.5, 5.4), C(54, 5.4), C(77.5, 5.4)]
DIMS = dims(FX0, FX1, FY0, FY1, "75 m", "45 m")[:1]
def balls(**k):
    d = dict(POS); d.update(k)
    return [B("b1", *fu(d["k1"])), B("b2", *fu(d["n8"])), B("b3", *fu(d["k2"]))] + ERSATZ
# Grundform: Stellungen nach den ersten Schritten
N8A, R20A, R17A = (41.5, 35), (46.5, 39.5), (54, 25.5)
N8B = (62, 30)
N9A, N11A = (78, 32), (72, 24)
FANG = (72.4, 35.4)

u = {"title": "Drei Felder, Pfiff zum Konter", "code": "UE-460", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Umschalten", "Schnelligkeit"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 23, "players_max": 23,
 "field_size": "75 x 45 m",
 "description": "Drei Spiele laufen gleichzeitig. An beiden Enden baut ein Team mit Torwart und fünf Feldspielern gegen zwei Spitzen auf, in der Mitte spielen zwei gegen zwei mit Springer. Pfeift der Trainer, nimmt der Ballführende aus der Mitte seine zwei Spitzen mit, und es geht drei gegen zwei aufs Tor. Die übrigen Verteidiger sprinten solange zwischen den Hütchen.",
 "organisation": ["Aufbauen: Ein Feld von 75 mal 45 Metern mit zwei großen Toren. Vor jedem Tor liegt der Strafraum mit einer gestrichelten Verlängerung als Endfeld. Um die Mittellinie ist ein Mittelfeld von 20 mal 18 Metern markiert. An beiden Seitenlinien stehen in jeder Hälfte zwei Hütchen für die Sprints.",
  "Verteilen: Links baut Team Neon mit Torwart, zwei Innenverteidigern, zwei Außenverteidigern und dem Sechser auf, dagegen pressen zwei rote Spitzen. Rechts baut Team Rot mit Torwart und fünf Feldspielern auf, dagegen pressen zwei Spitzen von Neon. In der Mitte zwei gegen zwei mit Springer. Der Trainer steht mit Bällen an der Mittellinie.",
  "Ablauf: In den Endfeldern sucht das aufbauende Team zehn Pässe am Stück, die zwei Spitzen pressen. In der Mitte hält das Team mit dem Springer den Ball. Pfeift der Trainer, dribbelt der Ballführende der Mitte zu seinen zwei Spitzen, und es geht drei gegen zwei aufs Tor. Die anderen drei Verteidiger sprinten zwischen den Hütchen, bis der Angriff vorbei ist.",
  "Wertung: Zehn Pässe am Stück geben einen Punkt für das aufbauende Team. Erobern die Spitzen den Ball und treffen, gibt das einen Punkt für ihr Team. Ein Treffer im Konter drei gegen zwei gibt ebenfalls einen Punkt. Danach geht es auf allen drei Feldern weiter."],
 "organisation_show": ORG,
 "coaching_points": ["Zwischen die zwei Spitzen spielen", "Freilaufen, damit ein Passweg da ist", "Pfiff? Sofort los, drei gegen zwei", "Die Spitzen pressen als Paar"],
 "materials": ["2 große Tore", "8 Hütchen für die Sprints", "Hütchen für die Felder", "Leibchen in zwei Farben", "Leibchen für den Springer", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Drei Felder, Pfiff zum Konter. An beiden Enden baut ein Team gegen zwei Spitzen auf, in der Mitte läuft zwei gegen zwei mit Springer. Und wenn der Trainer pfeift, geht's aus der Mitte drei gegen zwei nach vorn.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": balls(),
  "steps": [
   S("Links baut Neon auf, zehn Pässe zählen", "Links baut Team Neon auf, der Torwart mit fünf Feldspielern. Zwei rote Spitzen pressen. Der Torwart spielt den Innenverteidiger an, und der findet den Sechser zwischen den beiden Spitzen. Weiter geht's raus auf den Außenverteidiger. Zehn Pässe am Stück, und das gibt einen Punkt für Team Neon.",
     zu("b1", "n4", delay=3.4), mv("r21", [19, 13], delay=5.6), zu("b1", "n6", delay=8.4), mv("r19", [25, 31], delay=8.6),
     zu("b1", "n2", delay=12.6)),
   S("Rechts pressen unsere zwei Spitzen", "Rechts das Gleiche andersherum. Da baut Rot auf, und unsere zwei Spitzen pressen. Der Neuner läuft den Innenverteidiger an, die zweite Spitze macht den Weg in die Mitte zu. Also geht der Ball zurück zum Torwart.",
     zu("b3", "r14", delay=1.6), mv("n9", N9A, delay=3.8), mv("n11", N11A, delay=5.6), zu("b3", "k2", delay=8.8)),
   S("Mitte: zwei gegen zwei mit Springer", "In der Mitte halten der Achter und der Zehner mit dem Springer den Ball. Drei gegen zwei, immer im Dreieck. Der Achter legt zum Springer, der spielt den Zehner an, und der spielt zurück auf den Achter.",
     zu("b2", "f", delay=3.2), mv("r17", R17A, delay=3.6), zu("b2", "n10", delay=5.6), mv("r20", R20A, delay=6.2),
     zu("b2", N8A, delay=8.0)),
   S("Pfiff: Der Achter geht mit nach vorn", "Jetzt pfeift der Trainer. Neon hat in der Mitte den Ball, also geht's nach rechts. Der Achter dribbelt los, mit den zwei Spitzen sind sie zu dritt. Bei Rot bleiben nur der Innenverteidiger und ein Außenverteidiger. Die anderen drei sprinten raus zu den Hütchen.",
     dr("n8", "b2", N8B, delay=2.4), mv("n9", [74, 37], delay=4.0), mv("n11", [73, 21], delay=4.2),
     mv("r14", [78, 30], delay=7.4), mv("r12", [79, 19], delay=7.6),
     mv("r13", [55.5, 49], delay=10.4), mv("r18", [57.5, 46], delay=10.6), mv("r16", [56, 8], delay=10.8)),
   S("Drei gegen zwei: Punkt", "Der Achter zieht den Innenverteidiger auf sich und legt quer auf den Neuner. Der hat freie Bahn und schiebt flach ins Eck. Das gibt einen Punkt für Team Neon. Danach geht es auf allen drei Feldern weiter, und die Roten laufen zurück ins Endfeld.",
     dr("n8", "b2", [67.5, 29], delay=0.3), mv("r14", [72, 29.5], delay=0.6), zu("b2", [74, 37], delay=2.6),
     ps("b2", [91.6, 30.6], delay=5.4))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Im Aufbau spielen wir die zwei Spitzen auseinander.", "Zwischen die Spitzen spielen",
    "Im Aufbau lockt Team Neon die zwei roten Spitzen erst an. Läuft eine Spitze den Innenverteidiger an, wird die Lücke zwischen den beiden größer. Genau dort steht der Sechser und bietet sich an. Er nimmt offen an, dreht auf und spielt auf die andere Seite weiter.",
    sp(), balls(),
    [S("Spitze läuft an, die Lücke geht auf", "Der Torwart spielt den Innenverteidiger unten an. Die rote Spitze läuft ihn sofort an. Der Sechser schiebt sich genau in die Lücke zwischen die zwei Roten.",
       zu("b1", "n5", delay=1.2), mv("r19", [19.5, 42], delay=3.0), mv("r21", [22.5, 24], delay=3.4), mv("n6", [31, 30], delay=5.6)),
     S("Pass zwischen die Spitzen", "Der Sechser schaut zum Ball. Der Innenverteidiger spielt flach durch die Lücke, genau zwischen den beiden Spitzen durch.",
       bl("n6", [17.5, 37.5], delay=0.3), zu("b1", [31, 30], delay=2.8)),
     S("Aufdrehen und weiter", "Er dreht mit dem ersten Kontakt auf und spielt den Außenverteidiger auf der anderen Seite an. Beide Spitzen sind jetzt aus dem Spiel.",
       bl("n6", [24, 12.5], von=[17.5, 37.5], dauer=1.3), drehen("n6", [24, 12.5], delay=0.4), zu("b1", "n3", after=True))],
    dims=DIMS),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Die zwei Spitzen pressen als Paar und schließen eiskalt ab.", "Als Paar pressen",
    "Die zwei Spitzen pressen nie allein. Einer läuft den Ballführenden an, der andere macht den Passweg in die Mitte zu. Vorher sprechen sie ab, auf welchen Pass sie gehen. Holen sie den Ball, geht es ohne Umweg aufs Tor.",
    sp(), balls(),
    [S("Torwart spielt raus, die Spitzen lauern", "Der Torwart von Rot spielt den Innenverteidiger an. Das ist das Zeichen. Der Neuner läuft ihn an, und die zweite Spitze lauert vor dem Achter von Rot.",
       zu("b3", "r14", delay=0.4), mv("n9", [80, 30.5], delay=2.6), mv("n11", [71, 28], delay=4.8)),
     S("Pass in die Mitte abgefangen", "Unter Druck will der Innenverteidiger in die Mitte auf den Achter spielen. Die zweite Spitze hat es kommen sehen, startet in den Pass und hat den Ball.",
       zu("b3", [71.8, 34.8], delay=3.0), mv("n11", [71.8, 34.8], delay=3.4)),
     S("Sofort aufs Tor: Punkt", "Kein Umweg. Zwei Kontakte Richtung Tor und flach abgeschlossen. Das gibt einen Punkt für Team Neon.",
       dr("n11", "b3", [79, 33], delay=0.3), ps("b3", [91.6, 30.8], delay=2.4))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
