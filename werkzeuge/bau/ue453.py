import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 08-P3 (U18+, Woche 19 Phase 1). 65 x 40 Yards = 59 x 37 m (gerundet 60 x 35 m), drei Zonen von 30, 20 und 15 Yards.
# Die Zonenmaße passen gerundet nicht zu 60 m, darum im Text beschrieben statt in Metern.
# LANGES FELD QUER (Vorbild ue317.py): x 9-89, y 4-51, zwei große Tore mit neutralen Torhütern (k1 links, k2 rechts).
# Trainiert wird das kontrende Team (Video rot, PDF pink) = Team Neon. Es kontert nach rechts; gegenüber PDF und Video um
# 180 Grad gedreht (nicht gespiegelt): die große Zone mit den zwei Spitzen liegt rechts, die kleine Abschlusszone von Rot links.
# Nummern passend zur Sprache: Neon-Kasten in der Mittelzone hinten Innenverteidiger 4 und 5, vorn Sechser 6 und Achter 8
# (Original 5, 6 hinten, 4, 8 vorn), Spitzen 9 und 10 wie im Original. Team Rot (Video blau) Rolle plus zehn: Dreieck in der
# Mittelzone mit dem Sechser 16 hinten und Achter 18 und Zehner 20 davor (Original 4, 8, 10), Innenverteidiger 14 und 15 in der
# großen Zone (Original 6, 5). Ein Trainer statt zwei, unten an der Mittelzone; er spielt Rot an.
# Original: Text sagt 2 gegen 2 vorn und 3 gegen 2 im Konter, der Ton 3 gegen 3 und 4 gegen 3; gebaut nach PDF-Skizze und
# Video (zwei Spitzen gegen zwei Innenverteidiger, einer kommt aus dem Kasten dazu).
# Ablauf nach PDF, Ton und Video 0:08-0:36: Rot (drei) will in der Mittelzone fünf Pässe spielen, Neon (vier) erobert den Ball,
# spielt sofort steil in die große Zone, einer aus dem Kasten läuft mit, drei gegen zwei bis zum Abschluss.
# Wertung: Punkt für Rot nach fünf Pässen und Treffer (zwei Rote dürfen dann in ihre Zone), Punkt für Neon nach dem Konter.
# Fassungen: Key Coaching Point 1 (den freien Mann im Drei gegen zwei finden) und Progression aus Ton und Video ab 0:36
# (ein roter Innenverteidiger rückt in die Mittelzone ein, Neon nutzt die Lücke = Key Coaching Point 2).
# Sichtkegel: Text „Look for forward pass when regaining possession“, „Identify and play to the free player“. Kegel beim
# Balleroberer vor dem Steilpass und in der Fassung beim Neuner vor dem Querpass auf den Freien.
# Zweikampf: abnehmen() in der Grundform (der Achter gewinnt den Ball am Mann); in der Steigerung wird ein Pass abgefangen.
# Keine Dublette: UE-191 (Kontern aus der Tiefe), UE-238, UE-381 sind andere Formen (andere Zonen und Zahlen).
FX0, FX1, FY0, FY1 = 9, 89, 4, 51
Z1, Z2 = 27.5, 52          # Grenzen: kleine Zone links | Mittelzone | große Zone rechts
MY = 27.5
T = P("T", "c", 40, 55.3, "T")
ERSATZ = [B("s1", 43.5, 55.8), B("s2", 46, 55.8)]
POS = {"k1": (11.5, MY), "k2": (86.5, MY),
       "n4": (30.5, 10), "n5": (30.5, 45), "n6": (49, 10), "n8": (49, 45), "n9": (62, 18), "n10": (62, 37),
       "r20": (39.5, 21), "r18": (39.5, 37), "r16": (49.5, MY), "r14": (74, 17), "r15": (74, 38)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i[0] == "k" else P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, y=None):
    x, y = (POS[p] if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0),
         {"type": "zone", "x": Z1, "y": FY0, "w": Z2 - Z1, "h": FY1 - FY0, "color": "orange"},
         line(Z1, FY0, Z1, FY1), line(Z2, FY0, Z2, FY1)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "60 m", "35 m")[:1]   # rechts steht das Tor, die Breite steht in field_size
