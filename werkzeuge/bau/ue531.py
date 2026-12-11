import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# UE-531, Spielform E-Jugend (eigene Übung nach Beschreibung, keine Rohdaten), Stand 11.12.2026.
# Funino-Grundfeld wie ue530.py (Block unten unverändert übernommen), hier mit grundfeld(umgedreht=True): Minitore AUF den
# Schusszonenlinien (y 15,5 und 40,5), Öffnung zur Grundlinie (oben side "bottom", unten side "top"). Schussziele dann
# oben y 17,1 (von oben hinein), unten y 39 (von unten hinein). Neon greift oben an, Rot unten.
# Annahme: Nach einem Treffer holt sich das andere Team den Ball aus dem Tor und greift sofort an (wie „von seinem Tor aus“ in UE-530).
# Fassung zwei: nur Markierungshütchen (mit id) an der Innenseite jedes Tores, neon = Tor von Neon, orange = Tor von Rot.
# Sichtkegel nur in Fassung eins (Ballführender schaut hoch, dann Pass hinters Tor).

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

TO = {x: (x, 17.1) for x in TX}   # Schussziel in die umgedrehten Tore oben (von oben hinein)
TU = {x: (x, 39) for x in TX}     # unten (von unten hinein)
def sp(pos): return [P(i, team(i), x, y, i[1:]) for i, (x, y) in pos.items()] + [T]
def baelle(pos, wer): return [B("b1", *F(pos[wer]))] + ERSATZ
G = grundfeld(umgedreht=True)
POS = {"n2": (48, 38), "n3": (36, 30), "n4": (66, 30), "r5": (38, 8), "r6": (56, 6), "r7": (50, 22)}
POS1 = {"n2": (50, 36), "n3": (36, 30), "n4": (66, 44), "r5": (38, 8), "r6": (62, 5), "r7": (62, 24)}
POS2 = {"n2": (50, 28), "n3": (34, 28), "n4": (66, 30), "r5": (38, 8), "r6": (52, 46), "r7": (50, 12)}
def mk(i, x, y, c): return C(x, y, c, id=i)
KEGEL2 = [mk("k1", 45.5, ZO, "neon"), mk("k2", 54.5, ZO, "orange"), mk("k3", 45.5, ZU, "orange"), mk("k4", 54.5, ZU, "neon")]

