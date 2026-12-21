import weakref

import numpy as np
import pytest

from sonivestigia.mono import EventStream, analyze, detect_events
from sonivestigia.mono.stream import _correct_edges
from synthesis import SAMPLE_RATE, separated, vibrato, voice, whisper


def run(pcm, size, *, breath=False):
    events, parts = [], []
    stream = EventStream(events.append, whisper=breath, on_contour=parts.append)
    for i in range(0, len(pcm), size):
        stream.push(pcm[i:i+size])
        assert stream.buffered_frames <= 224
    stream.finish()
    assert stream.buffered_frames == 0
    indices = [i for part in parts for i in range(part.first, part.first+len(part.pitch))]
    assert indices == [i for e in events for i in range(e.first, e.stop)]
    return events, parts


def test_silence_closes_before_finish():
    events = []
    stream = EventStream(events.append)
    stream.push(voice())
    assert not events
    stream.push(np.zeros(SAMPLE_RATE))
    assert len(events) == 1
    assert stream.buffered_frames == 0
    stream.push(voice())
    stream.finish()
    assert len(events) == 2
    assert events[1].first >= 170
    with pytest.raises(ValueError):
        stream.finish()
    assert len(events) == 2


@pytest.mark.parametrize("pcm", [
    separated(gap=.15, seconds=1.4),
    voice(7, vibrato(5, 65)),
    voice(6, lambda t: np.where(t < 1.49, 220, np.where(t < 2.97, 247, 330))),
    voice(.07), np.zeros(1), np.zeros(SAMPLE_RATE*3),
], ids=['gaps','vibrato','steps','short','single','silence'])
def test_partition_and_offline(pcm):
    expected, parts = run(pcm, len(pcm))
    assert expected == detect_events(analyze(pcm))
    for size in (479, 8192):
        actual, other = run(pcm, size)
        assert actual == expected
        assert len(parts) == len(other)
        for a, b in zip(parts, other):
            assert a.first == b.first
            for field in ('pitch', 'trend', 'vibrato', 'unpitched'):
                np.testing.assert_array_equal(getattr(a, field), getattr(b, field))


def test_unpitched_has_no_contour_pitch():
    events, parts = run(whisper(), 479, breath=True)
    assert len(events) == 1
    assert any(p.unpitched.any() for p in parts)
    for p in parts:
        assert np.isnan(p.pitch[p.unpitched]).all()
        assert not p.vibrato[p.unpitched].any()


def test_legato_finalizes_without_a_pause():
    events = []
    stream = EventStream(events.append)
    stream.push(voice(5, lambda t: np.where(t < 1, 220, 330)))
    assert len(events) == 1
    stream.finish()
    assert len(events) == 2
    assert events[0].stop == events[1].first
    assert events[1].linked


def test_release_and_no_artificial_events():
    references, events = [], []
    stream = EventStream(events.append, on_contour=lambda p: references.append(weakref.ref(p.pitch)))
    pcm = (.2*np.sin(2*np.pi*220*np.arange(SAMPLE_RATE)/SAMPLE_RATE)).astype('f')
    for _ in range(30):
        stream.push(pcm)
        assert stream.buffered_frames <= 224
        assert not events
    assert references and all(ref() is None for ref in references)
    stream.finish()
    assert len(events) == 1
    assert events[0].first == 0
    assert events[0].stop == (30*SAMPLE_RATE+255)//256


def test_octave_correction_only_at_real_edges():
    track = np.zeros(30)
    track[:2] = track[-3:] = 12
    _correct_edges(track, True, False)
    assert not track[:2].any()
    assert np.all(track[-3:] == 12)
