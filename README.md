# Hindi-carton — Mythological Shorts

This first test workflow requests **direct text-to-video** from Agnes AI. It does not use image-to-video, stock footage, or still-image zooms.

## One-time setup

1. Create a free Agnes AI account and generate an API key in its console.
2. In this repository open **Settings → Secrets and variables → Actions**.
3. Add a repository secret named exactly `AGNES_API_KEY` and paste the key as its value.
4. Open **Actions → Generate Mythological Short → Run workflow**.

## Run

The first test creates one short portrait clip using the Agnes `agnes-video-v2.0` model. The resulting MP4 is saved as a GitHub Actions artifact for 7 days.

## Important

- Free access, model availability, request limits and quotas are controlled by Agnes and can change. This workflow does not guarantee unlimited generations.
- This is a direct text-to-video test clip, not yet a complete multi-scene narrated story or automatic YouTube upload.
- Never put your API key in code, issues, screenshots or chat.
