import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Neues Aufwärmen (Auftrag START_AUFWAERMEN.md, kein Original). 15 x 15 m (Feld x 26-74, y 6-54, 1 m = 3,2 Einheiten).
# Vier von Team Neon passen im Quadrat, zwei Rote laufen im Bogen an und lenken den Ball nach außen (kein Zweikampf).
# Annahme: „zwei Neue wechseln rein“ = zwei von Neon werden Verteidiger, die Roten passen mit (so wartet niemand);
# ab sieben Spielern ein zweites Feld. Bogenläufe mit Zwischenpunkt (zwei Teilstücke, after).
# Kein Sichtkegel (kein Scannen im Text). Fassung 1: abgefangener Pass (mv + ps, kein Zweikampf-Baustein).
T = P("T", "c", 16, 10, "T")
ERSATZ = [B("s1", 12, 10.6), B("s2", 12, 13.2)]
POS = {"n1": (34, 12), "n2": (66, 12), "n3": (66, 48), "n4": (34, 48), "r11": (45, 30), "r12": (56, 30)}
def sp(ohne=(), **k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items() if i not in ohne] + [T]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(26, 6, 48, 48)]
DIMS = dims(26, 74, 6, 54, "15 m", "15 m")
BALL = [B("b1", *fu(*POS["n1"]))] + ERSATZ

u = {"title": "Lenken statt grätschen", "code": "UE-519", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Verteidigen"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 6, "players_max": 12,
 "field_size": "15 x 15 m",
 "description": "Vier Spieler von Team Neon passen sich im Quadrat den Ball zu und bewegen sich dabei. Zwei Rote laufen locker an, immer im Bogen, und lenken den Ball so nach außen. Gegrätscht wird nicht, es geht nur ums richtige Anlaufen. Nach sechs Pässen wechseln zwei Neue in die Mitte.",
 "organisation": ["Aufbauen: Ein Quadrat von 15 mal 15 Metern, die Ecken mit Hütchen markiert.",
  "Verteilen: Vier von Team Neon außen mit einem Ball, zwei Rote in der Mitte. Ab sieben Spielern ein zweites Feld daneben. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Neon passt und bewegt sich. Die Roten laufen im Aufwärmtempo an, immer im Bogen, und machen den Weg nach innen zu. Der Ball soll außen laufen. Kein Zweikampf.",
  "Wertung/Wechsel: Nach sechs Pässen werden zwei von Neon die Verteidiger, die Roten passen mit. Jüngere: größeres Quadrat, erst gehen. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Im Bogen anlaufen, nicht gerade drauf", "Den Weg nach innen zumachen", "Kurz vorm Ball abbremsen, kleine Schritte", "Nicht grätschen, auf den Beinen bleiben"],
 "materials": ["4 Hütchen", "1 Ball pro Feld", "Leibchen in zwei Farben", "Ersatzbälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Lenken statt grätschen. Ein Aufwärmen für das Verteidigen ohne Zweikampf. Zwei Rote laufen im Bogen an und schicken den Ball nach außen.",
 "board": {"lines": LINES, "cones": ecken(26, 6, 48, 48), "goals": [], "players": sp(), "balls": BALL,
  "steps": [
   S("Vier passen und bewegen sich", "Vier von Team Neon passen sich im Quadrat den Ball zu und bleiben in Bewegung. Zwei Rote warten in der Mitte.",
     ps("b1", fu(*POS["n2"]), delay=0.6), mv("n3", [68, 44], delay=1.0), mv("n4", [32, 44], delay=1.0)),
   S("Anlaufen im Bogen", "Jetzt läuft der erste Rote locker an. Nicht gerade drauf, sondern im Bogen. So macht er den Weg nach innen zu, und der Ball muss außen lang.",
     mv("r11", [52, 17], delay=1.6), mv("r11", [61, 13.5], after=True)),
   S("Außen lang, der Zweite läuft an", "Der Ball geht außen lang. Sofort läuft der zweite Rote an, auch im Bogen. Der Passgeber bietet sich schon neu an.",
     ps("b1", fu(68, 44), delay=0.3), mv("r12", [57, 40], delay=1.6), mv("r12", [62.5, 45], after=True), mv("n2", [70, 28], delay=4.2)),
   S("Sechs Pässe: zwei Neue rein", "Wieder außen weiter. Nach sechs Pässen wechseln zwei Neue in die Mitte, und die Roten passen mit.",
     ps("b1", fu(70, 28), delay=0.3), mv("r11", [50, 8], delay=2.6), mv("r12", [50, 52], delay=2.6),
     mv("n1", [44, 24], delay=2.8), mv("n4", [44, 38], delay=2.8))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Die Roten dürfen den Ball abfangen.", "Rote dürfen abfangen",
    "Die Roten laufen weiter im Bogen an. Spielt Neon trotzdem in den zugestellten Weg, darf der Rote dazwischen gehen. Er spielt den Ball sofort zurück, und Neon fängt wieder bei null an.",
    sp(), BALL,
    [S("Im Bogen anlaufen", "Der Rote läuft im Bogen auf den Ballführenden zu und macht den Pass quer zu.",
       mv("r11", [44, 20], delay=0.3), mv("r11", [39.5, 15], after=True)),
     S("Trotzdem quer: abgefangen", "Neon spielt trotzdem quer. Der Rote geht dazwischen und fängt den Ball ab. Er spielt ihn zurück, und die Zählung beginnt von vorn.",
       mv("r11", [44, 12], delay=1.2), ps("b1", fu(44, 12), delay=1.3), ps("b1", fu(*POS["n1"]), delay=3.6))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Ein dritter Roter kommt dazu und sichert ab.", "Dritter Roter sichert ab",
    "Jetzt verteidigen drei Rote. Einer läuft im Bogen an und lenkt, der zweite schiebt mit, der dritte steht dahinter und wartet auf den Pass nach außen. Neon muss schneller und genauer passen.",
    sp(r13=(55, 46)), BALL,
    [S("Einer lenkt, einer sichert ab", "Der erste Rote läuft im Bogen an und lenkt den Ball nach außen. Dahinter wartet schon der Dritte.",
       mv("r11", [44, 20], delay=0.3), mv("r11", [39.5, 15], after=True), mv("r13", [44, 41], delay=2.4)),
     S("Pass außen, sofort Druck", "Der Pass geht außen lang, und der Absichernde ist sofort da. Für Neon wird es eng. Jeder Pass muss jetzt schnell und genau sein.",
       ps("b1", fu(*POS["n4"]), delay=0.3), mv("r13", [40.5, 45], after=True), mv("r12", [50, 34], delay=2.0))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
