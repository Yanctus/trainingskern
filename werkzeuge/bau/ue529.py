import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# UE-529, Spielform E-Jugend (eigene Übung nach Beschreibung, keine Rohdaten), Stand 11.12.2026.
# 20 x 20 m, quadratisch 48 x 48 Einheiten (x 26-74, y 5-53, 2,4 je Meter). Vier Hütchentore je 2 m (4,8 Einheiten),
# im Windrad verteilt: oben links waagrecht (44, 16), rechts oben senkrecht (64, 23), unten rechts waagrecht (56, 42),
# links unten senkrecht (36, 35). Vier Paare: Neon (a) gegen Rot (b), Blau (d) gegen Pink (e), Nummern 2-9.
# Sichtkegel nur beim Passgeber vor dem Pass durchs Tor (Kopf hoch). Zweikampf: Pink nimmt dem Blauen den Ball ab.
def F(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
T = P("T", "c", 14, 46, "T")
ERSATZ = [B("s1", 11.5, 50.5), B("s2", 14.5, 51.5)]
TEAM = {"n": "a", "r": "b", "d": "d", "e": "e"}
POS = {"n2": (54, 28), "n3": (34, 48), "r4": (45, 42), "r5": (66, 44),
       "d6": (44, 26), "d7": (44, 6), "e8": (28, 9), "e9": (58, 10)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, TEAM[i[0]], x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def baelle(**k):
    d = dict(POS); d.update(k)
    return [B("b1", *F(d["n2"])), B("b2", *F(d["d6"]))] + ERSATZ
def tor_waag(x, y): return [C(x - 2.4, y), C(x + 2.4, y)]
def tor_senk(x, y): return [C(x, y - 2.4), C(x, y + 2.4)]
CONES = ecken(26, 5, 48, 48) + tor_waag(44, 16) + tor_senk(64, 23) + tor_waag(56, 42) + tor_senk(36, 35)
D7 = F(POS["d7"])

u = {"title": "Doppeltes 2 gegen 2", "code": "UE-529", "kind": "Spielform",
 "focuses": ["Dribbling", "Passspiel", "1 gegen 1"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend"], "altersbereiche": ["U9-U11"],
 "duration_minutes": 15, "players_min": 8, "players_max": 8, "field_size": "20 x 20 m",
 "description": "Zwei Spiele zwei gegen zwei laufen gleichzeitig in einem Feld, jedes mit seinem eigenen Ball. Die vier Hütchentore im Feld gehören allen. Wer durch ein Tor dribbelt oder durch ein Tor passt und der Mitspieler nimmt dahinter an, bekommt einen Punkt. Weil überall Spieler unterwegs sind, geht es nur mit dem Kopf oben.",
 "organisation": ["Aufbauen: Ein Feld von 20 mal 20 Metern mit Hütchen an den Ecken. Im Feld stehen vier Hütchentore, je zwei Meter breit, verteilt und in verschiedene Richtungen gedreht.",
  "Verteilen: Vier Paare in vier Farben. Neon spielt gegen Rot, Blau gegen Pink, jedes Spiel mit seinem eigenen Ball. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Beide Spiele laufen gleichzeitig durcheinander. Ein Punkt: durch ein Hütchentor dribbeln, oder durch ein Tor passen, und der Mitspieler nimmt dahinter an. Danach geht es mit dem Ball weiter zum nächsten Tor. Wer den Ball erobert, greift sofort selbst an.",
  "Wertung/Wechsel: Jeder Punkt zählt für sein Team. Ausball: Der Gegner dribbelt ein. Nach zwei Minuten neue Gegner, Neon gegen Blau und Rot gegen Pink. Jüngere: Tore drei Meter breit. Stärkere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Kopf hoch, im Feld sind noch zwei andere", "Freies Tor suchen, nicht das volle", "Partner läuft hinters Tor und ruft", "Pass flach und fest durchs Tor"],
 "materials": ["12 Hütchen", "2 Bälle und Ersatzbälle", "Leibchen in vier Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Doppeltes zwei gegen zwei. Zwei Spiele in einem Feld, Neon gegen Rot und Blau gegen Pink, jedes mit seinem eigenen Ball. Die vier Hütchentore gehören allen. Durchdribbeln oder durchpassen, beides gibt einen Punkt.",
 "board": {"lines": [rect(26, 5, 48, 48)], "goals": [], "cones": CONES, "players": sp(), "balls": baelle(),
  "steps": [
   S("Zwei Spiele, zwei Bälle",
     "Neon dribbelt los, und Rot läuft hinterher. Gleichzeitig hat oben Blau den Ball, und Pink kommt angelaufen. Alle laufen durcheinander, also Kopf hoch.",
     dr("n2", "b1", [57, 23]), mv("r4", [52, 33], delay=0.2), mv("e8", [37, 18], delay=0.1), mv("e9", [52, 8], delay=0.3)),
   S("Gedribbelt und gepasst: zweimal Punkt",
     "Rechts dribbelt Neon durchs Tor. Oben schaut der Blaue hoch, sieht seinen Partner hinter dem Tor und spielt ihn an. Das gibt einen Punkt für Team Neon und einen für Team Blau.",
     dr("n2", "b1", [71, 23]), mv("r4", [58, 31], delay=0.3),
     bl("d6", D7, delay=0.1), ps("b2", D7, after=True)),
   S("Pink erobert, Neon spielt weiter",
     "Jetzt geht Pink drauf, nimmt dem Blauen den Ball ab und dribbelt sofort durchs Tor zurück. Punkt für Team Pink. Neon sucht schon das nächste Tor und spielt zum Partner.",
     abnehmen("e9", "b2", [45, 20]),
     mv("n3", [57, 37], delay=0.2), ps("b1", F((57, 37)), after=True)),
   S("Nächstes Tor: Punkt, dann neue Gegner",
     "Der Neon-Spieler dribbelt unten durchs nächste Tor. Wieder ein Punkt für Team Neon. So geht's immer weiter, von Tor zu Tor. Nach zwei Minuten gibt's neue Gegner, Neon gegen Blau und Rot gegen Pink.",
     dr("n3", "b1", [55.5, 49]), mv("r5", [61, 47], delay=0.4))],
  "dims": dims(26, 74, 5, 53, "20 m", "20 m")},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Nur noch Passtore zählen.", "Nur noch Passtore",
    "Durchdribbeln gibt keinen Punkt mehr. Es zählt nur noch ein Pass durchs Tor, den der Mitspieler dahinter annimmt. Also immer zu zweit: Einer hat den Ball, der andere sucht sich den Platz hinter einem freien Tor.",
    sp(n3=(56, 46)), baelle(n3=(56, 46)),
    [S("Dribbeln zählt nicht mehr",
       "Rechts dribbelt Neon durchs Tor. Das zählt jetzt nicht mehr. Oben spielt Blau durchs Tor, der Partner nimmt dahinter an, und das gibt einen Punkt für Team Blau.",
       dr("n2", "b1", [57, 23]), dr("n2", "b1", [71, 23], after=True), mv("r4", [61, 32], delay=0.3),
       mv("e8", [37, 18], delay=0.1), bl("d6", D7, delay=0.3), ps("b2", D7, after=True)),
     S("Pass durchs Tor: Punkt",
       "Also anders. Der Partner läuft hinters Tor, der Neon-Spieler schaut hoch und spielt durchs Tor zurück. Angenommen, und das gibt einen Punkt für Team Neon.",
       mv("n3", [55, 23]), bl("n2", [55.6, 23.6], delay=0.6), ps("b1", [55.6, 23.6], after=True))]),
  V("Steigerung", "Und jetzt die zweite Steigerung: Nie zweimal hintereinander durch dasselbe Tor, sonst zählt es nicht.", "Nie zweimal dasselbe Tor",
    "Nach einem Punkt muss das Team ein anderes Tor suchen. Gleich wieder zurück durchs selbe Tor zählt nicht. So müssen alle den Kopf heben und auch mal weite Wege gehen.",
    sp(), baelle(),
    [S("Durchs Tor rechts: Punkt",
       "Neon dribbelt rechts durchs Tor, oben spielt Blau durchs Tor zum Partner. Das gibt einen Punkt für Team Neon und einen für Team Blau.",
       dr("n2", "b1", [57, 23]), dr("n2", "b1", [71, 23], after=True), mv("r4", [58, 31], delay=0.3),
       bl("d6", D7, delay=0.2), ps("b2", D7, after=True)),
     S("Neues Tor suchen: Punkt",
       "Gleich wieder zurück durchs selbe Tor zählt nicht. Also spielt Neon zum Partner, und der dribbelt unten durchs nächste Tor. Das gibt einen Punkt für Team Neon. Auch Blau dreht ab und sucht sich ein neues Tor.",
       mv("n3", [57, 37]), ps("b1", F((57, 37)), after=True), dr("n3", "b1", [55.5, 49], after=True),
       dr("d7", "b2", [36, 16], delay=0.3))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
