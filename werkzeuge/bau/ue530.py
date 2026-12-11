import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# UE-530, Spielform E-Jugend (eigene Übung nach Beschreibung, keine Rohdaten), Stand 11.12.2026.
# Funino-Grundfeld 25 x 20 m HOCHKANT: x 31-69 (20 m, 1,9 je Meter), y 4-52 (25 m, 1,92 je Meter). Je zwei Minitore oben und
# unten bei x 40 und x 60. Schusszonen 6 m (11,5 Einheiten = 24 % der Länge): gestrichelt bei y 15,5 und y 40,5.
# Maßlinien: Breite unten, Länge rechts (x 77), Schusszone oben links außen (x 26, y 4-15,5). Trainer unten links.
# Über Kreuz: Neon trifft oben links und unten rechts (neonfarbene Hütchen neben diesen Toren), Rot oben rechts und unten links
# (orange Hütchen). Statt Eckhütchen nur die Markierungshütchen (sonst sieht man orange Ecken und orange Markierungen).
# Nach einem Treffer dribbelt das andere Team von seinem Tor aus an (Rot holt den Ball aus dem Tor, in das Neon traf).
# Kein Sichtkegel (niemand schaut im Text ausdrücklich, bevor er passt).

# ---- Funino-Grundfeld (gleich in ue530.py, ue531.py, ue533.py) ----
FX0, FX1, FY0, FY1 = 31, 69, 4, 52
def mx(m): return round(FX0 + m * 1.9, 1)   # Meter von der linken Seitenlinie
def my(m): return round(FY0 + m * 1.92, 1)  # Meter von der oberen Grundlinie
ZO, ZU = my(6), my(19)                      # Schusszonen-Linien 15,5 und 40,5
TX = (40, 60)                               # x der Minitore
def grundfeld(umgedreht=False, kegel=None):
    """Linien, Tore, Hütchen und Maßlinien. umgedreht: Minitore auf der Schusszonenlinie, Öffnung zur Grundlinie."""
    if umgedreht:
        tore = [{"x": x, "y": ZO, "side": "bottom"} for x in TX] + [{"x": x, "y": ZU, "side": "top"} for x in TX]
    else:
        tore = [{"x": x, "y": FY0, "side": "top"} for x in TX] + [{"x": x, "y": FY1, "side": "bottom"} for x in TX]
    return {"lines": [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(FX0, ZO, FX1, ZO), line(FX0, ZU, FX1, ZU)],
            "goals": tore, "cones": ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) if kegel is None else kegel,
            "dims": dims(FX0, FX1, FY0, FY1, "20 m", "25 m") + [{"x1": FX0 - 5, "y1": FY0, "x2": FX0 - 5, "y2": ZO, "text": "6 m"}]}
