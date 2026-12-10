import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# WU-51 (U18+, Woche 14), Aufwärmen. 20 x 20 Yards = 18 x 18 m, acht Hütchen (Ecken und Seitenmitten), acht Spieler in zwei
# Gruppen zu viert. Feld x 26-74, y 4-52, Ausrichtung wie im PDF (Gruppe 11/10/9/8 oben und rechts, Gruppe 7/6/4/2 unten und
# links, punktsymmetrisch). Nummern wie im PDF. Alle Spieler Team Neon (die Presser gehören zur Gruppe und wechseln die Rolle).
# Abweichungen: Der Trainer steht links neben dem Feld statt in der Mitte (dort laufen die Wege). Hütchen-Farben: Ecken orange,
# Seitenmitten neon (im PDF rot, gelb und blau). Der Ton sagt „erst eine Gruppe, dann beide gleichzeitig“: Grundform zeigt eine
# Gruppe, die Steigerung beide gleichzeitig (Gruppe zwei per Punktspiegelung gebaut). Die Rollen-Rotation nach dem Dribbling
# ist im Original nicht genau beschrieben: im Text nur „jeder kommt in jede Rolle“.
# Ablauf nach PDF-Teil 1-3 und Video: Pass steil an der Seite hoch, erster Presser, Doppelpass außen vorbei; zweiter Presser
# von der anderen Ecke, Doppelpass mit dem nachrückenden Passgeber; Ablage auf den zweiten Presser, Doppelpass innen um den
# Passgeber, der jetzt presst; Dribbling zur Startstation auf der anderen Seite.
# Sichtkegel: Text und Video „scan to read the angle of the press“ (im Video beim Ballführenden eingezeichnet): der Zehner
# schaut zum Presser und schwenkt auf den Partner, dem er ablegt (Grundform Schritt 2, Coaching-Punkt Schritt 2; in der
# Steigerung auch der Sechser). Coaching-Punkt (Presser kommt an der Linie, also innen vorbei) aus dem Sinn ergänzt.
# Kein Zweikampf (passive Presser). Keine Dublette (UE-073 Viereck mit einem Presser, UE-090 innere und äußere Stationen).
FX0, FX1, FY0, FY1 = 26, 74, 4, 52
T = P("T", "c", 14, 40, "T")  # links neben dem Feld
ERSATZ = [B("s1", 17.5, 40.5), B("s2", 10.5, 40.5)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + [C(50, FY0, "neon"), C(50, FY1, "neon"), C(FX0, 28, "neon"), C(FX1, 28, "neon")]
DIMS = dims(FX0, FX1, FY0, FY1, "18 m", "18 m")
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]  # Ball am Fuß bzw. Pass zum Spieler
GA = {"n11": (75.5, 25), "n10": (75.5, 7), "n9": (53, 5.5), "n8": (27.5, 6.5)}
def spiegel(x, y): return (round(100 - x, 1), round(56 - y, 1))  # Punktspiegelung an der Feldmitte (50, 28)
IDB = {"n11": "n7", "n10": "n6", "n9": "n4", "n8": "n2", "b1": "b2"}
GB = {IDB[i]: spiegel(*p) for i, p in GA.items()}
def sp(*gruppen):
    return [P(i, "a", x, y, i[1:]) for g in gruppen for i, (x, y) in g.items()] + [T]

