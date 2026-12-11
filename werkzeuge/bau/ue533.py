import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# UE-533, Spielform E-Jugend (eigene Übung nach Beschreibung, keine Rohdaten), Stand 11.12.2026.
# Funino-Grundfeld wie ue530.py (Block unten unverändert übernommen), Minitore normal an den Grundlinien. Neon greift oben an,
# Rot unten. Rund ums Feld sieben Bälle (b3-b9): rechts x 72,5 (vor der Längen-Maßlinie bei x 77), links x 27,5 nur unterhalb
# der Zonen-Maßlinie, oben und unten in der Lücke zwischen den Toren. Trainer mit Ersatzbällen unten links.
# Annahme: Bälle aus den Toren legt der Trainer wieder an den Rand. Wertungshinweis „Stärkere: Fassung eins“, weil Fassung zwei
# ein Coaching-Punkt ist. Zweikampf in Fassung zwei: Neon erobert den Konterball (abnehmen). Kein Sichtkegel.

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

G = grundfeld()
RAND = {"b3": (72.5, 12), "b4": (72.5, 28), "b5": (72.5, 44), "b6": (27.5, 26), "b7": (27.5, 38), "b8": (50, 1.8), "b9": (50, 55.5)}
def an(b): x, y = RAND[b]; return [round(x - 0.6, 1), round(y - 0.6, 1)]  # Spielerplatz am Randball
def sp(pos): return [P(i, team(i), x, y, i[1:]) for i, (x, y) in pos.items()] + [T]
def baelle(pos, wer): return [B("b1", *F(pos[wer]))] + [B(i, x, y) for i, (x, y) in RAND.items()] + ERSATZ
POS = {"n2": (44, 22), "n3": (60, 24), "n4": (34, 36), "r5": (34, 9), "r6": (54, 7), "r7": (62, 44)}
POS1 = {"n2": (36, 26), "n3": (46, 46), "n4": (64, 12), "r5": (44, 8), "r6": (56, 30), "r7": (66, 46)}
POS2 = {"n2": (44, 22), "n3": (57, 12), "n4": (34, 36), "r5": (34, 9), "r6": (66, 26), "r7": (60, 44)}

