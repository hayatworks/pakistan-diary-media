"""Upload every queued video to YouTube.

Each queue/*.json file describes one upload:
{
  "file": "2026-12-08-reko-diq/reko-diq-reel2-naqvi-claim.mp4",
  "title": "...",
  "description": "...",
  "tags": ["..."],
  "category": "25",
  "privacy": "public",
  "publish_at": "2026-12-09T14:00:00Z"   (optional, schedules the video)
}
After a successful upload the json moves to done/ with the video id added.
"""
import glob
import json
import os
import shutil

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

creds = Credentials(
    None,
    refresh_token=os.environ["YT_REFRESH_TOKEN"],
    client_id=os.environ["YT_CLIENT_ID"],
    client_secret=os.environ["YT_CLIENT_SECRET"],
    token_uri="https://oauth2.googleapis.com/token",
    scopes=["https://www.googleapis.com/auth/youtube.upload"],
)
yt = build("youtube", "v3", credentials=creds)
os.makedirs("done", exist_ok=True)

for job_path in sorted(glob.glob("queue/*.json")):
    job = json.load(open(job_path, encoding="utf-8"))
    status = {"privacyStatus": job.get("privacy", "public"), "selfDeclaredMadeForKids": False}
    if job.get("publish_at"):
        status = {"privacyStatus": "private", "publishAt": job["publish_at"], "selfDeclaredMadeForKids": False}
    body = {
        "snippet": {
            "title": job["title"][:100],
            "description": job.get("description", "")[:5000],
            "tags": job.get("tags", []),
            "categoryId": job.get("category", "25"),
            "defaultLanguage": "ur",
            "defaultAudioLanguage": "ur",
        },
        "status": status,
    }
    media = MediaFileUpload(job["file"], chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    job["video_id"] = resp["id"]
    print(f"Uploaded {job['file']} -> https://youtu.be/{resp['id']}")
    if job.get("thumbnail") and os.path.exists(job["thumbnail"]):
        yt.thumbnails().set(videoId=resp["id"], media_body=MediaFileUpload(job["thumbnail"])).execute()
    dest = os.path.join("done", os.path.basename(job_path))
    json.dump(job, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.remove(job_path)
