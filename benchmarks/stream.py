"""Run once per fresh process. No audio files or retained frame arrays."""
import sys
import time
import json
import gzip
from pathlib import Path

wasm = sys.platform == 'emscripten'
if wasm:
    from js import heapBytes, peakBytes
else:
    import resource
    def peakBytes():
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == 'darwin' else 1024)

target, seconds = sys.argv[1:3]
seconds = int(seconds)
root = Path('/src') if wasm else Path(__file__).resolve().parents[1] / (
    '../vox-picta/src' if target == 'vox_picta' else 'src')
sys.path.insert(0, str(root))
sys.dont_write_bytecode = True
clock = time.perf_counter
start = clock()
import numpy as np
numpy_ms = (clock()-start)*1000
start = clock()
if target == 'vox_picta':
    from vox_picta.browser_features import Analyzer
    import vox_picta.events
else:
    from sonivestigia.mono import Analyzer
import_ms = (clock()-start)*1000
files = sorted({Path(m.__file__) for k,m in sys.modules.items()
                if k.split('.')[0] == target and getattr(m, '__file__', None)})
payload = b''.join(f.read_bytes() for f in files)
rate = 48000
# A periodic second of PCM with 10 ms pushes, generated once.
pcm = (.2*np.sin(2*np.pi*220*np.arange(rate)/rate)).astype('f').reshape(100,480)
frames = 0
first = None
def consume(block):
    global frames, first
    if first is None:
        first = (i+1)*10
    frames += block.shape[1]

latency = np.empty(seconds*100)
heap_start = heapBytes() if wasm else None
start = clock()
a = Analyzer(rate, on_frames=consume, retain_features=False, whisper=True)
for i in range(len(latency)):
    t = clock()
    a.push(pcm[i%100])
    latency[i] = (clock()-t)*1000
a.finish()
elapsed = clock()-start
assert frames == (seconds*22050+255)//256
assert a.blocks is None
print(json.dumps(dict(target=target, python=sys.version.split()[0], numpy=np.__version__,
    wasm=wasm, seconds=seconds, elapsed=elapsed, rtf=elapsed/seconds, frames=frames,
    peak_bytes=peakBytes(), heap_start=heap_start, heap_end=heapBytes() if wasm else None,
    first_audio_ms=first, push_ms_p95_p99_max=np.percentile(latency,[95,99,100]).tolist(),
    source_bytes=len(payload), gzip_bytes=len(gzip.compress(payload,mtime=0)),
    numpy_ms=numpy_ms, import_ms=import_ms)))
