"""Render an animated, captioned, narrated horror story video.
usage: python3 make_video.py story.json outdir
outputs outdir/video.mp4 and outdir/thumbnail.jpg
"""
import os, sys, json, re, subprocess, math, collections
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

import cartoon
from cartoon import W, H, LOOP, FONT_BOLD
import voicefx

FPS = 12
SR = voicefx.SR
GAP = 0.55
INTRO = 3.0
OUTRO = 5.0
XFADE = 4  # frames


def log(*a):
    print(*a, flush=True)


# ---------------- music -----------------
def make_music(n):
    t = np.arange(n) / SR
    out = np.zeros(n, dtype=np.float32)
    chords = [[146.83, 174.61, 220.0], [116.54, 146.83, 174.61], [87.31, 130.81, 174.61], [98.0, 130.81, 164.81]]
    seg = 12.0
    step = int(SR * 30)
    for s in range(0, n, step):
        tt = t[s:s + step]
        buf = np.zeros(len(tt))
        idx = (tt // seg).astype(int)
        pos = (tt % seg) / seg
        env = np.sin(np.pi * pos) ** 1.5
        for ci, ch in enumerate(chords):
            mask = (idx % len(chords)) == ci
            if not mask.any():
                continue
            for f in ch:
                for h, g in ((1, 1.0), (2, 0.25), (0.5, 0.5)):
                    buf[mask] += g * np.sin(2 * np.pi * f * h * tt[mask] + 0.3 * np.sin(2 * np.pi * 0.11 * tt[mask]))
        buf *= env
        buf += 0.6 * np.sin(2 * np.pi * 55 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 23))
        out[s:s + step] = buf
    rng = np.random.default_rng(1)
    noise = rng.standard_normal(n).astype(np.float32)
    from scipy.signal import butter, lfilter
    b, a = butter(2, 400 / (SR / 2), "low")
    wind = lfilter(b, a, noise) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 17))
    out = out / (np.max(np.abs(out)) or 1) + 0.6 * wind / (np.max(np.abs(wind)) or 1)
    out = out / (np.max(np.abs(out)) or 1)
    return out.astype(np.float32)


# ---------------- captions -----------------
_fonts = {}


def F(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT_BOLD, size)
    return _fonts[size]


def chunk_text(text, maxw=9):
    words = text.split()
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or (len(cur) >= 4 and re.search(r"[.,!?;:]$", w)):
            chunks.append(" ".join(cur)); cur = []
    if cur:
        if chunks and len(cur) <= 2:
            chunks[-1] += " " + " ".join(cur)
        else:
            chunks.append(" ".join(cur))
    return chunks


def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        test = (cur + " " + w).strip()
        if d.textlength(test, font=font) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = test
    lines.append(cur)
    return lines


