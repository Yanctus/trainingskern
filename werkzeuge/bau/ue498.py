import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from hilfe import *
# Aufwärmen (eigene Übung, kein Original, Stand 10.12.2026). Alle Altersstufen. Quadrate 5 x 5 m (5 Einheiten je Meter),
# zwei Quadrate gezeigt: x 20-45 und x 55-80, y 12-37. Je Quadrat ein Paar: Ballführender Neon, Partner Rot.
# Der Ballführende schirmt zwanzig Sekunden ab (kleine Dribblings, Drehpfeil fürs Mitdrehen), der Partner läuft locker um ihn
# herum. Gehalten = Punkt, dann Rollentausch. Fassung 1 Coaching-Punkt (Körper dazwischen, Arm aus, ferner Fuß),
# Fassung 2 (Ältere): volle Kraft, danach Antritt mit Ball aus dem Quadrat. Kein Sichtkegel; kein Zweikampf-Baustein
# (der Partner kommt in der Grundform nicht an den Ball).
T = P("T", "c", 50, 50, "T")
ERSATZ = [B("s1", 53.5, 50.5), B("s2", 46.5, 50.5)]
Q = [(20, 12), (55, 12)]
LINES = [rect(x, y, 25, 25) for x, y in Q]
CONES = [c for x, y in Q for c in ecken(x, y, 25, 25)]
DIMS = dims(55, 80, 12, 37, "5 m", "5 m", rx=88)
POS = {"n2": (30, 29), "r12": (38.5, 19), "n3": (65, 29), "r13": (73.5, 19)}
def sp(): return [P(i, "a" if i[0] == "n" else "b", x, y, i[1:]) for i, (x, y) in POS.items()] + [T]
def bl0(): return [B("b2", 30.6, 29.6), B("b3", 65.6, 29.6)] + ERSATZ
def beide(fn):
    # gleiche Bewegung in beiden Quadraten (zweites Quadrat um 35 Einheiten verschoben)
    out = []
    for d, n, r, b in ((0, "n2", "r12", "b2"), (35, "n3", "r13", "b3")):
        out += fn(lambda p: [p[0] + d, p[1]], n, r, b)
    return out

