import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung nach Normans Beschreibung, keine Vorlage), Stand 10.12.2026. Alle Altersstufen.
# Feld 25 x 25 m: x 26-74, y 4-52. Minitore: 1 oben, 2 rechts, 3 unten, 4 links (im Uhrzeigersinn), Nummern als kleine
# Beschriftungen außen neben den Toren. Sechs Spieler (Neon 2-7), jeder mit Ball, Startplätze in drei Reihen.
# Wer weit weg steht, dribbelt erst kurz an, dann Schuss. Kein Sichtkegel.
AGES = ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"]
ALT = ["U9-U11", "U12-U14", "U15-U17", "U18+"]
T = P("T", "c", 12, 44, "T")
ERSATZ = [B("s1", 9.5, 48.5), B("s2", 12.5, 49.5)]
POS = {"n2": (34, 11.5), "n3": (60, 11.5), "n4": (40, 28), "n5": (55, 28), "n6": (35, 44.5), "n7": (62, 44.5)}
def fu(x, y): return [round(x + 0.6, 1), round(y + 0.6, 1)]
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "a", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def baelle(**k):
    d = dict(POS); d.update(k)
    return [B("b" + i[1:], *fu(x, y)) for i, (x, y) in d.items()] + ERSATZ
def schuss(n, ziel, via=None, delay=None):
    """Spieler n (Ball b<n>): mit via erst kurz andribbeln, dann Schuss ins Tor."""
    if via:
        return [dr("n%d" % n, "b%d" % n, list(via), delay=delay), ps("b%d" % n, list(ziel), after=True)]
    return [ps("b%d" % n, list(ziel), delay=delay)]
def holen(n, ball, zurueck, delay=None):
    return [mv("n%d" % n, [round(ball[0] - 0.6, 1), round(ball[1] - 0.6, 1)], delay=delay), dr("n%d" % n, "b%d" % n, list(zurueck), after=True)]
LINES = [rect(26, 4, 48, 48)]
CONES = ecken(26, 4, 48, 48)
TORE = [{"x": 50, "y": 4, "side": "top"}, {"x": 74, "y": 28, "side": "right"}, {"x": 50, "y": 52, "side": "bottom"}, {"x": 26, "y": 28, "side": "left"}]
NUMMERN = [{"x": 42, "y": 2.2, "text": "1"}, {"x": 79, "y": 21, "text": "2"}, {"x": 57, "y": 56.4, "text": "3"}, {"x": 21, "y": 36, "text": "4"}]
# Nach dem lockeren Dribbling (Schritt 1)
D1 = {2: (40, 16), 3: (54, 9), 4: (36, 24), 5: (60, 34), 6: (42, 40), 7: (56, 47)}
# Tor zwei (rechts): Schussziele
Z2 = {3: (75.5, 25.5), 2: (75.5, 26.7), 4: (75.5, 28), 6: (75.5, 29.2), 5: (75.5, 30.4), 7: (75.5, 31.4)}
# zurück in der Mitte (Schritt 3)
M3 = {2: (40, 14), 3: (56, 12), 4: (46, 26), 5: (60, 30), 6: (40, 40), 7: (58, 44)}
Z4 = {2: (24.5, 25.5), 3: (24.5, 26.6), 4: (24.5, 27.7), 5: (24.5, 28.8), 7: (24.5, 29.8), 6: (24.5, 30.8)}

