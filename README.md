# 🚀 AI Content Engine

A Streamlit application that generates a complete marketing campaign from three simple inputs using chained AI calls.

## What It Generates

| Asset | API Used |
|---|---|
| Campaign Tagline | OpenRouter LLM (few-shot) |
| 200-word Blog Introduction | OpenRouter LLM |
| Social Posts (Twitter, Instagram, LinkedIn) | OpenRouter LLM |
| Hero Image | OpenAI gpt-image-1 |
| Promotional Video (5–8s) | Runway Gen-3 |

## Project Structure

```
AI-content-engine/
├── app.py            # Streamlit UI
├── config.py         # API keys + constants
├── text_gen.py       # Tagline, blog, social post generation
├── image_gen.py      # Hero image generation
├── video_gen.py      # Promotional video generation
├── utils.py          # LLM caller + JSON parser with retry
├── requirements.txt
├── .env.example
└── assets/
```

## Installation

```bash
cd C:\projects\AI-content-engine
pip install -r requirements.txt
```

## Environment Variables

Copy `.env.example` to `.env` and fill in your API keys:

```
OPENROUTER_API_KEY=   # https://openrouter.ai
GPT_IMAGE_API_KEY=    # https://platform.openai.com (needs gpt-image-1 access)
RUNWAY_API_KEY=       # https://app.runwayml.com
```

## How to Run

```bash
streamlit run app.py
```

## API Setup

### OpenRouter
1. Sign up at [openrouter.ai](https://openrouter.ai)
2. Go to Keys → Create Key
3. Free models available — use `openai/gpt-4o-mini` or any `:free` model

### OpenAI (Image)
1. Sign up at [platform.openai.com](https://platform.openai.com)
2. Create an API key
3. Requires access to `gpt-image-1` (may require paid tier)

### Runway
1. Sign up at [app.runwayml.com](https://app.runwayml.com)
2. Go to Account → API Keys → Create

## Example Usage

**Inputs:**
- Product Name: `AquaPure Water Bottle`
- Target Audience: `Health-conscious millennials`
- Brand Tone: `Eco`

**Outputs:**
- Tagline: *"Pure water, pure planet, pure you."*
- Blog intro referencing the tagline
- Twitter, Instagram, LinkedIn posts
- Hero image in watercolor style
- 5-second cinematic push-in video

## Troubleshooting

| Error | Fix |
|---|---|
| `OPENROUTER_API_KEY is not set` | Create `.env` with your key |
| `402 Payment Required` | Add credits or switch to a `:free` model in `config.py` |
| `404 Not Found` (image) | Verify your OpenAI key has `gpt-image-1` access |
| `401 Unauthorized` (video) | Check your Runway API key |
| Video times out | Runway can take 1–3 min; increase `MAX_POLLS` in `video_gen.py` |
