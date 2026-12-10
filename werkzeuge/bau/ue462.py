import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# 25-P14 (U18+, Woche 26 Phase 4). Elf gegen elf auf einer ganzen Platzhälfte, beide Teams im 4-3-3. Das aufbauende Team
# (PDF pink, Video rot) beginnt jeden Angriff beim Torwart; das pressende Team (PDF blau, Video gold) = Team Neon soll den
# Ball innerhalb von sechs Sekunden erobern und sofort abschließen. Die drei Angreifer von Rot bleiben im letzten Drittel
# vor dem Tor von Neon, das auf der Mittellinie steht (im PDF am Mittelkreis).
# Maße: Das PDF schreibt „full half“ und an der Maßlinie „40“ (Yards); die Skizze (Strafraum als Maßstab) passt zu einer
# ganzen Hälfte. Gebaut als ganze Hälfte 50 x 65 m, field_size „Halbes Spielfeld“, darum ohne Maßlinie.
# HALBES FELD QUER mit bau/halbfeld.py (Vorbild ue454.py): großes Tor von Rot rechts, Neon greift nach rechts an, das Tor
# von Neon (groß) auf der Mittellinie links. Gegenüber dem PDF (Tor von Rot oben) im Uhrzeigersinn gedreht, nicht
# gespiegelt: PDF links = Tafel oben. Die zwei gepunkteten Linien des PDF: Strafraumlinie bis zur Seitenlinie verlängert
# (nur die Stücke neben dem Strafraum) und eine Linie bei 34 m (Grenze des letzten Drittels für die drei Angreifer).
# NUMMERN passend zur Sprache: Neon 4-3-3 mit Außenverteidigern 3 und 2, Innenverteidigern 5 und 4, Sechser 6, Achter 8,
# Zehner 10, Flügel 11 und 7, Neuner 9 (im PDF sind 4 und 6 vertauscht: blau 6 -> 4, blau 4 -> 6).
# Rot (PDF pink) plus zehn: Außenverteidiger 12 und 13, Innenverteidiger 15 und 14, Sechser 16, Achter 18, Zehner 20,
# vorn 17, 19, 21. Beide Torhüter neutral (k1 Rot, k2 Neon). Ein Trainer statt zwei, unten an der Seitenlinie.
# Ablauf nach PDF, Ton und Video (0:00-1:11): Abstoß kurz auf den Innenverteidiger, nach außen lenken, Pass auf den
# Außenverteidiger löst das Pressing aus, Pass nach innen wird gedoppelt (Außenverteidiger von Neon rückt mit raus),
# Ballgewinn und schneller Abschluss gegen die verschobene Abwehr.
# Fassungen: Key Coaching Point 3 / Video 1:07-1:20 als Coaching-Punkt (Rückpass zum Torwart, Mann gegen Mann, langer Ball
# wird abgefangen) und die Progression „gegen fünf im Mittelfeld“ als Steigerung (Ballseite überladen, Zweikampf).
# Sichtkegel: im Original kein Scannen (Text, Ton und Video geprüft). Nach der Kegel-Regel ergänzt: Der Balleroberer nimmt
# vor dem Pass in die Spitze den Kopf hoch (Grundform und Steigerung).
# Zweikampf: abnehmen() in der Grundform (Achter gegen den Zehner von Rot) und in der Steigerung (Außenverteidiger gegen
# den Flügelspieler). In der Coaching-Punkt-Fassung wird der lange Ball abgefangen (mv + ps).
# Keine Dublette: UE-454 (25-P12, vier pressen gegen sechs auf drei Minitore), UE-340 (25-P11, acht gegen acht mit Endzone),
# UE-444 (88-P14, elf gegen elf, Punkte nach Zone), UE-417 (03-P14, eigenes Drittel, nach außen lenken).
F = hf.Halbfeld(tief=50, breit=65)     # Tor rechts (x 90), Mittellinie links (x 10), y 3-52
def X(p): return F(*p)
def fu(p): return hf.am_fuss(F(*p))
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
def schau(who, p, ziel, weit=18, **k): return h.bl(who, hf.richt(X(p), X(ziel), weit), **k)
T = h.P("T", "c", 46, 55.3, "T")
ERSATZ = [h.B("s1", 49.5, 55.8), h.B("s2", 52, 55.8)]
POS = {"k1": (2, 32.5), "r15": (8, 23), "r14": (8, 42), "r12": (11.5, 3), "r13": (11.5, 62), "r16": (19.5, 32.5),
       "r20": (23.5, 17), "r18": (24.5, 49), "r17": (37, 12), "r19": (37.5, 33), "r21": (36, 54),
       "n9": (15, 33.5), "n7": (19.5, 58), "n10": (29.5, 39), "n8": (29, 23.5), "n11": (28, 7.5), "n6": (33.5, 30),
       "n3": (41.5, 6.5), "n5": (42.5, 24), "n4": (42.5, 41), "n2": (41.5, 58.5), "k2": (47.5, 32.5)}
