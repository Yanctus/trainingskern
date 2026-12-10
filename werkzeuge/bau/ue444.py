import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 88-P14 (U18+, Woche 14). Elf gegen elf auf dem ganzen Platz („full length, full width“ = 65 x 100 m), drei Zonen mit Wertung.
# GROSSFELD QUER (Vorbild ue319.py, ue356.py): Das PDF steht hochkant, hier um 90 Grad im Uhrzeigersinn gedreht (nicht
# gespiegelt). Team Rot baut rechts vom eigenen Torwart auf, Team Neon presst nach rechts. Feld x 7-91, y 3-52, massstab "gross".
# Geplant in Metern: F(d, q), d = Meter vor der Torlinie von Team Rot, q = Meter von der oberen Seitenlinie.
# Teams: PDF Pink (presst) -> Team Neon im 4-3-3, der Sprache angepasst: der Mann vor der Abwehr trägt die 6 (im PDF die 4),
# die Innenverteidiger 4 und 5 (im PDF 6 und 5), sonst wie im PDF (2, 3, 7, 8, 9, 10, 11). PDF Navy (baut auf) -> Team Rot,
# gleiche Rolle plus zehn (12-21). Beide Torhüter neutral. Ein Trainer statt zwei, unten neben dem Tor von Team Rot.
# Zonen: Text und Ton sprechen von Dritteln, die Skizze zeichnet die Linien bei etwa 40 und 65 Metern. Hier echte Drittel
# (gestrichelt, je zwei Hütchen an den Seitenlinien), wie Text und Ton es sagen.
# Ablauf: Grundform = Szene 1 im Video und Key Coaching Point 1 (0:24-0:36: Neuner, Zehner und Achter lenken nach außen, der
# Pass zum Außenverteidiger ist das Signal, der Rechtsaußen erobert den Ball). Der Abschluss danach ist ergänzt (im Video
# endet die Szene mit dem Ballgewinn), weil die Wertung Ballgewinn UND Abschluss verlangt.
# Fassungen: Key Coaching Point 2 (0:36-0:45: nach innen lenken, im Zentrum doppeln) und als Steigerung die Start-Varianten
# aus dem Original (Abstoß, Flanke zum Torwart, Trainer spielt dem Torwart in den Fuß) zusammen mit Szene 4 im Video
# (1:00-1:14: Flügel zustellen, Rückpass abfangen) als Beispiel für zwei Punkte im mittleren Drittel.
# Annahmen (im Original offen): Ein Treffer von Team Rot gibt einen Punkt; nach der Hälfte der Zeit tauschen die Aufgaben.
# Zweikampf: abnehmen() beim Ballgewinn am Außenverteidiger (Grundform) und beim Doppeln (Fassung 1). Der abgefangene
# Rückpass in Fassung 2 ist mv() + ps().
# Kein Sichtkegel im Original (Text, Ton und Video geprüft; die Kreise im Video markieren nur die pressenden Spieler).
# Keine Dublette (UE-356 Trainer spielt die Spitzen an, UE-385 kleines Feld, UE-417 tief verteidigen).
FX0, FX1, FY0, FY1 = 7, 91, 3, 52
MX, MY = (FX0 + FX1) / 2, (FY0 + FY1) / 2
def F(d, q): return [round(FX1 - d * 0.84, 1), round(FY0 + q * 49 / 65, 1)]
def fu(d, q): return [round(v + 0.6, 1) for v in F(d, q)]  # Ball am Fuß / Pass zum Spieler
T = P("T", "c", 80, 55.3, "T")
ERSATZ = [B("s1", 83.5, 55.8), B("s2", 86, 55.8)]
ROT = {"k2": (3, 32.5), "r14": (12, 18), "r15": (12, 47), "r12": (21, 5), "r13": (21, 60), "r16": (29, 32.5),
       "r20": (40, 18), "r18": (40, 47), "r17": (55, 5), "r21": (52, 60), "r19": (62.5, 32.5)}
NEON = {"n9": (21, 36), "n11": (29, 14), "n7": (30, 52), "n10": (47.5, 24), "n8": (47.5, 41), "n6": (55, 32.5),
        "n3": (63, 10), "n4": (70.5, 23), "n5": (70.5, 42), "n2": (62, 57), "k1": (94, 32.5)}
POS = {**ROT, **NEON}
def sp():
    return [P(i, "t" if i[0] == "k" else "a" if i[0] == "n" else "b", *F(*POS[i]), "TW" if i[0] == "k" else i[1:]) for i in POS] + [T]
