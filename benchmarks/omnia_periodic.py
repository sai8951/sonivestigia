"""Synthetic development probes for conditional Omnia attack decisions."""
import json
import sys
from time import perf_counter

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from sonivestigia import omnia
from sonivestigia.core import HOP_LENGTH as H, SAMPLE_RATE as R
from sonivestigia.omnia.analysis import _Attacks, _SHORT

MODES = ('baseline', 'veto', 'repeat')
BEDS = ('sine', 'harmonics', 'multi', 'am', 'fm', 'beats', 'noisy', 'noise')
LAGS = np.arange(24, 113)
HALF = 144
STEP = 32
HISTORY = (2*HALF + LAGS[-1])*STEP
WINDOW = np.hanning(HISTORY//STEP)
FREQ = np.fft.rfftfreq(len(WINDOW), STEP/R)
LOW = (FREQ >= 5) & (FREQ <= 60)


def emit(**data):
    print(json.dumps(data), flush=True)


def period(past):
    """Best common lag across two consecutive past sections, in samples."""
    y = past.reshape(-1, STEP).mean(axis=1, dtype=float)
    power = abs(np.fft.rfft((y-y.mean())*WINDOW))**2
    if power.sum() <= 1e-12 or power[LOW].sum() < .65*power.sum():
        return 0
    y -= y.mean()
    sq = np.r_[0., np.cumsum(y*y)]
    quality = np.ones(len(LAGS))
    for end in (len(y)-HALF, len(y)):
        begin = end-HALF
        dot = np.correlate(y[begin-LAGS[-1]:end], y[begin:end], 'valid')
        denom = sq[end]-sq[begin] + sq[end-LAGS]-sq[begin-LAGS]
        quality = np.minimum(quality, 2*dot[LAGS[-1]-LAGS]/np.maximum(denom, 1e-12))
    best = quality.argmax()
    return int(STEP*LAGS[best]) if quality[best] >= .85 else 0


def reject(mode, x, start):
    # start is the left boundary of the current 512 window.
    if mode == 'baseline' or start < HISTORY:
        return False
    lag = period(x[start-HISTORY:start])
    if not lag or mode == 'veto':
        return bool(lag)
    # Current and next short windows are both available at confirmation.
    # Compare raw samples so a short added impulse survives block averaging.
    now = x[start:start+3*H].astype(float)
    old = x[start-lag:start-lag+3*H].astype(float)
    diff = now-old
    return (diff @ diff) <= .10 * (old @ old)


class Probe:
    """Attack-only replay with a bounded raw history and pending right neighbor."""
    def __init__(self, mode):
        self.mode = mode
        self.state = _Attacks({'score'})
        self.buf = np.zeros(H, 'f')
        self.offset = 0
        self.first = 0
        self.left = 0.
        self.last = -5
        self.pending = None

    def push(self, block, final=False):
        x = np.concatenate((self.buf, block))
        if final:
            x = np.pad(x, (0, 2*H-1))
        available = len(x)-self.offset
        count = (available-2*H)//H
        if count <= 0:
            self.buf = x
            return []
        windows = sliding_window_view(x[self.offset:], 2*H)[::H]
        frames = windows[int(self.pending is not None):count+int(not final)].astype(float)
        if len(frames):
            _, z = self.state._scores((frames*frames*_SHORT).sum(axis=1))
        else:
            z = np.empty(0)
        if self.pending is not None:
            z = np.concatenate(([self.pending], z))
        if final:
            z = np.append(z, 0.)
        else:
            self.pending = z[-1]
        assert len(z) == count+1
        hits = []
        for j, score in enumerate(z[:-1]):
            i = self.first+j
            candidate = score > 5 and score > self.left and score >= z[j+1]
            ready = i*H-H >= HISTORY
            if (candidate and i-self.last >= 5
                    and not (ready and reject(self.mode, x, self.offset+j*H))):
                hits.append(i)
                self.last = i
            self.left = score
        self.first += count
        used = self.offset+count*H
        self.offset = min(HISTORY, used)
        self.buf = x[used-self.offset:].copy()
        assert len(self.buf) < HISTORY+3*H
        return hits


def background(name, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(8*R)/R
    phase, other = rng.uniform(0, 2*np.pi, 2)
    hz = (10, 15, 20, 25)[seed % 4]
    a = 2*np.pi*hz*t+phase
    sine = np.sin(a)
    harmonics = sine + .35*np.sin(2*a+other) + .18*np.sin(3*a)
    if name == 'sine':
        x = sine
    elif name == 'harmonics':
        x = harmonics
    elif name == 'multi':
        x = sine + .65*np.sin(2*np.pi*32.7*t+other) + .4*np.sin(2*np.pi*51*t)
    elif name == 'am':
        x = harmonics*(1+.4*np.sin(2*np.pi*.4*t+other))
    elif name == 'fm':
        x = np.sin(a+3*np.sin(2*np.pi*.3*t+other))
    elif name == 'beats':
        x = sine + .85*np.sin(a+2*np.pi*1.5*t+other)
    elif name == 'noisy':
        x = harmonics + .18*rng.standard_normal(len(t))
    elif name == 'noise':
        x = rng.standard_normal(len(t))
    else:
        raise ValueError(name)
    return .003*x/np.sqrt(np.mean(x*x))


def schedule(seed):
    rng = np.random.default_rng(2000+seed)
    starts = np.rint((1.1 + np.arange(10)*.65 + rng.uniform(-.08,.08,10))*R).astype(int)
    return starts, rng


def add(x, seed, kind, snr, gap=None):
    starts, rng = schedule(seed)
    n = round(.05*R)
    t = np.arange(n)/R
    y = x.copy()
    for i in starts:
        if kind == 'click':
            w = (t == 0).astype(float)
        elif kind == 'burst':
            w = rng.standard_normal(n)*np.minimum(t/.005,1)*np.exp(-t/.015)
        else:
            w = np.sin(2*np.pi*65*t)*np.exp(-t/.015)
        w *= .003*np.sqrt(n)*10**(snr/20)/np.linalg.norm(w)
        y[i:i+n] += w
        if gap:
            y[i+round(gap*R/1000)] += w[0]*.25
    return y, starts


def errors(hits, starts):
    # All scoring neighborhoods are disjoint.
    delta = (hits[:, None]*H-starts)*1000/R
    err = np.full(len(starts), np.nan)
    if len(hits):
        err = delta[abs(delta).argmin(axis=0), np.arange(len(starts))]
        err[abs(err)>25] = np.nan
    return err


def run(x):
    pcm = x.astype('f')
    baseline = omnia.analyze(pcm, outputs='attack_frames').attack_frames
    for mode in MODES:
        hits = np.asarray(Probe(mode).push(pcm, True), dtype=int)
        if mode == 'baseline':
            np.testing.assert_array_equal(hits, baseline)
        yield mode, hits


def evaluate():
    for bed in BEDS:
        for seed in range(8):
            x = background(bed, seed)
            starts, _ = schedule(seed)
            for mode, hits in run(x):
                t = hits*H/R
                emit(case='stationary', bed=bed, seed=seed, mode=mode,
                     count=int(sum((t>=1)&(t<7))),
                     incidental=int(np.isfinite(errors(hits, starts)).sum()))
            for kind in ('click', 'burst', 'bass'):
                for snr in (-6, 0, 10):
                    y, truth = add(x, seed, kind, snr)
                    for mode, hits in run(y):
                        err = errors(hits, truth)
                        if mode == 'baseline':
                            base = np.isfinite(err)
                        emit(case='attacks', bed=bed, seed=seed, mode=mode, kind=kind,
                             snr=snr, lost=int(sum(base & ~np.isfinite(err))),
                             gained=int(sum(~base & np.isfinite(err))),
                             errors=err[np.isfinite(err)].tolist(), count=len(hits))
            strong = dict(run(add(x, seed, 'click', 12)[0]))
            for gap in (60, 80, 100, 150):
                y, truth = add(x, seed, 'click', 12, gap)
                for mode, hits in run(y):
                    first = np.isfinite(errors(hits, truth))
                    targets = truth+round(gap*R/1000)
                    second = np.isfinite(errors(hits, targets))
                    chance = np.isfinite(errors(strong[mode], targets))
                    if mode == 'baseline':
                        base = second
                        clean = second & ~chance
                    emit(case='pairs', bed=bed, seed=seed, mode=mode, gap=gap,
                         lost=int(sum(base & ~second)), gained=int(sum(~base & second)),
                         second=int(second.sum()), both=int((first & second).sum()),
                         chance=int(chance.sum()), new=int((second & ~chance).sum()),
                         lost_clear=int(sum(clean & ~second)))


def changes():
    # A continuous noise floor is unchanged while the periodic component switches.
    for bed in BEDS[:-1]:
        for seed in range(8):
            tone = background('harmonics' if bed == 'noisy' else bed, seed)
            floor = background('noise', seed)*.18 if bed == 'noisy' else 0.
            times = np.rint((np.arange(1, 8) + (seed-4)*.002)*R).astype(int)
            labels = ('start', 'up6', 'down6', 'up12', 'down12', 'stop', 'restart')
            values = (0, 1, 2, 1, 4, 1, 0, 1)
            envelope = np.repeat(values, np.diff(np.r_[0, times, len(tone)]))
            pcm = (tone*envelope+floor).astype('f')
            level = omnia.analyze(pcm, outputs='level')
            t = level.time_s
            shifts = []
            for i in times:
                dt = t-i/R
                pre = np.mean(level.level[(-.35 < dt) & (dt < -.05)]**2)
                post = np.mean(level.level[(.05 < dt) & (dt < .35)]**2)
                shifts.append(10*np.log10(max(post, 1e-12)/max(pre, 1e-12)))
            for mode, hits in run(pcm):
                for label, err, shift in zip(labels, errors(hits, times), shifts):
                    emit(case='switch', bed=bed, seed=seed, mode=mode, label=label,
                         err=float(err) if np.isfinite(err) else None, shift=float(shift))


def overlap():
    """A second periodic component switches on and off over a running bed."""
    for bed in ('harmonics', 'multi', 'beats', 'noisy'):
        for seed in range(8):
            x = background(bed, seed)
            starts = np.rint((np.arange(1, 8, 2) + (seed-4)*.003)*R).astype(int)
            stops = starts+round(.8*R)
            t = np.arange(len(x))/R
            a = 2*np.pi*37*t+seed
            motor = np.sin(a)+.3*np.sin(2*a)
            motor *= .003/np.sqrt(np.mean(motor*motor))
            control = dict(run(x))
            for db in (-6, 0, 10):
                y = x.copy()
                for i, j in zip(starts, stops):
                    y[i:j] += motor[i:j]*10**(db/20)
                level = omnia.analyze(y, outputs='level')
                detected = dict(run(y))
                for label, times in [('on', starts), ('off', stops)]:
                    shifts = []
                    for i in times:
                        dt = level.time_s-i/R
                        before = level.level[(-.35 < dt) & (dt < -.05)]
                        after = level.level[(.05 < dt) & (dt < .35)]
                        shifts.append(10*np.log10(np.mean(after**2)/np.mean(before**2)))
                    for mode, hits in detected.items():
                        actual = np.isfinite(errors(hits, times))
                        chance = np.isfinite(errors(control[mode], times))
                        if mode == 'baseline':
                            base = actual
                        emit(case='overlap', bed=bed, seed=seed, db=db, label=label, mode=mode,
                             hits=int(sum(actual)), chance=int(sum(chance)),
                             new=int(sum(actual & ~chance)), lost=int(sum(base & ~actual)),
                             shifts=shifts)


def check():
    for bed in BEDS:
        x = add(background(bed, 3), 3, 'click', 12, 80)[0].astype('f')
        for mode, expected in run(x):
            for step in (127, 256, 257, 4096):
                d = Probe(mode)
                hits = []
                for j in range(0, len(x), step):
                    hits.extend(d.push(x[j:j+step]))
                hits.extend(d.push(x[:0], True))
                assert d.first == (len(x)+H-1)//H
                np.testing.assert_array_equal(hits, expected)
            emit(bed=bed, mode=mode, hits=expected.tolist())


def runtime():
    for bed in ('sine', 'noisy', 'multi', 'noise'):
        x = add(background(bed, 3), 3, 'click', 12, 80)[0].astype('f')
        for step in (256, 2048):
            for mode in MODES:
                samples = []
                for trial in range(6):
                    d = Probe(mode)
                    delays = []
                    work = []
                    start = perf_counter()
                    for j in range(0, len(x), step):
                        before = d.first
                        block = x[j:j+step]
                        tick = perf_counter()
                        d.push(block)
                        ms = (perf_counter()-tick)*1000
                        work.append(ms)
                        for i in range(before, d.first):
                            delays.append(1000*(j+len(block)-i*H)/R + ms)
                    d.push(x[:0], True)
                    elapsed = 1000*(perf_counter()-start)
                    if trial:
                        samples.append([elapsed, np.percentile(delays, 95),
                                        np.percentile(work, 99)])
                wall, lag, p99 = np.median(samples, axis=0)
                emit(mode=mode, bed=bed, block=step, wall=float(wall),
                     lag=float(lag), p99=float(p99))


def summary():
    """Read concatenated evaluate, changes and overlap JSON lines on stdin."""
    rows = [json.loads(line) for line in sys.stdin]

    def report(case, **filters):
        for mode in MODES:
            sample = [r for r in rows if r['mode'] == mode and r['case'] == case
                      and all(r[k] == v for k, v in filters.items())]
            if not sample:
                continue
            result = {key: sum(r[key] for r in sample) for key in
                      ('hits', 'lost', 'gained', 'new', 'second', 'both', 'chance',
                       'incidental', 'lost_clear') if key in sample[0]}
            if case == 'stationary':
                result['per_min'] = 10*sum(r['count'] for r in sample)/len(sample)
            if case in ('switch', 'overlap'):
                shifts = [v for r in sample for v in r.get('shifts', [r.get('shift')])]
                result['median_db'] = float(np.median(shifts))
            if case in ('attacks', 'switch'):
                errors_ms = [e for r in sample for e in r.get('errors', [r.get('err')])
                             if e is not None]
                result['matches'] = len(errors_ms)
                if errors_ms:
                    result['abs_ms'] = np.percentile(np.abs(errors_ms), [50, 95]).tolist()
                if case == 'attacks':
                    result['recall'] = len(errors_ms)/(10*len(sample))
                    result['precision'] = len(errors_ms)/max(1, sum(r['count'] for r in sample))
            emit(case=case, mode=mode, **filters, **result)

    for bed in BEDS:
        report('stationary', bed=bed)
        report('attacks', bed=bed)
    report('stationary')
    report('attacks')
    for snr in (-6, 0, 10):
        report('attacks', snr=snr)
        for label in ('on', 'off'):
            report('overlap', db=snr, label=label)
    for gap in (60, 80, 100, 150):
        report('pairs', gap=gap)
    for label in ('start', 'up6', 'down6', 'up12', 'down12', 'stop', 'restart'):
        report('switch', label=label)


if __name__ == '__main__':
    {'evaluate': evaluate, 'changes': changes, 'check': check,
     'runtime': runtime, 'overlap': overlap, 'summary': summary}[sys.argv[-1]]()
