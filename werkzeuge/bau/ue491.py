import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# PS-23 (U18+, Woche 42 Phase 6, Pre-Season). Tempoausdauer für Verteidiger und Flügelspieler auf einer Platzhälfte.
# HALBES FELD QUER mit bau/halbfeld.py (Vorbild ue352.py): F = Halbfeld(tief=50, breit=65), großes Tor rechts, Mittellinie
# links. Gegenüber dem PDF (Tor oben) im Uhrzeigersinn gedreht, nicht gespiegelt (PDF links = oben).
# Linien: die Querlinien des Originals bei 20, 30 und 40 Yards als gestrichelte Linien bei 18, 25 und 35 m (Meter-Regel);
# die 10-Yard-Linie im Strafraum weggelassen (Text sagt nur „in den Strafraum“). Die Flügelkanäle als gestrichelte
# Verlängerung der Strafraumlinien bis zur Mittellinie. field_size „Halbes Spielfeld“, darum ohne Maßlinie.
# Gezeigt: die arbeitende Viererkette (Team Neon, Außen 2 und 3, Innen 4 und 5), der Torwart (neutral), zwei Flügelpaare
# (Team Rot, als Flankengeber die Gegenseite der Verteidiger): das arbeitende Paar im Kanal oben, das wartende unten.
# Im PDF arbeitet im ersten Durchgang das Paar im Kanal rechts (hier unten); die Paare wechseln sich ab, hier ist der
# Durchgang mit dem Paar im anderen Kanal gezeigt (kein Spiegeln). Die zweite Viererkette wartet neben dem Tor und steht
# nur im Text. Ein Trainer (PDF: an der Mittellinie) unten an der Seitenlinie an der Mittellinie, er schlägt den hohen Ball.
# Nummern Rot: Flügelpaar oben 21 und 13, unten 17 und 12 (nach Rolle plus zehn).
# Ablauf nach PDF und Ton: Kette auf der 18-m-Linie, rückt auf die 25-m-Linie raus und klärt den Ball des Trainers, zurück
# auf die 18, dann in den Strafraum; der Flügelspieler läuft zum Hütchen und zurück, dann hinter die Kette, bekommt den Ball
# von seinem Partner und flankt; die Kette klärt; alle sprinten bis zur 35-m-Linie (Ton: 40 Yards; Text: Mittellinie).
# Keine Wertung im Original: Ziel statt Punkte. Annahme: der Partner spielt den Ball in den Lauf (im Original offen).
# Fassungen: Key Coaching Point 1 (schnell zurück in den Strafraum, laut organisieren) und 2 (auf Zuruf gemeinsam rausschieben).
# Sichtkegel: Kein Sichtkegel im Original (Text, Ton und PDF geprüft). Zweikampf: keiner (kein Duell um den Ball).
# Keine Dublette: UE-450 „Mitte zu, Flanke klären“ (Spielform) und UE-225 „Leiter, Sprint, Flanke abwehren“ sind andere Abläufe.
F = hf.Halbfeld(tief=50, breit=65)
def X(p): return F(*p)
def fu(p): return hf.am_fuss(F(*p))
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
T = h.P("T", "c", 10, 55.3, "T")
ERSATZ = [h.B("s1", 13.5, 55.8), h.B("s2", 16, 55.8)]
POS = {"k1": (1.2, 32.5), "n2": (18, 14), "n4": (22.5, 27), "n5": (18, 38), "n3": (22.5, 51),
       "r21": (40, 6), "r13": (44, 3.5), "r17": (32, 60), "r12": (36.5, 62)}
def lab(i): return "TW" if i[0] == "k" else i[1:]
def sp(**k):
    d = dict(POS); d.update(k)
    return [h.P(i, "t" if i[0] == "k" else ("a" if i[0] == "n" else "b"), *X(p), lab(i)) for i, p in d.items()] + [T]
def qline(d):
    a, b = X((d, 0)), X((d, 65))
    return line(a[0], a[1], b[0], b[1])
def lline(q):
    a, b = X((16.5, q)), X((50, q))
    return line(a[0], a[1], b[0], b[1])