u = {"title": "Auf Zuruf ins richtige Tor", "code": "UE-514", "kind": "Spielform",
 "focuses": ["Erwärmung", "Torschuss", "Dribbling"], "age_groups": AGES, "altersbereiche": ALT,
 "duration_minutes": 15, "players_min": 6, "players_max": 16, "field_size": "25 x 25 m",
 "description": "Vier Minitore, an jeder Seite eins, nummeriert von eins bis vier. Alle dribbeln in der Mitte, und der Trainer ruft eine Zahl. Dann schießen alle so schnell wie möglich in dieses Tor. Jeder Treffer gibt einen Punkt.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 25 Metern, an jeder Seite ein Minitor, nummeriert von eins bis vier.",
  "Verteilen: Jeder hat einen Ball und dribbelt in der Mitte. Der Trainer steht mit Ersatzbällen am Rand. Hier siehst du sechs Spieler, es dürfen gern mehr sein.",
  "Ablauf: Erst locker dribbeln. Ruft der Trainer eine Zahl, schießen alle so schnell wie möglich in dieses Tor. Dann Ball holen, zurück in die Mitte und weiter dribbeln. Die Zahlen kommen immer schneller.",
  "Wertung/Wechsel: Jeder Treffer gibt einen Punkt, jeder zählt für sich. Nach drei Minuten eine Minute locker. Jüngere: kleineres Feld, mehr Zeit. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Beim Dribbeln die Tore im Blick", "Schnell abdrehen, Ball eng mitnehmen", "Flach und genau, lieber sicher als hart", "Nach dem Schuss sofort zum Ball"],
 "materials": ["4 Minitore", "4 Hütchen", "1 Ball pro Spieler"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Auf Zuruf ins richtige Tor. Vier Minitore, nummeriert von eins bis vier, und alle dribbeln in der Mitte. Der Trainer ruft eine Zahl, und alle schießen in dieses Tor. Hier siehst du sechs Spieler, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "goals": TORE, "cones": CONES, "labels": NUMMERN, "players": sp(), "balls": baelle(),
  "steps": [
   S("Alle dribbeln in der Mitte", "Jeder hat einen Ball und dribbelt locker in der Mitte. Die Tore immer im Blick, die Ohren beim Trainer.",
     *[dr("n%d" % n, "b%d" % n, list(D1[n]), delay=round(0.1 * (n - 2), 2) or None) for n in D1]),
   S("Zuruf: Zwei!", "Der Trainer ruft: Zwei! Sofort drehen alle ab und schießen so schnell wie möglich ins Tor mit der Zwei.",
     *schuss(5, Z2[5]), *schuss(3, Z2[3], via=(62, 18)), *schuss(7, Z2[7], via=(63, 40)),
     *schuss(2, Z2[2], via=(52, 20)), *schuss(4, Z2[4], via=(50, 27)), *schuss(6, Z2[6], via=(55, 42))),
   S("Ball holen, zurück in die Mitte", "Jeder holt seinen Ball und dribbelt zurück in die Mitte. Jetzt wird's schneller, die nächste Zahl kommt gleich.",
     *[m for n in M3 for m in holen(n, Z2[n], M3[n], delay=round(0.1 * (n - 2), 2) or None)]),
   S("Zuruf: Vier! Treffer, Punkt", "Vier! Jetzt geht's ins Tor auf der anderen Seite. Jeder Treffer gibt einen Punkt. Dann wieder Ball holen, weiter dribbeln, und der Trainer ruft die nächste Zahl.",
     *schuss(4, Z4[4]), *schuss(2, Z4[2], via=(34, 20)), *schuss(6, Z4[6], via=(34, 35)),
     *schuss(3, Z4[3], via=(44, 20)), *schuss(5, Z4[5], via=(48, 31)), *schuss(7, Z4[7], via=(46, 38)))],
  "dims": dims(26, 74, 4, 52, "25 m", "25 m")},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Der Trainer ruft zwei Zahlen, und jeder sucht sich eins der beiden Tore aus.", "Zwei Zahlen, freie Wahl",
    "Der Trainer ruft zwei Zahlen. Jeder entscheidet selbst, in welches der beiden Tore er schießt, meist ins nähere. Wer zu lange überlegt, verliert Zeit.",
    sp(), baelle(),
    [S("Eins und drei!", "Eins und drei! Wer oben steht, schießt ins Tor mit der Eins, wer unten steht, ins Tor mit der Drei.",
       *schuss(2, (48.5, 2.5)), *schuss(3, (51.5, 2.5), delay=0.1), *schuss(4, (47.5, 2.5), via=(44, 18), delay=0.2),
       *schuss(5, (52.5, 53.6), via=(56, 38), delay=0.1), *schuss(6, (48.5, 53.6)), *schuss(7, (51, 53.6), delay=0.2)),
     S("Treffer, Ball holen", "Jeder Treffer gibt einen Punkt. Dann Ball holen, zurück in die Mitte, und weiter geht's.",
       mv("n2", [47.9, 6]), mv("n6", [47.9, 49], delay=0.1), mv("n3", [51, 6], delay=0.2), mv("n7", [50.4, 49], delay=0.3))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Die gerufene Zahl ist genau das Tor, in das keiner schießen darf.", "Gerufenes Tor ist tabu",
    "Ruft der Trainer eine Zahl, darf genau dieses Tor nicht getroffen werden. Jeder wählt schnell eins der drei anderen Tore. Das verlangt einen klaren Kopf, und es wird eng, wenn alle dasselbe Tor wählen.",
    sp(), baelle(),
    [S("Zwei! Also nicht ins Tor zwei", "Zwei! Das Tor mit der Zwei ist jetzt tabu. Jeder sucht sich schnell eins der anderen Tore.",
       *schuss(2, (48.5, 2.5)), *schuss(3, (51.5, 2.5), delay=0.1), *schuss(4, (24.5, 27.5), delay=0.2),
       *schuss(6, (24.5, 30), via=(32, 36)), *schuss(7, (51, 53.6), delay=0.1), *schuss(5, (49, 53.6), via=(54, 40), delay=0.2)),
     S("Treffer, weiter dribbeln", "Jeder Treffer in ein erlaubtes Tor gibt einen Punkt. Ball holen, weiter dribbeln, und gleich kommt die nächste Zahl.",
       mv("n2", [47.9, 6]), mv("n4", [27, 26.9], delay=0.1), mv("n7", [50.4, 49], delay=0.2), mv("n3", [51, 6], delay=0.3))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
