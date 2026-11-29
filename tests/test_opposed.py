"""Energie-Schalter und die Welt ohne gemeinsame beste Temperatur."""

from pathlib import Path

import pytest

from ki_hormone.events import EventLog, read_jsonl
from ki_hormone.generators import LocalImprovementGenerator
from ki_hormone.opposed import (
    REGIME0_SEEDS,
    REGIME1_SEEDS,
    SWITCH_SEEDS,
    TEMPERATURES,
)
from ki_hormone.regimes import OPPOSED_CELL, OPPOSED_WIDTH, opposed_high, opposed_low
from ki_hormone.simulation import RunConfig, run_simulation

ROOT = Path(__file__).parents[1]
RESERVED = set(range(4000, 4200)) | set(range(5000, 5200))


def _temperatures(tmp_path: Path, **config) -> list[float]:
    log = EventLog(tmp_path / "run.jsonl", "run")
    run_simulation(
        RunConfig(n=5, seed=1, steps=40, budget_tokens=5000, local_step_cost=97, tokens_per_unit=1, **config),
        log,
        LocalImprovementGenerator(),
    )
    log.close()
    return [
        float(event["payload"]["temperature"])
        for event in read_jsonl(log.path)
        if event["type"] == "hormone_state"
    ]


def test_the_logistic_center_stays_and_the_grid_snaps():
    assert opposed_low(0.5, OPPOSED_WIDTH) == pytest.approx(0.5)
    assert opposed_high(0.2, OPPOSED_CELL) == pytest.approx(0.28)
    assert opposed_high(1.2, OPPOSED_CELL) == pytest.approx(1.0)
    assert opposed_high(-0.2, OPPOSED_CELL) == pytest.approx(0.0)


def test_energy_rule_off_keeps_the_fixed_temperature_when_the_budget_is_low(tmp_path: Path):
    held = _temperatures(tmp_path / "off", group="H", energy_rule=False, fixed_temperature=0.2)
    forced = _temperatures(tmp_path / "on", group="H")
    assert held[-1] == pytest.approx(0.2)
    assert forced[-1] == pytest.approx(1.0)


def test_calibration_seeds_are_disjoint_and_the_proof_is_committed():
    assert set(REGIME0_SEEDS).isdisjoint(RESERVED)
    assert set(REGIME1_SEEDS).isdisjoint(RESERVED)
    assert set(SWITCH_SEEDS).isdisjoint(RESERVED)
    assert set(REGIME0_SEEDS).isdisjoint(REGIME1_SEEDS)
    assert set(REGIME1_SEEDS).isdisjoint(SWITCH_SEEDS)
    assert TEMPERATURES == (0.1, 0.2, 0.3, 0.5, 0.7, 1.0)
    text = (ROOT / "docs/results/opposed-calibration.md").read_text(encoding="utf-8")
    assert "Beleg: jede feste Temperatur ist in mindestens einem Regime schlechter." in text
    assert "Seeds 6000 bis 6079" in text
    assert "Seeds 6300 bis 6379" in text
    assert "| 1.0 | 0.06025 | beste |" in text
    assert "Erholung" in text
