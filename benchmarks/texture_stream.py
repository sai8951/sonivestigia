"""Development benchmark only. See docs/texture-stream.md for commands."""
import base64
import json
import platform
import sys
from time import perf_counter

import numpy as np
import windows as ref
from sonivestigia import texture
from sonivestigia.core import HOP_LENGTH as H, SAMPLE_RATE as R, Resampler

W = np.hanning(1025)[:-1]
SHORT = np.hanning(513)[:-1] ** 2
SHORT /= SHORT.sum()
SCALE = 1 / (1024 * (W @ W))
F = np.fft.rfftfreq(1024, 1 / R)
BANDS = F.searchsorted([0, 125, 250, 500, 1000, 2000, 4000, 8000])
FLOOR = 1e-12


def features(e, p, prev):
    active = e > FLOOR
    bands = np.add.reduceat(p, BANDS, axis=1)
    change = np.abs(np.diff(p, axis=0, prepend=prev[None])).sum(axis=1) / 2
    change[~active] = 0
    change[1:][~active[:-1]] = 0
    flat = np.exp(np.log(p + 1e-15).mean(axis=1)) / (p.mean(axis=1) + 1e-15)
    shape = np.column_stack((bands, (p * F).sum(axis=1), flat))
    shape[~active] = np.nan
    return np.column_stack((np.sqrt(e), bands * np.maximum(e, FLOOR)[:, None],
                            shape, change))