def caption_layer(text):
    img = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = F(44)
    lines = wrap(d, text, f, 1100)
    lh = 58
    y = 200 - 20 - lh * len(lines)
    pad = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pad)
    tw = max(d.textlength(l, font=f) for l in lines)
    pd.rounded_rectangle([(W - tw) / 2 - 24, y - 10, (W + tw) / 2 + 24, 200 - 12], 18, fill=(0, 0, 0, 120))
    img = Image.alpha_composite(pad, img); d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        x = (W - d.textlength(l, font=f)) / 2
        d.text((x, y + i * lh), l, font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    return img


# ---------------- title / end cards & thumbnail -----------------
def title_card(story, t):
    base = cartoon.render(story.get("thumbnail_visual", "eyes"), t).convert("RGBA")
    base = ImageEnhance.Brightness(base).enhance(0.55)
    d = ImageDraw.Draw(base)
    f = F(84)
    lines = wrap(d, story["title"].upper(), f, 1100)
    y = 360 - len(lines) * 50
    for i, l in enumerate(lines):
        d.text(((W - d.textlength(l, font=f)) / 2, y + i * 100), l, font=f, fill=(255, 220, 80), stroke_width=6, stroke_fill=(0, 0, 0))
    s = "an original horror story"
    d.text(((W - d.textlength(s, font=F(30))) / 2, y + len(lines) * 100 + 10), s, font=F(30), fill=(230, 230, 230), stroke_width=3, stroke_fill=(0, 0, 0))
    return base.convert("RGB")


def end_card(t):
    base = cartoon.render("eyes", t).convert("RGBA")
    d = ImageDraw.Draw(base)
    for i, (s, sz, col) in enumerate([("Thanks for listening.", 56, (255, 255, 255)), ("Subscribe for a new scary story every day", 34, (255, 220, 80))]):
        d.text(((W - d.textlength(s, font=F(sz))) / 2, 520 + i * 80), s, font=F(sz), fill=col, stroke_width=4, stroke_fill=(0, 0, 0))
    return base.convert("RGB")


def thumbnail(story, path):
    vis = story.get("thumbnail_visual", "eyes")
    img = cartoon.render(vis, 1.7, {"door_number": next((s.get("door_number") for s in story["scenes"] if s.get("door_number")), None)}).convert("RGBA")
    img = img.resize((int(W * 1.5), int(H * 1.5))).crop((0, 150, W, 150 + H))
    img = ImageEnhance.Contrast(img).enhance(1.25)
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x in range(W):
        a = int(max(0, 200 * (1 - x / (W * 0.75))))
        sd.line([x, 0, x, H], fill=(0, 0, 0, a))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    text = story["thumbnail_text"].upper()
    size = 150
    while True:
        f = F(size)
        lines = wrap(d, text, f, 760)
        if len(lines) <= 3 and size * 1.05 * len(lines) < 600 or size < 70:
            break
        size -= 8
    y = (H - len(lines) * size * 1.05) / 2
    for i, l in enumerate(lines):
        col = (255, 215, 40) if i == len(lines) - 1 else (255, 255, 255)
        d.text((50, y + i * size * 1.05 - size * 0.12), l, font=f, fill=col, stroke_width=12, stroke_fill=(0, 0, 0))
    d.rounded_rectangle([40, 30, 40 + d.textlength("DR HORROR STORY", font=F(30)) + 30, 82], 10, fill=(170, 20, 20))
    d.text((55, 36), "DR HORROR STORY", font=F(30), fill=(255, 255, 255))
    img.convert("RGB").save(path, quality=90)


# ---------------- main -----------------
def main(story_path, outdir):
    story = json.load(open(story_path))
    os.makedirs(outdir, exist_ok=True)
    wavdir = os.path.join(outdir, "wav")
    log("narration...")
    voicefx.synth_all(story_path, wavdir)

    # audio timeline
    segs, timeline = [], []
    cur = INTRO
    for i, sc in enumerate(story["scenes"]):
        a, sr = sf.read(os.path.join(wavdir, f"s{i:03d}.wav"), dtype="float32")
        if a.ndim > 1:
            a = a.mean(1)
        dur = len(a) / SR
        timeline.append((cur, cur + dur + GAP, dur))
        segs.append((cur, a))
        cur += dur + GAP
    total = cur + OUTRO
    n = int(total * SR) + SR
    voice = np.zeros(n, dtype=np.float32)
    for st, a in segs:
        s = int(st * SR); voice[s:s + len(a)] += a
    log(f"total {total/60:.1f} min; music...")
    music = make_music(n)
    fade = np.ones(n, dtype=np.float32)
    k = int(2 * SR); fade[:k] = np.linspace(0, 1, k); fade[-int(4 * SR):] = np.linspace(1, 0, int(4 * SR))
    mix = voice * 0.92 + music * 0.075 * fade
    mix = mix / max(1.0, float(np.max(np.abs(mix))) / 0.97)
    apath = os.path.join(outdir, "audio.wav")
    sf.write(apath, mix, SR)

    thumbnail(story, os.path.join(outdir, "thumbnail.jpg"))

    # video
    vpath = os.path.join(outdir, "video.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", apath, "-c:v", "libx264", "-preset", "veryfast", "-tune", "animation", "-crf", "27", "-g", "120",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-ac", "1", "-shortest", "-movflags", "+faststart", vpath + ".part.mp4"]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nloop = int(LOOP * FPS)
    loops = collections.OrderedDict()

    def loop_frames(vis, num):
        key = (vis, num)
        if key in loops:
            loops.move_to_end(key); return loops[key]
        fr = [cartoon.render(vis, i / FPS, {"door_number": num}) for i in range(nloop)]
        loops[key] = fr
        while len(loops) > 5:
            loops.popitem(last=False)
        return fr

    frame_i = 0
    prev = None
    nintro = int(INTRO * FPS)
    for i in range(nintro):
        im = title_card(story, i / FPS) if i % 3 == 0 else im
        ff.stdin.write(im.tobytes()); frame_i += 1
    prev = im
    for si, sc in enumerate(story["scenes"]):
        st, en, dur = timeline[si]
        fr = loop_frames(sc.get("visual", "eyes"), sc.get("door_number"))
        chunks = chunk_text(sc["text"])
        lens = [len(c) + 6 for c in chunks]
        bounds, acc = [], st
        for L in lens:
            acc += dur * L / sum(lens); bounds.append(acc)
        caps = [caption_layer(c) for c in chunks]
        n_end = int(round(en * FPS))
        j = 0
        start_frame = frame_i
        while frame_i < n_end:
            tt = frame_i / FPS
            base = fr[frame_i % nloop]
            ci = 0
            while ci < len(bounds) - 1 and tt >= bounds[ci]:
                ci += 1
            im = base.copy()
            k = frame_i - start_frame
            if k < XFADE and prev is not None:
                im = Image.blend(prev, im, (k + 1) / (XFADE + 1))
            if tt < st + dur + 0.25:
                im.paste(caps[ci], (0, H - 200), caps[ci])
            ff.stdin.write(im.tobytes())
            frame_i += 1
        prev = fr[(frame_i - 1) % nloop]
        if si % 10 == 0:
            log(f"scene {si+1}/{len(story['scenes'])} t={frame_i/FPS/60:.1f}min")
    n_total = int(total * FPS)
    while frame_i < n_total:
        if (frame_i % 3 == 0) or frame_i == int((total - OUTRO) * FPS):
            ec = end_card(frame_i / FPS)
        ff.stdin.write(ec.tobytes()); frame_i += 1
    ff.stdin.close(); ff.wait()
    if ff.returncode != 0:
        raise SystemExit("ffmpeg failed")
    os.replace(vpath + ".part.mp4", vpath)
    log("DONE", vpath)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
