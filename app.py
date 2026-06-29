import streamlit as st
import google.generativeai as genai
import json
import os
from datetime import datetime
import random
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(
    page_title="AI Art Prompt Generator",
    page_icon="🎨",
    layout="wide"
)

st.title("🎨 AI Art Prompt Generator")
st.markdown("Generate stunning prompts for "
            "Midjourney, DALL-E and Stable Diffusion "
            "using Google Gemini.")
st.markdown("---")

# API Key
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except:
    api_key = st.sidebar.text_input(
        "Gemini API Key:",
        type="password",
        placeholder="Get free key at aistudio.google.com"
    )

HISTORY_FILE = "prompt_history.json"

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    return []

def save_history(data):
    with open(HISTORY_FILE, 'w') as f:
        json.dump(data, f, indent=2)

if 'history' not in st.session_state:
    st.session_state.history = load_history()

# Art styles, moods, etc.
ART_STYLES = [
    "Photorealistic", "Oil Painting",
    "Watercolor", "Digital Art",
    "Concept Art", "Anime/Manga",
    "Impressionist", "Surrealist",
    "Cyberpunk", "Fantasy Illustration",
    "Minimalist", "Art Nouveau",
    "Pencil Sketch", "Pixel Art",
    "Low Poly", "Cinematic"
]

MOODS = [
    "Dramatic", "Serene", "Mysterious",
    "Joyful", "Dark & Gritty", "Ethereal",
    "Epic", "Melancholic", "Whimsical",
    "Tense", "Romantic", "Futuristic"
]

LIGHTING = [
    "Golden Hour", "Blue Hour",
    "Studio Lighting", "Dramatic Shadows",
    "Neon Glow", "Soft Diffused",
    "Backlit", "Candlelight",
    "Moonlight", "Harsh Sunlight"
]

COLOR_PALETTES = [
    "Warm Earth Tones", "Cool Blues & Purples",
    "Monochrome Black & White",
    "Neon & Vibrant", "Pastel Soft",
    "Dark & Muted", "Golden & Orange",
    "Forest Greens", "Sunset Gradient"
]

SUBJECTS = [
    "Portrait of a person",
    "Futuristic cityscape",
    "Ancient temple ruins",
    "Underwater ocean scene",
    "Space nebula",
    "Dense forest",
    "Mechanical robot",
    "Dragon in flight",
    "Indian street market",
    "Mountain landscape",
    "Samurai warrior",
    "Abstract geometric forms",
    "Cute animal character",
    "Steampunk airship",
    "Magical library"
]

PLATFORMS = {
    "Midjourney": {
        "suffix": "--ar 16:9 --v 6 --style raw",
        "tips": "Use :: for weighting, "
                "-- for parameters"
    },
    "DALL-E 3": {
        "suffix": "",
        "tips": "Be very descriptive, "
                "mention style explicitly"
    },
    "Stable Diffusion": {
        "suffix": "masterpiece, best quality, "
                  "highly detailed",
        "tips": "Add negative prompts, "
                "use (word:weight) syntax"
    },
    "Adobe Firefly": {
        "suffix": "",
        "tips": "Great with photorealistic "
                "and artistic styles"
    }
}

def generate_prompt(subject, style, mood,
                    lighting, palette,
                    extra, platform, api_key):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        'gemini-1.5-flash')

    platform_info = PLATFORMS[platform]

    system_prompt = f"""You are an expert AI art 
prompt engineer who creates stunning, detailed 
prompts for AI image generators.

Generate 3 different art prompts for the 
following specifications:

Subject: {subject}
Art Style: {style}
Mood/Atmosphere: {mood}
Lighting: {lighting}
Color Palette: {palette}
Extra Details: {extra if extra else 'None'}
Platform: {platform}

For each prompt:
1. Write a detailed, vivid prompt (50-100 words)
2. Include specific artistic techniques
3. Add quality boosters appropriate for {platform}
4. Make each prompt distinctly different

Also provide:
- 5 relevant tags/keywords for this art
- A suggested negative prompt (what to avoid)
- One sentence explaining the artistic vision

Format as JSON with this structure:
{{
  "prompts": [
    {{
      "title": "Prompt variant name",
      "prompt": "Full detailed prompt text",
      "vision": "One sentence artistic vision"
    }}
  ],
  "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"],
  "negative_prompt": "things to avoid",
  "platform_tip": "specific tip for {platform}"
}}

Return ONLY valid JSON, no markdown."""

    response = model.generate_content(system_prompt)
    return response.text

