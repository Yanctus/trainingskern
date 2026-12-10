import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung nach Normans Beschreibung, keine Vorlage), Stand 10.12.2026. Alle Altersstufen.
# Drei Paare nebeneinander (Neon 2-4 unten, Rot 12-14 oben), 2,5 Einheiten je Meter: Abstand 8 m = 20 Einheiten.
# Vor jedem Spieler ein Hütchentor (2 m = 5 Einheiten breit, 1,4 m vor ihm). Der Abstand wächst, indem beide hinter
# ihrem Tor zwei Meter zurückgehen (die Tore bleiben stehen). Kein Feld, nur die Maßlinie für den Startabstand.
# Wertung: jeder zählt seine Treffer (Annahme). Kein Sichtkegel.
AGES = ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"]
ALT = ["U9-U11", "U12-U14", "U15-U17", "U18+"]
T = P("T", "c", 12, 31, "T")
ERSATZ = [B("s1", 9.5, 35.5), B("s2", 12.5, 36.5)]
XS = [30, 50, 70]
YN, YR = 41, 21                # 8 m
YN2, YR2 = 46, 16              # 12 m
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sp(yn=YN, yr=YR):
    return ([P(f"n{i + 2}", "a", x, yn, str(i + 2)) for i, x in enumerate(XS)]
            + [P(f"r{i + 12}", "b", x, yr, str(i + 12)) for i, x in enumerate(XS)] + [T])
def baelle(y):
    return [B(f"b{i + 1}", *fu(x, y)) for i, x in enumerate(XS)] + ERSATZ
CONES = [C(x + d, y) for x in XS for y in (YN - 3.5, YR + 3.5) for d in (-2.5, 2.5)]
DIMS = [{"x1": 82, "y1": YR, "x2": 82, "y2": YN, "text": "8 m"}]
def direkt():
    out = []
    for i, x in enumerate(XS):
        out += [ps(f"b{i + 1}", fu(x, YR), delay=round(0.15 * i, 2) or None), ps(f"b{i + 1}", fu(x, YN), after=True)]
    return out
def schuss(yz, **k):
    return [ps(f"b{i + 1}", fu(x, yz), delay=round(0.15 * i, 2) or None) for i, x in enumerate(XS)]

u = {"title": "Einschießen durchs Partnertor", "code": "UE-513", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Torschuss", "Passspiel"], "age_groups": AGES, "altersbereiche": ALT,
 "duration_minutes": 15, "players_min": 4, "players_max": 20, "field_size": "Paare, 8 bis 16 m Abstand",
 "description": "Ein Einschießen in Paaren. Jeder steht hinter einem kleinen Hütchentor und schießt flach durch das Tor seines Partners. Alle zwei Minuten wächst der Abstand, von acht über zwölf auf sechzehn Meter. Jeder Treffer gibt einen Punkt.",
 "organisation": ["Aufbauen: Für jedes Paar zwei Hütchentore, je zwei Meter breit. Die Tore stehen sich gegenüber, zuerst mit acht Metern Abstand zwischen den Partnern.",
  "Verteilen: Paare mit einem Ball, jeder steht hinter seinem Tor. Hier siehst du drei Paare, Team Neon gegen Team Rot, es dürfen gern mehr sein. Der Trainer steht mit Ersatzbällen am Rand.",
  "Ablauf: Flach und genau durch das Tor des Partners schießen. Der nimmt hinter seinem Tor an und schießt zurück. Alle zwei Minuten gehen beide zwei Meter zurück: acht, zwölf, sechzehn Meter.",
  "Wertung/Wechsel: Jeder Treffer gibt einen Punkt, jeder zählt für sich. Nach sechs Minuten neue Paare. Jüngere: bei acht und zwölf Metern bleiben. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Standbein neben den Ball, Fußspitze zeigt aufs Tor", "Flach schießen, Oberkörper über dem Ball", "Sauber annehmen, dann zurück", "Bei mehr Abstand härter, aber genau bleiben"],
 "materials": ["4 Hütchen pro Paar", "1 Ball pro Paar"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Einschießen durchs Partnertor. Paare schießen sich flach durch kleine Hütchentore den Ball zu, und alle zwei Minuten wird der Abstand größer. Hier siehst du drei Paare, es dürfen gern mehr sein.",
 "board": {"lines": [], "goals": [], "cones": CONES, "players": sp(), "balls": baelle(YN),
  "steps": [
   S("Flach durchs Tor des Partners", "Die Paare stehen sich gegenüber, vor jedem ein kleines Hütchentor. Team Neon schießt flach und genau durch das Tor des Partners.",
     *schuss(YR)),
   S("Annehmen und zurück", "Der Partner nimmt hinter seinem Tor an und schießt gleich zurück. Wieder flach und genau, diesmal durchs Tor von Neon.",
     *schuss(YN)),
   S("Daneben, kein Punkt", "Ein Schuss geht neben das Tor, da gibt's nichts. Der Partner holt den Ball, und weiter geht's.",
     ps("b1", fu(30, YR)), ps("b2", fu(50, YR), delay=0.15), ps("b3", [58, 16], delay=0.3), mv("r14", [58.4, 15.4], after=True)),
   S("Nach zwei Minuten weiter weg", "Nach zwei Minuten geht jeder zwei Meter zurück, aus acht werden zwölf Meter, später sechzehn. Jeder Treffer gibt einen Punkt, und wer am Ende die meisten hat, gewinnt.",
     mv("n2", [30, YN2]), mv("n3", [50, YN2]), mv("n4", [70, YN2]),
     dr("r12", "b1", [30, YR2]), dr("r13", "b2", [50, YR2]), dr("r14", "b3", [70, YR2]))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Geschossen wird mit dem Spann statt mit der Innenseite.", "Mit dem Spann",
    "Jetzt wird mit dem Spann geschossen, die Fußspitze zeigt nach unten. So wird der Ball härter, muss aber flach und genau bleiben. Am besten auf zwölf oder sechzehn Metern.",
    sp(YN2, YR2), baelle(YN2),
    [S("Spannstoß durchs Tor", "Auf zwölf Metern geht's mit dem Spann. Fußspitze runter, Standbein neben den Ball, und flach durchs Tor des Partners.",
       *schuss(YR2)),
     S("Annehmen, Spannstoß zurück", "Der Partner nimmt an und antwortet genauso mit dem Spann. Jeder Treffer gibt einen Punkt.",
       *schuss(YN2))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Der Ball geht direkt zurück, ohne Annahme.", "Direkt zurück",
    "Wer den Ball bekommt, schießt ihn direkt zurück, ohne ihn vorher anzunehmen. Das verlangt einen sauberen ersten Kontakt und schnelle Füße. Wer nicht durchs Tor trifft, holt den Ball selbst.",
    sp(), baelle(YN),
    [S("Schuss und direkt zurück", "Neon schießt, und der Partner spielt direkt zurück. Kein Stoppen, ein Kontakt.",
       *direkt()),
     S("Wieder direkt", "Und gleich wieder. Der Ball fliegt hin und her, jeder Treffer gibt einen Punkt.",
       *direkt())])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
