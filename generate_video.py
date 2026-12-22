import os
import re
import sys
from pathlib import Path
from magic_hour import Client

API_KEY = os.getenv("MAGIC_HOUR_API_KEY")
if not API_KEY:
    raise SystemExit("Missing MAGIC_HOUR_API_KEY. Add it in GitHub Settings > Secrets and variables > Actions.")

title = os.getenv("STORY_TITLE", "Hanuman Ji: Apni Shakti Yaad Aana")
prompt = os.getenv("VIDEO_PROMPT", "").strip() or (
    "Create a cinematic, photorealistic Hindu mythological film scene in vertical 9:16. "
    "Lord Hanuman, majestic and respectful, stands on a mountain at sunrise. "
    "He slowly turns toward the horizon, his red dhoti and sacred ornaments move naturally in the wind, "
    "his gada catches golden light, clouds drift behind him and birds cross the sky. "
    "Show clear continuous character and environmental motion, not a still image, not a zoom-only shot. "
    "Epic Indian mythological cinema, realistic textures, dramatic volumetric lighting, stable anatomy, "
    "no text, no watermark, no modern objects."
)

client = Client(token=API_KEY)
settings = dict(model="ltx-2.5", resolution="480p", end_seconds=10, audio=True)

quote = client.v1.estimate.video.list(tool="text-to-video", **settings)
print(f"Estimated credits: {quote.estimated_credits}", flush=True)

job = client.v1.text_to_video.create(
    **settings,
    name=title[:80],
    aspect_ratio="9:16",
    style={"prompt": prompt},
)
print(f"Project ID: {job.id}", flush=True)

result = client.v1.video_projects.check_result(
    id=job.id,
    wait_for_completion=True,
    download_outputs=True,
    download_directory="output",
    max_wait_seconds=900,
)
if result.status != "complete" or not result.downloaded_paths:
    raise SystemExit(f"Generation did not complete: {result.status}. {result.error or ''}")

Path("output").mkdir(exist_ok=True)
source = Path(result.downloaded_paths[0])
target = Path("output") / "mythological_short.mp4"
if source.resolve() != target.resolve():
    source.replace(target)
Path("output/title.txt").write_text(title, encoding="utf-8")
print(f"Saved video: {target}", flush=True)
print(f"Credits charged: {result.credits_charged}", flush=True)
