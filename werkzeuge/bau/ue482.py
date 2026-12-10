import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# Ordner „Structure When Playing Out from the Back“ (im PDF 14-P15, U18+, Woche 37 Phase 1). Ganze Platzhälfte, großes Tor
# mit Torwart, zwei Minitore an der Mittellinie. Neon baut im 4-2-3-1 von hinten auf (nur Kette und Doppelsechs auf dem Feld),
# jeder Spieler startet in seiner Zone: Innenverteidiger in der hinteren Zone, Außenverteidiger in den Streifen außen,
# Sechser und Achter in der vorderen Zone, dazwischen eine Zone, in der nur Rot steht.
# HALBES FELD QUER mit bau/halbfeld.py: F = Halbfeld(tief=50, breit=65, tor="links"). Neon baut nach rechts auf, darum Tor
# links (PDF gegen den Uhrzeigersinn gedreht, nicht gespiegelt: PDF oben = links, PDF links = unten). field_size „Halbes
# Spielfeld“, darum ohne Maßlinie. Zonenlinien ab 18 m (nicht auf der Strafraumlinie), Teilmaße nur beschrieben.
# Teams: PDF blau = Team Neon mit Torwart n1 (PDF grün), Nummern wie im PDF (4, 5, 2, 3, 6, 8). PDF pink (9, 8, 10, 4)
# = Team Rot, plus zehn (19, 18, 20, 14). Ein Trainer statt zwei, unten an der Seitenlinie nahe der Mittellinie.
# Ablauf nach PDF, Ton und Video: Trainer -> Sechser, Neon zählt die Pässe, nach acht Pässen am Stück Abschluss auf ein
# Minitor. Rot presst frei in allen Zonen, erobert den Ball und kontert aufs große Tor. In der Grundform sind nur fünf Pässe
# zu sehen, der letzte Schritt sagt „nehmen wir an, das war der achte“.
# Wertung ergänzt: Minitor = Punkt für Team Neon, großes Tor = Punkt für Team Rot (im Original nur „finish“ und „score“).
# Fassungen: Key Coaching Point 1 (Pässe sieben und acht über die Mitte, dann steil auf den Außenverteidiger ins Minitor)
# und Key Coaching Point 2 (Rot fängt den Pass nach außen ab und kontert, Neon sprintet zurück).
# Sichtkegel: Kein Scannen im Original (Text, Ton und Video geprüft; dort „create angles to receive“ und Kommunikation).
# Nach der Kegel-Regel: Der Achter steht offen zum Ball, nimmt an und dreht auf (Grundform); in Fassung 1 hebt der Sechser
# vor dem Pass den Kopf. Kein Zweikampf ausgespielt (der Ball wird abgefangen: mv + ps).
# Keine Dublette: UE-429, UE-430, UE-442, UE-452 (Aufbau-Formen ohne feste Zonen und ohne Passzählung).
F = hf.Halbfeld(tief=50, breit=65, tor="links")   # Tor links (x 10), Mittellinie rechts (x 90), y 3-52
def X(p): return F(*p)
def fu(p): return hf.am_fuss(F(*p))
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
def schau(who, p, ziel, weit=18, **k): return h.bl(who, hf.richt(X(p), X(ziel), weit), **k)
T = h.P("T", "c", 80, 55.3, "T")
ERSATZ = [h.B("s1", 83.5, 55.8), h.B("s2", 86, 55.8)]
POS = {"n1": (2.5, 32.5), "n4": (21, 43), "n5": (22, 20), "n3": (27, 4), "n2": (24, 61), "n6": (37, 47), "n8": (38, 20),
       "r19": (28, 32), "r18": (31, 47), "r20": (31, 17), "r14": (34.5, 31.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [h.P(i, "a" if i[0] == "n" else "b", *X(p), "TW" if i == "n1" else i[1:]) for i, p in d.items()] + [T]
def gl(d0, q0, d1, q1):
    a, b = X((d0, q0)), X((d1, q1))
    return line(a[0], a[1], b[0], b[1])
# Zonen: vorn und hinten über die ganze Breite (18 m und 41 m), dazwischen zwei Querlinien und zwei Streifen außen
LINES = F.linien() + [gl(18, 0, 18, 65), gl(41, 0, 41, 65), gl(26, 8, 26, 57), gl(34, 8, 34, 57), gl(18, 8, 41, 8), gl(18, 57, 41, 57)]
TORE = [F.tor()] + F.minitore(10, 55)
MT_OBEN = X((50.6, 10))
# Grundform
A8 = (36, 11)          # dorthin bietet sich der Achter an
# Fassung 1
LAUF3 = (39, 4)
# Fassung 2: der Pass nach außen wird abgefangen
V2 = dict(n5=(18, 12), n3=(33, 3), n4=(20, 33), r19=(25, 24), r20=(29, 12), r18=(26, 41))
FANG = (25.5, 7.5)
SP = (11, 27)          # dorthin startet die rote Spitze

u = {"title": "Aufbau aus festen Zonen", "code": "UE-482", "kind": "Spielform",
 "focuses": ["Passspiel", "Zusammenspiel", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 11, "players_max": 11,
 "field_size": "Halbes Spielfeld",
 "description": "Team Neon baut auf einer Platzhälfte von hinten auf, mit Viererkette und Doppelsechs, jeder startet in seiner Zone. Neon zählt die Pässe und darf nach acht am Stück auf eins von zwei Minitoren an der Mittellinie abschließen. Vier Rote pressen frei in allen Zonen. Erobern sie den Ball, kontern sie aufs große Tor mit Torwart.",
 "organisation": ["Aufbauen: Eine Platzhälfte mit großem Tor. Zwei Minitore stehen an der Mittellinie. Vor dem Strafraum liegen drei Zonen hintereinander, dazu außen zwei schmale Streifen. Hinter der letzten Zone bleibt bis zur Mittellinie Platz für den Abschluss.",
  "Verteilen: Team Neon mit Torwart, zwei Innenverteidigern in der hinteren Zone, zwei Außenverteidigern in den Streifen und Sechser und Achter in der vorderen Zone. Die mittlere Zone bleibt frei. Team Rot mit vier Spielern, die überall pressen dürfen. Der Trainer steht mit Bällen an der Mittellinie.",
  "Ablauf: Der Trainer spielt Neon an. Neon lässt den Ball laufen und zählt laut mit. Nach acht Pässen am Stück geht's auf ein Minitor. Verliert Neon den Ball, dürfen alle ihre Zone verlassen und nachsetzen.",
  "Wertung: Ein Treffer ins Minitor gibt einen Punkt für Team Neon. Erobert Rot den Ball und trifft am Torwart vorbei ins große Tor, gibt das einen Punkt für Team Rot. Nach jedem Treffer bringt der Trainer sofort den nächsten Ball zu Neon."],
 "organisation_show": ORG,
 "coaching_points": ["Sauber passen, der Ball muss ankommen", "Raus aus dem Deckungsschatten, Winkel anbieten", "Einer zählt laut mit", "Ball weg? Sofort zurück und nachsetzen"],
 "materials": ["1 großes Tor", "2 Minitore", "Hütchen für die Zonen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Aufbau aus festen Zonen. Neon spielt mit Viererkette und Doppelsechs von hinten heraus, jeder in seiner Zone. Acht Pässe am Stück, dann darf Neon auf die Minitore schießen. Vier Rote pressen, und holen sie den Ball, kontern sie sofort.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [h.B("b1", 80.6, 55.9)] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Trainer spielt den Sechser an", "Der Trainer bringt den Ball zum Sechser. Ab jetzt zählt Neon jeden Pass laut mit. Der Rote im Zentrum läuft den Sechser sofort an.",
     zu("b1", POS["n6"], delay=0.4), lauf("r14", (35, 41), delay=4.6)),
   S("Raus und zurück zur Kette: eins, zwei", "Der Sechser spielt raus auf den Außenverteidiger. Der legt gleich weiter zum Innenverteidiger. Eins, zwei.",
     zu("b1", POS["n2"], delay=0.4), zu("b1", POS["n4"], delay=3.0)),
   S("Quer und raus: drei, vier", "Jetzt läuft die rote Spitze an. Also quer zum anderen Innenverteidiger, und der spielt sofort raus auf den Außenverteidiger. Drei, vier.",
     lauf("r19", (24.5, 38), delay=0.4), zu("b1", POS["n5"], delay=2.6), zu("b1", POS["n3"], after=True)),
   S("Der Achter bietet sich an: fünf", "Der Achter löst sich von seinem Gegenspieler und bietet sich schräg vor dem Außenverteidiger an. Er steht offen und schaut zum Ball. Fünf.",
     lauf("n8", A8, delay=0.4), h.bl("n8", fu(POS["n3"]), delay=3.4), zu("b1", A8, after=True)),
   S("Aufdrehen, aufs Minitor: Punkt", "Nehmen wir an, das war der achte Pass. Dann ist das Minitor frei. Der Achter dreht auf, zieht an und schießt ein. Das gibt einen Punkt für Team Neon. Danach bringt der Trainer den nächsten Ball.",
     h.bl("n8", hf.richt(X(A8), MT_OBEN, 18), von=fu(POS["n3"]), dauer=1.3, delay=2.6), h.drehen("n8", MT_OBEN, delay=3.0),
     h.dr("n8", "b1", X((44, 10)), after=True), h.ps("b1", MT_OBEN, after=True))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Einer zählt laut mit, und nach dem achten Pass geht's sofort aufs Minitor.", "Acht Pässe, dann abschließen",
    "Neon zählt laut, damit jeder weiß, wann das Minitor frei ist. Ist der achte Pass gespielt, wird nicht weiter quer gespielt, sondern sofort abgeschlossen. Hier laufen Pass sieben und acht über die Mitte. Danach startet der Außenverteidiger auf der anderen Seite, kriegt den Ball in den Lauf und trifft.",
    sp(), [h.B("b1", *fu(POS["n2"]))] + ERSATZ,
    [S("In die Mitte zum Sechser: sieben", "Neon hat schon sechs Pässe am Stück. Der Außenverteidiger spielt in die Mitte zum Sechser, und der ruft laut: sieben.",
       zu("b1", POS["n6"], delay=2.6)),
     S("Quer zum Achter: acht", "Der Sechser hebt kurz den Kopf und spielt quer zum Achter. Acht! Jetzt ist das Minitor frei.",
       schau("n6", POS["n6"], POS["n8"], delay=0.4), zu("b1", POS["n8"], after=True)),
     S("Steil auf den Außenverteidiger: Punkt", "Auf der anderen Seite startet der Außenverteidiger die Linie entlang. Der Achter spielt ihn in den Lauf, und er schießt ins Minitor. Das gibt einen Punkt für Team Neon.",
       lauf("n3", LAUF3, delay=0.4), zu("b1", LAUF3, delay=2.8), h.dr("n3", "b1", X((45, 6.5)), after=True), h.ps("b1", MT_OBEN, after=True))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Fängt Rot den Ball ab, geht's sofort aufs große Tor, und Neon muss schnell zurück.", "Ball weg, sofort zurück",
    "Erobert Rot den Ball, egal in welcher Zone, kontert es sofort aufs große Tor. Hier fängt der rote Zehner einen zu langsamen Pass nach außen ab und spielt die Spitze im Strafraum an. Neon darf jetzt alle Zonen verlassen und muss so schnell wie möglich zurück.",
    sp(**V2), [h.B("b1", *fu(V2["n5"]))] + ERSATZ,
    [S("Pass nach außen, Rot fängt ab", "Der Innenverteidiger will raus auf den Außenverteidiger. Aber der Pass ist zu langsam. Der rote Zehner hat darauf gewartet und geht dazwischen.",
       zu("b1", FANG, delay=1.4), lauf("r20", FANG, delay=1.6)),
     S("Rot kontert, Neon sprintet zurück", "Jetzt geht's schnell. Die rote Spitze startet in den Strafraum und kriegt den Ball. Neon sprintet zurück, die Innenverteidiger zuerst.",
       lauf("r19", SP, delay=0.4), zu("b1", SP, delay=1.6), lauf("n5", (8, 15), delay=3.0), lauf("n4", (9, 38), delay=3.2)),
     S("Abschluss am Torwart vorbei: Punkt", "Der Torwart kommt raus, die Spitze schiebt flach ins lange Eck. Das gibt einen Punkt für Team Rot. Danach bringt der Trainer den nächsten Ball zu Neon.",
       lauf("n1", (2.5, 29), delay=0.4), h.ps("b1", X((-0.6, 35.5)), delay=1.6))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
