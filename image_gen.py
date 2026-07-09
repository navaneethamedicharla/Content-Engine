"""
image_gen.py – Hero image generation using Pollinations.ai (free, FLUX-powered).
Uses the LLM to craft a rich visual prompt before calling FLUX.
Returns (image_bytes, b64_string).
"""

import base64
import time
import urllib.parse
import requests

from config import TONE_IMAGE_STYLE
from utils import call_llm

MAX_RETRIES = 3
RETRY_DELAY = 2


def build_image_prompt(product: str, tagline: str, tone: str) -> str:
    """Use the LLM to generate a rich, detailed visual prompt for FLUX."""
    style = TONE_IMAGE_STYLE.get(tone, TONE_IMAGE_STYLE["Modern"])

    system = (
        "You are an expert at writing text-to-image prompts for FLUX, a photorealistic AI image model.\n"
        "Write a single detailed visual prompt for a professional marketing hero image.\n"
        "Rules:\n"
        "- Describe exactly what should be IN the image: the product, its surroundings, colors, textures, environment\n"
        "- Be specific and visual — describe what the camera sees\n"
        f"- Style: {style['style']}, Lighting: {style['lighting']}, Mood: {style['mood']}\n"
        "- Max 80 words\n"
        "- Do NOT include any text, logos, or watermarks in the image\n"
        "- Return ONLY the prompt, no explanation"
    )
    user = (
        f"Product: {product}\n"
        f"Campaign tagline: {tagline}\n"
        f"Brand tone: {tone}\n\n"
        "Write the FLUX image prompt."
    )
    return call_llm(system, user).strip()


def generate_hero_image(product: str, tagline: str, tone: str) -> tuple[bytes, str]:
    """
    Generate a hero image via Pollinations.ai (free, FLUX-powered, no API key needed).

    Returns:
        (image_bytes, b64_string)
        - image_bytes: raw image bytes for st.image()
        - b64_string:  base64 string for video_gen
    """
    prompt = build_image_prompt(product, tagline, tone)
    encoded_prompt = urllib.parse.quote(prompt)
    url = (
        f"https://image.pollinations.ai/prompt/{encoded_prompt}"
        "?width=1024&height=1024&nologo=true&enhance=true&model=flux"
    )

    last_error: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(url, timeout=90)
            resp.raise_for_status()
            img_bytes = resp.content
            if len(img_bytes) < 1000:
                raise ValueError(f"Response too small ({len(img_bytes)} bytes) — likely an error page")
            b64 = base64.b64encode(img_bytes).decode("utf-8")
            return img_bytes, b64
        except Exception as e:
            last_error = e
            time.sleep(RETRY_DELAY * attempt)

    raise RuntimeError(f"Image generation failed after {MAX_RETRIES} retries: {last_error}")
