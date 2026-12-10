import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# 78-P9 (U18+, Woche 28 Phase 5). Sechs Angreifer gegen Viererkette mit Torwart. Feld 40 x 45 Yards (37 x 41 m, gerundet
# 35 m breit, 40 m tief) mit großem Tor. Eine Linie rund 25 m vor dem Tor, über die die Kette nicht hinaus pressen darf.
# HALBES FELD QUER mit bau/halbfeld.py wie ue450.py: F = Halbfeld(tief=40, breit=35, tor="links"). Trainiert wird die Kette
# (PDF und Video gelb) = Team Neon; sie verteidigt das große Tor LINKS und spielt nach dem Ballgewinn nach rechts raus.
# Gegenüber PDF und Video (Tor rechts) um 180 Grad gedreht, nicht gespiegelt (PDF unten = Tafel oben).
# Der Strafraum ist schmaler gezeichnet als echt (26 statt 40 m breit, wie im PDF), weil das Feld nur 35 m breit ist;
# Tiefe 16,5 m, Torraum und Bogen echt.
# NUMMERN passend zur Sprache: Neon Außenverteidiger 2 und 3, Innenverteidiger 4 und 5 (im PDF 6 und 5), Torwart n1.
# Rot (PDF navy) plus zehn nach Rolle: Sechser 16 (PDF 4, der tiefe Mann), Achter 18, Zehner 20, Neuner 19,
# Rechtsaußen 17, Linksaußen 21.
# Wartende (zweite Kette, zweite Angreifergruppe, zweiter Torwart) nur im Text. Ein Trainer statt zwei: unten an der
# Seitenlinie am anderen Ende; zu ihm spielt Neon nach dem Ballgewinn raus („play out to the waiting players“).
# Ablauf nach PDF, Ton und Video (0:00-0:40): Torwart schlägt lang, die Kette schiebt bis zur Linie hoch, Ball über den
# Zehner auf den Flügel, Außenverteidiger früh dran und drängt nach außen, Flanke, die Kette verteidigt den Strafraum.
# Wertung ergänzt: Treffer = Punkt für Team Rot, Ball erobert und rausgespielt = Punkt für Team Neon (Original: Wechsel
# der Angreifer, wenn sie nicht treffen).
# Fassungen: Key Coaching Point (einer presst auf schlechte Annahme, die anderen schieben ein und sichern; Ton 0:52-1:04)
# als Coaching-Punkt und die Progression (zwei Minitore am anderen Ende zum Kontern) als Steigerung.
# Sichtkegel: im Original kein Scannen („get head down“ ist Verteidigerhaltung; Text, Ton und Video geprüft). Nach der
# Kegel-Regel ergänzt beim Spieler, der nach dem Ballgewinn nach vorn passt.
# Zweikampf: abnehmen() im Coaching-Punkt und in der Steigerung (Innenverteidiger auf schlechte Annahme). In der Grundform
# wird die Flanke abgefangen (mv + ps).
# Keine Dublette: UE-166, UE-206, UE-302, UE-380 (Viererketten, andere Formen); 78-P4/P5/P7 im U12/U15-Plan sind kleinere Felder.
F = hf.Halbfeld(tief=40, breit=35, tor="links")   # Tor links (x 10), Grundlinie rechts (x 90), y 3-52
LINIE = 25                                         # bis hierhin darf die Kette pressen
def X(p): return F(*p)
def fu(p): return hf.am_fuss(F(*p))
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
def schau(who, p, ziel, weit=18, **k): return h.bl(who, hf.richt(X(p), X(ziel), weit), **k)
T = h.P("T", "c", 80, 55.3, "T")
TB = [80.6, 55.9]                      # Pass zum Trainer
ERSATZ = [h.B("s1", 83.5, 55.8), h.B("s2", 86, 55.8)]
POS = {"n1": (1.5, 17.5), "n3": (16.5, 3.5), "n5": (15.5, 12), "n4": (15.5, 23.5), "n2": (16.5, 32),
       "r19": (22, 13), "r20": (26.5, 10.5), "r17": (29, 2.5), "r18": (29.5, 24.5), "r21": (25.5, 28), "r16": (37, 19)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [h.P(i, "a" if i[0] == "n" else "b", *X(p), "TW" if i == "n1" else i[1:]) for i, p in d.items()] + [T]
qm = 17.5
W = __import__("math").degrees(__import__("math").acos(5.5 / 9.15))
L0, L1 = X((LINIE, 0)), X((LINIE, 35))
LINES = (F.linien(strafraum=False, bogen=False, mittelkreis=False)
         + [F._rect(0, 16.5, qm - 13, qm + 13), F._rect(0, 5.5, qm - 9.15, qm + 9.15)] + F._bogen(11, qm, 9.15, -W, W, 6)
         + [line(L0[0], L0[1], L1[0], L1[1])])
TORE = [F.tor()]
DIMS = F.masslinie("40 m")
# Grundform
HOCH = {"n3": (21.5, 3.5), "n5": (20.5, 12), "n4": (20, 23), "n2": (21, 31.5)}
R17A = (13, 1.5)       # der Rechtsaußen geht die Linie runter
FANG = (7, 12)     # dort ist der Innenverteidiger vor dem Neuner am Ball
# Coaching-Punkt: Pass auf den Neuner, der Innenverteidiger presst
EROB1 = (24.5, 14)
# Steigerung: Minitore am anderen Ende
MT = (6, 29)
TORE2 = TORE + F.minitore(*MT)
MT_OBEN = X((40.6, MT[0]))
EROB2 = (27.5, 15)

u = {"title": "Viererkette schiebt zur Linie", "code": "UE-467", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 22, "players_max": 22,
 "field_size": "35 x 40 m",
 "description": "Sechs Angreifer von Team Rot spielen gegen die Viererkette und den Torwart von Team Neon. Die Kette schiebt nach jedem langen Ball hoch, bleibt eng zusammen und lenkt das Spiel nach außen. Über eine Linie vor dem Tor darf sie nicht hinaus pressen. Holt Neon den Ball, spielt es sofort raus zum anderen Ende.",
 "organisation": ["Aufbauen: Ein Feld von 35 mal 40 Metern mit großem Tor und Strafraum. Rund 25 Meter vor dem Tor eine Linie quer über das Feld.",
  "Verteilen: Vier Gruppen, zwei Viererketten und zwei Gruppen mit sechs Angreifern. Eine Kette mit Torwart verteidigt, sechs Angreifer spielen gegen sie, die anderen warten am Rand. Der Trainer steht mit Bällen an der Seitenlinie am anderen Ende.",
  "Ablauf: Der Torwart schlägt den Ball lang zu Rot, die Kette schiebt bis zur Linie hoch. Rot spielt sechs gegen vier aufs Tor. Die Kette lenkt nach außen und verteidigt die Flanken. Holt Neon den Ball, wird er sofort zum Trainer am anderen Ende gespielt.",
  "Wertung und Wechsel: Ein Treffer gibt einen Punkt für Team Rot. Erobert Neon den Ball und spielt ihn raus, gibt das einen Punkt für Team Neon. Trifft Rot nicht, kommen die nächsten sechs Angreifer; nach zwei Durchgängen wechseln Kette und Torwart."],
 "organisation_show": ORG,
 "coaching_points": ["Eng bleiben, Abstände halten", "Einer geht drauf, die anderen sichern", "Nach außen drängen, Strafraum zu", "Reden! Und gemeinsam hochschieben"],
 "materials": ["1 großes Tor", "Hütchen für die Linie", "Leibchen in vier Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Viererkette schiebt zur Linie. Sechs Angreifer von Rot gegen unsere Kette mit Torwart. Die Kette bleibt eng, drängt nach außen und darf bis zur Linie vor dem Tor hochschieben. Weiter raus geht's nicht.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(),
  "balls": [h.B("b1", *fu(POS["n1"]))] + ERSATZ,
  "steps": [
   S("Langer Ball, die Kette schiebt hoch", "Der Torwart schlägt den Ball lang zum Sechser von Rot. Das ist das Zeichen. Die ganze Kette schiebt gemeinsam hoch, bis kurz vor die Linie.",
     zu("b1", POS["r16"], delay=0.4), *[lauf(i, p, delay=2.6 + 0.2 * n) for n, (i, p) in enumerate(HOCH.items())]),
   S("Pass auf den Flügel, früh dran", "Der Sechser spielt den Zehner an, der legt raus auf den Flügel. Unser Außenverteidiger ist früh dran, eng am Mann. Die anderen drei schieben zur Ballseite.",
     zu("b1", POS["r20"], delay=0.6), zu("b1", POS["r17"], delay=3.2), lauf("n3", (25.5, 3), delay=3.6),
     lauf("n5", (19.5, 9.5), delay=6.0), lauf("n4", (19, 18.5), delay=6.2), lauf("n2", (20, 26), delay=6.4)),
   S("Nach außen drängen, Flanke", "Er lässt ihn nicht nach innen. Der Rechtsaußen muss außen runter und flankt. Der Neuner startet zum Tor, unser Innenverteidiger geht mit und bleibt immer torseitig.",
     h.dr("r17", "b1", X(R17A), delay=0.6), lauf("n3", (13, 4.5), delay=0.9), lauf("r19", (11, 16), delay=2.6),
     lauf("n5", FANG, delay=2.8), lauf("n4", (12, 21.5), delay=3.2), zu("b1", FANG, delay=4.8)),
   S("Ball erobert, raus zum Trainer: Punkt", "Der Innenverteidiger ist zuerst da und legt quer auf den Außenverteidiger. Kopf hoch, langer Ball raus zum Trainer. Das gibt einen Punkt für Team Neon. Danach kommen die nächsten sechs Angreifer.",
     lauf("n2", (12, 28), delay=0.4), zu("b1", (12, 28), delay=0.6), h.bl("n2", hf.richt(X((12, 28)), X((40, 37)), 18), von=X(FANG), dauer=1.3, after=True), h.ps("b1", TB, after=True))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Einer geht drauf, die anderen schieben ein und sichern.", "Einer presst, drei sichern",
    "Der Neuner von Rot kommt dem Ball entgegen. Springt ihm der Ball vom Fuß, geht der Innenverteidiger sofort drauf, aber nur bis zur Linie. Die anderen drei schieben ein und stellen sich schräg hinter ihn. So ist kein Ball in die Tiefe frei.",
    sp(**HOCH, r19=(24.5, 18.5)), [h.B("b1", *fu(POS["r16"]))] + ERSATZ,
    [S("Pass auf den Neuner, schlechte Annahme", "Der Sechser spielt den Neuner an. Der kommt entgegen, aber die Annahme springt ihm weg. Das ist das Zeichen für uns.",
       lauf("r19", (27, 18), delay=0.4), zu("b1", (27, 18), delay=0.8), h.ps("b1", X((25.2, 16.5)), after=True)),
     S("Innenverteidiger presst, alle sichern", "Sofort geht der linke Innenverteidiger drauf und holt sich den Ball. Die anderen drei schieben ein und stehen schräg hinter ihm. Hinten ist alles zu.",
       h.abnehmen("n5", "b1", X(EROB1), delay=0.6), lauf("n3", (19, 6.5), delay=1.4), lauf("n4", (18, 19.5), delay=1.6), lauf("n2", (19.5, 28.5), delay=1.8)),
     S("Über außen raus zum Trainer: Punkt", "Kopf hoch. Der Ball geht quer zum Außenverteidiger, und der spielt ihn lang raus zum Trainer. Das gibt einen Punkt für Team Neon. Dann kommen die nächsten sechs.",
       schau("n5", EROB1, (19.5, 28.5), delay=0.3), zu("b1", (19.5, 28.5), delay=1.4), h.ps("b1", TB, after=True))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die Steigerung: Am anderen Ende stehen zwei Minitore, auf die Neon kontert.", "Kontern auf zwei Minitore",
    "Am anderen Ende stehen jetzt zwei Minitore. Erobert die Kette den Ball, kontert sie dorthin. Rot muss also auch beim Angriff hinten absichern. Verliert Neon den Ball im Konter, muss die Kette schnell wieder zurück.",
    sp(**HOCH, r19=(24.5, 18.5)), [h.B("b1", *fu(POS["r16"]))] + ERSATZ,
    [S("Pass auf den Zehner, Ballgewinn", "Der Sechser spielt den Zehner an. Der nimmt schlecht an, und unser Innenverteidiger geht drauf. Er holt sich den Ball.",
       zu("b1", POS["r20"], delay=0.6), h.abnehmen("n5", "b1", X(EROB2), delay=3.4)),
     S("Konter aufs Minitor: Punkt", "Kopf hoch. Der linke Außenverteidiger startet nach vorn und kriegt den Ball in den Lauf. Er zieht durch und trifft ins Minitor. Das gibt einen Punkt für Team Neon.",
       schau("n5", EROB2, (36, 5), delay=0.3), lauf("n3", (28, 7.5), delay=0.8), lauf("n3", (36, 5), after=True), zu("b1", (36, 5), delay=3.0),
       lauf("r17", (33, 9), delay=3.4), h.dr("n3", "b1", X((39, 6)), delay=5.6), h.ps("b1", MT_OBEN, after=True))],
    goals=TORE2, dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
