"""第3回: エージェントに持たせるツール。

ここに書いた関数の docstring と型ヒントが、そのままモデルへの「ツールの説明文」になる。
説明文を書き換えると、モデルがツールを使うかどうか・どんな引数で呼ぶかが変わる。
"""

import json
import random
from datetime import datetime
from functools import cache
from pathlib import Path

from app.config import api_error_message

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
# 第3回 宿題: 学習ログの保存先（.gitignore 済みなので共有されない）
LOG_DIR = Path(__file__).resolve().parent.parent / "learning_log"
MAX_RESULTS = 3


@cache
def load_glossary() -> list[dict]:
    with open(DATA_DIR / "glossary.json", encoding="utf-8") as f:
        return json.load(f)["terms"]


def _normalize(text: str) -> str:
    return text.casefold().replace(" ", "").replace("　", "")


def _names(entry: dict) -> list[str]:
    return [_normalize(entry["term"]), _normalize(entry["id"])] + [
        _normalize(a) for a in entry["aliases"]
    ]


def search_glossary(query: str) -> str:
    """講座の用語集から用語を検索し、定義と、どの回で扱うかを返す。

    AIエンジニアリングの用語や、この講座（AIE2026）に固有の言葉について
    答える前に使うこと。query には調べたい用語を1つだけ入れる（例: "LoRA"）。
    """
    q = _normalize(query)
    if not q:
        return "検索語が空です。調べたい用語を1つ指定してください。"
    glossary = load_glossary()

    exact = [e for e in glossary if q in _names(e)]
    # 「r」のような短い別名が何にでも当たらないよう、名前側が短いものは除く
    partial = [
        e for e in glossary
        if e not in exact and any(q in n or (len(n) >= 3 and n in q) for n in _names(e))
    ]
    in_definition = [
        e for e in glossary
        if e not in exact and e not in partial and q in _normalize(e["definition"])
    ]
    hits = (exact + partial + in_definition)[:MAX_RESULTS]

    if not hits:
        return f"用語集に「{query}」は見つかりませんでした。"
    return json.dumps(
        [
            {
                "term": e["term"],
                "lecture": e["lecture"],
                "definition": e["definition"],
                "related": e["related"],
            }
            for e in hits
        ],
        ensure_ascii=False,
    )


def get_lecture_summary(lecture: int) -> str:
    """指定した回（1始まりの整数）の講義の要点を返す。

    「第3回では何を学ぶ？」のように、回の内容や関係を聞かれたときに使う。
    """
    path = DATA_DIR / "lectures" / f"{lecture:02d}.md"
    if not path.exists():
        available = sorted(p.stem for p in (
            DATA_DIR / "lectures").glob("*.md"))
        return f"第{lecture}回の要点はまだありません。用意されている回: {', '.join(available)}"
    return path.read_text(encoding="utf-8")


def make_quiz(lecture: int) -> str:
    """
    指定した回の用語から1つ選び、確認問題と答えを返す。
    「第2回の確認問題を出して」のように、
    復習用の問題を求められたときに使う。
    """

    # 1. load_glossary() から lecture が一致する用語を集める
    candidates = [e for e in load_glossary() if e["lecture"] == lecture]
    if not candidates:
        # TODO(宿題・実装): 引数が範囲外のとき（例：存在しない回）に、分かりやすいメッセージを return で返すようにします
        available = sorted({e["lecture"] for e in load_glossary()})
        return (
            f"第{lecture}回の用語は用語集にありません。"
            f"用語がある回: {', '.join(f'第{n}回' for n in available)}"
        )
        # TODO(宿題・実装): 例外（raise）にした場合は、[tool error] の行に出ます。比較しましょう。
        # raise ValueError(f"第{lecture}回の用語は用語集にありません。")

    # 2. 1 つ選ぶ（random.choice ）
    entry = random.choice(candidates)

    # 3. 問題と答えを文字列で返す（ json.dumps など）
    return json.dumps(
        {
            "lecture": lecture,
            "question": f"次の説明に当てはまる用語は何でしょう？\n{entry['definition']}",
            "answer": entry["term"],
            "aliases": entry["aliases"],
            "related": entry["related"],
        },
        ensure_ascii=False,
    )


def save_learning_log(title: str, content: str) -> str:
    """学習の記録を learning_log/ フォルダに Markdown で保存する。

    ユーザーが「今日学んだことを記録して」「ログに残して」のように
    保存を頼んだときだけ使う。title には記録の短い見出し（例: "LoRAの復習"）、
    content には残したい内容（学んだこと・疑問点など）を入れる。
    同じ日の記録は、その日のファイル（YYYY-MM-DD.md）の末尾に追記される。
    """
    title = title.strip()
    content = content.strip()
    if not title or not content:
        return "title と content の両方を指定してください。"

    now = datetime.now()
    LOG_DIR.mkdir(exist_ok=True)
    path = LOG_DIR / f"{now:%Y-%m-%d}.md"
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"## {now:%H:%M} {title}\n\n{content}\n\n")
    return f"学習ログを保存しました: {path.relative_to(LOG_DIR.parent)}"


def search_materials(query: str) -> str:
    """第1〜3回の本講義資料を検索し、関連ページの本文・タイトル・ページ番号を返す。

    queryに調べたい内容を指定する。
    resultsは質問に近い順の検索結果。neighborsはその前後のページで、説明の続きや前提を補う文脈として付けている。
    neighborsは neighbor_of のページの前後にあたる。答えの根拠になるときだけ引用する。
    """
    from google.genai.errors import APIError
    import sqlite3
    # 第5回宿題（実装）: search() に前後ページを付けた版を使う。前後ページ数は config の RAG_NEIGHBOR_WINDOW
    from app.retrieval import search_with_neighbors

    try:
        return json.dumps(search_with_neighbors(query), ensure_ascii=False)
    except (ValueError, FileNotFoundError, sqlite3.Error) as e:
        return json.dumps({"error": str(e), "results": []}, ensure_ascii=False)
    except APIError as e:
        return json.dumps({"error": api_error_message(e.code), "results": []}, ensure_ascii=False)


def browse_tree(node_id: str | None = None) -> str:
    """目次とページの先頭文を返す。ページIDを指定すると全文を返す。

    最初はnode_idを省略する。続いて返されたIDを指定して目次をたどる。
    """
    from app.retrieval import browse_tree as browse

    try:
        return json.dumps(browse(node_id), ensure_ascii=False)
    except (ValueError, OSError) as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


def search_graph(query: str) -> str:
    """資料を検索し、前後ページ・共通用語をたどって関連ページの本文と引用情報を返す。

    queryに調べたい内容を指定する。
    """
    import sqlite3
    from google.genai.errors import APIError
    from app.retrieval import search_graph as search

    try:
        return json.dumps(search(query), ensure_ascii=False)
    except (ValueError, OSError, sqlite3.Error) as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)
    except APIError as e:
        return json.dumps({"error": api_error_message(e.code)}, ensure_ascii=False)
