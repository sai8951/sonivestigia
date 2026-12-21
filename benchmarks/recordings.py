"""Compare offline events to actual rolling commits. Feed local files as arguments.
Requires ffprobe/ffmpeg on PATH. Writes JSON lines to stdout only.
"""
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import numpy as np

from sonivestigia.mono import (EventStream, analyze, clean_pitch, detect_events,
                               separate_motion, unpitched_frames)
from sonivestigia.mono import stream
from sonivestigia.mono.events import HOP


def decode(path):
    rate = int(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams',
        'a:0', '-show_entries', 'stream=sample_rate', '-of', 'csv=p=0', path]))
    data = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-map',
                                   '0:a:0', '-ac', '1', '-f', 'f32le', '-'])
    return np.frombuffer(data, '<f4'), rate


def compare(pcm, rate, whisper):
    raw = analyze(pcm, rate, whisper=whisper)
    n = len(raw.time_s)
    mask = unpitched_frames(raw)
    f = replace(raw, voiced=raw.voiced & ~mask, f0_hz=np.where(mask, np.nan, raw.f0_hz))
    pitch = clean_pitch(f)
    offline = detect_events(f, pitch, mask)
    reference = np.full((3, n), np.nan)
    interior = np.zeros(n, bool)
    for e in offline:
        track = pitch[e.region].copy()
        stream._correct_edges(track, True, True)
        reference[:, e.region] = track, *separate_motion(track)
        interior[e.first+1:e.stop] = True
    reference[:, mask] = np.nan

    actual = np.full_like(reference, np.nan)
    covered = np.zeros(n, bool)
    online_mask = np.zeros(n, bool)
    seams, events = [], []

    next_frame = 0
    paired = 0

    def features(first, batch):
        nonlocal next_frame
        assert first == next_frame
        next_frame += len(batch.time_s)
        for key, values in vars(raw).items():
            if isinstance(values, np.ndarray):
                np.testing.assert_array_equal(getattr(batch, key), values[first:next_frame])

    def contour(part):
        nonlocal paired
        assert part.first + len(part.pitch) <= next_frame
        paired += len(part.pitch)
        region = slice(part.first, part.first + len(part.pitch))
        assert not covered[region].any()
        covered[region] = True
        actual[:, region] = part.pitch, part.trend, part.vibrato

    class Probe(EventStream):
        def _commit(self, stop, final):
            if not final:
                seams.append(stop)
            left, offset = self._cursor, self._offset

            def observe(window):
                local = unpitched_frames(window)
                online_mask[left:stop] = local[left-offset:stop-offset]
                return local

            with patch.object(stream, 'unpitched_frames', observe):
                super()._commit(stop, final)

    analyzer = Probe(events.append, rate=rate, whisper=whisper, on_contour=contour, on_features=features)
    for i in range(0, len(pcm), 8192):
        analyzer.push(pcm[i:i+8192])
    analyzer.finish()
    online_interior = np.zeros(n, bool)
    for e in events:
        online_interior[e.first+1:e.stop] = True
    assert next_frame == n
    assert covered.sum() == sum(e.stop-e.first for e in events)
    expected_coverage = np.zeros(n, bool)
    for e in events:
        expected_coverage[e.region] = True
    np.testing.assert_array_equal(covered, expected_coverage)
    actual[:, online_mask] = np.nan
    seam = np.zeros(n, bool)
    seam[seams] = True
    near = np.convolve(seam.astype(int), np.ones(11), 'same') > 0
    valid = np.isfinite(reference[0]) & np.isfinite(actual[0])
    pairs = valid & np.roll(valid, 1) & interior & online_interior
    error = (actual-reference)*100
    jumps = error-np.roll(error, 1, axis=1)

    def stats(zone):
        def peak(x, flags):
            return np.max(np.abs(x[:, flags]), axis=1, initial=0).tolist()
        return dict(frames=int(sum(zone & valid)), pairs=int(sum(zone & pairs)),
                    mask_diff=int(sum(zone & (mask != online_mask))),
                    max_cents=peak(error, zone & valid),
                    max_jump_delta=peak(jumps, zone & pairs))

    def times(flags):
        return np.round(raw.time_s[flags], 4).tolist()

    return dict(whisper=whisper, rate=rate, duration=raw.duration_s, frames=n,
                paired=paired, events=[len(offline), len(events)], seams=len(seams),
                unpitched_seams=int(sum(seam & mask & np.roll(mask, 1))),
                vibrato_seams=int(sum(seam & pairs & (abs(reference[2]) >= .1))),
                unpitched=[int(mask.sum()), int(online_mask.sum())],
                extra=[vars_event(e) for e in sorted(set(events)-set(offline),key=lambda e:e.first)],
                missing=[vars_event(e) for e in sorted(set(offline)-set(events),key=lambda e:e.first)],
                split_times=times([e.first for e in events if interior[e.first]]),
                mask_diff_times=times(mask != online_mask), seam=stats(seam),
                near=stats(near), away=stats(~near),
                jump_over_1_cent=times(pairs & (np.max(abs(jumps),axis=0)>1)))


def sweep(pcm, rate, center):
    """Shift recording start by one analysis hop at a time around a target."""
    for shift in range(128):
        first = center - 192 - shift
        if first < 0:
            continue
        start = round(first*HOP*rate)
        stop = round((center+192)*HOP*rate)
        yield dict(first=first, **compare(pcm[start:stop], rate, True))


def vars_event(e):
    return [e.first, e.stop, bool(e.linked)]


if __name__ == '__main__':
    for path in sys.argv[1:]:
        pcm, rate = decode(path)
        for mode in (True, False):
            print(json.dumps(dict(file=Path(path).name, **compare(pcm, rate, mode))), flush=True)
