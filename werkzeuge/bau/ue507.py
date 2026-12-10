import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# UE-507, Aufwärmen (neu nach Beschreibung, kein Original). Kreis mit 15 m Durchmesser (Radius 24 Einheiten, Mitte 50/29).
# Außen sechs Neon (drei mit Ball), innen drei Rote. Aufdrehen mit drehen(), kein Kegel in der Grundform.
# Sichtkegel nur in Fassung zwei (Schulterblick vor der Annahme: erst zum freien Außenspieler, dann zum Passgeber; nach der
# Annahme schwenkt der Kegel zum Passziel und er spielt direkt). Trainer rechts außerhalb des Kreises.
def F(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
AUSSEN = {"n2": (74, 29), "n3": (62, 49.8), "n4": (38, 49.8), "n5": (26, 29), "n6": (38, 8.2), "n7": (62, 8.2)}
INNEN = {"r8": (50, 18), "r9": (37, 31), "r10": (63, 31)}
T = P("T", "c", 86, 12, "T")
ERSATZ = [B("s1", 89.5, 13), B("s2", 92, 13)]
SP = [P(i, "a", x, y, i[1:]) for i, (x, y) in AUSSEN.items()] + [P(i, "b", x, y, i[1:]) for i, (x, y) in INNEN.items()] + [T]
BAELLE = [B("b" + i[1:], *F(AUSSEN[i])) for i in ("n2", "n4", "n6")] + ERSATZ
KREIS = {"type": "circle", "x": 50, "y": 29, "r": 24}
CONES = [C(70.8, 41), C(50, 53), C(29.2, 41), C(29.2, 17), C(50, 5), C(70.8, 17)]
# Innen: (Innenspieler, Passgeber außen, Ball, Platz zum Annehmen, Passziel außen ohne Ball)
ABL = [("r8", "n6", "b6", (46, 14), "n7"), ("r10", "n2", "b2", (64, 27), "n3"), ("r9", "n4", "b4", (39, 36), "n5")]

u = {"title": "Annehmen im Kreis", "code": "UE-507", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Ballannahme", "Passspiel"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 9, "players_max": 15,
 "field_size": "Kreis 15 m",
 "description": "Sechs Spieler stehen außen im Kreis, drei davon haben einen Ball. Drei Spieler innen holen sich einen Pass von außen, nehmen an, drehen auf und spielen zu einem Außenspieler ohne Ball. Danach holt sich jeder sofort den nächsten Ball. Nach einer Minute tauschen innen und außen.",
 "organisation": ["Aufbauen: Ein Kreis mit 15 Metern Durchmesser, mit sechs Hütchen markiert.",
  "Verteilen: Sechs Neon-Spieler außen am Kreis, drei davon mit Ball. Drei Rote innen ohne Ball. Bei mehr Spielern kommen außen und innen welche dazu. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Ein Roter kommt einem Außenspieler mit Ball entgegen und bekommt den Pass. Er nimmt an, dreht auf und spielt zu einem Außenspieler ohne Ball. Dann holt er sich gleich den nächsten Ball.",
  "Wechsel: Nach einer Minute tauschen innen und außen. Jüngere: größerer Kreis, zwei Kontakte zum Aufdrehen. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Dem Ball entgegengehen", "Seitlich stehen, beide Seiten im Blick", "Mit dem ersten Kontakt aufdrehen", "Flach und genau zum freien Mann"],
 "materials": ["6 Hütchen", "3 Bälle", "Ersatzbälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Annehmen im Kreis. Außen stehen die Passgeber, innen holen sich drei Spieler den Ball, drehen auf und spielen weiter.",
 "board": {"lines": [KREIS], "goals": [], "cones": CONES, "players": SP, "balls": BAELLE,
  "steps": [
   S("Innen holen sich einen Pass",
     "Hier siehst du neun Spieler, es dürfen gern mehr sein. Sechs stehen außen im Kreis, drei davon mit Ball. Die drei Roten innen kommen einem Ballführenden entgegen und holen sich den Pass.",
     *[m for k, (i, a, b, p, z) in enumerate(ABL) for m in (mv(i, list(p), delay=round(0.2 * k, 2)), ps(b, F(p), after=True))]),
   S("Annehmen, aufdrehen, weiterspielen",
     "Annehmen, aufdrehen, und weiter zu einem Außenspieler ohne Ball. Dann geht's sofort zum nächsten Ball.",
     *[m for k, (i, a, b, p, z) in enumerate(ABL) for m in (drehen(i, list(AUSSEN[z]), delay=round(0.2 * k, 2)), ps(b, F(AUSSEN[z]), after=True))]),
   S("Nach einer Minute tauschen",
     "So geht's eine Minute lang. Ziel sind viele saubere Annahmen, ohne dass der Ball verspringt. Dann tauschen innen und außen, und die Neon-Spieler gehen in den Kreis.",
     *[m for k, (i, a, b, p, z) in enumerate(ABL) for m in (mv(i, list(AUSSEN[a]), bend=3, delay=round(0.15 * k, 2)), mv(a, list(INNEN[i]), bend=3, delay=round(0.15 * k, 2)))])],
  "dims": [{"x1": 26, "y1": 58.6, "x2": 74, "y2": 58.6, "text": "15 m"}]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Angenommen wird nur mit dem Fuß, der weiter vom Passgeber weg ist.",
    "Annahme mit dem fernen Fuß",
    "Der Innenspieler kommt dem Ball entgegen und dreht den Körper schon leicht auf. Er nimmt mit dem Fuß an, der weiter vom Passgeber weg ist. So öffnet der erste Kontakt den Weg zum nächsten Außenspieler.",
    [], [],
    [S("Entgegenkommen, Körper leicht offen",
       "Der Rote kommt dem Ball entgegen und steht schon leicht seitlich. Der Pass kommt auf den fernen Fuß.",
       *[m for k, (i, a, b, p, z) in enumerate(ABL) for m in (mv(i, list(p), delay=round(0.2 * k, 2)), ps(b, F(p), after=True))]),
     S("Ferner Fuß, aufdrehen, weiter",
       "Mit dem fernen Fuß nimmt er an und dreht dabei auf. Der zweite Kontakt ist schon der Pass nach außen.",
       *[m for k, (i, a, b, p, z) in enumerate(ABL) for m in (drehen(i, list(AUSSEN[z]), delay=round(0.2 * k, 2)), ps(b, F(AUSSEN[z]), after=True))])]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Vor der Annahme kommt der Schulterblick, und direkt weiterspielen ist erlaubt.",
    "Schulterblick, auch direkt",
    "Bevor der Pass kommt, schaut der Innenspieler über die Schulter: Wo steht ein freier Außenspieler? Dann schaut er zum Ball. Wer schon weiß, wohin, spielt direkt weiter, ohne Annahme.",
    [], [],
    [S("Schulterblick, dann kommt der Pass",
       "Der Rote schaut über die Schulter zum freien Außenspieler, dann zum Ball. Jetzt kommt der Pass.",
       *[m for k, (i, a, b, p, z) in enumerate(ABL) for m in (bl(i, list(AUSSEN[a]), von=list(AUSSEN[z]), dauer=1.3, delay=round(0.2 * k, 2)), ps(b, F(INNEN[i]), after=True))]),
     S("Direkt zum freien Mann",
       "Er weiß schon, wohin, und spielt direkt zum freien Außenspieler. Kein Kontakt zu viel.",
       *[m for k, (i, a, b, p, z) in enumerate(ABL) for m in (bl(i, list(AUSSEN[z]), von=list(AUSSEN[a]), dauer=1.0, delay=round(0.2 * k, 2)), ps(b, F(AUSSEN[z]), after=True))])])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
