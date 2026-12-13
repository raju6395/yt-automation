"""Daily job: write -> voice -> images -> edit -> thumbnail -> send for approval."""
import json, os, shutil, subprocess, sys
from datetime import datetime
import config, llm, images, voice, render, thumbnail
import telegram_utils as tg

LOCAL = "--local" in sys.argv   # test mode: no Telegram, no GitHub release

def produce(kind, hist, date, base):
    short = kind == "short"
    n, words = (config.SHORT_SCENES, config.SHORT_WORDS) if short else (config.LONG_SCENES, config.LONG_WORDS)
    W, H = config.SHORT_SIZE if short else config.LONG_SIZE
    iw, ih = (576, 1024) if short else (1024, 576)
    work = os.path.join(base, kind)
    os.makedirs(work, exist_ok=True)
    pkg = llm.make_package(kind, n, words, hist["titles"][-40:])
    scenes, fails = [], 0
    for i, s in enumerate(pkg["scenes"]):
        img = os.path.join(work, f"img{i:02d}.jpg")
        prompt = f"{pkg.get('character_look', '')}. {s['image_prompt']}. {config.STYLE}"
        if not images.make_image(prompt, iw, ih, img, seed=1000 + i):
            fails += 1
        aud = os.path.join(work, f"a{i:02d}.mp3")
        adur = voice.speak(s["narration"], aud)
        scenes.append({"image": img, "audio": aud, "adur": adur, "text": s["narration"]})
    final = os.path.join(base, f"{kind}.mp4")
    render.build_video(scenes, short, work, final)
    render.make_preview(final, os.path.join(base, f"{kind}_preview.mp4"), short)
    desc = pkg["description"].strip() + "\n\n⚠️ यह एक काल्पनिक कहानी है, जिसे AI की मदद से बनाया गया है।"
    title = pkg["title"].strip()
    tags = list(pkg.get("tags", []))
    if short:
        if "#Shorts" not in title and len(title) < 90:
            title += " #Shorts"
        desc += "\n#Shorts"
        tags.append("Shorts")
    else:
        thumb_src = os.path.join(work, "thumb_src.jpg")
        images.make_image(f"{pkg.get('character_look','')}. {pkg.get('thumbnail_prompt','')}. {config.STYLE}",
                          1024, 576, thumb_src, seed=77)
        thumbnail.make_thumbnail(thumb_src, pkg.get("thumbnail_text", title[:20]),
                                 os.path.join(base, "thumb_long.jpg"))
    meta = {"title": title, "description": desc, "tags": tags, "kind": kind}
    with open(os.path.join(base, f"meta_{kind}.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    return meta, fails, len(pkg["scenes"]), voice.duration(final)

def main():
    date = datetime.now(config.IST).strftime("%Y%m%d")
    base = os.path.join("out", date)
    shutil.rmtree(base, ignore_errors=True)
    os.makedirs(base)
    hist = json.load(open("history.json")) if os.path.exists("history.json") else {"titles": []}
    summary, warn = [], []
    for kind in ("short", "long"):
        meta, fails, n, dur = produce(kind, hist, date, base)
        hist["titles"].append(meta["title"])
        summary.append(f"{'📱 SHORT' if kind=='short' else '🎬 LONG'} ({int(dur//60)}m{int(dur%60)}s)\n{meta['title']}")
        if fails > n * 0.25:
            warn.append(f"⚠️ {kind}: {fails}/{n} images AI से नहीं बन पाईं (plain background लगा है)।")
        if not LOCAL:
            tg.send_video(os.path.join(base, f"{kind}_preview.mp4"), caption=f"{kind.upper()} preview (low quality)\n{meta['title']}")
    json.dump(hist, open("history.json", "w"), ensure_ascii=False, indent=1)
    if LOCAL:
        print("Local test finished ->", base)
        return
    tag = f"pending-{date}"
    subprocess.run(["gh", "release", "delete", tag, "--cleanup-tag", "-y"], capture_output=True)
    files = [f"{base}/{n}" for n in ("short.mp4", "long.mp4", "thumb_long.jpg", "meta_short.json", "meta_long.json")]
    r = subprocess.run(["gh", "release", "create", tag, *files, "--title", f"Pending {date}",
                        "--notes", "Waiting for approval"], capture_output=True, text=True)
    if r.returncode:
        tg.send_message("❌ Release बनाने में error:\n" + r.stderr[-500:])
        raise SystemExit(1)
    tg.approval_buttons(date, "\n\n".join(summary + warn) + "\n\nदोनों वीडियो ठीक लगें तो Approve दबाओ। (Upload ~10 मिनट में शुरू होगा)")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        if not LOCAL:
            try:
                tg.send_message(f"❌ आज का वीडियो नहीं बन पाया:\n{str(e)[:800]}")
            except Exception:
                pass
        raise