# Fassung 1: der Sechser hat den Ball erobert
V1 = dict(n6=(48, 11.5))
# Fassung 2: der rote Innenverteidiger rückt in die Mittelzone ein
EIN = (42, 49)

u = {"title": "Aus dem Zentrum steil kontern", "code": "UE-453", "kind": "Spielform",
 "focuses": ["Umschalten", "Verteidigen", "Torschuss"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 13, "players_max": 13,
 "field_size": "60 x 35 m",
 "description": "In der Mittelzone verteidigen vier Spieler von Team Neon gegen drei von Team Rot. Rot will dort fünf Pässe spielen. Neon erobert den Ball und spielt sofort steil auf die zwei Spitzen, die vorn gegen zwei Innenverteidiger warten. Einer aus der Mittelzone läuft mit, und aus dem Zwei gegen zwei wird ein Drei gegen zwei bis zum Abschluss.",
 "organisation": ["Aufbauen: Ein Feld von 60 mal 35 Metern mit zwei großen Toren, geteilt in drei Zonen. In der Mitte liegt eine schmale Mittelzone, auf der Seite, auf die Neon kontert, eine große Zone und auf der anderen Seite eine kleine Zone vor dem Tor.",
  "Verteilen: In der Mittelzone stehen vier von Neon im Kasten, zwei Innenverteidiger und davor Sechser und Achter, gegen drei Rote im Dreieck. In der großen Zone warten Neuner und Zehner von Neon gegen zwei rote Innenverteidiger. In beiden Toren steht ein Torwart. Der Trainer steht mit vielen Bällen an der Mittelzone.",
  "Ablauf: Der Trainer spielt Rot an. Rot will in der Mittelzone fünf Pässe spielen. Neon presst und erobert den Ball. Danach geht es sofort steil auf eine Spitze, und einer aus der Mittelzone darf mitlaufen.",
  "Wertung: Schafft Rot fünf Pässe, dürfen zwei Rote in die kleine Zone und aufs Tor schießen. Jeder Treffer gibt einen Punkt für Team Rot. Jeder Treffer nach einem Konter gibt einen Punkt für Team Neon. Danach kommt der nächste Ball vom Trainer zu Rot."],
 "organisation_show": ORG,
 "coaching_points": ["Eng ran, nicht nur hinterherlaufen", "Ball erobert? Erster Blick nach vorn", "Spitzen, früh anbieten und lösen", "Schnell zum Abschluss, nicht quer schieben"],
 "materials": ["2 große Tore", "Hütchen für die Zonen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Aus dem Zentrum steil kontern. In der Mittelzone verteidigen vier von Team Neon gegen drei Rote. Neon holt sich den Ball und spielt sofort steil auf die zwei Spitzen. Einer läuft mit, und vorn heißt es drei gegen zwei.",
 "board": {"lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [B("b1", 40.6, 55.9)] + ERSATZ, "dims": DIMS,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Trainer spielt ein, Neon macht eng", "Der Trainer spielt den hinteren Roten an. Sofort zieht Neon den Kasten zusammen. Sechser und Achter laufen ihn von beiden Seiten an, die Innenverteidiger rücken nach.",
     ps("b1", fu("r16"), delay=0.4), mv("n6", [47, 19], delay=3.6), mv("n8", [48.5, 37], delay=3.8),
     mv("n4", [32, 15], delay=6.8), mv("n5", [33, 41], delay=7.0)),
   S("Querpass auf den Achter, enger ran", "Rot spielt zum Achter. Jetzt eng ran. Unser Innenverteidiger geht von vorn drauf, der Achter kommt von hinten.",
     ps("b1", fu("r18"), delay=0.6), mv("n5", [36, 39.5], delay=2.8), mv("n8", [43.5, 38], delay=3.2)),
   S("Der Achter erobert den Ball", "Der rote Achter kann nicht aufdrehen. Unser Achter nimmt ihm den Ball ab und ist sofort weg.",
     abnehmen("n8", "b1", [45.5, 43.5], delay=2.4)),
   S("Kopf hoch, steil auf den Zehner", "Erster Blick nach vorn. Der Zehner bietet sich an und bekommt den Ball steil. Und aus der Mittelzone sprintet der Sechser mit nach vorn.",
     bl("n8", [61, 39.5], delay=0.4), mv("n10", [60, 39], delay=1.2), ps("b1", fu(60, 39), delay=3.0),
     mv("n6", [63, 22], delay=5.0), mv("r15", [70, 36], delay=5.6), mv("r14", [71, 21], delay=6.2)),
   S("Drei gegen zwei, Abschluss: Punkt", "Drei gegen zwei. Der Zehner zieht seinen Gegenspieler auf sich und legt auf den Neuner. Der schließt sofort ab. Das gibt einen Punkt für Team Neon. Der nächste Ball kommt vom Trainer zu Rot.",
     mv("n9", [70, 13], delay=0.6), ps("b1", fu(70, 13), delay=3.6), ps("b1", [89.6, 24.5], after=True, delay=0.4))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Im Drei gegen zwei ist immer einer frei. Den musst du finden.", "Den Freien finden",
    "Nach dem Ballgewinn sind vorn drei gegen zwei. Die zwei Roten können nicht alle drei decken. Wer den Ball hat, geht auf einen Verteidiger zu, bindet ihn und schaut, wer frei ist. Dann kommt der Pass, kurz und scharf, und der Freie schließt mit dem ersten oder zweiten Kontakt ab.",
    sp(**V1), [B("b1", *fu(V1["n6"]))] + ERSATZ,
    [S("Steil auf den Neuner, der Sechser geht mit", "Der Sechser hat den Ball erobert und spielt sofort steil auf den Neuner. Dann läuft er selbst hinterher, mitten durch.",
       bl("n6", [61, 19.5], delay=0.4), mv("n9", [60, 19], delay=1.2), ps("b1", fu(60, 19), delay=2.4), mv("n6", [64, 28], delay=4.4)),
     S("Wer ist frei?", "Ein Innenverteidiger geht auf den Neuner, der andere bleibt beim Zehner. Der Neuner schaut hoch. Frei ist der Sechser in der Mitte.",
       mv("r14", [66.5, 18], delay=0.4), mv("r15", [72, 35.5], delay=1.4), mv("k2", [86, 22], delay=1.6), bl("n9", [68, 27.5], delay=3.4)),
     S("Querpass, der Freie trifft: Punkt", "Kurzer Pass in den Lauf des Sechsers. Der zieht direkt ab und trifft. Das gibt einen Punkt für Team Neon.",
       mv("n6", [70, 27.5], delay=0.2), ps("b1", fu(70, 27.5), delay=0.6), ps("b1", [89.6, 31], after=True, delay=0.6))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die Steigerung: Ein roter Innenverteidiger darf mit in die Mittelzone.", "Ein Roter rückt ein",
    "Ein Innenverteidiger von Rot darf aus der großen Zone in die Mittelzone einrücken. Dort ist es dann vier gegen vier, und Rot hat es leichter. Dafür ist hinten eine Lücke. Erobert Neon den Ball, geht der erste Pass genau in diese Lücke.",
    sp(), [B("b1", 40.6, 55.9)] + ERSATZ,
    [S("Der Innenverteidiger rückt ein", "Der Trainer spielt den hinteren Roten an. Hinten rückt ein roter Innenverteidiger raus in die Mittelzone. Jetzt steht es dort vier gegen vier.",
       ps("b1", fu("r16"), delay=0.4), mv("r15", [60, 49.5], delay=3.8), mv("r15", list(EIN), after=True)),
     S("Pass auf ihn, abgefangen", "Rot spielt auf den Eingerückten. Unser Achter hat es kommen sehen. Er startet in den Pass und hat den Ball.",
       ps("b1", [46.6, 38.6], delay=1.2), mv("n8", [46, 38], delay=1.6)),
     S("Rein in die Lücke: Punkt", "Kopf hoch, hinten ist jetzt eine Lücke. Der Zehner läuft hinein und bekommt den Ball. Allein vor dem Torwart schiebt er ein. Das gibt einen Punkt für Team Neon.",
       bl("n8", [64, 37], delay=0.2), mv("n10", [72, 36], delay=1.0), ps("b1", fu(72, 36), delay=2.6),
       dr("n10", "b1", [79, 33], delay=4.8), ps("b1", [89.6, 30.5], after=True))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
