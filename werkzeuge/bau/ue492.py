import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# 37-P9 (U18+, Woche 42 Phase 6). Funktionsübung: vier Verteidiger halten in einer Zone vor dem Strafraum den Ball gegen drei
# Angreifer; nach Ballverlust spielt Rot sofort auf einen Flügelspieler, der flankt, und die Kette muss umschalten (4 gegen 4).
# HALBES FELD QUER mit bau/halbfeld.py wie ue491.py: F = Halbfeld(tief=50, breit=65), großes Tor rechts, Mittellinie links.
# Gegenüber dem PDF (Tor unten) im Uhrzeigersinn gedreht, nicht gespiegelt (PDF links = oben). field_size „Halbes Spielfeld“.
# Zone: im PDF 20 x 30 Yards (mit zwei 5-Yard-Streifen) direkt vor dem Strafraum; hier 20 m tief und 27 m breit, gestrichelt,
# die Streifen weggelassen (Text und Ton nennen nur die Zone). Je Flügel ein Sprint-Parcours aus vier Hütchen im Zickzack.
# Trainiert wird die Kette (PDF pink) = Team Neon: Außen 2 (Seite oben) und 3, Innen 4 und 5. Rot (PDF blau) plus zehn nach
# Rolle: Neuner 19, Achter 18, Zehner 20; Flügelspieler 21 (oben) und 17 (unten). Torwart k1 und Zielspieler k2 neutral
# (Zielspieler Label „F“ wie ue451.py), der Zielspieler steht hinter der Zone Richtung Mittellinie.
# Ablauf nach PDF und Ton: Torwart wirft ab, Neon sammelt sechs Pässe und spielt dann zum Zielspieler (= Punkt). Rot presst,
# die Flügelspieler sprinten im Parcours, bis Rot den Ball hat. Dann sofort auf den Flügel, Flanke in den Strafraum, 4 gegen 4.
# Nach einem Tor oder einem Pass zum Zielspieler wirft der Torwart neu ab. Wertung: Tor für Rot = Punkt (ergänzt, im Original
# nur „goal scored“). Annahme: Die Pässe zählen nach Rückeroberung neu (im Original offen).
# Fassungen: Coaching-Punkt „Bewegung des Zielspielers für Passwinkel“ (Key Coaching Points Summary) und Steigerung
# (Progression: nach dem Ballgewinn sofort auf den Flügel, der Außenverteidiger presst und verhindert die Flanke).
# Sichtkegel: im Original echtes Scannen („quick scans to see attackers' positions“, PDF-Bild 2): der Innenverteidiger schaut
# vor der Flanke erst zum Ball, dann zu den Angreifern, und köpft danach die Flanke raus.
# Zweikampf: abnehmen() in der Steigerung (Außenverteidiger gegen den Flügelspieler). Der abgefangene Pass in der Grundform
# bleibt mv() + ps().
# Keine Dublette: UE-466 „Konter fahren, Konter stoppen“ (Konter auf Minitore und Gegenkonter), UE-491 (Kette, Tempoausdauer).
F = hf.Halbfeld(tief=50, breit=65)
def X(p): return F(*p)
def fu(p): return hf.am_fuss(F(*p))
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
def schau(who, p, ziel, weit=18, **k): return h.bl(who, hf.richt(X(p), X(ziel), weit), **k)
T = h.P("T", "c", 52, 55.3, "T")
ERSATZ = [h.B("s1", *X((-1.5, 22))), h.B("s2", *X((-1.5, 43)))]
POS = {"k1": (1.2, 32.5), "n4": (18.5, 32.5), "n2": (23, 20), "n3": (23, 45), "r19": (27, 32.5),
       "r18": (31, 22), "r20": (31, 43), "n5": (35.5, 32.5), "k2": (45, 32.5), "r21": (48, 5), "r17": (48, 60)}
def lab(i): return ("TW" if i == "k1" else "F") if i[0] == "k" else i[1:]
def sp(**k):
    d = dict(POS); d.update(k)
    return [h.P(i, "t" if i[0] == "k" else ("a" if i[0] == "n" else "b"), *X(p), lab(i)) for i, p in d.items()] + [T]
def seg(a, b):
    p, q = X(a), X(b)
    return line(p[0], p[1], q[0], q[1])
