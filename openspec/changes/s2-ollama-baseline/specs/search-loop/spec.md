# Spec Delta

## ADDED Requirements

### Requirement: Ollama an derselben Schnittstelle
Die Schleife MUST den Ollama-Erzeuger über dieselbe `propose`-Schnittstelle rufen wie Zufall und lokale Verbesserung. Der Austausch des Erzeugers MUST die Regel nicht ändern, nach der nur der Prüfer eine Bestmarke übernimmt.

#### Scenario: Austausch ohne neue Schleife
- **WHEN** ein Lauf den Erzeuger `ollama` statt `local` verwendet
- **THEN** prüft dieselbe Schleife die gelieferten Mittelpunkte
- **AND** eine schlechtere Lage wird nicht zur Bestmarke
