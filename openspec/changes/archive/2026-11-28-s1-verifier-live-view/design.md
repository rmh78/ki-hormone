# Design

## Context

Siehe proposal.md. Das Repository ist leer bis auf die Projektzeile. Der Lauf soll auf einem MacBook ohne GPU und ohne Cloud-Dienst beobachtbar sein. OpenSpec 2.2.0 ist die Spezifikationsform.

## Goals / Non-Goals

**Goals:**

- Reiner, deterministischer Prüfer mit fester Toleranz.
- Eine Ereignishülle, die spätere Typen nicht ablehnt.
- Dieselbe Zustandsfaltung für Live-Nachrichten und für das Abspielen einer Datei.
- Ein Erzeuger, den ein Test und später ein Ollama-Agent ersetzen können, ohne die Schleife umzuschreiben.

**Non-Goals:**

- Sprachmodell, Tokenbudget, Hormone, Archiv, Stammbaum.
- Eintragen ungeprüfter Packomania-Rekorde.
- Ein Build-Schritt oder ein Frontend-Framework.

## Decisions

### Geometrie

Das Einheitsquadrat ist abgeschlossen: `[0, 1] × [0, 1]`. Der erreichte gemeinsame Radius ist das Minimum aus den vier Randabständen jedes Mittelpunkts und den halben euklidischen Paarabständen. Er ist negativ, wenn ein Mittelpunkt außerhalb liegt. Gültig ist eine Lage genau dann, wenn dieser Radius mindestens `-1e-9` ist. Die Toleranz ist fest `1e-9`.

Verstöße werden gegen einen Referenzradius erklärt. Ohne Angabe ist das `max(erreicht, 0)`. Die Schleife übergibt, sobald eine Bestpackung existiert, deren Radius. Dadurch werden schlechtere Kandidaten rot, ohne dass der erreichte Radius selbst verletzt wird. Paare und Kanten sind stabil sortiert, damit dieselbe Eingabe dasselbe JSON ergibt.

Diese Festlegung ist umkehrbar: Ein expliziter Sollradius als zusätzliche Eingabe könnte später dazukommen, ohne die jetzige Ausgabe zu streichen.

### Ereignisse

Jedes Ereignis ist ein JSON-Objekt mit `ts` (UTC, Millisekunden, Suffix `Z`), `seq` (Laufnummer ab 1, lückenlos), `run_id`, `type` und `payload`. Unbekannte Felder und unbekannte Typen werden gespeichert und weitergereicht. Dieselbe Bytefolge, die in die JSONL-Datei geht, geht als WebSocket-Text an den Browser. Steuernachrichten der Verbindung tragen `channel: "control"` und landen nicht im Protokoll.

Die Ansicht faltet Ereignisse. Sie rechnet die Geometrie nicht neu. Abspielen liest die Datei und faltet sie in derselben Reihenfolge. Eine unvollständige letzte Zeile wird verworfen.

### Schleife und Erzeuger

`propose(state) -> centers` ist die einzige Stelle, an der Kandidaten entstehen. Schritt 1 liefert `random` und `local`. Lokal heißt: mit kleiner Normalstreuung um die Bestpackung, gelegentlich ein kompletter Neustart; die Streuung darf das Quadrat verlassen. Der Lauf zieht keine eigenen Zufallszahlen. Nur der Prüfer setzt eine neue Bestmarke, und nur bei einem gültigen Radius, der die bisherige Marke um mehr als die Toleranz übersteigt.

### Technik

Python 3.11+ und aiohttp in einem Prozess: statische Dateien und ein WebSocket auf `127.0.0.1`. Die Ansicht ist HTML, CSS und zwei JavaScript-Module ohne Build. Der Reducer liegt doppelt vor, in Python und im Browser, und ein Test vergleicht beide Faltungen. Protokolle liegen unter `runs/` und sind gitignoriert.

### Referenzlinie

Das Zahlenfeld startet leer. Ein eingetragener Wert zeichnet nur eine horizontale Linie in der Kurve. Er gehört zur Ansicht, nicht zum Protokoll. Die Quelle wird als Link auf https://www.packomania.com/csq/ genannt, ohne übernommene Rekordwerte.

### Zeichnung

Die y-Achse zeigt nach oben. Die beste Packung ist ein blauer Umriss mit ihrem Radius. Die aktuelle Lage wird mit dem Referenzradius der Prüfung gezeichnet; beteiligte Kreise und Kanten sind rot. Eine Verbesserung setzt einen kurzen goldenen Rahmen.

## Risks / Trade-offs

- [Doppelter Reducer driftet auseinander] → Ein Test faltet dasselbe Protokoll in Python und in Node und vergleicht den Zustand.
- [Rot heißt hier „besteht den besten Radius nicht“, nicht nur „Mittelpunkt außerhalb“] → Die Ansicht nennt zusätzlich `gültig` oder `ungültig` nach dem Prüfer. Beides ist sichtbar.
- [aiohttp ist die einzige Laufzeitabhängigkeit] → Bewusst eine Bibliothek, damit HTTP und WebSocket auf einem Port liegen.

## Migration Plan

Kein Bestand. Rollback ist das Entfernen des Pakets. Die Ereignishülle ist additiv: spätere Typen brauchen keine neue Dateiform.

## Open Questions

Keine, die Schritt 1 umbauen würden. Die Annahmen oben sind lokal und umkehrbar. Offene wissenschaftliche Festlegungen für Budget, Hormone und Generationen stehen in den Entwürfen S3 bis S5 und blockieren diesen Schritt nicht.
