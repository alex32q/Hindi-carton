import os
import json
import subprocess
import sys
from pathlib import Path

import requests

API_KEY = os.getenv("PEXELS_API_KEY", "").strip()
if not API_KEY:
    raise SystemExit("PEXELS_API_KEY secret missing. Add it in GitHub Settings > Secrets and variables > Actions.")

OUT = Path("output")
WORK = Path("work")
OUT.mkdir(exist_ok=True)
WORK.mkdir(exist_ok=True)
BASE = "https://api.pexels.com/videos/search"
HEADERS = {"Authorization": API_KEY}
SESSION = requests.Session()

# Each narration line is paired with a scene-specific Pexels search.
SCENES = [
    {
        "voice": "Raat ke do baje, ek sunsaan railway station par achanak announcement hua... aakhri train platform par aa rahi hai.",
        "query": "empty railway station platform night fog"
    },
    {
        "voice": "Lekin hairani ki baat ye thi... us station par pichhle bees saal se koi train nahi aayi thi.",
        "query": "abandoned railway station overgrown empty"
    },
    {
        "voice": "Chowkidar ne door se headlights dekhi. Train dheere dheere platform par ruki, magar uske andar ek bhi musafir nahi tha.",
        "query": "train headlights railway tracks night"
    },
    {
        "voice": "Darwaza khula. Andar ki seat par ek purani ghadi rakhi thi... aur uski sui ulटी chal rahi thi.",
        "query": "old train carriage empty interior dark"
    },
    {
        "voice": "Tabhi loudspeaker phir bola: agla station... wahi jagah, jahan tum bees saal pehle gayab hue the.",
        "query": "railway tracks disappearing into fog night"
    },
]

def run(cmd):
    subprocess.run(cmd, check=True)

def probe_duration(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True).strip()
    return float(result)

def get_pexels_clip(query, used_ids):
    response = SESSION.get(
        BASE,
        headers=HEADERS,
        params={"query": query, "per_page": 12, "orientation": "portrait"},
        timeout=45,
    )
    response.raise_for_status()
    videos = response.json().get("videos", [])
    # Prefer portrait HD clips; allow landscape clips only as a fallback crop.
    candidates = []
    for video in videos:
        if video.get("id") in used_ids:
            continue
        files = [f for f in video.get("video_files", [])
                 if f.get("file_type") == "video/mp4" and f.get("link")]
        if not files:
            continue
        files.sort(
            key=lambda f: (
                1 if f.get("height", 0) > f.get("width", 0) else 0,
                min(f.get("width", 0), 1080),
                f.get("height", 0),
            ),
            reverse=True,
        )
        candidates.append((video, files[0]))
    if not candidates:
        raise RuntimeError(f"No usable Pexels video found for scene search: {query}")
    video, best = candidates[0]
    used_ids.add(video["id"])
    return video, best["link"]

def main():
    used_ids = set()
    clip_list = []
    voice_list = []
    caption_lines = []
    elapsed = 0.0

    for index, scene in enumerate(SCENES, start=1):
        print(f"Scene {index}/{len(SCENES)}: {scene['query']}", flush=True)
        video, clip_url = get_pexels_clip(scene["query"], used_ids)
        clip_path = WORK / f"scene_{index}.mp4"
        with SESSION.get(clip_url, stream=True, timeout=(30, 180)) as response:
            response.raise_for_status()
            with clip_path.open("wb") as handle:
                for chunk in response.iter_content(1024 * 1024):
                    if chunk:
                        handle.write(chunk)

        voice_path = WORK / f"voice_{index}.mp3"
        run([
            sys.executable, "-m", "edge_tts",
            "--voice", "hi-IN-MadhurNeural",
            "--rate", "+4%",
            "--text", scene["voice"],
            "--write-media", str(voice_path),
        ])
        duration = probe_duration(voice_path)
        # Build one vertical scene for exactly the duration of its narration.
        rendered = WORK / f"rendered_{index}.mp4"
        run([
            "ffmpeg", "-y", "-stream_loop", "-1", "-i", str(clip_path),
            "-t", f"{duration:.3f}",
            "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=24,eq=contrast=1.06:saturation=1.08",
            "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-pix_fmt", "yuv420p", str(rendered),
        ])
        clip_list.append(rendered)
        voice_list.append(voice_path)
        caption_lines.append({
            "start": elapsed,
            "end": elapsed + duration,
            "text": scene["voice"],
        })
        elapsed += duration
        print(f"Matched Pexels video ID {video['id']} | voice {duration:.1f}s", flush=True)

    # Join video scenes and Hindi narration in matching scene order.
    concat_file = WORK / "video_concat.txt"
    concat_file.write_text("".join(f"file '{p.resolve()}'\n" for p in clip_list), encoding="utf-8")
    silent_video = WORK / "silent.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
         "-c", "copy", str(silent_video)])

    voice_concat = WORK / "voice_concat.txt"
    voice_concat.write_text("".join(f"file '{p.resolve()}'\n" for p in voice_list), encoding="utf-8")
    narration = WORK / "narration.mp3"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(voice_concat),
         "-c:a", "libmp3lame", "-b:a", "160k", str(narration)])

    # Original synthesized low suspense drone; no commercial music is used.
    music = WORK / "suspense.wav"
    run([
        "ffmpeg", "-y", "-f", "lavfi", "-i",
        f"sine=frequency=48:sample_rate=44100:duration={elapsed:.2f}",
        "-af", "volume=0.10,lowpass=f=180",
        "-c:a", "pcm_s16le", str(music),
    ])

    final = OUT / "mystery_railway_station.mp4"
    run([
        "ffmpeg", "-y", "-i", str(silent_video), "-i", str(narration), "-i", str(music),
        "-filter_complex", "[1:a]volume=1.0[voice];[2:a]volume=0.22[music];[voice][music]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
        "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(final),
    ])

    # Keep a simple provenance log so clip sources can be reviewed.
    (OUT / "clip_sources.json").write_text(
        json.dumps({"provider": "Pexels", "story": "The Last Train at 2 AM",
                    "pexels_video_ids": sorted(used_ids),
                    "scene_searches": [s["query"] for s in SCENES]},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"SUCCESS: {final} ({final.stat().st_size} bytes)", flush=True)

if __name__ == "__main__":
    main()
