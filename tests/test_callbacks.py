import weakref
from unittest.mock import patch

import numpy as np
import pytest

from sonivestigia.mono import EventStream, analyze
from sonivestigia.mono import stream
from synthesis import separated


@pytest.mark.parametrize("subscriptions", range(1, 8))
@pytest.mark.parametrize("whisper", [False, True])
def test_callbacks(subscriptions, whisper):
    pcm = separated(seconds=2.4)
    raw = analyze(pcm, whisper=whisper)
    seen, parts, events = [], [], []
    stop = 0

    def features(first, batch):
        nonlocal stop
        assert first == stop
        stop += len(batch.time_s)
        seen.append(batch)

    def contour(part):
        if subscriptions & 1:
            assert part.first + len(part.pitch) <= stop
        parts.append((part, part.pitch.copy()))

    def event(note):
        if subscriptions & 1:
            assert note.stop <= stop
        if subscriptions & 2:
            assert parts[-1][0].first + len(parts[-1][0].pitch) == note.stop
        events.append(note)

    session = EventStream(on_features=features if subscriptions & 1 else None,
                          on_contour=contour if subscriptions & 2 else None,
                          on_event=event if subscriptions & 4 else None, whisper=whisper)
    for i in range(0, len(pcm), 8192):
        session.push(pcm[i:i+8192])
        if subscriptions == 1:
            assert not session.buffered_frames
    session.finish()
    del session
    if subscriptions & 1:
        assert stop == len(raw.time_s)
        assert seen[-1].duration_s == pytest.approx(raw.duration_s)
        for key, values in vars(raw).items():
            if isinstance(values, np.ndarray):
                arrays = [getattr(batch, key) for batch in seen]
                assert all(not array.flags.writeable for array in arrays)
                np.testing.assert_array_equal(np.concatenate(arrays), values)
    if subscriptions & 2:
        assert parts
        for part, snapshot in parts:
            np.testing.assert_array_equal(part.pitch, snapshot)
            for a in (part.pitch, part.vibrato, part.trend, part.unpitched):
                assert not a.flags.writeable
    if subscriptions & 4:
        assert len(events) == 3


def test_shared_storage_and_release():
    refs = []

    class Inspect(EventStream):
        def _frames(self, block):
            refs.append(weakref.ref(block))
            super()._frames(block)

    def features(first, batch):
        assert np.shares_memory(batch.rms, refs[-1]())
        with pytest.raises(ValueError):
            batch.rms[0] = 0

    session = Inspect(lambda event: None, on_features=features)
    session.push(separated(seconds=4))
    assert refs[0]() is None
    session.finish()
    assert all(ref() is None for ref in refs)


def test_single_analysis_pass():
    pcm = separated(seconds=1.)
    with patch.object(np.fft, 'rfft', wraps=np.fft.rfft) as fft:
        analyze(pcm, whisper=True)
        count = fft.call_count
        fft.reset_mock()
        session = EventStream(lambda e: None, on_features=lambda i, f: None,
                              on_contour=lambda c: None, whisper=True)
        session.push(pcm)
        session.finish()
        assert fft.call_count == count > 0


def test_features_only_skips_segmentation():
    with patch.object(stream, 'detect_events', side_effect=AssertionError):
        session = EventStream(on_features=lambda i, f: None)
        session.push(separated())
        session.finish()
    with pytest.raises(ValueError):
        EventStream()
