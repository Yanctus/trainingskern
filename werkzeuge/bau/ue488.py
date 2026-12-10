import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
# 49-P14 (U18+, Woche 41 Phase 3). Elf gegen elf in einem achteckigen Feld von 60 x 50 Yards (55 x 46 m, gerundet 45 x 55 m):
# ein ganzer Platz im Kleinen mit zwei großen Toren, die vier Ecken abgeschnitten, zwei Minitore in den Ecken neben dem Tor
# des trainierten Teams.
# GROSSFELD QUER (Vorbild ue437.py): massstab "gross", Feld x 9-89, y 4-51 (in der Länge gestreckt wie beim halben Feld).
# Trainiert wird das Konterteam im 4-2-3-1 (PDF pink) = Team Neon: verteidigt das große Tor LINKS mit den zwei Minitoren in
# den Ecken und kontert nach rechts. Gegenüber dem PDF (Tor von Neon unten) im Uhrzeigersinn gedreht, nicht gespiegelt
# (PDF links = oben). Die Achteck-Schrägen beginnen hier an den Torraum-Ecken auf der Torlinie (im PDF an der Torraum-Vorderkante).
# Strafräume und Torräume kleiner gezeichnet wie im PDF (kein echtes Maß), Mittelkreis nur Zierde.
# NUMMERN: Neon wie im PDF (Kette 3, 4, 5, 2; Doppelsechs 8 und 6; 11, 10, 7; Neuner 9). Rot (PDF navy, 4-3-3) nach Rolle
# plus zehn: Innenverteidiger 15 und 14, Außenverteidiger 12 und 13, Sechser 16, Achter 18, Zehner 20, Flügel 17 und 21,
# Neuner 19. Beide Torhüter neutral (k1, k2). Ein Trainer statt Einspielen von außen: steht unten an der Seitenlinie.
# Ablauf nach PDF, Ton und Video: Rot baut über außen auf, Neon fängt den Pass auf den Flügel ab (PDF „intercept“), spielt
# sofort steil auf den Neuner, Ablage und Abdrehen, Konter im Vier gegen drei.
# Wertung: Rot Minitor ein Punkt, großes Tor zwei Punkte (Original). Ergänzt: Ein Treffer von Neon ins große Tor gibt ebenfalls
# zwei Punkte (im Original für das Konterteam keine Zahl genannt).
# Fassungen: Key Coaching Point (Rot trifft nur, wenn beide Außenverteidiger in der Hälfte von Neon stehen; Neon nutzt den Raum
# dahinter) und Progression (Rot lässt hinten nur die zwei Innenverteidiger, Sechser und beide Außen gehen mit; Neon spielt
# nach dem Ballgewinn sofort ins Drei gegen zwei).
# Sichtkegel: im Original kein Scannen eingezeichnet (Text, Ton „recognise attacking opportunities“). Nach der Kegel-Regel
# ergänzt: Der Balleroberer nimmt vor dem ersten Pass nach vorn den Kopf hoch (Grundform und beide Fassungen).
# Zweikampf: abnehmen() in der zweiten Fassung (der Sechser gegen den roten Zehner). Grundform und erste Fassung: abgefangene
# Pässe (mv + ps).
# Keine Dublette: UE-466 (37-P10, halbes Feld, Gegenkonter), UE-319 (tiefer Block, ganzer Platz), UE-437 (12-P14, Neuner und
# Sechser), UE-453 (08-P3, Konter aus der Tiefe ohne Elf gegen elf).
FX0, FX1, FY0, FY1 = 9, 89, 4, 51
MX, MY = 49, 27.5
T = P("T", "c", 62, 55.3, "T")
ERSATZ = [B("s1", 65.5, 55.8), B("s2", 68, 55.8)]
POS = {"k1": (16.5, 27.5), "n4": (25.5, 21), "n5": (25.5, 34), "n3": (35.5, 12), "n2": (35.5, 46),
       "n8": (41.5, 21), "n6": (41.5, 35), "n11": (60, 14), "n10": (60.5, 27.5), "n7": (60, 41.5), "n9": (67, 27.5),
       "r19": (32, 27.5), "r17": (29, 8), "r21": (29, 47), "r18": (48, 21), "r20": (47.5, 38), "r16": (54.5, 28),
       "r12": (53.5, 6.5), "r13": (53.5, 48.5), "r15": (73.5, 20), "r14": (73.5, 35), "k2": (84, 27.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i[0] == "k" else P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, y=None):
    x, y = (POS[p] if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def schau(who, a, b, weit=18, **k): return bl(who, [round(v, 1) for v in __import__("halbfeld").richt(a, b, weit)], **k)
# Achteck: Schrägen von den Torraum-Ecken auf der Torlinie zur Seitenlinie
TY0, TY1 = 20, 35
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1, dashed=False), {"type": "circle", "x": MX, "y": MY, "r": 6.5},
         rect(FX0, 12, 15, 31), rect(FX1 - 15, 12, 15, 31), rect(FX0, TY0, 5.5, TY1 - TY0), rect(FX1 - 5.5, TY0, 5.5, TY1 - TY0),
         line(FX0, TY0, 33, FY0, dashed=False), line(FX0, TY1, 33, FY1, dashed=False),
         line(FX1, TY0, 65, FY0, dashed=False), line(FX1, TY1, 65, FY1, dashed=False)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"},
        {"x": 15, "y": 8, "side": "left"}, {"x": 15, "y": 47, "side": "left"}]
