#!/usr/bin/env python3
"""Read-only audit of reply IDs across embedded and separately fetched RAW data.

Run from the repository root:
    python 重複レコード調査用パイソンスクリプトファイル/tyouhukuid_zenken.py

The script never modifies input RAW files. It prints a summary and optionally
writes a JSON report to a separate path with --json-out.
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


DEFAULT_ROOT = Path(
    "dev/real-data/youtube_data_nr3nPHE6Vzw_2026-11-30_17_56_22"
)


def load_json(path):
    with path.open("r", encoding="utf-8-sig") as stream:
        return json.load(stream)


def normalize_record(record):
    """Remove only the two metadata fields already identified as variable."""
    normalized = json.loads(json.dumps(record, ensure_ascii=False))
    normalized.pop("etag", None)
    snippet = normalized.get("snippet")
    if isinstance(snippet, dict):
        snippet.pop("videoId", None)
    return normalized


def collect_embedded(pages):
    found = defaultdict(list)
    malformed = 0
    for page_index, page in enumerate(pages, 1):
        for thread_index, thread in enumerate(page.get("items", []), 1):
            snippet = thread.get("snippet", {})
            parent = snippet.get("topLevelComment", {}).get("id")
            thread_id = thread.get("id")
            replies = thread.get("replies", {}).get("comments", [])
            for reply_index, reply in enumerate(replies, 1):
                reply_id = reply.get("id")
                if not reply_id:
                    malformed += 1
                    continue
                found[reply_id].append({
                    "record": reply,
                    "parent_id": parent,
                    "snippet_parent_id": reply.get("snippet", {}).get("parentId"),
                    "container_id": thread_id,
                    "page": page_index,
                    "item": thread_index,
                    "reply_index": reply_index,
                })
    return found, malformed


def collect_external(groups):
    found = defaultdict(list)
    malformed = 0
    for group_index, group in enumerate(groups, 1):
        group_parent = group.get("parent_id")
        for response_index, response in enumerate(group.get("raw_responses", []), 1):
            for item_index, reply in enumerate(response.get("items", []), 1):
                reply_id = reply.get("id")
                if not reply_id:
                    malformed += 1
                    continue
                found[reply_id].append({
                    "record": reply,
                    "parent_id": group_parent,
                    "snippet_parent_id": reply.get("snippet", {}).get("parentId"),
                    "container_id": group_parent,
                    "group": group_index,
                    "response": response_index,
                    "item": item_index,
                })
    return found, malformed


def collect_parent_stats(pages, groups, embedded_limit):
    """Compare per-parent reply counts from both RAW sources."""
    parents = {}

    def ensure_parent(parent_id):
        if parent_id is None:
            return None
        if parent_id not in parents:
            parents[parent_id] = {
                "total_reply_count": None,
                "embedded_reply_ids": set(),
                "embedded_occurrences": 0,
                "external_reply_ids": set(),
                "external_occurrences": 0,
            }
        return parents[parent_id]

    for page in pages:
        for thread in page.get("items", []):
            thread_snippet = thread.get("snippet", {})
            top_level = thread_snippet.get("topLevelComment", {})
            parent_id = top_level.get("id") or thread.get("id")
            stats = ensure_parent(parent_id)
            if stats is None:
                continue
            total = thread_snippet.get("totalReplyCount", 0)
            stats["total_reply_count"] = total if isinstance(total, int) else None
            for reply in thread.get("replies", {}).get("comments", []):
                reply_id = reply.get("id")
                if reply_id:
                    stats["embedded_reply_ids"].add(reply_id)
                    stats["embedded_occurrences"] += 1

    for group in groups:
        parent_id = group.get("parent_id")
        stats = ensure_parent(parent_id)
        if stats is None:
            continue
        for response in group.get("raw_responses", []):
            for reply in response.get("items", []):
                reply_id = reply.get("id")
                if reply_id:
                    stats["external_reply_ids"].add(reply_id)
                    stats["external_occurrences"] += 1

    details = []
    classification_counts = Counter()
    for parent_id in sorted(parents):
        stats = parents[parent_id]
        embedded_ids = stats["embedded_reply_ids"]
        external_ids = stats["external_reply_ids"]
        external_only = external_ids - embedded_ids
        total = stats["total_reply_count"]
        embedded_count = len(embedded_ids)
        external_count = len(external_ids)
        expected_not_embedded = (
            max(total - embedded_count, 0) if total is not None else None
        )
        limit_reached = embedded_count >= embedded_limit

        if not external_only:
            classification = "no_external_only_replies"
        elif limit_reached:
            classification = "limit_reached_with_external_only"
        else:
            classification = "external_only_below_embedded_limit"
        classification_counts[classification] += 1

        details.append({
            "parent_id": parent_id,
            "total_reply_count": total,
            "embedded_reply_count": embedded_count,
            "embedded_occurrences": stats["embedded_occurrences"],
            "external_reply_count": external_count,
            "external_occurrences": stats["external_occurrences"],
            "external_only_reply_count": len(external_only),
            "expected_not_embedded_count": expected_not_embedded,
            "external_only_matches_reported_gap": (
                len(external_only) == expected_not_embedded
                if expected_not_embedded is not None else None
            ),
            "embedded_limit": embedded_limit,
            "embedded_limit_reached": limit_reached,
            "classification": classification,
            "external_only_reply_ids": sorted(external_only),
        })

    return {
        "embedded_reply_limit": embedded_limit,
        "parent_count": len(details),
        "classification_counts": dict(classification_counts),
        "parents": details,
    }


def occurrence_summary(found):
    return {
        "occurrences": sum(len(items) for items in found.values()),
        "unique_ids": len(found),
        "duplicate_ids": sum(1 for items in found.values() if len(items) > 1),
        "extra_occurrences": sum(max(0, len(items) - 1) for items in found.values()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT,
                        help="Directory containing comments_raw_*.json and comment_replies_raw_*.json")
    parser.add_argument("--json-out", type=Path,
                        help="Optional path for a separate JSON report")
    parser.add_argument("--embedded-reply-limit", type=int, default=5,
                        help="Embedded replies per thread expected maximum (default: 5)")
    args = parser.parse_args()

    comments_files = sorted(args.root.glob("comments_raw_*.json"))
    replies_files = sorted(args.root.glob("comment_replies_raw_*.json"))
    if len(comments_files) != 1 or len(replies_files) != 1:
        parser.error(
            "Expected exactly one comments_raw_*.json and one "
            "comment_replies_raw_*.json in {!s}; found {} and {}. "
            "Use --root to select the intended dataset.".format(
                args.root, len(comments_files), len(replies_files)
            )
        )

    pages = load_json(comments_files[0])
    groups = load_json(replies_files[0])
    embedded, embedded_missing_ids = collect_embedded(pages)
    external, external_missing_ids = collect_external(groups)
    if args.embedded_reply_limit < 1:
        parser.error("--embedded-reply-limit must be at least 1")
    parent_stats = collect_parent_stats(
        pages, groups, args.embedded_reply_limit
    )

    embedded_ids = set(embedded)
    external_ids = set(external)
    shared_ids = embedded_ids & external_ids
    embedded_only = embedded_ids - external_ids
    external_only = external_ids - embedded_ids

    shared_comparison = Counter()
    parent_mismatches = []
    shared_details = []
    for reply_id in sorted(shared_ids):
        embedded_records = embedded[reply_id]
        external_records = external[reply_id]
        pairs = [
            (left["record"], right["record"])
            for left in embedded_records
            for right in external_records
        ]
        exact_equal = any(left == right for left, right in pairs)
        normalized_equal = any(
            normalize_record(left) == normalize_record(right)
            for left, right in pairs
        )
        if exact_equal:
            category = "exact_match"
        elif normalized_equal:
            category = "metadata_only_difference"
        else:
            category = "content_difference"
        shared_comparison[category] += 1

        embedded_parents = sorted(set(
            item["snippet_parent_id"] or item["parent_id"]
            for item in embedded_records
        ), key=lambda value: "" if value is None else str(value))
        external_parents = sorted(set(
            item["snippet_parent_id"] or item["parent_id"]
            for item in external_records
        ), key=lambda value: "" if value is None else str(value))
        parent_match = bool(set(embedded_parents) & set(external_parents))
        if not parent_match:
            parent_mismatches.append(reply_id)

        shared_details.append({
            "id": reply_id,
            "embedded_occurrences": len(embedded_records),
            "external_occurrences": len(external_records),
            "comparison": category,
            "embedded_parents": embedded_parents,
            "external_parents": external_parents,
            "parent_match": parent_match,
        })

    embedded_duplicate_ids = {
        key: len(value) for key, value in embedded.items() if len(value) > 1
    }
    external_duplicate_ids = {
        key: len(value) for key, value in external.items() if len(value) > 1
    }

    report = {
        "dataset": str(args.root),
        "source_files": {
            "comments_raw": str(comments_files[0]),
            "comment_replies_raw": str(replies_files[0]),
        },
        "embedded": occurrence_summary(embedded),
        "external": occurrence_summary(external),
        "per_parent_reply_counts": parent_stats,
        "cross_source": {
            "shared_unique_ids": len(shared_ids),
            "embedded_only_unique_ids": len(embedded_only),
            "external_only_unique_ids": len(external_only),
            "parent_mismatch_ids": parent_mismatches,
            "record_comparison": dict(shared_comparison),
            "shared_details": shared_details,
        },
        "within_source_duplicate_ids": {
            "embedded": embedded_duplicate_ids,
            "external": external_duplicate_ids,
        },
        "records_without_id": {
            "embedded": embedded_missing_ids,
            "external": external_missing_ids,
        },
    }

    print("=== Reply ID duplicate audit (read-only) ===")
    print("Dataset:", args.root)
    print("Embedded replies: {occurrences} occurrences / {unique_ids} unique IDs / "
          "{duplicate_ids} IDs repeated ({extra_occurrences} extra occurrences)".format(
              **report["embedded"]))
    print("External replies: {occurrences} occurrences / {unique_ids} unique IDs / "
          "{duplicate_ids} IDs repeated ({extra_occurrences} extra occurrences)".format(
              **report["external"]))
    print("Shared IDs across sources:", len(shared_ids))
    print("Embedded-only IDs:", len(embedded_only))
    print("External-only IDs:", len(external_only))
    print("Shared ID record comparison:")
    for category in ("exact_match", "metadata_only_difference", "content_difference"):
        print("  {}: {}".format(category, shared_comparison.get(category, 0)))
    print("Shared IDs with parent mismatch:", len(parent_mismatches))
    print("Per-parent reply count audit:")
    print("  Parents:", parent_stats["parent_count"])
    print("  Embedded reply limit:", parent_stats["embedded_reply_limit"])
    for category, count in sorted(parent_stats["classification_counts"].items()):
        print("  {}: {}".format(category, count))
    for parent in parent_stats["parents"]:
        if parent["external_only_reply_count"]:
            print(
                "  parent={parent_id}: total={total_reply_count}, "
                "embedded={embedded_reply_count}, external={external_reply_count}, "
                "external_only={external_only_reply_count}, "
                "reported_gap={expected_not_embedded_count}, "
                "gap_match={external_only_matches_reported_gap}, "
                "classification={classification}".format(**parent)
            )
    print("Records without ID: embedded={}, external={}".format(
        embedded_missing_ids, external_missing_ids
    ))

    if embedded_duplicate_ids:
        print("Repeated IDs within embedded source:")
        for reply_id, count in sorted(embedded_duplicate_ids.items()):
            print("  {}: {} occurrences".format(reply_id, count))
    if external_duplicate_ids:
        print("Repeated IDs within external source:")
        for reply_id, count in sorted(external_duplicate_ids.items()):
            print("  {}: {} occurrences".format(reply_id, count))

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        with args.json_out.open("w", encoding="utf-8") as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        print("JSON report written to:", args.json_out)


if __name__ == "__main__":
    main()