class Stream:
    """Each callback finalizes contiguous (first, rows, attack indices)."""
    def __init__(self, rate, dual, callback):
        self.resampler = Resampler(rate)
        self.dual = dual
        self.callback = callback
        self.buf = np.zeros(512, np.float32)
        self.prev = np.zeros(len(F))
        self.active = False
        self.history = np.empty(0)
        self.db = None
        self.left = self.pending = 0.
        self.row = None
        self.first = 0
        self.last = -5
        self.total = self.max_tail = 0
        self.closed = False

    def score(self, energy):
        db = 10 * np.log10(np.maximum(energy, FLOOR))
        rise = np.maximum(np.diff(db, prepend=db[0] if self.db is None else self.db), 0)
        self.db = db[-1]
        x = np.concatenate((self.history, rise))
        if len(self.history) < 43:
            z = ref.novelty(x, 1)[len(self.history):]
        else:
            past = np.lib.stride_tricks.sliding_window_view(x, 44)[:, :-1]
            m = np.median(past, axis=1)
            mad = np.median(abs(past - m[:, None]), axis=1)
            z = np.maximum(rise - m, 0) / np.maximum(mad, 1)
        self.history = x[-43:].copy()
        return rise, z * (energy > FLOOR)

    def push(self, samples):
        for start in range(0, len(samples), 4096):
            self.consume(samples[start:start+4096], False)

    def finish(self):
        self.consume(np.empty(0, np.float32), True)

    def consume(self, block, final):
        assert not self.closed
        self.closed = final
        pcm = self.resampler.push(block, final=final)
        self.total += len(pcm)
        x = np.concatenate((self.buf, pcm))
        if final:
            x = np.pad(x, (0, 511))
        count = max(0, (len(x) - 1024) // H + 1)
        self.buf = x[count*H:].copy()
        self.max_tail = max(self.max_tail, len(self.buf))
        assert len(self.buf) < 1024
        if not count:
            if final and self.row is not None:
                self.emit(self.row, np.array([self.pending, 0.]))
            return
        frames = np.lib.stride_tricks.sliding_window_view(x, 1024)[::H]
        power = abs(np.fft.rfft(frames * W))**2 * SCALE
        power[:, 1:-1] *= 2
        e = power.sum(axis=1)
        power /= np.maximum(e, FLOOR)[:, None]
        rows = features(e, power, self.prev)
        if not self.active:
            rows[0, -1] = 0
        self.prev = power[-1].copy()
        self.active = e[-1] > FLOOR

        if self.dual:
            # At center c, [c-256,c+256) and the next short window
            # both fit in [c-512,c+512). Reuse the previous lookahead.
            short = np.lib.stride_tricks.sliding_window_view(x[H:], 512)[::H]
            start = int(self.first > 0)
            stop = count + int(not final)
            a = short[start:stop].astype(float)
            if len(a):
                rise, z = self.score((a*a*SHORT).sum(axis=1))
            else:
                rise = z = np.empty(0)
            if start:
                rise = np.concatenate(([self.next_rise], rise))
                z = np.concatenate(([self.pending], z))
            if final:
                z = np.append(z, 0.)
            else:
                self.next_rise, self.pending = rise[-1], z[-1]
            self.emit(np.column_stack((rows, rise[:count], z[:count])), z)
        else:
            rise, z = self.score(e)
            rows = np.column_stack((rows, rise, z))
            if self.row is not None:
                rows = np.vstack((self.row, rows))
                z = np.concatenate(([self.pending], z))
            if final:
                z = np.append(z, 0.)
            else:
                self.row, self.pending = rows[-1:].copy(), z[-1]
                rows = rows[:-1]
            if len(rows):
                self.emit(rows, z)

    def emit(self, rows, z):
        assert len(z) == len(rows) + 1
        hits = []
        for j, value in enumerate(z[:-1]):
            i = self.first + j
            if value > 5 and value > self.left and value >= z[j+1] and i-self.last >= 5:
                hits.append(i)
                self.last = i
            self.left = value
        self.callback(self.first, rows, hits)
        self.first += len(rows)


def memory():
    if sys.platform == 'emscripten':
        from js import peakBytes, heapBytes
        return peakBytes()/2**20, heapBytes()/2**20
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (
        2**20 if sys.platform == 'darwin' else 1024), None


def columns(f):
    return np.column_stack((f.level, f.band_power, f.band_share, f.centroid_hz,
                            f.flatness, f.change, f.rise_db, f.score))


def speed(mode, block, minutes, rate):
    def make(callback):
        if mode == 'public':
            return texture.Stream(rate, on_frames=lambda f: callback(
                f.first, f.level, f.attack_frames))
        if mode not in ('single', 'dual'):
            raise ValueError(mode)
        return Stream(rate, mode == 'dual', callback)

    # A fixed input loop, no growing output list or timing trace.
    x = np.random.default_rng(7).normal(0, .005, block*128).astype(np.float32)
    x[::11025] = .8
    lag = np.zeros(50000, np.int64)
    work = np.zeros_like(lag)
    hits = 0

    def discard(first, rows, events):
        nonlocal hits
        hits += len(events)
        us = round((perf_counter()-tick)*1e6)
        work[min(us, len(work)-1)] += 1
        for i in range(first, first+len(rows)):
            delay = round((sent/rate - i*H/R)*1e6) + us
            lag[min(delay//10, len(lag)-1)] += 1

    def p95(hist):
        return int(hist.cumsum().searchsorted(.95*hist.sum()))

    s = make(lambda *_: None)
    for _ in range(3):
        s.push(x)
    s.finish()
    s = make(discard)
    sent = 0
    begin = perf_counter()
    tail = 0
    for minute in range(1, minutes+1):
        while sent < minute*60*rate:
            pos = sent % len(x)
            size = min(block, minutes*60*rate-sent)
            sent += size
            tick = perf_counter()
            s.push(x[pos:pos+size])
            if mode == 'public':
                tail = max(tail, len(s._buf))
                assert tail < 1024 and len(s._attacks.history) <= 43
        if minute == minutes:
            tick = perf_counter()
            s.finish()
        first = s._first if mode == 'public' else s.first
        if minute == minutes:
            assert first == (minutes*60*R+H-1)//H and lag.sum() == first
        if minute in (1, 10, 60):
            elapsed = perf_counter()-begin
            print(json.dumps(dict(mode=mode, rate=rate, block=block, minutes=minute,
                                  elapsed=elapsed, realtime=sent/rate/elapsed,
                                  memory=memory(), p95_ms=p95(lag)/100,
                                  work_us=p95(work), frames=first, hits=hits,
                                  tail=tail if mode == 'public' else s.max_tail,
                                  history=len(s._attacks.history if mode == 'public' else s.history),
                                  python=platform.python_version(), numpy=np.__version__)),
                  flush=True)


def batch(x, rate, dual):
    pcm = Resampler(rate).push(x, final=True)
    e, p = ref.spectrum(pcm, 1024)
    # Independent reductions for the reference descriptors.
    raw = p * np.maximum(e, FLOOR)[:, None]
    bands = np.stack([raw[:, a:b].sum(axis=1)
                      for a, b in zip(BANDS, [*BANDS[1:], len(F)])], axis=1)
    active = e > FLOOR
    shape = np.full((len(e), 10), np.nan)
    shape[active, :8] = bands[active] / e[active, None]
    shape[active, 8] = (p[active]*F).sum(axis=1)
    v = p[active] + 1e-15
    shape[active, 9] = np.exp(np.log(v).mean(axis=1)) / v.mean(axis=1)
    change = np.r_[0, abs(np.diff(p, axis=0)).sum(axis=1)/2]
    change[1:] *= active[:-1] & active[1:]
    n = 512 if dual else 1024
    energy = ref.spectrum(pcm, n)[0]
    db = 10*np.log10(np.maximum(energy, FLOOR))
    rise = np.maximum(np.diff(db, prepend=db[0]), 0)
    z = ref.scores(pcm, n)['rise']
    return np.column_stack((np.sqrt(e), bands, shape, change, rise, z)), list(ref.peaks(z, 5))


def fixtures():
    for size in (1, 255, 256, 257, 511, 512, 513, 768, 1024, 1025):
        x = np.zeros(size, np.float32)
        x[-1] = .5
        yield R, x
    for rate in ref.RATES:
        # Seed 7 only. Quantized PCM keeps input identical across runtimes.
        x = np.zeros(2*rate+37, np.float32)
        rng = np.random.default_rng(7)
        x[rate:2*rate] = rng.integers(-128, 129, rate) / 32768.
        for i in (255, 4096, rate//2, rate+2048, len(x)-2):
            x[i] = .75
        yield rate, x


def verify(public=False):
    chunks = (0, 1, 255, 256, 257, 4096, -1, -2)
    for case, (rate, x) in enumerate(fixtures()):
        for dual in (False, True):
            expected, hits = batch(x, rate, dual)
            error = 0.
            for block in chunks:
                outputs, attacks = [], []
                cursor = 0

                def collect(first, rows, events):
                    nonlocal cursor
                    assert first == cursor
                    cursor += len(rows)
                    assert all(first <= i < cursor for i in events)
                    outputs.append(rows)
                    attacks.extend(events)

                if public and dual:
                    stream = texture.Stream(rate, on_frames=lambda f: collect(
                        f.first, columns(f), f.attack_frames))
                else:
                    stream = Stream(rate, dual, collect)
                rng = np.random.default_rng(13)
                pos = 0
                if block == -2:
                    # Force splits immediately around nonzero impulse samples.
                    edges = np.flatnonzero(x == .75)
                    for end in np.unique(np.r_[edges, edges+1, len(x)]):
                        stream.push(x[pos:end])
                        pos = end
                while pos < len(x):
                    step = rng.integers(1, 2500) if block == -1 else block or len(x)
                    stream.push(x[pos:pos+step])
                    pos += step
                    if rate == R:
                        right = 512 if dual else 768
                        assert cursor == max(0, (min(pos, len(x))-right)//H+1)
                stream.finish()
                data = np.vstack(outputs)
                assert cursor == len(expected)
                if public and dual and not block:
                    result = texture.analyze(x, rate)
                    np.testing.assert_array_equal(columns(result), data)
                    np.testing.assert_array_equal(result.attack_frames, attacks)
                assert hits == attacks
                np.testing.assert_allclose(data, expected, rtol=1e-5, atol=1e-7)
                if not block:
                    whole = data
                else:
                    np.testing.assert_array_equal(data, whole)
                error = max(error, float(np.nanmax(abs(data-expected))))
            if not dual:
                single = whole
            else:
                np.testing.assert_allclose(whole[:, :20], single[:, :20], rtol=1e-5, atol=1e-7)
            print(json.dumps(dict(case=case, dual=dual, rate=rate, hits=hits,
                                  frames=cursor, error=error,
                                  output=base64.b64encode(whole.astype('<f8')).decode())))


def compare(paths):
    def read(path):
        with open(path) as file:
            return [json.loads(line) for line in file]

    native, wasm = map(read, paths)
    assert len(native) == len(wasm) == 26
    for a, b in zip(native, wasm):
        for key in ('case', 'rate', 'dual', 'frames', 'hits'):
            assert a[key] == b[key], (key, a[key], b[key])
        x, y = (np.frombuffer(base64.b64decode(item['output']), '<f8').reshape(-1, 22)
                for item in (a, b))
        delta = abs(x-y)
        print(a['case'], a['dual'], a['frames'], a['hits'], a['error'], b['error'],
              np.nanmax(delta), np.sum(~np.isclose(x, y, rtol=1e-5, atol=1e-7, equal_nan=True)))
        np.testing.assert_allclose(x, y, rtol=1e-5, atol=1e-7)


def development():
    """Compare the public implementation against the original development grid."""
    positive, controls = [], []
    for rate in ref.RATES:
        for seed in range(20):
            for kind, bed, raw, truth in ref.fixtures(rate, seed):
                pcm = raw.astype(np.float32)
                f = texture.analyze(pcm, rate)
                expected, hits = batch(pcm, rate, True)
                np.testing.assert_array_equal(f.attack_frames, hits)
                np.testing.assert_allclose(columns(f), expected, rtol=1e-5, atol=1e-7)
                times = f.attack_times_s
                # The minimum gap exceeds twice the matching tolerance.
                errors = np.full(len(truth), np.nan)
                if len(times) and len(truth):
                    delta = 1000 * (times[:, None] - truth)
                    errors = delta[abs(delta).argmin(axis=0), np.arange(len(truth))]
                    errors[abs(errors) > 25] = np.nan
                group = positive if len(truth) else controls
                group.append((len(times), errors))
    print(json.dumps(dict(positive=ref.metrics(positive), controls=ref.metrics(controls),
                          clips=len(positive)+len(controls))))


if __name__ == '__main__':
    if sys.argv[-1] == 'development':
        development()
    elif sys.argv[-1] == 'verify':
        verify('public' in sys.argv)
    elif sys.argv[1] == 'compare':
        compare(sys.argv[2:])
    else:
        speed(sys.argv[-4], *map(int, sys.argv[-3:]))
