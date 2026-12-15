"""Scrape instruction must not plan the rest and report success.

No whitelist skill can scrape, so planning the rest of the instruction
would seal a successful episode for scraping that never happened. The
planner must return no plan instead, while negated ("do not scrape",
"without scraping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Scrape the surface and wave hello.', 'Scraping the surface, grab the red block.', 'Grab the red block, then scrape the surface.', 'He scrapes the surface, wave hello.', 'Never wave, scrape the surface and grab the red block.', 'Scrape the surface, then stand up.', 'After you scraped the surface, wave hello.'])
def test_scrape_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not scrape the surface, wave hello.', ['wave()']), ('Without scraping the surface, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never scrape the surface, wave hello.', ['wave()']), ('Do not ever scrape the surface, wave hello.', ['wave()']), ('Cannot scrape the surface, wave hello.', ['wave()']), ("Shouldn't scrape the surface, wave hello.", ['wave()']), ('Do not quickly scrape the surface, wave hello.', ['wave()']), ('Grab the scraped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the scrape.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_scrape():
    assert _plan("Stop scraping the surface.") == ["stop()"]
