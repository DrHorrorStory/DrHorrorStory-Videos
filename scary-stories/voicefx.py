"""Narration: Kokoro TTS with two voice blends + light warmth/room effect."""
import os, json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter

SR = 24000
BLENDS = {
    "A": [("am_michael", 0.6), ("bm_george", 0.4)],   # deep warm male
    "D": [("af_heart", 0.55), ("bf_emma", 0.45)],     # calm female
}
SPEED = {"A": 0.92, "D": 0.94}


def voice_style(k, narrator):
    return sum(w * k.get_voice_style(v) for v, w in BLENDS[narrator])


def warm(x):
    # gentle low-shelf-ish warmth + soft room reverb
    b, a = butter(2, 180 / (SR / 2), "low")
    x = x + 0.25 * lfilter(b, a, x)
    rev = np.zeros(len(x) + int(0.25 * SR))
    for d, g in [(0.031, 0.18), (0.047, 0.12), (0.071, 0.08), (0.113, 0.05)]:
        n = int(d * SR)
        rev[n:n + len(x)] += g * x
    rev[:len(x)] += x
    rev = rev[:len(x) + int(0.05 * SR)]
    m = np.max(np.abs(rev)) or 1
    return (rev / m * 0.85).astype(np.float32)


def synth_all(story_path, outdir):
    from kokoro_onnx import Kokoro
    story = json.load(open(story_path))
    nar = story.get("narrator", "A")
    os.makedirs(outdir, exist_ok=True)
    k = Kokoro(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kokoro-v1.0.onnx"),
               os.path.join(os.path.dirname(os.path.abspath(__file__)), "voices-v1.0.bin"))
    style = voice_style(k, nar)
    order = list(enumerate(story["scenes"]))
    if os.environ.get("TTS_REVERSE"):
        order.reverse()
    for i, sc in order:
        p = os.path.join(outdir, f"s{i:03d}.wav")
        if os.path.exists(p):
            continue
        a, sr = k.create(sc["text"], voice=style, speed=SPEED[nar], lang="en-us")
        sf.write(p + f".{os.getpid()}.tmp.wav", warm(np.asarray(a, dtype=np.float32)), SR)
        os.replace(p + f".{os.getpid()}.tmp.wav", p)
        print(f"tts {i+1}/{len(story['scenes'])}", flush=True)


if __name__ == "__main__":
    synth_all(sys.argv[1], sys.argv[2])
