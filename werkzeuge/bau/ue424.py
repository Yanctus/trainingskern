import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# PS-76 (U18+, Woche 3 Pre-Season). 30 x 35 Yards = 27 x 32 m (gerundet 25 x 30 m), in zwei Zonen geteilt.
# Ausrichtung wie im PDF: oben die Spielzone mit großem Tor und Torwart, unten der Zirkel (links Hütchen im Zickzack,
# an der Zonengrenze Stangen, rechts Ringe, unten die Erholungszone). Feld in der Breite gestreckt (x 21-77, y 5-53),
# damit sieben Figuren in der Spielzone den 3D-Abstand halten.
# VIER TEAMS, ABER NUR DREI FARBEN AUF DER TAFEL (wie ue420.py, ue354.py): Spielzone PDF pink 8, 9, 10 -> Team Neon,
# PDF navy 5, 6, 7 -> Team Rot (Nummern wie im PDF, schon eindeutig). Im Zirkel laufen im Original sechs Spieler (zwei Teams);
# gezeigt werden drei neutrale Figuren mit den PDF-Nummern 4, 3 und 2, der Rest steht im Text. Sie warten in der
# Erholungszone und starten einzeln nacheinander wie im Video (0:19-0:38). Torwart neutral.
# Stangen in einer geraden Reihe mit gleichem Abstand (im PDF paarweise versetzt), damit der Slalom klar zu sehen ist.
# Die Erholungszone (im PDF grau) ist ein gestricheltes Rechteck. Ein Trainer statt zwei, rechts an der Spielzone.
# Ablauf nach PDF, Ton und Video: drei Pässe in Folge = ein Punkt, nach fünf Pässen Abschluss erlaubt, Treffer = zwei Punkte.
# Passfolge in der Grundform frei gewählt, das Ende wie in der PDF-Skizze (Achter -> Neuner -> Zehner im Lauf -> Schuss).
# Annahmen: Nach einem Treffer bringt der Trainer den nächsten Ball zum anderen Team; erobert der Gegner den Ball, zählt er
# selbst (im Original offen). Zonenwechsel nach zwei bis vier Minuten (PDF; im Ton drei bis vier).
# Fassungen: PDF Key Coaching Point 1 (Kopf hoch, freien Mitspieler erkennen, fünfter Pass; Positionen nach der Skizze, für den
# 3D-Abstand auseinandergezogen) und Key Coaching Point 2 (im Zirkel Tempo, in der Erholungszone wirklich erholen).
# Sichtkegel: Text KCP 1 „Scan regularly“, im PDF und Video (0:44) beim Zehner eingezeichnet. Nach der Sichtkegel-Regel schaut
# der Zehner erst nach der Annahme in den freien Raum und spielt dann selbst den fünften Pass.
# Kein Zweikampf gezeigt (im Original nur „press to win back possession“, kein Ballgewinn in Skizze oder Video).
# Keine Dublette: UE-301 (sechs Pässe, 5 gegen 5 mit Minitoren) und UE-128/UE-330 (Zirkel mit anderem Spiel) sind anders aufgebaut.
FX0, FX1, FY0, FY1, YM = 21, 77, 5, 53, 30
T = P("T", "c", 83.5, 24, "T")  # rechts an der Spielzone
ERSATZ = [B("s1", 86.3, 24.5), B("s2", 88.8, 24.5)]
BT = [84.1, 24.6]
SPIEL = {"k1": (49.5, 8.5), "r5": (32.5, 13), "r6": (40.8, 21), "r7": (62, 14), "n8": (24.2, 22), "n9": (52.5, 26.5), "n10": (70.5, 20)}
START, W2, W3 = (39, 51.3), (48.5, 51.3), (58, 51.3)  # Start und Warteplätze in der Erholungszone
ZIRKEL = {"t4": START, "t3": W2, "t2": W3}
def team(i): return {"n": "a", "r": "b", "t": "t", "k": "t"}[i[0]]
def sp(**k):
    d = {**SPIEL, **ZIRKEL}; d.update(k)
    return [P(i, team(i), x, y, "TW" if i[0] == "k" else i[1:]) for i, (x, y) in d.items()] + [T]
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def kette(who, punkte, delay=None):
    return [mv(who, list(punkte[0]), delay=delay)] + [mv(who, list(p), after=True) for p in punkte[1:]]
