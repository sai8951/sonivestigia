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


@pytest.fixture
def grid(runner, tmp_path):
    """Small metadata-only records with one complete development condition grid."""
    generator = runner.digest(Path(runner.windows.__file__).read_bytes())
    rows = []
    for seed in range(20):
        for rate in runner.RATES:
            for family in runner.FAMILIES + runner.CONTROLS:
                for bed in (runner.BEDS if family in runner.FAMILIES else ('negative',)):
                    starts = [] if bed == 'negative' else [rate*i//2+1 for i in range(1, 19)]
                    starts = [s+1 if s*22050 % (rate*256) == 0 else s for s in starts]
                    rows.append(dict(key=[seed, rate, family, bed], group=seed,
                                     samples=10*rate, starts=starts, generator=generator,
                                     dtype='<f4', sha256=f'{len(rows):064x}'))
    path = tmp_path/'manifest.json'
    checksum = runner.save(path, rows)
    for row in rows:
        rate = row['key'][1]
        frames = [round(s*22050/(rate*256)) for s in row['starts']]
        row.update(runner.match(rate, row['starts'], frames))
    runner.verify_records(rows, path, checksum)
    return rows, path, checksum


@pytest.mark.parametrize('field,value', [
    ('group', -1), ('dtype', 'bad'), ('generator', 'bad'), ('sha256', 'bad'),
    ('frames', []), ('pairs', []),
    ('sha256', 'f'*64), ('frames', [-1]), ('frames', [862]),
    ('missed', [0]), ('extra', [0]),
])
def test_reject_corrupt_record(runner, grid, field, value):
    grid[0][0][field] = value
    with pytest.raises(ValueError):
        runner.report(*grid)


def test_reject_rewritten_manifest(runner, grid):
    grid[1].write_bytes(grid[1].read_bytes() + b' ')
    with pytest.raises(ValueError, match='manifest changed'):
        runner.report(*grid)


@pytest.mark.parametrize('gate', ['controls', 'f1', 'timing', 'burst', 'empty'])
def test_score_valid_but_poor_detections(runner, grid, gate):
    assert runner.report(*grid)['decision']['status'] == 'pass'
    for row in grid[0]:
        seed, rate, family, bed = row['key']
        frames = row['frames']
        if gate == 'controls' and bed == 'negative':
            frames = [1]
        elif gate == 'f1' and bed != 'negative':
            frames = [1, 6, 11, 16, 21] + frames
        elif gate == 'timing':
            # One hop after the first frame at or after each reference.
            frames = [1 + (s*22050 + rate*256-1)//(rate*256) for s in row['starts']]
        elif gate == 'burst' and family == 'burst' and seed < 5:
            frames = []
        elif gate == 'empty':
            frames = []
        row.update(runner.match(rate, row['starts'], frames))
    decision = runner.report(*grid)['decision']
    if gate == 'empty':
        assert decision['status'] == 'invalid'
    else:
        assert decision['status'] == 'fail'
        assert [k for k, passed in decision['checks'].items() if not passed] == [gate]


def test_preserve_partial_records(runner, tmp_path, monkeypatch):
    import json

    def interrupt(rows, spool, completed):
        completed.append(dict(index=0))
        raise RuntimeError('simulated interruption')

    monkeypatch.setattr(runner, 'generate', lambda spool, *, split: [])
    monkeypatch.setattr(runner, 'analyze_rows', interrupt)
    out = tmp_path/'run'
    with pytest.raises(RuntimeError, match='simulated interruption'):
        runner.run(out)
    assert 'simulated interruption' in (out/'error.log').read_text()
    assert json.loads((out/'partial.json').read_bytes()) == [dict(index=0)]
    assert not (out/'report.json').exists()


def test_independent_form_is_empty_and_static(runner, monkeypatch):
    from benchmarks import omnia_report as forms

    def forbidden(*args, **kwargs):
        pytest.fail('template rendering must not generate any PCM')

    monkeypatch.setattr(runner.windows, 'fixtures', forbidden)
    split = runner.Split.INDEPENDENT
    blank = forms.render(split)
    assert blank == (forms.ROOT/'docs/omnia-report.md').read_text(encoding='utf-8')
    assert 'INDEPENDENT · UNRUN' in blank
    assert ' | pass | ' not in blank
    assert sum(line.startswith(('| 22050 |', '| 44100 |', '| 48000 |'))
               for line in blank.splitlines()) == 39
    config = forms.configuration(split)
    dev = forms.configuration(runner.Split.DEVELOPMENT)
    assert config.pop('seeds') == list(range(100, 120))
    assert dev.pop('seeds') == list(range(20))
    assert config.pop('split') != dev.pop('split')
    assert config == dev


def test_wrong_split_rejected(runner, grid):
    from benchmarks import omnia_report as forms

    with pytest.raises(ValueError, match='condition'):
        runner.report(*grid, split=runner.Split.INDEPENDENT)
    with pytest.raises(ValueError, match='wrong split'):
        forms.render(runner.Split.INDEPENDENT, runner.report(*grid))


def test_development_form_checks_saved_results(runner, grid):
    from benchmarks import omnia_report as forms

    rows, path, sha = grid
    folder = path.parent
    config = forms.configuration(runner.Split.DEVELOPMENT)
    scores = runner.report(*grid)
    scores.update({k: config[k] for k in ('python', 'numpy', 'platform')})
    scores.update(manifest=sha, ticks_per_second=runner.CLOCK,
                  runner=config['pins']['benchmarks/omnia_evaluate.py'],
                  predictions=runner.save(folder/'predictions.json', rows))
    runner.save(folder/'report.json', scores)
    preview = forms.render(runner.Split.DEVELOPMENT, forms.verified_development(folder))
    assert 'DEVELOPMENT · PASS' in preview
    assert '19440/19440' in preview and '0 / 40 min' in preview
    scores['cells'][0]['tp'] -= 1
    runner.save(folder/'report.json', scores)
    with pytest.raises(ValueError, match='inconsistent cells'):
        forms.verified_development(folder)
    (folder/'predictions.json').write_bytes(b'[]')
    with pytest.raises(ValueError, match='prediction digest'):
        forms.verified_development(folder)


def test_independent_requires_authorization(runner, tmp_path, monkeypatch):
    from benchmarks import omnia_run

    def forbidden(*args, **kwargs):
        pytest.fail('unauthorized execution must not generate PCM')

    monkeypatch.setattr(runner, 'generate', forbidden)
    with pytest.raises(ValueError, match='authorization'):
        omnia_run.run(tmp_path/'run', tmp_path, runner.Split.INDEPENDENT)
    with pytest.raises(ValueError, match='reviewed execution path'):
        runner.run(tmp_path/'run', split=runner.Split.INDEPENDENT)
    assert not (tmp_path/'run').exists()


def test_authorization_binds_run_and_evidence(runner, tmp_path):
    from benchmarks import omnia_run

    path = tmp_path/'approval.json'
    directory = tmp_path/'run'
    approval = dict(run_id='run', configuration_sha256='config', inventory_sha256='inventory',
                    template_sha256='template', reviewer='reviewer',
                    approved_at_utc='2026-12-23T00:00:00Z', approval_reference='reference')
    runner.save(path, approval)
    assert omnia_run.validate_authorization(path, directory, 'config', 'inventory', 'template') == approval
    for field in ('run_id', 'configuration_sha256', 'inventory_sha256', 'template_sha256'):
        runner.save(path, {**approval, field: 'changed'})
        with pytest.raises(ValueError, match='does not match'):
            omnia_run.validate_authorization(path, directory, 'config', 'inventory', 'template')
    for field in ('reviewer', 'approved_at_utc', 'approval_reference'):
        runner.save(path, {**approval, field: ''})
        with pytest.raises(ValueError, match='missing authorization'):
            omnia_run.validate_authorization(path, directory, 'config', 'inventory', 'template')


def test_source_overlap_and_pre_scoring_stop(runner, grid, tmp_path, monkeypatch):
    from benchmarks import omnia_run

    rows, _, _ = grid
    excluded = [rows[0]]
    separate = next(row for row in rows if row['group'] != excluded[0]['group'])
    omnia_run.reject_overlap([separate], excluded)
    with pytest.raises(ValueError, match='group'):
        omnia_run.reject_overlap(rows[:1], excluded)
    with pytest.raises(ValueError, match='sha256'):
        omnia_run.reject_overlap([{**separate, 'sha256': excluded[0]['sha256']}], excluded)

    def forbidden(*args, **kwargs):
        pytest.fail('overlap must stop before analysis')

    def preflight(manifest, checksum):
        omnia_run.reject_overlap(manifest, excluded)

    monkeypatch.setattr(runner, 'generate', lambda spool, *, split: rows)
    monkeypatch.setattr(runner, 'analyze_rows', forbidden)
    directory = tmp_path/'overlap'
    with pytest.raises(ValueError, match='group'):
        runner.run(directory, before_scoring=preflight, archive_pcm=True)
    assert (directory/'manifest.json').exists()
    assert (directory/'inputs.pcm').exists()
    assert (directory/'partial.json').exists()
    assert not (directory/'predictions.json').exists()