def parse_response(text):
    try:
        clean = text.strip()
        if clean.startswith('```'):
            lines = clean.split('\n')
            clean = '\n'.join(lines[1:-1])
        return json.loads(clean)
    except:
        return None

def generate_random_combo():
    return {
        'subject': random.choice(SUBJECTS),
        'style':   random.choice(ART_STYLES),
        'mood':    random.choice(MOODS),
        'lighting':random.choice(LIGHTING),
        'palette': random.choice(COLOR_PALETTES)
    }

# Sidebar settings
st.sidebar.header("⚙️ Generator Settings")
platform = st.sidebar.selectbox(
    "Target Platform:", list(PLATFORMS.keys()))

st.sidebar.markdown("---")
st.sidebar.markdown(
    f"### 💡 {platform} Tips")
st.sidebar.info(PLATFORMS[platform]['tips'])

st.sidebar.markdown("---")
st.sidebar.markdown("### 🎲 Quick Combos")
if st.sidebar.button("🎲 Random Inspiration"):
    combo = generate_random_combo()
    st.session_state['random_combo'] = combo
    st.rerun()

# Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "✨ Generate Prompts",
    "🎲 Style Explorer",
    "📚 Prompt History",
    "📖 Prompt Guide"
])

# Tab 1 — Generator
with tab1:
    st.markdown("### ✨ Generate AI Art Prompts")

    # Pre-fill from random combo
    combo = st.session_state.get(
        'random_combo', {})

    col1, col2 = st.columns(2)

    with col1:
        subject = st.selectbox(
            "🎭 Subject / Scene:",
            ["Custom..."] + SUBJECTS,
            index=SUBJECTS.index(
                combo.get('subject', SUBJECTS[0])
            ) + 1 if combo.get('subject')
            in SUBJECTS else 0
        )
        if subject == "Custom...":
            subject = st.text_input(
                "Describe your subject:",
                placeholder="e.g. A lone astronaut "
                            "on Mars at sunset"
            )

        style = st.selectbox(
            "🎨 Art Style:",
            ART_STYLES,
            index=ART_STYLES.index(
                combo.get('style', ART_STYLES[0])
            ) if combo.get('style')
            in ART_STYLES else 0
        )

        mood = st.selectbox(
            "🌡️ Mood / Atmosphere:",
            MOODS,
            index=MOODS.index(
                combo.get('mood', MOODS[0])
            ) if combo.get('mood')
            in MOODS else 0
        )

    with col2:
        lighting = st.selectbox(
            "💡 Lighting:",
            LIGHTING,
            index=LIGHTING.index(
                combo.get('lighting',
                          LIGHTING[0])
            ) if combo.get('lighting')
            in LIGHTING else 0
        )

        palette = st.selectbox(
            "🎨 Color Palette:",
            COLOR_PALETTES,
            index=COLOR_PALETTES.index(
                combo.get('palette',
                          COLOR_PALETTES[0])
            ) if combo.get('palette')
            in COLOR_PALETTES else 0
        )

        extra = st.text_area(
            "✏️ Extra Details (optional):",
            placeholder="e.g. Include a full moon, "
                        "ancient symbols, "
                        "hyperdetailed textures",
            height=100
        )

    if not api_key:
        st.warning(
            "Enter your Gemini API key "
            "in the sidebar to generate prompts!")
    else:
        generate_btn = st.button(
            "✨ Generate 3 Prompts",
            type="primary",
            use_container_width=True
        )

        if generate_btn and subject:
            with st.spinner(
                "🤖 Gemini is crafting your "
                "art prompts..."
            ):
                try:
                    raw = generate_prompt(
                        subject, style, mood,
                        lighting, palette,
                        extra, platform, api_key
                    )
                    result = parse_response(raw)

                    if result:
                        st.markdown("---")
                        st.markdown(
                            "### 🎨 Generated Prompts")

                        # Display 3 prompts
                        for i, p in enumerate(
                            result.get('prompts', []),
                            1
                        ):
                            with st.expander(
                                f"✨ Prompt {i}: "
                                f"{p.get('title', f'Variant {i}')}",
                                expanded=(i == 1)
                            ):
                                full_prompt = \
                                    p['prompt']
                                if PLATFORMS[platform][
                                    'suffix'
                                ]:
                                    full_prompt += \
                                        ", " + \
                                        PLATFORMS[
                                            platform
                                        ]['suffix']

                                st.text_area(
                                    "Copy this prompt:",
                                    value=full_prompt,
                                    height=120,
                                    key=f"prompt_{i}"
                                )
                                st.caption(
                                    f"💭 {p.get('vision', '')}")

                        # Tags
                        if result.get('tags'):
                            st.markdown(
                                "#### 🏷️ Keywords")
                            tags_str = " ".join([
                                f"`{t}`"
                                for t in result['tags']
                            ])
                            st.markdown(tags_str)

                        # Negative prompt
                        if result.get(
                            'negative_prompt'
                        ):
                            st.markdown(
                                "#### ⛔ Negative Prompt")
                            st.code(
                                result[
                                    'negative_prompt'
                                ],
                                language=None
                            )

                        # Platform tip
                        if result.get(
                            'platform_tip'
                        ):
                            st.info(
                                f"💡 **{platform} Tip:** "
                                f"{result['platform_tip']}"
                            )

                        # Save to history
                        st.session_state\
                            .history.append({
                            'timestamp': str(
                                datetime.now()),
                            'subject':   subject,
                            'style':     style,
                            'mood':      mood,
                            'platform':  platform,
                            'prompts': result.get(
                                'prompts', []),
                            'tags': result.get(
                                'tags', [])
                        })
                        save_history(
                            st.session_state.history)
                        st.success(
                            "✅ Saved to history!")
                    else:
                        st.error(
                            "Could not parse response. "
                            "Try again!")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# Tab 2 — Style Explorer
