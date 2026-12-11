import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Eigene Spielform für die E-Jugend (Norman, 11.12.2026, Beschreibung in anleitung/START_E_SPIELFORMEN.md, keine Rohdaten).
# Feld 25 x 20 m HOCHKANT: x 30.8-69.2 (20 m), y 4-52 (25 m), 1,92 Einheiten je Meter. Je zwei Minitore oben und unten,
# Mitte ein Viertel der Breite von der Seitenlinie (x 40.4 und 59.6). Bälle am Rand: drei links (x 27.5), zwei rechts (x 72.5).
# Drei Paare (Neon 2/3/4 gegen Rot 12/13/14), Neon greift oben an, Rot unten. Trainer unten rechts außerhalb der Maßlinie.
# Grundform: Neon links geht vorbei und trifft (Kopf hoch: Sichtkegel vor dem Schuss), in der Mitte erobert Neon den Ball
# (abnehmen), rechts spitzelt Rot den Ball ins Aus (spitzeln). Danach holen die Roten links und rechts neue Bälle vom Rand.
# Annahme: „der andere des Paares“ = der, der gerade nicht am Ball war. Fassung 2: Wer trifft, holt den Ball aus dem Tor.
FX0, FX1, FY0, FY1 = 30.8, 69.2, 4, 52
GL, GR = 40.4, 59.6
T = P("T", "c", 88, 46, "T")
ERSATZ = [B("s1", 91, 49.5), B("s2", 86, 50.5)]
RAND = [B("d1", 27.5, 16), B("d2", 27.5, 26), B("d3", 27.5, 36), B("d4", 72.5, 16), B("d5", 72.5, 26)]
POS = {"n2": (36, 44), "r12": (40, 28), "r13": (52, 10), "n3": (50, 26), "n4": (64, 42), "r14": (62, 24)}
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def baelle():
    return [B("b2", *fu(*POS["n2"])), B("b13", *fu(*POS["r13"])), B("b4", *fu(*POS["n4"]))] + RAND + ERSATZ
LINES = [rect(FX0, FY0, round(FX1 - FX0, 1), FY1 - FY0)]
CONES = ecken(FX0, FY0, round(FX1 - FX0, 1), FY1 - FY0)
TORE = [{"x": GL, "y": FY0, "side": "top"}, {"x": GR, "y": FY0, "side": "top"},
        {"x": GL, "y": FY1, "side": "bottom"}, {"x": GR, "y": FY1, "side": "bottom"}]
DIMS = dims(FX0, FX1, FY0, FY1, "20 m", "25 m")
# Fassung 1: Hütchen neben den Toren zeigen, wer wo trifft (neon = Tore von Neon, orange = Tore von Rot); alle mit id
CONES1 = [dict(c, id="e%d" % (i + 1)) for i, c in enumerate(CONES)] + [
    C(35, 6.5, "neon", id="m1"), C(65, 6.5, id="m2"), C(35, 49.5, id="m3"), C(65, 49.5, "neon", id="m4")]

