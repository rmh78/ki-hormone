# live-view Specification

## Purpose

Zeigt den laufenden Packungsversuch im Browser und spielt eine gespeicherte Protokolldatei über dieselbe Darstellung wieder ab. Verstöße und Verbesserungen sind ohne Nachrechnen erkennbar.

## Requirements

### Requirement: Aktuelle und beste Packung
Die Ansicht MUST die beste Packung und die aktuelle Packung gleichzeitig im Einheitsquadrat zeigen. Die mathematische y-Achse MUST nach oben zeigen.

#### Scenario: Beide Lagen
- **WHEN** ein Lauf eine Bestpackung und einen späteren Kandidaten hat
- **THEN** sind beide Lagen im Quadrat sichtbar

### Requirement: Verstöße rot
Die Ansicht MUST Kreise und Kanten, die an einer gemeldeten Überlappung oder Randverletzung beteiligt sind, rot zeichnen. Eine vom Prüfer als ungültig gemeldete Lage MUST zusätzlich als ungültig beschriftet sein.

#### Scenario: Gemeldete Überlappung
- **WHEN** das aktuelle Urteil eine Überlappung enthält
- **THEN** sind die beteiligten Kreise rot

#### Scenario: Ungültige Lage
- **WHEN** das aktuelle Urteil `valid` falsch setzt
- **THEN** ist die Lage in der Ansicht als ungültig erkennbar

### Requirement: Verbesserungen hervorheben
Die Ansicht MUST eine Verbesserung gegenüber der bisherigen Bestmarke sichtbar hervorheben, bis der nächste Kandidat eintrifft.

#### Scenario: Besseres Urteil
- **WHEN** ein Verbesserungsereignis eintrifft
- **THEN** hebt die Ansicht die neue Bestmarke hervor

### Requirement: Fortschrittskurve
Die Ansicht MUST den besten Radius über den Schritten als Kurve zeigen.

#### Scenario: Nach einer Verbesserung
- **WHEN** mindestens eine Verbesserung vorliegt
- **THEN** zeigt die Kurve diesen Radius an seinem Schritt

### Requirement: Ereignis-Ticker
Die Ansicht MUST die letzten Ereignisse mit Laufnummer und Typ zeigen.

#### Scenario: Neues Ereignis
- **WHEN** ein Ereignis eintrifft
- **THEN** erscheint es im Ticker mit seiner Laufnummer und seinem Typ

### Requirement: Live-Lauf anhalten
Die Ansicht MUST einen laufenden Versuch anhalten und fortsetzen können. Während der Pause MUST kein neuer Kandidat erzeugt werden.

#### Scenario: Pause hält den Strom an
- **WHEN** die Ansicht einen laufenden Versuch pausiert
- **THEN** folgt ein Pausenereignis
- **AND** bis zum Fortsetzen kommt kein neues Kandidatenereignis

### Requirement: Protokolldatei abspielen
Die Ansicht MUST eine gespeicherte Protokolldatei laden und mit Pause und Fortsetzen abspielen. Die Wiedergabe MUST dieselben Ereignisfaltungen nutzen wie der Live-Strom.

#### Scenario: Geladene Datei
- **WHEN** eine abgeschlossene Protokolldatei abgespielt wird
- **THEN** ist der Endzustand derselbe wie am Ende des ursprünglichen Laufs

### Requirement: Leere Packomania-Referenz
Solange kein Referenzradius gesetzt ist, MUST die Ansicht keine numerische Packomania-Bestmarke anzeigen. Ein von Hand gesetzter Radius MUST als horizontale Linie in der Fortschrittskurve erscheinen. Die Quelle MUST als https://www.packomania.com/csq/ genannt sein, ohne eingetragene Rekordwerte.

#### Scenario: Voreinstellung leer
- **WHEN** die Ansicht ohne gesetzte Referenz startet
- **THEN** ist keine Referenzzahl und keine Referenzlinie sichtbar

#### Scenario: Gesetzte Referenz
- **WHEN** ein Betrachter einen Radius einträgt
- **THEN** zeigt die Kurve eine horizontale Linie auf dieser Höhe
- **AND** das Protokoll bleibt unverändert

### Requirement: Anbieter und Tokenverbrauch
Die Ansicht MUST nach einem Modellschritt Anbieter, Modell, bisher verbrauchte Tokens und das verbleibende Tageslimit zeigen. Platzhalter-Grenzen MUST als Platzhalter gekennzeichnet sein. Ein Fehlerdetail MUST sichtbar sein. Die Zahlen MUST aus den Ereignissen kommen.

