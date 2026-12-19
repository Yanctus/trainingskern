# Exile Companion

Persönlicher Build-, Gear-, Trading- und Endgame-Assistent für **Path of Exile 2**. Die App läuft lokal auf deinem Rechner, rechnet deterministisch mit deinen eigenen Daten und sagt offen, was exakt, was berechnet, was geschätzt und was unbekannt ist.

Oberfläche auf Deutsch; Item-Namen, Skills, Modifikatoren und Trade-Filter bleiben englisch.

> Kein offizielles Produkt von Grinding Gear Games. Die App automatisiert keine Spielaktionen, kauft nichts, greift nicht in den Spielclient oder dessen Speicher ein und nutzt keine undokumentierten privaten Schnittstellen.

## Starten

Voraussetzung: Node.js ab 22.13 (für das eingebaute `node:sqlite`).

```bash
npm install
```

```bash
npm run build
```

```bash
npm start
```

Danach im Browser `http://127.0.0.1:4317` öffnen. Ohne Charakter bietet die Startseite den **Demo-Modus** an – ein klar gekennzeichneter Beispielcharakter, mit dem sich jede Funktion ausprobieren lässt.

Für die Entwicklung (Server mit Neustart bei Änderungen, Oberfläche auf Port 5173):

```bash
npm run dev
```

Prüfungen:

```bash
npm test
```

```bash
npm run typecheck
```

### Umgebungsvariablen (alle optional)

| Variable | Wirkung |
|---|---|
| `PORT` | Port des Servers (Standard 4317) |
| `EXILE_HOST` | Adresse, an die der Server bindet (Standard `127.0.0.1`) |
| `EXILE_DATA_DIR` | Ordner für Datenbank und Schlüsseldatei (Standard `apps/server/data`) |
| `EXILE_SECRET_KEY` | 32 Byte, Base64 – ersetzt die lokal erzeugte Schlüsseldatei für gespeicherte Zugangsdaten |
| `ANTHROPIC_API_KEY` | Zugang zur Claude API, falls kein Schlüssel in den Einstellungen hinterlegt ist |
| `EXILE_CLAUDE_LOGIN=1` | Nutzt die Anmeldung aus `ant auth login` (siehe unten) |

### KI-Assistent (optional)

Ohne Zugang zur Claude API antwortet ein **lokaler, regelbasierter Assistent**: Er erkennt die gängigen Fragen („Was ist mein sinnvollstes Upgrade?“, „Warum fehlt mir Spirit?“, „Welche Items für 20 Divine?“ …) und antwortet direkt aus der Berechnungslogik. Mit Zugang formuliert Claude die Antworten und liest Screenshots aus; die Zahlen kommen weiterhin aus den Werkzeugen der App.

Zugang einrichten – eine der drei Möglichkeiten:

1. In der App unter **Einstellungen → KI-Assistent** einen API-Schlüssel hinterlegen (wird verschlüsselt gespeichert und nie wieder angezeigt).
2. `ant auth login` ausführen und den Server mit `EXILE_CLAUDE_LOGIN=1 npm start` starten.
3. `ANTHROPIC_API_KEY` in der Umgebung des Servers setzen.

Mit Claude gehen deine Frage und die dafür nötigen Charakterdaten an die Claude API. Ohne Zugang verlässt nichts deinen Rechner.

## Was die App kann

