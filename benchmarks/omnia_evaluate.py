"""Rehearse the fixed Omnia protocol on development inputs only."""
import argparse
from collections import Counter
from enum import Enum
import hashlib
import json
import math
from pathlib import Path
import platform
import re
import statistics
import tempfile
import traceback

import numpy as np

from sonivestigia import omnia
from . import windows

RATES = (22050, 44100, 48000)
FAMILIES = ('impulse', 'burst', 'decay')
BEDS = ('quiet', '20', '10')
CONTROLS = ('tone', 'ramp', 'noise', 'filter')
CLOCK = math.lcm(*RATES)


class Split(Enum):
    DEVELOPMENT = range(20)
    INDEPENDENT = range(100, 120)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    data = json.dumps(value, allow_nan=False, sort_keys=True, indent=2).encode() + b'\n'
    path.write_bytes(data)
    return digest(data)


def validate(rows, *, split=Split.DEVELOPMENT):
    conditions = [(f, b) for f in FAMILIES for b in BEDS]
    conditions.extend((c, 'negative') for c in CONTROLS)
    expected = Counter((seed, r, f, b) for seed in split.value
                       for r in RATES for f, b in conditions)
    if Counter(tuple(row['key']) for row in rows) != expected:
        raise ValueError('missing, unexpected or repeated condition')
    if len({row['sha256'] for row in rows}) != len(rows):
        raise ValueError('duplicate PCM')
    generator = digest(Path(windows.__file__).read_bytes())
    for row in rows:
        seed, r, family, bed = row['key']
        if (type(seed) is not int or type(r) is not int or
                type(row['group']) is not int or row['group'] != seed):
            raise ValueError('invalid source group or rate')
        if row['dtype'] != '<f4' or row['generator'] != generator:
            raise ValueError('unexpected dtype or generator')
        if not re.fullmatch('[0-9a-f]{64}', row['sha256']):
            raise ValueError('invalid PCM digest')
        starts = row['starts']
        if type(row['samples']) is not int or any(type(s) is not int for s in starts):
            raise ValueError('expected integer sample positions')
        if row['samples'] != 10*r or len(starts) != (0 if bed == 'negative' else 18):
            raise ValueError('invalid duration or reference count')
        if any(not (r <= 2*s <= 19*r) or s*22050 % (256*r) == 0 for s in starts):
            raise ValueError('invalid edge or hop alignment')
        if any(4*(b-a) < r for a, b in zip(starts, starts[1:])):
            raise ValueError('overlapping references')


def generate(spool, *, split=Split.DEVELOPMENT):
    rows = []
    generator = digest(Path(windows.__file__).read_bytes())
    for rate in RATES:
        for seed in split.value:
            for family, bed, raw, starts in windows.fixtures(rate, seed, sample_indices=True):
                pcm = raw.astype('<f4')
                if not np.isfinite(pcm).all():
                    raise ValueError('nonfinite input')
                rows.append(dict(key=[seed, rate, family, bed], group=seed,
                                 samples=len(pcm), dtype='<f4', sha256=digest(pcm),
                                 starts=starts.tolist(), generator=generator))
                spool.write(pcm)
    validate(rows, split=split)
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


def verify_records(rows, manifest_path, manifest_digest, *, split=Split.DEVELOPMENT):
    data = manifest_path.read_bytes()
    if digest(data) != manifest_digest:
        raise ValueError('manifest changed after generation')
    manifest = json.loads(data)
    validate(manifest, split=split)
    validate(rows, split=split)
    frame_count = math.ceil(10 * 22050 / 256)
    for row, source in zip(rows, manifest, strict=True):
        if any(row[name] != value for name, value in source.items()):
            raise ValueError('prediction metadata differs from manifest')
        frames = row['frames']
        if (not isinstance(frames, list) or
                any(type(k) is not int or not 0 <= k < frame_count for k in frames) or
                frames != sorted(frames)):
            raise ValueError('invalid frame sequence')
        # Reconstruct both index partitions, including tie breaks and signed errors.
        expected = match(source['key'][1], source['starts'], frames)
        for field, value in expected.items():
            if json.dumps(row[field], sort_keys=True) != json.dumps(value, sort_keys=True):
                raise ValueError(f"inconsistent {field} for {source['key']}")


def report(rows, manifest_path, manifest_digest, *, split=Split.DEVELOPMENT):
    verify_records(rows, manifest_path, manifest_digest, split=split)

    def group(index, name):
        return summary([row for row in rows if row['key'][index] == name])

    pos = summary([row for row in rows if row['key'][3] != 'negative'])
    neg = group(3, 'negative')
    families = {f: group(2, f) for f in FAMILIES}
    cells = [dict(condition=key, **summary([row for row in rows
                                           if tuple(row['key'][1:]) == key]))
             for key in sorted({tuple(row['key'][1:]) for row in rows})]
    return dict(split=split.name.lower(), positive=pos, negative=neg, families=families,
                controls={c: group(2, c) for c in CONTROLS}, cells=cells,
                decision=gates(pos, families, neg))


def run(directory, *, split=Split.DEVELOPMENT, before_scoring=None, archive_pcm=False):
    if split is Split.INDEPENDENT and (before_scoring is None or not archive_pcm):
        raise ValueError('independent run requires a reviewed execution path')
    directory.mkdir()
    completed = []
    try:
        spool_file = (directory/'inputs.pcm').open('xb+') if archive_pcm else tempfile.TemporaryFile()
        with spool_file as spool:
            rows = generate(spool, split=split)
            manifest_path = directory/'manifest.json'
            manifest = save(manifest_path, rows)
            if before_scoring is not None:
                spool.flush()
                before_scoring(rows, manifest)
            analyze_rows(rows, spool, completed)
        scores = report(completed, manifest_path, manifest, split=split)
        scores.update(manifest=manifest, predictions=save(directory/'predictions.json', completed),
                      ticks_per_second=CLOCK, python=platform.python_version(),
                      numpy=np.__version__, platform=platform.platform(),
                      runner=digest(Path(__file__).read_bytes()))
        save(directory/'report.json', scores)
    except (Exception, KeyboardInterrupt):
        (directory/'error.log').write_text(traceback.format_exc(), encoding='utf-8')
        save(directory/'partial.json', completed)
        raise
    print(json.dumps({k: v for k, v in scores.items() if k != 'cells'}, indent=2))
    return scores['decision']['status'] == 'pass'


def analyze_rows(rows, spool, completed):
    for row in rows:
        pcm = spool.read(row['samples']*4)
        if digest(pcm) != row['sha256']:
            raise ValueError('PCM changed after manifest creation')
        result = omnia.analyze(np.frombuffer(pcm, dtype='<f4'), row['key'][1])
        row.update(match(row['key'][1], row['starts'], result.attack_frames.tolist()))
        completed.append(row)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='new output directory')
    raise SystemExit(0 if run(parser.parse_args().directory) else 1)
