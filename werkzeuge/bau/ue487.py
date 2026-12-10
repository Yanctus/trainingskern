import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 11-P8 (U18+, Woche 40 Phase 5). 35 x 20 Yards = 32 x 18 m (gerundet 18 x 30 m), an beiden kurzen Seiten ein großes Tor mit
# Torwart, in der Mitte ein Rondo-Quadrat aus vier Hütchen.
# LANGES FELD QUER: PDF im Uhrzeigersinn gedreht (PDF oben = rechts, PDF links = oben), Feld x 9-89, y 5-51, Tore links und
# rechts. Figuren auf Spalten im Abstand von 8,5 bis 9 (3D-Abstand).
# Teams: PDF blau (presst und kontert) = Team Neon (6, 8, 10, 9). PDF pink (außen) = Team Rot (12, 13, 17, 21). PDF gold (drei
# Springer innen, letzte Abwehr) = Springer F. Torhüter neutral (k1, k2). Ein Trainer statt zwei, unten an der Seitenlinie.
# Ablauf nach PDF, Ton und Video: Rot außen und die Springer halten den Ball mit zwei Kontakten gegen die vier Pressenden. Nach
# einem Ballgewinn greifen die zwei nächsten Pressenden das nächste Tor an, der nächste Springer verteidigt (zwei gegen eins).
# Danach dreht sich alles: das Team, das den Ball verloren hat, presst, die anderen spielen außen. Hält der Torwart, spielt er
# den Ball wieder ins Rondo (Ton). Wertung ergänzt: Treffer nach Ballgewinn = Punkt für das pressende Team.
# Fassungen: Key Coaching Point (zwei gegen eins schnell und entschlossen ausspielen) als Coaching-Punkt, Progression (zwei
# Rote laufen zurück, zwei gegen drei) als Steigerung. Die Skizzen im PDF sind vertauscht, gebaut nach dem Text.
# Sichtkegel: Kein Sichtkegel im Original (Text, Ton und Skizzen geprüft). Kein Zweikampf (Bälle werden abgefangen).
# Keine Dublette: UE-150, UE-163, UE-362, UE-374 sind andere Umschalt-Rondos (ohne große Tore, andere Teams).
FX0, FX1, FY0, FY1 = 9, 89, 5, 51
QX0, QX1, QY0, QY1 = 27, 73, 14, 42
T = P("T", "c", 66, 55.3, "T")
ERSATZ = [B("s1", 69.5, 55.8), B("s2", 72, 55.8)]
POS = {"k1": (13, 28), "f1": (27, 28), "r12": (38, 12), "n6": (38, 28), "r13": (38, 44), "n8": (47, 19.5), "n10": (47, 36),
       "r17": (56, 12), "f2": (56, 28), "r21": (56, 44), "n9": (64.5, 22), "f3": (73, 28), "k2": (85, 28)}
def sp(**k):
    d = dict(POS); d.update(k)
    def fig(i, x, y):
        if i[0] == "k": return P(i, "t", x, y, "TW")
        if i[0] == "f": return P(i, "t", x, y, "F")
        return P(i, "a" if i[0] == "n" else "b", x, y, i[1:])
    return [fig(i, x, y) for i, (x, y) in d.items()] + [T]
