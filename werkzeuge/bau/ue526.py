import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Eigene Spielform für die E-Jugend (Norman, 11.12.2026, Beschreibung in anleitung/START_E_SPIELFORMEN.md, keine Rohdaten).
# Ein Feld je Dreiergruppe, gezeigt wird eins: 20 x 20 m, x 26-74, y 4-52, 2,4 Einheiten je Meter. Je zwei Minitore oben und
# unten (Mitte 5 m von der Seitenlinie, x 38 und 62). Schusszonen 5 m = 12 Einheiten: gestrichelt bei y 16 und y 40, die obere
# links außen bemaßt (x 21). Balldepot in der Mitte: fünf Hütchen im Kreis, rechts offen, drei Bälle darin, einer am Fuß.
# Angreifer Neon 2, Verteidiger Rot 12 (obere Hälfte) und Rot 13 (untere Hälfte, links versetzt, damit er in 3D das Depot nicht verdeckt). Trainer unten rechts.
# Grundform: oben angreifen und treffen, nächster Ball aus dem Depot, unten erobert Rot (abnehmen) und kontert oben: Punkt.
# Annahme: Jeder zählt für sich („Punkt für den Angreifer/Verteidiger“), weil die Rollen rotieren. Kein Sichtkegel.
# Fassung 2: Der Trainer zählt laut die Sekunden (Zuruf-Blasen).
FX0, FX1, FY0, FY1 = 26, 74, 4, 52
ZO, ZU = 16, 40
T = P("T", "c", 90, 46, "T")
ERSATZ = [B("s1", 93, 49.5), B("s2", 88, 50.5)]
DEPOT = [B("d1", 48.3, 26.6), B("d2", 48.3, 29.4), B("d3", 51, 28)]
POS = {"n2": (58.5, 28), "r12": (50, 12), "r13": (40, 44)}
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def baelle(): return [B("b1", *fu(*POS["n2"]))] + DEPOT + ERSATZ
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(FX0, ZO, FX1, ZO), line(FX0, ZU, FX1, ZU)]
KREIS = [C(52, 31.5), C(48, 31.5), C(46, 28), C(48, 24.5), C(52, 24.5)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + KREIS
TORE = [{"x": 38, "y": FY0, "side": "top"}, {"x": 62, "y": FY0, "side": "top"},
        {"x": 38, "y": FY1, "side": "bottom"}, {"x": 62, "y": FY1, "side": "bottom"}]
DIMS = dims(FX0, FX1, FY0, FY1, "20 m", "20 m") + [{"x1": 21, "y1": FY0, "x2": 21, "y2": ZO, "text": "5 m"}]

u = {"title": "Einer gegen zwei vom Balldepot", "code": "UE-526", "kind": "Spielform",
 "focuses": ["Dribbling", "1 gegen 1", "Umschalten"], "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend"],
 "altersbereiche": ["U9-U11"], "duration_minutes": 15, "players_min": 3, "players_max": 12, "field_size": "20 x 20 m",
 "description": "Ein Angreifer holt sich einen Ball aus dem Depot in der Mitte und greift eine Seite seiner Wahl an. Auf jeder Seite wartet ein Verteidiger, und ein Tor zählt nur aus der Schusszone. Erobert ein Verteidiger den Ball, hat er fünf Sekunden für ein Kontertor auf der anderen Seite. Nach vier Angriffen rotieren die Rollen.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 20 Metern, oben und unten je zwei Minitore, davor eine Schusszone von 5 Metern. In der Mitte liegen vier, fünf Bälle in einem kleinen Hütchenkreis.",
  "Verteilen: Drei Spieler je Feld. Der Angreifer von Team Neon steht am Depot, in jeder Hälfte wartet ein Verteidiger von Team Rot. Hier siehst du ein Feld, bei mehr Spielern baust du weitere daneben. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Der Angreifer holt sich einen Ball aus dem Depot und dribbelt auf eine Seite seiner Wahl, ein Tor zählt nur aus der Schusszone. Erobert ein Verteidiger den Ball, hat er fünf Sekunden für ein Kontertor auf der anderen Seite. Danach holt sich der Angreifer sofort den nächsten Ball.",
  "Wertung/Wechsel: Jedes Tor gibt einen Punkt, auch das Kontertor, und jeder zählt für sich. Nach vier Angriffen rotieren die Rollen, keiner wartet. Jüngere: größere Schusszone. Stärkere: Fassung eins."],
 "organisation_show": ORG,
 "coaching_points": ["Seite schnell wählen, dann Tempo", "Den Verteidiger anlaufen, Finte, vorbei", "Erst in die Schusszone, dann flach schießen", "Ball erobert? Sofort ab zur anderen Seite"],
 "materials": ["4 Minitore", "13 Hütchen", "5 Bälle pro Feld", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Einer gegen zwei vom Balldepot. Ein Angreifer, zwei Verteidiger, in der Mitte ein Depot mit Bällen. Der Angreifer sucht sich eine Seite aus und will aus der Schusszone treffen. Hier siehst du ein Feld, bei mehr Spielern baust du weitere daneben.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": baelle(), "dims": DIMS,
  "steps": [
   S("Ball aus dem Depot, Seite wählen", "Der Angreifer hat sich einen Ball aus dem Depot geholt und wählt eine Seite, hier oben. Dort wartet der Verteidiger in seiner Hälfte.",
     dr("n2", "b1", [60, 20]), mv("r12", [55, 13.5], delay=0.4)),
   S("Vorbei und geschossen: Punkt", "Er geht vorbei, ist in der Schusszone und schießt. Das gibt einen Punkt für den Angreifer.",
     dr("n2", "b1", [66, 13], bend=-2), ps("b1", [62, 2.5], after=True), mv("r12", [60, 11.5], delay=0.5)),
   S("Nächster Ball, jetzt nach unten", "Sofort holt er sich den nächsten Ball aus dem Depot. Diesmal geht's nach unten, und dort kommt ihm der andere Verteidiger entgegen.",
     mv("n2", [57, 27.4]), mv("n2", [50.4, 27.4], after=True), dr("n2", "d3", [56, 28], after=True), dr("n2", "d3", [57, 35], after=True),
     mv("r13", [56, 40.5], delay=2.6)),
   S("Erobert: fünf Sekunden Konter", "Der Verteidiger erobert den Ball. Jetzt hat er fünf Sekunden und dribbelt sofort zur anderen Seite.",
     abnehmen("r13", "d3", to=[48, 36]), dr("r13", "d3", [40, 26], after=True), dr("r13", "d3", [40, 15], after=True),
     mv("n2", [45, 36], delay=1.2)),
   S("Kontertor: Punkt, nächster Ball", "Er schießt aus der Schusszone. Auch das gibt einen Punkt, für den Verteidiger. Dann holt der Angreifer sofort den nächsten Ball, und nach vier Angriffen wird gewechselt.",
     ps("d3", [38, 2.5]), mv("n2", [58, 33], delay=2.4))]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Beide Verteidiger dürfen überall verteidigen. Jetzt ist es ein echtes eins gegen zwei.", "Echtes eins gegen zwei",
    "Die Verteidiger sind nicht mehr an ihre Hälfte gebunden. Greift der Angreifer oben an, kommt der zweite Verteidiger von hinten dazu. Der Angreifer muss schnell entscheiden und die Lücke zwischen den beiden finden.",
    sp(), baelle(),
    [S("Beide kommen", "Der Angreifer geht nach oben. Der Verteidiger oben kommt entgegen, und der von unten läuft von hinten mit.",
       dr("n2", "b1", [60, 21]), mv("r12", [55, 14], delay=0.3), mv("r13", [56, 33], delay=0.6)),
     S("Durch die Lücke: Punkt", "Er zieht schnell nach außen, an beiden vorbei, und schießt aus der Schusszone. Das gibt einen Punkt für den Angreifer.",
       dr("n2", "b1", [67, 18]), dr("n2", "b1", [67, 12], after=True), ps("b1", [62, 2.5], after=True),
       mv("r12", [60, 15], delay=0.5), mv("r13", [61, 24], delay=0.5))]),
  V("Steigerung", "Und jetzt die zweite Steigerung: Der Angreifer hat nur acht Sekunden, vom Depot bis zum Schuss.", "Acht Sekunden bis zum Schuss",
    "Sobald der Ball aus dem Depot ist, zählt der Trainer laut bis acht. Bis dahin muss der Schuss aus der Schusszone kommen, sonst gibt es keinen Punkt. Der Angreifer wählt schnell eine Seite und geht mit Tempo auf den Verteidiger zu.",
    sp(), baelle(),
    [S("Der Trainer zählt mit", "Der Trainer zählt laut mit. Der Angreifer wählt sofort die Seite unten und dribbelt mit Tempo los.",
       ruf("T", "Eins, zwei …", delay=0.2), dr("n2", "b1", [58, 33], delay=0.6), dr("n2", "b1", [44, 36], after=True), mv("r13", [45, 41], delay=1.2)),
     S("Bei sechs geschossen: Punkt", "Bei sechs ist er in der Schusszone und schießt. Das gibt einen Punkt für den Angreifer.",
       ruf("T", "Sechs!", delay=0.3), dr("n2", "b1", [38, 43], delay=0.3), ps("b1", [38, 53.6], after=True), mv("r13", [42, 46], delay=0.5))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
