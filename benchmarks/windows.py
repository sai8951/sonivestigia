"""Development-only Omnia window comparison. Run with PYTHONPATH=src."""
import hashlib
import json
import platform
import sys
import time
from collections import defaultdict

import numpy as np

from sonivestigia.core import HOP_LENGTH as H, SAMPLE_RATE as R, Resampler

LENGTHS = (256, 512, 1024, 2048)
THRESHOLDS = (3, 5, 8)
RATES = (R, 44100, 48000)


def spectrum(x, n):
    frames = np.lib.stride_tricks.sliding_window_view(
        np.pad(x, n // 2), n)[::H][: (len(x) + H - 1) // H]
    w = np.hanning(n + 1)[:-1]
    power = abs(np.fft.rfft(frames * w)) ** 2 / (n * np.sum(w**2))
    power[:, 1:-1] *= 2
    e = power.sum(axis=1)
    power /= np.maximum(e[:, None], 1e-12)
    return e, power


def novelty(cue, floor):
    history = np.lib.stride_tricks.sliding_window_view(
        np.pad(cue, (43, 0)), 44)[:, :-1].copy()
    # Recompute startup statistics without the left padding.
    centers = np.median(history, axis=1)
    mad = np.median(abs(history - centers[:, None]), axis=1)
    for i in range(1, min(43, len(cue))):
        centers[i] = np.median(cue[:i])
        mad[i] = np.median(abs(cue[:i] - centers[i]))
    return np.maximum(cue - centers, 0) / np.maximum(mad, floor)


def scores(x, n):
    e, p = spectrum(x, n)
    active = e > 1e-12
    rise = np.maximum(np.diff(10 * np.log10(e.clip(1e-12)), prepend=0), 0)
    rise[0] = 0
    change = np.r_[0, abs(np.diff(p, axis=0)).sum(axis=1) / 2]
    change[1:] *= active[:-1] & active[1:]
    a = novelty(rise, 1) * active
    b = novelty(change, .02) * active
    return {'rise': a, 'change': b, 'both': np.maximum(a, b)}


def peaks(score, threshold):
    candidates = np.flatnonzero((score > threshold) &
                                (score > np.r_[0, score[:-1]]) &
                                (score >= np.r_[score[1:], 0]))
    last = -5
    for i in candidates:
        if i - last >= 5:
            yield int(i)
            last = i


def fixtures(rate, seed, *, sample_indices=False):
    rng = np.random.default_rng(seed)
    t = np.arange(10 * rate) / rate
    starts = np.rint((.65 + .5 * np.arange(18) + rng.uniform(-.1, .1, 18)) * rate).astype(int)
    starts += (starts * R % (rate * H) == 0)
    noise = rng.normal(size=t.size)
    u = t[:rate // 5]
    m = round(.05 * rate)
    for kind in ('impulse', 'burst', 'decay'):
        signal = np.zeros_like(t)
        bed = noise.copy()
        for start in starts:
            if kind == 'impulse':
                y = (u == 0).astype(float)
            elif kind == 'burst':
                y = rng.normal(size=u.size) * np.minimum(u / .005, 1) * np.clip((.1-u)/.01, 0, 1)
            else:
                y = np.cos(2 * np.pi * 440 * u) * np.exp(-u / .025)
            signal[start:start+len(y)] = y / np.sqrt(np.mean(y[:m]**2))
            bed[start:start+m] /= np.sqrt(np.mean(noise[start:start+m]**2))
        for snr in ('quiet', '20', '10'):
            x = signal if snr == 'quiet' else signal + bed * 10**(-int(snr)/20)
            yield kind, snr, x * (.8 / abs(x).max()), starts.copy() if sample_indices else starts / rate
    tone = np.sin(2 * np.pi * (220 + seed) * t + seed)
    # Slowly sweep a two-tap FIR smoothing coefficient.
    alpha = .25 * (1 - np.cos(2 * np.pi * .2 * t))
    for name, x in [('tone', tone), ('ramp', tone * (.01 + .099*t)),
                    ('noise', noise), ('filter', noise*(1-alpha) + np.roll(noise, 1)*alpha)]:
        yield name, 'negative', .1*x, np.array([])


def evaluate():
    # Group by condition, retain paired errors and count unmatched peaks.
    groups = defaultdict(list)
    digest = hashlib.sha256()
    offsets = defaultdict(list)
    for rate in RATES:
        for seed in range(20):
            for kind, bed, raw, truth in fixtures(rate, seed):
                x = Resampler(rate).push(raw.astype(np.float32), final=True)
                digest.update(x.astype('<f4', copy=False).tobytes())
                for n in LENGTHS:
                    for cue, score in scores(x, n).items():
                        for threshold in THRESHOLDS:
                            pred = np.array(list(peaks(score, threshold))) * H / R
                            # Disjoint 25 ms matching neighborhoods for isolated attacks.
                            err = np.full(len(truth), np.nan)
                            if len(pred) and len(truth):
                                d = (pred[:, None] - truth) * 1000
                                err = d[abs(d).argmin(axis=0), np.arange(len(truth))]
                                err[abs(err) > 25] = np.nan
                            if cue == 'rise' and threshold == 5:
                                for phase, error in zip((truth * R % H) // 32, err):
                                    offsets[n, kind, int(phase)].append(error)
                            groups[n, cue, threshold, rate, kind, bed].append((len(pred), err))
    print('PCM SHA256', digest.hexdigest())
    for key, values in sorted(offsets.items()):
        e = np.asarray(values)
        matched = e[np.isfinite(e)]
        print('offset', *key, len(e), len(e)-len(matched),
              np.median(abs(matched)) if len(matched) else None)
    return groups


def metrics(rows):
    pred = sum(count for count, _ in rows)
    all_err = np.concatenate([err for _, err in rows])
    e = all_err[np.isfinite(all_err)]
    tp = len(e)
    if not len(all_err):
        return [round(pred * 6 / len(rows), 4)]
    stats = [tp / max(pred, 1), tp / len(all_err), 2*tp / (pred + len(all_err))]
    stats += ([np.median(e), *np.percentile(abs(e), [50, 95])] if tp else [None]*3)
    return [round(float(v), 4) if v is not None else None for v in stats]


def report(groups):
    for n in LENGTHS:
        for cue in ('rise', 'change', 'both'):
            for threshold in THRESHOLDS:
                pos, neg = [], []
                for key, rows in groups.items():
                    if key[:3] == (n, cue, threshold):
                        (neg if key[-1] == 'negative' else pos).extend(rows)
                print(n, cue, threshold, metrics(pos), metrics(neg))
    for n in LENGTHS:
        paired, families = [], defaultdict(list)
        for key, rows in groups.items():
            if key[:3] != (n, 'rise', 5) or key[-1] == 'negative':
                continue
            families[key[-2]].extend(rows)
            ref = groups[(1024,) + key[1:]]
            for (_, a), (_, b) in zip(rows, ref):
                paired.extend(zip(a, b))
        errors = np.array(paired)
        common = errors[np.isfinite(errors).all(axis=1)]
        print('paired', n, len(common), np.median(abs(common), axis=0))
        for family, rows in families.items():
            print('family', n, family, metrics(rows))
    for key, rows in groups.items():
        if key[1:3] == ('rise', 5):
            print('condition', *key, metrics(rows))


def low_band(n):
    freq = np.fft.rfftfreq(n, 1/R)
    t = np.arange(2*R) / R
    interior = slice(5, -5)
    shares, errors = [], []
    for hz in range(25, 201, 5):
        frames = []
        for phase in np.arange(4) * np.pi/2:
            x = np.sin(2*np.pi*hz*t + phase)
            frames.append(spectrum(x, n)[1][interior])
        p = np.vstack(frames)
        err = (p*freq).sum(axis=1) - hz
        share = p[:, freq < 125].sum(axis=1)
        shares.append(np.median(share))
        errors.extend(abs(err))
        print('tone', n, hz, np.percentile(err, [5, 50, 95]),
              np.percentile(share, [5, 50, 95]))
    crossings = []
    for target in (.9, .1):
        for i, (a, b) in enumerate(zip(shares, shares[1:])):
            if a >= target >= b:
                crossings.append(25 + 5*(i + (a-target)/(a-b)))
                break
    width = crossings[1]-crossings[0] if len(crossings) == 2 else None
    print('low', n, np.median(errors), width, shares[3], shares[15])
    t = np.arange(4*R)/R
    for start, slope in [(40, 15), (100, -15)]:
        _, p = spectrum(np.sin(2*np.pi*(start*t + slope*t*t/2)), n)
        err = (p*freq).sum(axis=1) - (start + slope*t[::H])
        share = p[interior, :][:, freq < 125].sum(axis=1)
        print('sweep', n, start, np.median(abs(err[interior])),
              np.median(share[-40:]) - np.median(share[:40]))


def timing(n):
    # Local frame lattice with impulse at each possible sample offset.
    offsets = np.arange(H)
    centers = np.arange(-5, 7)*H
    idx = offsets - centers[:, None] + n//2
    w = np.hanning(n+1)[:-1]
    response = np.where((idx >= 0) & (idx < n), w[idx % n]**2, 0)
    energy = response / np.sum(w**2)
    raw = np.diff(10*np.log10(energy.clip(1e-12)), axis=0)
    hit = energy.max(axis=0) > 1e-12
    bias = centers[1:][raw.argmax(axis=0)] - offsets
    print('impulse', n, int(sum(~hit)), np.percentile(bias[hit]*1000/R, [0, 50, 100]))
    for ms in (0, 5, 20, 50):
        widths = []
        t = np.arange(R//2)/R
        for offset in range(0, H, 8):
            u = t - (20*H + offset)/R
            ramp = np.clip(u*1000/ms, 0, 1) if ms else (u >= 0)
            e, _ = spectrum((.1 + .8*ramp)*np.sin(2*np.pi*1000*t), n)
            # Interpolate first crossings in power, ignoring padded edges.
            crossings = []
            for q in (.1, .9):
                target = (.01 + .8*q)/2
                i = np.flatnonzero(e >= target)[0]
                crossings.append(i-1 + (target-e[i-1])/(e[i]-e[i-1]))
            widths.append((crossings[1]-crossings[0])*H*1000/R)
        print('ramp', n, ms, ms*(np.sqrt(.73)-.3)/.8, np.median(widths))
    for gap in (20, 40, 60, 80, 100, 150):
        # Place pairs far enough apart to reset the history.
        x = np.zeros(32*R)
        starts = np.arange(32)*R + R//2 + np.arange(32)*8
        x[starts] = x[starts + round(R*gap/1000)] = 1
        pred = np.array(list(peaks(scores(x, n)['rise'], 5)))*H
        count = sum(np.sum((pred >= s-.025*R) & (pred <= s+R*(gap/1000+.025))) == 2
                    for s in starts)
        print('pairs', n, gap, count)


def runtime():
    if sys.platform == 'emscripten':
        from js import peakBytes
    else:
        import resource

        def peakBytes():
            return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
                1 if sys.platform == 'darwin' else 1024)

    x = np.random.default_rng(0).normal(size=10*R).astype(np.float32)
    for n in (*LENGTHS, 'dual'):
        def run():
            if n == 'dual':
                scores(x, 2048)
            list(peaks(scores(x, 512 if n == 'dual' else n)['rise'], 5))

        run()
        times = []
        for _ in range(7):
            start = time.perf_counter()
            run()
            times.append(1000 * (time.perf_counter() - start))
        print(json.dumps(dict(n=n, python=platform.python_version(), numpy=np.__version__,
                              ms=float(np.median(times)), peak_mib=peakBytes()/2**20)))


if __name__ == '__main__':
    if 'probes' in sys.argv:
        np.set_printoptions(linewidth=200)
        for length in LENGTHS:
            low_band(length)
            timing(length)
    elif 'runtime' in sys.argv:
        runtime()
    else:
        report(evaluate())
