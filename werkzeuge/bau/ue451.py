import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# 06-P10 (U18+, Woche 18 Phase 6). Spielphase: Team Neon (Original blau, 4-2-3-1 ohne Flügel und Spitze) verteidigt mit
# Viererkette, Sechser, Achter und Zehner gegen Team Rot (Original rot, 4-3-3 ohne Innenverteidiger).
# Feld laut Text 60 x 55 Yards (gerundet 55 m tief, 50 m breit); die PDF-Skizze nennt 45 Yards Breite, genommen ist der Text
# (das Video zeigt fast die volle Platzbreite). HALBES FELD QUER mit bau/halbfeld.py (Vorbild ue431.py):
# F = Halbfeld(tief=55, breit=50, tor="links"), großes Tor links wie in PDF und Video, Mittellinie bei 47 m (Mittelkreis rund,
# nur Zierde), dahinter die Linie mit zwei Minitoren und dem Zielspieler. Ausrichtung wie im Original, nicht gedreht.
# Nummern: Neon wie im Original (Kette 3, 5, 4, 2; Sechser 6, Achter 8, Zehner 10). Rot Rolle plus zehn: Außenverteidiger
# 12 und 13, Sechser 16, Achter 18, Zehner 20, Flügel 17 und 21, Neuner 19. Beide Torhüter neutral: k1 im großen Tor,
# k2 = Zielspieler auf der hinteren Linie (im Original der rote Torwart, Label „F“). Ein Trainer unten an der hinteren Linie
# (im Video der Einspieler rechts unten).
# Ablauf nach Ton und Video: Mitte zu (0:25-0:43), Verlagerung, zwei gegen eins gegen den Außenverteidiger, Innenverteidiger
# sichert den Hinterlaufenden (0:43-0:53, 1:18-1:29), Ballgewinn und Konter in zehn Sekunden zum Zielspieler.
# Wertung ergänzt: Treffer ins große Tor = Punkt für Rot; Neon punktet, wenn der Konter in zehn Sekunden beim Zielspieler
# oder in einem Minitor ankommt (Original: „combine with the target player“, Minitore nur gezeichnet).
# Fassungen: Key Coaching Point 1 (Rot in der Außenzone festhalten, gestrichelte Linie wie im Video „Lock them in wide zone“)
# und Key Coaching Point 2 (nach einem Treffer sofort der nächste Ball vom Trainer, Neon muss zurück).
# Sichtkegel: Original „observe play“, „identifying triggers“ (kein Kegel im Video). Nach der Kegel-Regel beim Balleroberer,
# der vor dem ersten Pass nach vorn den Kopf hebt (Grundform und Coaching-Punkt).
# Zweikampf: abnehmen() in der Grundform (Sechser) und im Coaching-Punkt (Achter).
# Keine Dublette: UE-431 (Dreierriegel, Zehn gegen acht mit Mittelzone), UE-437 (11 gegen 11), UE-450 (Flanken) sind andere Formen.
F = hf.Halbfeld(tief=55, breit=50, tor="links")
ML = 47
def X(p): return F(*p)
def fu(p): return hf.am_fuss(F(*p))
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
def schau(who, p, ziel, weit=16, **k): return h.bl(who, hf.richt(X(p), X(ziel), weit), **k)
T = h.P("T", "c", 82, 55.3, "T")
ERSATZ = [h.B("s1", 85.5, 55.8), h.B("s2", 88, 55.8)]
POS = {"k1": (2.5, 25), "n5": (12, 17), "n4": (12, 33), "n3": (17, 5), "n2": (17, 45),
       "n8": (23, 19), "n6": (23, 31), "n10": (33, 26),
       "r19": (18, 25), "r17": (26, 3), "r21": (26, 46), "r18": (30.5, 14.5), "r20": (31, 38), "r16": (39, 25),
       "r12": (42, 6), "r13": (42, 44), "k2": (53.5, 25)}
def sp(**k):
    d = dict(POS); d.update(k)
    out = []
    for i, p in d.items():
        if i[0] == "k":
            out.append(h.P(i, "t", *X(p), "TW" if i == "k1" else "F"))
        else:
            out.append(h.P(i, "a" if i[0] == "n" else "b", *X(p), i[1:]))
    return out + [T]
M0, M1 = X((ML, 0)), X((ML, 50))
LINES = F.linien(mittelkreis=False) + [line(M0[0], M0[1], M1[0], M1[1], dashed=False),
         {"type": "circle", "x": M0[0], "y": F.mitte_y(), "r": 6.9}]
MT = (7, 43)
TORE = [F.tor()] + F.minitore(*MT)
MT_OBEN = X((55.6, MT[0]))
DIMS = F.masslinie("55 m")
# Coaching-Punkt: Außenzone oben, gestrichelte Grenze
A0, A1 = X((18, 12)), X((55, 12))
LINES1 = LINES + [line(A0[0], A0[1], A1[0], A1[1])]
# Steigerung: Neon hat gerade gekontert und steht weit vorn
POS2 = dict(n2=(34, 42), n6=(39, 31.5), n10=(46, 18), n8=(36, 20), n3=(20, 7), n5=(16, 19), n4=(17, 32),
            r21=(41, 48), r20=(27, 41.5), r19=(22, 27), r16=(28, 30), r13=(47, 41))

