# Design

## Context

Siehe proposal.md. Die Felder standen untereinander.

## Goals / Non-Goals

**Goals:**

- Packung, Kurven, Meldungen, Anbieter, Tokens und Steuerung gleichzeitig sichtbar.
- Listen scrollen im Feld.

**Non-Goals:**

- Dieselbe Enge unter 1180 Bildpunkten Breite. Dort darf die Seite scrollen.

## Decisions

- CSS-Grid und Viewport-Einheiten. Die Packung bleibt quadratisch und schrumpft mit dem Fenster.
- Das Kurvenfeld legt weitere Kurven nebeneinander, damit ein späteres Budget die Seite nicht verlängert.

## Risks / Trade-offs

- [Sehr schmale Fenster] → Unter 1180 Bildpunkten Breite oder 760 Höhe darf die Seite scrollen.

## Open Questions

Keine.