def fu(p, y=None, **k):
    x, y = ((k.get(p) or POS[p]) if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
CONES = [C(x, y) for x in (QX0, QX1) for y in (QY0, QY1)]
TORE = [{"x": FX0, "y": 28, "side": "left", "size": "gross"}, {"x": FX1, "y": 28, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "30 m", "18 m", rx=95)
FANG = (55, 33)        # dort fängt der Achter den Pass ab
LAUF9 = (75, 19)
DR8 = (65, 34)
# Coaching-Punkt: Ballgewinn oben links, Angriff aufs linke Tor
FANG6 = (33, 20.5)

u = {"title": "Rondo zwischen zwei Toren", "code": "UE-487", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten", "Passspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 13, "players_max": 13,
 "field_size": "18 x 30 m",
 "description": "Ein Rondo in der Mitte, an beiden Enden ein großes Tor mit Torwart. Team Rot spielt außen und hält mit drei Springern den Ball, Team Neon presst zu viert. Nach dem Ballgewinn greifen die zwei nächsten Spieler von Neon sofort das nächste Tor an, und der nächste Springer verteidigt. Danach presst das Team, das den Ball verloren hat.",
 "organisation": ["Aufbauen: Ein Feld von etwa 18 mal 30 Metern, an beiden kurzen Seiten ein großes Tor. In der Mitte ein Quadrat aus vier Hütchen.",
  "Verteilen: Zwei Teams zu viert und drei Springer, dazu zwei Torhüter. Rot steht außen an den langen Seiten des Quadrats, Neon presst innen, die Springer stehen in einer Linie durch die Mitte. Der Trainer steht mit Bällen an der Seitenlinie.",
  "Ablauf: Rot und die Springer spielen mit zwei Kontakten. Erobert Neon den Ball, greifen die zwei Nächsten sofort das nächste Tor an, und der nächste Springer verteidigt. Danach presst Rot, und Neon spielt außen mit den Springern. Hält der Torwart, spielt er den Ball zurück ins Rondo.",
  "Wertung: Jeder Treffer nach einem Ballgewinn gibt einen Punkt für das pressende Team. Geht der Ball ins Aus, bringt der Trainer einen neuen ins Rondo."],
 "organisation_show": ORG,
 "coaching_points": ["Als Einheit pressen, nicht allein", "Beim Ballgewinn laut rufen", "Sofort und entschlossen aufs Tor", "Im Rondo hohes Tempo, zwei Kontakte"],
 "materials": ["2 große Tore", "4 Hütchen", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Rondo zwischen zwei Toren. Rot hält mit den Springern den Ball, Neon presst zu viert. Nach dem Ballgewinn geht Neon sofort zu zweit aufs nächste Tor. Ein Treffer? Das gibt einen Punkt für Team Neon.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(),
  "balls": [B("b1", *fu("r12"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Rot und Springer halten den Ball", "Rot spielt außen mit den drei Springern und hält den Ball. Nur zwei Kontakte, hohes Tempo.",
     ps("b1", fu("f1"), delay=0.6), ps("b1", fu("r13"), delay=2.2), ps("b1", fu("r21"), delay=3.8)),
   S("Neon presst gemeinsam", "Neon presst als Einheit. Einer läuft den Ball an, der Nächste schiebt in den Passweg und fängt den Pass ab.",
     mv("n10", [52.5, 40.5], delay=0.4), mv("n8", list(FANG), delay=1.6), ps("b1", fu(*FANG), delay=3.6)),
   S("Zu zweit aufs nächste Tor", "Ball erobert. Die zwei Nächsten gehen sofort aufs rechte Tor, der nächste Springer verteidigt. Zwei gegen eins.",
     dr("n8", "b1", list(DR8), delay=1.4), mv("n9", list(LAUF9), delay=1.6), mv("f3", [77, 29], delay=2.6)),
   S("Querpass, Abschluss: Punkt", "Der Springer geht zum Ball, also quer auf den Freien, und der schießt. Das gibt einen Punkt für Team Neon. Danach presst Rot, und Neon spielt außen.",
     ps("b1", fu(*LAUF9), delay=1.4), mv("k2", [85.5, 23.5], delay=2.4), ps("b1", [89.6, 32], delay=3.0))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Nach dem Ballgewinn das Zwei gegen eins schnell und entschlossen ausspielen.", "Zwei gegen eins ausspielen",
    "Wer den Ball erobert, geht sofort mit Tempo aufs Tor. Der Zweite läuft nicht hinterher, sondern macht weit, damit der Springer sich entscheiden muss. Bindet der Springer den Ballführenden, kommt der Pass. Bleibt er beim Freien, geht der Ballführende selbst durch.",
    sp(), [B("b1", *fu("r12"))] + ERSATZ,
    [S("Ball erobert, sofort los", "Rot spielt quer auf den Springer. Der Nächste von Neon liest das und fängt den Pass ab.",
       mv("n6", list(FANG6), delay=1.6), ps("b1", fu(*FANG6), delay=2.6)),
     S("Weit machen, Springer binden", "Er dribbelt direkt auf den Springer zu. Ein Mitspieler sprintet weit mit, so wird es zwei gegen eins.",
       dr("n6", "b1", [25, 21.5], delay=0.4), mv("f1", [21.5, 21], delay=1.4), mv("n8", [18, 36], delay=1.6)),
     S("Querpass, Abschluss: Punkt", "Der Springer bleibt beim Ball, also quer auf den Freien, und der schießt ins lange Eck. Das gibt einen Punkt für Team Neon.",
       ps("b1", fu(18, 36), delay=1.4), mv("k1", [12, 34], delay=2.4), ps("b1", [8.4, 23.5], delay=3.4))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die Steigerung: Nach dem Ballgewinn sprinten zwei Rote zurück. Jetzt sind es zwei gegen drei.", "Zwei Rote laufen zurück",
    "Nach dem Ballgewinn dürfen die zwei nächsten Roten zurücklaufen und mit dem Springer verteidigen. Neon hat nur wenige Sekunden. Wer zögert, läuft in die Überzahl; wer schnell spielt, nutzt den Raum, bevor die anderen da sind.",
    sp(), [B("b1", *fu("r21"))] + ERSATZ,
    [S("Pass abgefangen", "Wieder läuft einer den Ball an, und der Nächste fängt den Pass ab.",
       mv("n10", [52.5, 40.5], delay=0.4), mv("n8", list(FANG), delay=1.4), ps("b1", fu(*FANG), delay=3.0)),
     S("Zwei Rote sprinten zurück", "Jetzt sprinten die zwei nächsten Roten zurück. Neon muss schnell sein, bevor sie da sind.",
       dr("n8", "b1", list(DR8), delay=0.4), mv("n9", list(LAUF9), delay=0.6), mv("r17", [70, 13], delay=0.8), mv("r21", [70, 43], delay=1.0), mv("f3", [77, 29], delay=1.6)),
     S("Früh spielen, Abschluss: Punkt", "Sofort quer, bevor die Roten ankommen. Direkt abschließen. Das gibt einen Punkt für Team Neon.",
       ps("b1", fu(*LAUF9), delay=0.3), mv("k2", [85.5, 23.5], delay=1.4), ps("b1", [89.6, 32], delay=2.0))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
