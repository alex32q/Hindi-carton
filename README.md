# Hindi-carton — Mythological Shorts

This repository generates a **real text-to-video clip** through the Magic Hour API. It does not use image-to-video, stock footage, or still-image zooms.

## One-time setup

1. Create a free Magic Hour account: https://magichour.ai/
2. Open the Developer Hub and create an API key.
3. In this GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
4. Set the secret name to `MAGIC_HOUR_API_KEY` and paste the key as its value.
5. Open **Actions → Generate Mythological Short → Run workflow**.

## Run

Enter a story title. Leave the prompt blank to use the built-in Hanuman scene, or provide a custom scene prompt. The workflow generates one 10-second vertical 480p text-to-video clip and uploads the MP4 as an Actions artifact.

## Important limits

- The API's free tier is credit-limited; it is not unlimited.
- On the free tier, LTX 2.5 is limited to 480p and up to 10 seconds per request. Check the estimate and your account balance before generation.
- A GitHub workflow cannot use a Google AI Pro / Flow subscription as an API key.
- This first version creates a video clip only. It does not automatically publish to YouTube or claim to generate a complete narrated story.
