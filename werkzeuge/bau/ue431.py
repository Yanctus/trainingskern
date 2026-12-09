import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# 11-P13 (U18+, Woche 8 Phase 4). Zehn Feldspieler greifen an, acht Feldspieler plus Torwart verteidigen. Feld 60 Yards tief
# (55 m) in voller Breite: großes Tor mit Strafraum, eine Mittelzone von 30 x 30 Yards (gerundet 25 x 25 m) zwischen
# Strafraum und Mittellinie, dahinter noch ein Streifen mit zwei Minitoren auf der Grundlinie.
# HALBES FELD QUER mit bau/halbfeld.py (Regel in AUFTRAG.md, Vorbild ue352.py / ue366.py): F = Halbfeld(tief=55, tor="links").
# Trainiert wird das verteidigende Team (PDF pink) = Team Neon. Es verteidigt das große Tor LINKS und kontert nach rechts
# auf die Minitore (Team Neon spielt wie überall nach rechts). Gegenüber dem PDF (Tor unten) im Uhrzeigersinn gedreht,
# nicht gespiegelt (PDF links = oben). Die Mittellinie liegt bei 47 m, der Mittelkreis ist rund gezeichnet (nur Zierde).
# Die Mittelzone hat drei gestrichelte Seiten, die vierte Seite ist die Mittellinie (wie im PDF).
# Nummern passend zur Sprache: Team Neon 4-3-3-Rumpf mit Torwart, Außenverteidiger 2 und 3, Innenverteidiger 4 und 5,
# Dreier-Mittelfeld 6 (zentral, im PDF die 4), 8 und 10, vorn die 9 (PDF pink 6 -> 4, pink 4 -> 6).
# PDF blau (Angreifer) -> Team Rot, alle Nummern plus zehn (12-21), im Text über die Rolle angesprochen.
# Ein Trainer statt zwei: unten an der Seitenlinie an der Mittellinie. Er spielt deshalb den Außenverteidiger auf seiner
# Seite an (im PDF kommt der Ball vom Trainer hinter der Grundlinie auf den anderen Außenverteidiger; die Form ist symmetrisch).
# Ablauf nach PDF, Ton und Video (0:08-0:32): Trainer spielt ein, Rot muss in der Zone zweimal kombinieren, die drei
# Mittelfeldspieler von Neon bleiben eng, einer geht drauf, zwei sichern; nach dem Ballgewinn in sechs Sekunden ins Minitor.
# Wertung ergänzt: Treffer ins große Tor = Punkt für Team Rot (im Original nur der Konter genannt).
# Fassungen: Progression 1 (ein roter Mittelfeldspieler wird zweiter Innenverteidiger, in der Zone drei gegen drei; wer geht
# auf den tiefen Mann?) und Progression 2 (der rote Neuner lässt sich hinter die drei fallen; Passweg zustellen).
# Sichtkegel: Im Original kein Scannen (Text, Ton und Video geprüft; die dunklen Kreise im Video sind nur Hervorhebungen).
# Ergänzt nach der Kegel-Regel (nur wer danach selbst passt): Der Balleroberer nimmt vor dem Steilpass den Kopf hoch.
# Zweikampf: abnehmen() in der Grundform (der Zehner gewinnt den Ball am Mann). In den Fassungen werden Pässe abgefangen
# (mv + ps, kein Zweikampf).
# Keine Dublette: UE-361 (drei im Zentrum, kleines Feld mit vier Minitoren) und UE-238 (11-P9, Konter zu dritt) sind andere Formen.
F = hf.Halbfeld(tief=55, breit=65, tor="links")   # Tor links (x 10), Grundlinie mit Minitoren rechts (x 90), y 3-52
ML = 47                                            # Mittellinie, Meter vor der Torlinie
def X(p): return F(*p)                 # Meter -> Tafel
def fu(p): return hf.am_fuss(F(*p))    # Pass zum Spieler / Ball am Fuß
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
def schau(who, p, ziel, weit=18, **k): return h.bl(who, hf.richt(X(p), X(ziel), weit), **k)
T = h.P("T", "c", 80, 55.3, "T")       # unten an der Seitenlinie, kurz hinter der Mittellinie
ERSATZ = [h.B("s1", 83.5, 55.8), h.B("s2", 86, 55.8)]
POS = {"n1": (2.5, 32.5), "n5": (14, 22), "n4": (14, 43), "n3": (20, 7), "n2": (20, 58),
       "n6": (24, 32.5), "n10": (29, 21), "n8": (29, 44), "n9": (46, 32.5),
       "r19": (19, 32.5), "r17": (27, 5), "r21": (27, 60), "r18": (34, 24), "r20": (34, 39.5),
       "r14": (41, 24), "r16": (41, 41), "r12": (45, 7), "r13": (45, 58), "r15": (51.5, 32.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [h.P(i, "a" if i[0] == "n" else "b", *X(p), "TW" if i == "n1" else i[1:]) for i, p in d.items()] + [T]
# Mittelzone: 21 bis 47 m vor dem Tor, 26 m breit in der Platzmitte. Die Seite an der Mittellinie ist die Mittellinie selbst.
Z0, Z1 = X((21, 19.5)), X((ML, 45.5))
M0, M1 = X((ML, 0)), X((ML, 65))
LINES = F.linien(mittelkreis=False) + [line(M0[0], M0[1], M1[0], M1[1], dashed=False),
         {"type": "circle", "x": M0[0], "y": F.mitte_y(), "r": 6.9},
         line(Z0[0], Z0[1], Z1[0], Z0[1]), line(Z0[0], Z1[1], Z1[0], Z1[1]), line(Z0[0], Z0[1], Z0[0], Z1[1])]
MT = (12, 53)                          # Minitore auf der Grundlinie (q in Metern)
TORE = [F.tor()] + F.minitore(*MT)
MT_OBEN, MT_UNTEN = X((55.6, MT[0])), X((55.6, MT[1]))   # Ball im Minitor
DIMS = F.masslinie("55 m")
# Fassung 1: ein roter Mittelfeldspieler fällt aus der Zone und wird zweiter Innenverteidiger
V1 = dict(r15=(51.5, 22), r16=(51.5, 43), r14=(41, 31))
FANG1 = (37, 27.3)     # dort läuft der Zehner in den Pass
# Fassung 2: der Achter rückt raus, der rote Neuner fällt in seinen Rücken, der Sechser stellt den Passweg zu
FANG2 = (30.6, 45)

u = {"title": "Enger Dreierriegel im Zentrum", "code": "UE-431", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 19, "players_max": 19,
 "field_size": "65 x 55 m",
 "description": "Zehn Angreifer von Team Rot spielen gegen acht Feldspieler und den Torwart von Team Neon. Rot muss in der Mittelzone zweimal kombinieren, bevor es Richtung großes Tor weitergeht, und hat dort einen Mann mehr. Die drei Mittelfeldspieler von Neon stehen eng, einer geht drauf, zwei sichern. Holen sie den Ball, bleiben sechs Sekunden für den Konter auf zwei Minitore.",
 "organisation": ["Aufbauen: Ein Feld von 55 Metern Tiefe in voller Platzbreite, vom großen Tor bis kurz hinter die Mittellinie. Dort stehen auf der Grundlinie zwei Minitore. Zwischen Strafraum und Mittellinie ist eine Mittelzone von 25 mal 25 Metern markiert.",
  "Verteilen: Team Neon mit Torwart, Viererkette, drei Mittelfeldspielern in der Zone und einem Neuner. Team Rot mit zehn Feldspielern, davon vier in der Zone, dazu ein Innenverteidiger, zwei Außenverteidiger, zwei Flügelspieler und ein Neuner. Der Trainer steht mit vielen Bällen an der Mittellinie.",
  "Ablauf: Jeder Angriff beginnt beim Trainer, er spielt einen Außenverteidiger von Rot an. Rot muss in der Zone zweimal kombinieren und greift dann das große Tor an. Die drei Mittelfeldspieler von Neon machen die Mitte eng und erobern den Ball. Danach kontert Neon sofort auf die Minitore.",
  "Wertung: Ein Treffer ins große Tor gibt einen Punkt für Team Rot. Trifft Team Neon nach dem Ballgewinn innerhalb von sechs Sekunden ein Minitor, gibt das einen Punkt für Team Neon. Danach bringt der Trainer sofort den nächsten Ball."],
 "organisation_show": ORG,
 "coaching_points": ["Eng bleiben, die Mitte gehört uns", "Einer geht drauf, zwei sichern dahinter", "Den Pass kommen sehen und früh starten", "Ball erobert? Erster Pass nach vorn"],
 "materials": ["1 großes Tor", "2 Minitore", "Hütchen für die Mittelzone", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Enger Dreierriegel im Zentrum. Team Rot greift mit zehn Feldspielern an und muss in der Mittelzone zweimal kombinieren. Dort stehen unsere drei Mittelfeldspieler gegen vier. Sie bleiben eng, holen sich den Ball und kontern auf die Minitore.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [h.B("b1", 80.6, 55.9)] + ERSATZ,
  "steps": [
   S("Trainer spielt ein, Rot baut auf", "Der Trainer spielt den roten Außenverteidiger an der Mittellinie an. Der spielt flach in die Zone auf seinen Mittelfeldspieler. Unsere drei rücken zusammen und schieben zum Ball.",
     zu("b1", POS["r13"], delay=0.4), zu("b1", POS["r16"], delay=4.6),
     lauf("n6", (26, 35.5), delay=8.2), lauf("n8", (30.5, 46), delay=8.4), lauf("n10", (30, 24.5), delay=8.6)),
   S("Erster Pass in der Zone", "Zweimal muss Rot in der Zone kombinieren, erst dann darf es nach vorn gehen. Der erste Pass geht quer zum Nebenmann. Der Dreierriegel schiebt mit rüber, und keiner rennt raus.",
     zu("b1", POS["r14"], delay=5.4), lauf("n6", (26, 30.5), delay=8.0), lauf("n10", (30.5, 21.5), delay=8.2), lauf("n8", (30, 41), delay=8.4)),
   S("Zweiter Pass, jetzt wird's eng", "Jetzt der zweite Pass, steil auf den Roten zwischen den Linien. Das ist der Moment. Der Sechser sichert schräg dahinter, der Achter rückt ein.",
     zu("b1", POS["r18"], delay=0.8), lauf("r14", (39.5, 30), delay=2.4), lauf("n6", (28.5, 28.5), delay=5.2), lauf("n8", (30, 37), delay=7.2)),
   S("Der Zehner erobert den Ball", "Der Rote nimmt mit dem Rücken zu unserem Tor an und kann nicht aufdrehen. Der Zehner ist sofort dran, nimmt ihm den Ball ab und geht mit dem ersten Kontakt weg von ihm.",
     abnehmen("n10", "b1", X((33.5, 17)), delay=4.2)),
   S("Kopf hoch, steil auf den Neuner", "Ab jetzt laufen die sechs Sekunden. Kopf hoch! Vorn startet der Neuner in den freien Raum, und der Zehner spielt ihn sofort steil an.",
     schau("n10", (33.5, 17), (50.5, 15), delay=2.0), lauf("n9", (50.5, 15), delay=3.2), zu("b1", (50.5, 15), delay=6.0)),
   S("Ins Minitor: Punkt", "Der Neuner nimmt den Ball mit und schiebt ins Minitor ein. Das gibt einen Punkt für Team Neon. Danach spielt der Trainer den nächsten Ball wieder zu den Roten.",
     h.dr("n9", "b1", X((54, 13)), delay=0.3), h.ps("b1", MT_OBEN, after=True))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Ein roter Mittelfeldspieler baut hinten mit auf, in der Zone steht es drei gegen drei.", "Drei gegen drei in der Zone",
    "Ein Mittelfeldspieler von Team Rot fällt aus der Zone und wird zweiter Innenverteidiger. In der Zone ist es jetzt drei gegen drei. Das macht es den dreien von Neon erst einmal leichter, die Position zu halten und Pässe abzulaufen. Die Frage ist nur, wer auf den tiefen Roten rausrückt und wann. Die anderen zwei schließen hinter ihm.",
    sp(**V1), [h.B("b1", *fu(V1["r16"]))] + ERSATZ,
    [S("Zwei Rote bauen hinten auf", "Hinten stehen jetzt zwei rote Innenverteidiger, einer von ihnen kommt aus der Zone. Sie spielen sich den Ball quer zu. In der Zone steht es damit drei gegen drei.",
       zu("b1", V1["r15"], delay=5.6)),
     S("Pass in die Zone, Sechser rückt raus", "Der Ball kommt flach in die Zone auf den tiefen Roten. Wer geht drauf? Der Sechser, er steht am nächsten. Zehner und Achter rücken hinter ihm zusammen.",
       zu("b1", V1["r14"], delay=0.4), lauf("n6", (37.5, 32.5), delay=3.8), lauf("n10", (31, 28.5), delay=6.4), lauf("n8", (30.5, 37), delay=6.6)),
     S("Pass nach vorn abgefangen", "Der Rote hat den Sechser im Nacken und muss schnell abspielen. Er will nach vorn auf seinen Mitspieler. Der Zehner hat es kommen sehen, startet in den Pass und hat den Ball.",
       zu("b1", FANG1, delay=6.0), lauf("n10", FANG1, delay=6.2)),
     S("Steil auf den Neuner: Punkt", "Kopf hoch und nach vorn. Der Neuner läuft dem Innenverteidiger in den Rücken und kriegt den Ball in den Lauf. Er schiebt ins Minitor ein. Punkt für Team Neon.",
       schau("n10", FANG1, (50.5, 13), delay=0.3), lauf("n9", (50.5, 13), delay=1.4), zu("b1", (50.5, 13), delay=3.8),
       h.dr("n9", "b1", X((54, 12.5)), delay=6.6), h.ps("b1", MT_OBEN, after=True))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung: Der rote Neuner darf sich in den Rücken unserer drei fallen lassen.", "Neuner fällt in die Zone",
    "Der Neuner von Team Rot darf sich jetzt in die Zone fallen lassen, in den Raum hinter den dreien von Neon. Rückt einer zur falschen Zeit raus, ist dieser Pass offen. Die drei müssen also klären, wer presst, wer absichert und wer den Passweg in den Rücken zustellt. Hier rückt der Achter raus, und der Sechser sichert.",
    sp(), [h.B("b1", *fu(POS["r13"]))] + ERSATZ,
    [S("Achter rückt raus, Neuner kommt", "Der rote Außenverteidiger hat den Ball, sein Mittelfeldspieler bietet sich an. Der Achter rückt auf ihn raus. In seinem Rücken wird Raum frei, und genau da hinein lässt sich der rote Neuner fallen.",
       lauf("n8", (37.5, 43), delay=4.6), lauf("r19", (26, 41), delay=9.4)),
     S("Der Sechser stellt den Passweg zu", "Wer sichert jetzt? Der Achter ist draußen, also schiebt der Sechser rüber, genau in den Passweg zum Neuner. Der Zehner rückt in die Mitte nach.",
       lauf("n6", (30, 41.5), delay=2.6), lauf("n10", (28.5, 30), delay=7.2)),
     S("Pass auf den Neuner abgefangen", "Der Außenverteidiger versucht es trotzdem und spielt flach auf seinen Neuner. Der Sechser steht richtig. Ein Schritt nach vorn, und er hat den Ball.",
       zu("b1", FANG2, delay=1.8), lauf("n6", FANG2, delay=2.6)),
     S("Sofort nach vorn: Punkt", "Wieder zählen die sechs Sekunden. Der Sechser schaut hoch und spielt steil auf unseren Neuner. Der zieht zum Minitor und trifft. Das gibt einen Punkt für Team Neon.",
       schau("n6", FANG2, (50, 52), delay=1.8), lauf("n9", (50, 52), delay=2.2), zu("b1", (50, 52), delay=4.6),
       h.dr("n9", "b1", X((54, 53)), delay=7.4), h.ps("b1", MT_UNTEN, after=True))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
