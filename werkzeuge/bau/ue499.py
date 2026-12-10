import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung, kein Original, Stand 10.12.2026). Alle Altersstufen. Felder 12 x 10 m (3,5 Einheiten je Meter), zwei
# Felder nebeneinander: A x 12-47, B x 53-88, y 6-48 (12 m lang, hochkant). Hütchentor (3 m) mitten auf jeder Grundlinie:
# oben das Tor von Rot, unten das Tor von Neon. Neon startet mit Ball an seinem Tor.
# Grundform: Feld A Neon dribbelt vorbei und durchs rote Tor (Punkt Neon), Feld B Rot erobert den Ball (abnehmen) und dribbelt
# durchs Neon-Tor (Punkt Rot). Danach neuer Partner (die Roten wechseln das Feld). Annahme: Nach einem Punkt startet in der
# Grundform der andere mit Ball an seinem Tor; Fassung 1 macht daraus den sofortigen Wechsel.
# Fassung 2 (Ältere): Tor nur nach Finte, danach zehn Sekunden Ball halten (Annahme: erst dann zählt der Punkt).
# Kein Sichtkegel. Zweikampf: abnehmen() in der Grundform (Feld B).
T = P("T", "c", 50, 54, "T")
ERSATZ = [B("s1", 53.5, 54.5), B("s2", 46.5, 54.5)]
FX = [12, 53]
LINES = [rect(x, 6, 35, 42) for x in FX]
CONES = [c for x in FX for c in ecken(x, 6, 35, 42)] + [C(x + 17.5 + d, y) for x in FX for y in (6, 48) for d in (-5, 5)]
DIMS = dims(53, 88, 6, 48, "10 m", "12 m", rx=96)
POS = {"n2": (29.5, 38), "r12": (29.5, 16), "n3": (70.5, 38), "r13": (70.5, 16)}
def sp(): return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in POS.items()] + [T]
def bl0(): return [B("b2", 30.1, 38.6), B("b3", 71.1, 38.6)] + ERSATZ
def f(p, d=0): return [p[0] + d, p[1]]
def beide(fn): return fn(0, "n2", "r12", "b2") + fn(41, "n3", "r13", "b3")

