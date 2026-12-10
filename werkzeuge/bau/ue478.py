import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 66-P6 (U18+, Woche 35 Phase 3). Sechs plus Torwart gegen fünf plus Torwart auf 40 x 30 Yards (37 x 27 m, gerundet
# 35 x 25 m), Ecken schräg abgeschnitten, zwei große Tore. Lage wie im PDF (Tore oben und unten), nichts gedreht oder
# gespiegelt: Feld x 16-79, y 4-51. Die gestrichelte Querlinie des Originals ist hier die Abseitslinie (Annahme: im
# Original nur gezeichnet, „stay onside“ steht in den Coaching-Punkten).
# Teams: Angreifer (PDF pink, Video blau) = Team Neon, greift nach oben an: Innenverteidiger 5 (links) und 4 (rechts),
# Sechser 6 (Original „CM“), Neuner 9, Linksaußen 11, Rechtsaußen 7. Verteidiger (PDF navy, Video rot) = Team Rot, plus
# zehn nach Rolle: Innenverteidiger 14, Außenverteidiger 13 (links aus Sicht von Neon) und 12, Sechser 16, Neuner 19.
# Beide Torhüter neutral (k1 unten bei Neon, k2 oben). Ein Trainer statt zwei, unten links in der Ecke.
# Positionen gegenüber Video leicht verschoben (3D-Abstand), der rote Neuner presst den linken Innenverteidiger.
# Ablauf Grundform = Lösung 1 (Ton 0:27-0:45, Video): der rote Sechser rückt raus, rechter Innenverteidiger -> Neuner
# (lässt sich fallen) -> Ablage auf den Sechser -> steil hinter den Außenverteidiger auf den Linksaußen.
# Wertung ergänzt (das Original nennt keine): Treffer von Neon ein Punkt für Neon; erobert Rot den Ball, kontert es auf das
# untere Tor, Treffer ein Punkt für Rot.
# Fassungen: Lösung 2 (der Außenverteidiger rückt ein, Ball weit auf den Rechtsaußen) und Lösung 4 (der Neuner lässt sich
# fallen, der Innenverteidiger geht mit, der Linksaußen läuft innen in die Lücke). Lösung 3 (langer Ball vom freien
# Innenverteidiger) nur in den coaching_points angedeutet (nur zwei Fassungen erlaubt).
# Sichtkegel: Original „Recognise when to release the 3rd man runner“ -> beim Sechser (Grundform, Fassung 1: zum Neuner,
# nach der Annahme schwenkt er zum Läufer) und beim Neuner in Fassung 2. Kein Zweikampf ausgespielt.
# Keine Dublette: UE-447 (48-P3, Passmuster über Kreuz), UE-465 (66-P10, Zehner legt ab), UE-396 sind andere Formen.
FX0, FX1, FY0, FY1 = 16, 79, 4, 51
MX = 47.5
AL = 22.5   # Abseitslinie
T = P("T", "c", 9, 55.3, "T")
ERSATZ = [B("s1", 12.5, 55.8), B("s2", 15, 55.8)]
POS = {"k2": (47.5, 6.8), "r14": (56.5, 15), "r13": (29.5, 18.5), "r12": (66, 18.5),
       "n11": (19.5, 26), "n9": (47.5, 26), "n7": (75.5, 26), "r16": (57, 32), "n6": (38, 33),
       "r19": (29, 41), "n4": (66.5, 41), "n5": (20, 43), "k1": (47.5, 48)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i[0] == "k" else P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, y=None):
    x, y = (POS[p] if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def kurz(von, nach, l=20):
    dx, dy = nach[0] - von[0], nach[1] - von[1]; f = min(1, l / (dx * dx + dy * dy) ** 0.5)
    return [round(von[0] + dx * f, 1), round(von[1] + dy * f, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0),
         line(FX0 + 9.5, FY0, FX0, FY0 + 14, dashed=False), line(FX1 - 9.5, FY0, FX1, FY0 + 14, dashed=False),
         line(FX0, FY1 - 14, FX0 + 9.5, FY1, dashed=False), line(FX1, FY1 - 14, FX1 - 9.5, FY1, dashed=False),
         rect(37, FY0, 21, 8), rect(37, FY1 - 8, 21, 8), line(FX0, AL, FX1, AL)]
CONES = [C(FX0 + 9.5, FY0), C(FX0, FY0 + 14), C(FX1 - 9.5, FY0), C(FX1, FY0 + 14),
         C(FX0, FY1 - 14), C(FX0 + 9.5, FY1), C(FX1, FY1 - 14), C(FX1 - 9.5, FY1), C(FX0, AL), C(FX1, AL)]
TORE = [{"x": MX, "y": FY0, "side": "top", "size": "gross"}, {"x": MX, "y": FY1, "side": "bottom", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "35 m", "25 m")
N9 = (51, 31)          # dorthin lässt sich der Neuner fallen
R16 = (63, 34)         # dorthin rückt der rote Sechser raus
W11a = (22.5, 16)      # Zwischenpunkt: der Linksaußen läuft außen um den Außenverteidiger
L11 = (33, 10.5)       # dort bekommt der Linksaußen den Ball hinter dem Außenverteidiger
# Fassung 1: Außenverteidiger rückt ein, Ball weit auf den Rechtsaußen
L7 = (64, 9.5)
N9v = (48.5, 31)       # Neuner nach dem Fallenlassen (Fassung 1, 3D-Abstand zum roten Sechser)
# Fassung 2: der Neuner lässt sich fallen, der Innenverteidiger geht mit
V2 = dict(r19=(29.5, 46))
N9b = (36, 28)
R14b = (41.5, 24.5)
W11 = (27, 12.5)       # Zwischenpunkt: der Linksaußen läuft hinter dem Außenverteidiger nach innen
L11b = (33.5, 10.5)

u = {"title": "Sechser schickt den Flügel steil", "code": "UE-478", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Passspiel", "Torschuss"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 13, "players_max": 13,
 "field_size": "35 x 25 m",
 "description": "Sechs plus Torwart gegen fünf plus Torwart auf zwei große Tore. Team Neon spielt den Ball über den Neuner auf den freien Sechser, und der schickt einen Flügel hinter die Abwehr. Die Flügel starten erst mit dem Pass, sonst stehen sie im Abseits. Erobert Rot den Ball, kontert es auf das andere Tor.",
 "organisation": ["Aufbauen: Ein Feld von 35 mal 25 Metern mit zwei großen Toren. Die vier Ecken sind schräg abgeschnitten. Quer durch die vordere Hälfte läuft eine gestrichelte Abseitslinie.",
  "Verteilen: Team Neon mit Torwart, zwei Innenverteidigern, Sechser, Neuner und zwei Flügeln. Team Rot mit Torwart, Innenverteidiger, zwei Außenverteidigern, Sechser und Neuner. Der Trainer steht mit Bällen in einer Ecke.",
  "Ablauf: Neon baut von hinten auf und sucht den Weg hinter die Abwehr. Der Ball läuft über den Neuner auf den freien Sechser, der Flügel startet mit dem Pass. Über die Abseitslinie darf ein Neon-Spieler erst, wenn der Ball gespielt ist.",
  "Wertung: Jeder Treffer von Neon gibt einen Punkt für Team Neon. Erobert Rot den Ball und trifft, gibt das einen Punkt für Team Rot. Danach spielt der Trainer den nächsten Ball zum Torwart von Neon."],
 "organisation_show": ORG,
 "coaching_points": ["Flügel, erst mit dem Pass starten", "Den Pass verstecken, dann spielen", "Ansagen, wann der Läufer geht", "Steht der Sechser zu? Lang vom Innenverteidiger"],
 "materials": ["2 große Tore", "10 Hütchen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Sechser schickt den Flügel steil. Sechs gegen fünf, dazu zwei Torhüter. Team Neon greift nach oben an und will einen Flügel hinter die Abwehr schicken. Die gestrichelte Linie ist die Abseitslinie.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n4"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Der rote Sechser rückt raus", "Der rechte Innenverteidiger hat den Ball. Der rote Sechser rückt raus und will ihn stören. Dahinter wird's frei, der Neuner lässt sich fallen und bekommt den Ball.",
     mv("r16", list(R16), delay=2.6), mv("n9", list(N9), delay=4.8), ps("b1", fu(N9), delay=6.8)),
   S("Ablage auf den Sechser", "Der Sechser steht offen und schaut zum Neuner. Der legt direkt ab.",
     bl("n6", fu(N9), delay=0.3), ps("b1", fu("n6"), delay=2.6)),
   S("Linksaußen startet, Ball hinter die Kette", "Mit der Annahme sieht der Sechser den Linksaußen. Der startet genau jetzt hinter den Außenverteidiger, und der Ball kommt flach in seinen Lauf.",
     bl("n6", kurz(POS["n6"], fu(L11)), von=fu(N9), dauer=1.3), mv("n11", list(W11a), delay=2.4), mv("n11", list(L11), after=True), ps("b1", fu(L11), delay=4.4)),
   S("Abschluss: Punkt für Team Neon", "Er zieht nach innen und schließt ab. Das gibt einen Punkt für Team Neon. Danach spielt der Trainer den nächsten Ball zum Torwart von Neon.",
     dr("n11", "b1", [38, 9.5], delay=0.3), mv("r13", [31, 13], delay=0.6), mv("k2", [44.5, 7], delay=1.0), ps("b1", [44.5, 3.8], after=True))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Rückt der Außenverteidiger ein, ist der Flügel auf der anderen Seite frei.", "Flügel auf der anderen Seite",
    "Wieder kommt der Ball über den Neuner zum Sechser. Diesmal rückt der rote Außenverteidiger ein und macht den Weg zum Linksaußen zu. Dann ist auf der anderen Seite Platz. Der Rechtsaußen startet hinter seinen Gegenspieler, und der Sechser spielt den Ball weit rüber.",
    sp(n9=N9v), [B("b1", *fu(N9v))] + ERSATZ,
    [S("Ablage auf den Sechser", "Wie eben, der Neuner hat sich fallen lassen. Er legt ab auf den Sechser, und der schaut zu ihm.",
       bl("n6", fu(N9v), delay=1.6), ps("b1", fu("n6"), delay=3.4)),
     S("Innen zu, weit rüber auf rechts", "Jetzt rückt der Außenverteidiger ein, innen ist zu. Der Sechser sieht es und schaut rüber. Der Rechtsaußen startet, und der Ball geht weit in seinen Lauf.",
       mv("r13", [36, 21], delay=0.4), mv("r14", [49, 17], delay=0.6), bl("n6", kurz(POS["n6"], fu(L7)), von=[34, 14], dauer=1.3, delay=2.6),
       mv("n7", list(L7), delay=4.6), ps("b1", fu(L7), delay=5.8)),
     S("Abschluss: Punkt", "Er nimmt den Ball mit und schließt ab. Punkt für Team Neon.",
       dr("n7", "b1", [57.5, 9.5], delay=0.3), mv("k2", [50.5, 7], delay=0.6), ps("b1", [50.5, 3.8], after=True))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Der Neuner lässt sich fallen und nimmt den Innenverteidiger mit.", "Neuner kommt, Flügel geht",
    "Jetzt ist der Neuner das Bindeglied. Er lässt sich fallen, und der rote Innenverteidiger geht mit. Hinter ihm ist eine Lücke. Der Linksaußen läuft hinter dem Außenverteidiger nach innen in diese Lücke, und der Neuner legt den Ball direkt hinein. Ist Platz, geht der Ball auch gleich ohne den Neuner in die Lücke.",
    sp(**V2), [B("b1", *fu("n5"))] + ERSATZ,
    [S("Der Neuner kommt, der Rote geht mit", "Der linke Innenverteidiger hat den Ball. Der Neuner lässt sich fallen, und der rote Innenverteidiger geht mit. Der Neuner schaut zum Ball und bekommt ihn.",
       mv("n9", list(N9b), delay=1.8), mv("r14", list(R14b), delay=2.4), bl("n9", fu("n5"), delay=5.6), ps("b1", fu(N9b), delay=6.4)),
     S("Linksaußen läuft innen in die Lücke", "Hinter ihm ist jetzt eine Lücke. Der Linksaußen läuft hinter dem Außenverteidiger nach innen, und der Neuner legt direkt in den Lauf.",
       bl("n9", kurz(N9b, fu(L11b)), von=fu("n5"), dauer=1.3), mv("n11", list(W11), delay=1.6), mv("n11", list(L11b), after=True),
       ps("b1", fu(L11b), delay=4.2)),
     S("Abschluss: Punkt", "Er ist allein vor dem Torwart und schiebt ein. Punkt für Team Neon.",
       dr("n11", "b1", [38.5, 9.5], delay=0.3), mv("k2", [44.5, 7], delay=0.6), ps("b1", [44.5, 3.8], after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
