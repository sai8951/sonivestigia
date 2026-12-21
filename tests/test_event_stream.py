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


def vowel_to_whisper():
    from synthesis import aspirated_vowel

    vowel = aspirated_vowel(1.6, breath=.085)
    mix = np.clip((np.arange(len(vowel))/SAMPLE_RATE - .48)/.32, 0, 1)
    return np.r_[vowel*(1-mix) + whisper(1.6)*mix, np.zeros(4200), whisper()]


def test_whisper_tail_at_every_commit_phase():
    from sonivestigia.core import HOP_LENGTH

    pcm = vowel_to_whisper()
    for shift in range(128):
        shifted = np.pad(pcm, (shift * HOP_LENGTH, 0))
        events, parts = run(shifted, 8192, breath=True)
        assert [(e.first-shift, e.stop-shift) for e in events] == [(2, 136), (156, 256)]
        mask = np.zeros(shift+258, bool)
        for part in parts:
            mask[part.first:part.first+len(part.pitch)] = part.unpitched
        assert mask[shift+55:shift+136].all()
        assert not mask[shift+136:shift+156].any()


def test_whisper_tail_partition_invariance():
    pcm = vowel_to_whisper()
    expected, parts = run(pcm, len(pcm), breath=True)
    for size in (479, 8192):
        events, other = run(pcm, size, breath=True)
        assert events == expected
        for a, b in zip(parts, other, strict=True):
            assert a.first == b.first
            for field in ('pitch', 'trend', 'vibrato', 'unpitched'):
                np.testing.assert_array_equal(getattr(a, field), getattr(b, field))


@pytest.mark.parametrize("interruption", ["silence", "pitch"])
def test_continuation_expires_at_interruption(interruption):
    # No fresh run can qualify. Only the marked overlap may be restored.
    f = analyze(np.zeros(256 * 64), whisper=True)
    f.rms[:] = .01
    if interruption == "silence":
        f.rms[26] = 0
    else:
        f.voiced[26] = True
        f.confidence[26] = .95
    s = EventStream(lambda event: None, whisper=True)
    s._offset, s._cursor = 64, 84
    s._unpitched_tail = (76, 100)
    np.testing.assert_array_equal(np.flatnonzero(s._unpitched_mask(f)), np.arange(12, 26))
    assert not s._unpitched_mask(f).any()


def test_whisper_tail_does_not_start_noise_event():
    from synthesis import aspirated_vowel

    pcm = vowel_to_whisper()
    noises = [np.random.default_rng(9).normal(0, .05, 4*SAMPLE_RATE),
              aspirated_vowel(4, breath=1, seed=3)]
    for noise in noises:
        assert not run(noise, 8192, breath=True)[0]
        events, _ = run(np.r_[pcm, np.zeros(8192), noise], 479, breath=True)
        assert [(e.first, e.stop) for e in events] == [(2, 136), (156, 256)]


def test_pitch_only_with_formants_and_debug_status():
    from sonivestigia.core import HOP_LENGTH, HOP_SECONDS

    events, parts, batches = [], [], []
    stream = EventStream(events.append, whisper=True, include_unpitched=False,
                         debug=True, on_contour=parts.append,
                         on_features=lambda first, batch: batches.append(batch))
    assert stream.silent and stream.duration_s == 0
    stream.push(np.zeros(HOP_LENGTH))
    assert stream.silent and stream.duration_s == HOP_SECONDS
    pcm = vowel_to_whisper()
    stream.push(pcm)
    stream.finish()
    assert not stream.silent
    assert stream.duration_s == (len(pcm) + HOP_LENGTH) / SAMPLE_RATE
    reference = analyze(np.r_[np.zeros(HOP_LENGTH), pcm], whisper=True)
    assert events == detect_events(reference)
    assert parts and not any(part.unpitched.any() for part in parts)
    assert all(b.minimum is not None and b.maximum is not None for b in batches)
    np.testing.assert_array_equal(np.concatenate([b.f1_hz for b in batches]), reference.f1_hz)