u = {"title": "Torwechsel im Eins gegen Eins", "code": "UE-499", "kind": "Spielform",
 "focuses": ["Erwärmung", "1 gegen 1"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 4, "players_max": 20,
 "field_size": "Felder 12 x 10 m",
 "description": "Paare spielen in kleinen Feldern eins gegen eins, an jeder Seite steht ein Hütchentor. Wer den Ball hat, will durch das Tor des anderen dribbeln, das gibt einen Punkt. Die erste Runde läuft mit halbem Tempo, dann mit Dreiviertel und zum Schluss mit voller Kraft. Nach jeder Runde gibt es einen neuen Partner.",
 "organisation": ["Aufbauen: Felder von 12 mal 10 Metern, an beiden Grundlinien in der Mitte ein Hütchentor, drei Meter breit.",
  "Verteilen: In jedem Feld ein Paar, einer von Team Neon und einer von Team Rot, jeder vor seinem Tor. Neon hat zuerst den Ball. Hier siehst du zwei Felder, es dürfen gern mehr sein. Der Trainer steht mit Ersatzbällen zwischen den Feldern.",
  "Ablauf: Wer den Ball hat, dribbelt durch das Tor des anderen. Der andere verteidigt und darf den Ball erobern, dann greift er selbst an. Nach einem Punkt startet der andere mit Ball an seinem Tor.",
  "Wertung/Wechsel: Jedes Dribbling durchs Tor gibt einen Punkt. Runden von einer Minute, erst halbes Tempo, dann Dreiviertel, dann volle Kraft. Nach jeder Runde ein neuer Partner. Jüngere: breitere Tore. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Mit Tempo auf den Gegner zu", "Finte, dann weg zur freien Seite", "Ball verloren? Sofort zurück vors eigene Tor", "Als Verteidiger seitlich stehen, auf den Ball schauen"],
 "materials": ["16 Hütchen für zwei Felder", "1 Ball pro Paar"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Torwechsel im Eins gegen Eins. Zwei Spieler, ein Ball, zwei kleine Hütchentore. Wer den Ball hat, greift an. Hier siehst du zwei Felder, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "cones": CONES, "players": sp(), "balls": bl0(), "dims": DIMS,
  "steps": [
   S("Erste Runde, halbes Tempo", "Erste Runde, erst mal mit halbem Tempo. Neon dribbelt los, und der Rote kommt ihm entgegen.",
     *beide(lambda d, n, r, b: [dr(n, b, f((27, 28), d), delay=0.6), mv(r, f((31, 21), d), delay=0.9)])),
   S("Vorbei, oder der Ball ist weg", "Im ersten Feld geht Neon vorbei und dribbelt durchs Tor des Roten. Im zweiten gewinnt der Rote den Ball und dribbelt auf der anderen Seite durchs Tor von Neon.",
     dr("n2", "b2", [21, 18], delay=0.6, bend=-2), dr("n2", "b2", [29.5, 2.5], after=True), mv("r12", [26, 14], delay=1.2),
     abnehmen("r13", "b3", to=[73, 40], delay=3.0), dr("r13", "b3", [70.5, 52.5], after=True)),
   S("Punkt, neue Runde, neuer Partner", "Beides gibt einen Punkt, einmal für Team Neon und einmal für Team Rot. Nach einer Minute wird's schneller, und jeder sucht sich einen neuen Partner.",
     mv("r12", [70.5, 16], delay=1.6, bend=-3), mv("r13", [70.5, 44], delay=1.6), mv("r13", [29.5, 16], after=True, bend=-3))]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Nach einem Punkt bekommt der andere sofort den Ball, ohne Pause.", "Sofort weiter nach dem Punkt",
    "Nach einem Punkt startet niemand mehr am eigenen Tor. Der Ball bleibt einfach liegen, der andere holt ihn sich sofort und greift an. Wer gerade getroffen hat, muss blitzschnell umschalten und sein Tor verteidigen.",
    sp(), bl0(),
    [S("Durchs Tor: Punkt", "Neon geht am Roten vorbei und dribbelt durchs Tor. Das gibt einen Punkt für Team Neon.",
       *beide(lambda d, n, r, b: [dr(n, b, f((21, 26), d), delay=0.6, bend=-2), dr(n, b, f((29.5, 2.5), d), after=True), mv(r, f((26, 14), d), delay=1.4)])),
     S("Sofort Ball für Rot, umschalten", "Sofort holt sich der Rote den Ball und greift das andere Tor an. Neon schaltet um und läuft zurück.",
       *beide(lambda d, n, r, b: [mv(r, f((30.2, 4.6), d), delay=0.4), dr(r, b, f((36, 30), d), after=True), mv(n, f((27, 34), d), delay=1.0, bend=4)]))]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Ein Tor zählt nur nach einer Finte. Und danach muss man den Ball noch zehn Sekunden halten.", "Finte, dann zehn Sekunden",
    "Durchs Tor dribbeln reicht nicht mehr, vorher muss eine Finte kommen, zum Beispiel ein Übersteiger oder eine Schussfinte. Nach dem Dribbling durchs Tor hält der Angreifer den Ball noch zehn Sekunden im Feld, der Verteidiger darf ihn weiter angreifen. Erst dann zählt der Punkt.",
    sp(), bl0(),
    [S("Finte, dann durchs Tor", "Neon täuscht zur einen Seite an, geht zur anderen vorbei und dribbelt durchs Tor des Roten.",
       *beide(lambda d, n, r, b: [dr(n, b, f((25, 27), d), delay=0.6), dr(n, b, f((35, 19), d), after=True), dr(n, b, f((29.5, 2.5), d), after=True), mv(r, f((25, 20), d), delay=1.0)])),
     S("Zehn Sekunden halten: Punkt", "Jetzt noch zehn Sekunden den Ball halten, der Rote greift weiter an. Geschafft, das gibt einen Punkt für Team Neon. Dann startet der Rote mit Ball.",
       *beide(lambda d, n, r, b: [dr(n, b, f((30, 10), d), delay=0.4), dr(n, b, f((38, 13), d), after=True), mv(r, f((31, 17), d), delay=0.6)]))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