| Bereich | Inhalt |
|---|---|
| Dashboard | Stammdaten, Werte mit Herkunftskennzeichen, fehlende Resistenzen/Attribute/Spirit, Top-3-Upgrades, Build-Fortschritt, To-do-Liste |
| Mein Charakter | Import (Item-Text, Path-of-Building-Export, JSON der offiziellen API, App-Export, Datei), manuelle Eingabe, Screenshots, „Charakter aktualisieren“ mit Änderungserkennung |
| Equipment | alle Slots inkl. Weapon Sets, Charms, Jewels, Flasks; Modifikator-Stufen, Auswirkung je Item, Tauschen, gespeicherte Stände |
| Ziel-Build | „Aus Guide übernehmen“ (PoB-Code, kopierter Text, Screenshots), Link als Referenz, manuelle Ziel-Builds; Vergleich je Slot mit Übergangs-Hinweisen |
| Gear-Optimizer | Bewertung nach offenem Bedarf statt nach Stufenhöhe; Grund, Priorität, Mindestverbesserung, Nachteile, Kosten-Obergrenze, Trade-Filter |
| Trade-Suche | Freitext → Filter (AND/COUNT/gewichtet, Budget, Level, Base, Rarity, Corrupted); Suchprofile |
| Item-Vergleich | aktuell gegen Kandidaten, mehrere Angebote, Kaufempfehlung, „Kauf simulieren“ |
| Skills & Support Gems | Abgleich mit Ziel-Build, Spirit, Attribute, Weapon-Set-Zuordnung, To-dos |
| Passive Tree | Karte des ganzen Baums (verschieben, zoomen), Punkte des Ziel-Builds je Etappe, nächste Punkte in vergebbarer Reihenfolge, Abweichungen |
| Leveling / Farming | Waystone-Tier nach XP-Formel und Defensive, Tablets, Warnungen je Build, zehn Farming-Strategien, eigene Vorlagen |
| Budget | Bestand, Kurse mit Quelle und Stand, Upgrade-Plan innerhalb des Budgets, Kaufhistorie |
| KI-Assistent | Chat mit Zugriff auf die App-Werkzeuge; Änderungen an der Ausrüstung nur als Vorschlag mit Bestätigung |
| Historie | jeder Stand mit erkannten Änderungen, Wiederherstellen |
| Einstellungen | Trade-Link-Modus, KI, offizielle API, Datenquellen, Spielversion und Regeln, Demo |

### Bedienung

- **Suchen und springen:** `Strg`+`K` (macOS `⌘`+`K`) oder das Suchfeld in der Navigation öffnet die Befehlssuche – Seiten, Aktionen, und eine Frage ohne Treffer geht direkt an den Assistenten.
- **Item einfügen:** Im Spiel mit `Strg`+`C` kopieren und irgendwo in der App (außerhalb eines Eingabefelds) mit `Strg`+`V` einfügen – der Item-Vergleich öffnet sich mit dem Text.
- **Charakter aktualisieren per Einfügen:** Einen Path-of-Building-Code (aus Path of Building oder von deiner Charakterseite auf poe.ninja) irgendwo in der App mit `Strg`+`V` einfügen – die Änderungsprüfung öffnet sich; gespeichert wird erst nach „Änderungen übernehmen“.
- **Nächster Schritt:** Das Dashboard nennt oben den dringendsten offenen Punkt mit einem Knopf dorthin; das Sternbild daneben zeigt jeden Ausrüstungs-Slot als Stern (Farbe = Zustand aus der Auswertung), der Bogen außen zählt erfüllte prüfbare Kriterien (Anzahlen, keine Prozentwerte).
- **Handy und schmale Fenster:** Fußleiste mit den vier wichtigsten Seiten, alles Weitere in der Schublade („Mehr“).
- **Löschen:** Jede Löschaktion fragt vorher nach. In Dialogen löst die Eingabetaste die Hauptaktion aus.

### Charakter verbinden

Die App liest nichts aus dem Spiel aus. Unter **Mein Charakter → Verbinden & aktualisieren** (und auf der Startseite) gibt es vier Wege, jeweils mit Schritt-für-Schritt-Anleitung:

1. **Code von poe.ninja** – den PoB-Code von deiner Charakterseite auf poe.ninja oder aus Path of Building („Import/Export Build“) einfügen: Ausrüstung, Skills, Werte und Passive Tree. Statt des Codes geht auch ein **Build-Link** (siehe unten).
2. **Items kopieren** – im Spiel `Strg`+`C` über einem Item, Text einfügen (mehrere Items durch Leerzeile getrennt).
3. **Konto** – offizielle Path-of-Exile-API über OAuth. Dafür braucht es eine bei Grinding Gear Games registrierte Client-ID (Einstellungen → Offizielle API); nur in der lokalen Installation, nicht in der Browser-Ausgabe.
4. **Datei** – App-Export oder Charakter-JSON der offiziellen API.

