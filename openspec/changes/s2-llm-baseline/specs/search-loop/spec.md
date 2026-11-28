# Spec Delta

## ADDED Requirements

### Requirement: Sprachmodell an derselben Schnittstelle
Die Schleife MUST Gemini, Groq und Ollama über dieselbe `propose`-Schnittstelle rufen wie Zufall und lokale Verbesserung. Der Austausch des Erzeugers MUST die Regel nicht ändern, nach der nur der Prüfer eine Bestmarke übernimmt. Der voreingestellte Modellerzeuger MUST Gemini sein.

#### Scenario: Austausch ohne neue Schleife
- **WHEN** ein Lauf den Erzeuger `ollama` statt `gemini` verwendet
- **THEN** prüft dieselbe Schleife die gelieferten Mittelpunkte
- **AND** eine schlechtere Lage wird nicht zur Bestmarke