def tm(i): return "t" if i[0] == "k" else ("a" if i[0] == "n" else "b")
def sp(**k):
    d = dict(POS); d.update(k)
    return [h.P(i, tm(i), *X(p), "TW" if i[0] == "k" else i[1:]) for i, p in d.items()] + [T]
def strich(a, b): return line(*X(a), *X(b))
LINES = F.linien() + [strich((16.5, 0), (16.5, 12.35)), strich((16.5, 52.65), (16.5, 65)), strich((34, 0), (34, 65))]
TORE = [F.tor()] + F.minitore(32.5, size="gross")
def ball(p): return [h.B("b1", *fu(p))] + ERSATZ
# Grundform
N9A = (11.5, 27)       # Neuner läuft im Bogen an und macht die Mitte zu
N11A = (14.5, 2)       # Linksaußen presst den Außenverteidiger von außen
R20A = (20.5, 14)      # der Zehner von Rot kommt dem Ball entgegen
N8A = (24, 16.5)
N3A = (25, 9)          # Außenverteidiger von Neon rückt zum Doppeln mit raus
EROB = (19.5, 19.5)    # dorthin geht der Achter mit dem Ball
N9B = (10.5, 29)
# Coaching-Punkt: Rückpass zum Torwart
LANG = (36, 36)        # dort fängt der Innenverteidiger den langen Ball ab
# Steigerung: Rot mit fünf im Mittelfeld (die Flügelspieler fallen zurück)
V2 = dict(r17=(24, 3.5), r21=(26.5, 57), r20=(24.5, 23.5), r18=(25.5, 42))
V1 = dict(r16=(19.5, 27))

