"""Replay 8192-sample transfers with no retained callback output."""
import json
import sys
from time import perf_counter

import numpy as np
from sonivestigia.mono import EventStream

if sys.platform == 'emscripten':
    from js import heapBytes, peakBytes
else:
    import resource
    def peakBytes():
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == 'darwin' else 1024)

    def heapBytes():
        return None


def profile(kind, seconds):
    rate = 48000
    t = np.arange(10*rate)/rate
    pcm = (.2*np.sin(2*np.pi*220*t)).astype('f')
    if kind == 'sparse':
        pcm[-rate//3:] = 0
    del t
    ring = np.concatenate((pcm, pcm[:8192]))
    period = len(pcm)
    del pcm
    events = frames = maximum = received = 0

    def features(first, batch):
        nonlocal received
        assert first == received
        received += len(batch.time_s)

    def receive(event):
        nonlocal events
        events += 1

    def contour(part):
        nonlocal frames
        frames += len(part.pitch)

    stream = EventStream(receive, rate=rate, whisper=True, on_contour=contour, on_features=features)
    samples = rate*seconds
    start = perf_counter()
    for offset in range(0, samples, 8192):
        n = min(8192, samples-offset)
        i = offset % period
        if offset+n == samples:
            online = events
            last = perf_counter()
        stream.push(ring[i:i+n])
        maximum = max(maximum, stream.buffered_frames)
    finish = perf_counter()
    stream.finish()
    end = perf_counter()
    assert received == (seconds * 22050 + 255) // 256
    assert stream.buffered_frames == 0
    assert events == (1 if kind == 'continuous' else seconds//10), events
    print(json.dumps(dict(kind=kind, seconds=seconds, wasm=sys.platform=='emscripten',
                          events=events, features=received, online=online, contour_frames=frames,
                          max_buffered=maximum, elapsed=end-start, rtf=(end-start)/seconds,
                          last_push_to_done_ms=(end-last)*1000, finish_ms=(end-finish)*1000,
                          peak_bytes=peakBytes(), heap_bytes=heapBytes())), flush=True)


profile(sys.argv[3], int(sys.argv[4]))
