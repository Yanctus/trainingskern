import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung nach Normans Beschreibung, keine Vorlage), Stand 10.12.2026. Alle Altersstufen.
# LANGES FELD QUER: 30 x 20 m auf x 10-88, y 4-51 (2,6 bzw. 2,35 Einheiten je Meter). Trainer unten an der Seitenlinie.
# Zwei Dreiergruppen: Neon (2-4) zieht in der oberen Hälfte nach rechts, Blau (5-7) in der unteren nach links
# (Blau = Neon gedreht um die Feldmitte). Wer passt, läuft auf einen neuen Platz (neue Spitze des Dreiecks).
# Fassungen: passiver Störer (Rot 12) für beide Gruppen; dann direkt spielen, der Störer fängt ab
# (Annahme: Wer den abgefangenen Pass gespielt hat, tauscht mit dem Störer). Kein Sichtkegel.
AGES = ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"]
ALT = ["U9-U11", "U12-U14", "U15-U17", "U18+"]
T = P("T", "c", 44, 55.3, "T")
ERSATZ = [B("s1", 47.5, 55.8), B("s2", 50, 55.8)]
def M(x, y): return (98 - x, 55 - y)          # Gruppe Blau: um die Feldmitte gedreht
NEON = {"n2": (16, 7), "n3": (28, 15), "n4": (17, 23)}
BLAU = {"d5": "n2", "d6": "n3", "d7": "n4"}
def pos(neon):
    d = dict(neon)
    for b, n in BLAU.items():
        d[b] = M(*neon[n])
    return d
def sp(extra=None):
    d = pos(NEON)
    out = [P(i, "a" if i[0] == "n" else "d", x, y, i[1:]) for i, (x, y) in d.items()]
    if extra:
        out += [P(i, "b", x, y, i[1:]) for i, (x, y) in extra.items()]
    return out + [T]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def beide(*paare):
    """Bewegungen für Neon (Ball b1) und gleichzeitig gedreht für Blau (Ball b2)."""
    out, blau = [], []
    nb = {"n2": "d5", "n3": "d6", "n4": "d7"}
    for art, who, to, k in paare:
        if art == "ps":
            out.append(ps("b1", fu(*to), **k)); blau.append(ps("b2", fu(*M(*to)), **k))
        else:
            out.append(mv(who, list(to), **k)); blau.append(mv(nb[who], list(M(*to)), **k))
    if blau and "after" in blau[0]:
        blau[0] = dict(blau[0]); del blau[0]["after"]
    return out + blau
LINES = [rect(10, 4, 78, 47)]
CONES = ecken(10, 4, 78, 47)
BAELLE = [B("b1", *fu(16, 7)), B("b2", *fu(*M(16, 7)))] + ERSATZ