def ablauf(ident=True):
    # Liefert die Bewegungen der fünf Grundform-Schritte für eine Gruppe (ident=True: Gruppe oben, sonst gespiegelt)
    tr = (lambda x, y: (x, y)) if ident else spiegel
    w = (lambda i: i) if ident else (lambda i: IDB[i])
    p = lambda x, y: list(tr(x, y))
    f = lambda x, y: fu(*tr(x, y))
    b = w("b1")
    return [
     [ps(b, f(75.5, 7), delay=1.0), mv(w("n9"), p(68.5, 9.5), delay=4.4), mv(w("n11"), p(68, 19), delay=7.4)],
     [bl(w("n10"), f(68, 19), von=p(68.5, 9.5), dauer=1.3, delay=0.4), ps(b, f(68, 19), after=True),
      mv(w("n10"), p(69, 3.5), after=True), mv(w("n10"), p(59, 6), after=True), ps(b, f(59, 6), after=True)],
     [mv(w("n8"), p(51, 9.5), delay=0.8), mv(w("n11"), p(48, 19), delay=3.0), ps(b, f(48, 19), delay=5.4),
      mv(w("n10"), p(51, 3.5), after=True), mv(w("n10"), p(43, 6), after=True), ps(b, f(43, 6), after=True)],
     [mv(w("n11"), p(45, 12), delay=2.2), ps(b, f(51, 9.5), delay=5.2),
      mv(w("n10"), p(38, 14), after=True), mv(w("n10"), p(44, 25), after=True), ps(b, f(44, 25), after=True)],
     [dr(w("n10"), b, p(24.5, 31), delay=1.0)]]
A = ablauf()
B2 = ablauf(False)

