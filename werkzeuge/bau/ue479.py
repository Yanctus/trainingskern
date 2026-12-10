import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 01-P8 (U18+, Woche 35 Phase 3). Wellen auf zwei große Tore mit Torhütern. Feldgröße: Text und Ton 50 x 40 Yards
# (46 x 37 m, gerundet 45 x 35 m), die PDF-Skizze schreibt 35 statt 40 Yards in der Breite: Text und Ton gewählt.
# Langes Feld quer (Verhältnis 1,25, knapp unter der Regel, aber so passt die Wellenform auf die Tafel): PDF gegen den
# Uhrzeigersinn gedreht, nicht gespiegelt (PDF oben = links, PDF links = unten). Feld x 12-86, y 4-51, große Tore links
# und rechts, Strafräume als Rechtecke, Mittellinie. Waagrecht etwas gestreckt.
# Teams: PDF pink / Video rot (greift zuerst an) = Team Neon: Zehner 10 und Neuner 9 vorn in der linken Hälfte, zwei
# Verteidiger 5 und 4 vor dem rechten Tor, Anspieler 6 an der rechten oberen Ecke. PDF navy / Video blau = Team Rot, plus
# zehn: Verteidiger 15 und 16 vor dem linken Tor, Neuner 19 und Zehner 20 vorn in der rechten Hälfte, Anspieler 14 an der
# linken unteren Ecke. Zwei Springer (F, neutral), beide Torhüter neutral. Ein Trainer unten an der Mittellinie.
# Ablauf nach Video 0:04-0:30 („3 v 2 central attack“, „work both directions“): Anspieler lang auf die beiden vorn, ein
# Springer kommt dazu, drei gegen zwei, Abschluss; dann die Welle zurück mit dem anderen Springer. Wechsel nach Video
# („rotate players“): ein Verteidiger tauscht mit dem Anspieler an der Ecke. Wertung ergänzt (Original nennt keine).
# Text und Ton sprechen vom Vier gegen zwei, wenn die Verteidiger mit nachrücken; das steht in Fassung 1.
# Fassungen: Key Coaching Point (Ballgewinn -> sofort lang auf die eigenen Stürmer, ein Verteidiger rückt nach, mit dem
# Springer vier gegen zwei) und Progression (ein dritter Verteidiger, der Trainer spielt ein, beide Springer greifen mit
# an: vier gegen drei).
# Kein Sichtkegel im Original (Text, Ton und Video geprüft). Kein Zweikampf (der Ballgewinn ist ein abgefangener Pass).
# Keine Dublette: UE-390 (Welle mit vier gegen zwei), UE-304, UE-458 (Flügelwellen) sind andere Formen.
FX0, FX1, FY0, FY1 = 12, 86, 4, 51
MX, MY = 49, 27.5
T = P("T", "c", 49, 55.3, "T")
ERSATZ = [B("s1", 52.5, 55.8), B("s2", 55, 55.8)]
POS = {"k1": (15.5, 27.5), "r15": (24, 19), "r16": (24, 37), "n10": (34, 15.5), "n9": (34, 39.5),
       "f1": (43, 31), "f2": (55, 27.5), "r19": (64, 15.5), "r20": (64, 39.5), "n5": (74, 19), "n4": (74, 37),
       "k2": (82.5, 27.5), "n6": (89.5, 5.5), "r14": (8.5, 50)}
def tm(i): return "t" if i[0] in "kf" else ("a" if i[0] == "n" else "b")
def lab(i): return "TW" if i[0] == "k" else ("F" if i[0] == "f" else i[1:])
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, tm(i), x, y, lab(i)) for i, (x, y) in d.items()] + [T]
def fu(p, y=None):
    x, y = (POS[p] if isinstance(p, str) else p) if y is None else (p, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0), line(MX, FY0, MX, FY1, dashed=False),
         rect(FX0, 14.5, 12.7, 26), rect(FX1 - 12.7, 14.5, 12.7, 26)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "45 m", "35 m")[:1]   # nur die Länge, rechts steht ein Tor