u = {"title": "Mitte zu gegen drei Spitzen", "code": "UE-451", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 17, "players_max": 17,
 "field_size": "50 x 55 m",
 "description": "Team Neon verteidigt im 4-2-3-1, aber ohne Flügelspieler und Spitze, gegen Team Rot im 4-3-3 ohne Innenverteidiger. Rot will durch die Mitte, Neon macht sie eng und lenkt das Spiel nach außen. Dort wird es zwei gegen eins gegen den Außenverteidiger, und der Innenverteidiger sichert. Erobert Neon den Ball, bleiben zehn Sekunden für den Konter zum Zielspieler.",
 "organisation": ["Aufbauen: Ein Feld von 55 Metern Tiefe und 50 Metern Breite, vom großen Tor bis kurz hinter die Mittellinie. Auf der hinteren Linie stehen zwei Minitore, dazwischen ein neutraler Zielspieler.",
  "Verteilen: Team Neon mit Torwart, Viererkette, Sechser, Achter und Zehner. Team Rot mit zwei Außenverteidigern, Sechser, Achter, Zehner, zwei Flügelspielern und einem Neuner. Der Trainer steht mit vielen Bällen an der hinteren Linie.",
  "Ablauf: Der Trainer spielt Rot an. Rot greift das große Tor an und sucht den Weg durch die Mitte. Neon steht eng, stellt die Passwege zu und schiebt zur Ballseite. Nach dem Ballgewinn kontert Neon sofort.",
  "Wertung: Ein Treffer ins große Tor gibt einen Punkt für Team Rot. Kommt Neon nach dem Ballgewinn in zehn Sekunden zum Zielspieler oder trifft ein Minitor, gibt das einen Punkt für Team Neon. Danach bringt der Trainer sofort den nächsten Ball zu Rot."],
 "organisation_show": ORG,
 "coaching_points": ["Eng an die Spitze, nicht aufdrehen lassen", "Sechser und Achter, erst den Passweg zu", "Außenverteidiger stellt, Innenverteidiger sichert", "Ball erobert? Kopf hoch und sofort nach vorn"],
 "materials": ["1 großes Tor", "2 Minitore", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Mitte zu gegen drei Spitzen. Team Neon verteidigt mit Viererkette, Sechser, Achter und Zehner gegen acht Rote. Rot will durch die Mitte. Neon macht die Mitte eng, lenkt das Spiel nach außen und holt sich dort den Ball.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(),
  "balls": [h.B("b1", 82.6, 55.9)] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Trainer spielt ein, Neon wird eng", "Der Trainer spielt den roten Sechser an. Unser Zehner geht ihm entgegen. Dahinter rücken Sechser und Achter zusammen und stellen die Passwege zu den Roten im Mittelfeld zu.",
     zu("b1", POS["r16"], delay=0.4), lauf("n10", (35.5, 27), delay=3.0), lauf("n8", (24, 21), delay=5.6), lauf("n6", (24, 29.5), delay=5.8)),
   S("Raus nach außen, alle schieben mit", "Durch die Mitte geht nichts, also spielt er raus zum Außenverteidiger. Jetzt wird's anstrengend. Sechser und Achter schieben rüber, der Zehner macht den Rückpass zu, und die Kette rückt mit.",
     zu("b1", POS["r13"], delay=1.6), lauf("n6", (26, 35), delay=5.4), lauf("n8", (24.5, 28), delay=5.6), lauf("n10", (35, 33), delay=6.4),
     lauf("n2", (19, 44.5), delay=8.4), lauf("n4", (13, 36), delay=8.6), lauf("n5", (13, 24), delay=8.8)),
   S("Zwei gegen eins, Innenverteidiger sichert", "Der Ball geht weiter auf den Flügelspieler, und der Außenverteidiger hinterläuft. Zwei gegen einen. Unser Außenverteidiger geht eng ran. Der Innenverteidiger schiebt raus und nimmt den Hinterlaufenden.",
     zu("b1", POS["r21"], delay=0.6), h.mv("r13", X((30, 49.5)), delay=3.2), lauf("r13", (20, 49.5), after=True),
     lauf("n2", (22.5, 45.5), delay=5.4), lauf("n4", (17, 46), delay=7.8)),
   S("Der Sechser nimmt ihm den Ball ab", "Außen ist kein Durchkommen, also zieht der Flügelspieler nach innen. Da wartet schon der Sechser. Er geht dazwischen und nimmt ihm den Ball ab.",
     h.dr("r21", "b1", X((24, 41)), delay=1.4), abnehmen("n6", "b1", X((24.5, 35)), delay=4.6)),
   S("Zehn Sekunden, zum Zielspieler: Punkt", "Jetzt laufen die zehn Sekunden. Kopf hoch, der Sechser spielt den Zehner an. Der legt mit einem Kontakt weiter zum Zielspieler. Das gibt einen Punkt für Team Neon. Danach kommt der nächste Ball vom Trainer zu Rot.",
     schau("n6", (24.5, 35), (35, 33), delay=0.8), zu("b1", (35, 33), delay=2.6), zu("b1", POS["k2"], after=True, delay=0.6))],
  "dims": DIMS},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Drängt Rot nach außen, hält Neon es dort fest.", "Rot außen festhalten",
    "Neon lässt Rot bewusst nach außen spielen und schließt dann die Tür. Der Zehner stellt den Weg zurück in die Mitte zu, Achter und Außenverteidiger gehen auf die Roten in der Außenzone. So kommt Rot nicht mehr raus. Der Ball wird außen erobert, und von dort ist der Weg zum Konter kurz.",
    sp(), [h.B("b1", *fu(POS["r12"]))] + ERSATZ,
    [S("Ball außen, Neon schiebt rüber", "Der rote Außenverteidiger hat den Ball in der Außenzone. Alles schiebt rüber. Der Zehner stellt sich in den Weg zurück zur Mitte. Der Achter geht zum roten Achter und unser Außenverteidiger zum Flügelspieler.",
       lauf("n10", (38, 11), delay=2.6), lauf("n8", (26, 14.5), delay=5.6), lauf("n3", (21, 5), delay=8.0), lauf("n6", (24, 23), delay=8.2),
       lauf("n5", (14, 15), delay=8.4)),
     S("Nur noch die Linie lang", "Es bleibt nur der Pass die Linie lang. Unser Außenverteidiger ist sofort dran, und der Achter doppelt von innen. Zwei gegen einen in der Außenzone.",
       zu("b1", POS["r17"], delay=0.6), lauf("n3", (23.5, 4.5), delay=3.0), lauf("n8", (26.5, 8.5), delay=4.4)),
     S("Der Achter erobert den Ball", "Der Flügelspieler kommt nicht mehr raus. Der Achter nimmt ihm den Ball ab und dreht weg vom Gegner.",
       abnehmen("n8", "b1", X((28.5, 6.5)), delay=2.0)),
     S("Schnell raus ins Minitor: Punkt", "Kopf hoch. Der Zehner steht schon frei und bekommt den Ball. Er zieht nach vorn und trifft ins Minitor. Das gibt einen Punkt für Team Neon.",
       schau("n8", (28.5, 6.5), (38, 11), delay=0.2), zu("b1", (38, 11), delay=1.4), h.dr("n10", "b1", X((50, 14)), delay=3.6),
       h.ps("b1", MT_OBEN, after=True))],
    lines=LINES1, dims=DIMS),
  V("Steigerung", "Und jetzt die Steigerung: Nach jedem Treffer spielt der Trainer sofort den nächsten Ball zu Rot.", "Sofort der nächste Ball",
    "Nach jedem Treffer bringt der Trainer ohne Pause einen neuen Ball, meistens auf einen freien Roten. Neon steht nach dem Konter noch weit vorn und muss sofort umschalten. Alle laufen zurück hinter den Ball, schieben zur Ballseite und stellen wieder eng. Wer überspielt ist, sprintet zurück und deckt den Raum hinter dem Mitspieler.",
    sp(**POS2), [h.B("b1", 82.6, 55.9)] + ERSATZ,
    [S("Neuer Ball, alle zurück", "Neon hat gerade gepunktet und steht weit vorn. Sofort spielt der Trainer den nächsten Ball auf den freien Flügelspieler. Jetzt alle zurück. Der Außenverteidiger und der Sechser sprinten hinter den Ball.",
       zu("b1", POS2["r21"], delay=4.4), lauf("n2", (24.5, 46.5), delay=7.6), lauf("n6", (25.5, 35.5), delay=7.8), lauf("n10", (38, 27), delay=8.4),
       lauf("n4", (14, 36), delay=8.6), lauf("n8", (24.5, 23), delay=8.8)),
     S("Der Außenverteidiger stellt", "Der Flügelspieler zieht an. Unser Außenverteidiger steht wieder zwischen ihm und dem Tor und geht eng ran. Innen läuft der rote Neuner in den Strafraum, und der Innenverteidiger geht mit.",
       h.dr("r21", "b1", X((32, 48)), delay=0.6), lauf("n2", (27, 46.5), delay=2.6), lauf("r19", (14, 30), delay=5.4), lauf("n4", (11, 33), delay=6.0)),
     S("Nur zurück, Neon steht wieder", "Vorbei kommt er nicht, also spielt er zurück zum roten Zehner. Neon steht wieder eng, Sechser und Achter haben die Mitte zu. Der Überfall ist abgewehrt.",
       lauf("r20", (34.5, 41.5), delay=0.4), zu("b1", (34.5, 41.5), delay=1.8), lauf("n6", (25.5, 37.5), delay=4.4), lauf("n8", (24, 29), delay=6.0))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
