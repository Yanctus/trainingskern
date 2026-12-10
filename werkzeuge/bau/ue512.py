import json, math, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung nach Normans Beschreibung, keine Vorlage), Stand 10.12.2026. Alle Altersstufen.
# Feld 25 x 20 m quer: x 16-82, y 5-51. Team Neon (2-5) an der unteren Längsseite, Team Rot (12-15) an der oberen,
# jeder mit Ball. Zielball z in der Mitte. Ein Schuss endet kurz vor dem Zielball, danach rollt der Zielball weiter.
# Annahmen: Geschossen wird von der eigenen Linie, niemand stoppt den Zielball mit dem Fuß; nach drei Minuten Seiten tauschen.
# Kein Sichtkegel.
AGES = ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"]
ALT = ["U9-U11", "U12-U14", "U15-U17", "U18+"]
T = P("T", "c", 7, 28, "T")
ERSATZ = [B("s1", 5, 32.5), B("s2", 7.5, 33.5)]
POS = {"n2": (26, 48), "n3": (40, 48), "n4": (56, 48), "n5": (70, 48),
       "r12": (30, 8), "r13": (44, 8), "r14": (60, 8), "r15": (74, 8)}
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def baelle(**k):
    d = dict(POS); d.update(k)
    return [B("b" + i[1:], *fu(x, y)) for i, (x, y) in d.items()]
def an(von, ziel):
    """Treffpunkt: der Schuss endet 1,6 vor dem Zielball."""
    dx, dy = ziel[0] - von[0], ziel[1] - von[1]
    L = math.hypot(dx, dy)
    return [round(ziel[0] - dx / L * 1.6, 1), round(ziel[1] - dy / L * 1.6, 1)]
Z0 = (49, 28)
LINES = [rect(16, 5, 66, 46)]
CONES = ecken(16, 5, 66, 46)
Z1, Z2, Z3 = (51, 19), (54, 33), (55, 20)

u = {"title": "Den Zielball treffen", "code": "UE-512", "kind": "Spielform",
 "focuses": ["Erwärmung", "Torschuss", "Passspiel"], "age_groups": AGES, "altersbereiche": ALT,
 "duration_minutes": 15, "players_min": 8, "players_max": 16, "field_size": "25 x 20 m",
 "description": "In der Mitte liegt ein Zielball, zwei Teams stehen sich an den Längsseiten gegenüber. Jeder hat einen Ball und schießt flach auf den Zielball. Wer ihn über die Linie des anderen Teams treibt, holt einen Punkt. Bälle holt jeder selbst zurück, so bleiben alle in Bewegung.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 20 Metern, vier Hütchen an den Ecken. In der Mitte liegt ein Zielball, am besten in einer anderen Farbe.",
  "Verteilen: Team Neon an der einen Längsseite, Team Rot gegenüber, jeder mit Ball. Der Trainer steht mit Ersatzbällen am Rand. Hier siehst du vier gegen vier, es dürfen gern mehr sein.",
  "Ablauf: Alle schießen flach von der eigenen Linie auf den Zielball. Niemand stoppt ihn mit dem Fuß, er bewegt sich nur durch Treffer. Wer geschossen hat, holt seinen Ball selbst zurück.",
  "Wertung/Wechsel: Rollt der Zielball über die Linie des anderen Teams, gibt das einen Punkt, dann kommt er zurück in die Mitte. Nach drei Minuten Seiten tauschen. Jüngere: schmaleres Feld. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Flach schießen, mit Innenseite oder Spann", "Standbein neben den Ball, Oberkörper über den Ball", "Erst zielen, dann schießen", "Nach dem Schuss sofort den Ball holen"],
 "materials": ["4 Hütchen", "1 Ball pro Spieler", "1 Zielball in anderer Farbe"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Den Zielball treffen. Zwei Teams, jeder mit Ball, und in der Mitte liegt ein Zielball. Wer ihn über die Linie der anderen schießt, holt einen Punkt. Hier siehst du vier gegen vier, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": baelle() + [B("z", *Z0)] + ERSATZ,
  "steps": [
   S("Neon schießt auf den Zielball", "Jeder hat einen Ball. Team Neon schießt flach auf den Zielball in der Mitte. Treffer, und der Zielball rollt Richtung Rot.",
     ps("b3", an(fu(40, 48), Z0)), ps("z", list(Z1), after=True), ps("b4", [63, 22], delay=0.3)),
   S("Rot schießt zurück", "Jetzt schießt Rot zurück und trifft auch. Der Zielball rollt wieder Richtung Neon.",
     ps("b13", an(fu(44, 8), Z1)), ps("z", list(Z2), after=True), ps("b14", [70, 30], delay=0.3)),
   S("Bälle selbst holen", "Bälle holt jeder selbst. Hin, Ball mitnehmen, zurück an die Linie und gleich wieder schießen.",
     mv("n3", [47.8, 30.8]), dr("n3", "b3", [40, 48], after=True),
     mv("r13", [49.6, 16.4], delay=0.1), dr("r13", "b13", [44, 8], after=True),
     mv("n4", [62.4, 23.4], delay=0.2), dr("n4", "b4", [56, 48], after=True)),
   S("Über die Linie: Punkt", "Zwei Treffer von Neon, und der Zielball rollt über die Linie von Rot. Das gibt einen Punkt für Team Neon. Dann legt der Trainer ihn zurück in die Mitte, und es geht weiter.",
     ps("b2", an(fu(26, 48), Z2)), ps("z", list(Z3), after=True), ps("b5", an(fu(70, 48), Z3), after=True), ps("z", [57, 2], after=True))],
  "dims": dims(16, 82, 5, 51, "25 m", "20 m")},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Geschossen wird nur noch mit dem schwachen Fuß.", "Nur der schwache Fuß",
    "Jeder schießt nur noch mit seinem schwachen Fuß. Die Schüsse werden langsamer und ungenauer, darum lieber sauber als hart. Der Abstand bleibt gleich.",
    sp(), baelle() + [B("z", *Z0)] + ERSATZ,
    [S("Neon mit dem schwachen Fuß", "Jetzt zählt nur der schwache Fuß. Sauber treffen ist wichtiger als hart schießen.",
       ps("b3", an(fu(40, 48), Z0)), ps("z", list(Z1), after=True)),
     S("Rot antwortet", "Auch Rot schießt mit dem schwachen Fuß und schiebt den Zielball zurück. Über die Linie gibt's wie gehabt einen Punkt.",
       ps("b13", an(fu(44, 8), Z1)), ps("z", list(Z2), after=True))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Geschossen wird nur nach einem kurzen Dribbling und aus der Bewegung.", "Erst dribbeln, dann schießen",
    "Vor jedem Schuss dribbelt jeder zwei, drei Meter an und schießt aus dem Lauf. Danach geht er sofort zurück hinter seine Linie und holt den nächsten Ball.",
    sp(), baelle() + [B("z", *Z0)] + ERSATZ,
    [S("Andribbeln und aus dem Lauf", "Ein paar Meter andribbeln und dann aus dem Lauf schießen. Treffer, der Zielball rollt Richtung Rot.",
       dr("n3", "b3", [42, 41]), ps("b3", an([43, 39], Z0), after=True), ps("z", list(Z1), after=True)),
     S("Rot genauso, dann zurück", "Rot macht es genauso. Und wer geschossen hat, geht sofort zurück hinter seine Linie.",
       dr("r13", "b13", [46, 14]), ps("b13", an([47.4, 16], Z1), after=True), ps("z", list(Z2), after=True), mv("n3", [40, 48], delay=0.4))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
