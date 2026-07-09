"""
video_gen.py – Promotional video generation using the OpenRouter Video API.

Flow:
  1. POST /api/v1/videos  → receive job_id + polling_url
  2. Poll polling_url until status == "completed"
  3. Download video bytes from unsigned_urls[0]
  4. Return raw video bytes for Streamlit st.video()
"""

import time
import requests

from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, VIDEO_MODEL

MOTION_PROMPT = (
    "Slow cinematic push in. "
    "Soft lighting shifts naturally. "
    "Very subtle camera motion. "
    "Background mostly static."
)
POLL_INTERVAL = 15   # seconds between polls
MAX_POLLS = 60       # max ~15 minutes
MAX_RETRIES = 3
RETRY_DELAY = 2


def _headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }


def generate_video(image_url: str, product: str, tagline: str, progress_bar=None) -> bytes:
    """
    Submit an image-to-video job to OpenRouter using Wan 2.6.
    Returns the video as raw bytes.
    """
    if not OPENROUTER_API_KEY:
        raise EnvironmentError("OPENROUTER_API_KEY is not set in .env")

    prompt = f"{MOTION_PROMPT} Product: {product}. Theme: {tagline}."

    # ── Submit ────────────────────────────────────────────────────────────────
    last_error: Exception | None = None
    job_id: str | None = None
    polling_url: str | None = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.post(
                f"{OPENROUTER_BASE_URL}/videos",
                headers=_headers(),
                json={
                    "model": VIDEO_MODEL,
                    "prompt": prompt,
                    "frame_images": [
                        {
                            "type": "image_url",
                            "image_url": {"url": image_url},
                            "frame_type": "first_frame",
                        }
                    ],
                    "aspect_ratio": "16:9",
                    "resolution": "720p",
                },
                timeout=30,
            )
            if resp.status_code == 401:
                raise PermissionError("Invalid OPENROUTER_API_KEY (401 Unauthorized)")
            resp.raise_for_status()
            data = resp.json()
            job_id = data["id"]
            polling_url = data["polling_url"]
            break
        except (requests.Timeout, requests.ConnectionError) as e:
            last_error = e
            time.sleep(RETRY_DELAY * attempt)

    if not job_id:
        raise RuntimeError(f"Failed to submit video job: {last_error}")

    # ── Poll ──────────────────────────────────────────────────────────────────
    for poll_count in range(MAX_POLLS):
        time.sleep(POLL_INTERVAL)

        # Update progress bar
        if progress_bar is not None:
            pct = min(int((poll_count / MAX_POLLS) * 100), 95)
            elapsed = (poll_count + 1) * POLL_INTERVAL
            progress_bar.progress(pct, text=f"⏳ Generating video... {elapsed}s elapsed (this takes 1–3 min)")

        poll = requests.get(polling_url, headers=_headers(), timeout=15)
        poll.raise_for_status()
        status_data = poll.json()
        status = status_data.get("status", "")

        if status == "completed":
            if progress_bar is not None:
                progress_bar.progress(100, text="✅ Video ready!")
            content_url = status_data["unsigned_urls"][0]
            video_resp = requests.get(content_url, headers=_headers(), timeout=60)
            video_resp.raise_for_status()
            return video_resp.content

        if status == "failed":
            raise RuntimeError(f"Video generation failed: {status_data.get('error', 'unknown')}")

    raise TimeoutError(f"Video generation timed out after {MAX_POLLS * POLL_INTERVAL}s")