u = {"title": "Zwanzig Sekunden abschirmen", "code": "UE-498", "kind": "Übungsform",
 "focuses": ["Erwärmung", "1 gegen 1", "Dribbling"],
 "age_groups": ["F-Jugend", "E-Jugend", "D-Jugend", "C-Jugend", "B-Jugend", "A-Jugend", "Amateure"],
 "altersbereiche": ["U9-U11", "U12-U14", "U15-U17", "U18+"], "duration_minutes": 15, "players_min": 4, "players_max": 20,
 "field_size": "Quadrate 5 x 5 m",
 "description": "Paare arbeiten in kleinen Quadraten. Der Ballführende schirmt den Ball zwanzig Sekunden lang mit dem Körper ab, sein Partner versucht locker, an den Ball zu kommen. Hält er ihn zwanzig Sekunden, gibt das einen Punkt, dann tauschen die Rollen.",
 "organisation": ["Aufbauen: Quadrate von 5 mal 5 Metern, mit je vier Hütchen.",
  "Verteilen: In jedem Quadrat ein Paar mit einem Ball, der Ballführende von Team Neon, sein Partner von Team Rot. Hier siehst du zwei Quadrate, es dürfen gern mehr sein. Der Trainer steht mit Ersatzbällen am Rand und zählt die Zeit.",
  "Ablauf: Der Ballführende hält den Ball im Quadrat und schirmt ihn mit dem Körper ab. Sein Partner läuft um ihn herum und sucht den Weg zum Ball, erst nur mit halber Kraft.",
  "Wertung/Wechsel: Zwanzig Sekunden gehalten gibt einen Punkt. Dann tauschen die Rollen. Jüngere: größeres Quadrat, fünfzehn Sekunden. Ältere: Fassung zwei."],
 "organisation_show": ORG,
 "coaching_points": ["Körper zwischen Gegner und Ball", "Arm leicht raus, Abstand halten", "Ball am fernen Fuß", "Kleine Schritte, immer mitdrehen"],
 "materials": ["8 Hütchen für zwei Quadrate", "1 Ball pro Paar"],
 "access": "abo", "hidden": True, "wartet_auf_ton": True,
 "say_intro": "Zwanzig Sekunden abschirmen. Eins gegen eins im kleinen Quadrat. Der Ballführende hält den Ball mit dem Körper fest, sein Partner will ran. Hier siehst du zwei Quadrate, es dürfen gern mehr sein.",
 "board": {"lines": LINES, "cones": CONES, "players": sp(), "balls": bl0(), "dims": DIMS,
  "steps": [
   S("Der Partner kommt, Körper dazwischen", "Der Partner läuft locker an, mit halber Kraft. Der Ballführende dreht ihm den Rücken zu, der Körper steht zwischen Gegner und Ball.",
     *beide(lambda f, n, r, b: [mv(r, f([35, 23]), delay=0.8), drehen(n, f([28, 34]), delay=1.4), dr(n, b, f([29, 30]), delay=2.0)])),
   S("Er geht außen herum, mitdrehen", "Jetzt geht der Partner außen herum und sucht den Weg zum Ball. Der Ballführende dreht mit und zieht den Ball auf die andere Seite.",
     *beide(lambda f, n, r, b: [mv(r, f([27, 21]), delay=0.6, bend=4), drehen(n, f([34, 33]), gegen=True, delay=1.2), dr(n, b, f([31, 31]), delay=1.6)])),
   S("Zwanzig Sekunden gehalten: Punkt", "Er kommt nicht an den Ball. Nach zwanzig Sekunden ruft der Trainer Stopp, und das gibt einen Punkt für Team Neon. Dann tauschen die Rollen, und der Rote schirmt ab.",
     *beide(lambda f, n, r, b: [mv(r, f([24, 26]), delay=0.4), drehen(n, f([38, 31]), delay=0.9)]))]},
 "versions": [
  V("Coaching-Punkt", "Jetzt zum Coaching-Punkt: Der Körper steht zwischen Gegner und Ball. Der Arm geht leicht raus, und der Ball bleibt am fernen Fuß.", "Körper dazwischen, Arm aus",
    "Der Ballführende steht seitlich zum Partner, nie frontal. Mit dem Arm hält er ihn leicht auf Abstand, ohne zu stoßen oder zu halten. Den Ball führt er mit dem Fuß, der weiter weg ist, und mit kleinen Schritten dreht er immer mit.",
    sp(), bl0(),
    [S("Der Partner kommt von der Seite", "Der Partner kommt von der Seite. Der Ballführende dreht sich so, dass sein Körper dazwischen ist.",
       *beide(lambda f, n, r, b: [mv(r, f([34, 22]), delay=0.4), drehen(n, f([26, 34]), delay=1.0)])),
     S("Arm raus, Ball am fernen Fuß", "Der Arm geht leicht raus und hält Abstand. Der Ball wandert an den fernen Fuß, weg vom Gegner.",
       *beide(lambda f, n, r, b: [dr(n, b, f([28, 31]), delay=0.8)]))]),
  V("Steigerung", "Und jetzt die Steigerung, für die Älteren: Der Partner geht mit voller Kraft drauf. Nach den zwanzig Sekunden kommt ein Antritt mit Ball aus dem Quadrat.", "Volle Kraft, dann Antritt",
    "Jetzt geht der Partner mit voller Kraft auf den Ball, fair und ohne Foul. Der Ballführende muss tief stehen, den Körper einsetzen und den Ball schützen. Ruft der Trainer nach zwanzig Sekunden Stopp, dribbelt er mit Tempo aus dem Quadrat.",
    sp(), bl0(),
    [S("Volle Kraft, tief stehen", "Der Partner geht mit voller Kraft drauf. Der Ballführende steht tief, Körper rein, Ball weg vom Gegner.",
       *beide(lambda f, n, r, b: [mv(r, f([34, 24]), delay=0.4), drehen(n, f([27, 34]), delay=0.9), dr(n, b, f([28, 31]), delay=1.4)])),
     S("Nach zwanzig Sekunden: Antritt raus", "Stopp, zwanzig Sekunden geschafft. Sofort der Antritt, mit Ball raus aus dem Quadrat. Dann tauschen die Rollen.",
       *beide(lambda f, n, r, b: [dr(n, b, f([27, 44]), delay=0.6)]))])]}
json.dump(u, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
