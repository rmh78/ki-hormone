# ki-hormone

Forschungsexperiment: erfindende Agenten sollen später künstliche Hormone als langsamen inneren Zustand bekommen. Zuerst steht die Aufgabe, und die ist die Kreispackung gleich großer Kreise im Einheitsquadrat. Fortschritt stellt nur ein automatischer Prüfer fest. Ein Mensch und ein Sprachmodell verteilen kein Futter.

Dieser Stand umfasst Prüfer, Live-Ansicht, Modellerzeuger und Tokenbudget. Er läuft lokal, ohne GPU. Zufallskandidaten, eine einfache lokale Verbesserung oder ein Sprachmodell suchen, der Prüfer urteilt, der Browser zeigt den Lauf. Das Konto gilt für Modellerzeuger. Der Gruppenvergleich kann dem lokalen Erzeuger zusätzlich feste Schrittkosten geben.

OpenSpec ist `@fission-ai/openspec` **2.2.0** (npm-Dist-Tag `latest` und GitHub-Release `v2.2.0` vom 24. November 2026). Das Repository wurde mit dieser Version initialisiert, eine ältere Struktur gab es nicht.

- Dauerhafte Specs: `openspec/specs/`
- Erledigte Vorschläge: `openspec/changes/archive/`
- Nur spezifiziert: `openspec/changes/s3-token-budget/`, `s4-hormones/`, `s5-generations-archive/`

## Start auf einem MacBook

