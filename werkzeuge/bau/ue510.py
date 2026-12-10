import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung nach Normans Beschreibung, keine Vorlage), Stand 10.12.2026. Alle Altersstufen.
# Feld 20 x 20 m: x 26-74, y 4-52. Drei Fänger Neon (2-4) mit einem Ball in der Hand, fünf Läufer Rot (12-16).
# Würfe mit der Hand sind als Pass gezeichnet (Ball am Fuß = Ball in der Hand). Rollentausch: Leibchen tauschen
# (im Text gesagt, die Farben auf der Tafel bleiben). Der Ball geht beim Tausch kurz an den Gefangenen.
# Fassung 2: kleineres Feld (15 x 15 m, gestrichelt) mit vier Fängern. Kein Sichtkegel.
AGES = ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"]
ALT = ["U9-U11", "U12-U14", "U15-U17", "U18+"]
T = P("T", "c", 16, 20, "T")
ERSATZ = [B("s1", 13.5, 24.5), B("s2", 16.5, 25.5)]
POS = {"n2": (32, 10), "r12": (46, 9.5), "r13": (62, 10),
       "r14": (34, 27), "n3": (52, 26.5), "r15": (67, 27),
       "n4": (40, 44), "r16": (62, 44)}
def sp(pos=POS, **k):
    d = dict(pos); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(26, 4, 48, 48)]
CONES = ecken(26, 4, 48, 48)
KLEIN = rect(32, 10, 36, 36, dashed=True)
POS2 = {"n2": (36, 13), "r12": (50, 12.5), "n3": (64, 13),
        "r13": (36, 29), "n4": (46, 29), "r14": (56, 29), "n5": (66, 29),
        "r15": (44, 44.5)}

u = {"title": "Ballfangen ohne Laufen", "code": "UE-510", "kind": "Spielform",
 "focuses": ["Erwärmung", "Zusammenspiel", "Bewegung"], "age_groups": AGES, "altersbereiche": ALT,
 "duration_minutes": 15, "players_min": 8, "players_max": 16, "field_size": "20 x 20 m",
 "description": "Ein Fangspiel mit dem Ball in der Hand. Drei Fänger werfen sich den Ball zu, und wer ihn hält, darf nicht laufen. Gefangen ist, wen ein Fänger mit dem Ball in der Hand berührt. Dann tauschen beide die Rolle, niemand scheidet aus.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 20 Metern, vier Hütchen an den Ecken.",
  "Verteilen: Drei Fänger von Team Neon mit einem Ball in der Hand, alle anderen sind Läufer von Team Rot. Der Trainer steht mit Ersatzbällen am Rand. Hier siehst du acht Spieler, es dürfen gern mehr sein.",
  "Ablauf: Wer den Ball hält, bleibt stehen und wirft. Die Fänger ohne Ball laufen sich frei, möglichst nah an einen Läufer. Gefangen ist, wen ein Fänger mit dem Ball in der Hand berührt.",
  "Wertung/Wechsel: Jeder Fang gibt dem Fänger einen Punkt. Danach tauschen beide Leibchen und Rolle, der Gefangene bekommt den Ball. Nach drei Minuten eine Minute locker. Jüngere: größeres Feld. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Mit Ball stehen, ohne Ball laufen", "Kopf hoch: Welcher Fänger steht nah am Läufer?", "Genau werfen, sicher fangen", "Als Läufer Haken schlagen und das Tempo wechseln"],
 "materials": ["4 Hütchen", "1 Ball und Ersatzbälle", "Leibchen für die Fänger"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Ballfangen ohne Laufen. Ein Fangspiel mit dem Ball in der Hand. Wer den Ball hält, darf nicht laufen, nur werfen. Hier siehst du acht Spieler, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": [B("b1", *fu(32, 10))] + ERSATZ,
  "steps": [
   S("Mit Ball stehen und werfen", "Drei Fänger von Team Neon haben einen Ball in der Hand. Wer ihn hält, bleibt stehen und wirft zum nächsten Fänger. Die Roten laufen frei durchs Feld.",
     ps("b1", fu(52, 26.5)), mv("r12", [44, 18], delay=0.6), mv("r14", [30, 37], delay=0.2), mv("r15", [70, 36], delay=0.2),
     mv("r13", [55, 7], delay=0.3)),
   S("Ohne Ball zum Läufer", "Die Fänger ohne Ball laufen los, möglichst nah an einen Läufer. Der Rote unten sieht ihn zu spät.",
     mv("n4", [55, 40]), mv("n2", [38, 20], delay=0.2)),
   S("Wurf, berührt, gefangen", "Jetzt kommt der Wurf. Der Fänger fängt den Ball direkt neben dem Läufer und berührt ihn mit dem Ball in der Hand. Gefangen!",
     ps("b1", fu(55, 40))),
   S("Punkt, dann Rollen tauschen", "Das gibt einen Punkt für den Fänger. Jetzt tauschen beide Leibchen und Rolle. Der Gefangene hat den Ball, der alte Fänger läuft weg, und es geht sofort weiter.",
     ps("b1", fu(62, 44)), mv("n4", [52, 41], delay=0.6))],
  "dims": dims(26, 74, 4, 52, "20 m", "20 m")},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Die Fänger werfen nur noch Bodenpässe mit der Hand.", "Nur Bodenpässe",
    "Der Ball wird mit der Hand flach auf den Boden geworfen oder gerollt, nicht mehr hoch durch die Luft. Das ist schwerer zu fangen, und die Fänger müssen näher zusammenrücken.",
    sp(), [B("b1", *fu(32, 10))] + ERSATZ,
    [S("Bodenpass zum Fänger", "Der Ball geht jetzt flach über den Boden. Der Fänger in der Mitte geht in die Knie und fängt ihn sicher.",
       ps("b1", fu(52, 26.5)), mv("n4", [55, 40], delay=0.3)),
     S("Bodenpass, gefangen", "Weiter mit einem Bodenpass zum Fänger am Läufer. Er fängt und berührt den Roten. Gefangen, das gibt einen Punkt für den Fänger.",
       ps("b1", fu(55, 40)))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: vier Fänger, ein kleineres Feld, und der Ball muss schnell weg.", "Vier Fänger, kleines Feld",
    "Das Feld wird kleiner, etwa 15 mal 15 Meter, und es gibt vier Fänger. Nach dem Fangen hat jeder höchstens zwei Sekunden, dann muss der Ball weg.",
    sp(POS2), [B("b1", *fu(36, 13))] + ERSATZ,
    [S("Fangen und sofort weiter", "Im kleinen Feld sind vier Fänger. Fangen und sofort weiterwerfen, nach zwei Sekunden muss der Ball weg.",
       ps("b1", fu(46, 29)), mv("n5", [60, 35], delay=0.2), mv("r14", [50, 42], delay=0.5), ps("b1", fu(60, 35), after=True)),
     S("Zum Läufer, Wurf, gefangen", "Wer eben geworfen hat, läuft sofort zum nächsten Läufer. Wurf, fangen, berühren. Das gibt einen Punkt für den Fänger.",
       mv("n4", [45, 38]), ps("b1", fu(45, 38), after=True))],
    lines=[LINES[0], KLEIN])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
