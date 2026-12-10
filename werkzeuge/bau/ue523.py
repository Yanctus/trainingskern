import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Neues Aufwärmen (Auftrag START_AUFWAERMEN.md, kein Original). Drei Gassen je 15 m (y 8-50, 2,8 Einheiten je Meter),
# Gassen senkrecht nebeneinander (x 34, 50, 66), getrennt durch gestrichelte Linien. Je Gasse vier Minihürden („huerde_ou“,
# man springt von unten nach oben) und oben ein Partner mit Ball. Gezeigt zwei Spieler je Gasse, im Text „auch drei“.
# Nur die Längen-Maßlinie (15 m); die Breite der Gassen ist frei. Trainer rechts außen mit zwei Ersatzbällen.
# Kein Sichtkegel (kein Scannen im Text). Kein Zweikampf.
X = (34, 50, 66)
T = P("T", "c", 88, 12, "T")
ERSATZ = [B("s1", 92, 12.6), B("s2", 92, 15.2)]
SPR = {"n1": 0, "n3": 1, "n5": 2}      # Springer, Index der Gasse
PAR = {"n2": 0, "n4": 1, "n6": 2}      # Partner mit Ball oben
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sp(py=10): return [P(i, "a", X[g], 54, i[1:]) for i, g in SPR.items()] + [P(i, "a", X[g], py, i[1:]) for i, g in PAR.items()] + [T]
def baelle(py=10): return [B("b" + i[1:], *fu(X[g], py)) for i, g in PAR.items()] + ERSATZ
HUERDEN = [C(x, y, shape="huerde_ou") for x in X for y in (44, 39, 34, 29)]
LINES = [rect(26, 8, 48, 42), line(42, 8, 42, 50), line(58, 8, 58, 50)]
DIMS = [{"x1": 80, "y1": 8, "x2": 80, "y2": 50, "text": "15 m"}]
def springen(y=25, delay=0.3): return [mv(i, [X[g], y], delay=delay) for i, g in SPR.items()]
def zuspiel(y=25, d1=0.3, d2=2.4, py=10):
    return [ps("b" + p[1:], fu(X[g], y), delay=d1) for p, g in PAR.items()] + [ps("b" + p[1:], fu(X[g], py), delay=d2) for p, g in PAR.items()]

u = {"title": "Sprungparcours mit Ball", "code": "UE-523", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Koordination", "Passspiel"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 6, "players_max": 18,
 "field_size": "3 Gassen je 15 m",
 "description": "Drei Gassen nebeneinander, in jeder vier Minihürden und am Ende ein Partner mit Ball. Die Spieler springen beidbeinig über die Hürden und landen weich, das Knie bleibt über dem Fuß. Dann kommt der Pass vom Partner, sie spielen zurück und laufen locker zum Start. Das schützt Knie und Sprunggelenke und macht warm.",
 "organisation": ["Aufbauen: Drei Gassen von 15 Metern nebeneinander, in jeder vier Minihürden im Abstand von knapp zwei Metern.",
  "Verteilen: Pro Gasse zwei bis drei Spieler. Einer steht am Ende der Gasse mit Ball, die anderen starten am Anfang. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Beidbeinig über die vier Hürden, weich landen, Knie über dem Fuß. Dann den Pass vom Partner annehmen, zurückspielen und außen locker zurück zum Start. Der Nächste startet sofort.",
  "Wertung/Wechsel: Nach drei Durchgängen tauscht der Partner mit einem Springer. Jüngere: niedrigere Hürden oder Hütchen, erst langsam. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Weich landen, leise Füße", "Knie über dem Fuß, nicht nach innen", "Arme schwingen mit", "Saubere Technik vor Tempo"],
 "materials": ["12 Minihürden", "1 Ball pro Gasse", "Ersatzbälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Sprungparcours mit Ball. Ein Aufwärmen, das die Beine stabil macht. Über vier Minihürden, dann ein Pass mit dem Partner. Hier siehst du sechs Spieler, pro Gasse dürfen es auch drei sein.",
 "board": {"lines": LINES, "cones": HUERDEN, "goals": [], "players": sp(), "balls": baelle(),
  "steps": [
   S("Beidbeinig über die Hürden", "In allen drei Gassen geht's gleichzeitig los. Beidbeinig über die Hürden, weich landen, das Knie bleibt über dem Fuß.",
     *springen(delay=1.2)),
   S("Pass annehmen und zurück", "Oben wartet der Partner. Er spielt flach in den Fuß, der Springer nimmt an und spielt zurück.",
     *zuspiel(d1=1.6, d2=4.0)),
   S("Locker außen zurück zum Start", "Dann locker außen zurück zum Start, und gleich geht's wieder los. Nach drei Durchgängen tauscht der Partner mit einem Springer.",
     *[mv(i, [X[g] + 6, 25], delay=0.3) for i, g in SPR.items()], *[mv(i, [X[g] + 6, 54], delay=2.4) for i, g in SPR.items()])],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Seitlich über die Hürden.", "Seitlich über die Hürden",
    "Die Spieler stehen jetzt seitlich zur Gasse und springen seitwärts über die Hürden, beidbeinig. Auch hier gilt: weich landen, Knie über dem Fuß. Danach drehen sie sich zum Partner und spielen den Pass zurück.",
    sp(), baelle(),
    [S("Seitwärts springen", "Jetzt seitlich zur Gasse. Seitwärts über jede Hürde, beidbeinig und leise landen.",
       *springen(delay=0.8)),
     S("Zum Partner drehen, Pass zurück", "Am Ende dreht er sich zum Partner, nimmt den Pass an und spielt zurück.",
       *[drehen(i, [X[g], 10], delay=0.3) for i, g in SPR.items()], *zuspiel(d1=1.4, d2=3.6))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Einbeinig springen, und nach der Annahme ein Antritt.", "Einbeinig, dann Antritt",
    "Über die Hürden geht es jetzt einbeinig, bei jedem Durchgang das andere Bein. Die Landung bleibt weich, das Knie stabil. Nach der Annahme folgt ein Antritt von fünf Metern mit Ball, dann der Pass zurück.",
    sp(py=7), baelle(py=7),
    [S("Einbeinig über die Hürden", "Jetzt einbeinig über die Hürden. Das Knie bleibt stabil, auch bei der Landung.",
       *springen(y=27, delay=0.6)),
     S("Annahme, fünf Meter Antritt, zurück", "Der Pass kommt, und nach der Annahme geht's fünf Meter mit Tempo nach vorn. Dann spielt er zurück.",
       *[ps("b" + p[1:], fu(X[g], 27), delay=0.3) for p, g in PAR.items()],
       *[dr(i, "b" + {"n1": "2", "n3": "4", "n5": "6"}[i], [X[g], 14], delay=2.0) for i, g in SPR.items()],
       *[ps("b" + p[1:], fu(X[g], 7), delay=3.6) for p, g in PAR.items()])],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
