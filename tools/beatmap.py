#!/usr/bin/env python3
"""Bake a beat map for the background track so the page can pulse in time
without Web Audio (which goes silent on file:// and costs CPU on phones).

    python3 tools/beatmap.py assets/audio/theme.mp3 > assets/audio/beatmap.js

Needs ffmpeg and numpy. Re-run whenever the track changes."""
import base64, subprocess, sys
import numpy as np

FPS, SR, WIN = 30, 22050, 2048
HOP = SR // FPS  # 735 samples -> one envelope value per 1/30 s

def envelopes(path):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    x = np.frombuffer(pcm, dtype=np.float32)
    n = 1 + (len(x) - WIN) // HOP
    frames = np.lib.stride_tricks.sliding_window_view(x, WIN)[::HOP][:n] * np.hanning(WIN)
    mag = np.abs(np.fft.rfft(frames, axis=1))
    hz = np.fft.rfftfreq(WIN, 1 / SR)
    low = mag[:, (hz >= 30) & (hz <= 150)].sum(axis=1)   # kick / bass band
    level = np.sqrt((frames ** 2).mean(axis=1))          # overall loudness

    # kick = how far the bass jumps above its own recent average, with a fast
    # attack and slow release so a visual driven by it reads as a "thump".
    avg = np.convolve(low, np.ones(FPS) / FPS, mode="same")
    hit = np.clip(low - 1.15 * avg, 0, None)
    hit /= np.percentile(hit, 99.5) or 1
    kick = np.zeros(n)
    for i in range(n):
        kick[i] = max(min(hit[i], 1), (kick[i - 1] if i else 0) * 0.80)

    level = np.convolve(level, np.ones(FPS // 2) / (FPS // 2), mode="same")
    level /= np.percentile(level, 99.5) or 1
    return kick, np.clip(level, 0, 1)

def b64(a):
    return base64.b64encode((a * 255).round().astype(np.uint8).tobytes()).decode()

if __name__ == "__main__":
    kick, level = envelopes(sys.argv[1])
    assert len(kick) == len(level) > FPS and 0 <= kick.min() and kick.max() <= 1
    if "--summary" in sys.argv:  # human-readable check of what was detected
        peaks = [i for i in range(1, len(kick) - 1) if kick[i] > 0.5 and kick[i] >= kick[i - 1] and kick[i] > kick[i + 1]]
        gaps = np.diff(peaks) / FPS
        print(f"frames={len(kick)} dur={len(kick)/FPS:.1f}s peaks={len(peaks)} median_gap={np.median(gaps):.3f}s", file=sys.stderr)
        print("first peaks (s):", [round(p / FPS, 2) for p in peaks[:24]], file=sys.stderr)
        for s in range(0, len(kick), FPS * 10):
            print(f"{s//FPS:4d}s level={level[s:s+FPS*10].mean():.2f} kick={kick[s:s+FPS*10].mean():.2f}", file=sys.stderr)
    print(f'window.BEATMAP={{fps:{FPS},kick:"{b64(kick)}",level:"{b64(level)}"}};')
