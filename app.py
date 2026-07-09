"""
app.py – Streamlit UI for the AI Content Engine.

Layout:
  Sidebar   → inputs (product, audience, tone) + Generate button
  Left col  → Tagline, Blog, Social Posts
  Right col → Hero Image, Promotional Video
"""

import streamlit as st
from config import TONES
from text_gen import generate_tagline, generate_blog, generate_social_posts
from image_gen import generate_hero_image
from video_gen import generate_video

st.set_page_config(
    page_title="AI Content Engine",
    page_icon="🚀",
    layout="wide",
)

# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.title("🚀 AI Content Engine")
    st.caption("Generate a full marketing campaign with AI.")
    st.divider()

    product  = st.text_input("Product Name",    placeholder="e.g. AquaPure Water Bottle")
    audience = st.text_input("Target Audience", placeholder="e.g. Health-conscious millennials")
    tone     = st.selectbox("Brand Tone", TONES)

    st.divider()
    generate_btn = st.button(
        "✨ Generate Campaign",
        type="primary",
        use_container_width=True,
        disabled=not (product.strip() and audience.strip()),
    )

# ── Main Page ─────────────────────────────────────────────────────────────────

st.header("📣 Campaign Output")

if not generate_btn:
    st.info("Fill in the sidebar and click **✨ Generate Campaign** to start.")
    st.stop()

# ── Run all generation steps ──────────────────────────────────────────────────
# All variables initialised to None so later steps never hit NameError.

tagline     = None
blog        = None
posts       = None
image_bytes = None
image_b64   = None
video_bytes = None

# Step 1 – Tagline
with st.spinner("Generating tagline…"):
    try:
        tagline = generate_tagline(product, audience, tone)
    except Exception as e:
        st.error(f"Tagline generation failed: {e}")
        st.stop()

# Step 2 – Blog
with st.spinner("Writing blog introduction…"):
    try:
        blog = generate_blog(product, audience, tone, tagline)
    except Exception as e:
        st.warning(f"Blog generation failed: {e}")

# Step 3 – Social posts
with st.spinner("Crafting social media posts…"):
    try:
        posts = generate_social_posts(product, audience, tone, tagline)
    except Exception as e:
        st.warning(f"Social posts generation failed: {e}")

# Step 4 – Hero image
with st.spinner("Generating hero image…"):
    try:
        image_bytes, image_b64 = generate_hero_image(product, tagline, tone)
    except Exception as e:
        st.warning(f"Image generation failed: {e}")

# Step 5 – Video (skipped if no image or no Runway key)
if image_b64:
    progress_bar = st.progress(0, text="Generating video…")
    try:
        data_uri    = f"data:image/png;base64,{image_b64}"
        video_bytes = generate_video(data_uri, product, tagline, progress_bar)
        progress_bar.empty()
    except Exception as e:
        progress_bar.empty()
        st.warning(f"Video generation failed: {e}")

# ── Render results ────────────────────────────────────────────────────────────

st.success("✅ Campaign generated!")
st.divider()

left, right = st.columns([1, 1], gap="large")

with left:
    # Tagline
    if tagline:
        st.subheader("🏷️ Campaign Tagline")
        st.markdown(f"### _{tagline}_")
        st.divider()

    # Blog
    if blog:
        st.subheader("📝 Blog Introduction")
        st.write(blog)
        st.caption(f"{len(blog.split())} words")
        st.divider()

    # Social posts
    if posts:
        st.subheader("📱 Social Media Posts")
        tw, ig, li = st.tabs(["🐦 Twitter", "📸 Instagram", "💼 LinkedIn"])
        with tw:
            st.write(posts.get("twitter", ""))
            st.caption(f"{len(posts.get('twitter', ''))} / 280 chars")
        with ig:
            st.write(posts.get("instagram", ""))
            st.caption(f"{len(posts.get('instagram', ''))} / 2200 chars")
        with li:
            st.write(posts.get("linkedin", ""))
            st.caption(f"{len(posts.get('linkedin', ''))} / 700 chars")

with right:
    # Hero image
    if image_bytes:
        st.subheader("🖼️ Hero Image")
        st.image(image_bytes, use_container_width=True)
        st.divider()
    else:
        st.info("Hero image not generated.")

    # Video
    if video_bytes:
        st.subheader("🎬 Promotional Video")
        st.video(video_bytes)
    elif image_b64:
        st.info("Video generation skipped or failed.")