#### Scenario: Modellschritt
- **WHEN** ein `agent_action` mit Anbieter, Modell, Tokenzahl und Restgrenzen eintrifft
- **THEN** zeigt die Ansicht diese vier Angaben

#### Scenario: Platzhalter
- **WHEN** das Ereignis `limits_are_placeholders` wahr setzt
- **THEN** ist die Kennzeichnung Platzhalter sichtbar

#### Scenario: Fehlerdetail
- **WHEN** ein `agent_action` ein `detail` trägt
- **THEN** zeigt die Ansicht diesen Text

### Requirement: Ein gemeinsamer Lauf
Der Server MUST höchstens einen aktuellen Lauf halten. Jedes Ereignis dieses Laufs MUST an alle verbundenen Browser gehen.

#### Scenario: Zweiter Browser kommt später
- **WHEN** ein Lauf bereits Ereignisse erzeugt hat und ein weiterer Browser verbindet
- **THEN** erhält er die bisherigen Ereignisse dieses Laufs
- **AND** danach dieselben neuen Ereignisse wie die schon verbundenen Browser

### Requirement: Steuerung gilt für den einen Lauf
Pause, Stopp und Start MUST den aktuellen Lauf steuern, unabhängig davon, welcher Browser sie sendet. Schließen einer Verbindung MUST den Lauf nicht beenden.

#### Scenario: Pause vom Zuschauer
- **WHEN** ein Browser, der den Lauf nicht gestartet hat, Pause sendet
- **THEN** hält der Lauf an der nächsten Schrittgrenze an

#### Scenario: Fenster schließt
- **WHEN** der Browser, der den Lauf gestartet hat, die Verbindung trennt
- **THEN** läuft der Versuch für die übrigen Browser weiter

### Requirement: Rolle in der Ansicht
Die Ansicht MUST zeigen, ob dieser Browser den Lauf gestartet hat oder nur zuschaut. Diese Rolle MUST nicht in der Protokolldatei stehen.

#### Scenario: Rolle
- **WHEN** ein Browser den aktuellen Lauf gestartet hat und ein anderer nur verbunden ist
- **THEN** zeigt die Ansicht dem Startenden, dass er gestartet hat
- **AND** dem anderen, dass er zuschaut
- **AND** die Protokolldatei enthält diese Rolle nicht

### Requirement: Eine Bildschirmseite
Die Live-Ansicht MUST bei 1440×900 und bei 1280×800 ohne Scrollen der Seite auskommen. Packung, Kurve, Ereignisliste, Anbieter, Tokens, Meldung und Steuerung MUST gleichzeitig sichtbar sein. Die Ereignisliste MUST in ihrem Feld scrollen, wenn sie länger ist als das Feld.

#### Scenario: Vollbild
- **WHEN** die Ansicht 1440 mal 900 oder 1280 mal 800 Bildpunkte hat
- **THEN** hat die Seite keinen Scrollbalken
- **AND** Packung, Kurve, Ereignisse, Anbieter, Tokens und Steuerung sind sichtbar

#### Scenario: Lange Ereignisliste
- **WHEN** mehr Ereignisse vorliegen, als das Ereignisfeld fasst
- **THEN** scrollt die Liste in ihrem Feld
- **AND** die Seite bleibt ohne Scrollbalken

### Requirement: Zweite Kurve daneben
Eine weitere Kurve im Kurvenfeld MUST neben der Radiuskurve stehen und MUST die Seite nicht verlängern.

#### Scenario: Zwei Kurven
- **WHEN** das Kurvenfeld zwei Kurven enthält
- **THEN** stehen beide nebeneinander
- **AND** die Seite hat keinen Scrollbalken

### Requirement: Budgetverlauf
Die Budgetkurve MUST die Achse auf die sichtbaren Kontostände skalieren und MUST kein interaktives Zoom haben. Nulllinie und Startbudget MUST als beschriftete Linien erscheinen, wenn sie im Achsenbereich liegen, und MUST beide in der Legende stehen. Ein Punkt MUST dem Kontostand im Ereignis gleichen.

#### Scenario: Schmaler Bereich
- **WHEN** die Kontostände nah beieinander und weit über 0 liegen
- **THEN** beginnt die Achse nicht bei 0
- **AND** die Legende nennt Tod und Startbudget

