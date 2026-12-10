import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# 37-P10 (U18+, Woche 28 Phase 5). Phase of Play: sechs Angreifer (4-2-3-1 ohne Kette) plus Springer gegen eine Viererkette,
# drei Mittelfeldspieler und den Torwart. Feld 60 Yards tief (55 m) in voller Breite, großes Tor, zwei Minitore auf der Grundlinie.
# HALBES FELD QUER mit bau/halbfeld.py wie ue431.py: F = Halbfeld(tief=55, tor="links"). Trainiert wird der Block aus Kette und
# Mittelfeld (PDF blau, Video gold) = Team Neon: verteidigt das große Tor LINKS und kontert nach rechts auf die Minitore.
# Gegenüber dem PDF (Tor unten) im Uhrzeigersinn gedreht, nicht gespiegelt (PDF links = oben); das Video liegt schon so.
# Mittellinie bei 47 m wie in ue431.py (die Skizzen sind nicht maßstabsgetreu), Mittelkreis rund gezeichnet (nur Zierde).
# Die gepunkteten Hilfslinien des PDF (Längsstreifen, Querlinien) weggelassen: Text und Ton nennen keine Zonen.
# NUMMERN passend zur Sprache: Neon Kette 3, 5, 4, 2 (im PDF 3, 6, 5, 2), Mittelfeld 6, 8, 10 (PDF 10, 4, 8). Torwart n1.
# Rot (PDF pink) plus zehn nach Rolle: Sechser 16 und Achter 18 (PDF 4 und 8), hohe Außenverteidiger 12 und 13 (PDF 2, 3),
# Zehner 20, Neuner 19. Springer F neutral an der Grundlinie zwischen den Minitoren (spielt jeden Angriff an).
# Ein Trainer (PDF C an der Seite) unten an der Seitenlinie nahe der Grundlinie: er bringt nach dem Konter von Neon sofort
# einen Ball zu Rot, damit Neon den Gegenkonter verteidigen muss (Original: „coach initiating counter attacks for Pinks“).
# Ablauf nach PDF, Ton und Video (0:00-0:36): Rot greift an, Neon gewinnt den Ball am Flügel (Video gold 2 gegen weiß 3),
# Konter in den freien Raum auf ein Minitor; dann Gegenkonter von Rot, Neon verzögert und ist wieder in Form.
# Wertung ergänzt: Treffer ins große Tor = Punkt für Team Rot, Minitor = Punkt für Team Neon (im Original nicht genannt).
# Fassungen: Progression 1 (Rot hat zehn Sekunden, die Außenverteidiger gehen mit, Raum hinter ihnen) und Progression 2
# (der Springer presst sofort beim Konter als zusätzlicher Verteidiger).
# Sichtkegel: im Original kein Scannen (Text, Ton und Video geprüft). Nach der Kegel-Regel ergänzt: Der Balleroberer nimmt
# vor dem Pass nach vorn den Kopf hoch (Grundform und beide Fassungen).
# Zweikampf: abnehmen() in der Grundform (Außenverteidiger gegen Außenverteidiger) und in beiden Fassungen (Sechser gegen
# den Zehner von Rot); der Pass im Gegenkonter wird abgefangen (mv + ps).
# Keine Dublette: UE-431 (11-P13, Mittelzone, zehn gegen acht), UE-451 (06-P10, Mitte zu gegen drei Spitzen).
F = hf.Halbfeld(tief=55, breit=65, tor="links")   # Tor links (x 10), Grundlinie mit Minitoren rechts (x 90), y 3-52
ML = 47
def X(p): return F(*p)
def fu(p): return hf.am_fuss(F(*p))
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
def schau(who, p, ziel, weit=18, **k): return h.bl(who, hf.richt(X(p), X(ziel), weit), **k)
T = h.P("T", "c", 80, 55.3, "T")
B2 = h.B("b2", 80.6, 55.9)             # Ball des Trainers für den Gegenkonter
ERSATZ = [h.B("s1", 83.5, 55.8), h.B("s2", 86, 55.8)]
POS = {"n1": (2.5, 32.5), "n5": (13, 24), "n4": (13, 41), "n3": (18, 8), "n2": (18, 57),
       "n6": (24, 32.5), "n10": (30, 17), "n8": (30, 48),
       "r19": (19, 32.5), "r20": (31, 32.5), "r12": (35, 5), "r13": (35, 60),
       "r16": (41, 24), "r18": (41, 41), "f1": (57.5, 32.5)}
def tm(i): return "t" if i[0] == "f" else ("a" if i[0] == "n" else "b")
def lab(i): return "TW" if i == "n1" else ("F" if i[0] == "f" else i[1:])
def sp(**k):
    d = dict(POS); d.update(k)
    return [h.P(i, tm(i), *X(p), lab(i)) for i, p in d.items()] + [T]
