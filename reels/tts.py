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