HUETCHEN = [(26, 51), (34, 47.8), (26, 44.6), (34, 41.4), (26, 38.2), (34, 35)]
TIPP = [(27.5, 51), (32.5, 47.8), (27.5, 44.6), (32.5, 41.4), (27.5, 38.2), (32.5, 35), (22.5, 31.2)]  # jedes Hütchen antippen
STANGEN = [(x, 34.5) for x in (41, 46.5, 52, 57.5, 63, 68.5)]
SLALOM = [(41, 31.5), (46.5, 37.5), (52, 31.5), (57.5, 37.5), (63, 31.5), (68.5, 37.5)]
RINGE = [(69, 40.5), (74, 43), (69, 45.5), (74, 48), (69, 50.5)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(FX0, YM, FX1, YM), rect(39.5, 49.3, 25, 3.7, dashed=True)]
TORE = [{"x": 49.5, "y": FY0, "side": "top", "size": "gross"}]
CONES = [C(FX0, YM), C(FX1, YM)] + [C(x, y) for x, y in HUETCHEN] + [C(x, y, shape="stange") for x, y in STANGEN] + [ring(x, y) for x, y in RINGE]
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "30 m", rx=94)

u = {"title": "Pässe zählen, Zirkel laufen", "code": "UE-424", "kind": "Spielform",
 "focuses": ["Passspiel", "Verteidigen", "Koordination"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "tags": ["Vorbereitung"], "duration_minutes": 15, "players_min": 13, "players_max": 17,
 "field_size": "25 x 30 m",
 "description": "Vier Teams zu dritt und ein Torwart, das Feld ist in zwei Zonen geteilt. In der Spielzone geht es drei gegen drei um Ballbesitz, drei Pässe in Folge geben einen Punkt, und nach fünf Pässen darf das Team aufs Tor schießen. Gleichzeitig laufen die anderen beiden Teams durch den Zirkel mit Hütchen, Stangen und Ringen und gehen locker zurück zum Start. Nach zwei bis vier Minuten tauschen die Teams die Zonen.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 30 Metern in zwei Hälften teilen. Oben ist die Spielzone mit einem großen Tor. Unten liegt der Zirkel mit sechs Hütchen im Zickzack links, sechs Stangen an der Zonengrenze, fünf Ringen rechts und einer Erholungszone am unteren Rand.",
  "Verteilen: Vier Teams zu dritt. Team Neon und Team Rot spielen oben drei gegen drei, im Tor steht ein Torwart. Das dritte und das vierte Team starten unten im Zirkel, die Tafel zeigt drei der sechs Läufer. Der Trainer steht mit Bällen am Rand der Spielzone.",
  "Ablauf: Oben hält ein Team den Ball, das andere presst mit vollem Tempo. Unten geht es einzeln nacheinander durch den Zirkel. Jedes Hütchen antippen, im Slalom durch die Stangen, durch die Ringe springen und locker durch die Erholungszone zurück zum Start.",
  "Wertung und Wechsel: Drei Pässe in Folge geben einen Punkt. Nach fünf Pässen darf das Team aufs Tor schießen, ein Treffer gibt zwei Punkte. Erobert der Gegner den Ball, zählt er selbst. Nach zwei bis vier Minuten tauschen die Teams die Zonen."],
 "organisation_show": ORG,
 "coaching_points": ["Mit vollem Tempo pressen und den Ball zurückholen", "Ohne Ball anbieten, flach und genau passen", "Pässe laut mitzählen, nach dem fünften abschließen", "Kurze, scharfe Richtungswechsel an den Hütchen"],
 "materials": ["8 Hütchen", "6 Stangen", "5 Ringe", "1 Großfeldtor", "Viele Bälle", "Leibchen in vier Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Pässe zählen, Zirkel laufen. Vier Teams zu dritt, zwei Zonen. Oben spielen zwei Teams drei gegen drei um den Ball, mit Torwart im großen Tor. Unten laufen die anderen beiden durch den Zirkel. Die Tafel zeigt drei der sechs Läufer.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": [B("b1", *BT)] + ERSATZ,
  "steps": [
   S("Trainer spielt ein, Rot presst sofort", "Oben spielt der Trainer Team Neon an, und die Roten gehen sofort drauf. Unten startet der Erste in den Zirkel. Er tippt im Zickzack jedes Hütchen an, immer mit kurzen, schnellen Schritten.",
     ps("b1", fu(52.5, 26.5), delay=0.8), mv("r6", [47, 22.5], delay=2.0), mv("r7", [64, 17], delay=2.2), mv("r5", [30, 16], delay=2.2),
     *kette("t4", TIPP, delay=4.6), mv("t3", list(START), delay=6.0), mv("t2", list(W2), delay=6.3)),
   S("Drei Pässe in Folge: Punkt", "Neon lässt den Ball laufen und zählt laut mit. Raus auf den Zehner, zurück zum Neuner, rüber auf den Achter. Drei Pässe in Folge, das gibt einen Punkt für Team Neon. Im Zirkel geht's im Slalom durch die Stangen, und der Nächste ist schon an den Hütchen.",
     ps("b1", fu(70.5, 20), delay=2.8), mv("n9", [57, 23], delay=3.1), mv("r7", [66.5, 18], delay=3.3), mv("r6", [51.5, 19.5], delay=3.6),
     ps("b1", fu(57, 23), delay=4.8), ps("b1", fu(24.2, 22), delay=6.2), mv("r5", [27.5, 18.5], delay=6.8),
     *kette("t4", SLALOM, delay=8.6), *kette("t3", TIPP, delay=9.4), mv("t2", list(START), delay=10.6)),
   S("Vierter Pass, fünfter in den Lauf", "Weiter, jetzt will Neon den Abschluss. Der Neuner kommt kurz und kriegt den vierten Pass. Der Rote rechts rückt zum Ball. In seinem Rücken startet der Zehner, und der fünfte Pass kommt genau in den Lauf. Unten geht's durch die Ringe.",
     mv("n9", [46, 26.5], delay=2.4), ps("b1", fu(46, 26.5), delay=3.2), mv("r6", [49, 20], delay=4.2), mv("r7", [61, 21.5], delay=5.4),
     mv("n10", [60, 15.5], delay=7.8), ps("b1", fu(60, 15.5), delay=8.6),
     *kette("t4", RINGE, delay=10.6), *kette("t3", SLALOM, delay=6.4), *kette("t2", TIPP, delay=7.2)),
   S("Abschluss nach fünf Pässen: zwei Punkte", "Der Zehner nimmt den Ball mit und schießt flach ins kurze Eck. Tor nach fünf Pässen, das gibt zwei Punkte für Team Neon. Den nächsten Ball spielt der Trainer auf Team Rot. Im Zirkel geht der Erste locker durch die Erholungszone zurück zum Start. Nach zwei bis vier Minuten tauschen die Teams die Zonen.",
     dr("n10", "b1", [59, 13.5], delay=0.4), ps("b1", [57.3, 5.6], after=True), ps("s1", fu(61, 21.5), delay=7.4),
     *kette("t4", [(62, 51.3), START], delay=10.6), *kette("t3", RINGE, delay=5.0), *kette("t2", SLALOM, delay=6.0))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Kopf hoch, wo ist ein Mitspieler frei?", "Kopf hoch, wer ist frei?",
    "Wer den Ball bekommt, weiß schon vorher, wo ein Mitspieler frei steht. Also immer wieder den Kopf heben, auch ohne Ball. So kommt das Team sicher bis zum fünften Pass, und erst der öffnet den Weg zum Tor.",
    sp(k1=(52.5, 8.5), n10=(36, 18), r7=(44.3, 13.5), n8=(26, 26), r5=(27, 10), r6=(45, 29), n9=(58, 24)), [B("b1", *fu(26, 26))] + ERSATZ,
    [S("Der Achter unter Druck, vierter Pass", "Drei Pässe hat Neon schon. Jetzt läuft ein Roter den Achter an. Der bleibt ruhig und spielt nach vorn auf den Zehner. Das ist der vierte Pass.",
       mv("r5", [25, 20.5], delay=2.2), ps("b1", fu(36, 18), delay=5.4), *kette("t4", TIPP, delay=3.0)),
     S("Kopf hoch: Der Neuner ist frei", "Der Zehner hat den Kopf oben. Er sieht, rechts ist Platz, und der Neuner startet genau da rein. Der fünfte Pass kommt flach in seinen Lauf.",
       bl("n10", [53.5, 17], dauer=2.4, delay=0.6), mv("n9", [53.5, 17], delay=4.0), ps("b1", fu(53.5, 17), delay=6.2),
       mv("r7", [40, 15], delay=6.6), *kette("t4", SLALOM, delay=2.0)),
     S("Fünf Pässe, Abschluss: zwei Punkte", "Fünf Pässe sind voll, jetzt darf geschossen werden. Der Neuner schiebt flach ins linke Eck. Das gibt zwei Punkte für Team Neon.",
       ps("b1", [42, 5.6], delay=3.4), *kette("t4", RINGE, delay=1.0))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Im Zirkel Vollgas, auf dem Rückweg richtig erholen.", "Vollgas, dann erholen",
    "Im Zirkel zählt Tempo mit sauberer Technik. Kurze, scharfe Richtungswechsel an den Hütchen, schnelle Schritte durch Stangen und Ringe. Der Rückweg durch die Erholungszone gehört zur Übung. Wer dort ruhig geht und tief atmet, ist am Start wieder frisch für den nächsten Lauf.",
    sp(n9=(55, 26.5), r7=(63.5, 14), n10=(72, 20), t4=(55.5, 51.3), t3=(68.5, 37.5), t2=(46.5, 37.5)), [B("b1", *fu(63.5, 14))] + ERSATZ,
    [S("Stangen und Ringe mit vollem Tempo", "Schau auf den Zirkel. Durch die Stangen und durch die Ringe geht's mit vollem Tempo. Kurze Schritte, jeder Fuß in einen Ring, die Arme arbeiten mit. Oben hat gerade Team Rot den Ball und spielt den ersten Pass.",
       *kette("t3", RINGE, delay=1.2), *kette("t2", SLALOM[2:], delay=1.2), ps("b1", fu(40.8, 21), delay=9.4), mv("n9", [46.5, 24.5], delay=10.0)),
     S("Erholungszone: gehen, durchatmen", "Nach dem letzten Ring ist Schluss mit Tempo. In der Erholungszone wird gegangen. Tief atmen, Puls runter. Der Vordermann ist schon fast wieder am Start. Oben läuft der zweite Pass.",
       mv("t3", [61, 51.3], delay=2.6), mv("t4", list(START), delay=6.2), *kette("t2", RINGE, delay=1.0),
       ps("b1", fu(32.5, 13), delay=9.6), mv("n8", [28.5, 17], delay=10.0)),
     S("Erholt in den nächsten Lauf", "Am Start geht's sofort wieder los, mit voller Kraft an die Hütchen. Und oben? Dritter Pass für die Roten. Das gibt einen Punkt für Team Rot.",
       *kette("t4", TIPP, delay=0.8), mv("t3", list(W2), delay=1.6), mv("t2", [61, 51.3], delay=2.0),
       mv("r6", [43, 15], delay=4.4), ps("b1", fu(43, 15), delay=5.2))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
