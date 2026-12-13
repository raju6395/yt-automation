# 🎬 Free AI YouTube Automation (Hindi) — सेटअप गाइड

रोज़ अपने आप: 1 Short + 1 लंबा वीडियो बनता है (स्क्रिप्ट → हिंदी AI आवाज़ → AI इमेज → एडिटिंग + कैप्शन → थंबनेल → टाइटल/डिस्क्रिप्शन/टैग)।
वीडियो आपके **Telegram** पर आता है → आप **Approve** दबाते हैं → दोनों वीडियो YouTube पर अपलोड।

सब कुछ फ्री टूल्स पर: GitHub Actions, Gemini API (free tier), Edge-TTS, Pollinations, ffmpeg, Telegram, YouTube Data API।

## सेटअप (एक बार, ~45 मिनट)

### 1. GitHub
1. github.com पर free अकाउंट बनाओ → **New repository** → नाम `yt-auto` → **Public** चुनो (Public में Actions के मिनट unlimited हैं)।
2. इस folder की सारी files repo में upload करो (`.github` folder सहित)।
3. Repo → **Settings → Actions → General → Workflow permissions → Read and write permissions** चुनकर Save।

### 2. Gemini API key (स्क्रिप्ट के लिए, free)
aistudio.google.com → **Get API key** → key कॉपी करो → `GEMINI_API_KEY`।

### 3. Telegram bot (approval के लिए)
1. Telegram में **@BotFather** → `/newbot` → नाम दो → मिला **token** = `TELEGRAM_BOT_TOKEN`।
2. अपने नए bot को खोलकर `/start` भेजो।
3. **@userinfobot** को message करो → वह आपका **Id** बताएगा = `TELEGRAM_CHAT_ID`।

### 4. YouTube अपलोड की permission
1. console.cloud.google.com → नया project → **APIs & Services → Library → "YouTube Data API v3" → Enable**।
2. **OAuth consent screen** → External → App name भरो, अपना Gmail डालो → Save.
   **ज़रूरी:** अंत में **"Publish app" (In production)** दबाओ। Testing mode में token 7 दिन में expire हो जाता है।
3. **Credentials → Create credentials → OAuth client ID → Desktop app** → JSON download करके नाम रखो `client_secret.json`।
4. अपने कंप्यूटर पर (Python चाहिए): 
   ```
   pip install google-auth-oauthlib
   python auth_once.py
   ```
   ब्राउज़र खुलेगा → अपना YouTube वाला Google अकाउंट चुनो → Allow ("unverified app" चेतावनी में Advanced → Continue)। 
   Terminal में 3 values मिलेंगी: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`।
   (कंप्यूटर नहीं है तो बताओ, Google Colab वाला तरीका बना देंगे।)

### 5. Secrets डालो
Repo → **Settings → Secrets and variables → Actions → New repository secret** — ये 6 बनाओ:
`GEMINI_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`

### 6. टेस्ट
Repo → **Actions → daily-videos → Run workflow**। 20–40 मिनट बाद Telegram पर दोनों वीडियो का preview + **Approve / Reject** बटन आएँगे।
Approve दबाओ → अगले 10 मिनट के अंदर upload हो जाएगा और लिंक Telegram पर आ जाएँगे।

इसके बाद रोज़ सुबह 7:00 बजे (IST) अपने आप चलेगा।

## ज़रूरी बातें (सच-सच)
- **Audit:** Google के नियम से, जिस API project का compliance audit नहीं हुआ उसके अपलोड किए वीडियो **Private** लॉक हो सकते हैं। अगर ऐसा हो तो Studio में Public कर दो, या "YouTube API Services – Audit and Quota Extension Form" भरो।
- **Approve के बाद delay:** GitHub हर ~10 मिनट पर बटन चेक करता है, इसलिए अपलोड तुरंत नहीं, कुछ मिनट बाद होता है।
- **इमेज:** Pollinations free सर्विस है; कभी slow/बंद हो सकती है। तब plain background लगेगा और Telegram में warning आएगी।
- **Monetization:** YouTube पर रोज़ एक जैसे AI वीडियो "inauthentic / mass-produced content" में गिने जा सकते हैं। हर वीडियो अलग कहानी रखो, बीच-बीच में अपनी आवाज़/आइडिया/एडिटिंग जोड़ो। कमाई की कोई गारंटी नहीं (1,000 subscribers + 4,000 घंटे या 10M Shorts views चाहिए)।
- Music: `assets/music/` में YouTube Audio Library की royalty-free mp3 डाल दो, अपने आप हल्के volume में लगेगी।
- Niche बदलना हो तो Repo → Settings → Variables → `CHANNEL_NICHE`।
- लोकल टेस्ट: `python generate.py --local` (ffmpeg + `GEMINI_API_KEY` चाहिए)।
