import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# UE-508, Aufwärmen (neu nach Beschreibung, kein Original). 25 x 20 m quer (x 22-78, y 5-50), Minitore links und rechts.
# Vier gegen vier gezeigt, Neon greift nach rechts an. Würfe als Pass gezeichnet, Kopfball/Volley als Pass ins Tor.
# Kein Sichtkegel (kein Schauen im Text). Trainer unten an der Seitenlinie, nur die Längen-Maßlinie (rechts steht ein Tor).
def F(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
NEON = {"n2": (30, 27), "n3": (44, 13), "n4": (48, 41), "n5": (63, 34)}
ROT = {"r6": (39, 41), "r7": (58, 13), "r8": (72, 43), "r9": (72, 19)}
T = P("T", "c", 30, 55, "T")
ERSATZ = [B("s1", 33.5, 55.5), B("s2", 36, 55.5)]
SP = [P(i, "a", x, y, i[1:]) for i, (x, y) in NEON.items()] + [P(i, "b", x, y, i[1:]) for i, (x, y) in ROT.items()] + [T]
TORE = [{"x": 22, "y": 27.5, "side": "left"}, {"x": 78, "y": 27.5, "side": "right"}]
INS_TOR = [79, 27.5]

u = {"title": "Handball mit Kopfballtor", "code": "UE-508", "kind": "Spielform",
 "focuses": ["Erwärmung", "Zusammenspiel"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 8, "players_max": 16,
 "field_size": "25 x 20 m",
 "description": "Zwei Teams spielen auf zwei Minitore, aber mit der Hand. Der Ball wird geworfen und gefangen, mit Ball sind höchstens drei Schritte erlaubt. Ein Treffer zählt nur, wenn er nach einem Wurf vom Mitspieler per Kopf oder Volley ins Tor geht. So kommen alle in Bewegung, und nebenbei werden Freilaufen und Zusammenspiel geübt.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 20 Metern, an jeder kurzen Seite ein Minitor, an den Ecken vier Hütchen.",
  "Verteilen: Zwei Teams, Team Neon und Team Rot, hier vier gegen vier. Ein Ball, gespielt wird mit der Hand. Der Trainer steht mit Ersatzbällen an der Seitenlinie.",
  "Ablauf: Werfen und fangen, mit Ball höchstens drei Schritte. Verteidigt wird durch Abfangen, den Ball aus der Hand reißen ist verboten. Fällt der Ball auf den Boden oder wird er abgefangen, hat das andere Team ihn.",
  "Wertung: Jeder Treffer per Kopf oder Volley nach einem Wurf vom Mitspieler gibt einen Punkt. Danach wirft das andere Team vom eigenen Tor aus ab. Jüngere: Treffer nur per Volley statt Kopfball, größeres Feld. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Freilaufen, wo der Werfer dich sieht", "Werfen, wenn der Mitspieler frei ist, nicht erst danach", "Vor dem Tor in den Wurf hineinlaufen", "Nach dem Wurf sofort wieder anbieten"],
 "materials": ["2 Minitore", "4 Hütchen", "1 Ball", "Ersatzbälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Handball mit Kopfballtor. Zwei Teams spielen mit der Hand auf zwei Minitore. Getroffen wird aber nur per Kopf oder Volley.",
 "board": {"lines": [rect(22, 5, 56, 45)], "goals": TORE, "cones": ecken(22, 5, 56, 45), "players": SP, "balls": [B("b1", *F(NEON["n2"]))] + ERSATZ,
  "steps": [
   S("Werfen und fangen, Neon greift an",
     "Hier siehst du vier gegen vier, es dürfen gern mehr sein. Team Neon hat den Ball in der Hand. Ein Mitspieler läuft sich frei, und schon kommt der Wurf.",
     mv("n3", [48, 10]), ps("b1", F((48, 10)), after=True), mv("r7", [55, 9], delay=0.3), mv("n5", [64, 26], delay=0.2),
     mv("r9", [70, 22], delay=0.3), mv("n2", [38, 25], delay=0.8)),
   S("Höchstens drei Schritte, dann weiter",
     "Mit Ball sind höchstens drei Schritte erlaubt. Also schnell weiter zum nächsten freien Mitspieler. Die Roten versuchen, den Wurf abzufangen.",
     ps("b1", F((64, 26))), mv("n4", [60, 40], delay=0.3), mv("r6", [50, 33], delay=0.3), mv("r8", [70, 38], delay=0.4)),
   S("Wurf, Kopfball ins Tor: Punkt",
     "Jetzt läuft einer Richtung Tor. Der Wurf kommt hoch in den Lauf, und er köpft ins Minitor. Das gibt einen Punkt für Team Neon. Danach wirft Team Rot vom eigenen Tor aus ab.",
     mv("n4", [70, 33]), ps("b1", F((70, 33)), after=True), ps("b1", INS_TOR, after=True))],
  "dims": [{"x1": 22, "y1": 58.6, "x2": 78, "y2": 58.6, "text": "25 m"}]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Der Ball wird nur noch flach abgerollt, und getroffen wird direkt mit dem Fuß.",
    "Flach rollen, Tor mit Fuß",
    "Geworfen wird nicht mehr hoch, sondern flach über den Boden gerollt. Gefangen wird weiter mit der Hand. Der Treffer zählt nur, wenn der gerollte Ball direkt mit dem Fuß ins Tor geht.",
    [], [],
    [S("Nur noch flach abrollen",
       "Der Ball wird flach über den Boden gerollt. Der Mitspieler läuft sich frei und nimmt ihn mit der Hand auf.",
       mv("n3", [48, 10]), ps("b1", F((48, 10)), after=True), mv("r7", [55, 9], delay=0.3), mv("r9", [70, 22], delay=0.3)),
     S("Abschluss direkt mit dem Fuß",
       "Jetzt rollt er den Ball in den Lauf. Sein Mitspieler schießt direkt mit dem Fuß ins Minitor, und das gibt einen Punkt.",
       mv("n5", [68, 30]), ps("b1", F((68, 30)), after=True), ps("b1", INS_TOR, after=True))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Nach dem Fangen bleiben höchstens zwei Sekunden, dann muss der Ball weg.",
    "Zwei Sekunden, dann weg",
    "Wer den Ball fängt, hat höchstens zwei Sekunden Zeit. Darum müssen sich die Mitspieler schon vor dem Fangen anbieten. Das Spiel wird schneller, und die Verteidiger haben weniger Zeit zum Verschieben.",
    [], [],
    [S("Fangen und sofort weiter",
       "Fangen, und sofort weiter. Der Nächste muss schon frei sein, bevor der Ball kommt.",
       mv("n3", [48, 10]), ps("b1", F((48, 10)), after=True), ps("b1", F((64, 26)), after=True),
       mv("n5", [64, 26], delay=0.2), mv("r7", [55, 9], delay=0.3), mv("r9", [70, 22], delay=0.3)),
     S("Wurf in den Lauf, Kopfball",
       "Schon kommt der nächste Wurf in den Lauf, und es gibt den Kopfball ins Tor. Das gibt einen Punkt für Team Neon.",
       mv("n4", [70, 33]), ps("b1", F((70, 33)), after=True), ps("b1", INS_TOR, after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
