"""Replay AudioWorklet arrival times on a simulated single worker clock."""
from time import perf_counter
import json
import sys
import numpy as np

if sys.argv[1] == 'vox_picta':
    from vox_picta.browser_features import Analyzer
else:
    from sonivestigia.mono import Analyzer


def capture(seconds, rate=48000, size=8192):
    pcm = (.2*np.sin(2*np.pi*220*np.arange(rate)/rate)).astype('f')
    ring = np.tile(pcm, 2)
    frames = 0
    first = None

    def consume(block):
        nonlocal frames, first
        if first is None:
            first = worker + perf_counter()-start
        frames += block.shape[1]

    a = Analyzer(rate, on_frames=consume, retain_features=False, whisper=True)
    worker = 0.
    backlog = 0.
    total = rate*seconds
    for offset in range(0, total, size):
        n = min(size, total-offset)
        arrival = (offset+n)/rate
        worker = max(worker, arrival)
        backlog = max(backlog, worker-arrival)
        index = offset % rate
        start = perf_counter()
        a.push(ring[index:index+n])
        worker += perf_counter()-start
        if arrival < seconds:
            online = frames
    start = perf_counter()
    a.finish()
    finish = perf_counter()-start
    assert 0 < online <= frames
    return dict(seconds=seconds, first_ms=first*1000, online_fraction=online/frames,
                max_queue_ms=backlog*1000, finish_ms=finish*1000,
                stop_ms=(worker-seconds+finish)*1000)


print(json.dumps(dict(target=sys.argv[1], wasm=sys.platform=='emscripten',
                      capture=[capture(t) for t in (5, 60, 300)])))
