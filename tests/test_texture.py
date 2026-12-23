"""Texture contracts and development regressions, independent of Mono."""
import numpy as np
import pytest

from sonivestigia import texture
from sonivestigia.core import HOP_LENGTH as H, SAMPLE_RATE as R

OUTPUTS = ("level", "band_power", "band_share", "centroid_hz", "flatness",
           "change", "rise_db", "score", "attack_frames")


def mixture():
    t = np.arange(R + 17) / R
    x = .12 * np.sin(2*np.pi*440*t) + .05 * np.sin(2*np.pi*3100*t)
    x[5000:12000] = 0
    x[[8192, -1]] = .9
    return x


def test_energy_against_direct_window_and_band_split():
    # Both sinusoids lie on bin centers, well inside separate bands.
    t = np.arange(4096) / 1024
    x = .25*np.cos(2*np.pi*16*t) + .125*np.sin(2*np.pi*144*t)
    f = texture.analyze(x)
    w = np.hanning(1025)[:-1]
    expected = np.average(x[512:1536]**2, weights=w**2)
    np.testing.assert_allclose(f.level[4]**2, expected, rtol=1e-6)
    np.testing.assert_allclose(f.band_power.sum(axis=1), f.level**2, rtol=1e-12)
    np.testing.assert_allclose(f.band_share[4], [0, 0, .8, 0, 0, .2, 0, 0], atol=1e-7)
    assert f.centroid_hz[4] == pytest.approx((16*.8 + 144*.2)*R/1024)
    assert f.flatness[4] < 1e-6
    assert f.change[4] < 1e-12
    assert f.band_share.shape == (16, len(texture.BAND_EDGES_HZ)-1)


def test_silence_and_floor():
    for x in (np.zeros(2048), np.full(2048, 1e-7)):
        f = texture.analyze(x)
        for a in (f.flatness, f.centroid_hz, f.band_share):
            assert np.isnan(a).all()
        assert not f.attack_frames.size and not f.score.any()
        assert not f.change.any()
        assert f.level.max() <= 1e-6
    x = np.zeros(2048)
    x[1024] = 1
    f = texture.analyze(x)
    assert f.change[3] == 0 and f.change[6] == 0
    assert f.attack_frames.tolist() == [4]


def test_gain_and_noise():
    x = np.random.default_rng(7).normal(0, .05, R)
    f, g = texture.analyze(x), texture.analyze(2*x)
    np.testing.assert_allclose(g.level, 2*f.level)
    np.testing.assert_allclose(g.band_power, 4*f.band_power)
    for key in ("band_share", "flatness", "centroid_hz", "change"):
        np.testing.assert_allclose(getattr(f, key), getattr(g, key))
    assert np.median(f.flatness) > .4


@pytest.mark.parametrize("name", OUTPUTS)
def test_selected_output_exact_and_others_absent(name):
    x = mixture()
    all_outputs = texture.analyze(x)
    only = texture.analyze(x, outputs=name)
    np.testing.assert_array_equal(getattr(only, name), getattr(all_outputs, name))
    for other in OUTPUTS:
        if other != name:
            assert getattr(only, other) is None


def test_attack_only_skips_fft(monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("unexpected FFT")
    monkeypatch.setattr(np.fft, "rfft", unexpected)
    f = texture.analyze(mixture(), outputs=("attack_frames", "score"))
    assert f.attack_frames.size > 0


def test_spectral_only_skips_attack_detector(monkeypatch):
    from sonivestigia.texture import analysis

    monkeypatch.setattr(analysis, "_Attacks", None)
    f = texture.analyze(mixture(), outputs=["flatness", "change"])
    assert f.attack_times_s is None and f.change[0] == 0


@pytest.mark.parametrize("rate", [16000, R, 44100, 48000])
def test_stream_partition_and_lifetime(rate):
    x = mixture()
    f = texture.analyze(x, rate)
    assert f.count == (len(x)*R + rate*H-1)//(rate*H)
    batches = []
    s = texture.Stream(rate, on_frames=batches.append)
    pos = 0
    for n in (0, 1, 255, 256, 257, 4095, 1, 333, 8192, len(x)):
        s.push(x[pos:pos+n])
        pos += n
    s.finish()
    cursor = 0
    for b in batches:
        assert b.first == cursor and b.sample_rate == rate
        cursor += b.count
        assert np.all((b.attack_frames >= b.first) & (b.attack_frames < cursor))
        assert not b.level.flags.writeable
    for key in (*OUTPUTS, "time_s", "attack_times_s"):
        actual = np.concatenate([getattr(b, key) for b in batches])
        np.testing.assert_array_equal(actual, getattr(f, key))


def test_clock_peak_suppression_and_last_frame():
    x = np.zeros(17*H+1)
    x[np.array([4, 6, 9, 17])*H] = .5
    batches = []
    s = texture.Stream(on_frames=batches.append)
    for i in range(0, len(x), H):
        s.push(x[i:i+H])
    assert sum(b.count for b in batches) == 16
    s.finish()
    f = texture.analyze(x)
    np.testing.assert_array_equal(f.attack_frames, [4, 9, 17])
    np.testing.assert_array_equal(f.attack_times_s, f.time_s[[4, 9, 17]])
    assert batches[-1].attack_frames.tolist() == [17]
    assert f.rise_db[4] == pytest.approx(10*np.log10(.25 / 192 / 1e-12))
    assert f.score[4] == f.rise_db[4]


def test_development_regression():
    x = np.zeros(2*R+37, np.float32)
    x[R:2*R] = np.random.default_rng(7).integers(-128, 129, R) / 32768.
    x[[255, 4096, R//2, R+2048, len(x)-2]] = .75
    f = texture.analyze(x)
    assert f.count == 173
    np.testing.assert_array_equal(f.attack_frames, [1, 16, 43, 86, 94, 172])


@pytest.mark.parametrize("rate", [0, -1, True, 22050.5])
def test_bad_rate(rate):
    with pytest.raises(ValueError):
        texture.analyze([1], rate)


@pytest.mark.parametrize("x", [[], [[1]], [np.nan], [np.inf], [1j]])
def test_bad_input(x):
    with pytest.raises(ValueError):
        texture.analyze(x)


def test_selection_and_lifecycle():
    for names in ([], ["unknown"], "pitch"):
        with pytest.raises(ValueError):
            texture.analyze([0], outputs=names)
    with pytest.raises(TypeError):
        texture.Stream(on_frames=None)
    s = texture.Stream(on_frames=lambda _: pytest.fail("empty stream"))
    s.push([])
    s.finish()
    with pytest.raises(RuntimeError):
        s.finish()
    with pytest.raises(RuntimeError):
        s.push([0])
