import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Neues Aufwärmen (Auftrag START_AUFWAERMEN.md, kein Original). 25 x 25 m (Feld x 26-74, y 6-54, 1 m = 1,92 Einheiten).
# Sechs Hütchentore (2 m breit, senkrecht gestellt, man dribbelt waagrecht hindurch). Drei Wächter (Rot, ohne Ball),
# sieben Spieler mit Ball (Neon) gezeigt, im Text „es dürfen gern mehr sein“. Trainer links außen mit zwei Ersatzbällen,
# dort holen sich die Wächter beim Wechsel ihren Ball. Kein Sichtkegel (Reaktionsspiel, keine Pässe).
# Zweikampf: in Fassung 1 spitzeln() (der Wächter sticht den Ball weg).
G = {"g1": (37, 14), "g2": (63, 12), "g3": (50, 28), "g4": (33, 36), "g5": (67, 40), "g6": (50, 48)}
def tor(x, y): return [C(x, round(y - 1.9, 1)), C(x, round(y + 1.9, 1))]
KEGEL = ecken(26, 6, 48, 48) + [c for g in G.values() for c in tor(*g)]
T = P("T", "c", 16, 10, "T")
ERSATZ = [B("s1", 12, 10.6), B("s2", 12, 13.2)]
POS = {"n1": (28, 24), "n2": (46, 10), "n3": (55, 18), "n4": (71, 20), "n5": (28, 46), "n6": (56, 50), "n7": (58, 34),
       "r1": G["g1"], "r2": G["g5"], "r3": (42, 40)}
NR = {"n1": "1", "n2": "2", "n3": "3", "n4": "4", "n5": "5", "n6": "6", "n7": "7", "r1": "11", "r2": "12", "r3": "13", "r4": "14"}
def sp(ohne=(), **k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, NR[i]) for i, (x, y) in d.items() if i not in ohne] + [T]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def baelle(ohne=(), **k):
    d = dict(POS); d.update(k)
    return [B("b" + i[1:], *fu(*d[i])) for i in d if i[0] == "n" and i not in ohne] + ERSATZ
LINES = [rect(26, 6, 48, 48)]
DIMS = dims(26, 74, 6, 54, "25 m", "25 m")
# Fassung 2: vier Wächter in den Toren, n7 nicht gezeigt, n1/n3/n5 versetzt (3D-Abstand)
V2 = dict(r3=G["g4"], r4=G["g3"], n1=(27, 20), n3=(59, 16), n5=(42, 50))

