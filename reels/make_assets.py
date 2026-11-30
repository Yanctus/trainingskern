#!/usr/bin/env python3
"""Holt Pinsel-Transition und Logo-Outro einmalig aus einem vorhandenen Reel.
Aufruf: python3 make_assets.py [src/jaeger.mp4]
Die Zeiten unten gelten fuer das Balljaeger-Reel (720x1280)."""
import io, pathlib, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

root = pathlib.Path(__file__).parent
src = sys.argv[1] if len(sys.argv) > 1 else str(root / "src" / "jaeger.mp4")
INK_REF, INK_START, INK_FRAMES = 26.98, 27.08, 9      # Bild davor, erster Pinselstrich, Bilder bis ganz schwarz
OUTRO_START = 60.87                                    # ab hier laeuft das Comic-Outro bis zum Ende

def frame(t):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                         capture_output=True, check=True).stdout
    return np.asarray(Image.open(io.BytesIO(png)).convert("L"), dtype=np.float32)

ref = frame(INK_REF)
out = root / "assets" / "ink"
out.mkdir(parents=True, exist_ok=True)
for old in out.glob("*.png"):
    old.unlink()
trust = (ref >= 12).astype(np.float32)                 # nur dort ist "dunkler geworden" messbar
blur = lambda a, r: np.asarray(Image.fromarray((a * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), dtype=np.float32) / 255
for i in range(INK_FRAMES):
    f = frame(INK_START + i / 30)
    a = ((1 - (f + 2) / (ref + 2) - 0.25) / 0.45).clip(0, 1) * trust
    filled = blur(a, 5) / np.maximum(blur(trust, 5), 0.05)          # dunkle Stellen aus der Umgebung auffuellen
    a = np.where(trust > 0, a, filled.clip(0, 1))
    a = blur(a, 0.8)
    if i == INK_FRAMES - 1:
        a[:] = 1                                                    # letztes Bild deckt ganz
    rgba = np.zeros(a.shape + (4,), dtype=np.uint8)
    rgba[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(out / f"ink_{i:02d}.png", optimize=True)
print("Transition:", INK_FRAMES, "Bilder")

subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(OUTRO_START), "-i", src, "-c:v", "libx264", "-crf", "15", "-preset", "slow",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(root / "assets" / "outro.mp4")], check=True)
print("Outro:", subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(root / "assets" / "outro.mp4")],
                               capture_output=True, text=True).stdout.strip(), "s")
