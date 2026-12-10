import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung, kein Original, Stand 10.12.2026). Alle Altersstufen. 20 x 20 m, Feld x 26-74, y 4-52.
# Sechs Spieler gezeigt (Text: es dürfen mehr sein), alle Team Neon, jeder mit Ball. Auf Pfiff Sohle drauf, Ball liegen lassen,
# zu einem anderen freien Ball laufen (Ringtausch, niemand nimmt seinen eigenen) und weiter dribbeln.
# Fassung 1: Der Trainer nimmt einen Ball weg, wer leer ausgeht, holt sich beim Trainer einen (Pass). Fassung 2 (Ältere): Finte
# am liegenden Ball (kleiner Seitschritt), Übernahme mit dem schwachen Fuß. Kein Sichtkegel, kein Zweikampf.
FX0, FX1, FY0, FY1 = 26, 74, 4, 52
T = P("T", "c", 14, 40, "T")
ERSATZ = [B("s1", 17.5, 40.5), B("s2", 10.5, 40.5)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0)
DIMS = dims(FX0, FX1, FY0, FY1, "20 m", "20 m")
POS = {"n2": (32, 12), "n3": (68, 12), "n4": (41, 28), "n5": (59, 28), "n6": (32, 44), "n7": (68, 44)}
def sp(): return [P(i, "a", x, y, i[1:]) for i, (x, y) in POS.items()] + [T]
def bl0(): return [B("b" + i[1:], round(x + 0.6, 1), round(y + 0.6, 1)) for i, (x, y) in POS.items()] + ERSATZ
def ahead(f, t):
    # wie die App: Ball liegt nach dem Dribbling vor dem Spieler
    d = ((t[0] - f[0]) ** 2 + (t[1] - f[1]) ** 2) ** 0.5 or 1
    ux, uy = (t[0] - f[0]) / d, (t[1] - f[1]) / d
    return (t[0] + ux * 2.2, t[1] + max(uy * 2.2, 0) + 1.5)
def pruefball(f, t):
    # so rechnet linienpruefung den Ball nach dem Dribbling (1,6 vor dem Ziel)
    d = ((t[0] - f[0]) ** 2 + (t[1] - f[1]) ** 2) ** 0.5 or 1
    return (t[0] + (t[0] - f[0]) / d * 1.6, t[1] + (t[1] - f[1]) / d * 1.6)
def bei(f, t):
    # Spieler läuft an den liegenden Ball: Mitte zwischen App-Ball und Prüf-Ball, knapp davor
    a, b = ahead(f, t), pruefball(f, t)
    return [round((a[0] + b[0]) / 2 - 0.3, 1), round((a[1] + b[1]) / 2 - 0.3, 1)]
D1 = {"n2": (42, 10), "n3": (62, 19), "n4": (34, 34), "n5": (52, 22), "n6": (42, 46), "n7": (62, 37)}
STOP = {"n2": (45, 10), "n3": (60, 21), "n4": (32, 36), "n5": (50, 20), "n6": (45, 46), "n7": (60, 35)}
BALL = {i: bei(D1[i], STOP[i]) for i in STOP}           # dort steht man am liegenden Ball (Grundform)
TAUSCH = {"n2": "n5", "n5": "n3", "n3": "n7", "n7": "n6", "n6": "n4", "n4": "n2"}   # Ringtausch: wer läuft zu wessen Ball
NEU = {"n2": (54, 28), "n5": (66, 30), "n3": (54, 41), "n7": (38, 50), "n6": (30, 28), "n4": (40, 21)}

def dribbeln(ziele, delay, bend=0, ball=None):
    return [dr(i, "b" + (ball[i] if ball else i)[1:], list(p), delay=delay, bend=bend) for i, p in ziele.items()]
def laufen(ziele, delay): return [mv(i, list(p), delay=delay) for i, p in ziele.items()]

# Fassung 1: Ball von n4 nimmt der Trainer weg, n6 (der zu diesem Ball wollte) holt sich beim Trainer einen
BALL1 = {i: bei(POS[i], D1[i]) for i in D1}
FINTE = {i: (D1[i][0] + dx, D1[i][1] + dy) for i, (dx, dy) in
         {"n2": (0, -2.5), "n3": (-2.5, 0), "n4": (-2.5, 0), "n5": (2.5, 0), "n6": (0, -2.5), "n7": (2.5, 0)}.items()}

