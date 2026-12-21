"""Analyze a generated 220 Hz tone in memory and in streaming mode."""
import numpy as np

from sonivestigia.mono import EventStream, analyze, detect_events


def main():
    rate = 48000
    t = np.arange(2 * rate) / rate
    pcm = (0.2 * np.sin(2 * np.pi * 220 * t)).astype(np.float32)
    features = analyze(pcm, sample_rate=rate)
    print("Median F0 (Hz)", np.nanmedian(features.f0_hz))
    print("Offline events", detect_events(features))

    def levels(first, batch):
        if first == 0:
            print("First batch peak RMS", batch.rms.max())

    def contour(part):
        print("Contour start frame and length", part.first, len(part.pitch))

    stream = EventStream(rate=rate, on_features=levels, on_contour=contour, on_event=print)
    for i in range(0, len(pcm), 8192):
        stream.push(pcm[i:i+8192])
    stream.finish()


if __name__ == "__main__":
    main()
