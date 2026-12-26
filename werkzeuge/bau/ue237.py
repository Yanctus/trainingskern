import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# WU-34 (U12-U14, Woche 38 Phase 4): Pass and Press Activation. Neu gezeichnet am 26.12.2026 (Norman: Bild passt nicht zum Text).
# 14 x 14 m = Feld x 25-75, y 5-55 (3,57 Einheiten je Meter), Viereck 5 x 5 m (x 41-59, y 21-39) als farbige Zone, Steigerung 8 x 8 m.
# Ablauf wie im Video 0:10 bis 0:14: Pass nach oben und hinterher, Pass durchs Viereck, der Passgeber presst IM Viereck bis zur
# Kante, Mitnahme außen links am Viereck vorbei, Pass quer DURCH das Viereck, Doppelpass in der Mitte, alle eine Station weiter.
# Die Sprechtexte sind unverändert (Aufnahmen bleiben gültig). Zeiten: nach einem Blick (0,9 s) startet der Lauf des Passgebers erst
# nach dem Abspiel (delay > 0,9); der Rückpass im Doppelpass kommt mit after, sonst überholt er den ersten Pass.
T = P("T", "c", 15, 10, "T")
OR, O, U, R = (68, 16), (50, 12), (50, 47), (72, 33)  # Stationen: oben rechts, oben, unten, rechts
def sp(pos): return [P(i, "a", x, y, i[1:]) for i, (x, y) in pos.items()] + [T]
POS = {"n10": OR, "n9": O, "n8": U, "n7": R}
ERSATZ = [B("s1", 16.6, 13.5), B("s2", 13, 13.5)]
FELD = rect(25, 5, 50, 50)
def zone(x, y, w, h): return {"type": "zone", "x": x, "y": y, "w": w, "h": h}
KLEIN = zone(41, 21, 18, 18)  # bleibt in der Steigerung sichtbar (die Bühne zeigt die Linien der Grundform immer)
def masse(x1, x2, y, text): return dims(25, 75, 5, 55, "14 m", "14 m", rx=83) + [{"x1": x1, "y1": y, "x2": x2, "y2": y, "text": text}]
POS2 = {"n7": (30, 12), "n10": (50, 8.5), "n9": (50, 51), "n8": (28.5, 30)}
CONES2 = [dict(c, id="h%d" % (i + 1)) for i, c in enumerate(ecken(35.7, 15.7, 28.6, 28.6))]
MIT = [dr("n8", "b1", [38, 43]), dr("n8", "b1", [34, 32], after=True)]  # außen links am Viereck vorbei

