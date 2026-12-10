import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# 25-P12 (U18+, Woche 20 Phase 4). Vier pressen den Spielaufbau: Torwart, zwei Innenverteidiger, Sechser und zwei Zielspieler
# bauen auf drei Minitore auf (außen = Außenverteidiger, Mitte = Spitze), drei Angreifer und ein Achter pressen.
# Das Original nennt KEINE Maße. Nach der Skizze (Strafraum als Maßstab) etwa 53 x 40 m, gerundet 55 x 40 m.
# HALBES FELD QUER mit bau/halbfeld.py (Regel in AUFTRAG.md, Vorbild ue352.py / ue431.py): F = Halbfeld(tief=40, breit=55),
# großes Tor rechts. Trainiert wird das pressende Team (PDF pink, Video rot) = Team Neon, es greift nach rechts an.
# Gegenüber dem PDF (Tor unten) gedreht, nicht gespiegelt: PDF links = Tafel unten.
# NUMMERN passend zur Fußballsprache: Im Original presst rechts die 11 und links die 7 (PDF) bzw. die 10 (Video). Hier trägt
# der Rechtsaußen die 7 und der Linksaußen die 11, Neuner 9, Achter 8. Das aufbauende Team (PDF navy/gelb) = Team Rot,
# neu nummeriert: Torwart „TW“, Innenverteidiger 14 und 15 (PDF 5 und 6), Sechser 16 (PDF 4), Zielspieler 18 und 20
# (PDF gelb 8 und 10; im Original „Floater“, sie spielen aber nur mit dem Aufbau-Team, darum hier Team Rot).
# Linien wie im PDF: drei Bahnen der Länge nach (gestrichelt), quer die Zone vor den Minitoren, die zwei abgetrennten Ecken
# neben dem großen Tor. Die Außentore stehen gerade auf der Linie (im PDF schräg in den Ecken).
# Die drei Markierungshütchen auf Höhe des Strafraumbogens sind im Original nicht erklärt und fehlen hier.
# Ein Trainer statt zwei: unten an der Seitenlinie (wie der linke Trainer im PDF). Den Konterball spielt er zum Neuner
# (im Video kommt er vom zweiten Trainer hinter den Minitoren auf den Linksaußen).
# Ablauf nach PDF, Ton und Video (0:52-1:45): Torwart darf die Außentore erst nach einem Pass über einen Innenverteidiger
# anspielen; der ballnahe Flügel stellt das Außentor zu, der Neuner den Sechser, der Achter den Zielspieler; der ballferne
# Flügel hat drei Aufgaben (Mitte zu, Verlagerung ablaufen, Torwart anlaufen); verfehlt der Torwart, spielt der Trainer
# einen neuen Ball zum pressenden Team. Wertung (Minitor = Punkt für Rot, großes Tor = Punkt für Neon) aus dem Sinn ergänzt.
# Fassungen: PDF Progression / Video 1:45-1:54 (der Achter darf den Sechser pressen, hinter ihm wird der Zielspieler frei)
# und Video 1:54-2:08 (Zielspieler dürfen sich fallen lassen; hier gewinnt der Achter den Ball im Rücken des Zielspielers).
# Der „Key Coaching Point“ des PDF (Neuner stellt den Sechser zu, Achter am Zielspieler, drei Aufgaben des ballfernen
# Flügels) steckt schon in der Grundform.
# Sichtkegel: Im Video (1:00-1:08) schaut der Torwart zum Außentor und spielt dann zum Innenverteidiger: bl() beim Torwart
# vor seinem Pass (Grundform Schritt 1, Fassung 1 Schritt 3). Der Text nennt „scan“ allgemein für die Aufbauspieler.
# Zweikampf: abnehmen() in der zweiten Fassung (Achter gegen den Zielspieler). In der Grundform kein Zweikampf (Fehlpass).
# Keine Dublette: UE-340 (25-P11, acht gegen acht mit Endzone und Spielmacher) und UE-314 sind andere Formen.
F = hf.Halbfeld(tief=40, breit=55)     # Tor rechts (x 88,5), Minitore links (x 11,5), y 3-52
def X(p): return F(*p)                 # Meter -> Tafel
def fu(p): return hf.am_fuss(F(*p))    # Pass zum Spieler / Ball am Fuß
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
def schau(who, p, ziel, weit=18, **k): return h.bl(who, hf.richt(X(p), X(ziel), weit), **k)
T = h.P("T", "c", 61, 55.3, "T")       # unten an der Seitenlinie
ERSATZ = [h.B("s1", 64.5, 55.8), h.B("s2", 67, 55.8)]
TBALL = h.B("b2", 61.6, 55.9)          # der Konterball des Trainers
POS = {"r1": (3, 27.5), "r14": (15, 9.5), "r15": (15, 45.5), "r16": (26, 27.5), "r20": (37.5, 11), "r18": (37.5, 44),
       "n9": (17, 27.5), "n11": (22, 5), "n7": (22, 50), "n8": (36.5, 27.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [h.P(i, "a" if i[0] == "n" else "b", *X(p), "TW" if i == "r1" else i[1:]) for i, p in d.items()] + [T]
# Bahnen (q 20,5 und 34,5), Zone vor den Minitoren (ab 34 m), abgetrennte Ecken neben dem Tor
def strich(a, b): return line(*X(a), *X(b))
LINES = F.linien() + [strich((0, 20.5), (40, 20.5)), strich((0, 34.5), (40, 34.5)), strich((34, 0), (34, 55)),
                      strich((15, 0), (0, 18.35)), strich((15, 55), (0, 36.65))]
MT = (4, 27.5, 51)                     # Minitore: Außentor oben, Mitte, Außentor unten (q in Metern)
TORE = [F.tor()] + F.minitore(*MT)
DIMS = F.masslinie("40 m")
AUS = (36, 57.5)                       # dort landet der lange Ball des Torwarts im Aus
ANLAUF = (8.5, 27.5)                   # Rechtsaußen vor dem Torwart
KONTER = (20, 26)                      # dort bekommt der Neuner den Ball vom Trainer
# Fassung 1: der Neuner steht beim Innenverteidiger, der Sechser ist frei
V1 = dict(r1=(3, 30), r16=(26, 32), n9=(17.5, 22.5), n8=(36.5, 30))
# Fassung 2: Ball beim Innenverteidiger auf der Seite des Rechtsaußen
V2 = dict(n9=(20, 37))
KURZ = (27, 41)                        # dorthin lässt sich der Zielspieler fallen

u = {"title": "Zu viert den Aufbau zustellen", "code": "UE-454", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 10, "players_max": 10,
 "field_size": "55 x 40 m",
 "description": "Vier Spieler von Team Neon pressen den Spielaufbau von Team Rot direkt vor dessen Tor. Rot baut mit Torwart, zwei Innenverteidigern, Sechser und zwei Zielspielern auf und will den Ball in eins von drei Minitoren spielen. Die Minitore stehen für die beiden Außenverteidiger und die Spitze. Neon stellt die Passwege zu, läuft im richtigen Moment an und greift nach dem Ballgewinn sofort das große Tor an.",
 "organisation": ["Aufbauen: Ein Feld von 55 mal 40 Metern mit Strafraum und großem Tor. Auf der Linie gegenüber stehen drei Minitore, eins in der Mitte und je eins außen. Das Feld ist der Länge nach in drei Bahnen geteilt, vor den Minitoren liegt quer eine schmale Zone. Die beiden Ecken neben dem großen Tor sind abgetrennt.",
  "Verteilen: Team Rot mit Torwart, in den äußeren Bahnen je ein Innenverteidiger, dazu der Sechser und in der Zone vor den Minitoren zwei Zielspieler. Team Neon mit Linksaußen, Neuner und Rechtsaußen, dahinter der Achter in der Zone. Der Trainer steht mit Bällen an der Seitenlinie.",
  "Ablauf: Jeder Angriff beginnt beim Torwart von Rot. Innenverteidiger und Zielspieler bleiben in ihren Bereichen, Torwart und Sechser dürfen überallhin. Die Außentore darf der Torwart erst anspielen, wenn der Ball vorher bei einem Innenverteidiger war. Neon stellt zu, presst und greift nach dem Ballgewinn das große Tor an. Geht ein Ball von Rot ins Aus, spielt der Trainer sofort einen neuen zu Neon.",
  "Wertung: Ein Pass in ein Minitor gibt einen Punkt für Team Rot. Ein Treffer ins große Tor gibt einen Punkt für Team Neon. Danach beginnt wieder der Torwart von Rot."],
 "organisation_show": ORG,
 "coaching_points": ["Neuner, bleib vor dem Sechser", "Anlaufen und das Außentor im Rücken zumachen", "Rückpass zum Torwart? Sofort draufgehen", "Ball gewonnen? Direkt aufs Tor"],
 "materials": ["1 großes Tor", "3 Minitore", "Hütchen für Bahnen und Zone", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zu viert den Aufbau zustellen. Team Rot baut vom Torwart aus auf und will in eins von drei Minitoren treffen. Die beiden Außentore stehen für die Außenverteidiger, das Tor in der Mitte für die Spitze. Unsere drei Angreifer und der Achter stellen die Passwege zu und holen sich den Ball direkt vor dem Tor von Rot.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [h.B("b1", *fu(POS["r1"])), TBALL] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Torwart am Ball, das Außentor ist zu", "Der Torwart von Rot hat den Ball und schaut raus zum Außentor. Direkt dorthin darf er nicht spielen, erst muss der Ball über einen Innenverteidiger laufen. Unser Linksaußen stellt sich trotzdem schon in den Passweg. Also geht's kurz zum Innenverteidiger.",
     schau("r1", POS["r1"], (40, MT[0]), delay=1.6, dauer=3.0), lauf("n11", (26, 12.5), delay=9.2), zu("b1", POS["r14"], delay=12.6)),
   S("Der Neuner stellt den Sechser zu", "Jetzt hat der Innenverteidiger den Ball. Unser Neuner schiebt sich sofort zwischen ihn und den roten Sechser. Der Linksaußen läuft an und hält das Außentor hinter sich zu. Und der Achter? Der rückt rüber zum Zielspieler auf der Ballseite.",
     lauf("n9", (19.5, 17.5), delay=2.6), lauf("n11", (20, 8.4), delay=6.6), lauf("n8", (34.5, 13.5), delay=11.2)),
   S("Rechtsaußen mit drei Aufgaben", "Jetzt schau auf den Rechtsaußen, weit weg vom Ball. Der hat drei Aufgaben. Er rückt ein und macht mit dem Neuner die Mitte zu, da darf kein Steilpass durch. Den langen Ball aufs andere Außentor muss er noch ablaufen können. Und er bleibt so nah am Torwart, dass er ihn beim Rückpass anlaufen kann.",
     lauf("n7", (21, 35), delay=5.0)),
   S("Rückpass: Rechtsaußen läuft den Torwart an", "Der Innenverteidiger findet keinen Weg nach vorn und spielt zurück zum Torwart. Das ist das Zeichen! Der Rechtsaußen sprintet los und läuft den Torwart an. Der Neuner schiebt mit und bleibt vor dem Sechser.",
     zu("b1", POS["r1"], delay=3.4), lauf("n7", ANLAUF, delay=6.8), lauf("n9", (20, 26), delay=10.2)),
   S("Torwart unter Druck: Ball im Aus", "Der Torwart hat keine Zeit und keine freie Anspielstation. Er versucht den langen Ball aufs andere Außentor, aber der geht ins Aus. Sofort spielt der Trainer einen neuen Ball zu unserem Neuner. Jetzt greift Neon das große Tor an.",
     h.ps("b1", X(AUS), delay=4.2), zu("b2", KONTER, delay=8.4)),
   S("Konter aufs große Tor: Punkt", "Der Neuner nimmt den Ball mit Richtung Strafraum. Der Innenverteidiger kommt raus, also legt er quer auf den Linksaußen. Der schiebt flach ins kurze Eck ein. Das gibt einen Punkt für Team Neon. Danach beginnt wieder der Torwart von Rot mit einem neuen Ball.",
     h.dr("n9", "b2", X((15.5, 24.5)), delay=0.3), lauf("r14", (16.5, 19.5), delay=3.2), lauf("n11", (9, 16), delay=4.0),
     zu("b2", (9, 16), delay=6.0), h.ps("b2", X((-0.6, 24.6)), delay=8.6))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Der Achter darf aus seiner Zone raus und den roten Sechser pressen.", "Achter darf rausrücken",
    "Der Achter darf jetzt aus seiner Zone raus und den roten Sechser pressen. Das macht vorn mehr Druck, aber hinter ihm wird ein Zielspieler frei. Er muss also jedes Mal neu entscheiden, ob er draufgeht oder bleibt. Geht er, dann mit Tempo und so früh, dass der Sechser nicht mehr in Ruhe weiterspielen kann. Die anderen drei rücken ein und machen die Lücke hinter ihm zu.",
    sp(**V1), [h.B("b1", *fu(V1["r1"])), TBALL] + ERSATZ,
    [S("Der Sechser ist frei, der Achter rückt raus", "Der Neuner steht diesmal beim Innenverteidiger, und der rote Sechser ist frei. Der Torwart spielt ihn an. Jetzt darf der Achter raus. Er sprintet los und ist am Sechser, bevor der aufdrehen kann.",
       zu("b1", V1["r16"], delay=5.4), lauf("n8", (28.5, 31.5), delay=8.2)),
     S("Hinter dem Achter ist jetzt Platz", "Der Sechser kann nicht aufdrehen und lässt zurück zum Torwart klatschen. Aber schau, was hinter dem Achter passiert. Der Zielspieler steht jetzt ganz allein.",
       zu("b1", V1["r1"], delay=1.6)),
     S("Pass in die Lücke: Punkt für Rot", "Der Torwart nimmt den Kopf hoch und spielt flach in die Lücke. Der Zielspieler dreht auf und schiebt ins Außentor ein. Das gibt einen Punkt für Team Rot. Der Achter muss also jedes Mal neu entscheiden, ob er draufgeht oder bleibt.",
       schau("r1", V1["r1"], POS["r18"], delay=0.3, dauer=2.2), zu("b1", POS["r18"], delay=2.8),
       h.drehen("r18", X((40, MT[2])), gegen=True, delay=5.4), h.ps("b1", X((40.7, MT[2])), delay=6.6))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung: Die Zielspieler von Rot dürfen sich zum Ball fallen lassen.", "Zielspieler kommt kurz",
    "Die Zielspieler von Rot dürfen ihre Zone jetzt verlassen und sich zum Ball fallen lassen. Damit hat Rot im Aufbau eine Anspielstation mehr, und für die vier von Neon wird es schwerer. Der Achter geht mit seinem Mann mit und bleibt eng in dessen Rücken. Nimmt der Zielspieler mit dem Rücken zum Tor an, ist das der Moment für den Ballgewinn.",
    sp(**V2), [h.B("b1", *fu(POS["r15"])), TBALL] + ERSATZ,
    [S("Der Zielspieler kommt kurz", "Der Innenverteidiger hat den Ball, unser Rechtsaußen läuft ihn an. Jetzt kommt der Zielspieler aus seiner Zone und bietet sich kurz an. Der Achter lässt ihn nicht allein laufen. Er geht mit und bleibt eng in seinem Rücken.",
       lauf("n7", (19.5, 49.5), delay=2.4), lauf("r18", KURZ, delay=5.6), lauf("n8", (30, 40), delay=9.4)),
     S("Annahme mit Gegner im Rücken: Ball weg", "Der Pass kommt. Der Zielspieler nimmt mit dem Rücken zu unserem Achter an. Genau darauf hat der gewartet. Er geht drauf und nimmt ihm den Ball ab.",
       zu("b1", KURZ, delay=0.4), h.abnehmen("n8", "b1", X((24, 35.5)), delay=6.2)),
     S("Steil auf den Neuner: Punkt", "Und sofort nach vorn. Der Neuner startet in den Strafraum, und der Achter spielt ihn steil an. Ein Kontakt, flach ins Eck. Das gibt einen Punkt für Team Neon.",
       lauf("n9", (10, 33), delay=1.2), zu("b1", (10, 33), delay=2.6), h.ps("b1", X((-0.6, 31)), delay=5.6))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
