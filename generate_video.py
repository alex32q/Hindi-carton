import os, time
from pathlib import Path
from urllib.parse import urlparse
import requests

API_KEY = os.getenv("AGNES_API_KEY")
if not API_KEY:
    raise SystemExit("Missing AGNES_API_KEY GitHub Actions secret.")

BASE = "https://apihub.agnes-ai.com"
MODEL = "agnes-video-2.5-flash"
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

title = os.getenv("STORY_TITLE", "Hanuman Ji: Apni Shakti Yaad Aana")
prompt = os.getenv("VIDEO_PROMPT", "").strip() or (
    "Direct text-to-video, one continuous cinematic shot, vertical 9:16. A respectful, "
    "photorealistic Indian epic-film depiction of Lord Hanuman on a rocky mountain ridge "
    "at sunrise. Hanuman visibly turns, takes several deliberate steps, and raises his gada. "
    "His red dhoti, sacred ornaments and hair move naturally in the wind; clouds drift and "
    "birds cross the distant sky. The camera tracks sideways with the moving character; "
    "clear continuous body and environmental motion, not a still image and not a zoom-only shot. "
    "Detailed natural lighting, devotional and dignified. No text, subtitles, logos, watermark, "
    "or modern objects."
)

# Video 2.5 Flash supports text mode, 720P, and 4-12 second clips.
payload = {
    "model": MODEL,
    "prompt": prompt,
    "mode": "text",
    "seconds": "5",
    "size": "720P",
    "aspect_ratio": "9:16",
    "n": 1
}

session = requests.Session()
session.headers.update(HEADERS)
print(f"Submitting direct text-to-video request using {MODEL}...", flush=True)
# Agnes may temporarily reject submissions when its shared video queue is full.
# Queue-full responses are admission rejections (no video_id/job is created), so
# retry serially with a bounded exponential backoff rather than failing instantly.
retry_delays = [30, 60, 120, 240, 300]
for attempt in range(len(retry_delays) + 1):
    r = session.post(f"{BASE}/v1/videos", json=payload, timeout=(20, 180))
    if r.ok:
        break
    try:
        error_data = r.json()
    except ValueError:
        error_data = {}
    error_code = str(error_data.get("code", "")).lower()
    is_queue_full = r.status_code == 503 and error_code == "video_queue_full"
    if is_queue_full and attempt < len(retry_delays):
        wait = retry_delays[attempt]
        print(
            f"Agnes queue is full (attempt {attempt + 1}/{len(retry_delays) + 1}); "
            f"retrying in {wait} seconds...",
            flush=True
        )
        time.sleep(wait)
        continue
    raise SystemExit(f"Agnes submit failed HTTP {r.status_code}: {r.text[:1500]}")

data = r.json()
video_id = data.get("video_id") or data.get("id") or data.get("task_id")
if not video_id and isinstance(data.get("data"), dict):
    video_id = data["data"].get("video_id") or data["data"].get("id") or data["data"].get("task_id")
if not video_id:
    raise SystemExit(f"Agnes accepted response but no video ID was found: {data}")
print(f"Video job accepted: {video_id}", flush=True)

deadline = time.time() + 25 * 60
result = {}
while time.time() < deadline:
    q = session.get(
        f"{BASE}/agnesapi",
        params={"video_id": video_id, "model_name": MODEL},
        timeout=60
    )
    if not q.ok:
        print(f"Polling HTTP {q.status_code}; retrying in 20 seconds...", flush=True)
        time.sleep(20)
        continue
    result = q.json()
    status = str(result.get("status", "")).lower()
    print(f"Status: {status} | progress: {result.get('progress', '')}", flush=True)
    if status in ("completed", "succeeded", "success"):
        break
    if status in ("failed", "error"):
        raise SystemExit(f"Video generation failed: {result.get('error', result)}")
    time.sleep(20)
else:
    raise SystemExit("Timed out waiting for Agnes video. Check the Agnes console/job status.")

video_url = result.get("url") or result.get("video_url")
if not video_url and isinstance(result.get("data"), dict):
    video_url = result["data"].get("url") or result["data"].get("video_url")
if not video_url:
    raise SystemExit(f"Completed job did not include a video URL: {result}")

parsed = urlparse(video_url)
if parsed.scheme != "https" or not parsed.netloc:
    raise SystemExit("Agnes returned a non-HTTPS or invalid video URL; refusing download.")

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
