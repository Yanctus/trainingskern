import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 60-P2 (U18+, Woche 10 Phase 5). 20 x 20 Yards = 18 x 18 m: zwei Endzonen von 4 Yards (etwa 3,5 m) über die ganze Breite
# und zwei Außenzonen an den Seitenlinien auf halber Höhe. Der PDF-Text nennt für die Außenzonen 4 x 2 Yards, Skizze und
# Video zeigen sie etwa 4 m breit und 3,5 m tief: nach Skizze und Video gebaut.
# Feld x 26-74, y 4-52 (quadratisch). Die vier Zonen farbig, die Endzonen zusätzlich mit gestrichelter Grenze.
# Um 180 Grad gedreht (nicht gespiegelt): Im PDF greift das Team am Ball zuerst nach unten an, hier nach oben. Der Trainer
# steht darum links statt rechts. Ein Trainer.
# Teams: 3 gegen 3 plus zwei Springer (F, neutral). PDF navy / Video blau -> Team Neon mit 6, 8, 10 (wie im PDF; im Video
# 4, 8, 10). PDF pink / Video rot -> Team Rot, neu nummeriert plus zehn (16, 18, 20), weil die Nummern doppelt sind.
# Positionen für den 3D-Abstand in Spalten gesetzt, die Abläufe bleiben wie im Original.
# WERTUNG: Das Original widerspricht sich. PDF-Text: Annahme in einer Außenzone ein Tor, Endzone drei Tore. PDF Key Coaching
# Point 1 und Video-Einblendung: Außenzone und Endzone zusammen zwei Tore. Ton: Endzone ein Tor, über eine Außenzone zwei,
# über beide Außenzonen drei. Hier eine Regel, die zu Ton, Video und PDF-Skizze passt: Jede Zone, in der ein Mitspieler
# den Ball annimmt, gibt einen Punkt (Außenzone, zweite Außenzone, Endzone), ein Angriff bringt bis zu drei Punkte.
# Ablauf nach PDF, Ton und Video (0:18-0:36 Grundablauf, 0:42-0:57 Ballgewinn und Umschalten): Doppelpass mit dem Springer
# in die Außenzone, weiter in die Endzone, danach Angriff in die andere Richtung; erobern die Verteidiger den Ball,
# greifen sie an.
# Fassungen: PDF Key Coaching Point 1 (Breite und Tiefe; hier nach dem Ton über beide Außenzonen bis in die Endzone) und
# Key Coaching Point 2 (Gefahr erkennen: einer presst, zwei sichern; dazu der Coaching-Punkt „lieber einen Punkt hergeben
# als drei“). Der abgefangene Pass am Ende der zweiten Fassung ist ergänzt („regain control“), mv() + ps().
# Sichtkegel: im Original keiner eingezeichnet, kein „scan“ oder „head up“ in Text und Ton. Aus dem Sinn („Decision-making
# when in possession, where to penetrate“) schaut in der ersten Fassung der Sechser vor seinem Seitenwechsel in die freie
# Außenzone (Passgeber, der danach selbst passt).
# Zweikampf: abnehmen() im letzten Schritt der Grundform (der rote Zehner erobert den Ball gegen den Achter).
# Keine Dublette: UE-027 (5 gegen 5 mit Endzonen und Minitoren), UE-184, UE-205, UE-361 (andere Felder und Abläufe).
FX0, FX1, FY0, FY1 = 26, 74, 4, 52
EO, EU = 13.6, 42.4            # Grenzen der Endzonen oben und unten
AX, AY0, AY1 = 10.5, 23.5, 32.5  # Außenzonen: Breite, oben, unten
T = P("T", "c", 17, 40, "T")   # links an der Seitenlinie
ERSATZ = [B("s1", 20.5, 40.5), B("s2", 13.5, 40.5)]
def zone(x, y, w, h): return {"type": "zone", "x": x, "y": y, "w": w, "h": h}
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0),
         zone(FX0, FY0, FX1 - FX0, round(EO - FY0, 1)), zone(FX0, EU, FX1 - FX0, round(FY1 - EU, 1)),
         zone(FX0, AY0, AX, AY1 - AY0), zone(FX1 - AX, AY0, AX, AY1 - AY0),
         line(FX0, EO, FX1, EO), line(FX0, EU, FX1, EU)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0)
