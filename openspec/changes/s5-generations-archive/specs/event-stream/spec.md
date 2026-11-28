# Spec Delta

## ADDED Requirements

### Requirement: Ereignisse der Generationen
Geburt, Tod, Migration, Familie, Stamm und eine neue Archivzelle MUST als `birth`, `death`, `migration`, `family_update`, `tribe_update` und `archive_cell_updated` geschrieben werden. `archive_cell_updated` MUST n, die beiden Klassen und den vom Prüfer gemeldeten Radius enthalten.

#### Scenario: Neue Elite
- **WHEN** eine Zelle ihren Elite wechselt
- **THEN** nennt `archive_cell_updated` die Zelle und den neuen Radius

#### Scenario: Migration
- **WHEN** ein Agent den Stamm wechselt
- **THEN** nennt `migration` Herkunft und Ziel
