import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 23-P5 (U18+, Woche 33 Phase 2). Vier gegen vier plus vier Springer. Feld 40 x 40 Yards (37 m, gerundet 35 x 35 m) in drei
# gleich breiten Zonen (13 Yards, im Text nur „drei gleich breite Zonen“, weil 3 x 12 m nicht zu 35 m passen).
# Lage wie im Video (Zonen von links nach rechts), Team Neon (Video blau) spielt nach rechts. Das Feld ist auf der Tafel
# leicht in die Breite gezogen (x 23-73, y 5-51), damit die Figuren Abstand haben.
# Teams: Video blau = Team Neon, Video rot = Team Rot, die vier gelben Zielspieler = Springer (team t, F): je einer an
# beiden Stirnseiten und an beiden Seitenlinien in der Mittelzone.
# NUMMERN passend zur Sprache: Neon hinten 4 (PDF 16, „der hintere Mann“), Mitte 8 und 10 (PDF 10 und 17), vorn der
# Neuner 9 (PDF 21). Rot nach Rolle plus zehn: Spitze 19 gegen den hinteren Mann, Mitte 16 und 18, Verteidiger 14.
# Ein Trainer statt zwei, unten links an Zone eins (dort spielt er ein).
# Tore: Neon schließt auf zwei Minitore an der rechten Stirnseite ab. Rot kontert nach Ballgewinn auf zwei Minitore an
# der oberen Seitenlinie („adjacent mini goals“, im PDF seitlich; Lage hier angenommen).
# Ablauf nach PDF, Ton und Video (0:13-0:37): Trainer -> hinterer Mann -> Prallpass zum Springer an der Stirnseite ->
# Pass in Zone zwei, der hintere Mann rückt nach, die zwei in der Mitte spielen sich frei, Steilpass auf den Neuner,
# einer läuft mit, zwei gegen eins, Abschluss.
# Wertung ergänzt (Original nur „finish“): Treffer = Punkt für Team Neon, Ballgewinn mit Treffer = Punkt für Team Rot.
# Wechsel ergänzt (im Original nicht genannt): nach einigen Minuten tauschen Neon und Rot die Aufgaben.
# Fassungen: Key Coaching Point 1 (über den Springer an der Seite kombinieren, besser Winkel zum Annehmen) und Key
# Coaching Point 2 (abgefangener Pass, Rot kontert sofort auf die seitlichen Minitore).
# Sichtkegel: „target player who looks for a pass into zone 2“ -> Kegel beim Springer an der Stirnseite vor seinem Pass.
# In Fassung 1 nimmt der Zehner offen an und dreht auf (bl mit von, drehen). Kein Zweikampf (in Fassung 2 wird der Pass
# abgefangen, mv + ps).
# Keine Dublette: UE-403 (Springer und drei Zonen, aber sechs gegen sechs mit Torhütern), UE-434, UE-456 andere Formen.
FX0, FX1, FY0, FY1 = 23, 73, 5, 51
Z1, Z2 = 39.7, 56.3
T = P("T", "c", 22, 55.5, "T")
ERSATZ = [B("s1", 25.5, 55.8), B("s2", 28, 55.8)]
POS = {"n4": (28, 39.5), "n8": (44, 18.5), "n10": (52.5, 38), "n9": (65, 22),
       "r19": (35.5, 18), "r18": (44, 34), "r16": (52.5, 20), "r14": (65, 40),
       "f1": (19.5, 24), "f2": (48, 2), "f3": (77, 28), "f4": (48, 55)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, {"n": "a", "r": "b", "f": "t"}[i[0]], x, y, "F" if i[0] == "f" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(p):
    x, y = POS[p] if isinstance(p, str) else p
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(Z1, FY0, Z1, FY1), line(Z2, FY0, Z2, FY1)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + [C(Z1, FY0), C(Z2, FY0), C(Z1, FY1), C(Z2, FY1)]
TORE = [{"x": FX1, "y": 12, "side": "right"}, {"x": FX1, "y": 44, "side": "right"},
        {"x": 30, "y": FY0, "side": "top"}, {"x": 66, "y": FY0, "side": "top"}]
DIMS = dims(FX0, FX1, FY0, FY1, "35 m", "35 m", rx=84)
N10 = (53, 31)        # dort macht sich der Zehner frei
N8 = (60, 12)         # der Achter läuft mit
# Fassung 1
F10 = (55, 12)
# Fassung 2
AB = (48.3, 28.6)     # dort fängt der rote Sechser ab
u = {"title": "Vier Springer, drei Zonen", "code": "UE-475", "kind": "Spielform",
 "focuses": ["Passspiel", "Zusammenspiel", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 12, "players_max": 12,
 "field_size": "35 x 35 m",
 "description": "Vier gegen vier plus vier Springer auf einem Feld mit drei Zonen. Hinten und vorn steht es eins gegen eins, in der Mitte zwei gegen zwei. Team Neon spielt über den Springer an der Stirnseite in die Mitte, rückt nach und spielt steil auf den Neuner. Einer läuft mit, und vorn wird es zwei gegen eins.",
 "organisation": ["Aufbauen: Ein Feld von 35 mal 35 Metern, in drei gleich breite Zonen geteilt. Zwei Minitore an der Stirnseite, auf die Neon spielt, zwei weitere an einer Seitenlinie für Rot.",
  "Verteilen: In der hinteren Zone ein Neon-Spieler gegen die rote Spitze, in der Mitte zwei gegen zwei, vorn der Neuner gegen einen roten Verteidiger. Vier Springer stehen außen, je einer an den Stirnseiten und an den Seitenlinien der Mittelzone. Der Trainer steht mit Bällen an der hinteren Zone.",
  "Ablauf: Der Trainer spielt den hinteren Mann an, der lässt auf den Springer an der Stirnseite prallen. Der spielt in die Mitte, und der hintere Mann darf nachrücken. Die zwei in der Mitte spielen sich frei und stecken auf den Neuner durch. Einer läuft mit, vorn heißt es zwei gegen eins.",
  "Wertung und Wechsel: Jeder Treffer von Neon gibt einen Punkt für Team Neon. Erobert Rot den Ball und trifft in eines der Minitore an der Seite, gibt das einen Punkt für Team Rot. Nach jedem Treffer spielt der Trainer neu ein, nach einigen Minuten tauschen die Teams die Aufgaben."],
 "organisation_show": ORG,
 "coaching_points": ["Prallpass scharf und direkt", "In der Mitte anders anbieten", "Nach dem Pass nach vorn rücken", "Im richtigen Moment mitlaufen"],
 "materials": ["4 Minitore", "8 Hütchen", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Vier Springer, drei Zonen. Vier gegen vier, dazu vier Springer außen herum. Hinten und vorn heißt es eins gegen eins, in der Mitte zwei gegen zwei. Neon spielt sich Zone für Zone nach vorn und schließt auf die Minitore ab.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", 22.6, 56.1)] + ERSATZ,
  "steps": [
   S("Einspielen und prallen lassen", "Der Trainer spielt den hinteren Mann an. Die rote Spitze läuft an. Er lässt den Ball direkt auf den Springer prallen.",
     ps("b1", fu("n4"), delay=0.4), mv("r19", [32, 33], delay=1.6), ps("b1", fu("f1"), delay=3.4)),
   S("Der Springer spielt in die Mitte", "Der Springer schaut in die Mitte und findet den Achter. Mit dem Pass rückt der hintere Mann nach vorn.",
     bl("f1", fu("n8"), delay=0.3), ps("b1", fu("n8"), after=True), mv("n4", [42, 44], delay=2.4)),
   S("In der Mitte frei spielen", "Der Zehner bietet sich in einer anderen Höhe an. Der Achter spielt ihn sofort an.",
     mv("n10", list(N10), delay=0.3), ps("b1", fu(N10), delay=1.8)),
   S("Steil auf den Neuner, der Achter geht mit", "Jetzt steil auf den Neuner. Gleichzeitig sprintet der Achter in die vordere Zone.",
     ps("b1", fu("n9"), delay=0.3), mv("n8", list(N8), delay=0.6)),
   S("Zwei gegen eins, Abschluss: Punkt", "Zwei gegen eins. Der rote Verteidiger geht auf den Neuner, also legt der ab, und der Achter schießt ins Minitor. Das gibt einen Punkt für Team Neon. Dann spielt der Trainer den nächsten Ball ein.",
     mv("r14", [64, 31], delay=0.3), ps("b1", fu(N8), delay=1.6), ps("b1", [73.5, 12], after=True))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Über den Springer an der Seite, und der Zehner sucht den besten Winkel.", "Springer an der Seite",
    "In der Mitte hilft der Springer an der Seitenlinie. Der Achter spielt ihn an, der Zehner geht in den Raum hinter seinem Gegenspieler und steht offen. Der Springer legt in den Lauf. Der Zehner nimmt an, dreht auf und spielt steil auf den Neuner.",
    sp(), [B("b1", *fu("n8"))] + ERSATZ,
    [S("Ablage über den Springer", "Der Achter hat den Ball und spielt den Springer an der Seite an.",
       ps("b1", fu("f2"), delay=0.4)),
     S("Der Zehner sucht den besten Winkel", "Der Zehner geht in den Raum hinter seinem Gegenspieler. Er steht offen, und der Springer spielt ihn an.",
       mv("n10", [58, 25], delay=0.3), mv("n10", list(F10), after=True), bl("n10", fu("f2"), after=True), ps("b1", fu(F10), after=True)),
     S("Aufdrehen, steil auf den Neuner", "Mit der Annahme dreht er auf. Und schon geht der Ball steil auf den Neuner.",
       bl("n10", fu("n9"), von=fu("f2"), dauer=1.3), drehen("n10", fu("n9"), delay=0.4), ps("b1", fu("n9"), after=True))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Fängt Rot den Ball ab, geht's sofort auf die Minitore an der Seite.", "Abgefangen, sofort kontern",
    "Spielt Neon in der Mitte unsauber, läuft ein Roter in den Pass und fängt ihn ab. Dann schaltet Rot sofort um. Es dribbelt los und schießt auf eines der zwei Minitore an der Seitenlinie. Schnell muss es gehen, bevor Neon zurück ist.",
    sp(), [B("b1", *fu("n8"))] + ERSATZ,
    [S("Rot fängt den Pass ab", "Der Achter will den Zehner anspielen. Doch der rote Mittelfeldspieler läuft in den Pass und fängt ihn ab.",
       mv("r16", list(AB), delay=0.3), ps("b1", fu(AB), delay=0.9)),
     S("Sofort umschalten: Punkt für Rot", "Sofort geht's los. Er dribbelt Richtung Seitenlinie und schießt ins Minitor. Das gibt einen Punkt für Team Rot.",
       dr("r16", "b1", [60, 13], delay=0.3), ps("b1", [66, 4.5], after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
