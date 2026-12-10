import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# UE-501, Aufwärmen (neu nach Beschreibung, kein Original). 20 x 20 m, quadratisch 48 x 48 Einheiten (x 26-74, y 5-53).
# Acht Figuren: vier Neon mit Ball, vier Rot ohne Ball (die übrigen Spieler nur im Text). Trainer rechts am Rand.
# Sichtkegel nur in Fassung zwei (Schulterblick des Roten vor dem Prallpass, er spielt danach selbst).
def F(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
T = P("T", "c", 84, 12, "T")
ERSATZ = [B("s1", 87.5, 13), B("s2", 90, 13)]
POS = {"n2": (31, 11), "r6": (49, 11), "n3": (67, 11), "r7": (40, 27), "n4": (58, 27), "n5": (31, 43), "r8": (49, 43), "r9": (67, 43)}
SP = [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in POS.items()] + [T]
BAELLE = [B("b" + i[1:], *F(POS[i])) for i in ("n2", "n3", "n4", "n5")] + ERSATZ
CONES = ecken(26, 5, 48, 48)

u = {"title": "Ball hin, Ball zurück, weiter", "code": "UE-501", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Passspiel", "Ballannahme"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 8, "players_max": 20,
 "field_size": "20 x 20 m",
 "description": "Ein lockeres Passspiel zum Aufwärmen, bei dem alle gleichzeitig in Bewegung sind. Die Hälfte der Spieler hat einen Ball, die andere Hälfte nicht. Wer einen Ball hat, spielt einen freien Mitspieler an, bekommt den Ball direkt zurück und sucht sich sofort den Nächsten. Nach einer Minute wechseln die Aufgaben.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 20 Metern, an den Ecken vier Hütchen.",
  "Verteilen: Die Hälfte der Spieler hat einen Ball, das ist Team Neon. Die andere Hälfte, Team Rot, hat keinen. Alle verteilen sich im Feld, der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Alle bewegen sich frei. Ein Neon-Spieler spielt einen freien Roten an, der lässt direkt prallen. Neon nimmt den Ball im Lauf mit und sucht sich den nächsten Roten. Locker beginnen, dann wird es schneller.",
  "Wechsel: Nach einer Minute passen die Neon-Spieler ihre Bälle zu den Roten, dann sind die Roten die Passgeber. Jüngere: größeres Feld, mehr Zeit. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Kopf hoch, den freien Mitspieler suchen", "Flach und genau in den Fuß passen", "Prallen lassen mit der Innenseite, Fußgelenk fest", "Den Ball im Lauf mitnehmen, nicht stoppen"],
 "materials": ["4 Hütchen", "1 Ball für jeden zweiten Spieler", "Ersatzbälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Ball hin, Ball zurück, weiter. Ein lockeres Passspiel zum Warmwerden. Die Hälfte hat einen Ball, und der Ball geht immer hin und direkt wieder zurück.",
 "board": {"lines": [rect(26, 5, 48, 48)], "goals": [], "cones": CONES, "players": SP, "balls": BAELLE,
  "steps": [
   S("Alle in Bewegung, Neon hat den Ball",
     "Hier siehst du acht Spieler, es dürfen gern mehr sein. Die Hälfte hat einen Ball, das ist Team Neon. Die Roten haben keinen. Alle bewegen sich locker durchs Feld.",
     dr("n2", "b2", [36, 18]), dr("n3", "b3", [63, 17], delay=0.1), dr("n4", "b4", [55, 33], delay=0.2), dr("n5", "b5", [35, 39], delay=0.1),
     mv("r6", [46, 13], delay=0.2), mv("r7", [43, 30]), mv("r8", [47, 47], delay=0.1), mv("r9", [66, 39], delay=0.2)),
   S("Pass zum freien Roten, direkt zurück",
     "Jetzt spielt ein Neon-Spieler einen freien Roten an. Der lässt direkt prallen, genau in den Lauf. Drüben passiert das Gleiche, überall im Feld.",
     ps("b2", F((46, 13))), ps("b2", F((42, 23)), after=True), mv("n2", [42, 23], delay=0.3),
     ps("b4", F((66, 39)), delay=0.5), ps("b4", F((59, 43)), after=True), mv("n4", [59, 43], delay=0.8),
     dr("n3", "b3", [60, 12], delay=0.2), dr("n5", "b5", [31, 45], delay=0.2), mv("r7", [37, 33], delay=0.4)),
   S("Mitnehmen und den Nächsten suchen",
     "Wer den Ball zurückbekommt, nimmt ihn mit und sucht sich sofort den nächsten freien Roten. Wer gerade abgelegt hat, ist auch gleich wieder frei.",
     dr("n2", "b2", [48, 27]), dr("n4", "b4", [62, 34], delay=0.1),
     ps("b3", F((46, 13)), delay=0.2), ps("b3", F((55, 7)), after=True), mv("n3", [55, 7], delay=0.5),
     ps("b5", F((37, 33)), delay=0.3), ps("b5", F((40, 42)), after=True), mv("n5", [40, 42], delay=0.6)),
   S("Nach einer Minute tauschen",
     "Eine Minute lang geht das so, ohne Pause. Ziel ist, dass in der Minute viele saubere Pässe ankommen. Dann passen die Neon-Spieler ihre Bälle zu den Roten, und jetzt sind die Roten dran.",
     ps("b2", F((37, 33))), ps("b3", F((46, 13)), delay=0.1), ps("b4", F((66, 39)), delay=0.2), ps("b5", F((47, 47)), delay=0.15))],
  "dims": dims(26, 74, 5, 53, "20 m", "20 m", rx=20)},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Der Rote nimmt den Ball an und behält ihn. Wer abgespielt hat, bietet sich sofort neu an.",
    "Wer annimmt, behält den Ball",
    "Der Rote lässt nicht mehr prallen. Er nimmt den Ball mit und dribbelt weiter. Der Neon-Spieler ist jetzt ohne Ball und bietet sich neu an. So wechseln die Rollen ständig, und jeder ist mal Passgeber und mal Anspieler.",
    [], [],
    [S("Der Rote nimmt an und behält ihn",
       "Der Neon-Spieler passt, und der Rote nimmt den Ball mit und dribbelt weiter. Der Neon-Spieler hat jetzt keinen Ball mehr und läuft sich frei.",
       ps("b2", F((49, 11))), dr("r6", "b2", [53, 18], after=True), mv("n2", [37, 19], delay=0.3),
       ps("b4", F((49, 43)), delay=0.2), dr("r8", "b4", [55, 48], after=True), mv("n4", [63, 33], delay=0.5)),
     S("Wer abgespielt hat, bietet sich an",
       "Jetzt spielt der Rote den Neon-Spieler an, der sich gerade frei gelaufen hat. Der nimmt mit, und schon ist der Rote wieder ohne Ball. So geht's immer weiter.",
       ps("b2", F((37, 19))), dr("n2", "b2", [33, 26], after=True), mv("r6", [50, 24], delay=0.4),
       ps("b4", F((63, 33)), delay=0.2), dr("n4", "b4", [68, 26], after=True), mv("r8", [50, 50], delay=0.6))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Der Rote schaut vor dem Pass über die Schulter. Alles geht direkt, und gepasst wird mit dem schwachen Fuß.",
    "Schulterblick und direkt",
    "Bevor der Ball kommt, schaut der Rote kurz über die Schulter und dann zum Ball. Er spielt direkt zurück, ohne Annahme. Alle Pässe kommen mit dem schwachen Fuß. Wer den Ball zurückbekommt, nimmt ihn ebenfalls mit dem schwachen Fuß mit.",
    [], [],
    [S("Schulterblick, dann direkt zurück",
       "Der Rote schaut über die Schulter, dann zum Ball. Der Pass kommt, und er spielt direkt zurück in den Lauf. Unten macht der zweite Rote dasselbe.",
       bl("r6", [31, 11], von=[63, 20], dauer=1.3), ps("b2", F((49, 11)), after=True), ps("b2", F((36, 20)), after=True),
       mv("n2", [36, 20], delay=1.2),
       bl("r8", [58, 27], von=[36, 50], dauer=1.3, delay=0.3), ps("b4", F((49, 43)), after=True), ps("b4", F((62, 33)), after=True),
       mv("n4", [62, 33], delay=1.5)),
     S("Mit dem schwachen Fuß weiter",
       "Der Neon-Spieler nimmt mit dem schwachen Fuß mit und sucht sich den nächsten Roten. Auch der lässt direkt prallen.",
       dr("n2", "b2", [34, 30]), ps("b2", F((49, 43)), after=True), ps("b2", F((40, 40)), after=True), mv("n2", [40, 40], delay=1.4))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
