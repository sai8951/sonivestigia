"""Independent spectral and attack measurements on the Core frame clock."""
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from numbers import Integral

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from ..core import FRAME_LENGTH, HOP_LENGTH, SAMPLE_RATE, Resampler

BAND_EDGES_HZ = (0, 125, 250, 500, 1000, 2000, 4000, 8000, SAMPLE_RATE / 2)
_WINDOW = np.hanning(FRAME_LENGTH + 1)[:-1]
_SCALE = 1 / (FRAME_LENGTH * (_WINDOW @ _WINDOW))
_FREQ = np.fft.rfftfreq(FRAME_LENGTH, 1 / SAMPLE_RATE)
_BINS = _FREQ.searchsorted(BAND_EDGES_HZ[:-1])
_SHORT = np.hanning(2 * HOP_LENGTH + 1)[:-1] ** 2
_SHORT /= _SHORT.sum()
_FLOOR = 1e-12
_HISTORY = 43
_SPECTRAL = frozenset(("level", "band_power", "band_share", "centroid_hz",
                       "flatness", "change"))
_ATTACK = frozenset(("rise_db", "score", "attack_frames"))
_ALL = _SPECTRAL | _ATTACK


@dataclass(frozen=True)
class Frames:
    """A contiguous range. Unrequested fields are None. Attack indices are absolute."""
    first: int
    count: int
    sample_rate: int
    level: np.ndarray | None = None
    band_power: np.ndarray | None = None
    band_share: np.ndarray | None = None
    centroid_hz: np.ndarray | None = None
    flatness: np.ndarray | None = None
    change: np.ndarray | None = None
    rise_db: np.ndarray | None = None
    score: np.ndarray | None = None
    attack_frames: np.ndarray | None = None

    @property
    def time_s(self) -> np.ndarray:
        """Absolute center time in seconds for each dense row."""
        return np.arange(self.first, self.first + self.count) * HOP_LENGTH / SAMPLE_RATE

    @property
    def attack_times_s(self) -> np.ndarray | None:
        """Absolute times for the sparse attack list."""
        if self.attack_frames is not None:
            return self.attack_frames * HOP_LENGTH / SAMPLE_RATE
        return None


def _selection(outputs):
    if outputs is None:
        return _ALL
    names = frozenset([outputs] if isinstance(outputs, str) else outputs)
    if not names or not names <= _ALL:
        raise ValueError(f"Select one or more of {sorted(_ALL)}")
    return names


class _Spectrum:
    def __init__(self, names):
        self.names = names
        self.previous = np.zeros(len(_FREQ))
        self.active = False

    def measure(self, frames, out):
        names = self.names
        power = abs(np.fft.rfft(frames * _WINDOW)) ** 2 * _SCALE
        power[:, 1:-1] *= 2
        energy = power.sum(axis=1)
        active = energy > _FLOOR
        if "level" in names:
            out["level"] = np.sqrt(energy)
        if "band_power" in names:
            out["band_power"] = np.add.reduceat(power, _BINS, axis=1)
        if names <= {"level", "band_power"}:
            return
        power /= np.maximum(energy, _FLOOR)[:, None]
        if "band_share" in names:
            out["band_share"] = np.add.reduceat(power, _BINS, axis=1)
        if "centroid_hz" in names:
            out["centroid_hz"] = (power * _FREQ).sum(axis=1)
        if "flatness" in names:
            out["flatness"] = (np.exp(np.log(power + 1e-15).mean(axis=1))
                               / (power.mean(axis=1) + 1e-15))
        for name in ("band_share", "centroid_hz", "flatness"):
            if name in names:
                out[name][~active] = np.nan
        if "change" in names:
            diff = np.diff(power, axis=0, prepend=self.previous[None])
            change = abs(diff).sum(axis=1) / 2
            change[~active] = 0
            if not self.active:
                change[0] = 0
            change[1:] *= active[:-1]
            out["change"] = change
            self.active = active[-1]
            self.previous = power[-1].copy()


