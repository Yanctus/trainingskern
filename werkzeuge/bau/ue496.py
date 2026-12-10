import json, sys, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung, kein Original, Stand 10.12.2026). Alle Altersstufen. 25 x 25 m, Feld x 26-74, y 4-52 (1,92 Einheiten
# je Meter). Acht Hütchentore (2 m breit = 4 Einheiten) auf einem Ring um die Feldmitte, die Öffnung zeigt jeweils in Laufrichtung.
# Sechs Spieler (Team Neon, jeder mit Ball) stehen zwischen den Toren. Zur Lesbarkeit zieht auf der Tafel jeder im Uhrzeigersinn
# zum nächsten Tor; im Text wählt jeder frei (nur nie zweimal hintereinander dasselbe Tor).
# Fassung 1: nach jedem Tor eine Drehung um 180 Grad (Drehpfeil), dann zu einem anderen Tor. Fassung 2 (Ältere): schwacher Fuß
# im Tor, danach Antritt zum nächsten Tor. Kein Sichtkegel, kein Zweikampf.
FX0, FX1, FY0, FY1 = 26, 74, 4, 52
MX, MY, R = 50, 28, 20
T = P("T", "c", 14, 40, "T")
ERSATZ = [B("s1", 17.5, 40.5), B("s2", 10.5, 40.5)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0)]
def pkt(grad, r=R): a = math.radians(grad); return (round(MX + r * math.cos(a), 1), round(MY + r * math.sin(a), 1))
TORE = [45 * k for k in range(8)]                     # Torwinkel
TORKEGEL = [C(*pkt(g, r)) for g in TORE for r in (R - 2, R + 2)]
CONES = ecken(FX0, FY0, FX1 - FX0, FY1 - FY0) + TORKEGEL
DIMS = dims(FX0, FX1, FY0, FY1, "25 m", "25 m")
START = {"n2": 22.5, "n3": 67.5, "n4": 112.5, "n5": 202.5, "n6": 247.5, "n7": 292.5}   # Winkel der Startplätze
POS = {i: pkt(g) for i, g in START.items()}
def sp(): return [P(i, "a", x, y, i[1:]) for i, (x, y) in POS.items()] + [T]
def bl0(): return [B("b" + i[1:], round(x + 0.6, 1), round(y + 0.6, 1)) for i, (x, y) in POS.items()] + ERSATZ
def durch(i, von, delay, weiter=22.5):
    # vom Platz bei Winkel von durch das nächste Tor (von + 22,5) bis zum Platz dahinter
    return [dr(i, "b" + i[1:], list(pkt(von + 22.5)), delay=delay), dr(i, "b" + i[1:], list(pkt(von + 22.5 + weiter)), after=True)]
def runde(n, delay=0.6, weiter=22.5):
    return [m for i, g in START.items() for m in durch(i, g + 45 * n, delay, weiter)]