ZONE = [seg((16.5, 19), (36.5, 19)), seg((36.5, 19), (36.5, 46)), seg((36.5, 46), (16.5, 46))]
LINES = F.linien() + ZONE
TORE = [F.tor()]
CONES = [C(*X(p)) for p in [(42, 9.5), (35, 2.5), (28, 9.5), (21, 2.5), (42, 55.5), (35, 62.5), (28, 55.5), (21, 62.5)]]
WEG21 = [(42, 8), (35, 4), (28, 8), (21, 4)]      # Laufpunkte neben den Hütchen
WEG17 = [(42, 57), (35, 61), (28, 57), (21, 61)]
FANG = (29, 26)        # dort fängt der Achter von Rot den Pass ab
FLANKE = (8, 4)        # von dort flankt der Flügelspieler
KOPF = (6.5, 20)       # dort köpft der Innenverteidiger die Flanke raus
BOX = {"n4": (5, 24.5), "n5": (5, 40.5), "n2": (14, 15), "n3": (14, 48)}
RBOX = {"r19": (9.5, 25), "r20": (9.5, 40.5)}
def zurueck(delay, schritt=0.2):
    return [lauf(i, p, delay=round(delay + schritt * n, 2)) for n, (i, p) in enumerate(BOX.items())]

u = {"title": "Ball verloren, Tor sichern", "code": "UE-492", "kind": "Spielform",
 "focuses": ["Umschalten", "Verteidigen", "Passspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 11, "players_max": 13,
 "field_size": "Halbes Spielfeld",
 "description": "Die Viererkette von Team Neon hält in einer Zone vor dem Strafraum den Ball gegen drei Angreifer von Team Rot. Sechs Pässe und dann ein Pass zum Zielspieler geben einen Punkt. Erobert Rot den Ball, geht er sofort raus zu einem Flügelspieler, und die Flanke kommt. Jetzt muss die Kette blitzschnell umschalten, zurück vors eigene Tor und den Ball klären.",
 "organisation": ["Aufbauen: Eine Platzhälfte mit großem Tor. Direkt vor dem Strafraum eine Zone, 20 Meter tief und 27 Meter breit. Auf jedem Flügel ein Parcours aus vier Hütchen im Zickzack. Hinter der Zone, Richtung Mittellinie, steht der Zielspieler.",
  "Verteilen: In der Zone die Viererkette von Team Neon gegen Neuner, Achter und Zehner von Team Rot. Auf jedem Flügel ein Flügelspieler von Rot am Parcours. Dazu ein Torwart und ein neutraler Zielspieler. Bälle liegen neben dem Tor.",
  "Ablauf: Der Torwart wirft zu einem Verteidiger ab. Neon lässt den Ball in der Zone laufen, Rot presst. Die Flügelspieler sprinten so lange von Hütchen zu Hütchen, bis Rot den Ball hat. Dann sofort raus auf den Flügel, Flanke in den Strafraum, vier gegen vier.",
  "Wertung: Sechs Pässe und danach ein Pass zum Zielspieler geben einen Punkt für Team Neon. Ein Tor nach der Flanke gibt einen Punkt für Team Rot. Danach wirft der Torwart den nächsten Ball ab."],
 "organisation_show": ORG,
 "coaching_points": ["Ball weg? Sofort umschalten", "Kopf hoch: Wo stehen die Angreifer?", "Immer zwischen Gegner und Tor", "Sauber passen, Winkel anbieten"],
 "materials": ["1 großes Tor", "Hütchen für Zone und Parcours", "Viele Bälle", "Leibchen in drei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Ball verloren, Tor sichern. Unsere Viererkette hält in der Zone den Ball gegen drei Angreifer von Team Rot. Geht der Ball verloren, kommt sofort eine Flanke. Jetzt heißt es: sofort umschalten und das eigene Tor sichern.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": CONES, "players": sp(),
  "balls": [h.B("b1", *fu(POS["k1"]))] + ERSATZ,
  "steps": [
   S("Abwurf, die Kette lässt laufen", "Der Torwart wirft den Ball zum Innenverteidiger. Die Kette lässt ihn laufen, sechs Pässe sind das Ziel. Draußen sprinten die Flügelspieler von Hütchen zu Hütchen.",
     zu("b1", POS["n4"], delay=0.6), zu("b1", POS["n2"], after=True),
     lauf("r21", WEG21[0], delay=1.0), lauf("r21", WEG21[1], after=True),
     lauf("r17", WEG17[0], delay=1.0), lauf("r17", WEG17[1], after=True)),
   S("Rot presst, der Pass ist weg", "Der Außenverteidiger will in die Mitte spielen. Doch der Achter von Rot läuft in den Pass und hat den Ball.",
     zu("b1", FANG, delay=0.8), lauf("r18", FANG, delay=0.9),
     lauf("r21", WEG21[2], delay=0.4), lauf("r21", WEG21[3], after=True), lauf("r17", WEG17[2], delay=0.4)),
   S("Raus auf den Flügel, alle zurück", "Sofort geht der Ball raus zum Flügelspieler. Jetzt schaltet die Kette um. Alle vier sprinten zurück in den Strafraum und stellen sich zwischen Gegner und Tor auf.",
     zu("b1", WEG21[3], delay=0.4), *zurueck(0.8), lauf("r19", RBOX["r19"], delay=1.6), lauf("r20", RBOX["r20"], delay=1.8),
     h.dr("r21", "b1", X(FLANKE), delay=3.2)),
   S("Kopf hoch: Wo stehen die Angreifer?", "Bevor die Flanke kommt, schaut der Innenverteidiger kurz zum Ball und dann zu den Angreifern. Er weiß, wo der Neuner steht.",
     schau("n4", BOX["n4"], (11, 34), von=X(FLANKE), delay=0.4)),
   S("Flanke, Kopfball raus", "Die Flanke kommt. Der Innenverteidiger ist vor dem Neuner am Ball und köpft ihn raus. Rot geht leer aus. Danach wirft der Torwart den nächsten Ball ab.",
     zu("b1", KOPF, delay=0.6), lauf("n4", KOPF, delay=0.8), h.ps("b1", X((21, 20)), after=True))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Der Zielspieler bietet sich an, damit der Pass zu ihm frei ist.", "Zielspieler bietet sich an",
    "Steht der Zielspieler hinter einem Angreifer, ist der Weg zu ihm zu. Dann geht er ein paar Schritte zur Seite, bis er frei ist. So hat der Verteidiger mit dem Ball einen klaren Passweg. Die Kette hilft, indem sie den Ball sauber und schnell laufen lässt.",
    sp(r18=(31, 23.5)), [h.B("b1", *fu(POS["n4"]))] + ERSATZ,
    [S("Sechster Pass, aber der Weg ist zu", "Der Innenverteidiger spielt den Außenverteidiger an, das ist der sechste Pass. Doch der Achter von Rot steht genau im Weg zum Zielspieler.",
       zu("b1", POS["n2"], delay=0.6), lauf("r21", WEG21[0], delay=0.8), lauf("r17", WEG17[0], delay=0.8)),
     S("Zielspieler geht zur Seite: Punkt", "Der Zielspieler geht ein paar Schritte zur Seite und ist frei. Der Ball geht zu ihm. Das gibt einen Punkt für Team Neon. Danach wirft der Torwart den nächsten Ball ab.",
       lauf("k2", (45, 14), delay=0.6), zu("b1", (45, 14), after=True))]),
  V("Steigerung", "Und jetzt die Steigerung: Hat Rot den Ball, presst der Außenverteidiger sofort den Flügelspieler.", "Außen presst die Flanke",
    "Rot hat den Ball erobert und spielt sofort raus auf den Flügel. Jetzt wartet der Außenverteidiger nicht im Strafraum. Er sprintet raus, stellt sich zwischen Flügelspieler und Grundlinie und holt sich den Ball. Die anderen drei sichern das Tor.",
    sp(r21=WEG21[3], r17=WEG17[1]), [h.B("b1", *fu(POS["r18"]))] + ERSATZ,
    [S("Ball erobert, sofort raus", "Der Achter von Rot hat den Ball und spielt sofort raus zum Flügelspieler. Unser Außenverteidiger sprintet ihm entgegen, die anderen drei laufen zurück.",
       zu("b1", WEG21[3], delay=0.6), lauf("n2", (16, 6.5), delay=0.8),
       lauf("n4", BOX["n4"], delay=1.0), lauf("n5", BOX["n5"], delay=1.2), lauf("n3", BOX["n3"], delay=1.4),
       lauf("r19", RBOX["r19"], delay=1.6), lauf("r20", RBOX["r20"], delay=1.8)),
     S("Außenverteidiger holt sich den Ball", "Der Flügelspieler will zur Grundlinie. Unser Außenverteidiger bleibt dran und nimmt ihm den Ball ab. Keine Flanke, Neon hat den Ball wieder und sammelt neue Pässe.",
       h.dr("r21", "b1", X((17.5, 4.5)), delay=0.6), h.abnehmen("n2", "b1", X((13, 14)), after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
