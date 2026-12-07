import json
from pathlib import Path

root = Path("dev/real-data/youtube_data_nr3nPHE6Vzw_2026-11-30_17_56_22")
target = "UgxjxHlidZESN51kJB94AaABAg.9yqFV6UhH9vA7TXCak_cje"

pages = json.loads(next(root.glob("comments_raw_*.json")).read_text(encoding="utf-8"))
groups = json.loads(next(root.glob("comment_replies_raw_*.json")).read_text(encoding="utf-8"))

embedded = None
external = None

for page in pages:
    for thread in page.get("items", []):
        for reply in thread.get("replies", {}).get("comments", []):
            if reply.get("id") == target:
                embedded = reply

for group in groups:
    for response in group.get("raw_responses", []):
        for reply in response.get("items", []):
            if reply.get("id") == target:
                external = reply

print("Embedded videoId:", embedded.get("snippet", {}).get("videoId", "<missing>"))
print("External videoId:", external.get("snippet", {}).get("videoId", "<missing>"))

def normalize(reply):
    result = json.loads(json.dumps(reply))
    result.pop("etag", None)
    result.get("snippet", {}).pop("videoId", None)
    return result

print("Equal after metadata normalization:", normalize(embedded) == normalize(external))
