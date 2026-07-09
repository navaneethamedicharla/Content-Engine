"""
config.py – Loads and exposes all API keys and constants.
"""

import os
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
OPENAI_API_KEY: str     = os.getenv("OPENAI_API_KEY", "")
RUNWAY_API_KEY: str     = os.getenv("RUNWAY_API_KEY", "")

OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
OPENAI_BASE_URL: str     = "https://api.openai.com/v1"

# LLM models via OpenRouter — free models (verified available)
LLM_MODELS_FREE: list[str] = [
    "meta-llama/llama-3.3-70b-instruct:free",
    "nvidia/nemotron-3-super-120b-a12b:free",
    "google/gemma-4-31b-it:free",
]
LLM_MODEL: str = LLM_MODELS_FREE[0]

# Image: Pollinations.ai — free, FLUX-powered, no API key needed
IMAGE_MODEL: str = "flux"  # used as ?model= param in Pollinations URL

# Video: Wan 2.7 via OpenRouter (free)
VIDEO_MODEL: str = "alibaba/wan-2.7:free"

TONES = ["Premium", "Playful", "Eco", "Modern"]

# Few-shot examples per tone for tagline generation
TONE_EXAMPLES: dict[str, list[dict[str, str]]] = {
    "Premium": [
        {"product": "Apple", "tagline": "Think Different"},
        {"product": "Rolex", "tagline": "It doesn't just tell time. It tells history."},
    ],
    "Playful": [
        {"product": "Coca-Cola", "tagline": "Life tastes better together."},
        {"product": "Skittles", "tagline": "Taste the rainbow."},
    ],
    "Eco": [
        {"product": "Patagonia", "tagline": "Nature gives more."},
        {"product": "Seventh Generation", "tagline": "Clean for a reason."},
    ],
    "Modern": [
        {"product": "Tesla", "tagline": "The future, delivered."},
        {"product": "Notion", "tagline": "One tool for everything."},
    ],
}

# Image style config per tone
TONE_IMAGE_STYLE: dict[str, dict[str, str]] = {
    "Premium": {
        "style": "photorealistic",
        "lighting": "studio lighting",
        "mood": "luxury, high-end, sophisticated",
    },
    "Playful": {
        "style": "bright flat illustration",
        "lighting": "vibrant natural light",
        "mood": "fun, energetic, cheerful",
    },
    "Eco": {
        "style": "watercolor painting",
        "lighting": "soft natural daylight",
        "mood": "organic, sustainable, earthy tones",
    },
    "Modern": {
        "style": "minimalistic clean design",
        "lighting": "soft diffused lighting",
        "mood": "simple, sleek, contemporary",
    },
}
