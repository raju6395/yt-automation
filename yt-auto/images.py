"""Free AI images via Pollinations (no key). Falls back to a gradient if it fails."""
import random, time, requests
from urllib.parse import quote
from PIL import Image

def gradient(path, w, h, seed):
    random.seed(seed)
    c1 = tuple(random.randint(30, 140) for _ in range(3))
    c2 = tuple(random.randint(120, 255) for _ in range(3))
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        t = y / (h - 1)
        col = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
        for x in range(w):
            px[x, y] = col
    img.save(path, quality=90)

def make_image(prompt, w, h, path, seed):
    """Returns True if a real AI image was produced, False if fallback."""
    url = "https://image.pollinations.ai/prompt/" + quote(prompt[:900])
    params = {"width": w, "height": h, "seed": seed, "nologo": "true", "model": "flux"}
    for attempt in range(4):
        try:
            r = requests.get(url, params=params, timeout=150)
            if r.status_code == 200 and r.headers.get("content-type", "").startswith("image") and len(r.content) > 5000:
                with open(path, "wb") as f:
                    f.write(r.content)
                Image.open(path).verify()
                return True
        except Exception as e:
            print("image retry", attempt, e)
        time.sleep(6 * (attempt + 1))
    gradient(path, w, h, seed)
    return False