with tab2:
    st.markdown("### 🎲 Style Combination Explorer")
    st.markdown(
        "Discover interesting style combinations "
        "without using the API.")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### 🎨 Art Styles")
        for style_item in ART_STYLES:
            st.markdown(f"• {style_item}")

    with col2:
        st.markdown("#### 🌡️ Moods")
        for mood_item in MOODS:
            st.markdown(f"• {mood_item}")

    with col3:
        st.markdown("#### 💡 Lighting")
        for light_item in LIGHTING:
            st.markdown(f"• {light_item}")

    st.markdown("---")
    st.markdown("#### 🎲 Random Prompt Starters")

    if st.button("🎲 Generate 5 Random Ideas"):
        for i in range(5):
            combo = generate_random_combo()
            prompt_starter = (
                f"**{combo['subject']}** in "
                f"**{combo['style']}** style, "
                f"**{combo['mood']}** mood, "
                f"**{combo['lighting']}** lighting, "
                f"**{combo['palette']}** colors"
            )
            st.markdown(
                f"{i+1}. {prompt_starter}")

    st.markdown("---")
    st.markdown("#### 📐 Aspect Ratio Guide")
    ratios = pd.DataFrame({
        'Ratio': ['1:1', '16:9', '9:16',
                  '4:3', '3:2', '21:9'],
        'Use Case': ['Profile pics, Icons',
                     'Landscape, Wallpaper',
                     'Mobile, Portrait, Stories',
                     'Standard photo',
                     'Photography classic',
                     'Ultra-wide cinematic'],
        'Midjourney': ['--ar 1:1', '--ar 16:9',
                       '--ar 9:16', '--ar 4:3',
                       '--ar 3:2', '--ar 21:9']
    })
    import pandas as pd
    st.dataframe(ratios,
                 use_container_width=True,
                 hide_index=True)