Vor dem Speichern zeigt „Prüfen“ immer, was sich ändern würde.

### Build-Links

Einige Seiten stellen den Path-of-Building-Code eines Builds unter einer festen Adresse bereit – dieselbe, die Path of Building bei „Import from website“ abruft (`src/Modules/BuildSiteTools.lua`). Fügst du einen solchen Link ein (im Import, im Guide-Dialog oder mit `Strg`+`V` irgendwo in der App), holt die lokale App den Code dahinter:

| Seite | Link | Code-Adresse |
|---|---|---|
| poe.ninja | `poe.ninja/poe2/pob/<id>` | `poe.ninja/poe2/pob/raw/<id>` |
| pobb.in | `pobb.in/<id>` | `pobb.in/pob/<id>` |
| Maxroll | `maxroll.gg/poe2/pob/<id>` | `maxroll.gg/poe2/api/pob/<id>` |
| pob.codes, poe2db.tw, Pastebin, Rentry | wie in Path of Building | wie in Path of Building |

Ein Abruf je Link, zehn Minuten zwischengespeichert, höchstens einer alle drei Sekunden je Seite. Antwortet die Seite mit einer Bot-Prüfung oder lehnt sie ab, wird das **nicht umgangen**: Die App zeigt die Code-Adresse zum Selbst-Öffnen im Browser. Die Quelle lässt sich unter Einstellungen → Datenquellen abschalten. In der Browser-Ausgabe (Artifact) sind Abrufe fremder Seiten nicht möglich – dort bleibt nur der Weg über die Code-Adresse.

### Ziel-Build aus einem Guide übernehmen

Guide-Seiten ohne feste Code-Adresse (zum Beispiel Mobalytics) werden **nie abgerufen** – auch nicht, wenn ein Link eingetragen ist. Der Link bleibt als Referenz am Build; den Inhalt bringst du selbst mit (**Ziel-Build → Aus Guide übernehmen**):

1. **PoB-Code oder Build-Link aus dem Guide** – der genaueste Weg, wenn der Guide einen Path-of-Building-Export oder einen Link zu poe.ninja, pobb.in oder Maxroll anbietet. Enthält der Export mehrere Bäume (etwa je Levelbereich), bleiben sie als Etappen des Passive Tree erhalten.
2. **Text aus dem Guide** – kopierte Abschnitte zu Ausrüstung und Skills. Ein Regel-Parser (`packages/core/src/guide.ts`) gleicht jede Zeile mit den Spieldaten ab; nicht erkannte Zeilen werden unverändert aufgelistet und nicht geraten.
3. **Screenshots** – optional mit Claude (falls eingerichtet): transkribiert nur, was im Material steht; Namen werden danach gegen die Spieldaten geprüft.

Wege 2 und 3 öffnen einen **Entwurf** im Editor; gespeichert wird erst nach deiner Prüfung. Der Name wird aus dem Link vorgeschlagen.

### Passive Tree: was skille ich als Nächstes?

Die Seite **Passive Tree** vergleicht deine vergebenen Punkte mit dem Baum des Ziel-Builds und zeigt die offenen Punkte in einer Reihenfolge, in der sie sich vergeben lassen: immer der nächstgelegene größere Knoten (Notable, Keystone, Jewel Socket) samt dem Weg dorthin.

- Die **Reihenfolge ist berechnet** (`packages/core/src/tree.ts`, aus den Verbindungen im Baum) – sie wird nicht aus dem Guide abgelesen und bewertet keine Stärke.
- **Etappen** (z. B. je Levelbereich) gibt es nur, wenn der Path-of-Building-Export mehrere Bäume enthält; sonst gibt es eine Etappe „Ziel-Build“.
- Punkte, die du vergeben hast, die im Ziel-Build aber fehlen, werden eigens aufgeführt. Knoten-IDs aus einem anderen Patch werden gezählt und benannt, nicht geraten.
- Die Karte ist eine vereinfachte Darstellung (gerade Verbindungen); die Baumdaten stammen aus Path of Building (Baum-Version 1.0).

