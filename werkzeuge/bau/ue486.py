import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 39-P6 (U18+, Woche 39 Phase 2). 10 x 30 Yards = 9 x 27 m (gerundet 9 x 25 m), drei Zonen zu je etwa 10 Yards: zwei
# Rondo-Felder an den Enden, dazwischen ein Sprintstreifen.
# LANGES FELD QUER: PDF gegen den Uhrzeigersinn gedreht (PDF oben = links), damit das erste Rondo links liegt. Feld x 9-89,
# y 9-47 (in der Tiefe etwas gestreckt, sonst passen sechs Figuren im Rondo-Feld nicht mit 3D-Abstand), Spalten im Abstand 8,5.
# Vier Paare im Original (Hellblau, Gelb, Pink am Ball bzw. wartend, Navy verteidigt). Seit 10.12.2026 in vier Farben wie im
# Original: Team Neon (4 und 8), Team Blau (9 und 10, team "d"), Team Pink (2 und 3, team "e"), die Verteidiger Team Rot (14, 16). Im Text nur Rolle
# oder Ort. Ein Trainer statt zwei, unten in der Mitte.
# Ablauf nach PDF, Ton und Video: vier gegen zwei im ersten Feld, nach fünf Pässen Ball rüber zu den zwei Wartenden; beide
# Verteidiger und zwei Angreifer sprinten rüber, drüben wieder vier gegen zwei. Ballgewinn: Rollentausch mit dem Paar, das den
# Ball verloren hat. Wertung ergänzt (Verlagerung = Punkt für die Angreiferpaare, Ballgewinn = Punkt für die Verteidiger).
# Fassungen: Key Coaching Point (Verteidiger zu weit auseinander, Pass durch die Lücke; danach eng zusammen) als Coaching-Punkt,
# Progression (Rondo-Felder kürzer, etwa 7 m statt 9 m, Sprintstreifen länger) als Steigerung.
# Sichtkegel: Kein Sichtkegel im Original (Text, Ton und Skizze geprüft).
# Zweikampf: abnehmen() in der Steigerung; in der Grundform abgefangener Pass (mv + ps).
# Keine Dublette: UE-110 (4 gegen 3 mit Übergabe), UE-375 (3 gegen 1, Doppel-Rondo), UE-472 (5 gegen 3, drei Presser).
FX0, FX1, FY0, FY1 = 9, 89, 9, 47
Z1, Z2 = 36.5, 61.5
T = P("T", "c", 49, 55.3, "T")
ERSATZ = [B("s1", 52.5, 55.8), B("s2", 55, 55.8)]
POS = {"n4": (10, 28), "n8": (18.5, 11), "r14": (18.5, 30), "r16": (27, 28), "n9": (27, 44), "n10": (35.5, 30),
       "n3": (79.5, 12), "n2": (88, 28)}
FARBE = {"n4": "a", "n8": "a", "n9": "d", "n10": "d", "n2": "e", "n3": "e"}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, FARBE.get(i, "b"), x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p, y=None, **k):
    x, y = ((k.get(p) or POS[p]) if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]   # Zonen über die Hütchen an den Seitenlinien
def huetchen(a, b, pre=""):
    return [C(x, y, **({"id": f"{pre}{i}"} if pre else {})) for i, (x, y) in enumerate([(x, y) for x in (FX0, a, b, FX1) for y in (FY0, FY1)])]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "9 m", rx=95)
# Grundform: drüben nach dem Sprint
DR = dict(n10=(63, 32), n9=(71.5, 43), r16=(71.5, 20), r14=(80, 40))
FANG = (77, 31.5)
# Steigerung: kürzere Rondo-Felder
W1, W2 = 29.5, 68.5
V2 = dict(n4=(10, 28), n8=(18.5, 11), r14=(18.5, 28), n9=(18.5, 44), r16=(27, 20), n10=(27, 37))
V2DR = dict(n10=(69.5, 36), n9=(79.5, 42), r16=(76, 20), r14=(83, 33))

