import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# UE-503, Aufwärmen (neu nach Beschreibung, kein Original). 40 x 20 m, langes Feld QUER (x 9-89, y 8-48, 2 Einheiten je Meter).
# Zwei Rauten: Neon (vorn, zieht nach rechts und dreht am Ende um), Rot (startet am Rand, zieht hinterher).
# Die Farben unterscheiden nur die Gruppen (kein Gegner). Kein Sichtkegel (kein Schauen im Text). Trainer unten an der Seitenlinie.
def F(p): return [round(p[0] + 0.6, 1), round(p[1] + 0.6, 1)]
def raute_n(x0):  # Neon: hinten n2, außen n3 (Seite oben) und n5 (Seite unten), vorn n4
    return {"n2": (x0, 18), "n3": (x0 + 10, 10), "n5": (x0 + 10, 26), "n4": (x0 + 20, 18)}
def raute_r(x0):  # Rot: hinten r6, außen r7 und r9, vorn r8
    return {"r6": (x0, 38), "r7": (x0 + 10, 30), "r9": (x0 + 10, 46), "r8": (x0 + 20, 38)}
N = [raute_n(x) for x in (32, 42, 52, 62)]
R = [raute_r(x) for x in (11, 19, 27, 35, 43)]
# Neon dreht im vierten Schritt um: alle zehn zurück, n4 ist jetzt hinten, n2 vorn
N.append({k: (x - 10, y) for k, (x, y) in N[3].items()})
T = P("T", "c", 60, 53.5, "T")
ERSATZ = [B("s1", 63.5, 54), B("s2", 66, 54)]
SP = [P(i, "a", x, y, i[1:]) for i, (x, y) in N[0].items()] + [P(i, "b", x, y, i[1:]) for i, (x, y) in R[0].items()] + [T]
CONES = ecken(9, 8, 80, 40)

def zug(R0, R1, wer, ball, mit=None):
    # die ganze Gruppe zieht von R0 nach R1, wer führt den Ball; mit = zweiter Ballführer
    ms = [dr(wer, ball, list(R1[wer]))]
    if mit: ms.append(dr(mit[0], mit[1], list(R1[mit[0]])))
    ms += [mv(k, list(p)) for k, p in R1.items() if k != wer and (not mit or k != mit[0])]
    return ms