u = {"title": "Die Tore bewachen", "code": "UE-517", "kind": "Spielform",
 "focuses": ["Erwärmung", "Verteidigen", "Dribbling"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 8, "players_max": 20,
 "field_size": "25 x 25 m",
 "description": "Im Feld stehen sechs kleine Hütchentore. Drei Wächter ohne Ball stellen sich in die Tore und dürfen jederzeit in ein anderes springen. Alle anderen dribbeln und suchen freie Tore, jedes Tor gibt einen Punkt. Nach einer Minute sind drei andere die Wächter.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 25 Metern mit sechs Hütchentoren, jedes zwei Meter breit, kreuz und quer verteilt.",
  "Verteilen: Drei Wächter ohne Ball in Rot, alle anderen mit Ball in Neon. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Alle dribbeln gleichzeitig. Die Wächter stellen sich in Tore und dürfen jederzeit umspringen. Wer ein freies Tor findet, dribbelt hindurch, nie zweimal hintereinander durch dasselbe.",
  "Wertung/Wechsel: Jedes Tor gibt einen Punkt, jeder zählt selbst. Nach einer Minute holen sich die Wächter einen Ball, drei andere bewachen. Jüngere: mehr Tore, ein Wächter weniger. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Das freie Tor früh suchen", "Ist das Tor zu? Sofort abdrehen", "Nah am Ball bleiben, kleine Schritte", "Wächter: früh ins nächste Tor springen"],
 "materials": ["16 Hütchen", "1 Ball pro Spieler", "Leibchen für die Wächter", "Ersatzbälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Die Tore bewachen. Ein lockeres Aufwärmen mit Ball. Drei Wächter stellen sich in die Tore, alle anderen dribbeln und suchen die freien. Hier siehst du sieben Spieler mit Ball, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "cones": KEGEL, "goals": [], "players": sp(), "balls": baelle(),
  "steps": [
   S("Alle dribbeln, die Wächter gehen ins Tor", "Alle mit Ball dribbeln locker durchs Feld. Die drei Roten haben keinen Ball, sie sind die Wächter. Jeder stellt sich in eines der Tore.",
     dr("n1", "b1", [30, 29], delay=0.3), dr("n4", "b4", [70, 28], delay=0.3), dr("n5", "b5", [34, 50], delay=0.3),
     dr("n6", "b6", [62, 52], delay=0.3), mv("r3", list(G["g4"]), delay=4.6)),
   S("Freies Tor: durch und Punkt", "Wer ein freies Tor sieht, dribbelt hindurch. Hier gleich zwei auf einmal. Jedes Tor gibt einen Punkt.",
     dr("n2", "b2", [69, 13], delay=0.3), dr("n3", "b3", [54, 27], delay=0.3), dr("n3", "b3", [44, 29], after=True)),
   S("Wächter springt um, also abdrehen", "Der Nächste will unten durch. Doch der Wächter springt rüber und macht das Tor zu. Also dreht er ab und nimmt das Tor, das gerade frei geworden ist.",
     dr("n7", "b7", [55, 42], delay=0.3), mv("r2", [50, 48], delay=2.6), dr("n7", "b7", [72, 40], after=True)),
   S("Nach einer Minute: neue Wächter", "Wer die meisten Punkte hat, gewinnt die Runde. Dann holen sich die Wächter beim Trainer einen Ball, und drei andere sind die neuen Wächter.",
     mv("r1", [20, 15], delay=0.3), mv("r3", [21, 31], delay=0.5), mv("r2", [21, 46], delay=0.7))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Die Wächter dürfen den Ball wegspitzeln.", "Wächter dürfen spitzeln",
    "Die Wächter warten nicht mehr nur im Tor. Kommt einer zu nah, tritt der Wächter heraus und spitzelt den Ball weg. Wer den Ball verliert, holt ihn sich und sucht das nächste freie Tor. Niemand scheidet aus.",
    sp(), baelle(),
    [S("Zu nah am Tor, der Wächter spitzelt", "Der Ballführende kommt ans Tor. Der Wächter tritt heraus und spitzelt ihm den Ball weg.",
       dr("n7", "b7", [62, 38], delay=0.3), spitzeln("r2", "b7", [60, 46.5], delay=2.0)),
     S("Ball holen, nächstes Tor suchen", "Kein Problem. Er holt sich den Ball und sucht sich gleich das nächste freie Tor aus.",
       mv("n7", [59.4, 45.9], delay=0.8), dr("n7", "b7", [44, 48.5], after=True))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Ein vierter Wächter kommt dazu, und es zählt nur noch der schwache Fuß.", "Vier Wächter, schwacher Fuß",
    "Jetzt bewachen vier Spieler die Tore. Durchs Tor geht es nur noch mit dem schwachen Fuß, sonst gibt es keinen Punkt. Die Wächter springen schneller um. Wer gut ist, sucht sich das Tor schon, bevor er ankommt.",
    sp(ohne=("n7",), **V2), baelle(ohne=("n7",), **V2),
    [S("Vier Wächter, alle dribbeln weiter", "Jetzt stehen vier Wächter in den Toren. Alle anderen dribbeln weiter und suchen die Lücke.",
       dr("n2", "b2", [52, 8], delay=0.3), dr("n4", "b4", [70, 28], delay=0.3), dr("n1", "b1", [27, 28], delay=0.3)),
     S("Schwacher Fuß durchs freie Tor: Punkt", "Unten ist ein Tor frei. Er dribbelt mit dem schwachen Fuß hindurch, und das gibt einen Punkt. Nach einer Minute sind vier andere die Wächter.",
       dr("n6", "b6", [44, 47], delay=0.3))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
