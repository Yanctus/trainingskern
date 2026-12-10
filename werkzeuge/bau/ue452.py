import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
import hilfe as h
import halbfeld as hf
# 84-P7 (U18+, Woche 19 Phase 1). Passmuster im Aufbau ohne Gegner: Torwart, Viererkette und zwei zentrale Mittelfeldspieler
# auf 40 x 50 Yards (37 x 46 m, gerundet 35 m tief und 45 m breit) vor dem großen Tor, gegenüber zwei Minitore.
# HALBES FELD QUER mit bau/halbfeld.py (Regel in AUFTRAG.md, Vorbilder ue352.py / ue431.py): F = Halbfeld(tief=35, breit=45,
# tor="links"). Team Neon baut vom großen Tor LINKS auf und spielt nach rechts auf die Minitore. Gegenüber dem PDF (Tor unten)
# im Uhrzeigersinn gedreht, nicht gespiegelt (PDF links = oben). Echter Strafraum und Torraum (im PDF nur schematisch und
# schmaler gezeichnet), "massstab": "gross", nur die Längen-Maßlinie.
# Nummern passend zur Sprache: Im Original trägt ein Innenverteidiger die 6 und ein Mittelfeldspieler die 4. Hier getauscht,
# damit „der Sechser“ die 6 trägt: Außenverteidiger 3 und 2, Innenverteidiger 5 und 4, davor Sechser 6 und Achter 8, Torwart „TW“.
# Erste Seite (oben): 5, 3, 6. Andere Seite (unten): 4, 2, 8.
# Ein Trainer statt zwei: unten neben dem großen Tor, er gibt dem Torwart den nächsten Ball.
# Ablauf nach PDF, Ton und Video (0:11-0:20 Muster beider Seiten, danach freie Wiederholungen): Torwart eröffnet auf eine
# Seite, drei kombinieren bis ins Minitor, dann die andere Seite mit einem anderen Muster. Gezeigt sind die zwei Muster der
# PDF-Skizze. Keine Wertung im Original: Ziel statt Punkte. Dass nach sechs Mustern eine neue Runde beginnt, ist angenommen.
# Fassungen: PDF Progression 1 (alle sieben müssen am Ball gewesen sein, Abschluss im Minitor) und Progression 2 (Aufbau nach
# einem Einwurf, Verlagerung über den Torwart; Einwurf als Pass gezeichnet). Die Positionen der zweiten Fassung nach der PDF-Skizze.
# Sichtkegel: im Video keiner eingezeichnet. Das PDF nennt „Awareness of other teams patterns“ und „Recognise when to switch
# play“. Nach der Kegel-Regel (nur wer danach selbst passt): Der Torwart schaut vor der zweiten Eröffnung zur anderen Seite,
# und in der ersten Steigerung nimmt der Sechser an und dreht zur Verlagerung auf (Kegel schwenkt, Drehpfeil, Vorbild ue300).
# Zweikampf: keiner (Übung ohne Gegner).
# Keine Dublette: UE-161 (94-P4, zwei Reihen mit Stangen), UE-235 (28-P12, Rundlauf an acht Stationen), UE-398 (51-P4, Muster
# an sechs Dummys), UE-387 (Aufbau gegen Druck) sind andere Formen.
F = hf.Halbfeld(tief=35, breit=45, tor="links")   # Tor links (x 10), Linie mit den Minitoren rechts (x 90), y 3-52
def X(p): return F(*p)                 # Meter -> Tafel (d = Meter vor der Torlinie, q = Meter von der oberen Seitenlinie)
def fu(p): return hf.am_fuss(F(*p))    # Pass zum Spieler / Ball am Fuß
def zu(ball, p, **k): return h.ps(ball, fu(p), **k)
def lauf(who, p, **k): return h.mv(who, X(p), **k)
def schau(who, p, ziel, weit=18, von=None, **k):
    return h.bl(who, hf.richt(X(p), X(ziel), weit), von=hf.richt(X(p), X(von), weit) if von else None, **k)
