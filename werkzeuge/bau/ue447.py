import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 48-P3 (U18+, Woche 15 Phase 2). Feld 25 x 20 Yards nach PDF-Text und Skizze (= 23 x 18 m, gerundet 25 x 18 m); der Ton
# sagt 25 x 25 Yards, gebaut nach PDF. Langes Feld quer wie im PDF (Enden links und rechts), nicht gedreht.
# Feld x 13-79, y 4-51 (etwa 2,6 Einheiten je Meter in beiden Richtungen). Maßlinien unten und rechts.
# Zehn Spieler, ein Team (Neon), Nummern wie im Video ungefähr (2-11). Die Nummern sind keine Positionen: im Text nach Rolle
# („der Erste“, „der Zweite“, „der Mittelspieler“, „der Mann in der Ecke“).
# In jeder Ecke ein Paar: der Vordere steht im Feld, sein Partner wartet hinter der Endlinie (3D-Abstand). Vier Hütchen an den
# Ecken, zwei Dummys in der Mitte, daneben je ein Mittelspieler.
# Ablauf nach PDF-Skizze, Ton und Video (0:03-0:22): Pass auf den ersten Mittelspieler, zwei Läufer aus den Ecken einer Seite
# kreuzen, Ablage auf den Zweiten, Pass auf den zweiten Mittelspieler, Ablage auf den Ersten, diagonal in die Ecke gegenüber.
# Die Läufer laufen durch zur anderen Seite (der Erste zur Ecke schräg gegenüber, der Zweite ebenso). Ein Trainer, unten an der
# Seite statt rechts neben dem Feld (rechts liegt die Maßlinie); er spielt nicht mit.
# Fassungen: Key Coaching Point Progression (Pass vor den Mitspieler, Annahme im Lauf) als Coaching-Punkt, Progression
# (zusätzlicher Doppelpass am Ende) als Steigerung.
# Sichtkegel: Grundform keiner im Original (Text, Ton und Video geprüft). Steigerung: „awareness before and after combinations“
# -> der Mann in der Ecke schaut nach dem Doppelpass in die Mitte, bevor er den nächsten Durchgang startet.
# Kein Zweikampf (Passzirkel ohne Gegner). Keine Dublette: UE-338 (Doppelpässe und Dribbling), UE-396 (Großfeld),
# UE-100/UE-209 (mit Abschluss).
FX0, FX1, FY0, FY1 = 13, 79, 4, 51
T = P("T", "c", 52, 55.3, "T")
ERSATZ = [B("s1", 55.5, 55.8), B("s2", 58, 55.8)]
POS = {"n10": (74, 9), "n11": (83.5, 6.5), "n9": (73, 43), "n4": (82.5, 46.5),
       "n3": (17, 11), "n5": (8, 8), "n2": (18, 44), "n6": (9, 47),
       "n8": (60, 26.5), "n7": (40, 26.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p):
    x, y = POS[p] if isinstance(p, str) else p
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + [C(35.5, 27.5, shape="dummy"), C(56.5, 27.5, shape="dummy")]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "18 m", rx=91)
ZW = (64, 15)        # dort nimmt der Zweite die Ablage an
ER = (40, 42.5)      # dort nimmt der Erste die Ablage an
# Steigerung: der Erste hat die Ablage schon, der Zweite läuft durch
POS2 = dict(n10=ER, n9=(50, 10))

