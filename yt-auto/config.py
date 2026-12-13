import os
from datetime import timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))
FPS = 24
SHORT_SIZE = (1080, 1920)   # vertical
LONG_SIZE = (1280, 720)     # horizontal

# ---- Channel settings (change via GitHub "Variables" or edit here) ----
NICHE = os.getenv("CHANNEL_NICHE",
    "काल्पनिक जानवरों की भावुक नैतिक कहानियाँ (दोस्ती, मदद, ईमानदारी, बहादुरी)")
STYLE = os.getenv("IMAGE_STYLE",
    "3D animated cartoon style, Pixar-like, soft cinematic lighting, vibrant colors, "
    "cute expressive animals, highly detailed, no text, no watermark")

SHORT_SCENES = int(os.getenv("SHORT_SCENES", "7"))     # ~45 sec
SHORT_WORDS = int(os.getenv("SHORT_WORDS", "14"))      # Hindi words per scene
LONG_SCENES = int(os.getenv("LONG_SCENES", "22"))      # ~5-6 min
LONG_WORDS = int(os.getenv("LONG_WORDS", "34"))

VOICE = os.getenv("TTS_VOICE", "hi-IN-SwaraNeural")    # or hi-IN-MadhurNeural (male)
TTS_RATE = os.getenv("TTS_RATE", "+0%")

CATEGORY_ID = os.getenv("YT_CATEGORY", "24")           # 24 = Entertainment
PRIVACY = os.getenv("YT_PRIVACY", "public")            # public / unlisted / private
