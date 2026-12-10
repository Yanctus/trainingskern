import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung, kein Original, Stand 10.12.2026). Alle Altersstufen. 20 x 20 m, Feld x 26-74, y 4-52.
# Sechs Spieler (alle Team Neon, jeder mit Ball), fünf Reifen als Inseln (einer weniger als Spieler). Auf Pfiff stoppt jeder
# seinen Ball in einem freien Reifen; wer keine Insel findet, dribbelt einmal ums Feld (Zusatzaufgabe) und spielt weiter.
# Wertung: Wer nie eine Zusatzaufgabe hatte, gewinnt. Fassung 1: Stoppen nur mit der Sohle, Fuß auf dem Ball.
# Fassung 2 (Ältere): zwei Inseln weniger (vier Reifen, eigene cones mit id), Dribbling nur mit der Außenseite.
# Kein Sichtkegel, kein Zweikampf.
FX0, FX1, FY0, FY1 = 26, 74, 4, 52
T = P("T", "c", 14, 40, "T")
ERSATZ = [B("s1", 17.5, 40.5), B("s2", 10.5, 40.5)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
RINGE = [(38, 16), (62, 16), (50, 28), (38, 40), (62, 40)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + [ring(x, y) for x, y in RINGE]
DIMS = dims(FX0, FX1, FY0, FY1, "20 m", "20 m")
POS = {"n2": (31, 9), "n3": (50, 9), "n4": (69, 9), "n5": (31, 28), "n6": (69, 28), "n7": (50, 47)}
def sp(): return [P(i, "a", x, y, i[1:]) for i, (x, y) in POS.items()] + [T]
def bl0(): return [B("b" + i[1:], round(x + 0.6, 1), round(y + 0.6, 1)) for i, (x, y) in POS.items()] + ERSATZ
def ahead(f, t):
    d = ((t[0] - f[0]) ** 2 + (t[1] - f[1]) ** 2) ** 0.5 or 1
    ux, uy = (t[0] - f[0]) / d, (t[1] - f[1]) / d
    return (t[0] + ux * 2.2, t[1] + max(uy * 2.2, 0) + 1.5)
def insel(f, r):
    # Ziel des Dribblings so wählen, dass der Ball (wie in der App) mitten im Reifen r liegt
    t = r
    for _ in range(8):
        a = ahead(f, t)
        t = (t[0] + r[0] - a[0], t[1] + r[1] - a[1])
    return [round(t[0], 1), round(t[1], 1)]
def dribbeln(ziele, delay, bend=0): return [dr(i, "b" + i[1:], list(p), delay=delay, bend=bend) for i, p in ziele.items()]
D1 = {"n2": (30, 22), "n3": (44, 21), "n4": (56, 9), "n5": (44, 35), "n6": (70, 40), "n7": (56, 33)}
ZIEL = {"n2": RINGE[0], "n3": RINGE[2], "n4": RINGE[1], "n5": RINGE[3], "n7": RINGE[4]}
REIN = {i: insel(D1[i], r) for i, r in ZIEL.items()}
RAUS = {"n2": (31, 25), "n3": (57, 22), "n4": (69, 10), "n5": (31, 46), "n7": (52, 46)}
UMS_FELD = [(70, 55), (23, 55), (23, 1.5), (77, 1.5), (77, 46), (68, 46)]
# Fassung 2: vier Reifen (der mittlere fehlt), n3 und n6 gehen leer aus
RINGE2 = [r for r in RINGE if r != (50, 28)]
CONES2 = [dict(c, id="h%d" % k) for k, c in enumerate(ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + [ring(x, y) for x, y in RINGE2])]

u = {"title": "Ball auf die Insel", "code": "UE-495", "kind": "Spielform",
 "focuses": ["Erwärmung", "Dribbling"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 6, "players_max": 16,
 "field_size": "20 x 20 m",
 "description": "Im Feld liegen Reifen als Inseln, einer weniger, als Spieler da sind. Alle dribbeln zwischen den Inseln, und auf Pfiff stoppt jeder seinen Ball in einem freien Reifen. Wer keine Insel findet, dribbelt einmal ums Feld und spielt dann sofort wieder mit. Wer nie eine Zusatzaufgabe hatte, gewinnt.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 20 Metern, an jeder Ecke ein Hütchen. Im Feld verteilt liegen Reifen, einer weniger als Spieler.",
  "Verteilen: Jeder Spieler hat einen Ball. Hier siehst du sechs Spieler und fünf Inseln, es dürfen gern mehr sein. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Alle dribbeln zwischen den Inseln. Auf Pfiff stoppt jeder seinen Ball in einem freien Reifen, pro Insel nur ein Ball. Wer leer ausgeht, dribbelt einmal ums Feld und ist dann wieder dabei.",
  "Wertung/Wechsel: Wer nie eine Zusatzaufgabe hatte, gewinnt. Niemand scheidet aus, nach jedem Pfiff dribbeln alle wieder raus. Jüngere: so viele Inseln wie Spieler, dann einen Reifen wegnehmen. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Kopf hoch, wo ist die nächste freie Insel?", "Ball eng führen, damit er im Reifen liegen bleibt", "Kurz vor dem Reifen das Tempo rausnehmen", "Nach dem Pfiff schnell, aber kontrolliert"],
 "materials": ["4 Hütchen", "Reifen (einer weniger als Spieler)", "1 Ball pro Spieler"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Ball auf die Insel. Die Reifen sind die Inseln, und es gibt immer eine zu wenig. Auf Pfiff muss jeder seinen Ball in eine freie Insel bringen. Hier siehst du sechs Spieler, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "cones": CONES, "players": sp(), "balls": bl0(), "dims": DIMS,
  "steps": [
   S("Alle dribbeln zwischen den Inseln", "Alle dribbeln locker zwischen den Inseln. Viele kleine Kontakte, und der Kopf bleibt oben.", *dribbeln(D1, 0.6)),
   S("Pfiff: Ball in eine freie Insel", "Jetzt der Pfiff. Jeder sucht sich eine freie Insel und stoppt seinen Ball genau im Reifen. Einer kommt zu spät, seine Insel ist schon besetzt.",
     *dribbeln(REIN, 1.2), dr("n6", "b6", [66, 44], delay=1.6)),
   S("Keine Insel: einmal ums Feld", "Er holt sich eine Zusatzaufgabe und dribbelt einmal außen ums ganze Feld. Danach ist er sofort wieder dabei.",
     *[dr("n6", "b6", list(p), **({"delay": 0.4} if k == 0 else {"after": True})) for k, p in enumerate(UMS_FELD[:3])]),
   S("Alle raus, nächster Pfiff", "Die anderen dribbeln schon wieder raus, und er kommt gleich dazu. Beim nächsten Pfiff geht's von vorn los. Wer am Ende nie eine Zusatzaufgabe hatte, hat gewonnen.",
     *dribbeln(RAUS, 0.6), *[dr("n6", "b6", list(p), **({"delay": 0.2} if k == 0 else {"after": True})) for k, p in enumerate(UMS_FELD[3:])])]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Gestoppt wird nur mit der Sohle, und dann bleibt jeder mit dem Fuß auf dem Ball stehen.", "Sohle drauf, Fuß bleibt",
    "Der Ball wird im Reifen nur mit der Sohle gestoppt. Danach bleibt der Fuß auf dem Ball, bis der Trainer wieder pfeift. Wer den Ball aus dem Reifen rollen lässt, holt sich auch eine Zusatzaufgabe.",
    sp(), bl0(),
    [S("Alle dribbeln zwischen den Inseln", "Alle dribbeln wieder zwischen den Inseln. Gleich kommt der Pfiff.", *dribbeln(D1, 0.6)),
     S("Sohle drauf, Fuß bleibt", "Pfiff. Jeder stoppt den Ball mit der Sohle im Reifen, und der Fuß bleibt oben drauf. Wer keine Insel hat, dribbelt ums Feld.",
       *dribbeln(REIN, 0.6), dr("n6", "b6", [66, 44], delay=1.0), dr("n6", "b6", [70, 55], after=True))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Zwei Inseln weniger, und gedribbelt wird nur mit der Außenseite.", "Zwei Inseln weniger",
    "Jetzt fehlen zwei Inseln, also gehen bei jedem Pfiff zwei Spieler leer aus. Gedribbelt wird nur mit der Außenseite, links wie rechts. Wer leer ausgeht, dribbelt ums Feld und ist danach wieder dabei.",
    sp(), bl0(),
    [S("Nur mit der Außenseite dribbeln", "Alle dribbeln nur mit der Außenseite zwischen den Inseln, mal links, mal rechts.", *dribbeln(D1, 0.6)),
     S("Pfiff: zwei gehen leer aus", "Pfiff. Vier finden eine Insel, zwei gehen leer aus. Die zwei dribbeln ums Feld und sind dann wieder dabei.",
       *dribbeln({i: REIN[i] for i in ["n2", "n4", "n5", "n7"]}, 0.6), dr("n6", "b6", [66, 44], delay=1.0), dr("n6", "b6", [70, 55], after=True),
       dr("n3", "b3", [50, 26], delay=1.0), dr("n3", "b3", [59, 2], after=True))],
    cones=CONES2)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