u = {"title": "Alle Duelle in einem Feld", "code": "UE-525", "kind": "Spielform",
 "focuses": ["1 gegen 1", "Dribbling", "Umschalten"], "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend"],
 "altersbereiche": ["U9-U11"], "duration_minutes": 15, "players_min": 4, "players_max": 16, "field_size": "25 x 20 m",
 "description": "Alle Paare spielen gleichzeitig im selben Feld eins gegen eins, jeder nur gegen seinen festen Partner. Team Neon greift die beiden Minitore oben an, Team Rot die beiden unten. Weil alle Duelle durcheinanderlaufen, muss jeder den Kopf heben. Jeder Treffer gibt einen Punkt, und nach einer Minute gibt es einen neuen Partner.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 20 Metern, hochkant. Oben und unten je zwei Minitore nahe den Ecken, an beiden Seitenlinien liegen Bälle.",
  "Verteilen: Paare bilden, einer von Team Neon und einer von Team Rot, jedes Paar mit einem Ball. Hier siehst du drei Paare, es dürfen bis zu acht sein. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Alle Paare spielen gleichzeitig eins gegen eins, jeder nur gegen seinen Partner. Neon greift die Tore oben an, Rot die Tore unten. Geht der Ball ins Tor oder ins Aus, holt sich der andere des Paares sofort einen neuen Ball vom Rand und greift an.",
  "Wertung/Wechsel: Jeder Treffer gibt einen Punkt. Nach einer Minute sucht sich jeder einen neuen Partner. Jüngere: weniger Paare im Feld. Stärkere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Kopf hoch, die anderen Duelle sehen", "Mit Tempo auf den Verteidiger zu", "Finte, dann weg zur freien Seite", "Ball weg? Sofort zwischen Gegner und Tor"],
 "materials": ["4 Minitore", "8 Hütchen", "Viele Bälle am Rand", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Alle Duelle in einem Feld. Jeder spielt eins gegen eins gegen seinen festen Partner, aber alle Paare gleichzeitig im selben Feld. Neon greift die Tore oben an, Rot die Tore unten. Hier siehst du drei Paare, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": baelle(), "dims": DIMS,
  "steps": [
   S("Drei Duelle gleichzeitig", "Drei Paare, drei Bälle, und alle spielen gleichzeitig. Jeder hat nur seinen Partner als Gegner. Die anderen laufen ihm aber ständig durchs Bild.",
     dr("n2", "b2", [42, 37]), mv("r12", [43, 31], delay=0.2),
     dr("r13", "b13", [49, 17]), mv("n3", [49, 22], delay=0.2),
     dr("n4", "b4", [58, 37]), mv("r14", [58, 30], delay=0.2)),
   S("Vorbei, erobert, ins Aus", "Links geht Neon mit einer Finte am Verteidiger vorbei. In der Mitte erobert Neon den Ball und dreht nach oben. Und rechts spitzelt der Rote den Ball ins Aus.",
     dr("n2", "b2", [35, 30], bend=-2), dr("n2", "b2", [37, 18], after=True), mv("r12", [41, 25], delay=0.8),
     abnehmen("n3", "b13", to=[53, 15], delay=3.2),
     spitzeln("r14", "b4", [71.5, 41], delay=6.3)),
   S("Kopf hoch, Treffer: Punkt", "Links schaut Neon kurz hoch und schießt ins Tor. Das gibt einen Punkt für Team Neon. In der Mitte ist der Neon-Spieler schon unterwegs zum anderen Tor.",
     bl("n2", [40, 6]), ps("b2", [40.4, 2.5], after=True),
     dr("n3", "b13", [55, 10], delay=5.2), mv("r13", [50, 14], delay=5.5)),
   S("Neuer Ball vom Rand, weiter", "Ball im Tor oder im Aus? Dann holt sich der andere sofort einen neuen Ball vom Rand und greift an. Jeder Treffer gibt einen Punkt, und nach einer Minute sucht sich jeder einen neuen Partner.",
     mv("r12", [28.1, 25.4]), dr("r12", "d2", [36, 34], after=True), mv("n2", [36, 26], delay=0.8),
     mv("r14", [71.9, 25.4], delay=0.2), dr("r14", "d5", [63, 33], after=True), mv("n4", [61, 42], delay=1.0))]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Über Kreuz. Neon trifft oben links und unten rechts, Rot oben rechts und unten links.", "Über Kreuz",
    "Jedes Team hat ein Tor oben und eins unten, über Kreuz. Neon trifft oben links und unten rechts, Rot oben rechts und unten links. Neonfarbene und orange Hütchen neben den Toren zeigen, wem welches Tor gehört. Wer abdreht, hat plötzlich ein Tor ganz nah.",
    sp(), baelle(),
    [S("Neon dreht ab nach unten rechts", "Die Hütchen neben den Toren zeigen die Farbe. Rechts dreht Neon einfach ab und schießt unten rechts ins Tor. Das gibt einen Punkt für Team Neon.",
       dr("n4", "b4", [62, 47]), ps("b4", [60, 53.6], after=True), mv("r14", [64, 34], delay=0.4)),
     S("Rot trifft oben rechts: Punkt", "Oben dreht der Rote auch ab und trifft oben rechts. Das gibt einen Punkt für Team Rot. Wer den Kopf hebt, sieht immer zwei Tore.",
       dr("r13", "b13", [57, 9]), ps("b13", [59.6, 2.5], after=True), mv("n3", [53, 16], delay=0.3))],
    cones=CONES1),
  V("Steigerung", "Und jetzt die zweite Steigerung: Alle vier Tore sind offen. Und wer trifft, bleibt am Ball und greift sofort ein anderes Tor an.", "Alle Tore offen",
    "Jetzt darf jeder in alle vier Tore treffen. Wer trifft, holt sich seinen Ball sofort zurück und greift ein anderes Tor an. Sein Partner muss blitzschnell umschalten und wieder dazwischen. So kommt keiner zur Ruhe.",
    sp(), baelle(),
    [S("Unten links getroffen: Punkt", "Links unten steht Neon nah am Tor und schießt einfach rein. Auch das zählt jetzt. Das gibt einen Punkt für Team Neon.",
       ps("b2", [40.4, 53.6]), mv("r12", [38, 38], delay=0.4)),
     S("Am Ball bleiben, anderes Tor", "Sofort holt er sich den Ball zurück und dribbelt los, Richtung Tor oben links. Der Rote muss schnell wieder dazwischen.",
       mv("n2", [40.4, 52.6]), dr("n2", "b2", [34, 40], after=True), dr("n2", "b2", [35, 30], after=True), mv("r12", [37, 24], delay=0.4))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
