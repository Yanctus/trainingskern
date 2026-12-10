import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung, kein Original, Stand 10.12.2026). Alle Altersstufen. 25 x 25 m, Feld x 26-74, y 4-52.
# Drei Paare mit je einem Ball, jedes Paar eine Farbe (Neon, Rot, Blau), weil die Paare gegeneinander um die meisten Punkte
# spielen. Acht Hütchentore (2 m = 4 Einheiten). Die Tore sind aus den Pässen berechnet: Mitte = Mitte des Passwegs,
# Hütchen quer zum Pass (so geht jeder Pass genau durch die Tormitte). Zwei Tore bleiben in der Grundform frei.
# Fassung 1: höchstens zwei Kontakte. Fassung 2 (Ältere): ein Paar ohne Ball (Pink) stellt passiv Tore zu; gezeigt bei Neon.
# Kein Sichtkegel (der Text nennt kein Schauen), kein Zweikampf.
FX0, FX1, FY0, FY1 = 26, 74, 4, 52
T = P("T", "c", 14, 40, "T")
ERSATZ = [B("s1", 17.5, 40.5), B("s2", 10.5, 40.5)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "25 m")
TEAM = {"n": "a", "r": "b", "d": "d", "e": "e"}
POS = {"n2": (30, 14), "n3": (50, 8), "r12": (60, 8), "r13": (70, 24), "d22": (32, 44), "d23": (50, 50)}
PINK = {"e31": (39, 5), "e32": (59, 37)}
def sp(extra=None):
    d = dict(POS); d.update(extra or {})
    return [P(i, TEAM[i[0]], x, y, i[1:]) for i, (x, y) in d.items()] + [T]
BALLS = [B("b2", 30.6, 14.6), B("b12", 60.6, 8.6), B("b22", 32.6, 44.6)] + ERSATZ
def fu(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
def pruefball(f, t):
    # so rechnet linienpruefung den Ball nach dem Dribbling (1,6 vor dem Ziel)
    d = ((t[0] - f[0]) ** 2 + (t[1] - f[1]) ** 2) ** 0.5 or 1
    return (t[0] + (t[0] - f[0]) / d * 1.6, t[1] + (t[1] - f[1]) / d * 1.6)
def mitte(f, t):
    # Torplatz nach einem Dribbling: Mitte zwischen App-Ball und Prüf-Ball, damit der Pass in beiden Rechnungen durchs Tor geht
    a, b = ahead(f, t), pruefball(f, t)
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
def ahead(f, t):
    d = ((t[0] - f[0]) ** 2 + (t[1] - f[1]) ** 2) ** 0.5 or 1
    ux, uy = (t[0] - f[0]) / d, (t[1] - f[1]) / d
    return (t[0] + ux * 2.2, t[1] + max(uy * 2.2, 0) + 1.5)
def tor(a, b):
    # Hütchentor genau in der Mitte des Passwegs a -> b, quer dazu, 4 Einheiten breit
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]; L = (dx * dx + dy * dy) ** 0.5
    nx, ny = -dy / L * 2, dx / L * 2
    return [C(round(mx + nx, 1), round(my + ny, 1)), C(round(mx - nx, 1), round(my - ny, 1))]
# Erster Pass jedes Paares: der Partner läuft sich frei
FREI = {"n3": (47, 14), "r13": (61, 26), "d23": (46, 46)}
P1 = {"b2": ((30.6, 14.6), fu(FREI["n3"])), "b12": ((60.6, 8.6), fu(FREI["r13"])), "b22": ((32.6, 44.6), fu(FREI["d23"]))}
# Zweiter Pass: Annahme und Mitnahme zum nächsten Tor, der Partner läuft auf die andere Seite
MIT = {"n3": (44, 24), "r13": (66, 36), "d23": (42, 36)}
BALL2 = {i: mitte(FREI[i], MIT[i]) for i in MIT}
ZIEL2 = {"n2": (56, 30), "r12": (54, 46), "d22": (30, 30)}
WEG2 = {"n2": [(36, 20), (56, 23)], "r12": [(53, 14)], "d22": []}   # Zwischenpunkte der Läufe
PAAR = {"n2": ("n3", "b2"), "r12": ("r13", "b12"), "d22": ("d23", "b22")}
P2 = {b: (BALL2[m], fu(ZIEL2[p])) for p, (m, b) in PAAR.items()}
# Fassung 2: Neon dribbelt, Pink stellt das Tor zu, Neon spielt durch ein anderes (Tor X)
F2_DR = (33, 18)
F2_LAUF = (46, 30)
X = (mitte(POS["n2"], F2_DR), fu(F2_LAUF))
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + [c for a, b in list(P1.values()) + list(P2.values()) + [X] for c in tor(a, b)] \
        + [C(68, 10), C(68, 14)]
def laufweg(i, delay):
    pts = WEG2[i] + [ZIEL2[i]]
    return [mv(i, list(p), **({"delay": delay} if k == 0 else {"after": True})) for k, p in enumerate(pts)]

def erster_pass(delay=0.4):
    out = []
    for p, (m, b) in PAAR.items():
        out += [mv(m, list(FREI[m]), delay=delay), ps(b, P1[b][1], after=True)]
    return out
