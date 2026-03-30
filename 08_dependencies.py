"""
=============================================================================
FastAPI チュートリアル Step 08: Dependencies（依存性注入）
=============================================================================
公式ドキュメント: https://fastapi.tiangolo.com/tutorial/dependencies/

【このステップで学ぶこと】
- Depends() を使った依存性注入の基本
- 共通パラメータの再利用
- クラスを依存関係として使う
- サブ依存関係（依存関係のネスト）
- パスオペレーションデコレータでの依存関係

【実行方法】
    uvicorn 08_dependencies:app --reload

【確認方法】
    - http://127.0.0.1:8000/docs → Swagger UI で各エンドポイントを試す
=============================================================================
"""

from fastapi import Depends, FastAPI, Header, HTTPException, Query

app = FastAPI()


# =============================================================================
# 1. 依存性注入とは？
# =============================================================================
# 依存性注入（Dependency Injection）は、関数やクラスが必要とするものを
# 外部から「注入」するデザインパターンです。
#
# FastAPI では Depends() を使って:
# - 共通ロジックの再利用
# - データベース接続の共有
# - 認証・認可の処理
# - パラメータのバリデーション
# などを実現できます。


# =============================================================================
# 2. 基本的な依存関数
# =============================================================================
# 共通のクエリパラメータを依存関数として定義し、複数のエンドポイントで再利用。

async def common_parameters(
    q: str | None = None,
    skip: int = 0,
    limit: int = 100,
):
    """
    共通のクエリパラメータを提供する依存関数。
    複数のエンドポイントで同じパラメータセットを使いたい場合に便利。
    """
    return {"q": q, "skip": skip, "limit": limit}


# ----- サンプルデータ -----
fake_items_db = [
    {"item_name": "Foo"},
    {"item_name": "Bar"},
    {"item_name": "Baz"},
    {"item_name": "Qux"},
    {"item_name": "Quux"},
]

fake_users_db = [
    {"username": "alice"},
    {"username": "bob"},
    {"username": "charlie"},
]


@app.get("/items/")
async def read_items(commons: dict = Depends(common_parameters)):
    """
    Depends(common_parameters) で共通パラメータを注入。

    common_parameters 関数のパラメータ（q, skip, limit）が
    このエンドポイントのクエリパラメータとして自動的に追加されます。

    【試してみよう】
    http://127.0.0.1:8000/items/
    http://127.0.0.1:8000/items/?q=hello&skip=1&limit=2
    """
    response = {"items": fake_items_db[commons["skip"]: commons["skip"] + commons["limit"]]}
    if commons["q"]:
        response.update({"q": commons["q"]})
    return response


@app.get("/users/")
async def read_users(commons: dict = Depends(common_parameters)):
    """
    同じ common_parameters 依存関数を使い回し。
    items と同じクエリパラメータが使えます。

    【試してみよう】
    http://127.0.0.1:8000/users/?skip=1&limit=2
    """
    return {"users": fake_users_db[commons["skip"]: commons["skip"] + commons["limit"]]}


# =============================================================================
# 3. クラスを依存関係として使う
# =============================================================================
# クラスの __init__ メソッドが依存関数のように動作します。
# 属性アクセスができるため、辞書よりも便利です。

class CommonQueryParams:
    """クエリパラメータをクラスとして定義"""

    def __init__(
        self,
        q: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ):
        self.q = q
        self.skip = skip
        self.limit = limit


@app.get("/items-class/")
async def read_items_class(commons: CommonQueryParams = Depends(CommonQueryParams)):
    """
    クラスを依存関係として使う例。
    commons.q, commons.skip のように属性アクセスできます。

    # 省略記法: Depends(CommonQueryParams) は Depends() と書けます
    # async def read_items_class(commons: CommonQueryParams = Depends()):

    【試してみよう】
    http://127.0.0.1:8000/items-class/?q=search&skip=1&limit=3
    """
    response = {}
    if commons.q:
        response["q"] = commons.q
    items = fake_items_db[commons.skip: commons.skip + commons.limit]
    response["items"] = items
    return response


# =============================================================================
# 4. サブ依存関係（依存関係のネスト）
# =============================================================================
# 依存関数の中でさらに別の依存関係を使うことができます。

def query_extractor(q: str | None = None):
    """基本のクエリパラメータ"""
    return q


def query_or_cookie_extractor(
    q: str = Depends(query_extractor),
    last_query: str | None = Query(None, alias="last-query"),
):
    """
    サブ依存関係の例。
    query_extractor の結果を使い、さらに処理を追加。
    """
    if not q:
        return last_query
    return q


@app.get("/sub-dependency/")
async def read_query(
    query_or_default: str = Depends(query_or_cookie_extractor),
):
    """
    サブ依存関係の動作確認。

    【試してみよう】
    http://127.0.0.1:8000/sub-dependency/?q=hello
    → {"q_or_cookie": "hello"}

    http://127.0.0.1:8000/sub-dependency/?last-query=cached
    → {"q_or_cookie": "cached"}  (q が無い場合は last-query を使用)
    """
    return {"q_or_cookie": query_or_default}


# =============================================================================
# 5. パスオペレーションデコレータでの依存関係
# =============================================================================
# 依存関数の戻り値が不要だけど、副作用（バリデーション、認証など）が必要な場合。

async def verify_token(x_token: str = Header()):
    """
    ヘッダーの X-Token を検証する依存関数。
    不正なトークンの場合は HTTPException を raise。
    """
    if x_token != "fake-super-secret-token":
        raise HTTPException(status_code=400, detail="X-Token header invalid")


async def verify_key(x_key: str = Header()):
    """
    ヘッダーの X-Key を検証する依存関数。
    """
    if x_key != "fake-super-secret-key":
        raise HTTPException(status_code=400, detail="X-Key header invalid")
    return x_key


# dependencies パラメータでデコレータレベルで依存関係を指定
@app.get(
    "/protected-items/",
    dependencies=[Depends(verify_token), Depends(verify_key)],
)
async def read_protected_items():
    """
    デコレータレベルの依存関係の例。
    X-Token と X-Key ヘッダーが正しくないとアクセスできません。

    依存関数の戻り値はここでは使いません（バリデーションのみ）。

    【Swagger UI で試してみよう】
    1. "Try it out" をクリック
    2. x-token に "fake-super-secret-token" を入力
    3. x-key に "fake-super-secret-key" を入力
    4. Execute

    ❌ 不正なトークン → 400 エラー
    ✅ 正しいトークン → [{"item": "Foo"}, {"item": "Bar"}]
    """
    return [{"item": "Foo"}, {"item": "Bar"}]


# =============================================================================
# 【まとめ】
# - Depends() で依存関数を注入（共通ロジックの再利用）
# - 関数でもクラスでも依存関係として使える
# - 依存関係はネスト可能（サブ依存関係）
# - デコレータの dependencies パラメータで副作用のみの依存関係を指定
# - 認証・認可、パラメータバリデーション、DB接続などに活用
# - Swagger UI にもパラメータが自動的に反映される
# =============================================================================