u = {"title": "Alle pressen, sechs Sekunden", "code": "UE-462", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten", "Torschuss"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 22, "players_max": 22,
 "field_size": "Halbes Spielfeld",
 "description": "Elf gegen elf auf einer Platzhälfte, beide Teams im 4-3-3. Team Rot baut jedes Mal vom eigenen Torwart auf, Team Neon presst als ganze Mannschaft und hat sechs Sekunden, um den Ball zu erobern. Der Pass auf den Außenverteidiger ist das Signal, der Pass nach innen wird gedoppelt. Nach dem Ballgewinn geht es sofort aufs Tor, solange die Abwehr von Rot noch offen ist.",
 "organisation": ["Aufbauen: Eine ganze Platzhälfte mit dem großen Tor von Rot und einem zweiten großen Tor auf der Mittellinie für Neon. Zwei Linien quer: die verlängerte Strafraumlinie und eine Linie vor dem letzten Drittel von Neon.",
  "Verteilen: Beide Teams im 4-3-3 mit Torwart. Die drei Angreifer von Rot bleiben im letzten Drittel vor dem Tor von Neon und spielen dort gegen die Viererkette. Der Trainer steht mit Bällen an der Seitenlinie.",
  "Ablauf: Jeder Angriff beginnt mit einem kurzen Abstoß des Torwarts von Rot. Neon lenkt nach außen, presst auf den Pass zum Außenverteidiger und doppelt den Pass nach innen. Kommt Rot durch, spielt es die drei vorn an und geht aufs Tor von Neon.",
  "Wertung: Erobert Neon den Ball in den ersten sechs Sekunden und trifft, gibt das einen Punkt für Team Neon. Ein Treffer von Rot gibt einen Punkt für Team Rot. Nach jedem Tor und jedem Aus beginnt wieder der Torwart von Rot."],
 "organisation_show": ORG,
 "coaching_points": ["Neuner, im Bogen anlaufen, die Mitte zu", "Pass zum Außen? Jetzt alle drauf", "Pass nach innen? Zu zweit doppeln", "Ball gewonnen? Sofort aufs Tor"],
 "materials": ["2 große Tore", "Hütchen für die Linien", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Alle pressen, sechs Sekunden. Elf gegen elf auf einer Platzhälfte. Rot baut vom Torwart aus auf, und Team Neon presst als ganze Mannschaft. Sechs Sekunden hat Neon für den Ballgewinn, dann geht's sofort nach vorn.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": ball(POS["k1"]),
  "steps": [
   S("Abstoß kurz, der Neuner lenkt nach außen", "Der Torwart von Rot spielt kurz auf den Innenverteidiger. Ab jetzt laufen die sechs Sekunden. Unser Neuner läuft im Bogen an und macht den Weg zum Sechser zu. Bleibt nur der Pass nach außen.",
     zu("b1", POS["r15"], delay=1.4), lauf("n9", (12.5, 34), delay=4.4), lauf("n9", N9A, after=True), lauf("n8", N8A, delay=7.4)),
   S("Pass zum Außenverteidiger: das Signal", "Der Ball geht raus zum Außenverteidiger. Das ist das Signal! Unser Linksaußen sprintet drauf und macht die Linie zu. Der Zehner von Rot kommt entgegen, und unser Außenverteidiger rückt mit raus.",
     zu("b1", POS["r12"], delay=1.2), lauf("n11", N11A, delay=3.6), lauf("r20", R20A, delay=6.6), lauf("n3", N3A, delay=8.4)),
   S("Pass nach innen: zu zweit doppeln", "Unter Druck spielt der Außenverteidiger nach innen. Der Zehner von Rot nimmt an, aber er hat zwei im Nacken. Der Achter geht drauf und nimmt ihm den Ball ab.",
     zu("b1", R20A, delay=1.2), lauf("n3", (22.5, 12), delay=3.2), h.abnehmen("n8", "b1", X(EROB), delay=5.0)),
   S("Kopf hoch, Neuner trifft: Punkt", "Kopf hoch. Der Innenverteidiger von Rot ist noch draußen, der Neuner steht frei. Der Achter spielt ihn an, ein Kontakt, flach ins Eck. Das gibt einen Punkt für Team Neon. Danach beginnt wieder der Torwart von Rot.",
     schau("n8", EROB, N9B, delay=0.4), lauf("n9", N9B, delay=1.4), zu("b1", N9B, delay=3.0), lauf("k1", (1.5, 35), delay=3.4), h.ps("b1", X((-0.6, 30.5)), delay=5.4))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Wir zwingen Rot zum Rückpass und gehen dann voll drauf.", "Rückpass, dann voll drauf",
    "Läuft der Flügelspieler den Innenverteidiger so an, dass der Weg zum Außenverteidiger zu ist, bleibt nur der Rückpass. Dann schiebt die ganze Mannschaft hoch und nimmt die Gegenspieler Mann gegen Mann. Der Torwart hat keinen kurzen Pass mehr und muss lang schlagen. Hinten ist die Kette darauf eingestellt und holt sich den Ball.",
    sp(**V1), ball(POS["k1"]),
    [S("Rechtsaußen macht die Linie zu", "Der Torwart spielt den anderen Innenverteidiger an. Unser Rechtsaußen läuft ihn so an, dass der Pass zum Außenverteidiger zu ist. Er kommt nicht weiter und spielt zurück zum Torwart.",
       zu("b1", POS["r14"], delay=1.2), lauf("n7", (12, 50), bend=-1, delay=3.6), zu("b1", POS["k1"], delay=7.6)),
     S("Rückpass: alle Mann gegen Mann", "Jetzt alle hoch! Der Neuner sprintet auf den Torwart. Achter, Zehner und Sechser nehmen ihre Gegenspieler Mann gegen Mann. Kein kurzer Pass mehr frei.",
       lauf("n9", (5, 27.5), delay=1.6), lauf("n8", (26.5, 19), delay=3.4), lauf("n10", (27, 47), delay=3.6), lauf("n6", (22.5, 27.5), delay=3.8)),
     S("Langer Ball, die Kette fängt ab", "Der Torwart muss lang schlagen, Richtung roter Neuner. Unser Innenverteidiger liest den Ball, ist zuerst da und hat ihn. Ballgewinn, und Neon schaltet sofort um.",
       zu("b1", LANG, delay=1.6), lauf("n4", (36.5, 35.4), delay=2.4))]),
  V("Steigerung", "Und jetzt die Steigerung: Rot spielt mit fünf Mann im Mittelfeld.", "Gegen fünf im Mittelfeld",
    "Die Flügelspieler von Rot lassen sich ins Mittelfeld fallen, dort steht es jetzt fünf gegen drei. Neon schiebt mit allen zur Ballseite und macht dort das Feld klein. Wer den Ball bekommt, wird sofort im Zweikampf gestellt. Die Mittelfeldspieler auf der anderen Seite bleiben bereit für die Verlagerung.",
    sp(**V2), ball(POS["k1"]),
    [S("Fünf im Mittelfeld, Neon schiebt rüber", "Rot hat jetzt fünf Mann im Mittelfeld. Der Torwart spielt den Innenverteidiger an. Neon schiebt mit allen zur Ballseite, und der Neuner lenkt den Ball nach außen.",
       zu("b1", POS["r15"], delay=2.0), lauf("n9", (12.5, 34), delay=4.0), lauf("n9", N9A, after=True), lauf("n8", (27, 20), delay=6.0), lauf("n10", (28.5, 31.5), delay=6.2), lauf("n3", (31, 6), delay=6.4)),
     S("Pass auf den Flügel: Zweikampf", "Der Innenverteidiger spielt den zurückgefallenen Flügelspieler an. Unser Außenverteidiger ist sofort da, aggressiv im Zweikampf, und holt sich den Ball.",
       zu("b1", V2["r17"], delay=1.8), lauf("n11", (24, 12.5), delay=3.0), h.abnehmen("n3", "b1", X((27, 9)), delay=4.4)),
     S("Kopf hoch, steil: Punkt", "Kopf hoch. Der Linksaußen startet hinter die Kette, und der Außenverteidiger spielt ihn steil an. Er zieht in den Strafraum und trifft. Das gibt einen Punkt für Team Neon.",
       schau("n3", (27, 9), (10, 13), delay=0.3), lauf("n11", (10, 13), delay=1.2), zu("b1", (10, 13), delay=3.0),
       h.dr("n11", "b1", X((5.5, 16.5)), delay=5.4), h.ps("b1", X((-0.6, 29)), after=True))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
