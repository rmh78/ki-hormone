# event-stream Specification

## Purpose

Hält jeden Schritt als erweiterbares Ereignis fest, schreibt ihn nach JSONL und gibt ihn live an den Browser weiter. Spätere Hormone, Budgets und Generationen hängen sich an dieselbe Hülle.

## Requirements

### Requirement: Ereignishülle
Jedes Ereignis MUST einen UTC-Zeitstempel `ts`, eine ganzzahlige Laufnummer `seq`, eine innerhalb des Laufs konstante `run_id`, einen Typ `type` und ein Objekt `payload` tragen.

#### Scenario: Erstes Ereignis
- **WHEN** ein Lauf beginnt
- **THEN** hat das erste Ereignis die Laufnummer 1
- **AND** jedes folgende Ereignis erhöht die Laufnummer um 1

#### Scenario: Gleiche Laufkennung
- **WHEN** ein Lauf mehrere Ereignisse schreibt
- **THEN** tragen alle dieselbe `run_id`

### Requirement: JSONL-Protokoll
Der Lauf MUST jedes Ereignis als genau eine UTF-8-JSON-Zeile in eine Protokolldatei schreiben. Eine unvollständige letzte Zeile MUST beim Lesen ignoriert werden und MUST den davor gültigen Zustand unverändert lassen. Eine unlesbare Zeile davor MUST das Abspielen stoppen.

#### Scenario: Zeile entspricht dem Ereignis
- **WHEN** ein Ereignis geschrieben wurde
- **THEN** ergibt das Parsen dieser Zeile dasselbe Objekt

#### Scenario: Abgeschnittenes Dateiende
- **WHEN** die letzte Zeile kein gültiges JSON ist und alle Zeilen davor gültig sind
- **THEN** werden nur die gültigen Zeilen gefaltet

### Requirement: WebSocket-Zustellung
Der Lauf MUST dasselbe Ereignisobjekt als WebSocket-Textnachricht an verbundene Beobachter senden. Die geparste Nachricht MUST dem geparsten JSONL-Eintrag gleichen.

#### Scenario: Gleicher Inhalt
- **WHEN** ein Ereignis geschrieben und gesendet wurde
- **THEN** stimmen die geparsten Objekte überein

### Requirement: Steuernachrichten getrennt
Eine Steuernachricht der Verbindung MUST das Feld `channel` mit dem Wert `control` tragen und MUST nicht in die Protokolldatei geschrieben werden.

#### Scenario: Abgelehnter Start
- **WHEN** ein Startbefehl ungültig ist
- **THEN** erhält der Browser eine Steuernachricht
- **AND** die Protokolldatei enthält sie nicht

### Requirement: Erweiterbare Typen und Felder
Der Strom MUST unbekannte Typen und unbekannte Felder unverändert speichern und weiterleiten. Er MUST ein Ereignis nicht ablehnen, nur weil sein Typ in Schritt 1 nicht erzeugt wird.

#### Scenario: Zusätzliches Hüllenfeld
- **WHEN** ein Ereignis ein zusätzliches Feld neben `ts`, `seq`, `run_id`, `type` und `payload` trägt
- **THEN** enthält die gelesene Zeile dieses Feld mit demselben Wert

#### Scenario: Unbekannter Typ
- **WHEN** ein Ereignis vom Typ `hormone_state` geschrieben wird
- **THEN** bleibt Typ und Payload beim Lesen erhalten

### Requirement: Reservierte spätere Typen
Die folgenden Typnamen MUST als später erzeugte Typen erlaubt sein und MUST von Schritt 1 nicht selbst erzeugt werden: `agent_action`, `budget_changed`, `credit_issued`, `progress_confirmed`, `holdout_checked`, `agent_died`, `hormone_state`, `birth`, `death`, `migration`, `family_update`, `tribe_update`, `archive_cell_updated`.

#### Scenario: Reservierter Typ wird durchgereicht
- **WHEN** ein Test eines dieser Typen in den Strom schreibt
- **THEN** akzeptiert der Strom ihn
- **AND** ein normaler Schritt-1-Lauf erzeugt ihn nicht

### Requirement: Identische Wiedergabe
Das Abspielen einer Protokolldatei MUST die gespeicherten Ereignisse in ihrer Reihenfolge auf denselben Ansichtszustand anwenden wie der Live-Strom. Das Abspielen MUST den Kandidatenerzeuger nicht erneut ausführen.