# Tab 3 — History
with tab3:
    st.markdown("### 📚 Prompt History")

    if not st.session_state.history:
        st.info("No prompts generated yet!")
    else:
        if st.button("🗑️ Clear History"):
            st.session_state.history = []
            save_history([])
            st.rerun()

        st.markdown(
            f"**{len(st.session_state.history)} "
            f"sessions saved**")

        for entry in reversed(
            st.session_state.history
        ):
            with st.expander(
                f"🎨 {entry['subject'][:40]} — "
                f"{entry['style']} — "
                f"{entry['timestamp'][:16]}"
            ):
                st.markdown(
                    f"**Platform:** "
                    f"{entry['platform']}")
                st.markdown(
                    f"**Mood:** {entry['mood']}")
                if entry.get('tags'):
                    st.markdown(
                        "**Tags:** " + " ".join([
                            f"`{t}`"
                            for t in entry['tags']
                        ]))
                for i, p in enumerate(
                    entry.get('prompts', []), 1
                ):
                    st.markdown(
                        f"**Prompt {i}:** "
                        f"{p.get('prompt', '')[:100]}"
                        f"...")

# Tab 4 — Guide
with tab4:
    st.markdown("### 📖 Prompt Engineering Guide")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        #### 🏗️ Anatomy of a Great Prompt

        A strong AI art prompt has these layers:

        1. **Subject** — What is the main focus?
           *"A lone samurai warrior"*

        2. **Action/Pose** — What are they doing?
           *"standing in heavy rain"*

        3. **Setting** — Where/when?
           *"feudal Japan village at night"*

        4. **Style** — What art style?
           *"cinematic concept art"*

        5. **Lighting** — How is it lit?
           *"dramatic moonlight shadows"*

        6. **Color** — What palette?
           *"dark blue and silver tones"*

        7. **Quality boosters** — Level of detail?
           *"highly detailed, 8K, masterpiece"*
        """)

    with col2:
        st.markdown("""
        #### ⚡ Power Words by Platform

        **Midjourney:**
        `--style raw`, `--chaos 20`,
        `photorealistic`, `hyperdetailed`,
        `octane render`, `8k resolution`

        **DALL-E 3:**
        `in the style of`, `oil painting by`,
        `digital artwork`, `professional photo`,
        `award-winning`

        **Stable Diffusion:**
        `masterpiece`, `best quality`,
        `ultra-detailed`, `sharp focus`,
        `(important element:1.3)`

        #### ⛔ Common Negative Prompts
        `blurry, low quality, distorted,
        extra limbs, bad anatomy,
        watermark, text, jpeg artifacts,
        oversaturated, ugly`
        """)

    st.markdown("---")
    st.markdown("#### 🎯 Example Prompts by Style")

    examples = {
        "Photorealistic Portrait":
            "Portrait of a young Indian woman, "
            "traditional silk saree, golden hour "
            "lighting, shallow depth of field, "
            "shot on Canon EOS R5, 85mm lens, "
            "hyperrealistic, 8K --ar 2:3",
        "Cyberpunk Cityscape":
            "Neon-lit cyberpunk street market "
            "in future Mumbai, rain reflections, "
            "holographic signs in Hindi and "
            "English, dense crowds, flying vehicles "
            "overhead, cinematic lighting, "
            "blade runner aesthetic --ar 16:9",
        "Fantasy Character":
            "Ancient Indian warrior goddess, "
            "ornate golden armor, multiple arms "
            "holding cosmic weapons, epic fantasy "
            "art style, dramatic lighting, "
            "intricate details, vibrant colors, "
            "concept art by artgerm --ar 9:16"
    }

    for title, prompt in examples.items():
        with st.expander(f"✨ {title}"):
            st.code(prompt, language=None)

st.markdown("---")
st.markdown(
    "Built by **Jyotiraditya** | "
    "AI Art Prompt Generator | "
    "Powered by Google Gemini"
)