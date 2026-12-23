"""Development-only protocol checks, including isolated wheel CI runs."""
from pathlib import Path

import pytest


@pytest.fixture
def runner(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from benchmarks import omnia_evaluate
    return omnia_evaluate


@pytest.mark.parametrize('offset', [-1201, -1200, 1200, 1201])
def test_match_boundary(runner, offset):
    # Frame 147 is exactly sample 81920 at 48 kHz.
    row = runner.match(48000, [81920 + offset], [147])
    if abs(offset) == 1200:
        assert row['pairs'][0]['ticks'] == -offset * 147
    else:
        assert row['extra'] == row['missed'] == [0]


def test_tie_and_duplicates(runner):
    row = runner.match(22050, [384], [2, 1, 1])
    assert row['pairs'][0]['prediction'] == 1
    assert row['extra'] == [0, 2]
    assert runner.summary([row])['precision'] == 1/3


def test_empty_and_exposure(runner):
    pos = runner.summary([runner.match(22050, [384], [])])
    assert pos['precision'] is None and pos['recall'] == 0
    assert runner.gates(pos, {}, {})['status'] == 'invalid'
    neg = runner.summary([runner.match(22050, [], [1]), runner.match(22050, [], [])])
    assert neg['seconds'] == 20 and neg['fp_min'] == 3


def test_gate_boundaries(runner):
    pos = dict(tp=18, fp=1, fn=3, median_ms=12)
    families = {f: dict(tp=4, references=5) for f in runner.FAMILIES}
    neg = dict(seconds=2400, fp=40)
    assert runner.gates(pos, families, neg)['status'] == 'pass'
    for field, value in [('fp', 2), ('median_ms', 12.00001)]:
        assert runner.gates({**pos, field: value}, families, neg)['status'] == 'fail'
    assert runner.gates(pos, families, dict(neg, fp=41))['status'] == 'fail'
    families['burst']['tp'] = 3
    assert runner.gates(pos, families, neg)['status'] == 'fail'


def test_reject_incomplete_or_duplicate_grid(runner):
    rows = [dict(key=[s, r, f, b]) for s in range(20) for r in runner.RATES
            for f in runner.FAMILIES + runner.CONTROLS
            for b in (runner.BEDS if f in runner.FAMILIES else ('negative',))]
    for bad in (rows[:-1], rows[:-1] + rows[:1], rows + rows[:1]):
        with pytest.raises(ValueError, match='condition'):
            runner.validate(bad)