u = {"title": "Die Raute wandert mit", "code": "UE-503", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Passspiel", "Zusammenspiel"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 8, "players_max": 20,
 "field_size": "40 x 20 m",
 "description": "Vierergruppen bilden eine Raute und ziehen gemeinsam über die ganze Länge des Feldes. Unterwegs läuft der Ball über alle vier, einer hinten, zwei außen, einer vorn. Am Ende dreht die Gruppe um, und es geht zurück. Die Raute bleibt dabei immer in Form.",
 "organisation": ["Aufbauen: Ein Feld von 40 mal 20 Metern, an den Ecken vier Hütchen.",
  "Verteilen: Vierergruppen, jede mit einem Ball, hier eine Gruppe in Neon und eine in Rot. Jede Gruppe stellt sich als Raute auf: einer hinten, zwei außen, einer vorn. Der Trainer steht mit Ersatzbällen an der Seitenlinie.",
  "Ablauf: Die Raute zieht im lockeren Tempo über die Länge. Der Ball geht vom Hinteren nach außen, nach vorn, zur anderen Seite und wieder nach hinten. Am Ende dreht die Gruppe um, der Vordere ist jetzt hinten.",
  "Wechsel: Nach jeder Länge tauschen die Positionen, damit jeder mal hinten, außen und vorn spielt. Jüngere: Raute größer, mehr Kontakte. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Abstand halten, die Raute bleibt in Form", "Flach in den Lauf passen, nicht hinter den Mann", "Offen anbieten, den Ball im Laufen mitnehmen", "Kopf hoch, wo steht der Nächste?"],
 "materials": ["4 Hütchen", "1 Ball pro Vierergruppe", "Ersatzbälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Die Raute wandert mit. Vier Spieler bilden eine Raute, ziehen gemeinsam über das Feld und lassen den Ball dabei über alle vier laufen.",
 "board": {"lines": [rect(9, 8, 80, 40)], "goals": [], "cones": CONES, "players": SP,
  "balls": [B("b1", *F(N[0]["n2"])), B("b6", *F(R[0]["r6"]))] + ERSATZ,
  "steps": [
   S("Zwei Rauten, der Hintere startet",
     "Hier siehst du zwei Vierergruppen, es dürfen gern mehr sein. Jede steht als Raute, einer hinten, zwei außen, einer vorn. Alle ziehen los, und der Hintere spielt nach außen.",
     *zug(N[0], N[1], "n2", "b1"), ps("b1", F(N[1]["n3"]), after=True),
     *zug(R[0], R[1], "r6", "b6"), ps("b6", F(R[1]["r7"]), after=True)),
   S("Von außen nach vorn",
     "Die Raute bleibt in Form. Der Außenspieler nimmt den Ball im Laufen mit und spielt nach vorn auf die Spitze.",
     *zug(N[1], N[2], "n3", "b1"), ps("b1", F(N[2]["n4"]), after=True),
     *zug(R[1], R[2], "r7", "b6"), ps("b6", F(R[2]["r8"]), after=True)),
   S("Über die andere Seite",
     "Jetzt geht's über die andere Seite. Die Spitze legt schräg zurück auf den zweiten Außenspieler.",
     *zug(N[2], N[3], "n4", "b1"), ps("b1", F(N[3]["n5"]), after=True),
     *zug(R[2], R[3], "r8", "b6"), ps("b6", F(R[3]["r9"]), after=True)),
   S("Am Ende drehen sie um",
     "Die Neon-Raute ist am Ende. Sie dreht um, der Vordere ist jetzt hinten, und es geht zurück. Bei den Roten läuft der Ball weiter zum Hinteren. Ziel: Der Ball war bei allen vier, und die Raute ist nie auseinandergefallen.",
     *zug(N[3], N[4], "n5", "b1"), ps("b1", F(N[4]["n2"]), after=True),
     *zug(R[3], R[4], "r9", "b6"), ps("b6", F(R[4]["r6"]), after=True))],
  "dims": dims(9, 89, 8, 48, "40 m", "20 m", rx=95)},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Jede Raute spielt mit zwei Bällen.",
    "Zwei Bälle pro Raute",
    "Der Hintere und der Vordere haben je einen Ball. Beide spielen gleichzeitig nach außen, dann geht es weiter über Kreuz. Keiner darf zwei Bälle auf einmal bekommen, darum immer schauen, wo beide Bälle sind.",
    [], [B("b1", *F(N[0]["n2"])), B("b2", *F(N[0]["n4"])), B("b6", *F(R[0]["r6"])), B("b8", *F(R[0]["r8"]))] + ERSATZ,
    [S("Hinten und vorn spielen nach außen",
       "Jetzt hat jede Raute zwei Bälle. Der Hintere und der Vordere führen den Ball und spielen fast gleichzeitig nach außen.",
       *zug(N[0], N[1], "n2", "b1", mit=("n4", "b2")), ps("b1", F(N[1]["n3"]), after=True), ps("b2", F(N[1]["n5"]), after=True),
       *zug(R[0], R[1], "r6", "b6", mit=("r8", "b8")), ps("b6", F(R[1]["r7"]), after=True), ps("b8", F(R[1]["r9"]), after=True)),
     S("Außen spielen nach vorn und hinten",
       "Die Außenspieler nehmen mit. Der eine spielt nach vorn, der andere nach hinten, und die Raute zieht weiter.",
       *zug(N[1], N[2], "n3", "b1", mit=("n5", "b2")), ps("b1", F(N[2]["n4"]), after=True), ps("b2", F(N[2]["n2"]), after=True),
       *zug(R[1], R[2], "r7", "b6", mit=("r9", "b8")), ps("b6", F(R[2]["r8"]), after=True), ps("b8", F(R[2]["r6"]), after=True))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Alles wird direkt gespielt. Und auf Zuruf wird aus der Raute ein Quadrat.",
    "Direkt, auf Zuruf Quadrat",
    "Der Ball läuft direkt über alle vier, ohne Annahme. Ruft der Trainer Quadrat, verschieben sich alle, bis zwei hinten und zwei vorn stehen. Aus der Raute wird ein Quadrat. Der Ball läuft sofort weiter, jetzt an den Seiten des Quadrats entlang.",
    [], [],
    [S("Direkt über alle vier",
       "Die Raute zieht los, und der Ball läuft direkt über alle vier. Außen, vorn, andere Seite, ohne Annahme.",
       *zug(N[0], N[1], "n2", "b1"), ps("b1", F(N[1]["n3"]), after=True), ps("b1", F(N[1]["n4"]), after=True), ps("b1", F(N[1]["n5"]), after=True),
       *zug(R[0], R[1], "r6", "b6"), ps("b6", F(R[1]["r7"]), after=True), ps("b6", F(R[1]["r8"]), after=True), ps("b6", F(R[1]["r9"]), after=True)),
     S("Zuruf: aus der Raute wird ein Quadrat",
       "Der Trainer ruft Quadrat. Alle verschieben sich, bis zwei hinten und zwei vorn stehen. Der Ball läuft direkt weiter, an den Seiten entlang.",
       mv("n2", [50, 10]), mv("n3", [64, 10]), mv("n4", [64, 26]), ps("b1", F((50, 10)), after=True), ps("b1", F((64, 10)), after=True),
       mv("r6", [27, 30]), mv("r7", [41, 30]), mv("r8", [41, 46]), ps("b6", F((27, 30)), after=True), ps("b6", F((41, 30)), after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