u = {"title": "Passen und pressen im Viereck", "code": "UE-237", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Passspiel", "Ballannahme"], "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend"],
 "altersbereiche": ["U12-U14"], "duration_minutes": 10, "players_min": 4, "players_max": 4, "field_size": "14 x 14 m",
 "description": "Ein Aufwärmen mit Pass und Pressing rund um ein kleines Viereck. Der Pass geht mitten durchs Viereck, und der Passgeber sprintet sofort hinterher und presst. Der Annehmende nimmt den Ball außen am Viereck vorbei mit, weg vom Druck, und spielt quer durchs Viereck weiter. Nach einem Doppelpass in der Mitte geht es von vorn los, und jeder ist eine Station weiter.",
 "organisation": ["Aufbauen: Ein Feld von 14 mal 14 Metern, in der Mitte ein Viereck von 5 mal 5 Metern aus vier Hütchen.",
  "Verteilen: Vier Spieler stehen außen ums Viereck: einer oben rechts mit Ball, einer oben, einer unten und einer rechts. Weitere Gruppen bekommen ein eigenes Feld. Der Trainer steht links mit Bällen.",
  "Ablauf: Von oben rechts kommt der Pass nach oben. Der Spieler oben spielt direkt durchs Viereck nach unten, sprintet hinterher und presst im Viereck. Unten den Ball außen am Viereck vorbei mitnehmen und quer durchs Viereck nach rechts passen. Danach in die Mitte laufen und mit dem Spieler rechts einen Doppelpass spielen.",
  "Wechsel: Jeder rückt eine Station weiter: von oben rechts nach oben, von oben nach unten, von unten über die Mitte nach rechts und von rechts nach oben rechts. Dort startet die nächste Runde."],
 "organisation_show": ORG,
 "coaching_points": ["Den ersten Kontakt weg vom pressenden Spieler mitnehmen", "Nach dem Pass schnell hinterher und echten Druck machen", "Genau und mit dem richtigen Tempo passen", "Mit links und rechts passen und dabei laut rufen"],
 "materials": ["4 Hütchen", "Viele Bälle"],
 "access": "abo", "hidden": False,
 "say_intro": "Passen und pressen im Viereck. Vier Spieler passen um ein kleines Viereck, und nach dem Pass wird sofort gepresst.",
 "board": {"lines": [FELD, KLEIN], "cones": ecken(41, 21, 18, 18), "players": sp(POS), "balls": [B("b1", 67, 17.6)] + ERSATZ,
  "steps": [
   S("Pass nach oben", "Spieler zehn passt zu Spieler neun nach oben und läuft hinterher.",
     ps("b1", [50.8, 13.4]), mv("n10", [59, 11], delay=0.25)),
   S("Durch und pressen", "Spieler acht schaut schon, wo der Druck herkommt. Spieler neun spielt direkt durchs Viereck zu Spieler acht und sprintet sofort hinterher, um zu pressen.",
     bl("n8", [50, 28]), ps("b1", [50.4, 48.4], after=True), mv("n9", [50, 33], delay=1.1), mv("n10", list(O), delay=1.5)),
   S("Weg vom Druck", "Spieler acht nimmt den Ball nach außen mit, weg von Spieler neun. Dann passt er quer zu Spieler sieben.",
     *MIT, ps("b1", [70.8, 34.2], after=True, delay=0.1), mv("n9", [45, 37], delay=0.3)),
   S("Doppelpass", "Spieler acht läuft in die Mitte des Vierecks. Spieler sieben spielt ihn an, und Spieler acht legt direkt zurück. Spieler sieben läuft dabei nach oben rechts.",
     mv("n8", [50, 31]), ps("b1", [51.4, 32.2], delay=0.6), ps("b1", [67, 17.6], after=True, delay=0.25), mv("n7", list(OR), delay=0.75), mv("n9", list(U), delay=0.2)),
   S("Neu starten", "Jetzt ist jeder eine Station weiter. Spieler acht läuft nach rechts, und Spieler sieben startet die nächste Runde mit dem Pass nach oben zu Spieler zehn.",
     mv("n8", list(R)), ps("b1", [50.8, 13.4], after=True, delay=0.2))],
  "dims": masse(41, 59, 18.4, "5 × 5 m")},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Der erste Kontakt weg vom Druck.", "Weg vom Druck",
    "Wer den Ball bekommt, schaut vorher, woher der Druck kommt. Dann stellt er sich offen hin und nimmt den Ball mit dem ersten Kontakt zur Seite mit, weg vom pressenden Spieler. So hat er Zeit für den nächsten Pass.",
    sp(POS), [B("b1", 50.8, 13.4)] + ERSATZ,
    [S("Vorher schauen", "Spieler neun spielt durchs Viereck und presst sofort. Spieler acht schaut vorher, wo Spieler neun herkommt.",
       bl("n8", [50, 28]), ps("b1", [50.4, 48.4], after=True), mv("n9", [50, 33], delay=1.1)),
     S("Zur Seite mitnehmen", "Spieler acht nimmt den Ball mit dem ersten Kontakt nach links mit, weg von Spieler neun. Spieler neun kommt nicht mehr an den Ball.",
       *MIT, mv("n9", [45, 37], delay=0.3)),
     S("Quer weiter", "Jetzt hat Spieler acht Zeit und passt sauber quer zu Spieler sieben.",
       ps("b1", [70.8, 34.2]))]),
  V("Steigerung", "Und jetzt die Steigerung: Größeres Viereck, andere Richtung.", "Größer, andersherum",
    "Das Viereck wird größer (8 mal 8 Meter), und es geht in die andere Richtung, also über links. Der pressende Spieler muss jetzt weiter laufen und noch schneller hinterher sein.",
    sp(POS2), [B("b1", 31, 13.4)] + ERSATZ,
    [S("Pass nach oben", "Jetzt startet Spieler sieben oben links. Er passt zu Spieler zehn nach oben und läuft hinterher.",
       ps("b1", [49.2, 10]), mv("n7", [42, 9], delay=0.25)),
     S("Weiter pressen", "Spieler zehn spielt durchs große Viereck zu Spieler neun und sprintet den langen Weg hinterher.",
       ps("b1", [49.8, 52.4]), mv("n10", [50, 37], delay=0.2), mv("n7", [50, 8.5], delay=0.7)),
     S("Nach außen und quer", "Spieler neun nimmt den Ball nach rechts mit, weg vom Druck, und passt quer zu Spieler acht. Dann geht es mit dem Doppelpass weiter wie vorher.",
       dr("n9", "b1", [66.5, 48]), dr("n9", "b1", [70, 36], after=True), ps("b1", [29.8, 31.2], after=True, delay=0.1), mv("n10", [57, 41], delay=0.3))],
    lines=[FELD, KLEIN, zone(35.7, 15.7, 28.6, 28.6)], cones=CONES2, dims=masse(41, 59, 18.4, "5 × 5 m") + [{"x1": 35.7, "y1": 13, "x2": 64.3, "y2": 13, "text": "8 × 8 m"}])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
