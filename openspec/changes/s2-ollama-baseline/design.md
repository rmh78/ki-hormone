# Design

## Context

Siehe proposal.md. Die Schleife aus Schritt 1 ruft `propose(state)` auf. Dieser Schritt liefert eine weitere Implementierung. Er wird nicht ausgeführt, solange Schritt 2 nicht geöffnet ist.

## Goals / Non-Goals

**Goals:**

- Lokales Ollama als einziger Modellweg.
- Dieselbe Übernahmeregel des Prüfers.
- Eine Vergleichsbedingung ohne Hormone.

**Non-Goals:**

- Tokenbudget, Hormone, Archiv, Generationen.
- Ein Modell automatisch herunterladen oder ein Cloud-API ansprechen.

## Decisions

- Basisadresse vorgegeben `http://127.0.0.1:11434`, konfigurierbar. Der Modellname ist Pflicht und hat keinen stillen Default. Der Lauf zieht kein Modell.
- Ein Schritt ist ein Chat-Aufruf. Die Antwort muss JSON `{"centers": [[x, y], ...]}` der Länge n sein. Ein Parse-Fehler darf einmal wiederholt werden, danach schreibt der Lauf `agent_action` mit dem Fehler und übernimmt nichts.
- Ist Ollama beim Start nicht erreichbar, endet der Lauf mit `run_finished` und dem Grund `ollama_unreachable`, ohne erfundene Kandidaten.
- Die Sampling-Temperatur dieser Vergleichsbasis ist konfigurierbar und voreingestellt 0.7. Sie ist nicht die spätere Politik-Temperatur 0.3 gegen 1.0.
- Prompt und Ereignisse dürfen die Namen D, N, S, A, C nicht als Zustand führen.

## Risks / Trade-offs

- [Kleine lokale Modelle liefern kein gültiges JSON] → Ein Wiederholungsversuch, danach ein sichtbares Fehlerereignis statt eines erfundenen Kandidaten.
- [Temperatur 0.7 wird später mit der Politik-Temperatur verwechselt] → Die Vergleichsbasis benennt sie als Sampling-Temperatur. Schritt 4 setzt die Politik-Temperatur ausdrücklich.

## Open Questions

Keine, die die Schnittstelle ändern. Der konkrete Modellname bleibt eine Einstellung des Laufs.
