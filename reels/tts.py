#!/usr/bin/env python3
"""Erzeugt pro Video eine Sprachaufnahme mit ElevenLabs inkl. Zeitstempeln.
Aufruf: python3 tts.py [video-id ...]   (ohne IDs: alle, bereits vorhandene werden uebersprungen)
Der API-Key kommt aus ELEVENLABS_API_KEY."""
import base64, json, os, subprocess, sys, pathlib

root = pathlib.Path(__file__).parent
cfg = json.loads((root / "videos.json").read_text(encoding="utf-8"))
voice = cfg["voice"]
only = set(sys.argv[1:])
key = os.environ.get("ELEVENLABS_API_KEY", "dummy")

def voice_end(mp3):
    """Zeitpunkt, an dem das letzte Wort ausklingt (ohne nachlaufende Atmer)."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", "22050", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    hop = 441
    db = [10 * np.log10(np.mean(a[i:i + hop] ** 2) + 1e-12) for i in range(0, len(a) - hop, hop)]
    loud = [i for i, x in enumerate(db) if x > -32]
    return round((loud[-1] + 1) * hop / 22050 + 0.04, 3)

jobs = list(cfg["videos"])
if "teaser" in cfg:
    jobs.append({"id": "teaser", "segments": [{"say": cfg["teaser"]["say"]}]})

for v in jobs:
    if only and v["id"] not in only:
        continue
    out_json = root / "audio" / f"{v['id']}.json"
    if out_json.exists() and not only:
        print("vorhanden:", v["id"]); continue
    parts = [s["say"] for s in v["segments"]]
    text = " ".join(parts)
    body = {"text": text, "model_id": voice["model_id"], "voice_settings": voice["voice_settings"]}
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice['voice_id']}/with-timestamps?output_format=mp3_44100_128"
    r = subprocess.run(["curl", "-sS", "-m", "120", "-X", "POST", url, "-H", f"xi-api-key: {key}",
                        "-H", "Content-Type: application/json", "--data-binary", json.dumps(body)],
                       capture_output=True, check=True)
    data = json.loads(r.stdout)
    if "audio_base64" not in data:
        sys.exit(f"Fehler bei {v['id']}: {r.stdout[:400]!r}")
    (root / "audio" / f"{v['id']}.mp3").write_bytes(base64.b64decode(data["audio_base64"]))
    al = data["alignment"]
    starts, ends = al["character_start_times_seconds"], al["character_end_times_seconds"]
    segs, pos = [], 0
    for p in parts:
        segs.append({"start": starts[pos], "end": ends[pos + len(p) - 1]})
        pos += len(p) + 1
    out_json.write_text(json.dumps({"text": text, "chars": len(text), "segments": segs, "end": ends[-1], "char_starts": starts}, indent=1), encoding="utf-8")
    print(v["id"], len(text), "Zeichen,", round(ends[-1], 2), "s", [round(s["start"], 2) for s in segs])


# vorhandene Aufnahmen um das Sprechende ergaenzen (kostet keine Zeichen)
for j in sorted((root / "audio").glob("*.json")):
    d = json.loads(j.read_text(encoding="utf-8"))
    if "voice_end" not in d or only:
        d["voice_end"] = voice_end(j.with_suffix(".mp3"))
        j.write_text(json.dumps(d, indent=1), encoding="utf-8")