u = {"title": "Das Dreieck zieht mit", "code": "UE-511", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Zusammenspiel", "Passspiel"], "age_groups": AGES, "altersbereiche": ALT,
 "duration_minutes": 15, "players_min": 6, "players_max": 18, "field_size": "30 x 20 m",
 "description": "Dreiergruppen ziehen mit dem Ball über die ganze Länge des Felds. Wer passt, läuft sofort auf einen neuen Platz, damit wieder ein Dreieck entsteht. Am Ende dreht die Gruppe um und kommt zurück. Das bringt alle in Bewegung und schult das Freilaufen nach dem Pass.",
 "organisation": ["Aufbauen: Ein Feld von 30 mal 20 Metern, vier Hütchen an den Ecken.",
  "Verteilen: Dreiergruppen mit je einem Ball, hier eine Gruppe in Neon und eine in Blau. Die Gruppen ziehen in verschiedene Richtungen und kommen sich nicht in die Quere. Der Trainer steht mit Ersatzbällen am Rand. Hier siehst du zwei Gruppen, bis zu sechs sind möglich.",
  "Ablauf: Flach zum Partner passen und sofort auf einen neuen Platz laufen, sodass wieder ein Dreieck steht. Der Ball geht über alle drei. Am Ende dreht die Gruppe um und zieht zurück.",
  "Wertung/Wechsel: Ziel ist ein sauberes Dreieck bei jedem Pass. Nach zwei Minuten eine Minute locker, dann neue Gruppen. Jüngere: langsamer und mit mehr Kontakten. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Nach dem Pass sofort auf einen neuen Platz", "Nie drei auf einer Linie", "Flach in den Fuß des Partners", "Offen stehen und mit dem ersten Kontakt nach vorn"],
 "materials": ["4 Hütchen", "1 Ball pro Gruppe", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Das Dreieck zieht mit. Dreiergruppen ziehen mit Pässen übers Feld und halten dabei immer ein Dreieck. Hier siehst du zwei Gruppen, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "goals": [], "cones": CONES, "players": sp(), "balls": BAELLE,
  "steps": [
   S("Pass, dann neuer Platz", "Jede Dreiergruppe hat einen Ball. Der Erste spielt zum Partner und läuft sofort nach vorn auf einen neuen Platz. Schon steht wieder ein Dreieck.",
     *beide(("ps", None, (28, 15), {}), ("mv", "n2", (40, 7), {"delay": 0.3}), ("mv", "n4", (36, 23), {"delay": 0.3}))),
   S("Wieder ein Dreieck", "Der Ball geht weiter nach vorn. Wer gespielt hat, sucht sich die neue Spitze. So zieht das Dreieck übers Feld.",
     *beide(("ps", None, (40, 7), {}), ("mv", "n3", (52, 15), {"delay": 0.3}))),
   S("Der Ball geht über alle drei", "Jeder ist mal dran. Die zweite Gruppe macht genau dasselbe, nur in die andere Richtung.",
     *beide(("ps", None, (52, 15), {}), ("mv", "n2", (64, 7), {"delay": 0.3}), ("mv", "n4", (62, 24), {"delay": 0.3}))),
   S("Am Ende umdrehen", "Noch ein Pass, dann ist das Ende erreicht. Die Gruppe dreht um und zieht genauso zurück. Das Ziel bleibt ein sauberes Dreieck bei jedem Pass, und nach zwei Minuten gibt's neue Gruppen.",
     *beide(("ps", None, (62, 24), {}), ("mv", "n3", (75, 15), {"delay": 0.3}), ("mv", "n2", (72, 7), {"delay": 0.5})))],
  "dims": dims(10, 88, 4, 51, "30 m", "20 m")},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Ein Störer läuft zwischen zwei Gruppen mit.", "Ein Störer für zwei Gruppen",
    "Ein Spieler aus Team Rot läuft passiv mit und stellt Passwege zu, ohne den Ball zu spielen. Er wechselt immer wieder zwischen zwei Gruppen. Die Gruppe sucht den freien Weg, und das Dreieck dreht sich dabei.",
    sp({"r12": (49, 27.5)}), BAELLE,
    [S("Störer stellt zu, Pass ins Freie", "Der Störer läuft passiv mit und stellt einen Passweg zu. Also geht der Ball zum anderen Partner, und das Dreieck dreht sich.",
       mv("r12", [23, 12]), ps("b1", fu(17, 23), after=True), mv("n2", [38, 5], delay=0.9), mv("n3", [32, 17], delay=1.0)),
     S("Wechsel zur zweiten Gruppe", "Dann wechselt der Störer zur zweiten Gruppe. Auch dort sucht der Ballführende den freien Partner.",
       mv("r12", [26, 28]), mv("r12", [60, 30], after=True), mv("r12", [66, 48], after=True), mv("r12", [75, 46], after=True),
       ps("b2", fu(*M(17, 23)), after=True), mv("d5", [64, 50], delay=0.3, after=True))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Alles direkt, und der Störer darf abfangen.", "Direkt, Störer fängt ab",
    "Jetzt wird direkt gespielt, ohne Annahme. Der Störer darf Pässe abfangen. Wer den abgefangenen Pass gespielt hat, tauscht mit ihm und ist der neue Störer.",
    sp({"r12": (49, 27.5)}), BAELLE,
    [S("Direkt weiterspielen", "Pass, und direkt weiter. Die Gruppe hält das Tempo hoch, und wer gespielt hat, läuft sofort nach vorn.",
       ps("b1", fu(28, 15)), ps("b1", fu(17, 23), after=True), mv("n2", [40, 7], delay=0.3), mv("n3", [42, 19], delay=1.0),
       mv("r12", [36, 22], delay=0.6)),
     S("Abgefangen, dann tauschen", "Der Pass nach vorn ist zu langsam. Der Störer läuft dazwischen und fängt ab. Jetzt tauscht er mit dem Passgeber.",
       mv("r12", [32, 21.5]), ps("b1", fu(32, 21.5), delay=0.3))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
