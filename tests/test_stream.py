import numpy as np
import pytest

from synthesis import voice
from sonivestigia.core import HOP_LENGTH, Resampler
from sonivestigia.mono import Analyzer, analyze, detect_events


@pytest.mark.parametrize("rate", [16000, 22050, 44100, 48000])
@pytest.mark.parametrize("whisper", [False, True])
@pytest.mark.parametrize("debug", [False, True])
def test_repeat_and_chunk_invariance(rate, whisper, debug):
    pcm = voice(2.2, lambda t: 130 * 2**t, rate=rate)
    pcm[rate:rate+rate//4] = 0

    def run(chunks, retain=True):
        blocks = []
        analyzer = Analyzer(rate, debug, blocks.append, whisper=whisper, retain_features=retain)
        for chunk in chunks:
            analyzer.push(chunk)
            assert len(analyzer.pending) < 36 * HOP_LENGTH
        assert blocks  # No finish required for online analysis.
        features = analyzer.finish()
        return features, blocks

    expected, reference = run([pcm])
    indices = np.random.default_rng(9).integers(0, len(pcm), 493)
    for chunks in ([pcm], np.split(pcm, np.sort(indices)),
                   [pcm[i:i+8192] for i in range(0, len(pcm), 8192)]):
        actual, blocks = run(chunks)
        assert detect_events(actual) == detect_events(expected)
        for key, value in vars(expected).items():
            np.testing.assert_array_equal(value, getattr(actual, key))
        empty, streamed = run(chunks, False)
        assert empty is None
        for output in (blocks, streamed):
            assert len(output) == len(reference)
            for a, b in zip(output, reference):
                np.testing.assert_array_equal(a, b)


def test_resampler_single_samples():
    x = voice(.02, rate=48000)
    r = Resampler(48000)
    parts = [r.push(x[i:i+1]) for i in range(len(x))]
    parts.append(r.push(x[:0], final=True))
    np.testing.assert_array_equal(np.concatenate(parts), Resampler(48000).push(x, final=True))


@pytest.mark.parametrize("samples", [[], [np.nan], [np.inf], [[0., 1.]]])
def test_invalid_pcm(samples):
    with pytest.raises(ValueError):
        analyze(samples)


def test_single_sample():
    f = analyze([0.])
    assert f.time_s.tolist() == [0.]
    assert np.isnan(f.f0_hz[0])
    assert np.isnan(f.spectral_centroid_hz[0])


@pytest.mark.parametrize("n", [1, 128, 8191, 8192, 8193, 16384, 18720, 24576])
def test_stop_flushes_partial_capture(n):
    pcm = np.full(n, .1, dtype=np.float32)
    blocks = []
    a = Analyzer(48000, on_frames=blocks.append, retain_features=False)
    for i in range(0, n, 8192):
        a.push(pcm[i:i+8192])
    assert a.finish() is None
    frames = np.concatenate(blocks, axis=1)
    count = (n * 22050 + 47999) // 48000
    assert frames.shape[1] == (count + HOP_LENGTH - 1) // HOP_LENGTH
    np.testing.assert_array_equal(frames[1], analyze(pcm, 48000).rms)
    with pytest.raises(ValueError):
        a.finish()
