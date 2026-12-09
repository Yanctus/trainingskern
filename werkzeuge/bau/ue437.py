import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 12-P14 (U18+, Woche 10 Phase 5). 11 gegen 11 auf dem ganzen Platz (Full Length x Full Width, 65 x 100 m wie UE-319/UE-417).
# GROSSFELD QUER (Vorbilder ue319.py, ue417.py): Das Video liegt schon quer. Team Neon (im Video blau, im PDF navy) verteidigt
# links im 4-1-4-1 und kontert nach rechts, Team Rot (Video gold, PDF pink) baut von rechts auf. Feld x 7-91, y 3-52,
# massstab "gross", echte Platzlinien, nur die Längen-Maßlinie. Ein Trainer statt zwei, unten an der Seitenlinie in der
# Hälfte von Team Rot (dort spielt er ein).
# NUMMERN passend zur Fußballsprache: Im Original trägt der defensive Mittelfeldspieler die 4 und ein Innenverteidiger die 6.
# Hier getauscht, damit „der Sechser“ die 6 trägt: Team Neon Kette 3, 4, 5, 2; Sechser 6; davor 11, 10, 8, 7; Neuner 9.
# Team Rot neu nummeriert (alle Nummern doppelt), nach Rolle plus zehn: Außenverteidiger 12 und 13, Innenverteidiger 14
# und 15, Sechser 16, Achter 18, Zehner 20, Flügel 17 und 21, Neuner 19. Beide Torhüter neutral (k1, k2).
# Ablauf nach PDF, Ton und Video: Innenverteidiger am Ball (0:17-0:28), Außenverteidiger am Ball (0:28-0:52), Flügelspieler
# am Ball und Doppeln der Spitze (0:53-1:07), Konter nach Ballgewinn (1:03-1:14). In der Grundform läuft alles über eine
# Seite (im Video wechselt Rot zwischendurch die Seite), damit die Rollen von Neuner und Sechser an einem Stück zu sehen sind.
# Die Wertung (jeder Treffer ein Punkt) gibt das Original nicht vor; ergänzt, damit die Runde ein Ende hat.
# Fassungen: PDF Key Coaching Point 1 (Innenverteidiger am Ball: Neuner stellt den Sechser zu, Sechser den Weg zur Spitze)
# und Key Coaching Point 2 (Außenverteidiger am Ball: Neuner macht den Rückpass zu, Sechser rückt raus, die Innenverteidiger
# nehmen die Spitze zwischen sich). Die abgefangenen Pässe am Ende der Fassungen stehen im PDF als Coaching-Punkt
# („Timing opportunities to make interceptions“), im Video sind sie nicht ausgespielt.
# Sichtkegel: im Video keiner eingezeichnet; der Originaltitel nennt die Aufmerksamkeit der zentralen Spieler. Nach der
# Sichtkegel-Regel (nur wer danach selbst passt) liegt er beim Sechser nach dem Ballgewinn (Kopf hoch, steil auf den Neuner)
# und in der ersten Fassung beim roten Innenverteidiger (sucht seinen Sechser, der ist zu, also quer).
# Zweikampf: abnehmen() in der Grundform (Sechser doppelt mit dem Innenverteidiger und gewinnt den Ball gegen die Spitze).
# Die abgefangenen Pässe in den Fassungen bleiben mv() + ps().
# Keine Dublette: UE-417 (03-P14, eigenes Drittel, nach außen lenken), UE-319 (08-P14, tiefer Block), UE-412 (89-P12,
# Sechser im Rondo-Feld), UE-378, UE-333, UE-361 (kleine Felder).
FX0, FX1, FY0, FY1 = 7, 91, 3, 52
MX, MY = (FX0 + FX1) / 2, (FY0 + FY1) / 2
T = P("T", "c", 66, 55.3, "T")  # unten an der Seitenlinie in der Hälfte von Team Rot
ERSATZ = [B("s1", 69.5, 55.8), B("s2", 72, 55.8)]
POS = {"k1": (13, 27.5), "n3": (32.5, 9), "n4": (27.5, 21), "n5": (27.5, 34.5), "n2": (32.5, 46.5),
       "n6": (40.5, 27.5), "n11": (45, 6.5), "n10": (46.5, 18), "n8": (46.5, 36.5), "n7": (47, 48), "n9": (59.5, 26),
       "r19": (34, 28), "r17": (38.5, 4.5), "r21": (40, 49.5), "r18": (52.5, 13), "r20": (53, 39.5), "r16": (53, 28),
       "r12": (58.5, 5.5), "r13": (60, 46.5), "r14": (67.5, 17), "r15": (68, 38), "k2": (85, 27.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i[0] == "k" else P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, y=None):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = (POS[p] if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1, dashed=False), {"type": "circle", "x": MX, "y": MY, "r": 6.5},
         rect(FX0, MY - 15.5, 14, 31), rect(FX1 - 14, MY - 15.5, 14, 31), rect(FX0, MY - 7, 4.6, 14), rect(FX1 - 4.6, MY - 7, 4.6, 14)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "100 m", "65 m")[:1]  # rechts neben dem Tor ist kein Platz, die Breite steht in field_size

