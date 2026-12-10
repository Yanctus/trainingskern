import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung nach Normans Beschreibung, keine Vorlage), Stand 10.12.2026. Alle Altersstufen.
# Drei Gassen übereinander (je 5 m = 14 Einheiten, 2,8 Einheiten je Meter), Hütchen an den Gassen-Enden bei x 46,5.
# Angreifer Neon (2-4) links, Verteidiger Rot (12-14) rechts, 9 Einheiten (gut 3 m) auseinander; sie stehen sich in x
# gegenüber, damit sie sich in 3D nicht verdecken. „Seitlich“ ist hier die Bewegung entlang der Gasse (in y).
# Fassung 2: gestrichelte Linie 5 m hinter den Angreifern (x 28). Annahme: Fängt der Verteidiger den Angreifer vor der Linie,
# gibt das einen Punkt für den Verteidiger. Kein Sichtkegel (Verteidiger beobachten nur).
AGES = ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"]
ALT = ["U9-U11", "U12-U14", "U15-U17", "U18+"]
T = P("T", "c", 74, 28, "T")
ERSATZ = [B("s1", 77.5, 32.5), B("s2", 74.5, 33.5)]
XA, XV, XH = 42, 51, 46.5
LANES = [(4, 18), (21, 35), (38, 52)]
MITTE = [11, 28, 45]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sp():
    return ([P(f"n{i + 2}", "a", XA, y, str(i + 2)) for i, y in enumerate(MITTE)]
            + [P(f"r{i + 12}", "b", XV, y, str(i + 12)) for i, y in enumerate(MITTE)] + [T])
CONES = [C(XH, y) for a, b in LANES for y in (a + 0.5, b - 0.5)]
DIMS = [{"x1": 62, "y1": 38, "x2": 62, "y2": 52, "text": "5 m"}]
def spiegeln(ziele, mitball=False, lag=0.15, t0=0):
    """ziele = Ziel-y je Paar; alle Paare gleichzeitig, der Verteidiger folgt mit kurzer Verzögerung."""
    out = []
    for i, y in enumerate(ziele):
        d = round(t0 + 0.05 * i, 2) or None
        if mitball:
            out.append(dr(f"n{i + 2}", f"b{i + 1}", [XA, y], delay=d))
        else:
            out.append(mv(f"n{i + 2}", [XA, y], delay=d))
        out.append(mv(f"r{i + 12}", [XV, y], delay=round(t0 + 0.05 * i + lag, 2)))
    return out