T = h.P("T", "c", 15, 55.3, "T")       # unten neben dem großen Tor
ERSATZ = [h.B("s1", 18.5, 55.8), h.B("s2", 21, 55.8)]
POS = {"n1": (2.5, 22.5), "n5": (9, 11), "n4": (9, 34), "n3": (20, 3), "n2": (19, 42), "n6": (24, 16), "n8": (23, 29.5)}
def sp(**k):
    d = dict(POS); d.update(k)
    return [h.P(i, "a", *X(p), "TW" if i == "n1" else i[1:]) for i, p in d.items()] + [T]
MT = (9, 36)                           # Minitore auf der Linie gegenüber (q in Metern)
LINES = F.linien()
TORE = [F.tor()] + F.minitore(*MT)
MT_OBEN, MT_UNTEN = X((35.6, MT[0])), X((35.6, MT[1]))   # Ball im Minitor
DIMS = F.masslinie("35 m")
# Grundform, erste Seite: Der Sechser kommt entgegen, der Innenverteidiger rückt aus dem Strafraum nach
N6A, N5A = (22.5, 15.5), (17.5, 10)
# Grundform, andere Seite: Der Außenverteidiger startet die Linie lang
N2A, N2B = (29, 42.5), (32, 39)
# Zweite Steigerung (Einwurf): Aufstellung nach der PDF-Skizze, der Außenverteidiger steht mit Ball an der Seitenlinie
EIN = dict(n1=(3, 24), n5=(11, 15), n4=(15, 38), n3=(19, 3), n2=(27, 45.3), n6=(23, 20), n8=(29, 33))
E5, E3, E6, E6B = (7.5, 8), (27, 2.5), (24, 13), (30, 11)

