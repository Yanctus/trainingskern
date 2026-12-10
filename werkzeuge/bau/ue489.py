import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# 33-P13 (U18+, Woche 41 Phase 3). Abschlussfolge zu dritt auf einer Platzhälfte mit großem Tor und Torwart.
# HALBES FELD QUER mit bau/halbfeld.py (Vorbild ue352.py): F = Halbfeld(tief=50, breit=65), großes Tor rechts, Mittellinie
# links. Gegenüber dem PDF (Tor oben) im Uhrzeigersinn gedreht, nicht gespiegelt (PDF links = oben, PDF rechts = unten).
# field_size „Halbes Spielfeld“ (Original „full half“, Skizze 50 x 50 Yards), darum ohne Maßlinie.
# Gezeigt: die drei Angreifer (Linksaußen 11, Neuner 9, Rechtsaußen 7) und drei Reihen mit je drei Wartenden (2-6, 8, 12-14),
# jeder Wartende mit Ball. Hütchen nur an den drei Reihen (die Hütchen an den Angreifer-Positionen weggelassen, sie lägen in
# den Passwegen). Torwart im Tor und ein zweiter Torwart neben dem Tor mit Bällen, beide neutral. Ein Trainer statt zwei.
# Ablauf nach PDF, Ton und Video: 1. Pass in die Mitte, Aufdrehen, Abschluss eins gegen eins. 2. Rechtsaußen nimmt mit und
# flankt an den langen Pfosten, der Linksaußen trifft. 3. Rechtsaußen lässt sich fallen, Diagonalpass, Doppelpass mit dem
# Neuner, Flanke, der Neuner trifft. 4. Ball von außen nach innen, Rechtsaußen schießt direkt aus dem Winkel.
# Widerspruch im Original: Ton „the outside player passes inside“, PDF „receiving from the GK“. Im Video (0:35-0:44) kommt der
# Ball vom zweiten Torwart neben dem Tor; so gebaut.
# Wertung ergänzt (Ton nennt nur „fun competition“): jeder Treffer ein Punkt für die Dreiergruppe.
# Fassungen: Coaching-Punkt (Flanken variieren: flach an den ersten Pfosten, PDF „variation in type of delivery“) und
# Steigerung (Ton: fünfte Aktion, der Linksaußen spielt außen Doppelpass und flankt, drei Läufe versetzt in den Strafraum).
# Sichtkegel: Kein Sichtkegel im Original (Text, Ton und Video geprüft). Aufdrehen mit drehen().
# Zweikampf: keiner (kein Gegenspieler).
# Keine Dublette: UE-245 „Drei Muster zum Abschluss“ und UE-010 „Abschluss in drei Phasen“ sind andere Abläufe (Titel geprüft).
F = hf.Halbfeld(tief=50, breit=65)
def X(p): return F(*p)
def fu(p): return hf.am_fuss(F(*p))
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
T = h.P("T", "c", 48, 55.3, "T")
ERSATZ = [h.B("s1", 51.5, 55.8), h.B("s2", 54, 55.8)]
POS = {"k1": (1.2, 32.5), "k2": (-2, 47.5),
       "n11": (17, 15), "n9": (18.5, 34), "n7": (17, 50),
       "n4": (30, 16), "n3": (35, 16), "n2": (40, 16),
       "n6": (30, 32.5), "n5": (35, 32.5), "n12": (40, 32.5),
       "n8": (30, 49), "n13": (35, 49), "n14": (40, 49)}
def lab(i): return "TW" if i[0] == "k" else i[1:]
def sp(**k):
    d = dict(POS); d.update(k)
    return [h.P(i, "t" if i[0] == "k" else "a", *X(p), lab(i)) for i, p in d.items()] + [T]
LINES = F.linien()
TORE = [F.tor()]
CONES = [C(*X((30.5, 20))), C(*X((30.5, 28.5))), C(*X((30.5, 45)))]
def tor(q): return X((-0.5, q))      # Ball im Tor
def baelle(**k):
    # Bälle an den Vorderen der Reihen (b3 links, b1 Mitte, b2 rechts) und beim zweiten Torwart (b4)
    b = {"b3": POS["n4"], "b1": POS["n6"], "b2": POS["n8"], "b4": POS["k2"]}
    b.update(k)
    return [h.B(i, *fu(p)) for i, p in b.items()] + ERSATZ
