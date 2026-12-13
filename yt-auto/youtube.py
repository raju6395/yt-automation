import os
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import config

def service():
    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"],
                        token_uri="https://oauth2.googleapis.com/token",
                        client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"],
                        scopes=["https://www.googleapis.com/auth/youtube.upload"])
    return build("youtube", "v3", credentials=creds, cache_discovery=False)

def clean_tags(tags):
    out, n = [], 0
    for t in tags:
        t = str(t).replace("#", "").strip()
        if t and n + len(t) + 1 < 450:
            out.append(t)
            n += len(t) + 1
    return out

def upload(path, meta, thumb=None):
    yt = service()
    body = {"snippet": {"title": meta["title"][:100], "description": meta["description"][:4900],
                        "tags": clean_tags(meta["tags"]), "categoryId": config.CATEGORY_ID,
                        "defaultLanguage": "hi", "defaultAudioLanguage": "hi"},
            "status": {"privacyStatus": config.PRIVACY, "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": True}}
    media = MediaFileUpload(path, chunksize=8 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    if thumb and os.path.exists(thumb):
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(thumb)).execute()
        except Exception as e:
            print("thumbnail not set:", e)
    return vid