T = P("T", "c", 21, 47, "T")
ERSATZ = [B("s1", 18.5, 51.5), B("s2", 21.5, 52.5)]
def F(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
def team(i): return {"n": "a", "r": "b"}[i[0]]
# Schussziele in den Minitoren (normal: oben y 2,5, unten y 53,6)
OL, OR_, UL, UR = (40, 2.5), (60, 2.5), (40, 53.6), (60, 53.6)
# ---- Ende Grundfeld ----

POS = {"n2": (38, 46), "n3": (52, 26), "n4": (65, 28), "r5": (42, 30), "r6": (56, 46), "r7": (34, 12)}
def sp(pos):
    return [P(i, team(i), x, y, i[1:]) for i, (x, y) in pos.items()] + [T]
def baelle(pos, wer):
    return [B("b1", *F(pos[wer]))] + ERSATZ
def mark(x, y, c): return [C(x - 5.5, y, c), C(x + 5.5, y, c)]
KEGEL = mark(40, FY0, "neon") + mark(60, FY1, "neon") + mark(60, FY0, "orange") + mark(40, FY1, "orange")
G = grundfeld(kegel=KEGEL)
POS1 = {"n2": (46, 42), "n3": (50, 22), "n4": (68, 32), "r5": (36, 30), "r6": (58, 46), "r7": (62, 16)}
POS2 = {"n2": (37, 20), "n3": (52, 28), "n4": (62, 40), "r5": (47, 9), "r6": (62, 16), "r7": (42, 42)}

u = {"title": "Funino über Kreuz", "code": "UE-530", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Torschuss", "Umschalten"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend"], "altersbereiche": ["U9-U11"],
 "duration_minutes": 15, "players_min": 6, "players_max": 8, "field_size": "25 x 20 m",
 "description": "Funino, also drei gegen drei auf vier Minitore, aber über Kreuz. Neon greift die Tore oben links und unten rechts an, Rot die Tore oben rechts und unten links. Geschossen wird nur aus der Schusszone. Ist eine Seite zu, geht es mit einem schnellen Seitenwechsel zum anderen Tor.",
 "organisation": ["Aufbauen: Funino, also drei gegen drei auf vier Minitore. Ein Feld von 25 mal 20 Metern, je zwei Minitore an der oberen und an der unteren Grundlinie, nahe den Ecken. Sechs Meter vor jeder Grundlinie eine gestrichelte Linie, das ist die Schusszone. Neben jedes Tor zwei Hütchen: neonfarbene an den Toren von Neon, orange an den Toren von Rot.",
  "Verteilen: Drei gegen drei ohne Torwart. Neon greift die Tore oben links und unten rechts an, Rot die Tore oben rechts und unten links. Der Trainer steht mit Ersatzbällen unten an der Ecke. Bei sieben oder acht Spielern spielt ihr vier gegen vier.",
  "Ablauf: Jedes Team greift seine zwei Tore über Kreuz an und verteidigt die anderen zwei. Ein Tor zählt nur, wenn aus der Schusszone geschossen wird. Ist eine Seite zu, schnell auf die andere wechseln. Ausball: Der Gegner dribbelt ein, kein Einwurf.",
  "Wertung/Wechsel: Jeder Treffer gibt einen Punkt. Danach dribbelt das andere Team von seinem Tor aus an. Nach drei Minuten kurze Pause, dann die Farben der Hütchen tauschen. Jüngere: größeres Feld. Stärkere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Seite zu? Schnell auf die andere", "Kopf hoch: Welches Tor ist frei?", "Rein in die Schusszone, dann schießen", "Verteidigen: beide Tore im Blick"],
 "materials": ["4 Minitore", "8 Hütchen, vier neon und vier orange", "Bälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Funino über Kreuz. Funino, also drei gegen drei auf vier Minitore, aber jedes Team greift zwei Tore über Kreuz an. Neon trifft oben links und unten rechts, Rot oben rechts und unten links. Geschossen wird nur aus der Schusszone.",
 "board": {"lines": G["lines"], "goals": G["goals"], "cones": G["cones"], "players": sp(POS), "balls": baelle(POS, "n2"),
  "steps": [
   S("Neon dribbelt an, Rot macht zu",
     "Neon dribbelt an und will hoch zum Tor oben links. Rot schiebt sofort rüber und macht die Seite zu. In der Mitte bietet sich ein Neon-Spieler an.",
     dr("n2", "b1", [37, 35]), mv("r5", [39, 26], delay=0.2), mv("r7", [40, 13], delay=0.3), mv("n3", [51, 31], delay=0.3)),
   S("Oben zu, also Seitenwechsel",
     "Oben ist es eng. Also Pass in die Mitte und gleich weiter nach rechts. Der dritte Neon-Spieler startet unten rechts in die Schusszone, direkt vor sein zweites Tor, und bekommt den Ball.",
     ps("b1", F((51, 31))), mv("n4", [64, 44], delay=0.3), ps("b1", F((64, 44)), after=True)),
   S("Aus der Schusszone: Punkt",
     "Er schießt aus der Schusszone ins Tor unten rechts, bevor der Rote dran ist. Das gibt einen Punkt für Team Neon.",
     mv("r6", [57, 47], delay=0.1), ps("b1", [61, 53.6])),
   S("Rot dribbelt am eigenen Tor an",
     "Nach dem Punkt holt sich Rot den Ball und dribbelt an seinem Tor wieder an. Jetzt greift Rot an, oben rechts oder unten links, und Neon muss schnell zurück.",
     mv("r6", [60.4, 50.5]), dr("r6", "b1", [54, 38], after=True), mv("n3", [46, 40], delay=0.5), mv("n2", [36, 44], delay=0.6))],
  "dims": G["dims"]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Alle vier Tore zählen für beide Teams. Nur in das Tor, in das zuletzt getroffen wurde, darf keiner schießen.",
    "Vier Tore, eins gesperrt",
    "Jedes Team darf jetzt in alle vier Tore treffen, nur nicht in das Tor, in das zuletzt getroffen wurde. Das ist gesperrt, bis der nächste Treffer fällt. So muss jeder ständig schauen, welches Tor gerade frei ist.",
    sp(POS1), baelle(POS1, "r6"),
    [S("Unten rechts ist gesperrt",
       "Der letzte Treffer fiel unten rechts, das Tor ist jetzt gesperrt. Rot dribbelt an und spielt nach links, weg vom Gedränge.",
       dr("r6", "b1", [52, 36]), mv("n2", [52, 42], delay=0.2), ps("b1", F((36, 30)), after=True), mv("n3", [44, 22], delay=0.6)),
     S("Oben links, Schusszone: Punkt",
       "Der Rote dribbelt hoch in die Schusszone und schießt ins Tor oben links. Das durfte vorher nur Neon. Jetzt gibt das einen Punkt für Team Rot, und ab sofort ist oben links gesperrt.",
       dr("r5", "b1", [34, 12]), mv("n3", [40, 16], delay=0.3), ps("b1", [39, 2.5], after=True))]),
  V("Steigerung", "Und jetzt die zweite Steigerung: Nach einem Treffer bleibt das Team am Ball und greift sofort die beiden anderen Tore an.",
    "Treffer, dann andere Tore",
    "Wer trifft, holt sich den Ball und greift sofort die beiden anderen Tore an. Die Ziele wechseln also nach jedem Treffer. Das Team ohne Ball muss blitzschnell umdenken und die neuen Tore zumachen.",
    sp(POS2), baelle(POS2, "n2"),
    [S("Oben links: Punkt",
       "Neon dribbelt in die Schusszone und trifft oben links. Das gibt einen Punkt für Team Neon.",
       dr("n2", "b1", [37, 12]), mv("r5", [44, 15], delay=0.2), ps("b1", [39.5, 2.5], after=True)),
     S("Sofort weiter auf die anderen Tore",
       "Neon bleibt am Ball und greift sofort die anderen zwei Tore an, oben rechts oder unten links. Rot muss blitzschnell umdenken und diese Tore zumachen.",
       mv("n2", [39, 6]), dr("n2", "b1", [51, 9], after=True), mv("r6", [58, 9], delay=0.3), mv("r7", [40, 47], delay=0.3),
       mv("n3", [57, 24], delay=0.5))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