M0, M1 = X((ML, 0)), X((ML, 65))
LINES = F.linien(mittelkreis=False) + [line(M0[0], M0[1], M1[0], M1[1], dashed=False),
         {"type": "circle", "x": M0[0], "y": F.mitte_y(), "r": 6.9}]
MT = (12, 53)
TORE = [F.tor()] + F.minitore(*MT)
MT_OBEN, MT_UNTEN = X((55.6, MT[0])), X((55.6, MT[1]))
DIMS = F.masslinie("55 m")
# Grundform
R13A = (29, 60)        # der linke Außenverteidiger von Rot nimmt an und will nach vorn
EROB = (31, 54)        # dorthin geht unser Außenverteidiger mit dem Ball
N8A = (49, 49)         # der Achter startet in den Raum hinter dem Außenverteidiger
R18A = (34, 40)        # der Achter von Rot dribbelt im Gegenkonter
N6A = (30, 43)     # der Sechser stellt sich ihm in den Weg
FANG = (25, 35.5)    # dort fängt der Innenverteidiger den Pass auf den Neuner ab
# Fassung 1: zehn Sekunden, die Außenverteidiger von Rot gehen weit mit
V1 = dict(r12=(24, 4), r13=(24, 61), r16=(37, 22), r18=(37, 37))
# Fassung 2: der Springer presst sofort
EROB2 = (27, 30)

