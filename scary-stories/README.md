# Scary story video pipeline

Setup (in one dir with these files):

    pip install --break-system-packages -q kokoro-onnx soundfile scipy
    curl -sSL -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
    curl -sSL -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin

Render: `python3 make_video.py story.json out` -> out/video.mp4, out/thumbnail.jpg (TTS runs first; for speed, a second
`TTS_REVERSE=1 python3 voicefx.py story.json out/wav` can run in parallel beforehand).
Host: `bash host_upload.sh out/video.mp4 out/thumbnail.jpg` -> prints VIDEO_URL / THUMB_URL.
Story JSON schema: see stories/*.json. Narrator "A" (deep warm male) / "D" (calm female).
