from PIL import Image, ImageDraw, ImageEnhance
import render

def make_thumbnail(src, text, out, size=(1280, 720)):
    W, H = size
    im = Image.open(src).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1))
    l, t = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((l, t, l + W, t + H))
    im = ImageEnhance.Color(im).enhance(1.35)
    im = ImageEnhance.Contrast(im).enhance(1.15)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(H // 2, H):
        od.line([(0, y), (W, y)], fill=(0, 0, 0, int(200 * (y - H // 2) / (H // 2))))
    im = Image.alpha_composite(im.convert("RGBA"), ov)
    d = ImageDraw.Draw(im)
    size_px = 150
    while size_px > 60:
        font = render.get_font(size_px)
        lines = render.wrap(text, font, int(W * 0.92))
        if len(lines) <= 2:
            break
        size_px -= 10
    lh = int(size_px * 1.4)
    y0 = H - lh * len(lines) - 30
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + i * lh + lh / 2), l, font=font, fill=(255, 230, 0), anchor="mm",
               stroke_width=max(4, size_px // 14), stroke_fill="black")
    im.convert("RGB").save(out, quality=92)
    return out
