import json, sys, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 89-P9 (U18+, Woche 9 Phase 2). 10 x 15 Yards = 9 x 14 m (PDF; der Ton nennt 6 x 8 Yards, gebaut nach PDF und Videobild).
# Verhältnis 1,5: Feld QUER gelegt (lange Seite waagrecht), Feld x 14-86, y 4-50. Gedreht gegenüber dem PDF: PDF unten -> links,
# PDF oben -> rechts, PDF linke Seitenlinie -> obere Linie, PDF rechte Seitenlinie -> untere Linie.
# PDF/Video blau (am Ball: 5 und 2 an den langen Linien, 6 in der Mitte) -> Team Neon mit denselben Nummern, der Mittelspieler ist
# der Sechser. PDF pink / Video rot (drei Jäger 6, 8, 9) -> Team Rot plus zehn: 16, 18, 19. NUMMERN GETAUSCHT: Der Rote im Rücken
# des Sechsers trägt hier die 18 (im Video die 6), der Rote, der später abfängt und in der Mitte bleibt, die 16 (roter Sechser).
# PDF gelb (zwei Neutrale 4 und 9 an den kurzen Seiten) -> zwei Springer, team "t", Label "F" (im Text „Springer links / rechts“).
# Ein Trainer, unten neben dem Feld (im PDF oben rechts). Hütchen an den Ecken ergänzt (im PDF nur Linien).
# Grundform nach PDF Seite 1 und Video: Springer -> Sechser -> Außenspieler -> Springer auf der anderen Seite; dann weiter bis
# acht Pässe (Punkt), dann Ballgewinn Rot und Rollentausch wie im Video (zwei Rote an die Linien, einer bleibt in der Mitte,
# die Außenspieler von Neon kommen rein, Springer bleiben). Die genaue Passfolge fünf bis acht ist angenommen.
# Im Video nimmt der Rote dem Sechser den Ball im Zweikampf ab; hier läuft er in den Pass (mv + ps, kein Zweikampf).
# Fassung 1 = PDF Key Coaching Point (Sechser steht auf der Seite weg vom Ball, zwei Passwege gehen auf). Fassung 2 = PDF
# Progression (Mittellinie; in der Ballhälfte hat der Sechser nur einen Kontakt; zu viele Kontakte: Ball an Rot auf Zuruf).
# Sichtkegel: Text „Scanning - Regularly check surroundings“, „Face Forwards“; im Video kein Kegel eingezeichnet, Richtung aus
# dem Sinn. Grundform: Der Sechser schaut zum Passgeber, der Kegel schwenkt zum Außenspieler, er dreht auf. Fassung 1: Der
# Außenspieler am Ball schaut erst zum Springer, dann zum freien Sechser und spielt ihn an (dazu zwei dünne Pfeile).
# Keine Dublette: UE-391 (Rondo über den Zehner, 3 gegen 3 mit sechs Außenspielern, 18 x 25 m), UE-294 und UE-398 haben andere
# Organisation und Abläufe.
FX0, FX1, FY0, FY1 = 14, 86, 4, 50
T = P("T", "c", 66, 55.5, "T")
ERSATZ = [B("s1", 62.5, 56), B("s2", 60, 56)]
POS = {"f1": (14, 27), "f2": (86, 27), "n5": (30, 4), "n2": (40, 50), "n6": (45, 29),
       "r18": (53.5, 25.5), "r16": (36, 20.5), "r19": (27, 38.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, {"n": "a", "r": "b", "f": "t"}[i[0]], x, y, "F" if i[0] == "f" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(x, y=None, **k):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = (k.get(x) or POS[x]) if y is None else (x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
def kurz(a, b, L=22):
    # Blickkegel nicht zu lang: Punkt in derselben Richtung, höchstens L Einheiten vom Spieler entfernt
    d = math.dist(a, b)
    return list(b) if d <= L else [round(a[0] + (b[0] - a[0]) * L / d, 1), round(a[1] + (b[1] - a[1]) * L / d, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0)
DIMS = dims(FX0, FX1, FY0, FY1, "14 m", "9 m")
# Grundform: Plätze im Ablauf
S6A, N5A = (42, 31), (45, 4)        # Sechser gelöst, Außenspieler oben freigelaufen
S6B, N2B, N5B = (56, 34), (64, 50), (28, 4)
# Fassung 1: Ball geht nach außen, der Sechser geht weg vom Ball
V1 = {"f2": (86, 14), "n5": (33, 4), "n6": (44.5, 27), "r18": (53, 22)}
S6W = (46, 34)
# Fassung 2: Mittellinie
V2 = {"n2": (44, 50), "n6": (43, 28), "r18": (51.5, 25), "r16": (34, 20), "r19": (34.5, 38.5)}
N5C, S6C = (42, 4), (43, 34)

u = {"title": "Sechser im Rondo unter Druck", "code": "UE-436", "kind": "Spielform",
 "focuses": ["Ballannahme", "Passspiel", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 8, "players_max": 8,
 "field_size": "9 x 14 m",
 "description": "Drei gegen drei plus zwei Springer auf engem Raum. Team Neon hält den Ball und spielt immer wieder über seinen Sechser in der Mitte, der unter Druck annimmt und weiterleitet. Acht Pässe am Stück mit dem Sechser geben einen Punkt. Erobert Team Rot den Ball, tauschen die Teams sofort die Rollen.",
 "organisation": ["Aufbauen: Ein Feld von 9 mal 14 Metern mit Hütchen an den Ecken abstecken.",
  "Verteilen: Drei gegen drei plus zwei Springer. Team Neon hat den Ball: ein Sechser in der Mitte und je ein Außenspieler an den beiden langen Linien. Die Springer stehen an den kurzen Seiten und spielen immer mit dem Team am Ball. Team Rot jagt mit drei Spielern im Feld. Der Trainer steht mit Bällen am Rand.",
  "Ablauf: Team Neon hält den Ball. Außenspieler und Springer bleiben auf ihren Linien, nur der Sechser bewegt sich frei im Feld. Die Roten dürfen überall hin. Der Ball soll immer wieder über den Sechser laufen.",
  "Wertung und Wechsel: Acht Pässe am Stück, bei denen der Sechser mindestens einmal am Ball war, geben einen Punkt. Erobert Team Rot den Ball, wird sofort getauscht: Zwei Rote gehen an die Linien, einer bleibt als Sechser in der Mitte, und Neon jagt im Feld. Die Springer bleiben."],
 "organisation_show": ORG,
 "coaching_points": ["Umschauen, bevor der Ball kommt", "Wenige Kontakte, der Ball läuft schnell", "Weg vom Ball stehen, im richtigen Moment kommen", "Offen annehmen und nach vorn spielen"],
 "materials": ["4 Hütchen", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Sechser im Rondo unter Druck. Drei gegen drei plus zwei Springer. Team Neon hält den Ball, und der soll immer wieder über den Sechser in der Mitte laufen. Acht Pässe am Stück mit dem Sechser geben einen Punkt. Holen sich die Roten den Ball, wird sofort getauscht.",
 "board": {"lines": LINES, "cones": CONES, "players": sp(), "balls": [B("b1", *fu("f1"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Anspiel auf den Sechser: eins", "Der Springer links hat den Ball. In der Mitte wartet der Sechser, ein Roter steht direkt in seinem Rücken. Der Sechser löst sich zwei Schritte, schaut zum Ball und bekommt ihn in den Fuß. Das ist Pass eins.",
     mv("n6", list(S6A), delay=6.6), bl("n6", kurz(S6A, fu("f1")), dauer=1.4, delay=8.4), ps("b1", fu(*S6A), after=True),
     mv("r18", [47.5, 27.5], delay=9.4), mv("r16", [33, 24], delay=9.8)),
   S("Aufdrehen, raus an die Linie: zwei", "Der Rote drückt von hinten. Aber der Sechser steht offen, und sein Blick geht raus zur Linie. Dort hat sich der Außenspieler freigelaufen. Der Sechser dreht auf und spielt ihn an. Zwei.",
     mv("n5", list(N5A), delay=2.0), bl("n6", kurz(S6A, fu(*N5A)), von=kurz(S6A, fu("f1")), dauer=1.3, delay=3.6),
     drehen("n6", fu(*N5A), delay=8.4), ps("b1", fu(*N5A), after=True),
     mv("r16", [40, 14], delay=10.4), mv("r19", [36, 32], delay=10.6)),
   S("Durch zum Springer: drei, vier", "Der Außenspieler spielt sofort nach vorn, zum Springer rechts. Drei. Vom einen Ende zum anderen, und der Sechser war dabei. Die Roten müssen hinterher. Der Springer legt raus an die andere Linie. Vier.",
     ps("b1", fu("f2"), delay=1.2), mv("r18", [70, 23], delay=4.6), mv("n6", list(S6B), delay=5.4), mv("n2", list(N2B), delay=6.0),
     mv("r16", [52, 17], delay=7.6), mv("r19", [54, 42], delay=7.8), ps("b1", fu(*N2B), delay=9.6)),
   S("Fünf bis acht: Punkt", "Weiter geht's. Rein zum Sechser, fünf. Der dreht auf und spielt lang zum Springer links, sechs. Raus an die Linie, sieben. Und wieder zurück, acht. Acht Pässe am Stück, und der Sechser war dabei. Das gibt einen Punkt für Team Neon.",
     mv("n5", list(N5B), delay=0.3), ps("b1", fu(*S6B), delay=1.0), drehen("n6", fu("f1"), delay=2.6), ps("b1", fu("f1"), after=True),
     mv("r16", [36, 21], delay=5.6), ps("b1", fu(*N5B), delay=6.2), mv("n6", list(POS["n6"]), delay=6.6), mv("r19", [38, 37], delay=6.8),
     mv("r18", [54, 26], delay=7.0), ps("b1", fu("f1"), delay=7.9)),
   S("Rot fängt ab: Rollen tauschen", "Der Springer sucht wieder den Sechser. Aber ein Roter läuft in den Pass und hat den Ball. Sofort wird getauscht. Er legt ab zum Springer, seine zwei Mitspieler laufen raus an die Linien, und er selbst bleibt als Sechser in der Mitte. Die beiden Außenspieler von Neon kommen rein und jagen mit. Die Springer bleiben. Ab jetzt zählt Team Rot seine Pässe.",
     mv("r16", [31, 28], delay=2.4), ps("b1", fu(31, 28), delay=2.6), ps("b1", fu("f1"), delay=7.0),
     mv("r18", [56, 4], delay=8.4), mv("r19", [46, 50], delay=8.8), mv("r16", [37, 27], delay=11.6),
     mv("n5", [26, 16], delay=14.2), mv("n2", [56, 38], delay=14.5))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Der Sechser steht auf der Seite weg vom Ball.", "Sechser weg vom Ball",
    "Ist der Ball außen, läuft der Sechser nicht hin, sondern geht auf die andere Seite. So steht er frei oder zieht einen Roten mit, und für den Mitspieler am Ball gehen zwei Passwege auf: rein zum Sechser und nach vorn zum Springer. Erst wenn der Mitspieler unter Druck kommt, läuft der Sechser entgegen und holt sich den Ball.",
    sp(**V1), [B("b1", *fu("f1"))] + ERSATZ,
    [S("Ball außen: Der Sechser geht weg", "Der Springer spielt raus an die Linie. Zwei Rote schieben sofort zum Ball. Und der Sechser? Der läuft nicht hinterher. Er geht auf die andere Seite, weg vom Ball und weg vom Druck.",
       ps("b1", fu("n5", **V1), delay=0.6), mv("r16", [41.5, 13], delay=2.6), mv("r18", [51, 20], delay=2.9), mv("r19", [32, 26], delay=3.4),
       mv("n6", list(S6W), delay=7.4)),
     S("Kopf hoch: Zwei Wege sind offen", "Der Außenspieler nimmt den Kopf hoch. Zwei Wege sind offen. Nach vorn zum Springer, oder rein zum freien Sechser. Beides können die Roten nicht zustellen. Er spielt rein zum Sechser.",
       bl("n5", kurz(V1["n5"], fu(*S6W)), von=kurz(V1["n5"], fu("f2", **V1)), dauer=4.0, delay=0.4),
       opt("n5", fu("f2", **V1), delay=3.6), opt("n5", fu(*S6W), delay=5.4), ps("b1", fu(*S6W), delay=9.8)),
     S("Offen annehmen, nach vorn spielen", "Der Sechser hat Zeit, weil er weg vom Ball stand. Er nimmt offen an, der erste Kontakt geht nach vorn. Und dann spielt er durch zum Springer rechts.",
       dr("n6", "b1", [50, 33], delay=3.6), mv("r18", [53, 25], delay=4.2), ps("b1", fu("f2", **V1), delay=6.8))]),
  V("Steigerung", "Und jetzt die Steigerung: Eine Linie teilt das Feld. Steht der Sechser in der Hälfte mit dem Ball, hat er nur einen Kontakt.", "Ballhälfte: nur ein Kontakt",
    "Eine gestrichelte Linie teilt das Feld in zwei Hälften. Steht der Sechser in derselben Hälfte wie der Ball, darf er nur direkt spielen, am besten auf einen Mitspieler, der nach vorn schaut. In der anderen Hälfte hat er freie Kontakte. Braucht er in der Ballhälfte mehr als einen Kontakt, ruft der Trainer, und der Ball geht an Team Rot.",
    sp(**V2), [B("b1", *fu("f1"))] + ERSATZ,
    [S("Sechser in der Ballhälfte", "Eine Linie teilt jetzt das Feld in zwei Hälften. Der Ball ist beim Springer links, und der Sechser steht in derselben Hälfte. Für ihn heißt das: nur ein Kontakt. Der Außenspieler bietet sich schon an.",
       mv("r18", [48, 27.5], delay=6.0), mv("n5", list(N5C), delay=9.8)),
     S("Ein Kontakt: prallen lassen", "Der Pass kommt, der Rote ist sofort da. Der Sechser lässt direkt prallen, raus zum Außenspieler. Der sieht das ganze Feld vor sich und spielt weiter, rüber in die andere Hälfte zum Springer.",
       ps("b1", fu("n6", **V2), delay=1.8), ps("b1", fu(*N5C), after=True), ps("b1", fu("f2"), delay=8.8)),
     S("Andere Hälfte: freie Kontakte", "Jetzt ist der Ball drüben, und die Roten laufen hinterher. Der Sechser bleibt weg, in der anderen Hälfte. Dort hat er freie Kontakte. Der Springer spielt ihn lang an. Er nimmt mit, hat Zeit und spielt raus an die Linie.",
       mv("r18", [66, 22], delay=1.2), mv("r16", [54, 13], delay=1.5), mv("r19", [57, 41], delay=1.8), mv("n6", list(S6C), delay=4.0),
       ps("b1", fu(*S6C), delay=8.4), dr("n6", "b1", [46, 38], delay=10.6), ps("b1", fu("n2", **V2), delay=12.0))],
    lines=LINES + [line(50, FY0, 50, FY1)])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