Der **Wegweiser** auf dem Dashboard führt Einsteiger der Reihe nach durch: Ausrüstung eintragen → Ziel-Build hinterlegen → Passive Tree → Skills → Ausrüstung verbessern → Budget. Er lässt sich ausblenden.

## Ehrlichkeit der Zahlen

Jeder Wert trägt eine Herkunft:

- **exakt** – aus dem Spiel, einem Import oder von dir eingetragen
- **berechnet** – aus exakten Werten und den Modifikatoren deiner Items abgeleitet
- **geschätzt** – beruht auf Annahmen (z. B. fehlende Multiplikatoren)
- **unbekannt** – keine belastbare Grundlage; es wird nichts geraten

Daraus folgt:

- **Keine DPS-Werte.** Eine Schadenssimulation (Skills, Passivbaum, Gegnerwerte) ist nicht Teil der App. Offensive Verbesserungen erscheinen als Summen der betroffenen Modifikatoren.
- **Keine erfundenen Preise.** Preise stammen von dir oder aus einer Quelle mit Zeitstempel. Die „Kosten-Obergrenze“ einer Empfehlung ist ein Limit für deine Suche, abgeleitet aus deinem Budget – keine Marktschätzung.
- **Keine Live-Angebote.** Die App erstellt Filter; gesucht und gekauft wird von dir auf der offiziellen Handelsseite.
- **Fortschritt als erfüllte Kriterien** („3 von 4“), nicht als Prozentzahl.

## Datenquellen und ihr Prüfstand

| Quelle | Nutzung | Prüfstand |
|---|---|---|
| Spieldaten aus [Path of Building (PoE2)](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2) | Modifikatoren mit Stufen, Basen, Gems, Trade-Stat-IDs, Passive Tree (Knoten, Verbindungen, Klassenstarts); lokal eingebunden | aus dem Quellcode erzeugt, in Tests geprüft |
| Manuell importierte Daten | Item-Text, PoB-Export, JSON, Screenshots, Handeingabe | immer verfügbar |
| Offizielle Path-of-Exile-API (OAuth, PKCE) | Charakterliste und Charakterdaten | nach Dokumentation umgesetzt; **nicht live getestet** – setzt eine eigene, bei GGG registrierte Client-ID voraus |
| poe.ninja Economy API | Wechselkurse der Währungen | standardmäßig aus; Abruf und Antwortformat der Currency-Übersicht am 19.12.2026 live geprüft; jede Antwort wird gegen ein Schema geprüft, sonst wird nichts übernommen |
| Build-Links (poe.ninja, pobb.in, Maxroll u. a.) | Path-of-Building-Code hinter einem eingefügten Link | Adressen aus Path of Building übernommen; poe.ninja beantwortete den Testabruf am 19.12.2026 mit einer Bot-Prüfung, die nicht umgangen wird (dann Adresse zum Selbst-Öffnen); die übrigen Seiten **nicht live getestet** |
| Offizielle Handelsseite | Öffnen der Suchseite deiner Liga | vorbefüllte Links sind **nicht offiziell dokumentiert**, nicht live geprüft und deshalb standardmäßig aus; die Filter stehen immer zum Übertragen daneben |
| Patch Notes / Regeln | Resistenz-Caps, Charm-Slots, Waystones, Tablets, XP-Formel | je Regel ein Beleg-Status: belegt, Drittquelle oder widersprüchlich; in den Einstellungen änderbar |
| Claude API | Formulierung der Assistenten-Antworten, Screenshot-Auswertung | optional |

Abrufe von Online-Quellen laufen über einen gemeinsamen Baustein mit Zwischenspeicher, Mindestabstand zwischen Anfragen, Auswertung der Rate-Limit-Header und verständlichen Fehlermeldungen. Fällt eine Quelle aus, arbeitet die App mit den lokalen Daten weiter.

Spieldaten neu erzeugen (lädt den aktuellen Stand von Path of Building):

```bash
npm run gamedata:build
```

## Aufbau