DIMS = dims(FX0, FX1, FY0, FY1, "18 m", "18 m")
def sp(d):
    return [P(i, {"n": "a", "r": "b", "f": "t"}[i[0]], x, y, "F" if i[0] == "f" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]  # Ball am Fuß bzw. Pass zum Spieler
# Grundform: Team Neon hat den Ball und greift nach oben an
POS = {"n6": (48, 40.5), "n8": (70.5, 37), "n10": (45, 17), "f1": (70.5, 19.5), "f2": (28, 35),
       "r18": (36.5, 30), "r16": (53.5, 25), "r20": (62, 28)}
# Fassung 1: Der Achter hat den Ball schon in der rechten Außenzone angenommen
POS1 = {"n6": (48, 40.5), "n8": (69.5, 29), "n10": (44, 17), "f1": (61, 14), "f2": (27, 17),
        "r18": (35.5, 30), "r16": (52.5, 24.5), "r20": (61, 29.5)}
# Fassung 2: Team Rot hat den Ball beim Springer unten links und greift nach oben an, Team Neon verteidigt
POS2 = {"f2": (29, 39.5), "r18": (31, 24), "n6": (39.5, 32), "n10": (48, 25), "r16": (48, 40.5), "n8": (56.5, 27),
        "f1": (65, 16), "r20": (65, 32)}

u = {"title": "Zu dritt die Zonen zumachen", "code": "UE-438", "kind": "Spielform",
 "focuses": ["Verteidigen", "Passspiel", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 8, "players_max": 12,
 "field_size": "18 x 18 m",
 "description": "Drei gegen drei plus zwei Springer in einem kleinen Feld mit vier Zonen, an beiden Enden eine Endzone und an beiden Seiten eine Außenzone. Das Team am Ball will mit Hilfe der Springer in den Zonen angespielt werden, jede Zone gibt einen Punkt. Die drei Verteidiger verschieben als Block und entscheiden, welche Zone sie zumachen. Nach einem Ballgewinn greifen sie selbst an.",
 "organisation": ["Aufbauen: Ein Feld von 18 mal 18 Metern mit vier Hütchen an den Ecken. An beiden Enden eine Endzone über die ganze Breite markieren, etwa 3,5 Meter tief. An beiden Seitenlinien liegt auf halber Höhe eine Außenzone, etwa 4 Meter breit und 3,5 Meter tief.",
  "Verteilen: Drei gegen drei in der Mitte, dazu zwei Springer, die immer mit dem Team am Ball spielen. Der Trainer steht mit Bällen an der Seite. Mit zehn Spielern geht es vier gegen vier, mit zwölf fünf gegen fünf.",
  "Ablauf: Das Team am Ball greift eine Endzone an und kombiniert mit den Springern. Ein Punkt zählt nur, wenn ein Mitspieler den Ball in einer Zone annimmt. Nach der Endzone greift das Team sofort die andere Endzone an. Erobern die Verteidiger den Ball, greifen sie an.",
  "Wertung: Jede Zone gibt einen Punkt, also Außenzone, zweite Außenzone und Endzone. Ein Angriff bringt so bis zu drei Punkte. Der Trainer zählt mit, nach einigen Minuten steht der Sieger fest."],
 "organisation_show": ORG,
 "coaching_points": ["Zu dritt schieben, keiner bleibt stehen", "Einer presst, zwei sichern die Zonen", "Lieber außen einen Punkt hergeben als die Endzone", "Laut ansagen, wer rausgeht"],
 "materials": ["4 Hütchen", "Markierungen für vier Zonen", "Viele Bälle", "Leibchen in drei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zu dritt die Zonen zumachen. Drei gegen drei plus zwei Springer. An beiden Enden liegt eine Endzone, an beiden Seiten eine Außenzone. Wer in einer Zone angespielt wird, holt einen Punkt. Die drei Verteidiger müssen als Block verschieben und die Zonen schützen.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(POS), "balls": [B("b1", *fu(*POS["n6"]))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Neon hat den Ball, Rot schiebt rüber", "Team Neon hat den Ball und will nach oben in die Endzone. Der Sechser spielt raus auf den Achter. Rot schiebt zu dritt rüber. Einer geht drauf, die anderen beiden sichern dahinter ab.",
     ps("b1", fu(*POS["n8"]), delay=4.0), mv("r20", [65.5, 33], delay=6.2), mv("r16", [57.5, 27], delay=8.6), mv("r18", [43, 29.5], delay=8.8)),
   S("Doppelpass in die Außenzone: Punkt", "Der Achter spielt hoch auf den Springer und läuft sofort in die Außenzone. Da kommt der Ball zurück. In der Außenzone angenommen, das gibt einen Punkt für Team Neon.",
     ps("b1", fu(*POS["f1"]), delay=0.4), mv("n8", [69, 28.5], delay=1.6), ps("b1", fu(69, 28.5), delay=4.6), mv("r20", [64.5, 30], delay=5.4)),
   S("Weiter in die Endzone: zweiter Punkt", "Und jetzt tief. Der Zehner startet in die Endzone, und der Achter spielt ihn sofort an. Rot kommt zu spät. Annahme in der Endzone, das gibt den zweiten Punkt für Team Neon.",
     mv("n10", [50, 9.5], delay=1.0), ps("b1", fu(50, 9.5), delay=3.4), mv("r16", [56, 21.5], delay=4.4)),
   S("Nach der Endzone: Richtung wechseln", "Wer in der Endzone war, greift danach die andere Endzone an. Der Zehner spielt raus auf den Springer. Rot muss sich umdrehen und jetzt die Zonen unten schützen.",
     ps("b1", fu(*POS["f1"]), delay=3.8), mv("n10", [47, 16.5], delay=4.8), mv("r16", [54, 32], delay=6.4), mv("r18", [41, 35], delay=6.6),
     mv("r20", [66, 33.5], delay=6.8)),
   S("Rot erobert den Ball und greift an", "Der Springer spielt auf den Achter. Aber der rote Zehner ist schon da und nimmt ihm den Ball ab. Jetzt hat Rot den Ball und greift an, die Springer spielen mit. Neon führt zwei zu null und muss jetzt selbst die Zonen verteidigen.",
     ps("b1", fu(69, 28.5), delay=0.4), abnehmen("r20", "b1", delay=3.2), ps("b1", fu(54, 32), delay=6.4))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Erst breit, dann tief. Über beide Außenzonen gibt's drei Punkte in einem Angriff.", "Beide Außenzonen, dann tief",
    "Wer nur durch die Mitte will, läuft in den roten Block. Erst die eine Außenzone, dann schnell rüber in die andere. Rot muss zweimal quer übers Feld schieben, und dabei geht der Weg in die Endzone auf. Außenzone, zweite Außenzone, Endzone, das sind drei Punkte.",
    sp(POS1), [B("b1", *fu(*POS1["n8"]))] + ERSATZ,
    [S("Erster Punkt ist da, Rot schiebt rüber", "Der Achter hat in der Außenzone angenommen, der erste Punkt ist da. Rot schiebt mit allen dreien auf diese Seite. Also raus aus dem Druck und zurück auf den Sechser.",
       mv("r20", [66, 26], delay=4.2), mv("r16", [57.5, 25.5], delay=4.5), mv("r18", [43, 28.5], delay=4.8), ps("b1", fu(*POS1["n6"]), delay=8.4)),
     S("Kopf hoch, rüber in die freie Außenzone", "Der Sechser nimmt den Kopf hoch. Drüben ist die andere Außenzone frei, und der Zehner läuft schon rein. Flach rüber, angenommen. Das gibt den zweiten Punkt für Team Neon.",
       bl("n6", fu(31, 27.5), weite=45, dauer=2.4, delay=0.4), mv("n10", [31, 27.5], delay=3.0), ps("b1", fu(31, 27.5), delay=6.0),
       mv("r18", [37.5, 25], delay=7.2), mv("r16", [48, 23], delay=7.4), mv("r20", [58, 27], delay=7.6)),
     S("Doppelpass in die Endzone: dritter Punkt", "Und jetzt tief. Der Zehner spielt den Springer an und geht sofort durch. Der Ball kommt in die Endzone zurück. Das gibt den dritten Punkt für Team Neon, und alles in einem Angriff.",
       ps("b1", fu(*POS1["f2"]), delay=1.0), mv("n10", [35.5, 9.5], delay=2.2), ps("b1", fu(35.5, 9.5), delay=4.8), mv("r18", [36, 18], delay=5.4))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Gefahr früh erkennen. Einer presst sofort, die anderen zwei sichern ab.", "Einer presst, zwei sichern",
    "Gefährlich wird es, wenn der Ball nah an einer Zone ist und der Mann am Ball Zeit hat. Dann geht der Nächste sofort drauf. Die anderen beiden rücken schräg dahinter ein und stellen die Wege in die Außenzone und in die Endzone zu. Geht nicht alles, dann lieber eine Außenzone hergeben als die Endzone. So bleibt das Spiel vor uns, und irgendwann kommt der Fehlpass.",
    sp(POS2), [B("b1", *fu(*POS2["f2"]))] + ERSATZ,
    [S("Gefahr erkannt, einer geht sofort drauf", "Jetzt hat Rot den Ball und greift nach oben an. Der Springer steht direkt vor der Außenzone, das ist gefährlich. Der Sechser geht sofort drauf und stellt den Weg in die Außenzone zu. Der Zehner und der Achter rücken schräg dahinter ein.",
       mv("n6", [33, 35], delay=6.8), mv("n10", [41.5, 28.5], delay=11.4), mv("n8", [51, 26], delay=11.6)),
     S("Kein Weg nach vorn, Rot spielt zurück", "Nach vorn ist alles zu. Der Springer muss zurück auf den roten Sechser. Neon schiebt mit. Jetzt geht der Zehner drauf, und der Sechser lässt sich wieder fallen.",
       ps("b1", fu(*POS2["r16"]), delay=1.6), mv("n10", [47, 34], delay=6.0), mv("n6", [38, 30.5], delay=8.0), mv("n8", [55, 27], delay=8.2)),
     S("Steil gespielt, abgefangen", "Rot versucht es steil durch die Mitte auf den anderen Springer. Der Achter hat das kommen sehen und geht dazwischen. Ball gewonnen, und jetzt greift Neon an.",
       ps("b1", [57.7, 28], delay=1.8), mv("n8", [57.1, 27.4], delay=2.2))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