u = {"title": "Konter vom Rand", "code": "UE-533", "kind": "Spielform",
 "focuses": ["Umschalten", "Dribbling", "Zusammenspiel"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend"], "altersbereiche": ["U9-U11"],
 "duration_minutes": 15, "players_min": 6, "players_max": 8, "field_size": "25 x 20 m",
 "description": "Funino, also drei gegen drei auf vier Minitore, und rund ums Feld liegen viele Bälle. Fällt ein Tor, holt sich das Team, das den Gegentreffer bekommen hat, sofort einen Ball vom Rand und kontert. Die Torschützen müssen blitzschnell umschalten und verteidigen. Jeder Treffer aus der Schusszone gibt einen Punkt.",
 "organisation": ["Aufbauen: Funino, also drei gegen drei auf vier Minitore. Ein Feld von 25 mal 20 Metern, je zwei Minitore an der oberen und an der unteren Grundlinie, nahe den Ecken. Sechs Meter vor jeder Grundlinie eine gestrichelte Linie, das ist die Schusszone. Rund ums Feld liegen viele Bälle.",
  "Verteilen: Drei gegen drei ohne Torwart. Neon greift die zwei Tore oben an, Rot die zwei Tore unten. Der Trainer steht mit Ersatzbällen unten an der Ecke und legt Bälle nach. Bei sieben oder acht Spielern spielt ihr vier gegen vier.",
  "Ablauf: Ein Tor zählt nur aus der Schusszone. Fällt ein Tor, holt sich ein Spieler des Teams, das den Gegentreffer bekommen hat, sofort irgendeinen Ball vom Rand und dribbelt rein: Konter. Die Torschützen schalten sofort um und verteidigen. Ausball: Der Gegner dribbelt einen Ball vom Rand ein.",
  "Wertung/Wechsel: Jeder Treffer gibt einen Punkt. Bälle aus den Toren legt der Trainer wieder an den Rand. Nach drei Minuten Seiten tauschen. Jüngere: größeres Feld. Stärkere: Fassung eins."],
 "organisation_show": ORG,
 "coaching_points": ["Gegentor? Sofort Ball holen und los", "Nach dem eigenen Treffer sofort zurück", "Konter: schnell nach vorn, früh abschließen", "Kopf hoch: Wo liegt der nächste Ball am Rand?"],
 "materials": ["4 Minitore", "4 Hütchen", "10 Bälle und mehr", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Konter vom Rand. Funino, also drei gegen drei auf vier Minitore, und rund ums Feld liegen viele Bälle. Fällt ein Tor, holt sich das andere Team sofort einen Ball vom Rand und kontert.",
 "board": {"lines": G["lines"], "goals": G["goals"], "cones": G["cones"], "players": sp(POS), "balls": baelle(POS, "n2"),
  "steps": [
   S("Neon trifft aus der Schusszone",
     "Neon spielt in die Schusszone, und der Neon-Spieler schießt oben rechts ins Tor. Das gibt einen Punkt für Team Neon.",
     mv("n3", [57, 12]), ps("b1", F((57, 12)), after=True), ps("b1", [60.5, 2.5], after=True)),
   S("Sofort Ball vom Rand: Konter",
     "Jetzt bloß nicht warten. Ein Roter holt sich sofort einen Ball vom Rand und dribbelt rein. Konter!",
     mv("r6", an("b3")), dr("r6", "b3", [63, 26], after=True), mv("r5", [42, 30], delay=0.3), mv("n3", [58, 20], delay=0.6)),
   S("Neon muss umschalten",
     "Die Neon-Spieler stehen noch oben und müssen zurück. Zu spät. Der Rote spielt in die Schusszone unten.",
     dr("r6", "b3", [60, 34]), ps("b3", F(POS["r7"]), after=True), mv("n2", [50, 38], delay=0.1), mv("n3", [64, 30], delay=0.2)),
   S("Konter: Punkt, Neon holt Ball",
     "Und der schießt ins Tor unten rechts. Das gibt einen Punkt für Team Rot. Und jetzt holt sich Neon sofort einen Ball vom Rand, und der nächste Konter läuft.",
     ps("b3", [59, 53.6]), mv("n2", [56, 46], delay=0.1), mv("n4", an("b7"), delay=0.4), dr("n4", "b7", [38, 30], after=True))],
  "dims": G["dims"]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Wer einen Ball ins Aus spielt, holt ihn selbst zurück. So lange spielt sein Team in Unterzahl.",
    "Ausball selbst zurückholen",
    "Wer den Ball ins Aus spielt, holt ihn selbst und legt ihn wieder an den Rand. Solange er weg ist, spielt sein Team zu zweit gegen drei. Der Gegner dribbelt sofort einen Ball vom Rand ein und nutzt die Überzahl.",
    sp(POS1), baelle(POS1, "r6"),
    [S("Ball ins Aus",
       "Der Rote will rechts rüberspielen, aber der Ball rollt ins Aus.",
       ps("b1", [75, 21])),
     S("Selbst holen, Neon dribbelt ein",
       "Jetzt muss er den Ball selbst holen und an den Rand legen. Gleichzeitig dribbelt Neon links mit einem Ball vom Rand ein. Drei gegen zwei.",
       mv("r6", [74.4, 20.4]), dr("r6", "b1", [72, 18], after=True),
       mv("n2", an("b6"), delay=0.1), dr("n2", "b6", [38, 20], after=True)),
     S("Überzahl nutzen: Punkt",
       "Neon spielt nach rechts in die Schusszone, und der Neon-Spieler schießt. Das gibt einen Punkt für Team Neon. Erst wenn der Ball am Rand liegt, ist der Rote wieder dabei.",
       ps("b6", F(POS1["n4"])), ps("b6", [61, 2.5], after=True), mv("r5", [52, 10], delay=0.2))]),
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Nach dem eigenen Treffer sofort zurück und die Mitte zumachen. Nicht jubeln und stehen bleiben.",
    "Treffer? Sofort zurück",
    "Nach dem eigenen Treffer kommt der Konter sofort. Also nicht jubeln und stehen bleiben, sondern zurücklaufen und die Mitte zumachen. Wer am nächsten dran ist, läuft den Roten mit dem Ball an.",
    sp(POS2), baelle(POS2, "n3"),
    [S("Punkt, und sofort zurück",
       "Neon trifft oben rechts, das gibt einen Punkt für Team Neon. Und sofort laufen alle drei zurück in die Mitte.",
       ps("b1", [60.5, 2.5]), mv("n3", [56, 26], after=True), mv("n2", [48, 32], delay=0.5), mv("n4", [42, 40], delay=0.5)),
     S("Mitte zu, Ball erobert",
       "Der Rote holt sich einen Ball vom Rand und will kontern. Aber die Mitte ist zu. Ein Neon-Spieler geht drauf und erobert den Ball.",
       mv("r6", an("b4")), dr("r6", "b4", [63, 32], after=True), abnehmen("n3", "b4", [54, 22], after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
