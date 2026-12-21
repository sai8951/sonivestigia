"""Bounded online segmentation on the analysis frame clock."""
from dataclasses import dataclass, replace
from typing import Callable

import numpy as np

from ..core import SAMPLE_RATE
from .measurements import AcousticFeatures
from .analyzer import Analyzer, measurements
from .events import (Event, HOP, _periodic_frames, clean_pitch, detect_events, separate_motion,
                     unpitched_frames, whisper_candidates)

# Retain both shoulders for pitch steps, resonance gaps and motion filters.
_CONTEXT = 64
_STRIDE = 128


@dataclass(frozen=True, slots=True)
class Contour:
    """Owned frame arrays. Pitch and trend are semitones relative to 220 Hz."""
    first: int
    pitch: np.ndarray
    trend: np.ndarray
    vibrato: np.ndarray
    unpitched: np.ndarray


def _correct_edges(track, left, right):
    if len(track) <= 16:
        return
    for edge, enabled in ((track, left), (track[::-1], right)):
        if enabled:
            jumps = np.diff(edge[:8])
            octave = np.flatnonzero(np.abs(np.abs(jumps) - 12) < .65)
            if len(octave):
                j = octave[0]
                edge[:j+1] += np.sign(jumps[j])*12


class EventStream:
    """Analyze finite mono PCM with one or more synchronous callbacks.

    on_features(first, batch) covers all frames. on_contour(part) covers
    event frames before on_event(event) closes the half-open event interval.
    All indices are absolute and zero-based. Arrays can be retained read-only
    without copying. Caller-retained data is outside the stream memory bound.
    """

    def __init__(self, on_event: Callable[[Event], None] | None = None, *, rate=SAMPLE_RATE,
                 whisper=False, include_unpitched=True, debug=False,
                 on_features: Callable[[int, AcousticFeatures], None] | None = None,
                 on_contour: Callable[[Contour], None] | None = None):
        if on_features is None and on_event is None and on_contour is None:
            raise ValueError("Provide at least one callback")
        self._on_features = on_features
        self._on_event = on_event
        self._on_contour = on_contour
        self._whisper = whisper
        self._include_unpitched = whisper and include_unpitched
        self._analyzer = Analyzer(rate, debug=debug, on_frames=self._frames, retain_features=False,
                                  whisper=whisper)
        self._blocks = []
        self._offset = self._cursor = self._end = self._last_active = 0
        self._open = None
        self._unpitched_tail = None

    @property
    def duration_s(self):
        """Duration of resampled PCM processed so far, excluding frame padding."""
        return self._analyzer.count / SAMPLE_RATE

    @property
    def silent(self):
        """True until the first nonzero input sample."""
        return self._analyzer.silent

    @property
    def buffered_frames(self):
        return self._end - self._offset

    def push(self, samples):
        self._analyzer.push(samples)

    def finish(self):
        self._analyzer.finish()
        self._commit(self._end, final=True)

    def _frames(self, block):
        end = self._end + block.shape[1]
        if self._on_features is not None:
            # Analyzer allocates a fresh block per batch and never reuses it.
            block.flags.writeable = False
            until = min(end * HOP, self.duration_s)
            batch = measurements(block, self._end, until, whisper=self._whisper)
            batch.time_s.flags.writeable = batch.voiced.flags.writeable = False
            self._on_features(self._end, batch)
            if self._on_event is None and self._on_contour is None:
                self._offset = self._cursor = self._end = end
                return
            active = batch.voiced
        else:
            active = block[8].astype(bool)
        if self._include_unpitched:
            active = active | whisper_candidates(block[1], block[6], block[7], block[9], block[10])
        indices = np.flatnonzero(active)
        if indices.size:
            self._last_active = self._end + int(indices[-1]) + 1
        self._blocks.append(block)
        self._end += block.shape[1]
        if self._end - self._last_active >= 22:
            self._commit(self._end, final=True)
        elif self._end - self._cursor >= _STRIDE + _CONTEXT:
            self._commit(self._cursor + _STRIDE, final=False)

    def _close(self):
        event, self._open = self._open, None
        if event is not None and self._on_event is not None:
            self._on_event(event)

    def _unpitched_mask(self, f):
        # New runs must pass the full articulation and resonance tests.
        mask = unpitched_frames(f)
        tail, self._unpitched_tail = self._unpitched_tail, None
        if tail is None:
            return mask

        # A cropped left shoulder can lose the motion that established a run.
        # Restore its context for detect_events, but never cross new evidence
        # of silence or pitch, or extrapolate beyond the previously seen end.
        first, stop = tail
        left = max(0, first - self._offset)
        seam = self._cursor - self._offset
        right = stop - self._offset
        if not mask[left:right].all():
            blocked = (f.rms[seam:right] < .0006) | _periodic_frames(f)[seam:right]
            interruptions = np.flatnonzero(blocked)
            if interruptions.size:
                right = seam + int(interruptions[0])
            mask[left:right] = True
        return mask

    def _commit(self, stop, final):
        if not self._blocks:
            return
        if self._last_active > self._cursor or self._open is not None:
            data = self._blocks[0] if len(self._blocks) == 1 else np.concatenate(self._blocks, axis=1)
            f = measurements(data, self._offset, self._end * HOP, whisper=self._whisper)
            mask = self._unpitched_mask(f) if self._include_unpitched else np.zeros_like(f.voiced)
            if mask.any():
                f = replace(f, f0_hz=np.where(mask, np.nan, f.f0_hz), voiced=f.voiced & ~mask)
            pitch = clean_pitch(f)
            for event in detect_events(f, pitch, mask):
                first = self._offset + event.first
                end = self._offset + event.stop
                if end <= self._cursor or first >= stop:
                    continue
                start, limit = max(first, self._cursor), min(end, stop)
                # Only a detection straddling the seam can extend an open note.
                if self._open is not None and first >= self._cursor:
                    self._close()
                if self._open is None:
                    self._open = Event(start, limit, bool(event.linked))
                else:
                    self._open = replace(self._open, stop=limit)
                if end > stop:
                    # Remember only the contiguous mask crossing this open
                    # event's boundary. Two indices, no views into old batches.
                    seam = stop - self._offset
                    if mask[seam-1] and mask[seam]:
                        before = np.flatnonzero(~mask[event.first:seam])
                        after = np.flatnonzero(~mask[seam:event.stop])
                        left = first + int(before[-1]) + 1 if before.size else first
                        right = stop + int(after[0]) if after.size else end
                        self._unpitched_tail = (left, right)
                if self._on_contour is not None:
                    track = pitch[event.region].copy()
                    _correct_edges(track, event.first > 0 or not self._offset, end < self._end or final)
                    trend, vibrato = separate_motion(track)
                    region = slice(start-first, limit-first)
                    missing = mask[start-self._offset:limit-self._offset].copy()
                    if start != first or limit != end:
                        # Release context outside this part even when a client retains it.
                        track, trend, vibrato = (x[region].copy() for x in (track, trend, vibrato))
                    part = Contour(start, track, trend, vibrato, missing)
                    part.pitch[missing] = part.trend[missing] = np.nan
                    part.vibrato[missing] = 0
                    for array in (track, trend, vibrato, missing):
                        array.flags.writeable = False
                    self._on_contour(part)
                if end <= stop:
                    self._close()
        if final or (self._open is not None and self._open.stop < stop):
            self._close()
        self._cursor = stop
        if final:
            self._blocks.clear()
            self._offset = stop
        else:
            # Drop whole batches. A small view must never pin a full phrase.
            while self._blocks and self._offset + self._blocks[0].shape[1] <= stop - _CONTEXT:
                self._offset += self._blocks.pop(0).shape[1]