LINES = F.linien() + [qline(18), qline(25), qline(35), lline(12.35), lline(52.65)]
TORE = [F.tor()]
CONES = [C(*X((31, 9))), C(*X((40.5, 9.5)))]
SHUTTLE = (31.5, 8.5)
# Linien der Kette
L18 = {"n2": (18, 14), "n4": (18, 27), "n5": (18, 38), "n3": (18, 51)}
L25 = {"n2": (25, 12.5), "n4": (25, 26), "n5": (25, 39), "n3": (25, 52.5)}
BOX = {"n2": (8, 21), "n4": (10, 28), "n5": (10, 37), "n3": (8, 44)}
L35 = {"n2": (35, 15), "n4": (35, 27), "n5": (35, 38), "n3": (35, 50)}
def kette(ziel, delay, schritt=0.2):
    return [lauf(i, p, delay=round(delay + schritt * n, 2)) for n, (i, p) in enumerate(ziel.items())]
HOCH = (25, 27)        # dort landet der hohe Ball des Trainers
KOPF = (12.5, 28.5)    # der Innenverteidiger köpft die Flanke
R21H = (8.5, 5)        # Flügelspieler an der Grundlinie

u = {"title": "Kette rückt raus, Flanke weg", "code": "UE-491", "kind": "Übungsform",
 "focuses": ["Kondition", "Schnelligkeit", "Verteidigen"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "tags": ["Vorbereitung"], "duration_minutes": 15, "players_min": 10, "players_max": 14,
 "field_size": "Halbes Spielfeld",
 "description": "Tempoausdauer für Verteidiger und Flügelspieler. Die Viererkette rückt raus und klärt einen hohen Ball, fällt zurück in den Strafraum und klärt dort eine Flanke. Gleichzeitig sprintet ein Flügelspieler zum Hütchen und zurück, läuft hinter die Kette und flankt. Zum Schluss sprinten alle raus bis zur letzten Linie.",
 "organisation": ["Aufbauen: Eine Platzhälfte mit großem Tor. Quer über das Feld drei Linien, 18, 25 und 35 Meter vor dem Tor. Die Strafraumlinien bis zur Mittellinie verlängert, so entstehen zwei Flügelkanäle. In jedem Kanal ein Hütchen für den Sprint.",
  "Verteilen: Zwei Viererketten, eine arbeitet auf der 18-Meter-Linie, die andere wartet neben dem Tor. In jedem Flügelkanal ein Paar mit Bällen, dazu ein Torwart. Der Trainer steht mit vielen Bällen an der Mittellinie.",
  "Ablauf: Der Trainer schlägt einen hohen Ball, die Kette rückt auf die 25 raus und klärt. Dann zurück auf die 18 und weiter in den Strafraum. Der Flügelspieler sprintet zum Hütchen und zurück, kriegt den Ball in den Lauf und flankt. Die Kette klärt, dann sprinten alle bis zur 35.",
  "Wechsel: Punkte gibt es keine. Nach jedem Durchgang arbeitet die andere Kette mit dem Paar im anderen Kanal, die erste trabt locker zurück zu ihrer Station."],
 "organisation_show": ORG,
 "coaching_points": ["Als Kette zusammen raus und zurück", "Raus breit werden, zurück eng werden", "Laut sein, einer sortiert die Kette", "Auf dem Rückweg locker traben"],
 "materials": ["1 großes Tor", "Hütchen für Linien und Kanäle", "Viele Bälle", "Leibchen in zwei Farben"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Kette rückt raus, Flanke weg. Tempoausdauer für Verteidiger und Flügelspieler. Die Kette rückt raus, fällt zurück und klärt eine Flanke. Der Flügelspieler sprintet und flankt. Die zweite Kette wartet neben dem Tor auf ihren Einsatz.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": CONES, "players": sp(),
  "balls": [h.B("b1", 10.6, 55.9), h.B("b2", *fu(POS["r13"]))] + ERSATZ,
  "steps": [
   S("Hoher Ball, die Kette rückt raus", "Der Trainer schlägt einen hohen Ball rein. Die Kette rückt zusammen raus bis auf die Fünfundzwanzig und wird dabei breit. Der Innenverteidiger köpft ihn weg.",
     h.ps("b1", fu(HOCH), delay=0.6), *kette(L25, 2.0), h.ps("b1", X((40, 30)), delay=7.6)),
   S("Zurück auf die 18, Außen sprintet", "Sofort wieder zurück auf die Achtzehn. Gleichzeitig sprintet der Flügelspieler im Kanal zum Hütchen und wieder zurück.",
     *kette(L18, 0.6), lauf("r21", SHUTTLE, delay=2.6), lauf("r21", (39, 6.5), after=True)),
   S("Hinter die Kette, die Kette fällt", "Jetzt läuft er durch bis zur Grundlinie, und sein Partner spielt ihm den Ball in den Lauf. Die Kette fällt in den Strafraum und wird eng.",
     lauf("r21", R21H, delay=0.6), h.ps("b2", fu(R21H), delay=2.4), *kette(BOX, 4.0)),
   S("Flanke, Kopfball raus", "Flanke in den Strafraum. Der Innenverteidiger geht hin und köpft den Ball raus.",
     zu("b2", KOPF, delay=0.6), lauf("n4", KOPF, delay=0.8), h.ps("b2", X((30, 33.5)), after=True)),
   S("Alle raus bis zur 35: geschafft", "Und jetzt alle raus. Die Kette und der Flügelspieler sprinten bis zur Fünfunddreißig. Dann ist der Durchgang geschafft. Danach sind die zweite Kette und das Paar auf der anderen Seite dran.",
     *kette(L35, 0.8), lauf("r21", (35, 6), delay=1.6))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Die Flanke kommt gleich. Vollgas zurück in den Strafraum, und einer sortiert laut.", "Schnell zurück, laut sein",
    "Ist der Flügelspieler hinter der Kette durch, zählt jede Sekunde. Alle vier sprinten sofort zurück in den Strafraum und werden eng. Ein Innenverteidiger ruft und sortiert, wer welchen Raum hat. So steht die Kette, bevor die Flanke kommt, und der Ball wird sauber geklärt.",
    sp(n2=(29.5, 12.5), n4=(25, 26), n5=(29.5, 39), n3=(25, 52.5), r21=R21H), [h.B("b2", *fu(R21H))] + ERSATZ,
    [S("Außen durch, alle zurück", "Der Flügelspieler ist an der Grundlinie. Jetzt Vollgas zurück. Der Innenverteidiger ruft, die Kette wird eng und steht im Strafraum.",
       *kette(BOX, 1.4)),
     S("Flanke, sauber geklärt", "Die Flanke kommt. Die Kette steht, der Innenverteidiger geht hin und köpft den Ball weit raus.",
       zu("b2", KOPF, delay=1.0), lauf("n4", KOPF, delay=1.2), h.ps("b2", X((30, 33.5)), after=True))]),
  V("Coaching-Punkt", "Der zweite Coaching-Punkt: Auf ein Kommando schieben alle vier gleichzeitig raus, wie im Spiel.", "Auf Kommando rausschieben",
    "Die Kette schiebt nur zusammen raus. Ein Verteidiger gibt das Kommando, sobald der Trainer den Ball schlägt, und alle vier starten im selben Moment. So bleibt die Linie gerade, und der Raum vor der Kette wird schnell klein. Danach geht es genauso zusammen zurück.",
    sp(), [h.B("b1", 10.6, 55.9)] + ERSATZ,
    [S("Kommando, alle zugleich raus", "Der Trainer schlägt den Ball. Sofort das Kommando, raus! Alle vier starten gleichzeitig und schieben als gerade Linie bis auf die Fünfundzwanzig.",
       h.ps("b1", fu(HOCH), delay=0.6), *kette(L25, 2.6, schritt=0)),
     S("Ball weg, zusammen zurück", "Der Innenverteidiger köpft den Ball weg. Und genauso zusammen geht's wieder zurück auf die Achtzehn.",
       h.ps("b1", X((40, 30)), delay=1.4), *kette(L18, 3.0, schritt=0))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
