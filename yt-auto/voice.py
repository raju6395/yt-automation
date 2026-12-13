"""Free Hindi AI voice: Microsoft Edge TTS (no key). Fallback: gTTS."""
import asyncio, subprocess
import config

def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path], capture_output=True, text=True).stdout
    return float(out.strip())

async def _edge(text, path):
    import edge_tts
    await edge_tts.Communicate(text, config.VOICE, rate=config.TTS_RATE).save(path)

def speak(text, path):
    try:
        asyncio.run(_edge(text, path))
        if duration(path) < 0.3:
            raise RuntimeError("empty audio")
    except Exception as e:
        print("edge-tts failed, using gTTS:", e)
        from gtts import gTTS
        gTTS(text=text, lang="hi").save(path)
    return duration(path)