u = {"title": "Aufbau zu dritt, jedes Mal neu", "code": "UE-452", "kind": "Übungsform",
 "focuses": ["Passspiel", "Zusammenspiel", "Bewegung"], "age_groups": ["A-Jugend", "Amateure"],
 "altersbereiche": ["U18+"], "duration_minutes": 15, "players_min": 7, "players_max": 7,
 "field_size": "45 x 35 m",
 "description": "Torwart, Viererkette und zwei zentrale Mittelfeldspieler üben das Herausspielen von hinten im 4-2-3-1, ganz ohne Gegner. Der Torwart eröffnet immer abwechselnd auf eine Seite. Dort kombinieren Innenverteidiger, Außenverteidiger und Mittelfeldspieler zu dritt bis ins Minitor. Jede Seite ist dreimal dran, und jedes Muster muss anders sein als das davor.",
 "organisation": ["Aufbauen: Ein Feld von 45 Metern Breite und 35 Metern Tiefe vor dem großen Tor, mit Strafraum. Auf der Linie gegenüber stehen zwei Minitore, eins für jede Seite.",
  "Verteilen: Sieben Spieler von Team Neon auf ihren Positionen im 4-2-3-1, also Torwart, zwei Innenverteidiger, zwei Außenverteidiger, Sechser und Achter. Der Trainer steht mit vielen Bällen neben dem großen Tor.",
  "Ablauf: Der Torwart eröffnet auf eine Seite. Innenverteidiger, Außenverteidiger und der Mittelfeldspieler dieser Seite kombinieren mit wenigen Kontakten bis ins Minitor. Dann bekommt der Torwart den nächsten Ball, und die andere Seite ist dran, mit einem anderen Muster.",
  "Wechsel: Punkte gibt es keine. Die Seiten wechseln sich ab, jede spielt dreimal raus, und kein Muster darf sich wiederholen. Danach beginnt eine neue Runde."],
 "organisation_show": ORG,
 "coaching_points": ["Flach und scharf in den Fuß", "Versetzt stehen, nie auf einer Linie", "Hinschauen, was die andere Seite gespielt hat", "Wird's eng, über den Torwart verlagern"],
 "materials": ["1 großes Tor", "2 Minitore", "Viele Bälle"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Aufbau zu dritt, jedes Mal neu. Torwart, Viererkette und zwei Mittelfeldspieler spielen sich ohne Gegner von hinten raus. Immer drei kombinieren auf einer Seite bis ins Minitor. Dann kommt die andere Seite, und die muss sich ein anderes Muster einfallen lassen.",
 "board": {"massstab": "gross", "lines": LINES, "goals": TORE, "cones": [], "players": sp(),
  "balls": [h.B("b1", *fu(POS["n1"])), h.B("b2", 15.6, 55.9)] + ERSATZ,
  "steps": [
   # Die delay-Werte folgen dem Sprechtext (etwa 17 Zeichen je Sekunde)
   S("Torwart eröffnet, raus an die Linie", "Der Torwart hat den Ball und eröffnet flach auf den Innenverteidiger. Der dreht sich nach außen und spielt gleich weiter auf den Außenverteidiger an der Seitenlinie. Der Sechser kommt schon ein paar Schritte entgegen.",
     zu("b1", POS["n5"], delay=1.6), zu("b1", POS["n3"], delay=6.4), lauf("n6", N6A, delay=10.0)),
   S("Rein zum Sechser, klatschen lassen", "Jetzt nach innen auf den Sechser. Hinten rückt der Innenverteidiger nach, raus aus dem Strafraum. Und der Sechser lässt mit einem Kontakt auf ihn klatschen.",
     zu("b1", N6A, delay=0.4), lauf("n5", N5A, delay=2.6), zu("b1", N5A, delay=6.4)),
   S("Flach ins Minitor, nächster Ball", "Der Innenverteidiger hat das Spiel vor sich und spielt flach ins Minitor. Das erste Muster ist durch, die drei gehen zurück auf ihre Plätze. Der Trainer gibt dem Torwart schon den nächsten Ball.",
     h.ps("b1", MT_OBEN, delay=2.2), lauf("n5", POS["n5"], delay=5.4), lauf("n6", POS["n6"], delay=5.6), h.ps("b2", fu(POS["n1"]), delay=8.6)),
   S("Andere Seite, anderes Muster", "Jetzt ist die andere Seite dran, und die muss anders spielen als die erste. Der Torwart schaut rüber. Diesmal geht der Ball direkt raus auf den Außenverteidiger.",
     schau("n1", POS["n1"], POS["n2"], dauer=2.4, delay=4.6), zu("b2", POS["n2"], delay=7.4)),
   S("Zurück, steil, raus in den Lauf", "Der Außenverteidiger legt zurück auf den Innenverteidiger und startet sofort die Linie lang. Der Innenverteidiger spielt steil auf den Achter. Und der lässt nach außen klatschen, genau in den Lauf.",
     zu("b2", POS["n4"], delay=0.4), lauf("n2", N2A, delay=3.4), zu("b2", POS["n8"], delay=5.6), zu("b2", N2A, delay=9.2)),
   S("Ins Minitor, dann wieder die erste Seite", "Der Außenverteidiger nimmt den Ball mit und schiebt ins Minitor. Zweites Muster, und anders als das erste. So geht's immer abwechselnd weiter. Jede Seite spielt dreimal raus, kein Muster doppelt. Jetzt ist wieder die erste Seite dran.",
     h.dr("n2", "b2", X(N2B), delay=0.3), h.ps("b2", MT_UNTEN, delay=2.6), lauf("n2", POS["n2"], delay=5.6))],
  "dims": DIMS},
 "versions": [
  V("Steigerung", "Und jetzt die Steigerung: Alle sieben spielen zusammen, und jeder muss einmal am Ball gewesen sein.", "Alle sieben am Ball",
    "Aus den zwei Dreiergruppen wird ein Team. Bevor der Ball ins Minitor darf, muss jeder der sieben einmal am Ball gewesen sein, mit höchstens zwei Kontakten. Der Ball wandert von der einen Seite durchs Zentrum auf die andere. Das klappt nur, wenn alle versetzt stehen. Dann gehen die Pässe schräg, und keiner muss quer oder gerade nach vorn spielen.",
    sp(), [h.B("b1", *fu(POS["n1"]))] + ERSATZ,
    [S("Los geht's über die erste Seite", "Der Anfang bleibt gleich. Der Torwart spielt auf den Innenverteidiger, und der spielt raus auf den Außenverteidiger. Drei waren schon am Ball.",
       zu("b1", POS["n5"], delay=1.6), zu("b1", POS["n3"], delay=4.8)),
     S("Sechser schaut zum Ball, Pass nach innen", "Der Sechser steht offen und schaut zum Ball. Dann kommt der Pass von außen nach innen.",
       schau("n6", POS["n6"], POS["n3"], 14, delay=0.6), zu("b1", POS["n6"], delay=3.4)),
     S("Aufdrehen und schräg rüber verlagern", "Auf seiner Seite waren alle dran. Also dreht der Sechser auf, Kopf hoch, und spielt schräg zurück auf den anderen Innenverteidiger. Jetzt läuft der Ball auf der anderen Seite.",
       schau("n6", POS["n6"], POS["n4"], 18, von=POS["n3"], dauer=1.3, delay=2.4), h.drehen("n6", X(POS["n4"]), gegen=True, delay=2.8),
       zu("b1", POS["n4"], delay=5.4)),
     S("Über den Achter nach außen", "Der Innenverteidiger spielt steil auf den Achter. Außen startet der Außenverteidiger die Linie lang, und der Achter spielt ihm den Ball in den Lauf.",
       zu("b1", POS["n8"], delay=0.4), lauf("n2", N2A, delay=3.2), zu("b1", N2A, delay=6.0)),
     S("Alle waren dran, ab ins Minitor", "Sieben Spieler, sieben Mal am Ball. Jetzt darf der Außenverteidiger abschließen und schiebt flach ins Minitor.",
       h.dr("n2", "b1", X(N2B), delay=2.4), h.ps("b1", MT_UNTEN, delay=4.8))],
    dims=DIMS),
  V("Steigerung", "Und jetzt die zweite Steigerung: Der Aufbau beginnt mit einem Einwurf tief in der eigenen Hälfte.", "Aufbau nach Einwurf",
    "Jetzt beginnt jeder Durchgang mit einem Einwurf, mal von der einen, mal von der anderen Seite. Am Einwurf ist es im Spiel eng. Darum kommt der Ball in den Fuß, wird einmal klatschen gelassen und läuft über den Torwart auf die freie Seite. Dort geht es nach vorn bis ins Minitor. Der Trainer kann Vorgaben machen, zum Beispiel den Ball direkt zum Werfer zurückspielen.",
    sp(**EIN), [h.B("b1", *fu(EIN["n2"]))] + ERSATZ,
    [S("Einwurf in den Fuß, zurück nach hinten", "Der Außenverteidiger wirft ein, genau in den Fuß des Achters. Auf dieser Seite ist es eng. Also lässt der Achter klatschen, zurück auf den Innenverteidiger.",
       zu("b1", EIN["n8"], delay=0.8), zu("b1", EIN["n4"], delay=6.6)),
     S("Über den Torwart auf die freie Seite", "Der Innenverteidiger spielt weiter zum Torwart. Drüben lässt sich der andere Innenverteidiger fallen und macht sich breit. Der Torwart spielt ihn flach an.",
       zu("b1", EIN["n1"], delay=0.4), lauf("n5", E5, delay=3.2), zu("b1", E5, delay=7.4)),
     S("Die Linie lang, dann nach innen", "Der Außenverteidiger ist schon hochgeschoben, und der Ball kommt die Linie lang. Innen bietet sich der Sechser an und wird sofort angespielt.",
       lauf("n3", E3, delay=0.3), zu("b1", E3, delay=3.0), lauf("n6", E6, delay=5.6), zu("b1", E6, delay=8.0)),
     S("Sechser schiebt ins Minitor ein", "Der Sechser nimmt den Ball mit nach vorn und schiebt ins Minitor. Vom Einwurf einmal über die ganze Breite und vorn raus.",
       h.dr("n6", "b1", X(E6B), delay=0.3), h.ps("b1", MT_OBEN, delay=2.8))],
    dims=DIMS)]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