u = {"title": "Neuner und Sechser machen dicht", "code": "UE-437", "kind": "Spielform",
 "focuses": ["Verteidigen", "Zusammenspiel", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 22, "players_max": 22,
 "field_size": "65 x 100 m",
 "description": "Elf gegen elf auf dem ganzen Platz. Team Neon verteidigt im 4-1-4-1, Team Rot baut im 4-3-3 von hinten auf und lässt den Ball von Seite zu Seite laufen. Im Mittelpunkt stehen der Neuner und der Sechser von Neon. Je nachdem, wo der Ball ist, stellen sie den roten Sechser und die rote Spitze zu, und nach dem Ballgewinn kontert Neon sofort.",
 "organisation": ["Aufbauen: Der ganze Platz mit zwei großen Toren. Der Trainer steht mit vielen Bällen an der Seitenlinie in der Hälfte von Team Rot.",
  "Verteilen: Team Neon mit Torwart im 4-1-4-1, also Viererkette, davor der Sechser, eine Viererreihe im Mittelfeld und vorn der Neuner. Team Rot mit Torwart im 4-3-3, im Mittelfeld ein Sechser hinter Achter und Zehner.",
  "Ablauf: Der Trainer spielt den Ball zu einem Innenverteidiger von Rot. Rot lässt den Ball laufen und sucht den Pass durch die Mitte. Neon bleibt eng, und der Neuner und der Sechser stellen je nach Ballposition den roten Sechser und die rote Spitze zu. Der Trainer darf unterbrechen und die Positionen zeigen.",
  "Wertung: Erobert Neon den Ball, wird sofort gekontert. Jeder Treffer gibt einen Punkt für das Team, das trifft. Nach jedem Angriff spielt der Trainer den nächsten Ball zu Team Rot."],
 "organisation_show": ORG,
 "coaching_points": ["Neuner, erst den Sechser zustellen", "Ball außen? Rückpass zumachen", "Sechser, rück raus, wenn der Neuner geht", "Laut ansagen, wer wen hat"],
 "materials": ["2 Großfeldtore", "Viele Bälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Neuner und Sechser machen dicht. Elf gegen elf auf dem ganzen Platz. Team Rot baut auf, Team Neon steht eng im Vier-eins-vier-eins. Schau auf den Neuner und den Sechser von Neon. Die beiden entscheiden, ob Rot durch die Mitte kommt.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [B("b1", 66.6, 55.9)] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Trainer spielt ein, die Mitte ist zu", "Der Trainer spielt den Ball zum Innenverteidiger von Rot. Team Neon steht eng. Vorn schiebt sich der Neuner genau zwischen Ball und roten Sechser. Und unser Sechser? Der steht vor der roten Spitze. Durch die Mitte geht nichts.",
     ps("b1", fu("r15"), delay=0.4), mv("n9", [60.5, 32.5], delay=4.6), mv("n6", [40.5, 29.8], delay=9.0)),
   S("Raus zum Außenverteidiger", "Also spielt Rot raus zum Außenverteidiger. Das ist das Zeichen. Unser Rechtsaußen läuft ihn von innen an. Der Neuner lässt den roten Sechser los und macht den Rückpass zu. Den roten Sechser übernimmt jetzt unser Sechser, er rückt raus. Hinten nehmen die Innenverteidiger die rote Spitze in die Mitte.",
     ps("b1", fu("r13"), delay=0.5), mv("n7", [55.5, 44.5], delay=4.0), mv("n9", [63.5, 41.5], delay=6.6), mv("n6", [49.5, 30.2], delay=10.6),
     mv("n8", [47, 40.5], delay=11.0), mv("n4", [30, 24.5], delay=14.4), mv("n5", [30, 32], delay=14.4)),
   S("Die Linie lang, alle fallen zurück", "Innen ist alles zu, also geht's die Linie lang auf den Linksaußen von Rot. Unser Außenverteidiger stellt ihn. Der Sechser lässt sich sofort wieder fallen, vor die rote Spitze. Und der Neuner kommt zurück bis zum roten Sechser.",
     ps("b1", fu("r21"), delay=1.6), mv("n2", [35, 48], delay=4.6), mv("n7", [49, 46.5], delay=4.8), mv("n6", [39.5, 29], delay=7.2),
     mv("r16", [54.5, 34], delay=9.6), mv("n9", [58.5, 35.5], delay=11.0)),
   S("Pass in die Spitze, zwei gegen einen", "Jetzt der Pass in den Fuß der Spitze. Von hinten ist der Innenverteidiger dran, von vorn kommt der Sechser. Zwei gegen einen. Und der Sechser nimmt ihm den Ball ab.",
     mv("r19", [35.5, 32], delay=0.3), ps("b1", fu(35.5, 32), delay=0.9), mv("n5", [31, 36.5], delay=3.0), abnehmen("n6", "b1", delay=6.4)),
   S("Steil auf den Neuner: Punkt", "Ball gewonnen, sofort Kopf hoch. Der Neuner startet zwischen den beiden Innenverteidigern durch, und der Ball kommt steil in seinen Lauf. Er schiebt am Torwart vorbei ein. Das gibt einen Punkt für Team Neon. Danach spielt der Trainer den nächsten Ball wieder zu Rot.",
     bl("n6", [56, 29.5], weite=45, dauer=2.6, delay=0.8), mv("n9", [76, 25.5], delay=2.6), ps("b1", fu(76, 25.5), delay=5.6),
     mv("r15", [73, 32], delay=5.8), mv("r14", [73, 20.5], delay=6.0), mv("n10", [58, 20], delay=6.2), mv("n7", [60, 43], delay=6.4),
     ps("b1", [90.5, 22.8], delay=9.6))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Hat der Innenverteidiger den Ball, stellt unser Neuner den roten Sechser zu.", "Innenverteidiger am Ball",
    "Der Neuner rennt den Innenverteidiger nicht blind an. Er bleibt zwischen Ball und rotem Sechser und lenkt das Spiel so auf eine Seite. Hinter ihm stellt unser Sechser den Passweg zur roten Spitze zu. Rot kann nur quer oder nach außen spielen, und das Spiel bleibt vor uns.",
    sp(), [B("b1", *fu("r14"))] + ERSATZ,
    [S("Sechser im Passweg, Neuner davor", "Der Innenverteidiger von Rot hat den Ball. Steil auf die Spitze? Da steht unser Sechser im Weg. Also sucht er seinen Sechser. Aber da schiebt sich der Neuner genau dazwischen. Bleibt nur der Querpass.",
       mv("n6", [40.5, 25.8], delay=2.8), bl("r14", fu("r15"), von=list(POS["r16"]), dauer=4.4, delay=5.8), mv("n9", [60.5, 22.5], delay=7.4),
       ps("b1", fu("r15"), delay=10.4)),
     S("Rot verlagert, der Neuner bleibt davor", "Der Ball ist drüben beim anderen Innenverteidiger. Der Neuner schiebt mit rüber und bleibt vor dem roten Sechser. Auch unser Sechser macht die paar Schritte mit. Das Mittelfeld rückt nach.",
       mv("n9", [60.5, 32.5], delay=3.0), mv("n6", [40.5, 29.8], delay=6.8), mv("n10", [46.5, 21], delay=9.6), mv("n8", [46.5, 39], delay=9.6),
       mv("n11", [45, 10], delay=9.8), mv("n7", [48, 49], delay=9.8)),
     S("Steil gespielt, abgefangen", "Rot wird ungeduldig und spielt trotzdem steil auf die Spitze. Darauf hat der Sechser gewartet. Ein Schritt in den Passweg, und der Ball gehört Neon.",
       ps("b1", [42.5, 30.9], delay=2.2), mv("n6", [41.9, 30.3], delay=2.6))],
    dims=DIMS),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Ist der Ball beim Außenverteidiger, macht der Neuner den Rückpass zu, und der Sechser rückt raus.", "Außenverteidiger am Ball",
    "Geht der Ball raus zum Außenverteidiger, lässt der Neuner den roten Sechser los und stellt den Rückpass zu den Innenverteidigern zu. Den roten Sechser übernimmt jetzt unser Sechser. Er rückt raus und macht den Passweg zu oder fängt den Ball ab. Dafür nehmen die beiden Innenverteidiger die rote Spitze zwischen sich. Rot kommt aus dieser Seite nicht mehr raus.",
    sp(n9=(60.5, 22.5)), [B("b1", *fu("r14"))] + ERSATZ,
    [S("Ball raus, der Neuner macht hinten zu", "Diesmal spielt der Innenverteidiger raus auf den Außenverteidiger. Unser Linksaußen läuft an. Und der Neuner? Der lässt den roten Sechser stehen und stellt sich in den Rückpass.",
       ps("b1", fu("r12"), delay=0.6), mv("n11", [53, 9.8], delay=4.0), mv("n9", [63, 11.8], delay=6.4)),
     S("Sechser rückt raus, Kette übernimmt", "Jetzt ist der rote Sechser frei, aber nur kurz. Unser Sechser rückt raus und steht schon bei ihm. Hinter ihm ist jetzt Platz. Darum rücken die beiden Innenverteidiger zusammen und nehmen die rote Spitze zwischen sich.",
       mv("n6", [49, 25.5], delay=3.0), mv("n10", [48.5, 15.5], delay=3.6), mv("n4", [30, 24.5], delay=8.4), mv("n5", [30, 31.8], delay=8.4)),
     S("Pass nach innen abgefangen", "Der Außenverteidiger versucht es trotzdem nach innen. Unser Sechser geht dazwischen und hat den Ball. Und jetzt kontert Neon.",
       ps("b1", [54.8, 23.6], delay=1.6), mv("n6", [54.2, 23], delay=2.0))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