#### Scenario: Nach einer Buchung
- **WHEN** ein `budget_changed` eintrifft
- **THEN** zeigt die Kurve den darin genannten Kontostand

### Requirement: Held-out in der Ansicht
Die Ansicht MUST die drei Held-out-Radien und die Entscheidung zeigen, sobald ein `holdout_checked` vorliegt.

#### Scenario: Entscheidung sichtbar
- **WHEN** ein `holdout_checked` eintrifft
- **THEN** zeigt die Ansicht die drei Radien und ob der Anteil bestätigt oder verfallen ist

### Requirement: Hormonverläufe
Die Ansicht MUST die fünf Zustände als beschriftete Kurven mit Legende zeigen. Die gezeichneten Werte MUST aus `hormone_state` kommen. Die Geduld MUST als Text daneben stehen. Die Seite MUST bei 1440 mal 900 und 1280 mal 800 ohne Scrollen bleiben.

#### Scenario: Neuer Zustand
- **WHEN** ein `hormone_state` eintrifft
- **THEN** zeigen die fünf Kurven die Werte D, N, S, A und C dieses Ereignisses
- **AND** die Legende benennt sie

### Requirement: Gruppe in der Ansicht
Die Ansicht MUST die Gruppe H, P oder K des Laufs zeigen. Die Seite MUST bei 1440 mal 900 und bei 1280 mal 800 ohne Scrollen bleiben.

#### Scenario: Gruppe sichtbar
- **WHEN** ein Lauf mit einer Gruppe startet
- **THEN** zeigt die Ansicht diese Gruppe
- **AND** die Seite hat keinen Scrollbalken

### Requirement: Verbindung bleibt
Die Ansicht MUST eine abgebrochene WebSocket-Verbindung erneut aufbauen. Die Wartezeit MUST bei 0.5 Sekunden beginnen, sich je Versuch verdoppeln und MUST 5 Sekunden nicht überschreiten.

#### Scenario: Abbruch
- **WHEN** die Verbindung abbricht
- **THEN** verbindet die Ansicht erneut
- **AND** die Wartezeit beginnt bei 0.5 Sekunden und bleibt bei höchstens 5 Sekunden

### Requirement: Aktuellen Lauf nachziehen
Nach dem Wiederverbinden MUST die Ansicht den aktuellen Lauf von seinem Beginn an zeigen.

#### Scenario: Lauf läuft schon
- **WHEN** die Ansicht nach einem Abbruch wieder verbindet und ein Lauf vorliegt
- **THEN** beginnt die übernommene Folge mit `run_started`

### Requirement: Neuer Lauf übernimmt
Ein `run_started` MUST die Ansicht auf diesen Lauf umschalten, auch wenn sie gerade einen älteren Stand zeigt.

#### Scenario: Neuer Lauf
- **WHEN** ein neuer Lauf startet, während die Ansicht einen älteren Stand zeigt
- **THEN** zeigt sie den neuen Lauf

### Requirement: Verbindung sichtbar
Die Ansicht MUST sichtbar machen, ob sie verbunden ist oder neu verbindet.

#### Scenario: Indikator
- **WHEN** die Verbindung steht
- **THEN** zeigt die Ansicht, dass sie verbunden ist
- **AND** nach einem Abbruch zeigt sie, dass sie neu verbindet

### Requirement: Seite nicht cachen
Die Antworten für `/`, `/static/`-Skripte und `/static/`-Styles MUST `Cache-Control: no-store` tragen.

#### Scenario: Frische Seite
- **WHEN** der Browser die Seite, ein Skript oder ein Style lädt
- **THEN** trägt die Antwort `Cache-Control: no-store`

### Requirement: Wechsel als Linie
Die Ansicht MUST jeden Wechsel als senkrechte Linie in der Radiuskurve, der Budgetkurve und der Hormonkurve zeichnen. Die Linie MUST in den bestehenden Flächen liegen. Die Seite MUST dafür kein neues Element bekommen und MUST bei 1440 mal 900 und bei 1280 mal 800 ohne Scrollen bleiben.

#### Scenario: Linie
- **WHEN** ein `regime_changed` mit Schritt eintrifft
- **THEN** kann die Radiuskurve diesen Schritt als senkrechte Linie zeichnen
- **AND** der Bestwert in der Kurve ist der neu bewertete Radius

#### Scenario: Kein neues Element
- **WHEN** die Seite einen Wechsel darstellen kann
- **THEN** bleiben die drei vorhandenen Zeichenflächen die einzigen Kurvenflächen
