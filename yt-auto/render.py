"""Video editing with ffmpeg: Ken-Burns zoom, Hindi captions, voice, optional music."""
import glob, os, random, subprocess
from PIL import Image, ImageDraw, ImageFont
import config

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("ffmpeg failed: " + r.stderr[-1800:])

def find_font():
    p = os.getenv("FONT_PATH")
    if p and os.path.exists(p):
        return p
    for pat in ["/usr/share/fonts/**/NotoSansDevanagari-Bold.ttf",
                "/usr/share/fonts/**/NotoSansDevanagari*Bold*.ttf",
                "/usr/share/fonts/**/NotoSansDevanagari*.ttf",
                "/usr/share/fonts/**/*Devanagari*.ttf",
                "C:/Windows/Fonts/Nirmala*.ttf",
                "/System/Library/Fonts/Supplemental/*Devanagari*.ttc"]:
        hits = sorted(glob.glob(pat, recursive=True))
        if hits:
            return hits[0]
    return None

def get_font(size):
    fp = find_font()
    if fp:
        return ImageFont.truetype(fp, size)
    print("WARNING: Devanagari font not found - install fonts-noto-core")
    return ImageFont.load_default(size)

def wrap(text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if font.getlength(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines

def caption_png(text, W, fontsize, out):
    font = get_font(fontsize)
    lines = wrap(text, font, int(W * 0.88))
    lh, pad = int(fontsize * 1.5), int(fontsize * 0.45)
    H = lh * len(lines) + pad * 2
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bw = max(font.getlength(l) for l in lines) + pad * 2
    d.rounded_rectangle([(W - bw) / 2, 0, (W + bw) / 2, H], radius=pad, fill=(0, 0, 0, 150))
    for i, l in enumerate(lines):
        d.text((W / 2, pad + i * lh + lh / 2), l, font=font, fill="white", anchor="mm",
               stroke_width=max(2, fontsize // 20), stroke_fill="black")
    img.save(out)
    return H

def split_chunks(text, n):
    w = text.split()
    return [" ".join(w[i:i + n]) for i in range(0, len(w), n)] or [text]

def render_scene(idx, sc, W, H, workdir, short):
    adur = sc["adur"]
    total = adur + 0.45
    frames = int(total * config.FPS) + 1
    inc = 0.22 / frames
    if idx % 2 == 0:
        z = f"min(zoom+{inc:.6f},1.22)"
    else:
        z = f"if(eq(on,0),1.22,max(zoom-{inc:.6f},1.0))"
    bw, bh = int(W * 1.5) // 2 * 2, int(H * 1.5) // 2 * 2
    fs = 64 if short else 44
    chunks = split_chunks(sc["text"], 5 if short else 8)
    weights = [max(len(c), 1) for c in chunks]
    tot = sum(weights)
    t, caps = 0.0, []
    for c, wgt in zip(chunks, weights):
        d = adur * wgt / tot
        png = os.path.join(workdir, f"cap_{idx:02d}_{len(caps):02d}.png")
        ch = caption_png(c, W, fs, png)
        caps.append((png, t, t + d, ch))
        t += d
    inputs = ["-i", sc["image"], "-i", sc["audio"]]
    for png, *_ in caps:
        inputs += ["-i", png]
    f = (f"[0:v]scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},"
         f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={config.FPS},"
         f"format=yuv420p[v0]")
    last = "v0"
    for i, (png, a, b, ch) in enumerate(caps):
        y = int(H * (0.60 if short else 0.74))
        y = min(y, H - ch - 10)
        f += f";[{last}][{i + 2}:v]overlay=0:{y}:enable='between(t,{a:.2f},{b:.2f})'[v{i + 1}]"
        last = f"v{i + 1}"
    f += ";[1:a]apad=pad_dur=0.6,aformat=sample_rates=44100:channel_layouts=stereo[a]"
    out = os.path.join(workdir, f"scene_{idx:02d}.mp4")
    run(["ffmpeg", "-y", *inputs, "-filter_complex", f, "-map", f"[{last}]", "-map", "[a]",
         "-t", f"{total:.2f}", "-r", str(config.FPS), "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", out])
    return out

def build_video(scenes, short, workdir, out_path):
    W, H = config.SHORT_SIZE if short else config.LONG_SIZE
    clips = [render_scene(i, s, W, H, workdir, short) for i, s in enumerate(scenes)]
    lst = os.path.join(workdir, "list.txt")
    with open(lst, "w") as fh:
        for c in clips:
            fh.write(f"file '{os.path.abspath(c)}'\n")
    raw = os.path.join(workdir, "raw.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", raw])
    music = glob.glob("assets/music/*.mp3")
    if music:
        run(["ffmpeg", "-y", "-i", raw, "-stream_loop", "-1", "-i", random.choice(music),
             "-filter_complex", "[1:a]volume=0.07[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", out_path])
    else:
        os.replace(raw, out_path)
    return out_path

def make_preview(src, dst, short):
    vf = "scale=360:-2" if short else "scale=480:-2"
    run(["ffmpeg", "-y", "-i", src, "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "33",
         "-c:a", "aac", "-b:a", "48k", "-ac", "1", dst])
    return dst
