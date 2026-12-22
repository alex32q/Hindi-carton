import os, time, sys
from pathlib import Path
import requests

API_KEY = os.getenv("AGNES_API_KEY")
if not API_KEY:
    raise SystemExit("Missing AGNES_API_KEY GitHub Actions secret.")

BASE = "https://apihub.agnes-ai.com"
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
title = os.getenv("STORY_TITLE", "Hanuman Ji: Apni Shakti Yaad Aana")
prompt = os.getenv("VIDEO_PROMPT", "").strip() or (
    "A cinematic photorealistic Hindu mythological scene: Lord Hanuman stands on a rocky "
    "mountain ridge at sunrise. He turns his head toward the horizon, takes a few deliberate "
    "steps, raises his gada with natural body movement. His red dhoti and ornaments move in "
    "the wind, clouds drift and birds fly behind him. Continuous visible character and environment "
    "motion, dynamic cinematic camera tracking without zoom-only movement. Respectful devotional "
    "portrayal, realistic Indian epic film aesthetic, detailed natural lighting. No text, no logos, "
    "no watermark, no modern objects."
)
payload = {
    "model": "agnes-video-v2.0",
    "prompt": prompt,
    "width": 480,
    "height": 854,
    "num_frames": 121,
    "frame_rate": 24
}
print("Submitting direct text-to-video request...", flush=True)
r = requests.post(f"{BASE}/v1/videos", headers=HEADERS, json=payload, timeout=(20, 120))
if not r.ok:
    raise SystemExit(f"Agnes submit failed HTTP {r.status_code}: {r.text[:1200]}")
data = r.json()
video_id = data.get("video_id") or data.get("task_id") or data.get("id")
if not video_id:
    raise SystemExit(f"No video_id in API response: {data}")
print(f"Video job accepted: {video_id}", flush=True)

deadline = time.time() + 25 * 60
result = {}
while time.time() < deadline:
    q = requests.get(f"{BASE}/agnesapi", params={"video_id": video_id}, headers=HEADERS, timeout=45)
    if not q.ok:
        print(f"Polling HTTP {q.status_code}; retrying...", flush=True)
        time.sleep(30)
        continue
    result = q.json()
    status = str(result.get("status", "")).lower()
    progress = result.get("progress", "")
    print(f"Status: {status} | progress: {progress}", flush=True)
    if status == "completed":
        break
    if status == "failed":
        raise SystemExit(f"Video generation failed: {result.get('error', result)}")
    time.sleep(30)
else:
    raise SystemExit("Timed out waiting for video. Check Agnes console/job status.")

video_url = result.get("video_url") or result.get("url")
if not video_url and isinstance(result.get("data"), dict):
    video_url = result["data"].get("video_url") or result["data"].get("url")
if not video_url:
    raise SystemExit(f"Completed job did not include a video URL: {result}")

Path("output").mkdir(exist_ok=True)
out = Path("output/mythological_short.mp4")
with requests.get(video_url, stream=True, timeout=(30, 180)) as resp:
    resp.raise_for_status()
    with out.open("wb") as f:
        for chunk in resp.iter_content(1024 * 1024):
            if chunk:
                f.write(chunk)
if out.stat().st_size < 100_000:
    raise SystemExit("Downloaded file is unexpectedly small; refusing to publish artifact.")
Path("output/title.txt").write_text(title, encoding="utf-8")
print(f"Saved: {out} ({out.stat().st_size} bytes)", flush=True)
