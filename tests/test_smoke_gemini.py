"""Manueller Smoke-Test. pytest lässt ihn aus, solange nicht -m smoke gesetzt ist.

Er ruft die echte Gemini API nur an, wenn GEMINI_API_KEY gesetzt ist.
"""

import os

import pytest

from ki_hormone.generators import SearchState
from ki_hormone.llm import LlmFailure, LlmGenerator
from random import Random


@pytest.mark.smoke
def test_gemini_free_tier_answers_once():
    if not os.environ.get("GEMINI_API_KEY"):
        pytest.skip("GEMINI_API_KEY is not set")
    generator = LlmGenerator("gemini")
    state = SearchState(n=5, step=1, best_centers=None, best_radius=None, rng=Random(0))
    try:
        centers = generator.propose(state)
    except LlmFailure as failure:
        assert os.environ["GEMINI_API_KEY"] not in str(failure.action)
        pytest.fail(f"gemini smoke failed: {failure.action.get('detail') or failure.fatal}")
    assert len(centers) == 5
    assert generator.last_action["provider"] == "gemini"
    assert generator.last_action["totalTokenCount"] > 0
    assert os.environ["GEMINI_API_KEY"] not in json_dumps(generator.last_action)


def json_dumps(payload: dict) -> str:
    import json

    return json.dumps(payload)
