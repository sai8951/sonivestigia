from dataclasses import replace
import numpy as np
import pytest
from synthesis import SAMPLE_RATE, timbre, aspirated_vowel
from sonivestigia.mono import analyze as extract, detect_events


def analyze(x):
    return extract(x, whisper=True)


@pytest.mark.parametrize("hz", [150, 220, 330, 440])
@pytest.mark.parametrize("fraction", [.15, .42, .70])
def test_quiet_pitch(hz, fraction):
    f = analyze(timbre(fraction, hz=hz, rms=.003, seconds=2))
    assert len(detect_events(f)) == 1
    assert np.mean(abs(1200*np.log2(f.f0_hz[10:-10]/hz)) < 50) > .95


def test_vowel_bridges_only_continuous_breath():
    x = aspirated_vowel(breath=lambda t: np.where(abs(t-1)<.09, 1, .20))
    f = analyze(x)
    assert np.nanmedian(f.f1_hz) == pytest.approx(570, abs=35)
    assert np.nanmedian(f.f2_hz) == pytest.approx(1650, abs=45)
    assert len(detect_events(replace(f, f1_hz=None))) == 2
    assert len(detect_events(f)) == 1
    assert np.isnan(f.f0_hz[86])
    x[SAMPLE_RATE-1500:SAMPLE_RATE+1500] = 0
    assert len(detect_events(analyze(x))) == 2
