import json, math, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# UE-505, Aufwärmen (neu nach Beschreibung, kein Original). 20 x 20 m, quadratisch 48 x 48 Einheiten (x 26-74, y 5-53).
# Sechs Spieler (alle Neon, jeder mit Ball) laufen der Übersicht halber gemeinsam im Uhrzeigersinn von Hütchen zu Hütchen,
# sechs Hütchen außen. Hochwerfen = Pass nach vorn, der Spieler läuft hinterher. Kein Sichtkegel. Trainer rechts am Rand.
def F(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
def E(grad, rx=17, ry=15):
    w = math.radians(grad)
    return [round(50 + rx * math.cos(w), 1), round(29 + ry * math.sin(w), 1)]
WINKEL = [0, 60, 120, 180, 240, 300]
IDS = [f"n{i + 2}" for i in range(6)]
T = P("T", "c", 84, 12, "T")
ERSATZ = [B("s1", 87.5, 13), B("s2", 90, 13)]
SP = [P(i, "a", *E(w), i[1:]) for i, w in zip(IDS, WINKEL)] + [T]
BAELLE = [B("b" + i[1:], *F(E(w))) for i, w in zip(IDS, WINKEL)] + ERSATZ
CONES = [C(*E(w + 30, 22, 20)) for w in WINKEL]

def alle_dribbeln(plus, rx=17, ry=15):
    return [dr(i, "b" + i[1:], E(w + plus, rx, ry), delay=round(0.08 * k, 2)) for k, (i, w) in enumerate(zip(IDS, WINKEL))]
def alle_werfen(plus):
    ms = []
    for k, (i, w) in enumerate(zip(IDS, WINKEL)):
        z = E(w + plus)
        ms += [ps("b" + i[1:], F(z), delay=round(0.08 * k, 2)), mv(i, z, delay=round(0.08 * k, 2))]
    return ms

u = {"title": "Hochwerfen und mitnehmen", "code": "UE-505", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Ballannahme", "Koordination"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 6, "players_max": 20,
 "field_size": "20 x 20 m",
 "description": "Jeder hat einen Ball und dribbelt von Hütchen zu Hütchen. Dort wirft er den Ball hoch nach vorn, läuft hinterher und nimmt ihn im Laufen mit. Jeder zählt, wie oft das in einer Minute ohne Fehler klappt. Danach eine Minute locker, und dann wird die eigene Bestleistung geknackt.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 20 Metern, darin sechs Hütchen verteilt.",
  "Verteilen: Jeder Spieler hat einen Ball, alle verteilen sich im Feld. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Alle dribbeln gleichzeitig. Am Hütchen nimmt jeder den Ball in die Hand, wirft ihn ein Stück nach vorn hoch, läuft hinterher und nimmt ihn mit dem Fuß oder dem Oberschenkel mit. Dann geht es weiter zum nächsten Hütchen.",
  "Wertung: Jeder zählt seine sauberen Annahmen in einer Minute. Nach einer lockeren Minute wird die eigene Bestleistung geknackt. Jüngere: niedriger werfen, Annahme auch nach einem Aufsetzer. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Nicht zu hoch werfen, lieber nach vorn", "Unter den Ball laufen, nicht auf ihn warten", "Beim Annehmen nachgeben, der Ball bleibt nah", "Nach der Annahme Kopf hoch und weiter"],
 "materials": ["6 Hütchen", "1 Ball pro Spieler", "Ersatzbälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Hochwerfen und mitnehmen. Jeder hat einen Ball, wirft ihn sich selbst hoch und nimmt ihn im Laufen mit.",
 "board": {"lines": [rect(26, 5, 48, 48)], "goals": [], "cones": CONES, "players": SP, "balls": BAELLE,
  "steps": [
   S("Jeder dribbelt zum Hütchen",
     "Hier siehst du sechs Spieler, es dürfen gern mehr sein. Jeder hat einen Ball und dribbelt locker zum nächsten Hütchen.",
     *alle_dribbeln(20)),
   S("Hochwerfen und im Laufen mitnehmen",
     "Am Hütchen nimmt jeder den Ball in die Hand und wirft ihn hoch, ein Stück nach vorn. Hinterherlaufen und im Laufen mitnehmen, mit dem Fuß oder dem Oberschenkel.",
     *alle_werfen(40)),
   S("Weiter zum nächsten Hütchen",
     "Dann dribbelt er weiter zum nächsten Hütchen, und dort geht's von vorn los.",
     *[dr(i, "b" + i[1:], E(w + 80), delay=round(0.08 * k, 2)) for k, (i, w) in enumerate(zip(IDS, WINKEL))]),
   S("Mitzählen und Bestleistung knacken",
     "Wieder hoch und mitnehmen. Jeder zählt mit: Wie oft klappt es in einer Minute ohne Fehler? Dann eine Minute locker, und danach wird die eigene Bestleistung geknackt.",
     *alle_werfen(100))],
  "dims": dims(26, 74, 5, 53, "20 m", "20 m", rx=20)},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Zwei Kontakte in der Luft, erst dann wird der Ball mitgenommen.",
    "Zwei Kontakte in der Luft",
    "Der Ball wird hochgeworfen und zweimal in der Luft gespielt, mit dem Fuß, dem Oberschenkel oder dem Kopf. Erst danach nimmt der Spieler ihn mit und dribbelt weiter. Fällt der Ball vorher auf den Boden, zählt die Annahme nicht.",
    [], [],
    [S("Hochwerfen, zweimal in der Luft",
       "Jetzt bleibt der Ball länger oben. Hochwerfen, einmal in der Luft spielen, und noch einmal.",
       *[m for k, (i, w) in enumerate(zip(IDS, WINKEL)) for m in (
         ps("b" + i[1:], F(E(w + 20)), delay=round(0.08 * k, 2)), mv(i, E(w + 20), delay=round(0.08 * k, 2)),
         ps("b" + i[1:], F(E(w + 35)), after=True), mv(i, E(w + 35), after=True))]),
     S("Dann mitnehmen und weiter",
       "Erst nach dem zweiten Kontakt nimmt er den Ball mit und dribbelt weiter zum nächsten Hütchen.",
       *alle_dribbeln(70))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Nach der Annahme wechselt jeder sofort die Richtung.",
    "Annahme mit Richtungswechsel",
    "Der Ball wird hochgeworfen und im Laufen mitgenommen. Schon mit dem ersten Kontakt oder direkt danach dreht der Spieler ab und dribbelt in eine neue Richtung. Danach geht es mit Tempo weiter zum nächsten Hütchen.",
    [], [],
    [S("Mitnehmen und sofort abdrehen",
       "Hochwerfen, mitnehmen, und sofort ab in eine neue Richtung, hier nach innen.",
       *[m for k, (i, w) in enumerate(zip(IDS, WINKEL)) for m in (
         ps("b" + i[1:], F(E(w + 20)), delay=round(0.08 * k, 2)), mv(i, E(w + 20), delay=round(0.08 * k, 2)),
         dr(i, "b" + i[1:], E(w + 30, 8, 7), after=True))]),
     S("Mit Tempo wieder raus",
       "Dann mit Tempo wieder raus und weiter zum nächsten Hütchen. Dort geht's von vorn los.",
       *alle_dribbeln(70))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