def mitnahme(delay=0.4):
    return [dr(m, b, list(MIT[m]), delay=delay) for p, (m, b) in PAAR.items()] + [m for p in PAAR for m in laufweg(p, delay + 0.3)]
def zweiter_pass(delay=0.4, nach_lauf=False):
    return [ps(b, P2[b][1], delay=delay) for p, (m, b) in PAAR.items()]

u = {"title": "Pass durchs Hütchentor", "code": "UE-500", "kind": "Spielform",
 "focuses": ["Erwärmung", "Passspiel"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 6, "players_max": 20,
 "field_size": "25 x 25 m",
 "description": "Im Feld stehen viele kleine Hütchentore. Die Spieler bewegen sich zu zweit mit einem Ball frei im Feld und passen sich den Ball durch ein Tor zu, jeder Pass durch ein Tor gibt einen Punkt. Durch dasselbe Tor darf ein Paar nie zweimal hintereinander spielen. Welches Paar hat nach zwei Minuten die meisten Punkte?",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 25 Metern, an jeder Ecke ein Hütchen. Im Feld verteilt viele Hütchentore, jedes zwei Meter breit, hier sind es acht.",
  "Verteilen: Paare mit je einem Ball, jedes Paar mit eigener Leibchenfarbe. Hier siehst du drei Paare, es dürfen gern mehr sein. Der Trainer steht mit Ersatzbällen am Rand und stoppt die Zeit.",
  "Ablauf: Die Paare bewegen sich frei. Der Partner ohne Ball läuft sich hinter einem freien Tor an, und der Ball geht flach durchs Tor zu ihm. Er nimmt den Ball mit, sucht das nächste Tor, und der andere läuft sich dort frei.",
  "Wertung/Wechsel: Jeder Pass durch ein Tor gibt einen Punkt, nie zweimal hintereinander durch dasselbe Tor. Nach zwei Minuten wird gezählt, dann eine Runde locker. Jüngere: breitere Tore, mehr Zeit. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Kopf hoch, welches Tor ist frei?", "Flach und genau passen, mit der Innenseite", "Hinter dem Tor anbieten, nicht davor", "Den Ball mit dem ersten Kontakt zum nächsten Tor mitnehmen"],
 "materials": ["4 Hütchen für das Feld", "16 Hütchen für acht Tore", "1 Ball pro Paar", "Leibchen in mehreren Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Pass durchs Hütchentor. Zu zweit mit einem Ball, und jeder Pass durch ein Tor gibt einen Punkt. Hier siehst du drei Paare, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "cones": CONES, "players": sp(), "balls": BALLS, "dims": DIMS,
  "steps": [
   S("Freilaufen, Pass durchs Tor", "Der Partner ohne Ball läuft sich hinter einem freien Tor frei. Dann geht der Pass flach durchs Tor, und das gibt einen Punkt.", *erster_pass()),
   S("Mitnehmen, nächstes Tor suchen", "Er nimmt den Ball mit zum nächsten Tor. Sein Partner läuft schon auf die andere Seite und bietet sich an.", *mitnahme()),
   S("Wieder durchs Tor: Punkt", "Wieder durchs Tor, und wieder gibt das einen Punkt für das Paar. Nie zweimal hintereinander dasselbe Tor. Nach zwei Minuten wird gezählt, und das Paar mit den meisten Punkten gewinnt.", *zweiter_pass())]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Jeder hat höchstens zwei Kontakte.", "Höchstens zwei Kontakte",
    "Jeder darf den Ball höchstens zweimal berühren. Der erste Kontakt nimmt den Ball schon Richtung nächstes Tor mit, der zweite ist der Pass. Der Partner muss sich darum früher freilaufen.",
    sp(), BALLS,
    [S("Pass durchs Tor", "Der Partner läuft sich frei, und der Ball geht durchs Tor zu ihm.", *erster_pass()),
     S("Mitnehmen und passen, zwei Kontakte", "Mit dem ersten Kontakt mitnehmen, mit dem zweiten gleich wieder durchs nächste Tor. Der Partner muss dafür schon früh unterwegs sein.",
       *mitnahme(0.2), *[ps(b, P2[b][1], delay=2.6) for p, (m, b) in PAAR.items()])]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Ein Paar ohne Ball stellt Tore zu, nur durch Hineinstellen.", "Ein Paar stellt Tore zu",
    "Ein Paar spielt ohne Ball. Diese beiden stellen sich in Tore und machen sie so zu, angreifen dürfen sie nicht. Die anderen müssen schauen, welches Tor gerade frei ist, und dorthin spielen. Nach einer Minute wechselt das Paar ohne Ball.",
    sp(PINK), BALLS,
    [S("Pink stellt das Tor zu", "Hier siehst du es bei Neon. Er dribbelt aufs Tor zu, doch ein Pinker stellt sich hinein. Das Tor ist zu.",
       dr("n2", "b2", list(F2_DR), delay=0.6), mv("e31", [39.1, 14.6], delay=0.6), mv("e32", [60.8, 41], delay=1.0)),
     S("Anderes Tor, Pass: Punkt", "Also sofort ein anderes Tor. Der Partner läuft sich dahinter frei, und der Pass geht durch. Das gibt einen Punkt für Team Neon.",
       mv("n3", list(F2_LAUF), delay=0.4), ps("b2", X[1], after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
