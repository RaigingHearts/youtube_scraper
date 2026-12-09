# -*- coding: utf-8 -*-
"""
YouTube Data API commentThreads.list の order 比較診断スクリプト。

実行場所: youtube_scraper リポジトリのルートディレクトリ
必要ファイル:
  - youtube_scraper-settings.json
  - youtube_scraper-encryption_key.key

APIキーやページトークンは画面・ログ・保存ファイルへ出力しません。
RAWレスポンスは各 order 条件ごとに加工せず保存します。
"""

from __future__ import print_function

import json
import os
import sys
import time
from collections import defaultdict
from datetime import datetime

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from module.manager.secure_settings import settings_manager


VIDEO_ID = "OSFsStp8aSI"
TARGET_COMMENT_ID = "UgxnxtbRCxEllgXcCxJ4AaABAg"
MAX_RESULTS = 100
SLEEP_SECONDS = 0.1

# None は order パラメータ自体を送信しない条件。
ORDER_CASES = (
    ("omitted", None),
    ("time", "time"),
    ("relevance", "relevance"),
)


def load_existing_api_key():
    """既存の暗号化設定を読む。鍵の自動新規生成を避けるため事前確認する。"""
    settings_path = os.path.abspath(settings_manager.SETTINGS_FILE)
    key_path = os.path.abspath(settings_manager.ENCRYPTION_KEY_FILE)

    missing = []
    if not os.path.isfile(settings_path):
        missing.append(settings_path)
    if not os.path.isfile(key_path):
        missing.append(key_path)

    if missing:
        print("必要な既存設定ファイルが見つかりません。")
        for path in missing:
            print("  - " + path)
        print("安全のため、APIキーの再入力や暗号化キーの新規生成は行いません。")
        return None

    settings = settings_manager.load_settings()
    encrypted_key = settings.get("api_key")
    if not isinstance(encrypted_key, str) or not encrypted_key:
        print("設定ファイルに暗号化済みAPIキーがありません。")
        return None

    # settings_manager.decrypt_api_key() は既存キーを読み込んで復号する。
    api_key = settings_manager.decrypt_api_key(encrypted_key)
    if not isinstance(api_key, str) or not api_key:
        print("保存済みAPIキーを復号できませんでした。")
        return None

    return api_key


def extract_comment_id(thread):
    """Raw thread から親コメントIDを安全に取り出す。"""
    if not isinstance(thread, dict):
        return None
    snippet = thread.get("snippet")
    if not isinstance(snippet, dict):
        return None
    comment = snippet.get("topLevelComment")
    if not isinstance(comment, dict):
        return None
    comment_id = comment.get("id")
    return comment_id if isinstance(comment_id, str) else None


def collect_one_order(service, case_name, order_value, output_dir):
    """1条件の全ページを取得し、APIレスポンスをそのまま保存する。"""
    raw_pages = []
    locations = defaultdict(list)
    seen_page_tokens = set()
    page_token = None
    page_number = 0
    total_records = 0

    while True:
        params = {
            "part": "snippet,replies",
            "videoId": VIDEO_ID,
            "maxResults": MAX_RESULTS,
            "textFormat": "plainText",
        }
        if order_value is not None:
            params["order"] = order_value
        if page_token:
            params["pageToken"] = page_token

        page_number += 1
        response = service.commentThreads().list(**params).execute()

        # APIレスポンスオブジェクトを加工せず、ページ単位で保持する。
        raw_pages.append(response)

        items = response.get("items", [])
        if not isinstance(items, list):
            raise RuntimeError(
                "{} page {}: API response items is not a list".format(
                    case_name, page_number
                )
            )

        total_records += len(items)
        for item_number, thread in enumerate(items, start=1):
            comment_id = extract_comment_id(thread)
            if comment_id:
                locations[comment_id].append({
                    "page": page_number,
                    "item": item_number,
                })

        next_token = response.get("nextPageToken")
        if not next_token:
            break

        # 異常なページトークン循環による無限ループを防止する。
        if next_token in seen_page_tokens:
            raise RuntimeError(
                "{}: repeated nextPageToken detected; token value hidden".format(
                    case_name
                )
            )
        seen_page_tokens.add(next_token)
        page_token = next_token
        time.sleep(SLEEP_SECONDS)

    raw_path = os.path.join(
        output_dir,
        "comments_raw_{}_{}.json".format(VIDEO_ID, case_name)
    )
    with open(raw_path, "w", encoding="utf-8") as file_obj:
        json.dump(raw_pages, file_obj, ensure_ascii=False, indent=2)

    duplicate_ids = {
        comment_id: positions
        for comment_id, positions in locations.items()
        if len(positions) > 1
    }

    summary = {
        "case": case_name,
        "order_parameter": (
            "omitted" if order_value is None else order_value
        ),
        "page_count": len(raw_pages),
        "raw_record_count": total_records,
        "unique_parent_comment_id_count": len(locations),
        "duplicate_parent_id_count": len(duplicate_ids),
        "target_comment_occurrences": locations.get(TARGET_COMMENT_ID, []),
        "duplicate_parent_ids": duplicate_ids,
        "raw_file": os.path.basename(raw_path),
    }
    return summary


def main():
    # 作業ディレクトリをリポジトリルートに固定して設定ファイルを誤参照しない。
    repo_root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(repo_root)

    api_key = load_existing_api_key()
    if not api_key:
        return 2

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = os.path.join(
        repo_root, "order_comparison_{}_{}".format(VIDEO_ID, timestamp)
    )
    os.makedirs(output_dir)

    try:
        service = build(
            "youtube",
            "v3",
            developerKey=api_key,
            cache_discovery=False,
        )
    except Exception as error:
        print("YouTube APIサービスを初期化できませんでした: {}".format(
            type(error).__name__
        ))
        return 3
    finally:
        # 以後の通信は service が保持する認証情報を使う。
        # 変数からの参照を早めに外し、表示・保存はしない。
        api_key = None

    summaries = []
    for case_name, order_value in ORDER_CASES:
        print("取得開始: {}".format(case_name))
        try:
            summary = collect_one_order(
                service, case_name, order_value, output_dir
            )
        except HttpError as error:
            status = getattr(getattr(error, "resp", None), "status", None)
            print(
                "API取得エラー: case={}, type={}, HTTP status={}".format(
                    case_name, type(error).__name__, status
                )
            )
            print("エラー本文・URL・認証情報は表示しません。")
            return 4
        except Exception as error:
            print(
                "取得処理エラー: case={}, type={}".format(
                    case_name, type(error).__name__
                )
            )
            return 5

        summaries.append(summary)
        print(
            "完了: pages={}, raw_records={}, duplicate_ids={}, target_occurrences={}".format(
                summary["page_count"],
                summary["raw_record_count"],
                summary["duplicate_parent_id_count"],
                len(summary["target_comment_occurrences"]),
            )
        )
        print("対象コメント位置: {}".format(
            summary["target_comment_occurrences"]
        ))

    summary_path = os.path.join(output_dir, "comparison_summary.json")
    with open(summary_path, "w", encoding="utf-8") as file_obj:
        json.dump(summaries, file_obj, ensure_ascii=False, indent=2)

    print("")
    print("比較取得が完了しました。")
    print("保存先: {}".format(output_dir))
    print("集計: {}".format(summary_path))
    print("APIキーおよびページトークンは保存していません。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