u = {"title": "Spiegeln im Abwehrstand", "code": "UE-516", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Verteidigen", "1 gegen 1"], "age_groups": AGES, "altersbereiche": ALT,
 "duration_minutes": 15, "players_min": 4, "players_max": 20, "field_size": "Gassen 5 m breit",
 "description": "Paare stehen sich in einer Gasse zwischen zwei Hütchen gegenüber. Der Angreifer bewegt sich seitlich hin und her, der Verteidiger spiegelt ihn im Abwehrstand. Nach dreißig Sekunden tauschen die Rollen. So lernt jeder, schnell und sauber seitlich zu verteidigen.",
 "organisation": ["Aufbauen: Für jedes Paar eine Gasse, fünf Meter breit, mit zwei Hütchen an den Enden. Die Gassen liegen nebeneinander.",
  "Verteilen: Die Paare stehen sich in ihrer Gasse gegenüber, gut drei Meter auseinander: der Angreifer von Team Neon, der Verteidiger von Team Rot. Hier siehst du drei Paare, es dürfen gern mehr sein. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Der Angreifer geht seitlich hin und her und wechselt Richtung und Tempo. Der Verteidiger spiegelt ihn im Abwehrstand: seitlich, leicht in den Knien, die Füße kreuzen nicht.",
  "Wertung/Wechsel: Ziel ist, immer genau gegenüber zu bleiben. Nach dreißig Sekunden tauschen die Rollen, dazwischen kurz locker. Jüngere: langsamer und mit Pausen. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Leicht in den Knien, Gewicht auf den Fußballen", "Seitlich gehen, die Füße nicht kreuzen", "Immer genau gegenüber bleiben", "Auf die Hüfte des Angreifers schauen, nicht auf die Füße"],
 "materials": ["2 Hütchen pro Paar", "1 Ball pro Paar für die Steigerung"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Spiegeln im Abwehrstand. Paare stehen sich gegenüber. Der Angreifer geht seitlich hin und her, und der Verteidiger spiegelt jede Bewegung im Abwehrstand.",
 "board": {"lines": [], "goals": [], "cones": CONES, "players": sp(), "balls": ERSATZ,
  "steps": [
   S("Seitlich los, er spiegelt", "Die Paare stehen sich zwischen zwei Hütchen gegenüber, hier siehst du drei. Der Angreifer von Team Neon geht seitlich los, und der Verteidiger spiegelt ihn.",
     *spiegeln([7, 32, 41])),
   S("Abwehrstand, Füße nicht kreuzen", "Jetzt in die andere Richtung. Der Verteidiger bleibt im Abwehrstand, leicht in den Knien. Er geht seitlich und kreuzt die Füße nicht.",
     *spiegeln([15, 24, 49])),
   S("Tempo wechseln", "Der Angreifer wechselt das Tempo. Ein kurzer Schritt, dann schnell zurück. Der Verteidiger bleibt dran.",
     *spiegeln([12, 30, 46]), *spiegeln([6, 23, 50], t0=1.0)),
   S("Gegenüber bleiben, dann tauschen", "Das Ziel: immer genau gegenüber bleiben. Nach dreißig Sekunden tauschen die Rollen, und mit jeder Runde wird's etwas schneller.",
     *spiegeln(MITTE))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Der Angreifer dribbelt mit Ball.", "Angreifer mit Ball",
    "Der Angreifer hat jetzt einen Ball und dribbelt seitlich hin und her, mit Sohle und Innenseite. Der Verteidiger spiegelt weiter im Abwehrstand. Er greift noch nicht an.",
    sp(), [B(f"b{i + 1}", *fu(XA, y)) for i, y in enumerate(MITTE)] + ERSATZ,
    [S("Mit Ball seitlich", "Der Angreifer zieht den Ball seitlich mit. Der Verteidiger geht mit und bleibt im Abwehrstand.",
       *spiegeln([7, 32, 41], mitball=True)),
     S("Richtungswechsel mit Ball", "Ein Richtungswechsel mit der Sohle, und zurück. Der Verteidiger bleibt genau gegenüber, die Füße kreuzen nicht.",
       *spiegeln([15, 24, 49], mitball=True))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Auf Pfiff sprintet der Angreifer zur Linie, und der Verteidiger will ihn vorher fangen.", "Pfiff: Sprint zur Linie",
    "Fünf Meter hinter den Angreifern liegt eine Linie. Auf Pfiff dreht der Angreifer um und sprintet zur Linie. Der Verteidiger setzt nach und will ihn vorher fangen, also berühren.",
    sp(), ERSATZ,
    [S("Spiegeln, warten auf den Pfiff", "Erst wird ganz normal gespiegelt. Alle warten auf den Pfiff.",
       *spiegeln([8, 31, 42])),
     S("Pfiff! Sprint und fangen", "Pfiff! Die Angreifer drehen um und sprinten zur Linie. Oben erwischt der Verteidiger ihn noch, das gibt einen Punkt für den Verteidiger.",
       mv("n2", [33, 8]), mv("r12", [37, 8], delay=0.15), mv("n3", [26.5, 31], delay=0.05), mv("r13", [33, 31], delay=0.25),
       mv("n4", [26.5, 42], delay=0.1), mv("r14", [34, 42], delay=0.3))],
    lines=[line(28, 4, 28, 52)])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