u = {"title": "Durch möglichst viele Tore", "code": "UE-496", "kind": "Übungsform",
 "focuses": ["Erwärmung", "Dribbling"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 6, "players_max": 20,
 "field_size": "25 x 25 m",
 "description": "Im Feld stehen acht kleine Hütchentore. Jeder dribbelt eine Minute lang durch so viele Tore wie möglich und zählt dabei mit, nur nie zweimal hintereinander durch dasselbe. Danach eine Minute locker dribbeln, und dann will jeder seine eigene Bestzahl knacken.",
 "organisation": ["Aufbauen: Ein Feld von 25 mal 25 Metern, an jeder Ecke ein Hütchen. Im Feld acht Hütchentore, jedes zwei Meter breit.",
  "Verteilen: Jeder Spieler hat einen Ball und startet an einem freien Platz. Hier siehst du sechs Spieler, es dürfen gern mehr sein. Der Trainer steht mit Ersatzbällen am Rand und stoppt die Zeit.",
  "Ablauf: Eine Minute lang dribbelt jeder durch so viele Tore wie möglich und zählt laut oder leise mit. Welches Tor als Nächstes kommt, sucht sich jeder selbst aus, nur nie zweimal hintereinander dasselbe.",
  "Wertung/Wechsel: Jeder merkt sich seine Zahl. Dann eine Minute locker dribbeln und im nächsten Durchgang die eigene Bestzahl knacken. Jüngere: breitere Tore, kürzere Durchgänge. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Kopf hoch, welches Tor ist frei?", "Vor dem Tor kurz abbremsen, danach Tempo", "Ball eng führen, mit beiden Füßen", "Zusammenstöße vermeiden, Wege lesen"],
 "materials": ["4 Hütchen für das Feld", "16 Hütchen für acht Tore", "1 Ball pro Spieler"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Durch möglichst viele Tore. Jeder dribbelt eine Minute lang durch so viele Hütchentore wie möglich und zählt mit. Hier siehst du sechs Spieler, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "cones": CONES, "players": sp(), "balls": bl0(), "dims": DIMS,
  "steps": [
   S("Los: durchs erste Tor", "Der Trainer gibt das Startzeichen, und alle legen los. Jeder dribbelt durch ein Tor und zählt: eins.", *runde(0, delay=1.4)),
   S("Weiter zum nächsten Tor", "Gleich weiter zum nächsten Tor. Welches, sucht sich jeder selbst aus, nur nie zweimal hintereinander dasselbe.", *runde(1)),
   S("Noch eins, Kopf hoch", "Kopf hoch, wo ist gerade frei? Vor dem Tor kurz abbremsen, dahinter wieder Tempo.", *runde(2)),
   S("Zeit um: Zahl merken, Bestzahl knacken", "Nach einer Minute ruft der Trainer Stopp, und jeder merkt sich seine Zahl. Dann eine Minute locker dribbeln, und im nächsten Durchgang will jeder seine Bestzahl knacken.",
     *[dr(i, "b" + i[1:], list(pkt(g + 135 - 8, 9)), delay=0.8) for i, g in START.items()])]},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Nach jedem Tor kommt eine Drehung um hundertachtzig Grad.", "Drehung nach jedem Tor",
    "Direkt hinter jedem Tor dreht sich jeder mit dem Ball einmal halb um, zum Beispiel mit der Sohle oder der Innenseite. Danach geht es zu einem anderen Tor, nicht zurück durch dasselbe. Gezählt wird wie vorher.",
    sp(), bl0(),
    [S("Durchs Tor, dann die Drehung", "Durchs Tor, und direkt dahinter die Drehung. Der Ball bleibt dabei ganz nah am Fuß.",
       *[m for i, g in START.items() for m in durch(i, g, 0.6, weiter=12)], *[drehen(i, list(pkt(g + 22.5)), delay=3.2) for i, g in START.items()]),
     S("Zu einem anderen Tor", "Dann weg von diesem Tor und hin zu einem anderen. Und dort wieder: durch und drehen.",
       *[dr(i, "b" + i[1:], list(pkt(g + 34.5, 9)), delay=0.4) for i, g in START.items()])]),
  V("Steigerung", "Und jetzt die zweite Steigerung, für die Älteren: Durchs Tor nur mit dem schwachen Fuß, und danach geht's mit einem Antritt weiter.", "Schwacher Fuß, dann Antritt",
    "Durch das Tor führt jeder den Ball nur mit dem schwachen Fuß. Direkt dahinter kommt ein Antritt mit Ball bis kurz vor das nächste Tor. Dort Tempo raus, wieder schwacher Fuß, und so weiter.",
    sp(), bl0(),
    [S("Durchs Tor mit dem schwachen Fuß", "Jeder führt den Ball nur mit dem schwachen Fuß durchs Tor. Ruhig und sauber.", *runde(0)),
     S("Antritt zum nächsten Tor", "Direkt dahinter der Antritt mit Ball. Kurz vor dem nächsten Tor Tempo raus, und wieder der schwache Fuß.", *runde(1))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