class _Attacks:
    def __init__(self, names):
        self.names = names
        self.history = np.empty(0)
        self.db = None
        self.pending = None
        self.left = 0.
        self.last = -5

    def _scores(self, energy):
        db = 10 * np.log10(np.maximum(energy, _FLOOR))
        rise = np.maximum(np.diff(db, prepend=db[0] if self.db is None else self.db), 0)
        self.db = db[-1]
        if self.names == {"rise_db"}:
            return rise, np.zeros_like(rise)

        x = np.concatenate((self.history, rise))
        # Use only available past rises during the first 43 hops.
        start = len(self.history)
        score = np.zeros_like(rise)
        for i in range(start, min(len(x), _HISTORY)):
            past = x[:i]
            if i:
                m = np.median(past)
                score[i-start] = max(0., x[i]-m) / max(1., np.median(abs(past-m)))
        if len(x) > _HISTORY:
            past = sliding_window_view(x, _HISTORY + 1)[:, :-1]
            m = np.median(past, axis=1)
            mad = np.median(abs(past - m[:, None]), axis=1)
            score[_HISTORY-start:] = np.maximum(x[_HISTORY:] - m, 0) / np.maximum(mad, 1)
        self.history = x[-_HISTORY:].copy()
        score[energy <= _FLOOR] = 0
        return rise, score

    def measure(self, x, first, count, final, out):
        # The next short frame ends at the current long frame's right edge.
        short = sliding_window_view(x[HOP_LENGTH:], len(_SHORT))[::HOP_LENGTH]
        start = int(self.pending is not None)
        frames = short[start:count + int(not final)].astype(float)
        if len(frames):
            rise, scores = self._scores((frames * frames * _SHORT).sum(axis=1))
        else:
            rise = scores = np.empty(0)
        if self.pending is not None:
            rise = np.concatenate(([self.pending[0]], rise))
            scores = np.concatenate(([self.pending[1]], scores))
        if final:
            scores = np.append(scores, 0.)
        else:
            self.pending = rise[-1], scores[-1]
        if "rise_db" in self.names:
            out["rise_db"] = rise[:count]
        if "score" in self.names:
            out["score"] = scores[:count]
        if "attack_frames" in self.names:
            hits = []
            for j, value in enumerate(scores[:count]):
                i = first + j
                if value > 5 and value > self.left and value >= scores[j+1] and i-self.last >= 5:
                    hits.append(i)
                    self.last = i
                self.left = value
            out["attack_frames"] = np.asarray(hits, dtype=np.int64)


class Stream:
    """Push mono PCM at a fixed input rate. Call finish once to flush the tail."""

    def __init__(self, sample_rate: int = SAMPLE_RATE, *, on_frames: Callable[[Frames], None],
                 outputs: Iterable[str] | str | None = None):
        if isinstance(sample_rate, bool) or not isinstance(sample_rate, Integral) or sample_rate <= 0:
            raise ValueError("sample_rate must be a positive integer")
        if not callable(on_frames):
            raise TypeError("on_frames must be callable")
        names = _selection(outputs)
        self._rate = int(sample_rate)
        self._callback = on_frames
        self._resampler = Resampler(self._rate)
        self._spectrum = _Spectrum(names & _SPECTRAL) if names & _SPECTRAL else None
        self._attacks = _Attacks(names & _ATTACK) if names & _ATTACK else None
        self._buf = np.zeros(FRAME_LENGTH // 2, np.float32)
        self._first = 0
        self._closed = False
        self._busy = False

    def _check(self):
        if self._closed or self._busy:
            raise RuntimeError("Stream is closed or delivering frames")

    def push(self, samples) -> None:
        """Supply finite one-dimensional real PCM. Empty blocks have no effect."""
        self._check()
        x = np.asarray(samples)
        if x.ndim != 1 or x.dtype.kind not in "iuf":
            raise ValueError("Expected a one-dimensional real PCM array")
        self._busy = True
        try:
            for start in range(0, len(x), 4096):
                block = np.asarray(x[start:start+4096], dtype=np.float32)
                if not np.isfinite(block).all():
                    raise ValueError("PCM must be finite in float32")
                self._consume(block, False)
        except BaseException:
            self._closed = True
            raise
        finally:
            self._busy = False

    def finish(self) -> None:
        """Deliver remaining frame centers with zero padding and close the stream."""
        self._check()
        self._closed = True
        self._consume(np.empty(0, np.float32), True)

    def _consume(self, block, final):
        pcm = self._resampler.push(block, final=final)
        x = np.concatenate((self._buf, pcm))
        if final:
            x = np.pad(x, (0, FRAME_LENGTH // 2 - 1))
        count = max(0, (len(x) - FRAME_LENGTH) // HOP_LENGTH + 1)
        self._buf = x[count*HOP_LENGTH:].copy()
        if not count:
            return
        out = {}
        if self._spectrum is not None:
            frames = sliding_window_view(x, FRAME_LENGTH)[::HOP_LENGTH]
            self._spectrum.measure(frames, out)
        if self._attacks is not None:
            self._attacks.measure(x, self._first, count, final, out)
        for values in out.values():
            values.flags.writeable = False
        batch = Frames(self._first, count, self._rate, **out)
        self._first += count
        self._callback(batch)


def analyze(samples, sample_rate: int = SAMPLE_RATE, *,
            outputs: Iterable[str] | str | None = None) -> Frames:
    """Collect Texture measurements for a nonempty recording."""
    names = _selection(outputs)
    batches = []
    stream = Stream(sample_rate, on_frames=batches.append, outputs=names)
    stream.push(samples)
    stream.finish()
    if not batches:
        raise ValueError("Expected nonempty PCM")
    if len(batches) == 1:
        return batches[0]
    data = {}
    for name in names:
        values = np.concatenate([getattr(batch, name) for batch in batches])
        values.flags.writeable = False
        data[name] = values
    return Frames(0, stream._first, int(sample_rate), **data)
