"""Known-tone accuracy and same-runtime determinism, with no pytest dependency."""
import json
import sys
import numpy as np

if sys.argv[1] == 'vox_picta':
    from vox_picta.browser_features import Analyzer
    from vox_picta.events import detect_events
else:
    from sonivestigia.mono import Analyzer, detect_events


def measure(rate, whisper):
    t = np.arange(rate)/rate
    x = np.concatenate([.2*np.sin(2*np.pi*hz*t) for hz in (110, 220, 440, 0)]).astype('f')

    def run(step):
        a = Analyzer(rate, whisper=whisper)
        for i in range(0, len(x), step):
            a.push(x[i:i+step])
        return a.finish()

    f = run(len(x))
    for size in (len(x), 8192, 479):
        g = run(size)
        for name, field in vars(f).items():
            np.testing.assert_array_equal(field, getattr(g, name))
        assert detect_events(f) == detect_events(g)

    middle = (f.time_s % 1 > .1) & (f.time_s % 1 < .9)
    voiced = middle & (f.time_s < 3)
    expected = 110 * 2**np.floor(f.time_s[voiced])
    cents = abs(1200*np.log2(f.f0_hz[voiced]/expected))
    rms = abs(f.rms[voiced] - .2/np.sqrt(2))
    assert np.all(cents < 50)
    assert np.all(rms < .006)
    assert not f.voiced[middle & (f.time_s >= 3)].any()
    return dict(rate=rate, whisper=whisper, median_cents=float(np.median(cents)),
                max_cents=float(max(cents)), rms_mae=float(np.mean(rms)))


print(json.dumps(dict(target=sys.argv[1], wasm=sys.platform=='emscripten',
                      accuracy=[measure(r, w) for r in (22050, 48000) for w in (False, True)])))

if sys.argv[1] == 'sonivestigia':
    from sonivestigia.mono import EventStream

    def online(size):
        events, parts = [], []
        stream = EventStream(events.append, rate=48000, whisper=True, on_contour=parts.append)
        for i in range(0, len(signal), size):
            stream.push(signal[i:i+size])
        assert events
        stream.finish()
        return events, parts

    t = np.arange(48000*6)/48000
    signal = (.2*np.sin(2*np.pi*np.where(t < 2, 220, 330)*t)).astype('f')
    signal[(t >= 3) & (t < 4)] = 0
    expected, contours = online(len(signal))
    assert len(expected) == 3
    for size in (479, 8192):
        actual, parts = online(size)
        assert actual == expected and len(parts) == len(contours)
        for a,b in zip(parts, contours):
            assert a.first == b.first
            for key in ('pitch', 'trend', 'vibrato', 'unpitched'):
                np.testing.assert_array_equal(getattr(a, key), getattr(b, key))