# Grundform
N9B = (11, 33.5)        # der Neuner nach dem Aufdrehen
N7B = (10, 52)          # Rechtsaußen nach dem Mitnehmen
N11B = (6, 26.5)        # Linksaußen am langen Pfosten
N7C = (20, 49)          # Rechtsaußen lässt sich fallen
N9C = (17.5, 34)        # Neuner am Strafraum für den Doppelpass
N7D = (8.5, 54)         # Rechtsaußen an der Grundlinie
N9D = (6.5, 31)         # Neuner läuft ein
N7E = (12, 44)          # Rechtsaußen im Winkel

u = {"title": "Vier Abschlüsse in Folge", "code": "UE-489", "kind": "Übungsform",
 "focuses": ["Torschuss", "Zusammenspiel", "Passspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 12, "players_max": 16,
 "field_size": "Halbes Spielfeld",
 "description": "Drei Angreifer, Linksaußen, Neuner und Rechtsaußen, schließen in einer festen Folge viermal ab. Erst dreht der Neuner auf und geht allein auf den Torwart, dann kommen zwei Flanken und zum Schluss ein Schuss aus dem Winkel. Die Bälle kommen aus drei Reihen hinter dem Strafraum und vom zweiten Torwart neben dem Tor. Danach starten die nächsten drei.",
 "organisation": ["Aufbauen: Eine Platzhälfte mit großem Tor. Etwa dreißig Meter vor dem Tor markieren drei Hütchen drei Reihen, eine in der Mitte und je eine auf jeder Seite.",
  "Verteilen: Ein Torwart im Tor, ein zweiter mit Bällen neben dem Tor. Drei Angreifer vor dem Strafraum, die übrigen Spieler mit je einem Ball in den drei Reihen. Der Trainer steht an der Seitenlinie.",
  "Ablauf: Pass in die Mitte, der Neuner dreht auf und schließt ab. Der Rechtsaußen flankt an den langen Pfosten zum Linksaußen. Dann Diagonalpass, Doppelpass mit dem Neuner und Flanke. Zum Schluss spielt der zweite Torwart flach rein, und der Rechtsaußen schießt direkt.",
  "Wertung: Jeder Treffer gibt einen Punkt für die Dreiergruppe. Nach den vier Abschlüssen starten die nächsten drei, die Angreifer stellen sich hinten an. Welche Gruppe schafft die meisten Treffer?"],
 "organisation_show": ORG,
 "coaching_points": ["Mit ein, zwei Kontakten zum Abschluss", "Flanken mal hoch, mal flach und scharf", "Im Strafraum versetzt laufen, nicht nebeneinander", "Mit beiden Füßen abschließen, aufs Tor"],
 "materials": ["1 großes Tor", "3 Hütchen", "Viele Bälle", "Leibchen"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Vier Abschlüsse in Folge. Linksaußen, Neuner und Rechtsaußen kommen viermal hintereinander zum Abschluss. Die Bälle kommen aus den drei Reihen und vom zweiten Torwart neben dem Tor. Hohes Tempo, wenig Kontakte.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": CONES, "players": sp(), "balls": baelle(),
  "steps": [
   S("Aufdrehen, allein aufs Tor", "Los geht's in der Mitte. Der Vordere aus der mittleren Reihe spielt den Neuner an. Der dreht mit dem ersten Kontakt auf, geht aufs Tor und schließt eins gegen eins ab.",
     zu("b1", POS["n9"], delay=2.6), h.drehen("n9", X(N9B), gegen=True, delay=5.2), h.dr("n9", "b1", X(N9B), delay=6.4),
     lauf("k1", (2, 35), delay=7.4), h.ps("b1", tor(29.8), after=True)),
   S("Flanke an den langen Pfosten", "Jetzt der Rechtsaußen. Er kriegt den Ball von hinten und nimmt ihn mit dem ersten Kontakt nach vorn mit. Der Neuner geht zurück an den Strafraum. Flanke an den langen Pfosten, und dort macht ihn der Linksaußen rein.",
     zu("b2", POS["n7"], delay=1.6), h.dr("n7", "b2", X(N7B), delay=4.0), lauf("n9", N9C, delay=5.0),
     lauf("n11", N11B, delay=8.6), zu("b2", N11B, delay=9.4), lauf("k1", (1.5, 36), delay=9.6), h.ps("b2", tor(30.5), after=True)),
   S("Doppelpass mit dem Neuner, Flanke", "Der Rechtsaußen lässt sich fallen. Diagonal kommt der Ball aus der Reihe auf der anderen Seite. Doppelpass mit dem Neuner, und ab bis zur Grundlinie. Flanke, der Neuner läuft ein und trifft.",
     lauf("n7", N7C, delay=0.4), zu("b3", N7C, delay=2.4), zu("b3", N9C, after=True), lauf("n7", N7D, after=True),
     zu("b3", N7D, after=True), lauf("n9", N9D, after=True), zu("b3", N9D, after=True), h.ps("b3", tor(29.5), after=True)),
   S("Ball von außen, direkt aus dem Winkel", "Zum Schluss spielt der Torwart neben dem Tor flach rein. Der Rechtsaußen kommt in den Winkel und schießt direkt. Jeder Treffer gibt einen Punkt für die Gruppe. Danach starten die nächsten drei aus den Reihen.",
     lauf("n7", N7E, delay=0.6), zu("b4", N7E, delay=2.2), lauf("k1", (2, 38), delay=2.6), h.ps("b4", tor(29), after=True))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Die Flanke nicht immer gleich. Mal hoch an den langen Pfosten, mal flach und scharf an den ersten.", "Flach an den ersten Pfosten",
    "Die Flanken sollen nicht immer gleich kommen. Hier spielt der Rechtsaußen flach und scharf an den ersten Pfosten. Der Neuner geht dort früh hin, der Linksaußen sichert den langen Pfosten. Beim nächsten Mal kommt die Flanke wieder hoch.",
    sp(), baelle(),
    [S("Ball zum Rechtsaußen, er geht durch", "Der Rechtsaußen kriegt den Ball aus seiner Reihe und geht mit dem ersten Kontakt durch bis zur Grundlinie.",
       zu("b2", POS["n7"], delay=1.0), h.dr("n7", "b2", X(N7D), delay=3.4)),
     S("Flach an den ersten Pfosten: Punkt", "Der Neuner sprintet an den ersten Pfosten, der Linksaußen an den langen. Die Flanke kommt flach und scharf, und der Neuner drückt ihn rein. Das gibt einen Punkt für die Gruppe.",
       lauf("n9", (4.5, 38), delay=0.4), lauf("n11", N11B, delay=1.8), zu("b2", (4.5, 38), delay=3.6), h.ps("b2", tor(35.3), after=True))]),
  V("Steigerung", "Und jetzt die Steigerung: Als fünfte Aktion spielt der Linksaußen außen Doppelpass und flankt. Alle drei laufen versetzt in den Strafraum.", "Doppelpass außen, drei Läufe",
    "Nach den vier Abschlüssen kommt eine fünfte Aktion dazu. Der Linksaußen spielt außen Doppelpass mit dem Vorderen aus seiner Reihe und flankt von der Grundlinie. Neuner, Rechtsaußen und der Passgeber laufen in den Strafraum, versetzt an den ersten Pfosten, an den langen Pfosten und an den Elfmeterpunkt.",
    sp(), baelle(b3=POS["n11"]),
    [S("Doppelpass außen, bis zur Grundlinie", "Der Linksaußen hat den Ball. Der Vordere aus seiner Reihe geht nach außen. Pass, und direkt zurück in den Lauf. Der Linksaußen geht bis zur Grundlinie.",
       lauf("n4", (24, 5), delay=1.0), zu("b3", (24, 5), after=True), lauf("n11", (8.5, 7), after=True), zu("b3", (8.5, 7), after=True)),
     S("Drei Läufe, versetzt: Punkt", "Jetzt die Läufe. Der Neuner geht an den ersten Pfosten, der Rechtsaußen an den langen, und der Passgeber kommt an den Elfmeterpunkt. Flach an den ersten Pfosten, und der Neuner trifft. Punkt für die Gruppe.",
       lauf("n9", (5, 29.5), delay=1.4), lauf("n7", (5, 40.5), delay=2.6), lauf("n4", (11.5, 33), delay=4.0), lauf("k1", (2, 35.5), delay=6.0),
       zu("b3", (5, 29.5), delay=6.6), h.ps("b3", tor(30), after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