u = {"title": "Auf Pfiff den Ball tauschen", "code": "UE-494", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Dribbling"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 6, "players_max": 20,
 "field_size": "20 x 20 m",
 "description": "Jeder dribbelt mit seinem Ball frei im Feld. Auf Pfiff stoppt jeder seinen Ball mit der Sohle, lässt ihn liegen und läuft zu einem anderen freien Ball. Mit dem dribbelt er sofort weiter, und zum selben Ball darf er nie zurück.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 20 Metern, an jeder Ecke ein Hütchen.",
  "Verteilen: Jeder Spieler hat einen Ball und steht irgendwo im Feld. Hier siehst du sechs Spieler, es dürfen gern mehr sein. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Alle dribbeln frei. Auf Pfiff Sohle drauf, Ball liegen lassen und zu einem anderen freien Ball laufen. Mit dem neuen Ball sofort weiter dribbeln.",
  "Wertung/Wechsel: Ziel ist, nie zum selben Ball zurückzugehen und schnell wieder in Bewegung zu sein. Erst locker, dann kommen die Pfiffe schneller. Jüngere: größeres Feld, mehr Zeit zwischen den Pfiffen. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Sohle drauf, der Ball muss liegen bleiben", "Kopf hoch, wo ist ein freier Ball?", "Mit dem ersten Kontakt schon wieder in Bewegung", "Nie zurück zum eigenen Ball"],
 "materials": ["4 Hütchen", "1 Ball pro Spieler"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Auf Pfiff den Ball tauschen. Jeder dribbelt mit seinem Ball, und beim Pfiff sucht sich jeder schnell einen neuen. Hier siehst du sechs Spieler, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "cones": CONES, "players": sp(), "balls": bl0(), "dims": DIMS,
  "steps": [
   S("Alle dribbeln frei im Feld", "Jeder dribbelt mit seinem Ball frei durchs Feld. Locker, mit vielen Kontakten und dem Kopf oben.", *dribbeln(D1, 0.6)),
   S("Pfiff: Sohle drauf, Ball liegt", "Jetzt pfeift der Trainer. Jeder stellt die Sohle auf den Ball und lässt ihn liegen.", *dribbeln(STOP, 1.4)),
   S("Zu einem anderen freien Ball", "Sofort läuft jeder zu einem anderen freien Ball. Nicht zum eigenen, und auch nicht zu dem, den er vorhin hatte.",
     *laufen({i: BALL[TAUSCH[i]] for i in TAUSCH}, 0.8)),
   S("Mit dem neuen Ball weiter", "Mit dem neuen Ball geht's gleich weiter. Wer schnell wieder in Bewegung ist, hat's richtig gemacht. Beim nächsten Pfiff wird wieder getauscht, und die Pfiffe kommen immer schneller.",
     *dribbeln(NEU, 0.6, ball=TAUSCH))]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Bei jedem Pfiff nimmt der Trainer einen Ball weg. Wer keinen erwischt, holt sich einen beim Trainer.", "Ein Ball weniger",
    "Bei jedem Pfiff nimmt sich der Trainer einen der liegenden Bälle. Jetzt gibt es einen Ball zu wenig, und alle müssen schneller schauen. Wer keinen Ball erwischt, läuft zum Trainer, bekommt dort einen und spielt gleich weiter. Niemand scheidet aus.",
    sp(), bl0(),
    [S("Pfiff: Ball liegt, Trainer nimmt einen", "Alle dribbeln, dann der Pfiff, und die Bälle liegen. Der Trainer holt sich einen davon.",
       *dribbeln(D1, 0.4), mv("T", BALL1["n4"], delay=2.0, bend=-3), dr("T", "b4", [22, 42], after=True)),
     S("Tauschen, einer geht leer aus", "Alle laufen zu einem freien Ball. Einer findet keinen mehr und läuft zum Trainer.",
       *laufen({i: BALL1[TAUSCH[i]] for i in TAUSCH if i != "n6"}, 0.6), mv("n6", [27, 44], delay=0.6)),
     S("Ball vom Trainer, alle wieder dabei", "Der Trainer spielt ihm den Ball zu, und er ist sofort wieder dabei. Alle dribbeln weiter bis zum nächsten Pfiff.",
       ps("b4", [27.6, 44.6], delay=0.4), *dribbeln({i: NEU[i] for i in TAUSCH if i != "n6"}, 1.4, ball=TAUSCH), dr("n6", "b4", [40, 50], delay=1.4))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Vor dem Tausch eine Finte am liegenden Ball. Den neuen Ball übernimmt jeder nur mit dem schwachen Fuß.", "Finte am Ball, schwacher Fuß",
    "Auf Pfiff liegt der Ball, und jeder macht zuerst eine Finte daran, zum Beispiel einen Übersteiger oder eine Schussfinte. Erst dann geht es zum neuen Ball. Die Übernahme und die ersten Kontakte macht jeder nur mit dem schwachen Fuß.",
    sp(), bl0(),
    [S("Pfiff: Ball liegt, Finte am Ball", "Pfiff, der Ball liegt. Jetzt macht jeder eine Finte am Ball, einen Übersteiger oder eine Schussfinte.",
       *dribbeln(D1, 0.4), *laufen(FINTE, 2.2)),
     S("Neuer Ball, nur der schwache Fuß", "Dann schnell zum neuen Ball. Übernommen wird nur mit dem schwachen Fuß, und gleich weiter.",
       *laufen({i: BALL1[TAUSCH[i]] for i in TAUSCH}, 0.6), *dribbeln(NEU, 2.0, ball=TAUSCH))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