u = {"title": "Über Kreuz zum dritten Mann", "code": "UE-447", "kind": "Übungsform",
 "focuses": ["Passspiel", "Zusammenspiel", "Bewegung"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 10, "players_max": 12,
 "field_size": "25 x 18 m",
 "description": "Ein Passzirkel für zehn Spieler mit zwei Läufern, die sich kreuzen. Der Ball geht über zwei Mittelspieler an den Dummys und kommt jedes Mal über den dritten Mann. Am Ende landet er schräg in der Ecke gegenüber, und von dort geht es in die andere Richtung. Trainiert werden Passschärfe, Timing und Tempo im Lauf.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 18 Metern mit vier Hütchen an den Ecken. In der Mitte stehen zwei Dummys, etwa acht Meter auseinander.",
  "Verteilen: In jeder Ecke steht ein Paar, die Vorderen auf einer Seite haben einen Ball. Neben jedem Dummy steht ein Mittelspieler, die beiden spielen in beide Richtungen. Mit zwölf Spielern stehen in zwei Ecken drei. Der Trainer steht mit Bällen an der Seite.",
  "Ablauf: Der Erste spielt den Mittelspieler an. Er und der Vordere aus der anderen Ecke seiner Seite laufen über Kreuz. Der Mittelspieler legt auf den Zweiten ab, der spielt den zweiten Mittelspieler an, und der legt für den Ersten ab. Der spielt schräg in die Ecke gegenüber.",
  "Wechsel: Die beiden Läufer laufen durch und stellen sich auf der anderen Seite an. Der Mann in der Ecke startet den nächsten Durchgang in die andere Richtung. Nach drei bis vier Minuten tauscht der Trainer die beiden Mittelspieler aus."],
 "organisation_show": ORG,
 "coaching_points": ["Flach, fest und genau passen", "Mit vollem Tempo über Kreuz", "Direkt spielen, mal links, mal rechts", "Laut rufen, wer den Ball kriegt"],
 "materials": ["4 Hütchen", "2 Dummys", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Über Kreuz zum dritten Mann. Zehn Spieler, in jeder Ecke ein Paar und in der Mitte zwei Mittelspieler an den Dummys. Zwei Läufer kreuzen sich, und der Ball kommt immer über den dritten Mann.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": [B("b1", *fu("n10"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Pass in die Mitte, beide laufen über Kreuz", "Der Erste spielt flach auf den Mittelspieler am Dummy. Sofort sprintet er los, schräg Richtung andere Seite. Aus der anderen Ecke startet der Zweite. Ihre Wege kreuzen sich.",
     ps("b1", fu("n8"), delay=0.4), mv("n10", [61, 35], delay=3.4), mv("n9", list(ZW), delay=6.4)),
   S("Ablage, dann zum zweiten Mittelspieler", "Der Mittelspieler legt direkt ab, genau in den Lauf des Zweiten. Der spielt mit dem ersten Kontakt weiter auf den zweiten Mittelspieler.",
     ps("b1", fu(ZW), delay=0.6), ps("b1", fu("n7"), delay=3.6), mv("n10", list(ER), delay=4.2)),
   S("Ablage für den Ersten, schräg in die Ecke", "Jetzt kommt der Erste wieder ins Spiel. Der zweite Mittelspieler lässt den Ball für ihn prallen. Und der Erste spielt schräg durch bis in die Ecke gegenüber.",
     ps("b1", fu(ER), delay=2.2), ps("b1", fu("n3"), delay=5.4)),
   S("Durchlaufen, dann in die andere Richtung", "Beide Läufer laufen durch und stellen sich auf dieser Seite an. Der Ball ist in der Ecke angekommen. Jetzt startet der Mann in der Ecke den nächsten Durchgang, in die andere Richtung.",
     mv("n10", [27, 49], delay=0.4), mv("n9", [28, 7], delay=0.6))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Spiel den Ball vor den Mann, damit er im Lauf annehmen kann.", "Ball in den Lauf",
    "Die Läufer sollen nicht stehen bleiben müssen. Die Ablage kommt deshalb einen Schritt vor den Fuß, und der Läufer nimmt den Ball mit Tempo mit. Passt die Schärfe nicht, ist der Lauf kaputt. Erst wenn das sitzt, wird alles mit einem Kontakt gespielt.",
    sp(), [B("b1", *fu("n10"))] + ERSATZ,
    [S("Pass rein, beide sprinten los", "Der Erste spielt den Mittelspieler an und sprintet los. Auch der Zweite startet. Beide mit vollem Tempo.",
       ps("b1", fu("n8"), delay=0.4), mv("n10", [61, 35], delay=2.4), mv("n9", [67, 23], delay=3.4)),
     S("Ablage einen Schritt vor den Fuß", "Der Mittelspieler spielt die Ablage einen Schritt vor den Zweiten. Der muss nicht abbremsen. Im Lauf geht der Ball weiter auf den zweiten Mittelspieler.",
       ps("b1", fu((63.5, 13.5)), delay=0.6), mv("n9", [63.5, 13.5], delay=0.6), ps("b1", fu("n7"), after=True)),
     S("Prallen lassen in den Lauf, schräg durch", "Der Erste ist schon unterwegs. Der Ball prallt genau in seinen Weg, und er spielt ihn ohne Stopp schräg in die Ecke.",
       mv("n10", list(ER), delay=0.4), ps("b1", fu(ER), delay=2.0), ps("b1", fu("n3"), after=True))]),
  V("Steigerung", "Und jetzt die Steigerung: Am Ende kommt noch ein Doppelpass dazu, erst danach geht's in die andere Richtung.", "Doppelpass am Ende",
    "Der Ball kommt wie gewohnt schräg in die Ecke. Der Zweite läuft nach und bietet sich an. Mit ihm spielt der Mann in der Ecke einen Doppelpass. Dann Kopf hoch, kurz in die Mitte schauen, und sofort geht der nächste Durchgang los. Wer weiter ist, spielt alles direkt und läuft noch schneller.",
    sp(**POS2), [B("b1", *fu(ER))] + ERSATZ,
    [S("Schräg in die Ecke, der Zweite rückt nach", "Der Erste spielt schräg in die Ecke und läuft durch. Der Zweite rückt nach und bietet sich für den Doppelpass an.",
       ps("b1", fu("n3"), delay=0.4), mv("n10", [27, 49], delay=1.6), mv("n9", [33, 12], delay=3.0)),
     S("Doppelpass mit dem Zweiten", "Der Mann in der Ecke spielt den Zweiten an und geht ein paar Schritte. Direkt kommt der Ball zurück in seinen Weg.",
       ps("b1", fu((33, 12)), delay=0.4), mv("n3", [22, 13], delay=1.4), ps("b1", fu((22, 13)), delay=2.6)),
     S("Kopf hoch, der nächste Durchgang läuft", "Kopf hoch. Er schaut kurz in die Mitte und spielt den Mittelspieler an. Schon kreuzen die nächsten zwei, diesmal in die andere Richtung.",
       bl("n3", [38, 25], delay=0.3), ps("b1", fu("n7"), after=True), mv("n3", [33, 37], delay=4.6), mv("n2", [29, 22], delay=4.8))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