u = {"title": "Konter fahren, Konter stoppen", "code": "UE-466", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 15, "players_max": 15,
 "field_size": "65 x 55 m",
 "description": "Sechs Angreifer von Team Rot spielen gegen die Viererkette, drei Mittelfeldspieler und den Torwart von Team Neon. Neon verteidigt als kompakter Block, holt sich den Ball und kontert auf zwei Minitore. Danach bringt der Trainer sofort einen Ball zu Rot, und jetzt muss Neon selbst einen Konter verteidigen. Wer nah am Ball ist, verzögert, alle anderen sprinten zurück in die Form.",
 "organisation": ["Aufbauen: Ein Feld von 55 Metern Tiefe in voller Platzbreite, vom großen Tor bis kurz hinter die Mittellinie. Auf der Grundlinie dort stehen zwei Minitore, dazwischen der Springer.",
  "Verteilen: Team Neon mit Torwart, Viererkette und drei Mittelfeldspielern. Team Rot mit Sechser, Achter, zwei hohen Außenverteidigern, einem Zehner und einem Neuner. Der Springer spielt mit dem Team am Ball. Der Trainer steht mit vielen Bällen an der Seitenlinie nahe der Minitore.",
  "Ablauf: Der Springer spielt Rot an, Rot greift das große Tor an. Neon verteidigt kompakt, erobert den Ball und kontert sofort auf die Minitore. Danach spielt der Trainer gleich einen Ball zu Rot, und Neon muss den Gegenkonter verteidigen.",
  "Wertung: Ein Treffer ins große Tor gibt einen Punkt für Team Rot. Ein Treffer in ein Minitor gibt einen Punkt für Team Neon. Ist ein Angriff vorbei, spielt der Springer den nächsten an."],
 "organisation_show": ORG,
 "coaching_points": ["Ball erobert? Sofort in den freien Raum", "Ball weg? Sofort umschalten, zurück", "Der Nächste stellt und verzögert", "Erst die Form, dann wieder drauf"],
 "materials": ["1 großes Tor", "2 Minitore", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Konter fahren, Konter stoppen. Team Rot greift mit sechs Mann an, unsere Viererkette und drei Mittelfeldspieler verteidigen. Nach dem Ballgewinn kontert Neon auf die Minitore. Und dann kommt sofort der Gegenkonter.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(),
  "balls": [h.B("b1", *fu(POS["f1"])), B2] + ERSATZ,
  "steps": [
   S("Springer spielt an, Rot geht nach außen", "Der Springer spielt den Achter von Rot an. Der legt raus auf seinen linken Außenverteidiger. Unser Block schiebt zum Ball, der Außenverteidiger rückt raus.",
     zu("b1", POS["r18"], delay=0.4), zu("b1", R13A, delay=3.4), lauf("r13", R13A, delay=3.6),
     lauf("n8", (28, 46), delay=6.4), lauf("n6", (24, 37), delay=6.6), lauf("n2", (23.5, 58.5), delay=7.0)),
   S("Ballgewinn am Flügel", "Der Rote will an ihm vorbei. Unser Außenverteidiger bleibt dran, gewinnt den Zweikampf und hat den Ball.",
     h.abnehmen("n2", "b1", X(EROB), delay=1.6)),
   S("Kopf hoch, in den freien Raum: Punkt", "Kopf hoch. Hinter dem roten Außenverteidiger ist alles frei. Der Achter startet, kriegt den Ball in den Lauf und schiebt ins Minitor. Das gibt einen Punkt für Team Neon.",
     schau("n2", EROB, N8A, delay=0.3), lauf("n8", N8A, delay=1.2), zu("b1", N8A, delay=2.8),
     h.dr("n8", "b1", X((53.5, 51.5)), delay=5.4), h.ps("b1", MT_UNTEN, after=True)),
   S("Trainer bringt den Ball: Gegenkonter", "Sofort kommt der nächste Ball vom Trainer, zum Achter von Rot. Jetzt verteidigt Neon den Konter. Der Sechser stellt sich ihm in den Weg und verzögert. Achter und Außenverteidiger sprinten zurück.",
     zu("b2", POS["r18"], delay=1.0), h.dr("r18", "b2", X(R18A), delay=3.6), lauf("n6", N6A, delay=4.2),
     lauf("n8", (33, 47), delay=6.0), lauf("n2", (20, 57), delay=6.2)),
   S("Wieder in Form, Pass abgefangen", "Der Rote kommt nicht am Sechser vorbei und sucht den Neuner. Unser Innenverteidiger läuft in den Pass und hat den Ball. Rot geht diesmal leer aus. Danach spielt der Springer den nächsten Angriff an.",
     zu("b2", FANG, delay=2.0), lauf("n4", FANG, delay=2.2))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Rot hat für jeden Angriff nur zehn Sekunden.", "Rot hat zehn Sekunden",
    "Team Rot muss jetzt innerhalb von zehn Sekunden abschließen. Dafür gehen die Außenverteidiger, der Sechser und der Achter mit nach vorn. Rot greift mit mehr Leuten an, lässt hinten aber viel Platz. Genau diesen Raum sucht Neon nach dem Ballgewinn.",
    sp(**V1), [h.B("b1", *fu(POS["f1"])), B2] + ERSATZ,
    [S("Zehn Sekunden, Rot geht mit vielen vor", "Der Springer spielt an, und die Uhr läuft. Zehn Sekunden hat Rot. Beide Außenverteidiger sind schon weit vorn. Der Sechser spielt sofort in die Mitte auf den Zehner.",
       zu("b1", V1["r16"], delay=1.0), zu("b1", POS["r20"], delay=5.2)),
     S("Der Sechser erobert den Ball", "Der Zehner nimmt mit dem Rücken zum Tor an. Unser Sechser ist sofort da und nimmt ihm den Ball ab.",
       h.abnehmen("n6", "b1", X((27.5, 36)), delay=1.4)),
     S("In den Rücken der Außen: Punkt", "Kopf hoch. Der rote Außenverteidiger ist weit weg, auf dem Flügel ist Platz. Der Achter läuft hinein und bekommt den Ball. Er zieht durch und trifft ins Minitor. Punkt für Team Neon.",
       schau("n6", (27.5, 36), (46, 54), delay=0.3), lauf("n8", (46, 54), delay=1.2), zu("b1", (46, 54), delay=2.8),
       h.dr("n8", "b1", X((53.5, 52.5)), delay=5.4), h.ps("b1", MT_UNTEN, after=True))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung: Der Springer presst beim Konter sofort.", "Springer presst den Konter",
    "Nach dem Ballgewinn läuft jetzt der Springer sofort auf den Ball. Er hilft Rot als zusätzlicher Verteidiger. Neon hat damit weniger Zeit und muss den ersten Pass schnell und sauber spielen. Rot bekommt so mehr Zeit, um wieder in die Form zu kommen.",
    sp(), [h.B("b1", *fu(POS["r16"])), B2] + ERSATZ,
    [S("Ballgewinn, der Springer kommt", "Der Sechser von Rot spielt den Zehner an. Unser Sechser nimmt ihm den Ball ab. Sofort sprintet der Springer los und presst.",
       zu("b1", POS["r20"], delay=0.6), h.abnehmen("n6", "b1", X(EROB2), delay=3.0), lauf("f1", (37, 27), delay=5.0)),
     S("Erster Pass schnell: Punkt", "Kein Zögern. Kopf hoch, und der Ball geht sofort steil zum Zehner, bevor der Springer da ist. Der Zehner geht durch und trifft ins Minitor. Das gibt einen Punkt für Team Neon. Danach spielt der Springer wieder an.",
       schau("n6", EROB2, (46, 13), delay=0.2), lauf("n10", (46, 13), delay=0.8), zu("b1", (46, 13), delay=2.0),
       h.dr("n10", "b1", X((53.5, 12.5)), delay=4.6), h.ps("b1", MT_OBEN, after=True))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
