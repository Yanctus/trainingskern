import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# 11-P11 (U18+, Woche 8 Phase 4). Acht gegen acht mit Torhütern auf 50 x 35 Yards = 46 x 32 m (gerundet 45 x 30 m).
# Vor jedem Tor liegt eine Aufbauzone von 10 Yards (9 m), dazwischen die Mittelzone (im Original getönt), außen bleibt
# auf beiden Seiten ein schmaler Streifen.
# LANGES FELD QUER (Verhältnis 1,4; Vorbild ue317.py / ue420.py): Das PDF steht hochkant, hier im Uhrzeigersinn gedreht
# (nicht gespiegelt, PDF oben = rechts, PDF links = oben). Feld x 9-89, y 4-51, große Tore links und rechts.
# Mittelzone als farbige Zone, die Aufbauzonen mit gestrichelten Linien, Mittellinie durchgezogen wie im PDF.
# Trainiert wird das pressende Mittelfeld: PDF pink -> Team Neon, verteidigt links und spielt nach dem Ballgewinn nach rechts.
# Nummern passend zur Sprache: Dreier-Mittelfeld 6 (zentral, im PDF die 4), 8 und 10, vorn die 9, hinten 5, 4 (im PDF die 6) und 2.
# PDF blau -> Team Rot, baut rechts über den Torwart auf, alle Nummern plus zehn (12, 15 hinten, 14, 16, 18 im Mittelfeld,
# 19, 20 vorn). Beide Torhüter neutral (k1, k2, Label „TW“), sonst wäre das Label doppelt (wie ue319.py).
# Figuren auf einem Spaltenraster im Abstand von 8,5 (3D-Abstand bei normal großen Figuren).
# Ein Trainer statt zwei, unten an der Seitenlinie.
# Ablauf nach PDF, Ton und Video (0:06-0:55): Alle Mittelfeldspieler bleiben in der Mittelzone, das Team am Ball darf einmal
# quer oder zurück spielen, dann muss der Pass nach vorn kommen. Das pressende Mittelfeld stellt die Passwege zu und fängt ab.
# Im Video gibt es dazu ein Gegenbeispiel (einer rückt falsch raus, Pass durch die Lücke): hier nur im Sprechtext und als
# Coaching-Punkt, gezeigt wird der Ballgewinn. Wertung: normale Tore (Punkt), Neustart beim Torwart oder Trainer.
# Fassungen: Progression 1 (ein Mittelfeldspieler am Ball darf in die Aufbauzone, einer vom pressenden Team darf mit raus) und
# Progression 2 (Stürmer lässt sich in die Mittelzone fallen, ein Mittelfeldspieler übernimmt; Treffer über den Stürmer
# zählt drei Punkte). Die Zusatzregel aus dem Ton zu Progression 1 (kein direkter Pass über die Außenstreifen auf den
# Stürmer) steht im Fassungstext.
# Sichtkegel: PDF und Ton „Scan before pressing to read rotations and dropping movements“. Gemeint ist der pressende
# Mittelfeldspieler; nach der Kegel-Regel (nur wer danach selbst passt) liegt der Kegel beim Passgeber: In Fassung 2 schaut
# der rote Sechser zum Neuner, der sich fallen lässt, und spielt ihn dann an. Das Schauen des Verteidigers steht im Text.
# Zweikampf: abnehmen() in Fassung 1 (der Zehner gewinnt den Ball am Mann). Die anderen Ballgewinne sind abgefangene Pässe.
# Keine Dublette: UE-402 (sieben gegen sieben in Dritteln) und UE-365 haben andere Zonen und Regeln.
FX0, FX1, FY0, FY1 = 9, 89, 4, 51
ZA, ZB = 25, 73          # Grenzen der Aufbauzonen (je 9 von 45 Metern)
ZY0, ZY1 = 10.7, 44.3    # Mittelzone: außen bleibt je ein Streifen frei
MX, MY = 49, 27.5
T = P("T", "c", 52, 55.3, "T")
ERSATZ = [B("s1", 55.5, 55.8), B("s2", 58, 55.8)]
POS = {"k1": (11.5, 27.5), "n5": (20, 11.5), "n4": (20, 27.5), "n2": (20, 43.5),
       "r20": (28.5, 16), "r19": (28.5, 39), "n6": (37, 27.5), "r18": (45.5, 17), "r16": (45.5, 38),
       "n10": (54, 17), "n8": (54, 38), "r14": (62.5, 30), "n9": (71, 27.5),
       "r12": (77, 11.5), "r15": (77, 43.5), "k2": (85.5, 27.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [P(i, "t", x, y, "TW") if i[0] == "k" else P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in d.items()] + [T]
def fu(i_or_x, y=None):
    # Ball am Fuß bzw. Pass zum Spieler: Position + 0,6
    x, y = POS[i_or_x] if y is None else (i_or_x, y)
    return [round(x + 0.6, 1), round(y + 0.6, 1)]
LINES = [rect(FX0, FY0, FX1 - FX0, FY1 - FY0),
         {"type": "zone", "x": ZA, "y": ZY0, "w": ZB - ZA, "h": round(ZY1 - ZY0, 1)},
         line(MX, FY0, MX, FY1, dashed=False), line(ZA, FY0, ZA, FY1), line(ZB, FY0, ZB, FY1)]
TORE = [{"x": FX0, "y": MY, "side": "left", "size": "gross"}, {"x": FX1, "y": MY, "side": "right", "size": "gross"}]
DIMS = dims(FX0, FX1, FY0, FY1, "45 m", "30 m")[:1]   # nur die Länge, rechts steht ein Tor
FANG = (58, 41.2)      # dort fängt der Achter den Pass nach vorn ab
FANG2 = (48.5, 34.3)   # dort geht der Sechser in den Pass auf den roten Neuner

u = {"title": "Acht gegen acht durch die Mitte", "code": "UE-432", "kind": "Spielform",
 "focuses": ["Verteidigen", "Umschalten", "Zusammenspiel"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 16, "players_max": 16,
 "field_size": "30 x 45 m",
 "description": "Acht gegen acht mit Torhütern auf einem kurzen Feld mit zwei großen Toren. Alle Mittelfeldspieler bleiben in der Mittelzone, also muss jeder Angriff durch die Mitte. Das Team am Ball darf nur einmal quer oder zurück spielen, dann muss der Pass nach vorn kommen. Genau auf diesen Pass lauert das Mittelfeld des anderen Teams, fängt ihn ab und schaltet sofort um.",
 "organisation": ["Aufbauen: Ein Feld von 30 mal 45 Metern mit zwei großen Toren und Mittellinie. Vor jedem Tor liegt eine Aufbauzone von 9 Metern Tiefe. Dazwischen liegt die Mittelzone, außen bleibt auf beiden Seiten ein schmaler Streifen frei.",
  "Verteilen: Zwei Teams mit je sieben Feldspielern und Torwart. Team Neon mit drei Verteidigern, drei Mittelfeldspielern und einem Neuner. Team Rot mit zwei Verteidigern, drei Mittelfeldspielern und zwei Stürmern. Der Trainer steht mit Bällen an der Seitenlinie.",
  "Ablauf: Es wird frei gespielt. Die Mittelfeldspieler beider Teams dürfen die Mittelzone nicht verlassen. Das Team am Ball darf einmal quer oder zurück spielen, der nächste Pass muss nach vorn gehen. Das andere Team verschiebt gemeinsam, stellt die Passwege zu und schaltet nach dem Ballgewinn sofort um.",
  "Wertung: Jeder Treffer gibt einen Punkt. Nach einem Treffer oder wenn der Ball im Aus ist, geht es beim Torwart oder mit einem neuen Ball vom Trainer weiter."],
 "organisation_show": ORG,
 "coaching_points": ["Zu dritt eng bleiben und zusammen schieben", "Stehen oder rausrücken? Erst schauen, dann los", "Passweg zustellen statt dem Ball nachlaufen", "Ball gewonnen? Sofort nach vorn spielen"],
 "materials": ["2 große Tore", "Hütchen für die Zonen", "Leibchen in zwei Farben", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Acht gegen acht durch die Mitte. Gespielt wird mit Torhütern auf zwei große Tore. Die Mittelfeldspieler bleiben in der Mittelzone, und wer den Ball hat, darf nur einmal zurück spielen. Der nächste Pass muss nach vorn, und genau den wollen wir abfangen.",
 "board": {"lines": LINES, "goals": TORE, "cones": [], "players": sp(), "balls": [B("b1", *fu("k2"))] + ERSATZ,
  "steps": [
   S("Rot eröffnet, Neon schiebt", "Der rote Torwart spielt raus auf seinen Verteidiger. Unser Neuner läuft ihn locker an. Dahinter schieben die drei Mittelfeldspieler zur Ballseite, raus aus der Mittelzone dürfen sie nicht.",
     ps("b1", fu("r12"), delay=0.6), mv("n9", [72.5, 19.5], delay=3.6),
     mv("n10", [55.5, 14.5], delay=7.4), mv("n6", [38.5, 23.5], delay=7.6), mv("n8", [55, 33.5], delay=7.8)),
   S("Einmal quer ist erlaubt", "Einmal darf Rot quer oder zurück spielen. Der Ball geht rüber zum anderen Verteidiger. Der nächste Pass muss jetzt nach vorn kommen. Neon schiebt geschlossen mit auf die andere Seite.",
     ps("b1", fu("r15"), delay=3.0), mv("n9", [72.5, 35.5], delay=9.4),
     mv("n8", [55.5, 40], delay=9.6), mv("n6", [38.5, 31.5], delay=9.8), mv("n10", [54, 20.5], delay=10.0)),
   S("Stehen bleiben, Passwege zustellen", "Der Verteidiger kommt mit Ball ein paar Meter nach vorn und sucht den Pass. Wer jetzt aus der Reihe rennt, macht hinter sich die Lücke auf. Also bleiben unsere drei stehen. Der Zehner rückt ein, der Sechser steht vor dem roten Stürmer.",
     dr("r15", "b1", [72.5, 46.5], delay=0.4), mv("n10", [55, 25], delay=10.6), mv("n6", [38, 35], delay=12.6)),
   S("Pass nach vorn abgefangen", "Rot muss nach vorn spielen und versucht es flach auf den Mittelfeldspieler außen. Darauf hat der Achter gewartet. Er startet in den Passweg und hat den Ball.",
     ps("b1", fu(*FANG), delay=1.8), mv("n8", list(FANG), delay=5.6)),
   S("Umschalten und Abschluss: Punkt", "Sofort umschalten. Der Neuner startet in die Tiefe, und der Achter spielt ihn steil an. Ein Kontakt, Schuss ins Eck. Das gibt einen Punkt für Team Neon. Weiter geht's beim roten Torwart.",
     mv("n9", [79.5, 33.5], delay=1.2), ps("b1", fu(79.5, 33.5), delay=2.4), ps("b1", [89.6, 30.5], delay=5.6))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Ein Mittelfeldspieler darf hinten mit aufbauen, und einer von uns darf mit raus.", "Einer baut auf, einer presst",
    "Ein Mittelfeldspieler des Teams am Ball darf sich in die Aufbauzone fallen lassen. Dafür darf ein Mittelfeldspieler des anderen Teams die Mittelzone verlassen und dort mit pressen. Der Druck auf den Ball wird höher, aber hinter dem Pressing fehlt einer. Die anderen zwei müssen die Mitte schließen. Über die Außenstreifen darf der Ball nicht direkt auf einen Stürmer gespielt werden.",
    sp(), [B("b1", *fu("k2"))] + ERSATZ,
    [S("Roter Sechser lässt sich fallen", "Der rote Sechser darf jetzt raus aus der Mittelzone. Er lässt sich neben seine Verteidiger fallen, und der Torwart spielt ihn an.",
       mv("r14", [75.5, 34.5], delay=2.4), ps("b1", fu(75.5, 34.5), delay=6.2)),
     S("Die Mitte hinter dem Pressing zu", "Dafür darf einer von uns mit raus. Bevor er startet, müssen die anderen bereit sein. Der Neuner stellt den Weg zum Verteidiger zu. Unser Sechser und der Achter schieben hoch und machen die Mitte eng.",
       mv("n9", [73.5, 41], delay=7.4), mv("n6", [46.5, 27.5], delay=9.8), mv("n8", [58.5, 32], delay=10.2)),
     S("Der Zehner sprintet raus und erobert", "Jetzt geht der Zehner. Er verlässt die Zone, sprintet auf den Ballführenden und nimmt ihm den Ball ab. Den ersten Kontakt nimmt er gleich mit nach vorn.",
       abnehmen("n10", "b1", [78, 26], delay=1.4)),
     S("Kurzer Weg zum Tor: Punkt", "Ballgewinn direkt vor dem Tor. Der Zehner schließt sofort ab, flach ins Eck. Das gibt einen Punkt für Team Neon.",
       mv("k2", [86, 29.5], delay=1.8), ps("b1", [89.6, 23.5], delay=2.2))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung: Ein Stürmer darf sich in die Mittelzone fallen lassen.", "Stürmer fällt ins Mittelfeld",
    "Ein Stürmer des Teams am Ball darf sich in die Mittelzone fallen lassen und dort mitspielen. Ein Mittelfeldspieler des anderen Teams darf ihn übernehmen. Bekommt der Stürmer den Ball, spielt ihn nach vorn weiter und sein Team trifft, zählt das drei Punkte. Die Mittelfeldspieler müssen also über die Schulter schauen, laut ansagen und klären, wer den Stürmer übernimmt und wer ihn übergibt.",
    sp(), [B("b1", *fu("r14"))] + ERSATZ,
    [S("Der rote Neuner kommt entgegen", "Der rote Sechser hat den Ball. Vorn löst sich der rote Neuner von seinem Verteidiger und kommt in die Mittelzone. Der Verteidiger ruft ihn an und übergibt, unser Sechser hat ihn schon gesehen.",
       mv("r19", [39.5, 37], delay=4.2), mv("n2", [22.5, 41], delay=8.0)),
     S("Unser Sechser übernimmt", "Unser Sechser übernimmt ihn. Er schiebt rüber und stellt sich halb vor ihn, so sieht er Ball und Gegner zugleich. Der rote Sechser schaut trotzdem hoch und sucht seinen Neuner.",
       mv("n6", [42, 31.5], delay=0.4), bl("r14", [47, 34.2], delay=6.2)),
     S("Pass auf den Neuner abgefangen", "Der Pass kommt, flach auf den Neuner. Unser Sechser geht dazwischen und hat den Ball. Sofort nach vorn auf den Achter, und Neon greift an. Über den Neuner hätte ein Treffer drei Punkte gezählt.",
       ps("b1", fu(*FANG2), delay=0.6), mv("n6", list(FANG2), delay=1.0), ps("b1", fu("n8"), delay=5.6))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
