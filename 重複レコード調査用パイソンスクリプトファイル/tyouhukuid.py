import json
from pathlib import Path
from collections import defaultdict

root = Path("dev/real-data/youtube_data_nr3nPHE6Vzw_2026-11-30_17_56_22")

comments_path = next(root.glob("comments_raw_*.json"))
replies_path = next(root.glob("comment_replies_raw_*.json"))

target = "UgxjxHlidZESN51kJB94AaABAg.9yqFV6UhH9vA7TXCak_cje"

locations = defaultdict(list)

pages = json.loads(comments_path.read_text(encoding="utf-8"))
groups = json.loads(replies_path.read_text(encoding="utf-8"))

# コメントRAW内の埋め込み返信
for page_i, page in enumerate(pages):
    for item_i, thread in enumerate(page.get("items", [])):
        parent = thread.get("snippet", {}).get(
            "topLevelComment", {}
        ).get("id")
        for reply_i, reply in enumerate(
            thread.get("replies", {}).get("comments", [])
        ):
            if reply.get("id") == target:
                locations[target].append({
                    "source": "embedded",
                    "page": page_i + 1,
                    "thread": thread.get("id"),
                    "parent": parent,
                    "reply_parentId": reply.get("snippet", {}).get("parentId"),
                })

# 別ファイルの返信RAW
for group_i, group in enumerate(groups):
    parent = group.get("parent_id")
    for response_i, response in enumerate(group.get("raw_responses", [])):
        for item_i, reply in enumerate(response.get("items", [])):
            if reply.get("id") == target:
                locations[target].append({
                    "source": "external",
                    "group": group_i + 1,
                    "response": response_i + 1,
                    "parent": parent,
                    "reply_parentId": reply.get("snippet", {}).get("parentId"),
                })

print("Target:", target)
print("Occurrences:", len(locations[target]))
for location in locations[target]:
    print(location)
