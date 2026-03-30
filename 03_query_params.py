"""
=============================================================================
FastAPI チュートリアル Step 03: Query Parameters（クエリパラメータ）
=============================================================================
公式ドキュメント: https://fastapi.tiangolo.com/tutorial/query-params/

【このステップで学ぶこと】
- クエリパラメータの宣言方法
- デフォルト値とオプションパラメータ
- bool 型の自動変換
- パスパラメータとクエリパラメータの組み合わせ
- 必須クエリパラメータ

【実行方法】
    uvicorn 03_query_params:app --reload

【確認方法】
    - http://127.0.0.1:8000/items/              → デフォルト値で取得
    - http://127.0.0.1:8000/items/?skip=2&limit=5 → パラメータ指定
    - http://127.0.0.1:8000/docs                    → Swagger UI
=============================================================================
"""

from fastapi import FastAPI

app = FastAPI()

# サンプルデータ
fake_items_db = [
    {"item_name": "Foo"},
    {"item_name": "Bar"},
    {"item_name": "Baz"},
    {"item_name": "Qux"},
    {"item_name": "Quux"},
]


# =============================================================================
# 1. 基本的なクエリパラメータ
# =============================================================================
# パスに含まれない関数パラメータは、自動的に「クエリパラメータ」として解釈されます。
# クエリパラメータは URL の `?` の後に `key=value` の形式で渡します。
# 複数ある場合は `&` で区切ります。

@app.get("/items/")
async def read_items(skip: int = 0, limit: int = 10):
    """
    クエリパラメータ skip と limit でページネーションを実現。

    【試してみよう】
    http://127.0.0.1:8000/items/
    → デフォルト: skip=0, limit=10 で全件取得

    http://127.0.0.1:8000/items/?skip=1&limit=2
    → 2番目から2件取得: [{"item_name": "Bar"}, {"item_name": "Baz"}]

    http://127.0.0.1:8000/items/?skip=3
    → 4番目以降を取得（limit はデフォルトの 10）
    """
    return fake_items_db[skip: skip + limit]


# =============================================================================
# 2. オプションのクエリパラメータ
# =============================================================================
# デフォルト値を None にすると、オプション（省略可能）になります。

@app.get("/items/{item_id}")
async def read_item(item_id: str, q: str | None = None):
    """
    パスパラメータ + オプションのクエリパラメータ。
    FastAPI は item_id がパスパラメータ、q がクエリパラメータだと
    自動的に判別します。

    【試してみよう】
    http://127.0.0.1:8000/items/abc
    → {"item_id": "abc"}（q は省略）

    http://127.0.0.1:8000/items/abc?q=hello
    → {"item_id": "abc", "q": "hello"}
    """
    if q:
        return {"item_id": item_id, "q": q}
    return {"item_id": item_id}


# =============================================================================
# 3. bool 型のクエリパラメータ変換
# =============================================================================
# bool 型を宣言すると、様々な値が自動的に True/False に変換されます。

@app.get("/items-detail/{item_id}")
async def read_item_detail(
    item_id: str,
    q: str | None = None,
    short: bool = False,
):
    """
    bool 型のクエリパラメータは柔軟に変換されます。

    【試してみよう - 以下はすべて short=True になります】
    http://127.0.0.1:8000/items-detail/foo?short=1
    http://127.0.0.1:8000/items-detail/foo?short=True
    http://127.0.0.1:8000/items-detail/foo?short=true
    http://127.0.0.1:8000/items-detail/foo?short=on
    http://127.0.0.1:8000/items-detail/foo?short=yes

    【short=False の場合（デフォルト）】
    http://127.0.0.1:8000/items-detail/foo
    → description が含まれた長いレスポンス
    """
    item = {"item_id": item_id}
    if q:
        item.update({"q": q})
    if not short:
        item.update(
            {"description": "This is an amazing item that has a long description"}
        )
    return item


# =============================================================================
# 4. 複数のパスパラメータとクエリパラメータ
# =============================================================================
# パスパラメータとクエリパラメータを混在させても、
# FastAPI は名前で自動的に判別します。

@app.get("/users/{user_id}/items/{item_id}")
async def read_user_item(
    user_id: int,
    item_id: str,
    q: str | None = None,
    short: bool = False,
):
    """
    複数のパス & クエリパラメータの組み合わせ。
    宣言の順序は関係ありません（名前で判別されます）。

    【試してみよう】
    http://127.0.0.1:8000/users/1/items/item-abc?q=hello&short=true
    """
    item = {"item_id": item_id, "owner_id": user_id}
    if q:
        item.update({"q": q})
    if not short:
        item.update(
            {"description": "This is an amazing item that has a long description"}
        )
    return item


# =============================================================================
# 5. 必須のクエリパラメータ
# =============================================================================
# デフォルト値を設定しないと、そのクエリパラメータは「必須」になります。

@app.get("/items-required/{item_id}")
async def read_user_item_required(item_id: str, needy: str):
    """
    needy は必須のクエリパラメータです。

    【試してみよう】
    ❌ http://127.0.0.1:8000/items-required/foo
    → エラー: needy が必須なのに指定されていない

    ✅ http://127.0.0.1:8000/items-required/foo?needy=yes
    → {"item_id": "foo", "needy": "yes"}
    """
    item = {"item_id": item_id, "needy": needy}
    return item


# =============================================================================
# 6. 必須・デフォルト値あり・オプションの組み合わせ
# =============================================================================

@app.get("/items-mixed/{item_id}")
async def read_user_item_mixed(
    item_id: str,
    needy: str,            # 必須（デフォルト値なし）
    skip: int = 0,         # デフォルト値あり
    limit: int | None = None,  # オプション（None がデフォルト）
):
    """
    3種類のクエリパラメータの組み合わせ例。

    - needy: 必須の str
    - skip: デフォルト値 0 の int
    - limit: オプションの int（None も可）

    【試してみよう】
    http://127.0.0.1:8000/items-mixed/foo?needy=yes
    → {"item_id": "foo", "needy": "yes", "skip": 0, "limit": null}

    http://127.0.0.1:8000/items-mixed/foo?needy=yes&skip=5&limit=10
    → {"item_id": "foo", "needy": "yes", "skip": 5, "limit": 10}
    """
    item = {
        "item_id": item_id,
        "needy": needy,
        "skip": skip,
        "limit": limit,
    }
    return item


# =============================================================================
# 【まとめ】
# - パスに含まれない関数パラメータ → 自動的にクエリパラメータ
# - デフォルト値あり → 省略可能
# - デフォルト値 None → オプション
# - デフォルト値なし → 必須
# - bool 型は 1, true, on, yes なども True に変換
# - パスパラメータとクエリパラメータは名前で自動判別
# =============================================================================
