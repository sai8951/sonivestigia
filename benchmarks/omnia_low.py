"""Exploratory low-frequency controls. No recordings or held-out seeds."""
import json
import sys
from collections import defaultdict
from time import perf_counter

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

import windows as ref
from sonivestigia import omnia
from sonivestigia.core import HOP_LENGTH as H, SAMPLE_RATE as R, Resampler
from sonivestigia.omnia.analysis import _Attacks

MODES = ("512", "256", "1024", "2048", "mean3", "guard", "dual", "triple")
PHASES = np.arange(8) * np.pi / 8
AMPS = (1e-6, 2e-6, 1e-5, .001, .05, .5)
FREQ = (*range(1, 61), R/(4*H), R/(2*H), 80, 100, 1000)


def emit(**row):
    print(json.dumps(row), flush=True)


class Detector:
    """One-hop confirmation with the same scoring function in every arm."""
    def __init__(self, mode):
        self.mode = mode
        n = int(mode) if mode.isdigit() else 512
        w = np.hanning(n+1)[:-1]**2
        self.weights = w / w.sum()
        self.buf = np.zeros(n//2, np.float32)
        self.support = []
        for width in {'dual': (1024,), 'triple': (1024, 2048)}.get(mode, ()):
            win = np.hanning(width+1)[:-1]**2
            self.support.append((win / win.sum(), np.zeros(width//2, 'f'), None))
        self.queue = []
        self.confirmed = 0
        self.votes = [[] for _ in self.support]
        self.state = _Attacks({"score"})
        self.past = np.zeros(9)
        self.left = 0.
        self.pending = None
        self.frame = 0
        self.last = -5

    def push(self, x, final=False):
        if not self.support:
            return self.short(x, final)
        # Align by absolute frame index. A 2048 confirmation may trail
        # the short peak by two hops, so defer suppression until voting.
        flags = []
        for i, (weights, buf, prev) in enumerate(self.support):
            raw = np.concatenate((buf, x))
            if final:
                raw = np.pad(raw, (0, len(weights)//2-1))
            if len(raw) < len(weights):
                self.support[i] = weights, raw, prev
                flags.append([])
                continue
            frames = sliding_window_view(raw, len(weights))[::H].astype(float)
            power = (frames*frames*weights).sum(axis=1).clip(1e-12)
            previous = np.concatenate(([prev if prev is not None else power[0]], power[:-1]))
            flags.append(power > previous * 10**.1)
            self.support[i] = weights, raw[len(power)*H:].copy(), power[-1]
        self.queue.extend(self.short(x, final))
        for pending, values in zip(self.votes, flags):
            pending.extend(values)
        hits = []
        count = min(len(self.queue), *(len(v) for v in self.votes))
        for j in range(count):
            i = self.confirmed + j
            if self.queue[j] and i-self.last >= 5 and all(v[j] for v in self.votes):
                hits.append(i)
                self.last = i
        self.confirmed += count
        del self.queue[:count]
        for v in self.votes:
            del v[:count]
        if final:
            assert self.confirmed == self.frame and not self.queue and not any(self.votes)
        return hits

    @property
    def delivered(self):
        return self.confirmed if self.support else self.frame

    def short(self, x, final):
        n = len(self.weights)
        x = np.concatenate((self.buf, x))
        if final:
            x = np.pad(x, (0, n//2-1))
        if len(x) < n:
            self.buf = x
            if not final or self.pending is None:
                return []
            z = e = np.empty(0)
        else:
            frames = sliding_window_view(x, n)[::H].astype(float)
            self.buf = x[len(frames)*H:].copy()
            e = (frames * frames * self.weights).sum(axis=1)
            if self.mode == 'mean3':
                raw = np.concatenate((self.past[-2:], e))
                self.past = raw[-2:].copy()
                e = (raw[:-2] + raw[1:-1] + raw[2:]) / 3
            _, z = self.state._scores(e)
        if self.pending is not None:
            z = np.concatenate(([self.pending[0]], z))
            e = np.concatenate(([self.pending[1]], e))
        if final:
            z = np.append(z, 0.)
            e = np.append(e, 0.)
        else:
            self.pending = z[-1], e[-1]
        if self.mode == 'guard' and len(z) > 1:
            seq = np.concatenate((self.past, e[:-1]))
            previous = sliding_window_view(seq, 10)[:, :9].max(axis=1)
            allow = np.maximum(e[1:], e[:-1]) > previous * 10**.1
            self.past = seq[-9:].copy()
        hits = []
        for j, value in enumerate(z[:-1]):
            candidate = value > 5 and value > self.left and value >= z[j+1]
            if self.support:
                hits.append(candidate)
            elif (candidate and self.frame - self.last >= 5
                    and (self.mode != 'guard' or allow[j])):
                hits.append(self.frame)
                self.last = self.frame
            self.left = value
            self.frame += 1
        return hits


def detect(x, mode):
    return np.asarray(Detector(mode).push(x, final=True), dtype=int)


def stationary():
    grid = defaultdict(list)
    t = np.arange(3*R) / R
    for hz in FREQ:
        for amp in AMPS:
            counts = defaultdict(list)
            for phase in PHASES:
                x = (amp*np.sin(2*np.pi*hz*t+phase)).astype('f')
                for mode in MODES:
                    ts = detect(x, mode)*H/R
                    counts[mode].append(int(np.sum((ts >= .5) & (ts < 2.5))))
            emit(hz=hz, amp=amp, counts=counts)
            if hz in range(1, 61):
                for mode, values in counts.items():
                    grid[mode, amp].append(values)
    for (mode, amp), values in grid.items():
        # Independent two-second scoring intervals, normalized to one minute.
        rates = [float(30*np.mean(values[lo-1:hi]))
                 for lo, hi in ((1, 4), (5, 9), (10, 19), (20, 29), (30, 60), (1, 60))]
        emit(mode=mode, amp=amp, rates=rates)


def schedule(seed):
    rng = np.random.default_rng(seed)
    starts = np.round((np.arange(18)*.5 + .7 + rng.uniform(-.08, .08, 18))*R).astype(int)
    return starts, rng


def bed_signal(t, hz, seed):
    return .01*np.sin(2*np.pi*hz*t + seed*np.pi/8)


def mixed(seed):
    starts, rng = schedule(seed)
    t = np.arange(10*R)/R
    u = np.arange(round(.1*R))/R
    for hz in (10, 20, 25, 40):
        bed = bed_signal(t, hz, seed)
        for kind in ('click', 'burst', 'bass'):
            raw = np.zeros_like(t)
            for start in starts:
                if kind == 'click':
                    y = (u == 0).astype(float)
                elif kind == 'burst':
                    y = rng.normal(size=len(u))*np.minimum(u/.005, 1)*np.exp(-u/.03)
                else:
                    y = np.sin(2*np.pi*65*u)*np.exp(-u/.025)
                m = round(.05*R)
                gain = np.linalg.norm(bed[start:start+m])/np.linalg.norm(y[:m])
                raw[start:start+len(u)] = y*gain
            for snr in (0, 10):
                yield kind, hz, snr, bed + raw*10**(snr/20), starts/R


def matched(pred, truth):
    # Isolated targets have disjoint matching intervals.
    errors = np.full(len(truth), np.nan)
    if len(pred) and len(truth):
        delta = 1000*(pred[:, None]*H/R - truth)
        errors = delta[abs(delta).argmin(axis=0), np.arange(len(truth))]
        errors[abs(errors) > 25] = np.nan
    return len(pred), errors


def accuracy():
    rows = defaultdict(list)

    def record(group, x, truth):
        for mode in MODES:
            pred = detect(x, mode)
            if mode == '512':
                np.testing.assert_array_equal(pred, omnia.analyze(
                    x, outputs='attack_frames').attack_frames)
            rows[group, mode].append(matched(pred, truth))

    for rate in ref.RATES:
        for seed in range(20):
            for kind, bed, raw, truth in ref.fixtures(rate, seed):
                x = Resampler(rate).push(raw.astype('f'), final=True)
                record('old' if len(truth) else 'controls', x, truth)
    for seed in range(8):
        for kind, hz, snr, raw, truth in mixed(seed):
            record((kind, hz, snr), raw.astype('f'), truth)
    for mode in MODES:
        for group in ('old', 'controls', 'mixed', 0, 10, 'click', 'burst', 'bass'):
            subset = []
            for (key, arm), values in rows.items():
                if arm != mode:
                    continue
                if key == group or (isinstance(key, tuple) and group in ('mixed', key[0], key[2])):
                    subset.extend(values)
            emit(mode=mode, group=group, metrics=ref.metrics(subset))


def coincidence():
    """Measure incidental matches with all scheduled attacks removed."""
    for mode in MODES:
        total = found = 0
        for seed in range(8):
            starts, _ = schedule(seed)
            for hz in (10, 20, 25, 40):
                t = np.arange(10*R)/R
                bed = bed_signal(t, hz, seed)
                indices = detect(bed.astype('f'), mode)
                found += int(np.isfinite(matched(indices, starts/R)[1]).sum())
                total += len(starts)
        emit(mode=mode, matches=found, total=total)


def pairs():
    for gap in (60, 80, 100, 120, 150):
        for ratio in (1., .25):
            x = np.zeros(R*32, np.float32)
            starts = np.arange(32)*R + R//2 + np.arange(32)*8
            seconds = starts + round(gap*R/1000)
            x[starts] = .5
            x[seconds] = .5*ratio
            for mode in MODES:
                indices = detect(x, mode)
                first = np.isfinite(matched(indices, starts/R)[1])
                second = np.isfinite(matched(indices, seconds/R)[1])
                emit(mode=mode, gap=gap, ratio=ratio, both=int(sum(first & second)))


def check():
    pcm = next(mixed(7))[3].astype('f')
    for mode in MODES:
        for x in (pcm, pcm[:4096], pcm[:4256], pcm[:4097]):
            ref_hits = detect(x, mode)
            for step in (127, 256, 257, 4096):
                d = Detector(mode)
                hits = []
                for i in range(0, len(x), step):
                    hits.extend(d.push(x[i:i+step]))
                hits.extend(d.push(x[:0], final=True))
                assert d.frame == (len(x)+H-1)//H
                np.testing.assert_array_equal(hits, ref_hits)
        emit(mode=mode, verified=True)


def runtime():
    # Replay fixed blocks with no waiting. Isolate the detector cost.
    x = next(mixed(7))[3].astype('f')
    for block in (256, 2048):
        for mode in MODES:
            durations = []
            for run in range(6):
                d = Detector(mode)
                lag = []
                start = perf_counter()
                for j in range(0, len(x), block):
                    chunk = x[j:j+block]
                    before = d.delivered
                    tick = perf_counter()
                    d.push(chunk)
                    cost = (perf_counter()-tick)*1000
                    for i in range(before, d.delivered):
                        lag.append(1000*(j+len(chunk)-i*H)/R + cost)
                d.push(x[:0], final=True)
                if run:
                    durations.append(((perf_counter()-start)*1000, np.percentile(lag, 95)))
            ms, delay = np.median(durations, axis=0)
            emit(mode=mode, block=block, ms=float(ms), p95=float(delay))


if __name__ == '__main__':
    {'stationary': stationary, 'accuracy': accuracy, 'runtime': runtime,
     'check': check, 'pairs': pairs, 'coincidence': coincidence}[sys.argv[-1]]()
