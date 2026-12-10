import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# UE-504, Aufwärmen (neu nach Beschreibung, kein Original). Paare mit 8 m Abstand (19 Einheiten), drei Paare nebeneinander.
# Werfer Neon oben, Annehmer Rot unten, je ein Hütchen hinter jedem Spieler. Würfe als Pass gezeichnet.
# Kein Sichtkegel (kein Schauen im Text). Trainer rechts am Rand.
def F(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
XS = (30, 50, 70)
YW, YA = 18, 37
T = P("T", "c", 84, 28, "T")
ERSATZ = [B("s1", 87.5, 29), B("s2", 90, 29)]
SP = [P(f"n{i + 2}", "a", x, YW, str(i + 2)) for i, x in enumerate(XS)] + [P(f"r{i + 5}", "b", x, YA, str(i + 5)) for i, x in enumerate(XS)] + [T]
BAELLE = [B(f"b{i + 2}", *F((x, YW))) for i, x in enumerate(XS)] + ERSATZ
CONES = [C(x, YW - 4, id=f"k{2 * i + 1}") for i, x in enumerate(XS)] + [C(x, YA + 4, id=f"k{2 * i + 2}") for i, x in enumerate(XS)]
DIMS = [{"x1": 20, "y1": YW, "x2": 20, "y2": YA, "text": "8 m"}]

def wurf_und_zurueck():
    ms = []
    for i, x in enumerate(XS):
        b = f"b{i + 2}"
        d = round(0.15 * i, 2)
        ms += [ps(b, F((x, YA)), delay=d), ps(b, F((x, YW)), after=True)]
    return ms

u = {"title": "Zuwerfen und sauber annehmen", "code": "UE-504", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Ballannahme"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 4, "players_max": 20,
 "field_size": "Paare, 8 m Abstand",
 "description": "Ein ruhiger Einstieg ins Training mit dem Ball in der Hand. Einer wirft, sein Partner nimmt an und spielt flach zurück. Angenommen wird zuerst mit der Innenseite, dann mit dem Oberschenkel und dann mit der Brust. Nach zehn Würfen wechseln die Rollen.",
 "organisation": ["Aufbauen: Für jedes Paar zwei Hütchen, acht Meter auseinander. Die Paare stehen nebeneinander mit etwas Platz dazwischen.",
  "Verteilen: Paare mit je einem Ball, hier drei Paare. Der Neon-Spieler wirft, der Rote nimmt an. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Der Neon-Spieler wirft den Ball mit beiden Händen zu. Der Rote nimmt an und spielt flach in den Fuß zurück. Erst Innenseite, dann Oberschenkel, dann Brust, die Würfe werden dabei höher.",
  "Wechsel: Nach zehn Würfen tauschen die Rollen. Jüngere: kürzerer Abstand, nur Innenseite und Oberschenkel. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Dem Ball entgegengehen, nicht warten", "Beim Annehmen nachgeben, der Ball bleibt nah", "Brust raus, der Ball fällt vor den Fuß", "Flach und genau in den Fuß zurück"],
 "materials": ["2 Hütchen pro Paar", "1 Ball pro Paar", "Ersatzbälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zuwerfen und sauber annehmen. Zu zweit, einer wirft, der andere nimmt an. Erst mit dem Fuß, dann immer höher.",
 "board": {"lines": [], "goals": [], "cones": CONES, "players": SP, "balls": BAELLE,
  "steps": [
   S("Werfen, mit der Innenseite annehmen",
     "Hier siehst du drei Paare, es dürfen gern mehr sein. Acht Meter Abstand. Der Neon-Spieler wirft, der Rote nimmt mit der Innenseite an und spielt flach zurück.",
     *wurf_und_zurueck()),
   S("Jetzt mit dem Oberschenkel",
     "Nach ein paar Würfen kommt der Ball höher. Jetzt nimmt der Rote ihn mit dem Oberschenkel an, lässt ihn fallen und spielt flach zurück.",
     *wurf_und_zurueck()),
   S("Dann mit der Brust",
     "Dann noch höher, auf die Brust. Brust raus, kurz nachgeben, der Ball fällt vor den Fuß, und flach zurück.",
     *wurf_und_zurueck()),
   S("Nach zehn Würfen tauschen",
     "Nach zehn Würfen wird getauscht. Jetzt wirft der Rote, und der Neon-Spieler nimmt an. Ziel: zehn saubere Annahmen hintereinander, ohne dass der Ball wegspringt.",
     *[m for i, x in enumerate(XS) for m in (ps(f"b{i + 2}", F((x, YA)), delay=round(0.15 * i, 2)),
                                             ps(f"b{i + 2}", F((x, YW)), after=True), ps(f"b{i + 2}", F((x, YA)), after=True))])],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Der Rote nimmt den Ball an einem Hütchen vorbei mit, in eine Richtung.",
    "Annahme am Hütchen vorbei",
    "Neben jedem Annehmer steht ein zweites Hütchen, etwas vor ihm und zur Seite. Der erste Kontakt nimmt den Ball schräg an diesem Hütchen vorbei mit. Dann spielt er flach zurück und geht wieder auf seinen Platz.",
    [], [],
    [S("Mitnahme am Hütchen vorbei",
       "Der Wurf kommt, und der Rote nimmt den Ball mit dem ersten Kontakt schräg am Hütchen vorbei mit.",
       *[m for i, x in enumerate(XS) for m in (ps(f"b{i + 2}", F((x, YA)), delay=round(0.15 * i, 2)), dr(f"r{i + 5}", f"b{i + 2}", [x + 9, YA + 5], after=True))]),
     S("Flach zurück und auf den Platz",
       "Dann spielt er flach zurück zum Werfer und geht wieder auf seinen Platz. Beim nächsten Wurf geht's in die andere Richtung.",
       *[m for i, x in enumerate(XS) for m in (ps(f"b{i + 2}", F((x, YW)), delay=round(0.15 * i, 2)), mv(f"r{i + 5}", [x, YA], delay=round(0.4 + 0.15 * i, 2)))])],
    cones=CONES + [C(x + 5, YA - 1, id=f"k{7 + i}") for i, x in enumerate(XS)]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Der Ball kommt seitlich und höher. Der Rote spielt ihn direkt volley zurück in die Hände.",
    "Seitlich, volley zurück",
    "Der Werfer wirft nicht mehr genau auf den Mann, sondern ein Stück zur Seite und höher. Der Rote geht seitlich hin und spielt den Ball direkt aus der Luft zurück, genau in die Hände des Werfers. Abwechselnd links und rechts.",
    [], [],
    [S("Wurf zur Seite, volley zurück",
       "Der Wurf geht zur Seite. Der Rote macht zwei schnelle Schritte und spielt direkt volley zurück in die Hände.",
       *[m for i, x in enumerate(XS) for m in (mv(f"r{i + 5}", [x + 5, YA], delay=round(0.15 * i, 2)), ps(f"b{i + 2}", F((x + 5, YA)), delay=round(0.15 * i, 2)),
                                               ps(f"b{i + 2}", F((x, YW)), after=True))]),
     S("Jetzt zur anderen Seite",
       "Jetzt zur anderen Seite. Wieder seitlich hin, Fuß sauber treffen und volley zurück.",
       *[m for i, x in enumerate(XS) for m in (mv(f"r{i + 5}", [x - 5, YA], delay=round(0.15 * i, 2)), ps(f"b{i + 2}", F((x - 5, YA)), delay=round(0.15 * i, 2)),
                                               ps(f"b{i + 2}", F((x, YW)), after=True))])])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
