import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung nach Normans Beschreibung, keine Vorlage), Stand 10.12.2026. Alle Altersstufen.
# Ein Feld 10 x 6 m quer: x 15-85, y 8-50 (7 Einheiten je Meter). Netz = sieben Hütchen bei x 50.
# Zwei gegen zwei: Neon (2, 3) links, Rot (12, 13) rechts. Bälle über das Netz laufen zwischen zwei Netz-Hütchen durch.
# Annahmen: Wer den Punkt holt, schlägt auf; gespielt wird mit Fuß, Oberschenkel, Brust und Kopf; nach drei Minuten
# neue Gegner. Kein Sichtkegel.
AGES = ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"]
ALT = ["U9-U11", "U12-U14", "U15-U17", "U18+"]
T = P("T", "c", 24, 55.3, "T")
ERSATZ = [B("s1", 27.5, 55.8), B("s2", 30, 55.8)]
POS = {"n2": (26, 18), "n3": (38, 38), "r12": (62, 18), "r13": (74, 38)}
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
LINES = [rect(15, 8, 70, 42)]
CONES = ecken(15, 8, 70, 42) + [C(50, y) for y in (8.5, 15, 21.5, 28, 34.5, 41, 47.5)]

u = {"title": "Fußballtennis zu zweit", "code": "UE-515", "kind": "Spielform",
 "focuses": ["Erwärmung", "Ballannahme", "Zusammenspiel"], "age_groups": AGES, "altersbereiche": ALT,
 "duration_minutes": 15, "players_min": 4, "players_max": 16, "field_size": "Felder je 10 x 6 m",
 "description": "Fußballtennis im Kleinen: zwei gegen zwei, eine Hütchenreihe ist das Netz. Der Ball darf einmal aufspringen, und nach höchstens drei Kontakten im Team muss er rüber. Jeder Fehler gibt dem anderen Team einen Punkt. Ein lockerer Start mit vielen Ballkontakten, gut für die Annahme.",
 "organisation": ["Aufbauen: Ein Feld von 10 mal 6 Metern mit vier Hütchen an den Ecken. Eine Reihe aus sieben Hütchen in der Mitte ist das Netz.",
  "Verteilen: Zwei gegen zwei, Team Neon auf der einen Seite, Team Rot auf der anderen, dazu ein Ball. Hier siehst du ein Feld, bei mehr Spielern stehen mehrere Felder nebeneinander. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Der Ball darf auf jeder Seite einmal aufspringen. Höchstens drei Kontakte im Team, dann muss er rüber. Gespielt wird mit Fuß, Oberschenkel, Brust und Kopf.",
  "Wertung/Wechsel: Jeder Fehler gibt einen Punkt für das andere Team, und wer den Punkt holt, schlägt auf. Nach drei Minuten neue Gegner. Jüngere: Der Ball darf öfter aufspringen. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Weich annehmen, der Ball bleibt nah", "Erst zum Partner auflegen, dann rüber", "Rüber in die freie Ecke", "Locker auf den Fußballen, bereit für den nächsten Ball"],
 "materials": ["11 Hütchen pro Feld", "1 Ball pro Feld"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Fußballtennis zu zweit. Zwei gegen zwei, und die Hütchenreihe in der Mitte ist das Netz. Hier siehst du ein Feld, bei mehr Spielern stehen mehrere nebeneinander.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": [B("b1", *fu(26, 18))] + ERSATZ,
  "steps": [
   S("Aufschlag über das Netz", "Team Neon schlägt auf und spielt den Ball über die Hütchen. Auf jeder Seite darf er einmal aufspringen.",
     ps("b1", fu(62, 18))),
   S("Annehmen, zum Partner", "Der Rote nimmt den Ball an, das ist der erste Kontakt. Mit dem zweiten legt er ihn seinem Partner auf.",
     ps("b1", fu(74, 38))),
   S("Dritter Kontakt: rüber", "Mehr als drei Kontakte im Team gibt's nicht. Also spielt der Partner den Ball sofort zurück auf die andere Seite.",
     ps("b1", fu(38, 38))),
   S("Ins Aus: Punkt für Rot", "Neon legt quer, doch der Ball über das Netz landet im Aus. Fehler, das gibt einen Punkt für Team Rot. Wer den Punkt holt, schlägt als Nächstes auf.",
     ps("b1", fu(26, 18)), ps("b1", [92, 4], after=True))],
  "dims": dims(15, 85, 8, 50, "10 m", "6 m")},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Beim Zuspiel im Team darf der Ball nicht mehr aufspringen.", "Im Team ohne Aufsetzer",
    "Der Ball, der von drüben kommt, darf weiter einmal aufspringen. Aber das Zuspiel zum Partner muss durch die Luft kommen, ohne Aufsetzer. Das verlangt eine weiche, genaue Annahme.",
    sp(), [B("b1", *fu(62, 18))] + ERSATZ,
    [S("Annahme, in der Luft zum Partner", "Rot schlägt auf. Neon nimmt an und legt den Ball durch die Luft zum Partner, ohne dass er aufspringt.",
       ps("b1", fu(26, 18)), ps("b1", fu(38, 38), after=True)),
     S("Und rüber", "Der Partner spielt ihn mit dem dritten Kontakt über das Netz. Springt der Ball im Team auf, ist das ein Fehler und gibt einen Punkt für Rot.",
       ps("b1", fu(74, 38)))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Rüber geht der Ball nur noch mit dem Kopf oder als Volley.", "Nur Kopf oder Volley",
    "Über das Netz darf der Ball nur noch per Kopfball oder direkt aus der Luft gespielt werden. Der Partner muss ihn dafür hoch und genau auflegen.",
    sp(), [B("b1", *fu(26, 18))] + ERSATZ,
    [S("Auflegen, Kopfball rüber", "Neon legt den Ball hoch auf, und der Partner köpft ihn über das Netz.",
       ps("b1", fu(38, 38)), ps("b1", fu(74, 38), after=True)),
     S("Rot antwortet mit Volley", "Rot legt ebenfalls auf, und der Partner nimmt ihn volley. Wer anders rüberspielt, macht einen Fehler, und das gibt einen Punkt für das andere Team.",
       ps("b1", fu(62, 18)), ps("b1", fu(26, 18), after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
