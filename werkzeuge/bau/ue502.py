import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# UE-502, Aufwärmen (neu nach Beschreibung, kein Original). 20 x 20 m, quadratisch 48 x 48 Einheiten (x 26-74, y 5-53).
# Neun Figuren: je drei Neon (a), Blau (d), Rot (b), alle in einem Team (die Farben bestimmen nur die Reihenfolge).
# Kein Sichtkegel (kein Schauen im Text). Trainer rechts am Rand.
def F(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
T = P("T", "c", 84, 12, "T")
ERSATZ = [B("s1", 87.5, 13), B("s2", 90, 13)]
POS = {"n2": (32, 10), "r9": (50, 10), "d6": (68, 10),
       "d5": (32, 26), "n3": (50, 26), "r8": (68, 26),
       "r10": (32, 42), "d7": (50, 42), "n4": (68, 42)}
TEAM = {"n": "a", "r": "b", "d": "d"}
SP = [P(i, TEAM[i[0]], x, y, i[1:]) for i, (x, y) in POS.items()] + [T]
CONES = ecken(26, 5, 48, 48)

u = {"title": "Passen nach Farben", "code": "UE-502", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Passspiel", "Zusammenspiel"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 9, "players_max": 18,
 "field_size": "20 x 20 m",
 "description": "Drei Farben, ein Ball und eine feste Reihenfolge. Der Ball läuft immer von Neon zu Blau, von Blau zu Rot und von Rot wieder zu Neon. Alle bewegen sich ständig und bieten sich nach dem Pass sofort neu an. Jeder muss wissen, wo der Ball gerade ist und wer als Nächstes dran ist.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 20 Metern, an den Ecken vier Hütchen.",
  "Verteilen: Drei Farben, Team Neon, Team Blau und Team Rot, mit je drei Spielern, alle gemischt im Feld. Bei mehr Spielern kommen je Farbe mehr dazu. Ein Neon-Spieler hat den Ball, der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Alle bewegen sich. Der Ball läuft immer Neon, Blau, Rot und wieder Neon. Wer gepasst hat, läuft sofort in einen freien Raum und bietet sich neu an.",
  "Wechsel: Nach zwei Minuten eine kurze Pause, dann geht es schneller weiter. Jüngere: größeres Feld, beliebig viele Kontakte. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Vor dem Pass wissen, wo die nächste Farbe steht", "Nach dem Pass sofort weg in den freien Raum", "Offen anbieten und den Ball kommen sehen", "Flach und in den Fuß passen"],
 "materials": ["4 Hütchen", "2 Bälle", "Ersatzbälle", "Leibchen in drei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Passen nach Farben. Drei Farben, ein Ball. Der Ball läuft immer in derselben Reihenfolge, und keiner bleibt stehen.",
 "board": {"lines": [rect(26, 5, 48, 48)], "goals": [], "cones": CONES, "players": SP, "balls": [B("b1", *F(POS["n2"]))] + ERSATZ,
  "steps": [
   S("Neon spielt zu Blau",
     "Hier siehst du drei Farben mit je drei Spielern, es dürfen gern mehr sein. Alle bewegen sich. Ein Neon-Spieler hat den Ball, ein Blauer bietet sich an, und schon kommt der Pass.",
     mv("d5", [37, 21]), ps("b1", F((37, 21)), after=True), mv("n2", [42, 8], delay=0.9),
     mv("d7", [46, 46], delay=0.2), mv("n4", [64, 46], delay=0.3), mv("r8", [64, 31], delay=0.1)),
   S("Blau spielt zu Rot",
     "Jetzt sucht der Blaue einen Roten. Der kommt ihm entgegen, und der Ball geht weiter. Der Neon-Spieler ist längst unterwegs in einen freien Raum.",
     mv("r10", [38, 37]), ps("b1", F((38, 37)), after=True), mv("d5", [29, 14], delay=0.9),
     mv("n3", [50, 31], delay=0.3), mv("r9", [56, 13], delay=0.2)),
   S("Rot spielt wieder zu Neon",
     "Von Rot geht's wieder zu Neon. Wer gepasst hat, läuft sofort weg und bietet sich neu an. Keiner bleibt stehen.",
     ps("b1", F((50, 31))), mv("r10", [33, 47], delay=0.5), mv("d6", [64, 16], delay=0.2), mv("d7", [47, 44], delay=0.3)),
   S("Immer weiter: Neon, Blau, Rot",
     "Und so läuft der Ball immer weiter, Neon, Blau, Rot. Ziel ist, dass der Ball ohne Fehler läuft und keiner stehen bleibt. Nach zwei Minuten kurze Pause, dann geht's schneller.",
     ps("b1", F((47, 44))), ps("b1", F((64, 31)), after=True), mv("n3", [56, 22], delay=0.8))],
  "dims": dims(26, 74, 5, 53, "20 m", "20 m", rx=20)},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Ein zweiter Ball kommt dazu. Jetzt muss jeder noch mehr schauen, wo die Bälle gerade sind.",
    "Ein zweiter Ball",
    "Zwei Bälle laufen gleichzeitig, beide in derselben Reihenfolge Neon, Blau, Rot. Wer gerade einen Ball weitergespielt hat, kann gleich den zweiten bekommen. Darum immer schauen, wo beide Bälle sind.",
    [], [B("b1", *F(POS["n2"])), B("b2", *F(POS["n4"]))] + ERSATZ,
    [S("Zwei Bälle laufen gleichzeitig",
       "Jetzt starten zwei Neon-Spieler gleichzeitig, beide spielen zu einem Blauen.",
       ps("b1", F(POS["d5"])), ps("b2", F(POS["d7"]), delay=0.2), mv("n2", [42, 16], delay=0.6), mv("n4", [64, 50], delay=0.8)),
     S("Beide Blauen suchen Rot",
       "Beide Blauen suchen sofort einen Roten. Jetzt bloß nicht zweimal zur selben Farbe spielen.",
       ps("b1", F(POS["r10"])), ps("b2", F(POS["r8"]), delay=0.2), mv("d5", [38, 20], delay=0.6), mv("d7", [56, 47], delay=0.8))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Ruft der Trainer andersrum, dreht sich die Reihenfolge. Und jeder hat höchstens zwei Kontakte.",
    "Andersrum auf Zuruf",
    "Auf Zuruf läuft der Ball andersherum, also Neon, Rot, Blau. Jeder hat höchstens zwei Kontakte, dann muss der Ball weg. Wer nicht aufpasst, spielt zur falschen Farbe.",
    [], [],
    [S("Erst Neon, Blau, Rot",
       "Erst läuft der Ball wie gewohnt, Neon, Blau, Rot. Zwei Kontakte, dann muss er weg.",
       ps("b1", F(POS["d5"])), ps("b1", F(POS["r10"]), after=True), mv("n2", [42, 16], delay=0.6), mv("d5", [38, 20], delay=1.6)),
     S("Andersrum: Rot spielt zu Blau",
       "Jetzt ruft der Trainer andersrum. Der Rote spielt zu Blau, und Blau sucht wieder Neon. Alles mit höchstens zwei Kontakten.",
       ps("b1", F(POS["d7"])), ps("b1", F(POS["n4"]), after=True), mv("r10", [36, 49], delay=0.6), mv("d7", [52, 49], delay=1.6))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
