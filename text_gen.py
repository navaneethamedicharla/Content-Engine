"""
text_gen.py – LLM-powered text generation for the AI Content Engine.

Functions:
  generate_tagline(product, audience, tone) -> str
  generate_blog(product, audience, tone, tagline) -> str
  generate_social_posts(product, audience, tone, tagline) -> dict
"""

from config import TONE_EXAMPLES
from utils import call_llm, parse_json

# ── Tagline ───────────────────────────────────────────────────────────────────

def generate_tagline(product: str, audience: str, tone: str) -> str:
    """Generate a single campaign tagline using few-shot prompting."""
    examples = TONE_EXAMPLES.get(tone, [])
    few_shot = "\n".join(
        f'Product: {ex["product"]}\nTagline: {ex["tagline"]}' for ex in examples
    )

    system = (
        "You are an award-winning creative director.\n"
        "Generate exactly ONE memorable campaign tagline.\n"
        "Requirements:\n"
        "- Maximum 10 words\n"
        "- No hashtags\n"
        "- No emojis\n"
        f"- Match the {tone} brand tone.\n\n"
        "Here are examples of great taglines for this tone:\n"
        f"{few_shot}"
    )
    user = (
        f"Product: {product}\n"
        f"Target Audience: {audience}\n"
        f"Tone: {tone}\n\n"
        "Return ONLY the tagline. No quotes, no explanation."
    )
    return call_llm(system, user).strip('"').strip()


# ── Blog Intro ────────────────────────────────────────────────────────────────

def generate_blog(product: str, audience: str, tone: str, tagline: str) -> str:
    """Generate a 200-word blog introduction that naturally includes the tagline."""
    system = (
        "You are a senior content strategist.\n"
        "Write a compelling blog introduction.\n"
        "Requirements:\n"
        "- Maximum 150 words\n"
        f'- Naturally include the tagline: "{tagline}"\n'
        f"- Match the {tone} brand tone\n"
        "- Professional formatting, no headers\n"
        "- Engaging opening hook"
    )
    user = (
        f"Product: {product}\n"
        f"Target Audience: {audience}\n"
        f"Brand Tone: {tone}\n"
        f"Campaign Tagline: {tagline}\n\n"
        "Write ONLY the blog introduction. No title, no extra commentary."
    )
    return call_llm(system, user)


# ── Social Posts ──────────────────────────────────────────────────────────────

def generate_social_posts(
    product: str, audience: str, tone: str, tagline: str
) -> dict[str, str]:
    """
    Generate platform-specific social posts.
    Returns: {"twitter": "...", "instagram": "...", "linkedin": "..."}
    """
    system = (
        "You are a social media marketing expert.\n"
        "Generate social media posts for three platforms.\n"
        "Limits:\n"
        "- Twitter: max 280 characters\n"
        "- Instagram: max 2200 characters (include hashtags)\n"
        "- LinkedIn: max 700 characters (professional tone)\n"
        "Rules:\n"
        "- No markdown formatting\n"
        f"- Match the {tone} brand tone\n"
        '- Return ONLY valid JSON: {"twitter":"","instagram":"","linkedin":""}'
    )
    user = (
        f"Product: {product}\n"
        f"Target Audience: {audience}\n"
        f"Brand Tone: {tone}\n"
        f"Campaign Tagline: {tagline}"
    )
    raw = call_llm(system, user)
    return parse_json(raw)