DIMS = dims(FX0, FX1, FY0, FY1, "55 m", "45 m")[:1]
# Grundform
R12A = (46, 7)          # der rechte Außenverteidiger von Rot dribbelt an
FANG = (36.5, 8.2)      # dort läuft unser linker Außenverteidiger in den Pass
N9A = (64, 23)          # der Neuner kommt entgegen
N11A = (59, 17.5)       # der Linksaußen holt sich die Ablage
# Fassung 1: beide Außenverteidiger von Rot hoch
V1 = dict(r12=(44, 6.5), r13=(44, 50.5))
FANG1 = (46.5, 15)
N11B = (68, 9.5)

u = {"title": "Konter über den Neuner", "code": "UE-488", "kind": "Spielform",
 "focuses": ["Umschalten", "Verteidigen", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 22, "players_max": 22,
 "field_size": "45 x 55 m",
 "description": "Elf gegen elf in einem achteckigen Feld mit zwei großen Toren. Team Rot greift im 4-3-3 an und trifft ins Minitor für einen Punkt oder ins große Tor für zwei. Team Neon verteidigt im 4-2-3-1, holt sich den Ball und kontert sofort über den Neuner. Vorn entsteht so oft ein Vier gegen drei.",
 "organisation": ["Aufbauen: Ein Feld von 45 mal 55 Metern mit zwei großen Toren, die vier Ecken schräg abgeschnitten. In den beiden Ecken neben dem Tor von Team Neon steht je ein Minitor.",
  "Verteilen: Team Neon mit Torwart im 4-2-3-1, Team Rot mit Torwart im 4-3-3. Der Trainer steht mit vielen Bällen an der Seitenlinie.",
  "Ablauf: Rot baut auf und greift das Tor von Neon und die Minitore an. Neon verteidigt kompakt, fängt Pässe ab und spielt nach dem Ballgewinn sofort steil auf den Neuner. Der legt ab oder dreht ab, und Zehner und Flügelspieler sprinten mit.",
  "Wertung: Ein Treffer von Rot ins Minitor gibt einen Punkt, ins große Tor zwei Punkte. Trifft Neon nach dem Konter, gibt das zwei Punkte für Team Neon. Danach spielt der Trainer den nächsten Ball zu Rot."],
 "organisation_show": ORG,
 "coaching_points": ["Ball erobert? Sofort steil auf den Neuner", "Neuner, kurz entgegen, ablegen, abdrehen", "Mitsprinten, aus vier gegen drei was machen", "Der Pass in die Spitze muss scharf und genau sein"],
 "materials": ["2 Großfeldtore", "2 Minitore", "Hütchen für das Achteck", "Viele Bälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Konter über den Neuner. Elf gegen elf, Team Rot greift an und hat dafür zwei Minitore und das große Tor. Team Neon verteidigt im Vier-zwei-drei-eins. Hat Neon den Ball, geht's sofort steil auf den Neuner, und vorn wird's ein Vier gegen drei.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [B("b1", *fu("r12"))] + ERSATZ,
  "steps": [
   S("Rot baut über außen auf", "Rot hat den Ball beim rechten Außenverteidiger. Er dribbelt an. Unser Block schiebt rüber zur Ballseite.",
     dr("r12", "b1", list(R12A), delay=1.6), mv("n8", [41, 17.5], delay=3.6), mv("n11", [56, 12.5], delay=3.8), mv("n10", [57.5, 24], delay=4.0)),
   S("Pass die Linie lang, abgefangen", "Er will die Linie lang auf seinen Rechtsaußen spielen. Aber unser linker Außenverteidiger hat's kommen sehen. Er läuft in den Pass und hat den Ball.",
     ps("b1", fu(FANG), delay=3.4), mv("n3", list(FANG), delay=3.6)),
   S("Kopf hoch, steil auf den Neuner", "Kopf hoch und sofort nach vorn. Der Neuner kommt den Innenverteidigern entgegen und kriegt den Ball scharf in den Fuß.",
     schau("n3", FANG, N9A, delay=0.3), mv("n9", list(N9A), delay=1.6), ps("b1", fu(N9A), delay=3.0)),
   S("Ablage, der Neuner dreht ab", "Mit einem Kontakt legt er ab auf den Linksaußen. Dann dreht er sich weg, in den Rücken der Innenverteidiger. Zehner und Rechtsaußen sprinten mit. Vier gegen drei.",
     mv("n11", list(N11A), delay=0.4), ps("b1", fu(N11A), delay=1.2), mv("n9", [78, 25], delay=3.2), mv("r15", [77.5, 19], delay=3.6),
     mv("n10", [70, 32], delay=5.4), mv("n7", [71, 42], delay=5.6), mv("r16", [63, 33.5], delay=5.8), mv("r14", [78, 34], delay=6.0)),
   S("In den Lauf des Neuners: zwei Punkte", "Der Linksaußen nimmt den Ball mit nach vorn. Dann der Pass in den Lauf des Neuners. Der schiebt am Torwart vorbei ein. Das gibt zwei Punkte für Team Neon. Danach geht der nächste Ball an Rot.",
     dr("n11", "b1", [67, 15], delay=0.4), mv("r15", [73, 13.5], delay=0.8), mv("n9", [80, 24.5], delay=2.0), ps("b1", fu(80, 24.5), delay=2.8), mv("k2", [84.5, 31], delay=3.4),
     ps("b1", [89.6, 24], delay=5.0))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Rot darf nur treffen, wenn beide Außenverteidiger in unserer Hälfte stehen. Genau dahinter ist der Platz für unseren Konter.", "Raum hinter den Außen",
    "Für Team Rot zählt ein Treffer nur, wenn beide Außenverteidiger in der Hälfte von Neon stehen. Rot greift also mit vielen Leuten an. Hinter den Außenverteidigern bleibt dafür viel Platz. Wer bei Neon den Ball abfängt, spielt sofort in diesen Raum, und vorn wird es ein Vier gegen drei.",
    sp(**V1), [B("b1", *fu(V1["r12"]))] + ERSATZ,
    [S("Beide Außen hoch, Pass abgefangen", "Beide roten Außenverteidiger sind weit vorn. Der rechte spielt nach innen auf seinen Achter. Unser Achter liest das und läuft in den Pass.",
       ps("b1", fu(FANG1), delay=3.6), mv("n8", list(FANG1), delay=3.8)),
     S("In den Raum hinter dem Außen", "Kopf hoch. Hinter dem roten Außenverteidiger ist alles frei. Der Linksaußen startet und kriegt den Ball in den Lauf.",
       schau("n8", FANG1, N11B, delay=0.3), mv("n11", list(N11B), delay=1.4), ps("b1", fu(N11B), delay=2.6)),
     S("Vier gegen drei: zwei Punkte", "Er zieht nach innen. Der Zehner kommt mit, der Neuner bindet die Innenverteidiger. Querpass auf den Zehner, und der schießt ins lange Eck. Das gibt zwei Punkte für Team Neon.",
       dr("n11", "b1", [71.5, 13], delay=0.3), mv("n10", [69, 25.5], delay=0.6), mv("n9", [78, 31], delay=1.4), mv("r15", [77.5, 17], delay=1.8),
       mv("r14", [80, 35], delay=2.0), mv("k2", [84.5, 23.5], delay=4.0), ps("b1", fu(69, 25.5), delay=4.0), ps("b1", [89.6, 30.5], delay=6.4))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die Steigerung: Rot lässt hinten nur die zwei Innenverteidiger. Gegen unsere drei vorn ist das ein Drei gegen zwei.", "Drei gegen zwei vorn",
    "Team Rot darf nur treffen, wenn beide Außenverteidiger und der Sechser in der Hälfte von Neon stehen. Hinten bleiben damit nur die zwei Innenverteidiger. Neon lässt vorn drei Spieler stehen. Nach dem Ballgewinn geht der erste Pass sofort nach vorn, bevor Rot zurück ist.",
    sp(), [B("b1", *fu("r20"))] + ERSATZ,
    [S("Rot rückt auf, hinten nur zwei", "Rot schiebt nach vorn. Beide Außenverteidiger und der Sechser rücken auf. Hinten stehen nur noch die zwei Innenverteidiger. Der rote Zehner dribbelt an.",
       mv("r12", [44, 5], delay=0.6), mv("r13", [44, 50], delay=0.8), mv("r16", [50.5, 30.5], delay=2.4), dr("r20", "b1", [45.5, 37], delay=6.0)),
     S("Der Sechser holt sich den Ball", "Unser Sechser geht drauf, bleibt dran und nimmt ihm den Ball ab.",
       abnehmen("n6", "b1", [43, 40], delay=1.0)),
     S("Sofort nach vorn, drei gegen zwei", "Kopf hoch. Der Rechtsaußen startet in den Rücken des Innenverteidigers. Der Ball kommt sofort steil, in seinen Lauf.",
       schau("n6", (43, 40), (74, 43.5), delay=0.3), mv("n7", [74, 43.5], delay=1.4), ps("b1", fu(74, 43.5), delay=2.6)),
     S("Querpass zum Neuner: zwei Punkte", "Der Innenverteidiger muss raus. Jetzt ist innen der Neuner frei. Querpass, und der Neuner schiebt ein. Das gibt zwei Punkte für Team Neon. Danach geht der nächste Ball an Rot.",
       mv("r14", [80, 40], delay=0.3), mv("n9", [73, 29], delay=1.0), mv("r15", [79, 22], delay=1.4), ps("b1", fu(73, 29), delay=3.2),
       mv("k2", [85, 25], delay=3.6), ps("b1", [89.6, 30.5], delay=4.8))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
