import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# 06-P12 (U18+, Woche 34 Phase 5). Viererkette mit Torwart gegen fünf Angreifer (Dreiersturm plus zwei Außenverteidiger).
# Feld 40 Yards tief, 45 Yards breit (37 x 41 m, gerundet 35 m tief, 40 m breit) mit großem Tor, außen je ein schmaler
# Streifen für die roten Außenverteidiger, am anderen Ende eine Zone für zwei Springer und dahinter zwei Minitore.
# HALBES FELD QUER mit bau/halbfeld.py wie ue467.py: F = Halbfeld(tief=35, breit=40, tor="links"). Lage wie im PDF
# (Tor links), nicht gedreht. Strafraum wie im PDF schmaler als echt (26 statt 40 m breit), Tiefe 16,5 m, Torraum und Bogen
# echt. Streifen und Zonen nur beschrieben („schmal“), Maße aus Yards passen nicht sauber zu den gerundeten Metern.
# Teams: verteidigende Kette (PDF pink, Video weiß) = Team Neon mit Torwart n1. Angreifer (gold) = Team Rot plus zehn nach
# Rolle: Neuner 19, Flügel 21 und 17, Außenverteidiger 12 und 13. Die zwei Stützspieler (PDF blau 8 und 4) = Springer (F).
# NUMMERN: Neon Außenverteidiger 3 und 2, Innenverteidiger 4 und 5 (im PDF 6 und 5).
# Ein Trainer statt zwei: unten an der Seitenlinie am anderen Ende, er spielt den Springer an (wie im PDF der rechte Trainer).
# Ablauf nach PDF, Ton und Video: Trainer -> Springer -> Flügel (Rot mit zwei Kontakten über die Springer), der
# Außenverteidiger ist schnell dran, die Kette schiebt zur Ballseite, Ball auf den roten Außenverteidiger im Streifen,
# Herausrücken und Ballgewinn.
# Wertung ergänzt: Treffer ins große Tor = Punkt für Team Rot. Neon spielt nach Ballgewinn über einen Springer (direkt,
# „target players on one touch“) und schließt auf die Minitore ab = Punkt für Team Neon (Minitore im PDF ohne Regel).
# Fassungen: PDF/Ton „recognising when to squeeze play … to avoid offside“ (Rückpass, die Kette schiebt hoch, der Neuner
# muss zurück) als Coaching-Punkt, Progression 1 (Flügel dürfen nach innen ziehen, Überzahl in der Mitte) als Steigerung.
# Progression 2 und 3 nicht gebaut (nur zwei Fassungen erlaubt).
# Sichtkegel: Kein Sichtkegel im Original (Text, Ton und Video geprüft; dort nur Kommunikation und Körperhaltung).
# Zweikampf: abnehmen() in der Grundform (Außenverteidiger gegen den roten Außenverteidiger) und in der Steigerung
# (Innenverteidiger gegen den Flügel, der nach innen zieht).
# Keine Dublette: UE-467 (Kette schiebt zur Linie, sechs Angreifer), UE-440, UE-451, UE-206 sind andere Formen.
F = hf.Halbfeld(tief=35, breit=40, tor="links")   # Tor links (x 10), Ende mit Minitoren rechts (x 90), y 3-52
def X(p): return F(*p)
def fu(p): return hf.am_fuss(F(*p))
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
T = h.P("T", "c", 86, 55.3, "T")
ERSATZ = [h.B("s1", 82.5, 55.8), h.B("s2", 80, 55.8)]
POS = {"n1": (1.5, 20), "n3": (16, 6), "n4": (12.5, 13), "n5": (12.5, 27), "n2": (16, 34),
       "r19": (16, 20), "r21": (20.5, 9), "r17": (19, 29.5), "r12": (24, 1), "r13": (24, 38.5),
       "f1": (28, 14), "f2": (28, 27.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [h.P(i, {"n": "a", "r": "b", "f": "t"}[i[0]], *X(p), "TW" if i == "n1" else ("F" if i[0] == "f" else i[1:])) for i, p in d.items()] + [T]
qm = 20
W = __import__("math").degrees(__import__("math").acos(5.5 / 9.15))
def gl(d0, q0, d1, q1):
    a, b = X((d0, q0)), X((d1, q1))
    return line(a[0], a[1], b[0], b[1])
LINES = (F.linien(strafraum=False, bogen=False, mittelkreis=False)
         + [F._rect(0, 16.5, qm - 13, qm + 13), F._rect(0, 5.5, qm - 9.15, qm + 9.15)] + F._bogen(11, qm, 9.15, -W, W, 6)
         + [gl(0, 4.5, 35, 4.5), gl(0, 35.5, 35, 35.5), gl(26, 4.5, 26, 35.5), gl(30.5, 0, 30.5, 40)])
TORE = [F.tor()] + F.minitore(13, 27.5)
DIMS = F.masslinie("35 m")
TB = [86.6, 55.9]
# Grundform
DRAUF = {"n3": (18, 10.5), "n4": (13.5, 12.5), "n5": (13, 21.5), "n2": (14.5, 28.5)}
R12 = (19, 2.5)
EROB = (21, 6)
LAUF3 = (29, 9)
# Coaching-Punkt
HOCH = {"n3": (20.5, 6.5), "n4": (17, 13), "n5": (17, 24), "n2": (20, 31)}
# Steigerung
INNEN = (17, 15.5)

u = {"title": "Vier gegen fünf, eng bleiben", "code": "UE-476", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 12, "players_max": 12,
 "field_size": "35 x 40 m",
 "description": "Die Viererkette von Team Neon verteidigt mit Torwart gegen fünf Angreifer von Team Rot. Rot greift mit drei Stürmern an, die zwei Außenverteidiger rücken außen mit auf. Die Kette ist schnell am Ball, schiebt zur Ballseite und bleibt eng. Nach dem Ballgewinn spielt Neon über einen Springer und schließt auf die Minitore ab.",
 "organisation": ["Aufbauen: Ein Feld von 35 mal 40 Metern mit großem Tor und Strafraum. Außen je ein schmaler Streifen. Am anderen Ende eine schmale Zone für zwei Springer, dahinter zwei Minitore.",
  "Verteilen: Team Neon mit Torwart und Viererkette. Team Rot mit Neuner, zwei Flügelspielern und zwei Außenverteidigern, die in den Streifen außen starten. Zwei Springer in ihrer Zone, der Trainer steht mit Bällen am anderen Ende.",
  "Ablauf: Der Trainer spielt einen Springer an, der legt auf Rot ab. Rot spielt fünf gegen vier aufs große Tor und darf die Springer mit zwei Kontakten nutzen. Neon schiebt zur Ballseite und bleibt eng. Nach dem Ballgewinn spielt Neon einen Springer an, der direkt zurücklegt.",
  "Wertung und Wechsel: Ein Treffer ins große Tor gibt einen Punkt für Team Rot. Trifft Neon nach dem Ballgewinn ins Minitor, gibt das einen Punkt für Team Neon. Danach spielt der Trainer den nächsten Ball ein, nach einigen Minuten wechseln die Angreifer."],
 "organisation_show": ORG,
 "coaching_points": ["Schnell drauf, eng am Mann", "Alle schieben zur Ballseite", "Rückpass? Gemeinsam hochschieben", "Torwart und Innenverteidiger reden"],
 "materials": ["1 großes Tor", "2 Minitore", "Hütchen für die Zonen", "Leibchen in drei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Vier gegen fünf, eng bleiben. Unsere Viererkette verteidigt mit Torwart gegen fünf Angreifer. Vorn drei Stürmer, außen rücken zwei Außenverteidiger mit auf. Die Kette ist schnell am Ball und bleibt zusammen.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(),
  "balls": [h.B("b1", *TB)] + ERSATZ,
  "steps": [
   S("Einspielen über den Springer", "Der Trainer spielt den Springer an. Der legt ab auf den roten Flügelspieler.",
     zu("b1", POS["f1"], delay=0.4), zu("b1", POS["r21"], after=True)),
   S("Schnell drauf, die Kette schiebt rüber", "Sofort geht unser Außenverteidiger drauf. Er steht innen und lässt ihn nicht in die Mitte. Die anderen drei schieben zur Ballseite. Der Torwart redet mit.",
     lauf("n3", DRAUF["n3"], delay=0.3), lauf("n4", DRAUF["n4"], delay=1.0), lauf("n5", DRAUF["n5"], delay=1.2),
     lauf("n2", DRAUF["n2"], delay=1.4), lauf("n1", (1.5, 17), delay=1.6)),
   S("Raus auf den Außenverteidiger", "Der rote Außenverteidiger kommt im Streifen nach vorn und kriegt den Ball. Der Flügelspieler zieht in die Mitte. Unser Außenverteidiger geht raus, der Innenverteidiger sichert hinter ihm.",
     lauf("r12", R12, delay=0.3), zu("b1", R12, delay=1.6), lauf("r21", (16.5, 16), delay=2.4),
     lauf("n3", (17.5, 5), delay=2.6), lauf("n4", (14.5, 10), delay=3.0)),
   S("Ball erobert", "Er ist schnell da, bleibt torseitig und holt sich den Ball.",
     h.abnehmen("n3", "b1", X(EROB), delay=0.4)),
   S("Doppelpass, Minitor: Punkt", "Jetzt der Springer. Der legt direkt zurück in den Lauf, und unser Außenverteidiger schießt ins Minitor. Das gibt einen Punkt für Team Neon. Dann kommt der nächste Ball vom Trainer.",
     zu("b1", POS["f1"], delay=0.3), lauf("n3", LAUF3, delay=0.9), zu("b1", LAUF3, delay=2.6), h.ps("b1", X((35.4, 13)), after=True))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Spielt Rot zurück, schiebt die ganze Kette hoch.", "Rückpass, Kette schiebt hoch",
    "Spielt Rot den Ball zurück zum Springer, ist das das Zeichen. Die ganze Kette schiebt gemeinsam ein paar Meter hoch. Der rote Neuner muss mit zurück, sonst steht er abseits. So steht Rot weiter weg vom Tor.",
    sp(), [h.B("b1", *fu(POS["r21"]))] + ERSATZ,
    [S("Rückpass zum Springer", "Der Flügelspieler kommt nicht weiter und spielt zurück zum Springer.",
       zu("b1", POS["f1"], delay=0.4)),
     S("Die Kette schiebt gemeinsam hoch", "Das ist das Zeichen. Alle vier schieben zusammen hoch. Der Neuner muss mit zurück, sonst steht er abseits.",
       *[lauf(i, p, delay=round(0.3 + 0.15 * n, 2)) for n, (i, p) in enumerate(HOCH.items())], lauf("r19", (20, 19), delay=1.6))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die Steigerung: Die Flügelspieler dürfen nach innen ziehen.", "Flügel zieht nach innen",
    "Jetzt dürfen die Flügelspieler mit dem Ball nach innen ziehen. Dann wird es in der Mitte eng, und Rot hat dort mehr Leute. Der Innenverteidiger geht drauf, die anderen schieben ein und decken die Lücken. Außen darf es auch mal frei sein.",
    sp(), [h.B("b1", *fu(POS["r21"]))] + ERSATZ,
    [S("Der Flügel zieht nach innen", "Der Flügelspieler dribbelt nach innen. Unser Außenverteidiger schiebt mit ein, die anderen machen die Mitte eng.",
       h.dr("r21", "b1", X(INNEN), delay=0.3), lauf("n3", (15, 9), delay=0.6), lauf("n5", (12, 21), delay=0.8), lauf("n2", (13.5, 27.5), delay=1.0)),
     S("Innenverteidiger geht drauf", "Jetzt geht der Innenverteidiger raus und holt sich den Ball. Hinter ihm ist alles zu.",
       h.abnehmen("n4", "b1", X((19, 12)), delay=0.4))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
