"""Analyze a mixture, then stream only the attack times."""
import numpy as np

from sonivestigia import texture


def main():
    rate = 48000
    t = np.arange(rate) / rate
    # A sustained tone with two broadband bursts.
    x = .05 * np.sin(2 * np.pi * 330 * t)
    rng = np.random.default_rng(7)
    for start in (12000, 36000):
        x[start:start+1920] += .15 * rng.standard_normal(1920)

    result = texture.analyze(x, rate, outputs=["band_share", "centroid_hz"])
    i = np.argmax(result.centroid_hz)
    print("Highest centroid (Hz):", round(result.centroid_hz[i]))
    print("Time (s):", round(result.time_s[i], 3))
    print("Band shares:", result.band_share[i].round(3))

    def report(batch):
        for time in batch.attack_times_s:
            print("Attack (s):", round(time, 3))

    stream = texture.Stream(rate, outputs="attack_frames", on_frames=report)
    for start in range(0, len(x), 480):
        stream.push(x[start:start+480])
    stream.finish()


if __name__ == "__main__":
    main()
