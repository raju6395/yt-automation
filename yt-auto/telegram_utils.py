import json, os, requests

def _url(m):
    return f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/{m}"

CHAT = lambda: os.environ["TELEGRAM_CHAT_ID"]

def send_message(text, markup=None):
    data = {"chat_id": CHAT(), "text": text[:4000], "disable_web_page_preview": True}
    if markup:
        data["reply_markup"] = json.dumps(markup)
    return requests.post(_url("sendMessage"), data=data, timeout=60).json()

def send_video(path, caption=""):
    with open(path, "rb") as f:
        r = requests.post(_url("sendVideo"), data={"chat_id": CHAT(), "caption": caption[:1000],
                          "supports_streaming": "true"}, files={"video": f}, timeout=600)
    return r.json()

def approval_buttons(date, text):
    markup = {"inline_keyboard": [[
        {"text": "✅ Approve & Upload", "callback_data": f"ok:{date}"},
        {"text": "❌ Reject", "callback_data": f"no:{date}"}]]}
    return send_message(text, markup)

def get_updates(offset=None):
    p = {"timeout": 0, "allowed_updates": json.dumps(["callback_query"])}
    if offset is not None:
        p["offset"] = offset
    return requests.get(_url("getUpdates"), params=p, timeout=60).json().get("result", [])

def answer_callback(cid, text):
    requests.post(_url("answerCallbackQuery"), data={"callback_query_id": cid, "text": text}, timeout=30)

def clear_buttons(chat_id, message_id):
    requests.post(_url("editMessageReplyMarkup"),
                  data={"chat_id": chat_id, "message_id": message_id,
                        "reply_markup": json.dumps({"inline_keyboard": []})}, timeout=30)