Voraussetzung ist Python 3.11 oder neuer. Node ist nur für den Reducer-Test nötig, nicht für den Lauf.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m ki_hormone
```

Die Ansicht liegt auf [http://127.0.0.1:8765](http://127.0.0.1:8765). `PORT` ändert den Port. Protokolle schreibt der Lauf nach `runs/<run_id>.jsonl`.

In der Ansicht:

- `n` von 5 bis 30, Seed, Schrittzahl, Takt und Erzeuger wählen. `lokale Verbesserung` verschiebt die Bestpackung, `Zufall` setzt jedes Mal neue Punkte.
- Start zeichnet die aktuelle Lage und die beste Packung. Überlappungen und Randverletzungen sind rot, eine neue Bestmarke bekommt einen goldenen Rahmen.
- Pause hält den Lauf an der nächsten Schrittgrenze an. Stopp beendet ihn.
- Ein zweiter Browser auf derselben Adresse sieht denselben Lauf, auch wenn er erst mittendrin geöffnet wird. Die Ansicht sagt `du hast gestartet` oder `zuschauen`. Schließen eines Fensters beendet den Lauf nicht.
- Die Referenz bleibt leer. Ein selbst geprüfter Radius von [packomania.com/csq](https://www.packomania.com/csq/) erscheint als Linie in der Kurve. Es ist kein Rekord hinterlegt.
- Ein gespeichertes Protokoll lässt sich laden und mit Abspielen, Pause und Zum Ende wiedergeben. Dieselbe Faltung wie im Live-Lauf baut den Zustand auf. Der Erzeuger läuft dabei nicht noch einmal.

## Vergleich

Vom Repo-Wurzelverzeichnis:

```bash
python -m ki_hormone.compare
```

Der Befehl schreibt `docs/results/group-comparison.md`, `docs/results/group-trajectories.svg` und `docs/results/hormone-decay.svg`. Das ist der Vergleich auf den Seeds 4000 bis 4199 und die Replikation auf 5000 bis 5199, in den gegenläufigen Regimen, mit ausgeschalteter Energie-Regel. Das Urteil folgt `docs/results/criterion.md`. Die ältere Knappheitstabelle bleibt im Git-Verlauf. Den Nahrungswert 70835 sucht

```bash
python -m ki_hormone.calibrate
```

auf den Seeds 1000 bis 1099, nur für Gruppe K, so dass etwa die Hälfte überlebt.

## Wechselnde Welt

```bash
python -m ki_hormone.shifting
```

Der Befehl schreibt `docs/results/regime-comparison.md` und `docs/results/regime-hormones.svg`. Die Nahrung dafür sucht dieselbe Regel wie die Kalibrierung, auf den Seeds 1000 bis 1099, mit Obergrenze 200 und den zwei Regimen. Das Ergebnis steht in `docs/results/regime-calibration.md`. Ein Live-Lauf nutzt die Regime, damit die Kurven den Wechsel als senkrechte Linie zeigen. Die Voreinstellung der Nahrung bleibt 10000.

## Gegenläufige Temperaturen

```bash
python -m ki_hormone.opposed
```

Der Befehl schreibt `docs/results/opposed-calibration.md`. Zwei Regime, Energie-Regel aus, feste Temperaturen von 0.1 bis 1.0. Die Seeds liegen außerhalb der späteren Testblöcke.

## Replikation

```bash
python -m ki_hormone.replicate
```

Der Befehl schreibt `docs/results/replication.md` und `docs/results/survival-replication.svg`. Dieselben Kosten und dieselbe Nahrung, Seeds 2000 bis 2199, Gruppen H, P, K und die Ablationen H−N, H−A, H−S.

## Tests

```bash
pytest
```

Der JavaScript-Vergleich ruft `node` auf. Ohne Node schlägt nur dieser eine Test fehl, der Prüfer und die Schleife laufen weiter.

Spec prüfen, wenn die OpenSpec-CLI 2.2.0 installiert ist:

```bash
npm install -g @fission-ai/openspec@2.2.0
openspec validate --all --strict
```

## Was Schritt 1 festlegt

- Der erreichte Radius ist das Minimum aus Randabständen und halben Paarabständen. Die Toleranz ist `1e-9`. Gültig ist eine Lage, wenn der Radius mindestens `-1e-9` ist.
- Verstöße zählt der Prüfer gegen einen Referenzradius. Der Lauf nimmt dafür den bisher besten Radius, sobald es einen gibt.
- Jedes Ereignis trägt Zeitstempel, Laufnummer, Laufkennung, Typ und Payload. Unbekannte Typen und Felder bleiben erhalten. Dieselbe Zeile geht ins Protokoll und über den WebSocket.
- Kandidaten kommen nur aus einer austauschbaren `propose`-Schnittstelle. Die Bestmarke setzt nur der Prüfer.

## Noch nicht gebaut

Schritt 2 ist umgesetzt, aber ohne echten Netzaufruf im normalen Test. Standard ist die Gemini API im Free Tier. Das Modell kommt aus `GEMINI_MODEL` und ist ungesetzt `gemini-3.1-flash-lite`. Groq nutzt `GROQ_MODEL`, ungesetzt `openai/gpt-oss-20b`. Der Schlüssel kommt nur aus `GEMINI_API_KEY`. In der Ansicht ist `Fake (Aufzeichnung)` vorausgewählt; Modell und eine API-Meldung stehen in der Anzeige. Ollama mit `llama3.2:3b` ist die lokale Alternative. Ein manueller Smoke-Test ist `pytest -m smoke`, und nur wenn der Schlüssel gesetzt ist. HTTP 500, 502, 503 und 504 werden mit begrenztem Backoff wiederholt. Das Tokenbudget ist das Konto des Modellerzeugers: vor dem Aufruf wird Prompt plus Ausgabedeckel reserviert und danach mit der gemeldeten Tokenzahl verrechnet, Futter gibt es nur nach bestätigtem Fortschritt, 75 Prozent sofort und der Rest nur wenn der Held-out-Satz die Verbesserung bestätigt. Bei null stirbt der Agent. Die fünf Hormone werden daraus und aus der Held-out-Auswertung berechnet. sat bewegt sich nur, wenn eine Auswertung stattfand. Gruppe H lässt N, A und S auf Streuung, Temperatur und Neustart wirken, Gruppe P liest fest 0.5, Gruppe K hält die Temperatur auf 0.3. D und C ändern die Vorschläge nicht. Die Tagesgrenze des Anbieters bleibt eine zweite Knappheit und löst allein keinen Tod aus. Archiv und Generationen bleiben Vorschläge.

## Annahmen

Sie sind lokal und umkehrbar. Offene Punkte stehen am Ende des Pull Requests.

- Ein Radius von 0, also Kreise ohne Ausdehnung auf dem Rand, gilt als gültig, aber nicht als Verbesserung gegenüber einer positiven Bestmarke.
- Rot in der Ansicht heißt: der Prüfer hat gegen den Referenzradius eine Überlappung oder eine Randverletzung gemeldet. Zusätzlich steht dort `ungültig`, wenn die Lage selbst keinen nichtnegativen Radius hat.
- Die y-Achse im Quadrat zeigt nach oben.
- Die Packomania-Linie ist Ansichtssache und steht nicht im Protokoll.
