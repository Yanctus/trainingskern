import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 66-P10 (U18+, Woche 27 Phase 2). Phase of Play auf einem verjüngten Feld von 80 x 50 Yards (Text und Ton; die Maßlinie im
# PDF sagt 60) = 73 x 46 m, gerundet 75 x 45 m. GROSSFELD QUER (Vorbilder ue437.py, ue457.py): PDF (Tor oben) im
# Uhrzeigersinn gedreht, nicht gespiegelt (PDF links = oben). Großes Tor rechts, zwei Minitore links auf der Grundlinie.
# Feld x 7-91, y 3-52 (1,12 Einheiten je Meter in der Länge, 1,09 in der Breite), massstab "gross", nur die Längen-Maßlinie.
# Linien nach PDF-Skizze, nicht in Originalgröße: Strafraum 16,5 m tief und etwa 23 m breit, Torraum, Mittellinie und
# Mittelkreis (klein, nur Zierde), dazu die Verjüngung als gestrichelte Linien vom Torraum schräg zur Seitenlinie.
# Teams: PDF pink (Angriff, 3-4-3 ohne Spitze) = Team Neon, PDF navy (Viererkette, drei Mittelfeldspieler, eine Spitze) mit
# Torwart = Team Rot. Nummern passend zur Sprache: Neon Dreierkette 5, 4, 3 (PDF 2, 3, 5), Sechser 6 und Achter 8 (PDF 6
# und 4), Zehner 10 (PDF 8, legt ab), der zweite Zehner trägt die 9 (PDF 10, im Text nicht einzeln genannt), Flügel 7
# und 11. Rot plus zehn: Kette 12, 14, 15, 13, Mittelfeld 17, 20, 21, Spitze 19, Torwart TW.
# Positionen gegenüber dem PDF in Linien gestaffelt (3D-Abstand), die rote Kette steht zur Ballseite verschoben.
# Ein Trainer, unten an der Seitenlinie bei der Dreierkette (im PDF hinter der Grundlinie).
# Ablauf nach PDF-Skizze und Ton: Innenverteidiger -> äußerer Innenverteidiger -> Zehner (offen) -> Ablage auf den Sechser
# auf der anderen Seite -> steil in den Lauf des Flügels -> Abschluss. Rot läuft zurück.
# Wertung: Treffer = Punkt für Neon; Rot erobert und trifft ein Minitor = Punkt für Rot (Ton).
# Fassungen: Progression 1 (Linie längs durch die Mitte, mit Ablage über die Linie, gespiegelt auf der anderen Seite) und
# Progression 2 „um das Zentrum herum“ (Flügel kommt kurz, der Achter läuft als dritter Mann in die Tiefe). Das dunkle
# Mittelquadrat aus dem Video ist nicht gezeichnet.
# Sichtkegel: Im Original kein Scannen. Der Zehner steht „offen“ (open body shape) -> Kegel zur Annahme vor dem Pass.
# Kein Zweikampf ausgespielt. Keine Dublette: UE-447 (Passzirkel über Kreuz), UE-396 (Angriffswellen ohne Gegner).
FX0, FX1, FY0, FY1 = 7, 91, 3, 52
MY = 27.5
def X(d): return round(FX1 - 1.12 * d, 1)       # d = Meter vor dem großen Tor
def Y(q): return round(FY0 + 1.089 * q, 1)      # q = Meter von der oberen Seitenlinie
ML = X(37.5)                                    # Mittellinie
T = P("T", "c", 12, 55.3, "T")
ERSATZ = [B("s1", 15.5, 55.8), B("s2", 18, 55.8)]
POS = {"n5": (18.5, 15), "n4": (11.5, 28), "n3": (18.5, 41), "n6": (27, 21), "n8": (27, 35),
       "n9": (41, 23.5), "n10": (41, 35), "n7": (41, 4.5), "n11": (41, 50.5),
       "r19": (21, 28), "r17": (34, 12), "r20": (34, 23.5), "r21": (34, 43),
       "r12": (48.5, 12.5), "r14": (48.5, 24), "r15": (48.5, 36), "r13": (48.5, 48), "r1": (86, 27.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, "TW" if i == "r1" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p):
    x, y = POS[p] if isinstance(p, str) else p
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def r(d0, d1, q0, q1): return rect(X(d1), Y(q0), round(X(d0) - X(d1), 1), round(Y(q1) - Y(q0), 1))
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(ML, FY0, ML, FY1, dashed=False), {"type": "circle", "x": ML, "y": MY, "r": 5},
         r(0, 16.5, 11, 34), r(0, 5.5, 17.5, 27.5),
         line(X(5.5), Y(17.5), X(24), FY0), line(X(5.5), Y(27.5), X(24), FY1)]
TORE = [{"x": FX1, "y": MY, "side": "right", "size": "gross"}, {"x": FX0, "y": Y(7.5), "side": "left"}, {"x": FX0, "y": Y(37.5), "side": "left"}]
DIMS = dims(FX0, FX1, FY0, FY1, "75 m", "45 m")[:1]
LF7 = (62, 14)        # dorthin startet der Flügel hinter die Kette
D7 = (70, 17.5)       # bis dorthin nimmt er den Ball mit
# Steigerung 1: Linie längs durch die Mitte, Angriff über die andere Seite, Rot verschiebt nach oben
LINIE = line(FX0, MY, ML, MY)
V1 = dict(n4=(11.5, 33), n5=(18.5, 10), n9=(41, 18.5), n10=(41, 31), r17=(34, 9), r12=(48.5, 7.5), r14=(48.5, 19), r15=(48.5, 31), r13=(48.5, 42.5))
LF11 = (62, 38)
# Steigerung 2: der Flügel kommt kurz, der Achter läuft in die Tiefe
KURZ = (33, 50)
R13 = (39, 44.5)
LF8 = (60, 44)
D8 = (69, 39)

u = {"title": "Zehner legt ab, Flügel startet", "code": "UE-465", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Torschuss", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 18, "players_max": 18,
 "field_size": "75 x 45 m",
 "description": "Neun Angreifer von Team Neon bauen aus der Dreierkette gegen acht Feldspieler und den Torwart von Team Rot auf. Der Ball geht auf einen Zehner, der legt auf die andere Seite ab, und von dort kommt der Pass steil in den Lauf des Flügelspielers. Der Flügel startet als dritter Mann hinter die Kette und schließt ab. Erobert Rot den Ball, kontert es auf zwei Minitore.",
 "organisation": ["Aufbauen: Ein Feld von 75 mal 45 Metern mit großem Tor und Strafraum. Vom Torraum laufen zwei Linien schräg zur Seitenlinie, das Feld wird zum Tor hin schmaler. Auf der anderen Grundlinie stehen zwei Minitore.",
  "Verteilen: Team Neon mit Dreierkette, Sechser und Achter, zwei Zehnern und zwei Flügelspielern. Team Rot mit Torwart, Viererkette, drei Mittelfeldspielern und einer Spitze. Der Trainer steht mit vielen Bällen an der Seitenlinie bei der Dreierkette.",
  "Ablauf: Neon baut von hinten auf und sucht einen Zehner. Der legt auf die andere Seite ab, und von dort geht der Pass steil hinter die Kette. Der Flügel startet in diesen Raum und schließt ab. Nach dem Steilpass laufen Angreifer nach und Verteidiger zurück.",
  "Wertung: Ein Treffer ins große Tor gibt einen Punkt für Team Neon. Erobert Rot den Ball und trifft ein Minitor, gibt das einen Punkt für Team Rot. Danach startet der nächste Angriff beim Trainer."],
 "organisation_show": ORG,
 "coaching_points": ["Zehner offen hinstellen, Ablage auf die andere Seite", "Flügel: erst starten, wenn der Ball abgelegt ist", "Schnell spielen, bevor die Kette zurück ist", "Geduldig bleiben, den Gegner erst verschieben"],
 "materials": ["1 großes Tor", "2 Minitore", "Hütchen für die Linien", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zehner legt ab, Flügel startet. Neun gegen acht und einen Torwart auf einem Feld, das zum Tor hin schmaler wird. Neon sucht einen Zehner, der legt auf die andere Seite ab. Und dann geht der Ball steil in den Lauf des Flügels.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [B("b1", *fu("n4"))] + ERSATZ,
  "steps": [
   S("Aufbau über den äußeren Verteidiger", "Der mittlere Innenverteidiger hat den Ball und spielt raus auf den äußeren. Die Roten stehen schon zur Ballseite verschoben.",
     ps("b1", fu("n3"), delay=2.0)),
   S("Der Zehner steht offen", "Vorn steht der Zehner offen zum Ball, mit Blick auf das ganze Feld. Der Innenverteidiger spielt ihn flach an.",
     bl("n10", fu("n3"), delay=0.3), ps("b1", fu("n10"), delay=3.4)),
   S("Ablage auf die andere Seite", "Direkt die Ablage, quer auf den Sechser auf der anderen Seite. Und vorn macht sich der Flügel bereit.",
     ps("b1", fu("n6"), delay=0.6), mv("n7", [43, 5], delay=3.2)),
   S("Steil in den Lauf des Flügels", "Jetzt startet der Flügel hinter die Kette. Der Sechser spielt sofort steil in seinen Lauf.",
     mv("n7", list(LF7), delay=0.4), ps("b1", fu(LF7), delay=1.6)),
   S("Abschluss: Punkt für Team Neon", "Der Flügel nimmt den Ball mit und schließt ab. Der Verteidiger kommt zu spät. Das gibt einen Punkt für Team Neon. Der nächste Angriff startet wieder beim Trainer.",
     dr("n7", "b1", list(D7), delay=0.3), mv("r14", [64, 24], delay=0.6), ps("b1", [FX1, 24], after=True))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Eine Linie teilt die Mitte. Über die Linie geht's nur mit einer Ablage.", "Linie längs durch die Mitte",
    "Eine Linie teilt das Feld bis zur Mittellinie der Länge nach. Im Aufbau bleibt jeder auf seiner Seite. Auf die andere Seite kommt der Ball nur über eine Ablage, erst danach darf der Flügel starten. Wer es ohne Ablage versucht, spielt in die Mitte, wo die Roten warten.",
    sp(**V1), [B("b1", *fu(V1["n5"]))] + ERSATZ,
    [S("Pass auf den Zehner", "Diesmal geht's über die andere Seite. Der Zehner dort steht offen, der Innenverteidiger spielt ihn an.",
       bl("n9", fu(V1["n5"]), delay=0.3), ps("b1", fu(V1["n9"]), delay=3.0)),
     S("Ablage über die Linie", "Der Zehner legt direkt ab, über die Linie auf den Achter. Damit ist der Ball auf der anderen Seite.",
       ps("b1", fu("n8"), delay=0.6)),
     S("Steil auf den Flügel", "Jetzt startet der Flügel auf dieser Seite hinter die Kette, und der Achter spielt steil in seinen Lauf.",
       mv("n11", [55, 46], delay=0.4), mv("n11", list(LF11), after=True), ps("b1", fu(LF11), delay=2.4))],
    lines=LINES + [LINIE]),
  V("Steigerung", "Und jetzt die zweite Steigerung: Neon darf auch außen herum spielen. Dann läuft der Achter in die Tiefe.", "Außen herum, Achter geht",
    "Jetzt darf Neon auch außen um das Zentrum herum spielen. Der Flügel läuft erst tief und kommt dann kurz, sein Verteidiger geht mit. Der Flügel lässt den Ball direkt in den Raum prallen, in den der Achter startet. So wird der Achter zum dritten Mann.",
    sp(), [B("b1", *fu("n3"))] + ERSATZ,
    [S("Der Flügel kommt kurz", "Der Flügel kommt kurz zum Ball, und sein Verteidiger geht mit. Der Innenverteidiger spielt ihn an.",
       mv("n11", list(KURZ), delay=0.4), mv("r13", list(R13), delay=0.9), ps("b1", fu(KURZ), delay=2.8)),
     S("Der Achter startet, direkt in die Tiefe", "Hinter dem Verteidiger ist jetzt Platz. Der Achter startet, und der Flügel spielt ihn direkt in die Tiefe.",
       mv("n8", list(LF8), delay=0.4), ps("b1", fu(LF8), delay=2.2)),
     S("Abschluss: Punkt für Team Neon", "Der Achter nimmt den Ball mit und schließt ab. Das gibt einen Punkt für Team Neon.",
       dr("n8", "b1", list(D8), delay=0.3), ps("b1", [FX1, 30.5], after=True))],
    )]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