N10a = (30, 17.5)      # dorthin dribbelt der Zehner
F1a = (37, 27)         # dort bietet sich der Springer an
R16a = (30.5, 31.5)    # dorthin rückt der rote Verteidiger raus
N9a = (29, 38)         # dort bekommt der Neuner den Ball
F2a = (66, 28)
N5a = (70.5, 28)       # der Verteidiger geht auf den Springer
R19a = (74, 17)
# Fassung 1: Ballgewinn, vier gegen zwei
IA = (29.6, 30)        # dort fängt der rote Verteidiger den Pass ab
R15b = (58, 25)        # dorthin rückt der andere rote Verteidiger nach
R19b = (69, 17)
N5b = (73, 21)
R15c = (68, 26.5)
# Fassung 2: drei Verteidiger, vier gegen drei
V2 = dict(r15=(23, 14), r14=(24.5, 30), r16=(23, 46), k1=(14.5, 27.5))
F1d = (40, 24)
F2d = (43, 36)
R14d = (32, 28.5)
N10d = (27, 22)

u = {"title": "Welle hin, Welle zurück", "code": "UE-479", "kind": "Spielform",
 "focuses": ["Zusammenspiel", "Torschuss", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 14, "players_max": 14,
 "field_size": "45 x 35 m",
 "description": "Wellen auf zwei große Tore. In jeder Hälfte stehen zwei Stürmer gegen zwei Verteidiger, dazu kommen zwei Springer. Nach einem langen Ball greifen die beiden vorn mit einem Springer im Drei gegen zwei an. Danach läuft die Welle sofort in die andere Richtung, und erobern die Verteidiger den Ball, kontern sie selbst.",
 "organisation": ["Aufbauen: Ein Feld von 45 mal 35 Metern mit zwei großen Toren, Strafräumen und Mittellinie.",
  "Verteilen: In jeder Hälfte zwei Stürmer des einen Teams gegen zwei Verteidiger des anderen Teams und ein Torwart. An zwei Ecken wartet je ein Anspieler mit Bällen, Neon oben rechts, Rot unten links. Zwei Springer bewegen sich im Mittelfeld. Der Trainer steht mit Bällen an der Mittellinie.",
  "Ablauf: Der Anspieler schlägt den Ball lang auf die eigenen Stürmer. Ein Springer kommt dazu, und es geht drei gegen zwei aufs Tor. Danach startet der andere Anspieler die Welle in die andere Richtung. Erobern die Verteidiger den Ball, spielen sie ihn sofort lang auf ihre Stürmer, und einer von ihnen rückt mit nach.",
  "Wertung: Jeder Treffer gibt einen Punkt für das Team, das trifft. Wechsel: Nach jeder Welle tauscht ein Verteidiger mit dem Anspieler an der Ecke."],
 "organisation_show": ORG,
 "coaching_points": ["Breit werden, die Verteidiger auseinanderziehen", "Mit Ball mutig nach vorn", "Überzahl nutzen, den Freien finden", "Im Strafraum eiskalt abschließen"],
 "materials": ["2 große Tore", "Hütchen für Feld und Strafräume", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Welle hin, Welle zurück. In jeder Hälfte zwei gegen zwei, dazu zwei Springer in der Mitte. Wer angreift, holt sich einen Springer dazu und hat drei gegen zwei. Danach geht's sofort in die andere Richtung.",
 "board": {"lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [B("b1", *fu("n6")), B("b2", *fu("r14"))] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Langer Ball auf den Zehner", "Der Neon-Spieler an der Ecke schlägt den Ball lang auf den Zehner. Vorn verteidigen die beiden Roten ihr Tor zu zweit.",
     ps("b1", fu("n10"), delay=0.6)),
   S("Der Springer kommt: drei gegen zwei", "Der Springer kommt dazu, jetzt sind's drei gegen zwei. Der Zehner dribbelt an, ein Roter muss raus. Also geht der Ball zum Springer.",
     mv("f1", list(F1a), delay=0.4), dr("n10", "b1", list(N10a), delay=2.6), mv("r15", [27, 19.5], delay=3.6), ps("b1", fu(F1a), delay=5.8)),
   S("Querpass, Abschluss: Punkt", "Der zweite Rote rückt auf den Springer. Damit ist der Neuner frei. Querpass, und er schließt ab. Das gibt einen Punkt für Team Neon.",
     mv("r16", list(R16a), delay=0.4), mv("n9", list(N9a), delay=1.6), ps("b1", fu(N9a), delay=2.8), mv("k1", [15, 30.5], delay=4.4),
     ps("b1", [12.4, 31.5], delay=4.8)),
   S("Die Welle läuft zurück", "Jetzt dreht sich die Welle. Der Rote an der anderen Ecke spielt lang auf seinen Zehner. Der zweite Springer kommt ihm entgegen.",
     ps("b2", fu("r20"), delay=1.8), mv("f2", list(F2a), delay=3.6)),
   S("Drei gegen zwei für Rot: Punkt", "Wieder drei gegen zwei. Der Springer zieht einen Verteidiger, der Neuner läuft frei und schließt ab. Punkt für Team Rot. Danach tauscht ein Verteidiger mit dem Anspieler, und Neon startet die nächste Welle.",
     ps("b2", fu(F2a), delay=0.4), mv("n5", list(N5a), delay=1.0), mv("r19", list(R19a), delay=1.6), ps("b2", fu(R19a), delay=2.8),
     mv("k2", [83, 24.5], delay=4.2), ps("b2", [85.6, 23.5], delay=4.6))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Erobern die Verteidiger den Ball, wird sofort umgeschaltet.", "Ballgewinn, sofort kontern",
    "Fängt ein Verteidiger den Ball ab, spielt er ihn sofort lang auf seine Stürmer in der anderen Hälfte. Einer der beiden Verteidiger rückt mit nach, der Springer kommt dazu. So wird aus dem Ballgewinn ein Vier gegen zwei. Wer nachrückt, kommt von hinten und steht so nicht im Abseits.",
    sp(), [B("b1", *fu("n10"))] + ERSATZ,
    [S("Pass abgefangen", "Der Zehner will den Neuner anspielen. Aber der rote Verteidiger läuft in den Pass und hat den Ball.",
       ps("b1", list(IA), delay=1.6), mv("r16", [29, 29.4], delay=2.0)),
     S("Sofort lang, einer rückt nach", "Sofort lang auf den Neuner von Rot in der anderen Hälfte. Der zweite Verteidiger sprintet mit nach vorn, der Springer kommt auch.",
       ps("b1", fu("r19"), delay=0.4), mv("r15", list(R15b), delay=2.4), mv("f2", list(F2a), delay=3.2)),
     S("Vier gegen zwei: Punkt für Team Rot", "Vier gegen zwei. Der Neuner dribbelt an und zieht einen Verteidiger. Dann legt er quer auf den Nachrückenden, und der trifft. Punkt für Team Rot.",
       dr("r19", "b1", list(R19b), delay=0.3), mv("n5", list(N5b), delay=1.6), mv("r15", list(R15c), delay=1.6), ps("b1", fu(R15c), delay=3.6),
       mv("k2", [83, 27], delay=5.2), ps("b1", [85.6, 28.5], delay=5.6))]),
  V("Steigerung", "Und jetzt die Steigerung: Rot verteidigt zu dritt, dafür greifen beide Springer mit an.", "Vier gegen drei",
    "Ein dritter Verteidiger kommt dazu. Der Trainer spielt den Ball ein, und beide Springer helfen dem Team, das angreift. So wird es vier gegen drei, und die Angreifer müssen schneller entscheiden und sauberer kombinieren.",
    sp(**V2), [B("b1", 49.6, 55.9)] + ERSATZ,
    [S("Trainer spielt ein, beide Springer kommen", "Der Trainer spielt den Neuner an. Beide Springer kommen sofort dazu, jetzt sind's vier gegen drei.",
       ps("b1", fu("n9"), delay=0.4), mv("f1", list(F1d), delay=2.6), mv("f2", list(F2d), delay=2.6)),
     S("Über den Springer in die Lücke", "Der Neuner spielt den Springer an, ein Roter rückt raus. Hinter ihm ist Platz. Der Zehner läuft hinein und bekommt den Ball.",
       ps("b1", fu(F1d), delay=0.4), mv("r14", list(R14d), delay=1.6), mv("n10", list(N10d), delay=3.0), ps("b1", fu(N10d), delay=4.4)),
     S("Abschluss: Punkt für Team Neon", "Er schließt sofort ab. Punkt für Team Neon.",
       mv("k1", [14.5, 25], delay=0.4), ps("b1", [12.4, 24.5], delay=0.6))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