#### Scenario: Dieselbe Faltung
- **WHEN** die Ereignisse eines beendeten Laufs gefaltet werden
- **THEN** gleichen Bestpackung, aktuelle Lage, Verletzungen und die Radiusreihe dem Stand am Ende des Laufs

#### Scenario: Präfix
- **WHEN** nur ein Anfangsstück der Datei gefaltet wird
- **THEN** gleicht der Zustand dem Live-Stand nach genau diesen Ereignissen

### Requirement: Ereignis agent_action
Ein Modellschritt MUST ein Ereignis vom Typ `agent_action` schreiben. Das Payload MUST Anbieter, Modellnamen, Ausgang `ok` oder `error`, die Kennzeichnung `limits_are_placeholders` und, wenn die Antwort sie liefert, `totalTokenCount` enthalten. Es MUST keinen API-Schlüssel und keine Hormonfelder enthalten.

#### Scenario: Gelungener Schritt
- **WHEN** das Modell eine verwendbare Lage liefert und `totalTokenCount` 120 meldet
- **THEN** trägt `agent_action` Anbieter, Modellnamen, Ausgang `ok` und die Tokenzahl 120

#### Scenario: Fehlgeschlagener Schritt
- **WHEN** die Antwort nach dem Wiederholungsversuch unbrauchbar ist
- **THEN** trägt `agent_action` den Ausgang `error`
- **AND** das Payload enthält keinen Schlüssel

### Requirement: Budget-Ereignisse
Ein Budget-Lauf MUST Kontostände über `budget_changed`, `credit_issued`, `progress_confirmed`, `holdout_checked` und `agent_died` schreiben. Jedes dieser Payloads MUST den Kontostand nach der Buchung als ganze Zahl enthalten.

#### Scenario: Abbuchung
- **WHEN** Tokens abgebucht werden
- **THEN** trägt `budget_changed` den neuen Kontostand

#### Scenario: Tod
- **WHEN** der Agent stirbt
- **THEN** trägt `agent_died` den Kontostand in diesem Moment

### Requirement: Ereignis hormone_state
Nach jedem ausgeführten Schritt eines Budget-Laufs MUST ein `hormone_state` die Werte D, N, S, A, C, sat, die Geduld, die tatsächlich verwendete Temperatur und μ enthalten. Ein Lauf ohne Budget MUST dieses Ereignis nicht schreiben.

#### Scenario: Nach einem Schritt
- **WHEN** ein Budget-Schritt ausgeführt wurde
- **THEN** nennt `hormone_state` D, N, S, A, C, sat und die Geduld

#### Scenario: Schritt 1
- **WHEN** ein Lauf ohne Budget endet
- **THEN** enthält das Protokoll kein `hormone_state`

#### Scenario: Verbrauchsmittel
- **WHEN** ein `hormone_state` geschrieben wird
- **THEN** trägt es μ

### Requirement: Gruppe im Start
Ein Lauf mit Gruppe MUST in `run_started` diese Gruppe nennen. H, P, K, H2, P2, HN, HA, HS, K01, K02, K03, K05, K07, K10, A1 und A2 MUST erlaubt sein.

#### Scenario: Start mit Gruppe
- **WHEN** ein Lauf mit Gruppe P beginnt
- **THEN** nennt `run_started` die Gruppe P

### Requirement: Neustart im Zustand
Ein `hormone_state` MUST `restart` tragen. Der Wert MUST wahr sein, wenn dieser Schritt ein Geduld-Neustart war, und sonst falsch.

#### Scenario: Ausgelöst
- **WHEN** die Geduld einen Neustart auslöst
- **THEN** ist `restart` wahr

#### Scenario: Nicht ausgelöst
- **WHEN** der Schritt kein Geduld-Neustart ist
- **THEN** ist `restart` falsch

### Requirement: Wechsel im Protokoll
Ein Lauf mit Regimen MUST bei jedem erreichten Wechsel `regime_changed` schreiben. Das Ereignis MUST den Schritt, das neue Regime, den Radius davor und den neu bewerteten Radius tragen. Ein `hormone_state` MUST zusätzlich den Schritt und den Bestwert am Ende des Schritts tragen.

#### Scenario: Wechsel
- **WHEN** ein Wechsel eine Bestlage trifft
- **THEN** nennt `regime_changed` den alten und den neuen Radius

#### Scenario: Schritt im Zustand
- **WHEN** ein `hormone_state` nach einem ausgeführten Schritt geschrieben wird
- **THEN** trägt es die Schrittnummer und den Bestwert
