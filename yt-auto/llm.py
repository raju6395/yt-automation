"""Script writer using Google Gemini free API (get key at aistudio.google.com)."""
import json, os, re, time, requests
import config

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

def ask_json(prompt, retries=5):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    headers = {"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"}
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 1.0}}
    last = ""
    for i in range(retries):
        try:
            r = requests.post(url, headers=headers, json=body, timeout=240)
            if r.status_code == 200:
                txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                try:
                    return json.loads(txt)
                except Exception:
                    m = re.search(r"\{.*\}", txt, re.S)
                    if m:
                        return json.loads(m.group(0))
            last = f"{r.status_code} {r.text[:300]}"
        except Exception as e:
            last = str(e)
        time.sleep(15 * (i + 1))
    raise RuntimeError("Gemini failed: " + last)

def make_package(kind, n_scenes, words, past_titles):
    length = "लगभग 45 सेकंड का YouTube Short" if kind == "short" else "लगभग 5-6 मिनट का लंबा YouTube वीडियो"
    prompt = f"""तुम एक अनुभवी हिंदी YouTube स्टोरीटेलर हो।
चैनल का विषय: {config.NICHE}
काम: {length} के लिए एक बिल्कुल नई, मौलिक, काल्पनिक कहानी लिखो।

नियम:
- कहानी साफ़-सुथरी, परिवार के देखने लायक हो; कोई हिंसा/खून नहीं। इसे असली घटना बताकर पेश मत करो।
- पहली लाइन तेज़ hook हो (दर्शक को रोकने वाली)। अंत में भावुक सीख, और आख़िरी वाक्य में छोटा सा "चैनल को सब्सक्राइब करें" अनुरोध।
- सरल बोलचाल की हिंदी (देवनागरी), जैसे कोई बोलकर सुना रहा हो। narration में सिर्फ़ बोले जाने वाले शब्द हों (कोई emoji, कोष्ठक, scene नंबर नहीं)।
- ठीक {n_scenes} scenes, हर scene का narration लगभग {words} शब्द।
- पहले इस्तेमाल हुए ये टाइटल/आइडिया दोबारा मत दोहराओ: {json.dumps(past_titles, ensure_ascii=False)}
- हर कहानी अलग किरदार, जगह और मोड़ वाली हो।

सिर्फ़ यह JSON लौटाओ:
{{
 "title": "हिंदी टाइटल, 70 अक्षर से कम, उत्सुकता जगाने वाला",
 "description": "हिंदी में 3-4 लाइन का SEO वर्णन + 5 hashtags",
 "tags": ["12-15 हिंदी/अंग्रेज़ी keywords"],
 "thumbnail_text": "थंबनेल के लिए 2-4 शब्द हिंदी में",
 "thumbnail_prompt": "English: dramatic, emotional thumbnail scene of the main character",
 "character_look": "English: ONE fixed detailed visual description of the main characters (species, colors, size, clothes) reused in every scene so they look consistent",
 "scenes": [ {{"narration": "हिंदी narration", "image_prompt": "English: what is visible in this scene, camera angle, mood"}} ]
}}"""
    pkg = ask_json(prompt)
    pkg["scenes"] = [s for s in pkg["scenes"] if s.get("narration", "").strip()]
    if len(pkg["scenes"]) < 3:
        raise RuntimeError("Too few scenes returned")
    return pkg
