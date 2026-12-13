"""Runs every ~10 min: checks Telegram for Approve/Reject taps, uploads to YouTube."""
import json, os, subprocess, tempfile
import telegram_utils as tg

OWNER = str(os.environ["TELEGRAM_CHAT_ID"])

def gh(*a):
    return subprocess.run(["gh", *a], capture_output=True, text=True)

def handle(action, date, chat_id, msg_id):
    tag = f"pending-{date}"
    if action == "no":
        gh("release", "delete", tag, "--cleanup-tag", "-y")
        tg.clear_buttons(chat_id, msg_id)
        tg.send_message("❌ Reject हो गया। कल नए वीडियो बनेंगे।")
        return
    d = tempfile.mkdtemp()
    if gh("release", "download", tag, "-D", d, "--clobber").returncode:
        tg.clear_buttons(chat_id, msg_id)
        tg.send_message("ℹ️ यह batch पहले ही process हो चुका है।")
        return
    import youtube
    tg.clear_buttons(chat_id, msg_id)
    links, failed = [], None
    for kind in ("short", "long"):
        done = os.path.join(d, f"done_{kind}.txt")
        if os.path.exists(done):
            links.append(open(done).read().strip())
            continue
        try:
            meta = json.load(open(os.path.join(d, f"meta_{kind}.json"), encoding="utf-8"))
            thumb = os.path.join(d, "thumb_long.jpg") if kind == "long" else None
            vid = youtube.upload(os.path.join(d, f"{kind}.mp4"), meta, thumb)
            url = f"https://youtu.be/{vid}"
            open(done, "w").write(url)
            gh("release", "upload", tag, done, "--clobber")
            links.append(url)
        except Exception as e:
            failed = f"{kind}: {str(e)[:600]}"
            break
    if failed:
        tg.approval_buttons(date, "⚠️ Upload में error आया:\n" + failed + "\n\nदोबारा try करने के लिए Approve दबाओ।")
        return
    gh("release", "delete", tag, "--cleanup-tag", "-y")
    tg.send_message("✅ Upload हो गया!\n" + "\n".join(links) +
                    "\n\n(अगर YouTube Studio में video Private दिखे तो README का 'Audit' वाला हिस्सा देखो।)")

def main():
    ups = tg.get_updates()
    last = None
    for u in ups:
        last = u["update_id"]
        cb = u.get("callback_query")
        if not cb:
            continue
        if str(cb["from"]["id"]) != OWNER:
            continue
        action, _, date = cb.get("data", "").partition(":")
        if action in ("ok", "no") and date.isdigit():
            tg.answer_callback(cb["id"], "ठीक है, काम शुरू…")
            try:
                handle(action, date, cb["message"]["chat"]["id"], cb["message"]["message_id"])
            except Exception as e:
                tg.send_message("❌ Error: " + str(e)[:600])
    if last is not None:
        tg.get_updates(offset=last + 1)   # mark as processed

if __name__ == "__main__":
    main()