u = {"title": "Funino mit umgedrehten Toren", "code": "UE-531", "kind": "Spielform",
 "focuses": ["Dribbling", "Torschuss", "Zusammenspiel"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend"], "altersbereiche": ["U9-U11"],
 "duration_minutes": 15, "players_min": 6, "players_max": 8, "field_size": "25 x 20 m",
 "description": "Funino, also drei gegen drei auf vier Minitore, aber die Tore sind umgedreht. Sie stehen auf der Linie der Schusszone, und die Öffnung zeigt zur Grundlinie. Wer treffen will, muss hinter das Tor dribbeln oder einen Mitspieler dort anspielen. Jeder Treffer gibt einen Punkt.",
 "organisation": ["Aufbauen: Funino, also drei gegen drei auf vier Minitore. Ein Feld von 25 mal 20 Metern, sechs Meter vor jeder Grundlinie eine gestrichelte Linie. Auf diese Linie kommen je zwei Minitore, umgedreht: Die Öffnung zeigt zur Grundlinie, nicht zur Mitte.",
  "Verteilen: Drei gegen drei ohne Torwart. Neon greift die zwei Tore oben an, Rot die zwei Tore unten. Der Trainer steht mit Ersatzbällen unten an der Ecke. Bei sieben oder acht Spielern spielt ihr vier gegen vier.",
  "Ablauf: Getroffen wird nur von hinten, also aus dem Raum zwischen Tor und Grundlinie. Dahin kommt man außen am Tor vorbei, durch die Lücke zwischen den Toren oder mit einem Pass zum Mitspieler. Ausball: Der Gegner dribbelt ein, kein Einwurf.",
  "Wertung/Wechsel: Jeder Treffer gibt einen Punkt. Danach holt sich das andere Team den Ball aus dem Tor und greift sofort an. Nach drei Minuten Seiten tauschen. Jüngere: größeres Feld. Stärkere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Hinters Tor: außen vorbei oder durch die Lücke", "Partner startet hinters Tor, dann Pass", "Hinter dem Tor ruhig bleiben, genau schießen", "Verteidigen: den Raum hinter dem Tor zumachen"],
 "materials": ["4 Minitore", "8 Hütchen, davon zwei neon", "Bälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Funino mit umgedrehten Toren. Funino, also drei gegen drei auf vier Minitore, aber die Tore stehen auf der Linie der Schusszone und schauen zur Grundlinie. Getroffen wird also nur von hinten.",
 "board": {"lines": G["lines"], "goals": G["goals"], "cones": G["cones"], "players": sp(POS), "balls": baelle(POS, "n2"),
  "steps": [
   S("Neon spielt nach außen",
     "Neon greift nach oben an. Der Ball geht nach außen, zum Neon-Spieler auf der rechten Seite. Rot schiebt rüber.",
     ps("b1", F(POS["n4"])), mv("r7", [58, 25], delay=0.3), mv("n3", [40, 24], delay=0.3)),
   S("Außen vorbei, hinters Tor",
     "Er dribbelt außen am Tor vorbei und biegt hinter das Tor ab. Der Rote dahinter kommt einen Schritt zu spät.",
     dr("n4", "b1", [67, 13]), dr("n4", "b1", [63, 9], after=True), mv("r6", [55, 11], delay=0.6), mv("r7", [60, 26], delay=0.2)),
   S("Von hinten ins Tor: Punkt",
     "Jetzt hat er freie Bahn und schießt von hinten ins Tor. Das gibt einen Punkt für Team Neon.",
     ps("b1", [60.5, 17.1])),
   S("Rot holt den Ball und greift an",
     "Nach dem Punkt holt sich Rot den Ball aus dem Tor und greift sofort an, jetzt auf die Tore unten. Neon muss schnell zurück und hinter die eigenen Tore.",
     mv("r6", [59.5, 13.5]), dr("r6", "b1", [51, 11], after=True), dr("r6", "b1", [50, 24], after=True),
     mv("n3", [44, 32], delay=0.5), mv("n2", [52, 44], delay=0.6))],
  "dims": G["dims"]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Trifft einer mit dem ersten Kontakt nach einem Pass, zählt der Treffer doppelt.",
    "Direkt nach Pass doppelt",
    "Ein Treffer direkt nach einem Pass, also mit dem ersten Kontakt, gibt zwei Punkte. Darum lohnt es sich, ohne Ball hinter das Tor zu starten. Der Ballführende schaut hoch und spielt genau in den Lauf.",
    sp(POS1), baelle(POS1, "n2"),
    [S("Ohne Ball hinters Tor starten",
       "Der Ballführende dribbelt an. Sein Partner startet durch die Lücke zwischen den Toren nach hinten.",
       dr("n2", "b1", [50, 29]), mv("r7", [57, 28], delay=0.2), mv("n3", [47, 22], delay=0.1), mv("n3", [48, 9], after=True)),
     S("Pass, direkt rein: zwei Punkte",
       "Der Ballführende schaut hoch und spielt ihn an. Der schießt direkt, mit dem ersten Kontakt, ins Tor. Das gibt zwei Punkte für Team Neon.",
       bl("n2", F((48, 9))), ps("b1", F((48, 9)), after=True), ps("b1", [41, 17.1], after=True), mv("r5", [42, 8], delay=0.4))]),
  V("Steigerung", "Und jetzt die zweite Steigerung: Jedes Team greift nur noch zwei Tore über Kreuz an.",
    "Zwei Tore über Kreuz",
    "Neon greift nur noch die Tore oben links und unten rechts an, Rot oben rechts und unten links. Neben jedes Tor kommt ein Hütchen in der Farbe des Teams, das dort treffen darf. Jetzt muss man auch mal nach hinten spielen, um hinter das zweite Tor zu kommen.",
    sp(POS2), baelle(POS2, "n2"),
    [S("Oben links ist zu",
       "Oben links passt Rot gut auf. Also dribbelt der Neon-Spieler kurz an und spielt dann nach rechts, raus aus dem Gedränge.",
       dr("n2", "b1", [47, 24]), mv("r7", [48, 18], delay=0.2), ps("b1", F(POS2["n4"]), after=True)),
     S("Unten rechts von hinten: Punkt",
       "Der Neon-Spieler dribbelt außen vorbei, hinter das Tor unten rechts, und schießt von hinten rein. Das gibt einen Punkt für Team Neon.",
       dr("n4", "b1", [67, 45]), dr("n4", "b1", [63, 48], after=True), mv("r6", [56, 46], delay=0.4), ps("b1", list(TU[60]), after=True))],
    cones=KEGEL2)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