def m(who, d, q, **k): return mv(who, F(d, q), **k)
def p(d, q, **k): return ps("b1", fu(d, q), **k)
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1, dashed=False), {"type": "circle", "x": MX, "y": MY, "r": 6.5},
         rect(FX0, MY - 15.5, 14, 31), rect(FX1 - 14, MY - 15.5, 14, 31), rect(FX0, MY - 7, 4.6, 14), rect(FX1 - 4.6, MY - 7, 4.6, 14),
         line(35, FY0, 35, FY1), line(63, FY0, 63, FY1)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
CONES = [C(35, FY0), C(35, FY1), C(63, FY0), C(63, FY1)]
# Nur die Länge als Maßlinie: Rechts neben dem Tor ist kein Platz, die Breite steht in field_size
DIMS = dims(FX0, FX1, FY0, FY1, "100 m", "65 m")[:1]

u = {"title": "Hoher Ballgewinn, drei Punkte", "code": "UE-444", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 22, "players_max": 22,
 "field_size": "65 x 100 m",
 "description": "Elf gegen elf auf dem ganzen Platz, der Länge nach in drei Drittel geteilt. Team Rot baut immer vom eigenen Torwart auf, Team Neon presst als Einheit. Erobert Neon den Ball und kommt zum Abschluss, zählt der Ort des Ballgewinns. Im vorderen Drittel gibt das drei Punkte, im mittleren zwei und im eigenen Drittel einen.",
 "organisation": ["Aufbauen: Das ganze Großfeld mit zwei Toren. Je zwei Hütchen an den Seitenlinien teilen den Platz der Länge nach in drei gleich große Drittel. Der Trainer steht mit vielen Bällen an der Seitenlinie neben dem Tor von Team Rot.",
  "Verteilen: Team Neon und Team Rot stehen beide im 4-3-3, jeweils mit Torwart. Team Rot baut auf, Team Neon presst.",
  "Ablauf: Jeder Angriff beginnt mit einem kurzen, flachen Abstoß von Team Rot. Team Neon läuft gemeinsam an, lenkt den Ball in eine Richtung und will ihn so weit vorn wie möglich erobern. Nach dem Ballgewinn geht es sofort zum Abschluss. Geht der Ball ins Aus, startet Team Rot neu.",
  "Wertung: Erobert Team Neon den Ball und kommt zum Abschluss, gibt das im vorderen Drittel drei Punkte, im mittleren zwei und im eigenen Drittel einen. Trifft Team Rot, gibt das einen Punkt. Nach der Hälfte der Zeit tauschen die Teams die Aufgaben."],
 "organisation_show": ORG,
 "coaching_points": ["Erst lenken, dann zusammen draufgehen", "Der Pass nach außen ist das Signal", "Innen locken und zu zweit zupacken", "Passwege zustellen, bis nur der Rückpass bleibt"],
 "materials": ["2 große Tore", "4 Hütchen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Hoher Ballgewinn, drei Punkte. Elf gegen elf auf dem ganzen Platz. Team Rot baut vom Abstoß auf, Team Neon presst. Je weiter vorn Neon den Ball erobert und zum Abschluss kommt, desto mehr Punkte gibt es.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": CONES, "players": sp(),
  "balls": [B("b1", *fu(*POS["k2"]))] + ERSATZ, "dims": DIMS,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Abstoß: Rot baut flach auf", "Jeder Angriff beginnt mit einem Abstoß von Team Rot. Der Torwart spielt flach und kurz auf seinen Innenverteidiger. Für Neon ist das der Startschuss.",
     p(12, 47, delay=4.2), m("n9", 18.5, 38.5, delay=6.4)),
   S("Neuner läuft an, die Mitte ist zu", "Der Neuner läuft im Bogen an und nimmt dem Innenverteidiger den Weg zurück in die Mitte. Dahinter schiebt der Zehner auf den roten Sechser, der Achter stellt seinen Gegenspieler zu. Offen bleibt nur der Pass nach außen.",
     m("n9", 15.5, 40, delay=0.3), m("n9", 14, 42.5, after=True), m("n10", 34, 29, delay=6.0), m("n11", 24, 20, delay=6.4),
     m("n8", 43.5, 45, delay=8.6), m("n6", 48, 34, delay=9.0)),
   S("Pass nach außen: das Signal", "Der Innenverteidiger spielt raus auf seinen Außenverteidiger. Auf genau diesen Pass hat der Rechtsaußen gewartet. Er sprintet los, solange der Ball noch rollt.",
     p(21, 60, delay=1.8), m("n7", 25, 57, delay=2.0), m("n2", 55, 58, delay=5.6)),
   S("Zweikampf gewonnen, Ball erobert", "Der Außenverteidiger hat keine Anspielstation. Der Rechtsaußen geht in den Zweikampf, nimmt ihm den Ball ab und zieht sofort nach innen. Vorn löst sich der Neuner.",
     abnehmen("n7", "b1", F(20, 50), delay=3.6), m("n9", 11, 35.5, delay=8.2)),
   S("Abschluss: drei Punkte", "Querpass auf den Neuner, und der schiebt am Torwart vorbei ein. Ballgewinn im vorderen Drittel und Abschluss, das gibt drei Punkte für Team Neon. Danach kommt der nächste Abstoß von Team Rot.",
     p(11, 35.5, delay=0.4), ps("b1", F(-1, 38.5), delay=2.6))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Nach innen lenken und im Zentrum zu zweit zupacken.", "Innen locken, zu zweit drauf",
    "Nicht jeder Ball muss nach außen. Stellen Neuner und Rechtsaußen die Wege nach außen zu, bleibt Rot nur der Pass ins Zentrum. Dort warten Achter und Sechser und gehen gemeinsam drauf. Zu zweit ist die Chance auf den Ballgewinn viel größer, und der Weg zum Tor ist kurz.",
    sp(), [B("b1", *fu(*POS["r15"]))] + ERSATZ,
    [S("Außen zu, nur die Mitte bleibt offen", "Gleiche Lage, anderer Plan. Der Rechtsaußen stellt diesmal den Pass nach außen zu, der Neuner läuft von innen an. Den roten Achter lassen wir mit Absicht frei. Unser Achter und der Sechser warten dahinter.",
       m("n7", 18, 55, delay=2.0), m("n9", 14, 41, delay=4.6), m("n10", 33, 30, delay=5.0), m("n8", 46, 44.5, delay=9.6), m("n6", 50, 38, delay=9.8)),
     S("Pass ins Zentrum, zu zweit drauf", "Der Innenverteidiger spielt rein auf den roten Achter, der kommt ihm entgegen. Genau darauf haben die zwei gewartet. Der Achter kommt von hinten, der Sechser von der Seite.",
       m("r18", 30, 45, delay=0.4), p(30, 45, delay=1.6), m("n8", 35, 47, delay=6.6), m("n6", 35.5, 40.5, delay=8.6)),
     S("Gedoppelt, Abschluss: drei Punkte", "Der Achter nimmt ihm den Ball ab und dreht sofort Richtung Tor. Steil auf den Neuner, Abschluss. Ballgewinn im vorderen Drittel, das gibt wieder drei Punkte für Team Neon.",
       abnehmen("n8", "b1", F(27, 41), delay=0.3), m("n9", 12, 36, delay=3.4), p(12, 36, delay=4.6), ps("b1", F(-1, 38.5), delay=6.2))]),
  V("Steigerung", "Und jetzt die Steigerung: Nach einem Ball im Aus startet das Spiel jedes Mal anders.", "Neuer Start, Falle am Flügel",
    "Geht der Ball ins Aus, wechselt der Start. Mal gibt es einen normalen Abstoß. Mal flankt der Trainer, der Torwart fängt und eröffnet aus der Hand. Mal spielt der Trainer dem Torwart flach in den Fuß. Neon muss sich jedes Mal neu ordnen. Kommt Rot über den Flügel ins mittlere Drittel, stellt Neon dort alle Wege zu, bis nur der Rückpass bleibt. Wer ihn abfängt und abschließt, holt zwei Punkte.",
    sp(), [B("b1", 80.6, 55.9)] + ERSATZ,
    [S("Trainer spielt den Torwart an", "Diesmal kommt der Ball vom Trainer, flach in den Fuß des Torwarts. Der spielt kurz auf den Innenverteidiger, und von da geht's raus auf den Außenverteidiger. Der Linksaußen läuft an.",
       p(3, 32.5, delay=1.4), m("n9", 14, 30, delay=3.6), p(12, 18, delay=5.2), p(21, 5, delay=7.4), m("n11", 25, 10.5, delay=9.2)),
     S("Die Linie entlang, eng dran", "Rot spielt die Linie entlang auf seinen Flügelspieler. Unser Außenverteidiger ist sofort eng dran, nach vorn geht nichts. Der Zehner stellt den Weg nach innen zu, der Sechser sichert dahinter.",
       p(55, 5, delay=0.6), m("n3", 59, 6.5, delay=2.6), m("n10", 48, 13, delay=7.0), m("n6", 56, 20, delay=9.4)),
     S("Rückpass abgefangen: zwei Punkte", "Dem Flügelspieler bleibt nur der Rückpass. Genau den hat der Linksaußen erwartet. Er läuft in die Passbahn, fängt den Ball ab und geht sofort Richtung Tor. Ballgewinn im mittleren Drittel. Kommt jetzt der Abschluss, gibt das zwei Punkte für Team Neon.",
       p(38, 5.5, delay=1.6), m("n11", 38, 5.5, delay=1.5), dr("n11", "b1", F(31, 15), delay=7.6))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
