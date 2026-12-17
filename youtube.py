"""Upload a queued video to the Kukdeshwar Blog YouTube channel (YouTube Data API v3).

Secrets (env): YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
"""
import os

import requests

HANDLE = "@kukdeshwarblog"
KEYS = ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")


def configured():
    return all(os.environ.get(k, "").strip() for k in KEYS)


def call(method, url, what, **kw):
    """Request that never puts tokens or secrets into error messages."""
    try:
        r = requests.request(method, url, timeout=kw.pop("timeout", 60), **kw)
    except Exception as e:
        raise RuntimeError(f"YouTube {what} failed: {type(e).__name__}")
    if r.status_code >= 400:
        try:
            err = r.json().get("error")
            msg = err.get("message") if isinstance(err, dict) else r.json().get("error_description", err)
        except ValueError:
            msg = ""
        raise RuntimeError(f"YouTube {what} failed {r.status_code}: {msg}")
    return r


def access_token():
    data = {"client_id": os.environ["YT_CLIENT_ID"].strip(), "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
            "refresh_token": os.environ["YT_REFRESH_TOKEN"].strip(), "grant_type": "refresh_token"}
    return call("POST", "https://oauth2.googleapis.com/token", "sign-in", data=data).json()["access_token"]


def upload(path, title, description, privacy="public", synthetic=True):
    if privacy not in ("private", "unlisted", "public"):
        raise RuntimeError(f"unknown privacy setting: {privacy}")
    auth = {"Authorization": f"Bearer {access_token()}"}
    me = call("GET", "https://www.googleapis.com/youtube/v3/channels", "channel check", headers=auth,
              params={"part": "snippet", "mine": "true"}).json()
    handles = [c["snippet"].get("customUrl", "").lower() for c in me.get("items", [])]
    if HANDLE not in handles:
        raise RuntimeError(f"sign-in belongs to {handles}, not {HANDLE}: nothing uploaded")
    body = {"snippet": {"title": title.replace("<", "").replace(">", "")[:100],
                        "description": description.replace("<", "").replace(">", "")[:4900],
                        "categoryId": "25",          # News & Politics
                        "defaultLanguage": "hi"},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": synthetic}}  # cloned narration voice is disclosed
    size = path.stat().st_size
    start = call("POST", "https://www.googleapis.com/upload/youtube/v3/videos", "upload start",
                 params={"uploadType": "resumable", "part": "snippet,status"}, json=body,
                 headers={**auth, "X-Upload-Content-Length": str(size), "X-Upload-Content-Type": "video/mp4"})
    with path.open("rb") as f:
        done = call("PUT", start.headers["Location"], "upload", data=f, timeout=900,
                    headers={**auth, "Content-Type": "video/mp4", "Content-Length": str(size)}).json()
    return f"https://youtube.com/shorts/{done['id']}"