```
packages/core       Berechnungslogik ohne Ein-/Ausgabe: Item-Parser, Werte, Vergleich, Optimizer,
                    Trade-Filter, Budget, Fortschritt, Leveling, Farming, Importformate, Demo-Daten
packages/gamedata   Spieldaten als JSON + Erzeugungsskript
apps/server         Express-API auf 127.0.0.1, SQLite (node:sqlite), Dienste, Quell-Adapter,
                    OAuth, verschlüsselte Zugangsdaten, Assistent (Claude oder lokale Regeln)
apps/web            React-Oberfläche; spricht nur mit /api
apps/artifact       Browser-Ausgabe: dieselbe Oberfläche und Server-Logik in einem Bündel, ohne Server
```

Die KI ersetzt die Berechnungslogik nicht: Der Assistent ruft dieselben Funktionen auf wie die Oberfläche und erklärt deren Ergebnis. Die Werkzeug-Schleife läuft im eigenen Server, damit Charakterdaten lokal bleiben und Änderungen erst nach deiner Bestätigung gespeichert werden.

### Browser-Ausgabe (ohne Server)

`npm run build:artifact` baut nach `apps/artifact/dist` eine Fassung, die vollständig im Browser läuft – gedacht für Umgebungen, die nur eine Webseite zulassen (z. B. ein Artefakt auf claude.ai). Sie verwendet denselben Code wie die lokale Installation; nur die Node-Module sind ersetzt: SQLite läuft über sql.js, die Routen werden im selben Fenster aufgerufen statt über HTTP.

Was dort anders ist:

- Die Daten liegen nur im jeweiligen Browser (IndexedDB). Steht der Speicher nicht zur Verfügung, läuft die App im Arbeitsspeicher, bis das Fenster geschlossen wird.
- Die offizielle API und die Kurse von poe.ninja sind nicht erreichbar; Kurse trägst du von Hand ein. Ein eingefügter Code von poe.ninja funktioniert auch hier. Die Trade-Suche öffnet weiter nur die offizielle Seite.
- Es wird kein API-Schlüssel gespeichert. Bietet die einbettende Seite Claude an, fragt der Assistent Claude über das Konto des Betrachters – nach dessen Zustimmung und mit denselben Regeln und Werkzeugen. Sonst antwortet der lokale Assistent.
- Der Export wird über die einbettende Seite als Datei gespeichert oder, wo das nicht geht, in die Zwischenablage kopiert.

### Gespeicherte Modelle

Users, Characters, CharacterSnapshots, Builds, EquippedItems, ItemModifiers, Skills, SupportGems, PassiveTrees, UpgradeRecommendations, TradeSearchProfiles, FarmingStrategies, CurrencyBudgets, PurchaseHistory, GameVersions, DataSources – dazu Kandidaten für den Item-Vergleich, Kurse, Anhänge (Screenshots), Chatverlauf, offene Bestätigungen und ein Zwischenspeicher für Online-Abrufe.

Daten sind nach Spielversion, Patch und Liga versioniert; Regeln lassen sich je Version ändern und zurücksetzen.

### Sicherheit

- Der Server bindet nur an `127.0.0.1` und prüft die Herkunft von Anfragen an `/api`.
- API-Schlüssel und OAuth-Zugänge liegen mit AES-256-GCM verschlüsselt in der lokalen Datenbank; die Oberfläche erfährt nur, ob etwas hinterlegt ist.
- Die Kontaktangabe für den User-Agent der offiziellen API trägst du selbst ein; sie wird nur dorthin gesendet.

## Grenzen

- Jewels, Charms und Flasks werden angezeigt und verwaltet, vom Optimizer aber nicht automatisch bewertet.
- Der Passivbaum wird als Knotenliste und Notiz gespeichert, nicht simuliert.
- Clear Speed und Schaden gehen als deine eigene Einschätzung in Leveling- und Farming-Empfehlungen ein.
- Einige Endgame-Regeln (Waystone-Tier → Area Level, Tablet-Slots) stammen aus Drittquellen oder sind widersprüchlich belegt; sie sind in den Einstellungen so gekennzeichnet und dort korrigierbar.
