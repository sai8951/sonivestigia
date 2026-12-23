"""Rehearse the fixed Omnia protocol on development inputs only."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import platform
import statistics
import tempfile

import numpy as np

from sonivestigia import omnia
from . import windows

RATES = (22050, 44100, 48000)
FAMILIES = ('impulse', 'burst', 'decay')
BEDS = ('quiet', '20', '10')
CONTROLS = ('tone', 'ramp', 'noise', 'filter')
CLOCK = math.lcm(*RATES)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    data = json.dumps(value, allow_nan=False, sort_keys=True, indent=2).encode() + b'\n'
    path.write_bytes(data)
    return digest(data)


def validate(rows):
    conditions = [(f, b) for f in FAMILIES for b in BEDS]
    conditions.extend((c, 'negative') for c in CONTROLS)
    expected = Counter((seed, r, f, b) for seed in range(20)
                       for r in RATES for f, b in conditions)
    if Counter(tuple(row['key']) for row in rows) != expected:
        raise ValueError('missing, unexpected or repeated condition')
    if len({row['sha256'] for row in rows}) != len(rows):
        raise ValueError('duplicate PCM')
    for row in rows:
        seed, r, family, bed = row['key']
        starts = row['starts']
        if row['samples'] != 10*r or len(starts) != (0 if bed == 'negative' else 18):
            raise ValueError('invalid duration or reference count')
        if any(not (r <= 2*s <= 19*r) or s*22050 % (256*r) == 0 for s in starts):
            raise ValueError('invalid edge or hop alignment')
        if any(4*(b-a) < r for a, b in zip(starts, starts[1:])):
            raise ValueError('overlapping references')


def generate(spool):
    rows = []
    generator = digest(Path(windows.__file__).read_bytes())
    for rate in RATES:
        for seed in range(20):
            for family, bed, raw, starts in windows.fixtures(rate, seed, sample_indices=True):
                pcm = raw.astype('<f4')
                if not np.isfinite(pcm).all():
                    raise ValueError('nonfinite input')
                rows.append(dict(key=[seed, rate, family, bed], group=seed,
                                 samples=len(pcm), dtype='<f4', sha256=digest(pcm),
                                 starts=starts.tolist(), generator=generator))
                spool.write(pcm)
    validate(rows)
    spool.seek(0)
    return rows


def match(rate, starts, frames):
    # Isolated references have disjoint tolerance intervals. Use integer
    # ticks common to all input rates so even the pooled median is exact.
    remaining = set(range(len(frames)))
    pairs, missed = [], []
    for j, s in enumerate(starts):
        def error(i):
            return frames[i]*256*(CLOCK//22050) - s*(CLOCK//rate)

        i = min(remaining, key=lambda i: (abs(error(i)), frames[i], i), default=None)
        if i is None or 40*abs(error(i)) > CLOCK:
            missed.append(j)
        else:
            pairs.append(dict(reference=j, prediction=i, ticks=error(i)))
            remaining.remove(i)
    return dict(frames=frames, pairs=pairs, missed=missed, extra=sorted(remaining))


def summary(rows):
    errors = [p['ticks'] for row in rows for p in row['pairs']]
    tp = len(errors)
    fp = sum(len(row['extra']) for row in rows)
    fn = sum(len(row['missed']) for row in rows)
    result = dict(clips=len(rows), references=tp+fn, tp=tp, fp=fp, fn=fn)
    if not tp+fn:
        seconds = 10*len(rows)
        return dict(result, seconds=seconds, fp_min=60*fp/seconds)
    result.update(precision=tp/(tp+fp) if tp+fp else None,
                  recall=tp/(tp+fn), f1=2*tp/(2*tp+fp+fn),
                  bias_ms=None, median_ms=None, p95_ms=None)
    if errors:
        absolute = list(map(abs, errors))
        result.update(bias_ms=statistics.median(errors)*1000/CLOCK,
                      median_ms=statistics.median(absolute)*1000/CLOCK,
                      p95_ms=float(np.quantile(absolute, .95))*1000/CLOCK)
    return result


def gates(pos, families, neg):
    if not pos['tp']:
        return dict(status='invalid')
    checks = {'f1': 20*pos['tp'] >= 9*(2*pos['tp']+pos['fp']+pos['fn']),
              'timing': pos['median_ms'] <= 12,
              'controls': 60*neg['fp'] <= neg['seconds']}
    for f in FAMILIES:
        checks[f] = 5*families[f]['tp'] >= 4*families[f]['references']
    return dict(status='pass' if all(checks.values()) else 'fail', checks=checks)


def report(rows):
    validate(rows)
    def group(index, name):
        return summary([row for row in rows if row['key'][index] == name])

    pos = summary([row for row in rows if row['key'][3] != 'negative'])
    neg = group(3, 'negative')
    families = {f: group(2, f) for f in FAMILIES}
    cells = [dict(condition=key, **summary([row for row in rows
                                           if tuple(row['key'][1:]) == key]))
             for key in sorted({tuple(row['key'][1:]) for row in rows})]
    return dict(split='development', positive=pos, negative=neg, families=families,
                controls={c: group(2, c) for c in CONTROLS}, cells=cells,
                decision=gates(pos, families, neg))


def run(directory):
    directory.mkdir()
    with tempfile.TemporaryFile() as spool:
        rows = generate(spool)
        manifest = save(directory/'manifest.json', rows)
        for row in rows:
            pcm = spool.read(row['samples']*4)
            if digest(pcm) != row['sha256']:
                raise ValueError('PCM changed after manifest creation')
            result = omnia.analyze(np.frombuffer(pcm, dtype='<f4'), row['key'][1])
            row.update(match(row['key'][1], row['starts'], result.attack_frames.tolist()))
    scores = report(rows)
    scores.update(manifest=manifest, predictions=save(directory/'predictions.json', rows),
                  ticks_per_second=CLOCK, python=platform.python_version(),
                  numpy=np.__version__, platform=platform.platform(),
                  runner=digest(Path(__file__).read_bytes()))
    save(directory/'report.json', scores)
    print(json.dumps({k: v for k, v in scores.items() if k != 'cells'}, indent=2))
    return scores['decision']['status'] == 'pass'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='new output directory')
    raise SystemExit(0 if run(parser.parse_args().directory) else 1)
