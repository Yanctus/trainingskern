import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 84-P12 (U18+, Woche 27 Phase 2). Feld 20 x 15 Yards (= 18 x 14 m). Langes Feld quer wie im PDF, nicht gedreht.
# Feld x 15-79, y 4-51. Maßlinien unten und rechts. Sechs Spieler, ein Team (Neon), Nummern wie im PDF (4, 7, 8, 9, 10, 11).
# Die Nummern sind keine Positionen: im Text nach Rolle und Ort („der Starter“, „sein Partner vorn“, „der Mittelspieler“).
# Sechs Hütchen, auf jedem startet ein Spieler (Hütchen leicht neben die Figur gelegt, weg von den Passwegen), dazu vier Eckhütchen.
# Ablauf nach PDF-Text und Skizze: 10 steil auf 9, zurück, Doppelpass mit dem Mittelspieler 4, durch auf 7, 7 legt in die
# Mitte ab, 10 läuft nach und spielt diagonal auf 11, der wiederholt von der anderen Seite. Der Ton erzählt dieselbe Folge.
# Der Mittelspieler 8 steht etwas weiter rechts als im PDF, damit der Diagonalpass nicht durch ihn geht.
# Rotation nach dem Ton: der Starter folgt seinem letzten Pass, sein Partner vorn geht in die Mitte, der Mittelspieler
# wird neuer Starter. Ein Trainer mit Bällen unten an der Seite (im PDF oben), er spielt nicht mit.
# Fassungen: Key Coaching Point Progression (passiver Druck nach dem Pass) als Coaching-Punkt, Progression (zweiter Ball,
# beide Seiten gleichzeitig) als Steigerung.
# Sichtkegel: Grundform keiner im Original (Text, Ton und Übersicht geprüft). Steigerung: „force players to get their head up
# to avoid collisions“ -> beide Starter schauen vor dem Pass durch die Mitte.
# Kein Zweikampf (nur passiver Druck durch einen Mitspieler). Keine Dublette: UE-090, UE-376, UE-461 sind andere Zirkel.
FX0, FX1, FY0, FY1 = 15, 79, 4, 51
T = P("T", "c", 46, 55.3, "T")
ERSATZ = [B("s1", 49.5, 55.8), B("s2", 52, 55.8)]
POS = {"n10": (21, 40), "n9": (21, 12), "n4": (35, 25), "n8": (57.5, 25), "n7": (66, 12), "n11": (66, 40)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p):
    x, y = POS[p] if isinstance(p, str) else p
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + [C(21, 43.2), C(21, 9.4), C(37.6, 25.6), C(55.1, 23.4), C(66, 9.4), C(66, 43.2)]
DIMS = dims(FX0, FX1, FY0, FY1, "18 m", "14 m", rx=89)
LAUF = (23, 20)      # dort bekommt der Starter den Doppelpass zurück
SET = (46, 20)       # dort legt der Vordere auf der anderen Seite ab
LAUF2 = (64, 20)     # Steigerung: Lauf des zweiten Starters

