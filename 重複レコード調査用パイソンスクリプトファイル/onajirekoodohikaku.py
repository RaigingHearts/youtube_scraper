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

print("Both found:", embedded is not None and external is not None)
print("Entire records equal:", embedded == external)

if embedded is not None and external is not None:
    print("Top-level keys equal:", set(embedded) == set(external))
    print("Snippet keys equal:",
          set(embedded.get("snippet", {})) == set(external.get("snippet", {})))
    print("Different top-level fields:",
          sorted(k for k in set(embedded) | set(external)
                 if embedded.get(k) != external.get(k)))
    print("Different snippet fields:",
          sorted(k for k in set(embedded.get("snippet", {})) |
                 set(external.get("snippet", {}))
                 if embedded.get("snippet", {}).get(k) !=
                    external.get("snippet", {}).get(k)))