u = {"title": "Vier gegen zwei, Sprint rüber", "code": "UE-486", "kind": "Übungsform",
 "focuses": ["Passspiel", "Umschalten", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 8, "players_max": 8,
 "field_size": "9 x 25 m",
 "description": "Ein schmales Feld mit drei Zonen: zwei Rondo-Felder an den Enden, dazwischen ein Sprintstreifen. Vier Paare spielen, im ersten Feld halten zwei Paare den Ball gegen ein Verteidigerpaar. Nach fünf Pässen geht der Ball rüber zum wartenden Paar, und alle sprinten hinterher. Wer den Ball verliert, verteidigt.",
 "organisation": ["Aufbauen: Ein Feld von etwa 9 mal 25 Metern, mit Hütchen in drei Zonen geteilt. An beiden Enden ein Rondo-Feld von etwa 9 mal 9 Metern, in der Mitte der Sprintstreifen.",
  "Verteilen: Vier Paare in vier Farben. Team Neon und Team Blau spielen im linken Feld vier gegen zwei gegen Team Rot, Team Pink wartet im rechten Feld. Der Trainer steht mit Bällen unten in der Mitte.",
  "Ablauf: Nach fünf Pässen geht der Ball rüber zum wartenden Paar. Beide Verteidiger sprinten hinterher, ein Angreiferpaar sprintet mit, drüben gibt es wieder vier gegen zwei. Erobern die Verteidiger den Ball, tauschen sie mit dem Paar, das ihn verloren hat.",
  "Wertung: Jede Verlagerung nach fünf Pässen gibt einen Punkt für die zwei Angreiferpaare, jeder Ballgewinn gibt einen Punkt für das Verteidigerpaar. Jedes Paar zählt für sich, geht der Ball ins Aus, bringt der Trainer einen neuen."],
 "organisation_show": ORG,
 "coaching_points": ["Kurz und scharf passen", "Beim Verlagern sofort hinterher sprinten", "Zu zweit verteidigen, Passwege zu", "Drüben anbieten, Winkel schaffen"],
 "materials": ["8 Hütchen", "Leibchen in vier Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Vier gegen zwei, Sprint rüber. Zwei Paare halten den Ball gegen zwei Verteidiger. Nach fünf Pässen geht der Ball ins andere Feld, und alle sprinten hinterher.",
 "board": {"lines": LINES, "goals": [], "cones": huetchen(Z1, Z2), "players": sp(),
  "balls": [B("b1", *fu("n8"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Vier gegen zwei im linken Feld", "Im linken Feld halten Team Neon und Team Blau den Ball gegen Team Rot. Kurz und scharf, und alle zählen laut mit: eins, zwei, drei.",
     ps("b1", fu("n10"), delay=4.8), ps("b1", fu("n9"), delay=5.6), ps("b1", fu("n4"), delay=6.4)),
   S("Fünf Pässe, dann rüber", "Vier, fünf. Nach fünf Pässen geht der Ball rüber zu Team Pink im anderen Feld.",
     ps("b1", fu("n8"), delay=0.3), ps("b1", fu("n10"), delay=1.5), ps("b1", fu("n3"), delay=3.4)),
   S("Alle sprinten rüber", "Die zwei Verteidiger sprinten sofort hinterher. Team Blau sprintet mit und hilft. Team Neon wartet im linken Feld.",
     mv("r14", list(DR["r14"]), delay=0.3), mv("r16", list(DR["r16"]), delay=0.3), mv("n10", list(DR["n10"]), delay=2.6), mv("n9", list(DR["n9"]), delay=2.8)),
   S("Drüben wieder vier gegen zwei", "Drüben geht es genauso weiter. Wieder fünf Pässe, dann zurück ins linke Feld.",
     ps("b1", fu("n2"), delay=0.4), ps("b1", fu("n10", **DR), delay=1.8)),
   S("Ball erobert: Rollen tauschen", "Fängt ein Verteidiger den Ball ab, gibt das einen Punkt für die Verteidiger. Das Paar, das den Ball verloren hat, verteidigt jetzt.",
     mv("r14", list(FANG), delay=0.4), ps("b1", fu(*FANG), delay=0.9))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Stehen die Verteidiger zu weit auseinander, spielt der Ball durch die Lücke.", "Durch die Lücke spielen",
    "Presst ein Verteidiger allein, entsteht zwischen den beiden eine Lücke. Die Angreifer erkennen das und spielen scharf hindurch, so sind beide auf einmal überspielt. Die Verteidiger lernen daraus: eng zusammen bleiben, einer drückt, der andere stellt die Mitte zu.",
    sp(), [B("b1", *fu("n4"))] + ERSATZ,
    [S("Einer presst allein", "Ein Verteidiger presst allein auf den Ball, der andere bleibt weit weg. Dazwischen ist eine Lücke.",
       mv("r14", [15.5, 21.5], delay=0.4), mv("r16", [27, 39], delay=1.4)),
     S("Scharf durch die Lücke", "Das sieht der Angreifer am Ball und spielt scharf durch die Lücke. Beide Verteidiger sind auf einmal überspielt.",
       ps("b1", fu("n10"), delay=2.2)),
     S("Eng zusammen, Mitte zu", "Darum bleiben die zwei eng zusammen. Einer drückt auf den Ball, der andere stellt den Weg durch die Mitte zu.",
       mv("r16", [29, 33], delay=1.6), mv("r14", [22.5, 27.5], delay=2.4))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die Steigerung: Die beiden Rondo-Felder werden kürzer, etwa sieben Meter statt neun.", "Kleinere Rondo-Felder",
    "Weniger Platz heißt mehr Druck. Der erste Kontakt muss sitzen, und jeder Pass muss genau kommen. Der Sprintstreifen wird dafür länger, alle müssen weiter laufen. Die Verteidiger kommen öfter an den Ball.",
    sp(**V2), [B("b1", *fu("n4", **V2))] + ERSATZ,
    [S("Enger: jeder Kontakt zählt", "Weniger Platz, mehr Druck. Im engen Feld muss jeder Kontakt sitzen, und jeder Pass muss genau kommen. Eins, zwei, drei.",
       ps("b1", fu("n8", **V2), delay=5.2), ps("b1", fu("n10", **V2), delay=6.0), ps("b1", fu("n9", **V2), delay=6.8)),
     S("Vier, fünf, langer Sprint", "Vier, fünf, und rüber zu Team Pink. Jetzt ist der Weg viel weiter, und alle sprinten hinterher, so schnell sie können.",
       ps("b1", fu("n4", **V2), delay=0.3), ps("b1", fu("n8", **V2), delay=1.1), ps("b1", fu("n3"), delay=2.4),
       mv("r16", list(V2DR["r16"]), delay=3.0), mv("r14", list(V2DR["r14"]), delay=3.2), mv("n10", list(V2DR["n10"]), delay=3.4), mv("n9", list(V2DR["n9"]), delay=3.6)),
     S("Ball weg: Rollen tauschen", "Drüben ist es eng. Ein Verteidiger kommt mit Tempo und nimmt den Ball ab. Das gibt einen Punkt für die Verteidiger, und das Paar, das den Ball verloren hat, verteidigt.",
       abnehmen("r16", "b1", [78, 17], delay=1.4))],
    cones=huetchen(W1, W2, "w"), dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