u = {"title": "Zwei Doppelpässe, dann durch", "code": "UE-463", "kind": "Übungsform",
 "focuses": ["Passspiel", "Zusammenspiel", "Bewegung"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 6, "players_max": 6,
 "field_size": "18 x 14 m",
 "description": "Ein Passzirkel für sechs Spieler auf engem Raum. Der Starter spielt zwei Doppelpässe, erst mit seinem Partner vorn, dann mit dem Mittelspieler, und spielt dann auf die andere Seite durch. Von dort kommt die Ablage in die Mitte, und der Ball geht diagonal zum Starter gegenüber. Trainiert werden Passschärfe, Timing und das Nachrücken nach dem Pass.",
 "organisation": ["Aufbauen: Ein Feld von 18 mal 14 Metern mit vier Eckhütchen. Dazu sechs Hütchen als Startpunkte: je zwei an den kurzen Seiten, zwei in der Mitte.",
  "Verteilen: Auf jedem Hütchen steht ein Spieler. Die beiden Starter stehen unten an den Seiten, ihre Partner oben, die zwei Mittelspieler dazwischen. Der Starter unten links hat den Ball. Der Trainer steht mit Bällen an der Seite.",
  "Ablauf: Der Starter spielt steil auf seinen Partner und bekommt den Ball zurück. Dann Doppelpass mit dem Mittelspieler und durch auf den Vorderen der anderen Seite. Der legt in die Mitte ab, der Starter läuft nach und spielt diagonal auf den Starter gegenüber. Der beginnt von seiner Seite.",
  "Wechsel: Der Starter läuft seinem letzten Pass hinterher und stellt sich auf der anderen Seite an. Sein Partner vorn geht in die Mitte, der Mittelspieler wird neuer Starter. Geht ein Pass daneben, bringt der Trainer sofort einen neuen Ball."],
 "organisation_show": ORG,
 "coaching_points": ["Flach und fest, genau in den Fuß", "Nach dem Pass sofort losgehen", "Ball vor den Mann, nicht in den Rücken", "Mit beiden Füßen spielen"],
 "materials": ["10 Hütchen", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zwei Doppelpässe, dann durch. Sechs Spieler auf sechs Hütchen. Der Starter spielt zwei schnelle Doppelpässe und dann quer durchs Feld. Am Ende geht der Ball diagonal auf die andere Seite, und von dort geht's wieder los.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n10"))] + ERSATZ,
  "steps": [
   S("Steil auf den Partner, zurück", "Der Starter unten links spielt steil auf seinen Partner vorn. Der legt direkt zurück.",
     ps("b1", fu("n9"), delay=0.4), ps("b1", fu("n10"), delay=2.6)),
   S("Doppelpass mit dem Mittelspieler", "Jetzt flach rein zum Mittelspieler. Sofort geht der Starter los, nach vorn. Der Ball kommt direkt in seinen Lauf zurück.",
     ps("b1", fu("n4"), delay=0.4), mv("n10", list(LAUF), delay=2.4), ps("b1", fu(LAUF), delay=4.2)),
   S("Durch auf die andere Seite", "Mit dem ersten Kontakt spielt er durch, quer übers Feld zum Vorderen auf der anderen Seite.",
     ps("b1", fu("n7"), delay=1.6)),
   S("Ablage in die Mitte, er läuft nach", "Der Starter läuft nach in die Mitte. Genau dorthin legt der Vordere ab.",
     mv("n10", list(SET), delay=0.2), ps("b1", fu(SET), delay=1.8)),
   S("Diagonal durch, dann rotieren", "Und jetzt diagonal auf den Starter unten rechts. Er läuft seinem Pass hinterher und stellt sich dort an. Sein Partner geht in die Mitte, der Mittelspieler wird neuer Starter. Dann geht's von der anderen Seite los.",
     ps("b1", fu("n11"), delay=0.4), mv("n10", [58, 45], delay=1.8), mv("n10", [74, 47], after=True),
     mv("n4", list(POS["n10"]), delay=5.0), mv("n9", list(POS["n4"]), after=True))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Nach dem Pass geht der Passgeber hinterher und setzt halben Druck.", "Halber Druck nach dem Pass",
    "Wer passt, läuft sofort hinterher und setzt den Mann am Ball unter halben Druck. Er greift nicht an, er ist nur da. Der Mann am Ball nimmt den Ball eng weg vom Druck und spielt sauber weiter. So wird jede Annahme ein bisschen wie im Spiel.",
    sp(n10=SET), [B("b1", *fu(SET))] + ERSATZ,
    [S("Diagonal durch, sofort hinterher", "Der Starter spielt diagonal durch und sprintet seinem Pass hinterher. Er kommt nah ran, aber er greift nicht an.",
       ps("b1", fu("n11"), delay=0.4), mv("n10", [60, 36], delay=1.4)),
     S("Eng mitnehmen, weg vom Druck", "Der Mann am Ball nimmt ihn eng mit, weg vom Druck. Kopf hoch, und schon geht der Ball steil auf seinen Partner vorn.",
       dr("n11", "b1", [70, 37], delay=0.4), bl("n11", [66, 18], delay=1.6), ps("b1", fu("n7"), after=True))]),
  V("Steigerung", "Und jetzt die Steigerung: Ein zweiter Ball kommt dazu, beide Seiten spielen gleichzeitig.", "Zwei Bälle gleichzeitig",
    "Beide Starter legen gleichzeitig los, jeder auf seiner Seite mit derselben Folge. Die Bälle kreuzen sich in der Mitte. Wer durchspielt, muss vorher den Kopf heben und den Moment abpassen. Alle bleiben in Bewegung, auch nach ihrem Pass.",
    sp(), [B("b1", *fu("n10")), B("b2", *fu("n11"))] + ERSATZ,
    [S("Beide spielen steil und zurück", "Jetzt starten beide Starter gleichzeitig. Steil auf den Partner, und der Ball kommt zurück.",
       ps("b1", fu("n9"), delay=0.4), ps("b2", fu("n7"), delay=0.4), ps("b1", fu("n10"), delay=2.4), ps("b2", fu("n11"), delay=2.4)),
     S("Zwei Doppelpässe mit der Mitte", "Beide spielen ihren Mittelspieler an und gehen nach vorn. Die Bälle kommen in den Lauf zurück.",
       ps("b1", fu("n4"), delay=0.4), ps("b2", fu("n8"), delay=0.4), mv("n10", list(LAUF), delay=1.8), mv("n11", list(LAUF2), delay=1.8),
       ps("b1", fu(LAUF), delay=3.6), ps("b2", fu(LAUF2), delay=3.6)),
     S("Kopf hoch, dann durchspielen", "Kopf hoch! Erst schauen, wo der andere Ball gerade ist. Dann spielen beide quer durch auf die andere Seite.",
       bl("n10", [44, 16], delay=0.3), bl("n11", [43, 16], delay=0.3), ps("b1", fu("n7"), delay=3.0), ps("b2", fu("n9"), delay=3.2))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