u = {"title": "Drei Doppelpässe, drei Presser", "code": "UE-445", "kind": "Übungsform",
 "focuses": ["Passspiel", "Zusammenspiel", "Erwärmung"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 10, "players_min": 4, "players_max": 8,
 "field_size": "18 x 18 m",
 "description": "Ein Aufwärmen mit Ball zum Thema Pressing. Acht Spieler stehen an acht Hütchen eines Quadrats und arbeiten in zwei Gruppen zu viert. Der Mann am Ball spielt drei Doppelpässe hintereinander, jedes Mal um einen anderen Presser herum, der nur halb anläuft. Danach dribbelt er zur Station auf der anderen Seite, und die nächste Runde läuft in die andere Richtung.",
 "organisation": ["Aufbauen: Ein Quadrat von 18 mal 18 Metern. Je ein Hütchen an den vier Ecken und in der Mitte jeder Seite, das sind acht Stationen.",
  "Verteilen: An jeder Station steht ein Spieler, zwei Gruppen zu viert. Eine Gruppe arbeitet oben und rechts, die andere unten und links. Die Passgeber in der Mitte der beiden Seiten haben je einen Ball. Der Trainer steht mit Ersatzbällen neben dem Feld.",
  "Ablauf: Der Passgeber spielt steil auf den Mann an der Ecke, und der erste Presser läuft an. Doppelpass um ihn herum. Dann kommt der zweite Presser, wieder Doppelpass. Zum Schluss presst der Passgeber selbst, der Ballführende legt auf den zweiten Presser ab und geht innen vorbei. Danach dribbelt er zur Station auf der anderen Seite.",
  "Wechsel: Die Presser laufen nur halb an und nehmen den Ball nicht weg. Erst arbeitet eine Gruppe allein, bis der Ablauf sitzt, dann beide gleichzeitig in entgegengesetzter Richtung. Von Runde zu Runde wechseln die Rollen."],
 "organisation_show": ORG,
 "coaching_points": ["Kopf hoch, woher kommt der Presser?", "Beim Pressen scharf antreten", "Sofort umschalten vom Presser zum Passgeber", "Pass genau in den Lauf, laut ansagen"],
 "materials": ["8 Hütchen", "Mehrere Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Drei Doppelpässe, drei Presser. Ein Aufwärmen mit Ball. Acht Spieler an acht Hütchen, zwei Gruppen zu viert. Hier siehst du erst eine Gruppe. Wer presst, läuft nur halb an, und der Mann am Ball spielt sich mit Doppelpässen frei.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(GA), "balls": [B("b1", *fu(*GA["n11"]))] + ERSATZ, "dims": DIMS,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Steil auf den Zehner, erster Presser", "Der Passgeber an der Seite spielt steil hoch auf den Zehner an der Ecke. Sobald der Ball rollt, läuft der erste Presser an. Der Passgeber rückt nach innen.", *A[0]),
   S("Kopf hoch, Doppelpass außen vorbei", "Der Zehner schaut kurz, von wo der Druck kommt. Dann legt er ab und geht außen am Presser vorbei. Der Ball kommt zurück in den Lauf.", *A[1]),
   S("Zweiter Presser, zweiter Doppelpass", "Da kommt schon der zweite Presser von der anderen Ecke. Der Passgeber geht mit und bietet sich innen an. Ablegen, vorbei, und wieder kommt der Ball zurück.", *A[2]),
   S("Rollentausch, Doppelpass innen vorbei", "Jetzt wird der Passgeber zum Presser und läuft den Zehner an. Der legt quer auf den zweiten Presser und geht innen vorbei. Steil in den Lauf, und er ist durch.", *A[3]),
   S("Dribbling, nächste Runde", "Der Zehner dribbelt hinüber zur Station auf der anderen Seite. Von dort startet die nächste Runde, jetzt in die andere Richtung, und jeder kommt mal in jede Rolle.", *A[4])]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Kopf hoch und lesen, aus welchem Winkel der Presser kommt.", "Winkel lesen, innen vorbei",
    "Der Presser kommt nicht jedes Mal gleich. Läuft er von innen an, geht der Weg außen an ihm vorbei. Kommt er an der Linie entlang, ist außen zu, und es geht innen vorbei. Der Mann am Ball schaut vor der Ablage hin und entscheidet dann, auf welcher Seite er startet.",
    sp(GA), [B("b1", *fu(*GA["n11"]))] + ERSATZ,
    [S("Der Presser kommt an der Linie", "Gleicher Start, aber der erste Presser läuft diesmal an der Linie entlang an. Damit ist der Weg außen zu. Der Passgeber rückt wieder nach innen.",
       ps("b1", fu(75.5, 7), delay=0.8), mv("n9", [68.5, 5], delay=2.6), mv("n11", [68, 19], delay=6.0)),
     S("Winkel gelesen, innen vorbei", "Der Zehner schaut, wie der Presser kommt. Außen ist zu, also legt er ab und geht innen vorbei. Der Ball kommt in den Lauf, und er ist durch.",
       bl("n10", fu(68, 19), von=[68.5, 5], dauer=1.3, delay=0.4), ps("b1", fu(68, 19), after=True),
       mv("n10", [71, 13], after=True), mv("n10", [61, 12], after=True), ps("b1", fu(61, 12), after=True))]),
  V("Steigerung", "Und jetzt die Steigerung: Beide Gruppen laufen gleichzeitig, in entgegengesetzter Richtung.", "Beide Gruppen gleichzeitig",
    "Sitzt der Ablauf, starten beide Gruppen zur selben Zeit. Die eine arbeitet oben, die andere unten, und in der Mitte wird es eng. Jetzt heißt es noch mehr schauen und reden. Das Tempo steigt, und wer presst, tritt scharf an.",
    sp(GA, GB), [B("b1", *fu(*GA["n11"])), B("b2", *fu(*GB["n7"]))] + ERSATZ,
    [S("Beide steil, beide Presser laufen an", "Oben spielt der Passgeber steil auf den Zehner, unten der andere Passgeber auf den Sechser. Gleichzeitig laufen beide ersten Presser an, und die Passgeber rücken nach innen.", *(A[0] + B2[0])),
     S("Doppelpass um den ersten Presser", "Zehner und Sechser schauen kurz, legen ab und gehen außen vorbei. Beide Bälle kommen zurück in den Lauf.", *(A[1] + B2[1])),
     S("Zweiter Presser, zweiter Doppelpass", "Die zweiten Presser kommen von der anderen Ecke. Die Passgeber gehen mit und bieten sich innen an. Ablegen, vorbei, und der Ball kommt wieder zurück.", *(A[2] + B2[2])),
     S("Rollentausch, dritter Doppelpass", "Jetzt pressen die Passgeber. Zehner und Sechser legen quer auf den zweiten Presser und gehen innen vorbei. In der Mitte wird's eng, also Kopf hoch und laut sein.", *(A[3] + B2[3])),
     S("Dribbling, nächste Runde", "Beide dribbeln hinüber zur freien Station auf der anderen Seite. Von dort beginnt die nächste Runde, wieder in die andere Richtung.", *(A[4] + B2[4]))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
