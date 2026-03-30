"""
=============================================================================
FastAPI チュートリアル Step 05: Response Model（レスポンスモデル）
=============================================================================
公式ドキュメント: https://fastapi.tiangolo.com/tutorial/response-model/

【このステップで学ぶこと】
- 戻り値の型アノテーションによるレスポンスモデル
- response_model パラメータの使い方
- 入力モデルと出力モデルの分離（セキュリティ）
- レスポンスのデータフィルタリング
- response_model_exclude_unset の活用

【実行方法】
    uvicorn 05_response_model:app --reload

【確認方法】
    - http://127.0.0.1:8000/docs → Swagger UI で各エンドポイントを試す
=============================================================================
"""

from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


# =============================================================================
# 1. 戻り値の型アノテーションでレスポンスモデルを定義
# =============================================================================

class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None
    tags: list[str] = []


@app.post("/items/")
async def create_item(item: Item) -> Item:
    """
    戻り値の型アノテーション `-> Item` を使ってレスポンスモデルを定義。

    FastAPI は以下を自動的に行います:
    - レスポンスデータのバリデーション
    - OpenAPI スキーマへの追加（Swagger UI に反映）
    - 宣言されたフィールドのみにフィルタリング

    【Swagger UI で試してみよう】
    {
        "name": "Portal Gun",
        "price": 42.0,
        "tags": ["sci-fi", "gadget"]
    }
    """
    return item


@app.get("/items/")
async def read_items() -> list[Item]:
    """
    リスト型のレスポンスモデル。
    list[Item] のように宣言すると、アイテムのリストを返せます。
    """
    return [
        Item(name="Portal Gun", price=42.0),
        Item(name="Plumbus", price=32.0),
    ]


# =============================================================================
# 2. 入力モデルと出力モデルの分離（セキュリティ上重要！）
# =============================================================================
# パスワードなどの機密情報をレスポンスに含めないよう、
# 入力用と出力用のモデルを分けます。

class UserIn(BaseModel):
    """ユーザー入力モデル（パスワードを含む）"""
    username: str
    password: str
    email: str
    full_name: str | None = None


class UserOut(BaseModel):
    """ユーザー出力モデル（パスワードを含まない！）"""
    username: str
    email: str
    full_name: str | None = None


# 方法 A: response_model パラメータを使う
@app.post("/user/", response_model=UserOut)
async def create_user(user: UserIn) -> Any:
    """
    入力には UserIn（パスワード含む）、出力には UserOut（パスワードなし）を使用。

    response_model=UserOut を指定することで、たとえ関数内で
    パスワードを含むオブジェクトを返しても、レスポンスからは
    自動的にフィルタリングされます。

    【Swagger UI で試してみよう】
    {
        "username": "alice",
        "password": "secret123",
        "email": "alice@example.com",
        "full_name": "Alice Wonderland"
    }
    → パスワードが除外されたレスポンスが返ります！
    """
    # 実際にはここでDBに保存する処理を行う
    return user  # UserIn を返しているが、レスポンスには UserOut のフィールドのみ


# 方法 B: 継承を使う（推奨）
class BaseUser(BaseModel):
    """ベースユーザーモデル"""
    username: str
    email: str
    full_name: str | None = None


class UserCreate(BaseUser):
    """ユーザー作成モデル（ベースを継承してパスワードを追加）"""
    password: str


@app.post("/user-v2/")
async def create_user_v2(user: UserCreate) -> BaseUser:
    """
    継承を使った方法。
    戻り値の型を BaseUser にすることで、password が自動的に除外されます。

    この方法なら response_model パラメータは不要で、
    エディタの型チェックも正しく機能します。
    """
    return user


# =============================================================================
# 3. response_model_exclude_unset の活用
# =============================================================================
# デフォルト値を持つフィールドを、設定されていない場合にレスポンスから除外できます。

class ItemDetail(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float = 10.5
    tags: list[str] = []


items_db = {
    "foo": {"name": "Foo", "price": 50.2},
    "bar": {
        "name": "Bar",
        "description": "The bartenders",
        "price": 62,
        "tax": 20.2,
    },
    "baz": {
        "name": "Baz",
        "description": None,
        "price": 50.2,
        "tax": 10.5,
        "tags": [],
    },
}


@app.get(
    "/items-detail/{item_id}",
    response_model=ItemDetail,
    response_model_exclude_unset=True,
)
async def read_item_detail(item_id: str) -> Any:
    """
    response_model_exclude_unset=True を使うと、
    明示的に設定されていないフィールドはレスポンスから除外されます。

    【試してみよう】
    http://127.0.0.1:8000/items-detail/foo
    → {"name": "Foo", "price": 50.2}
       （description, tax, tags はデフォルト値なので除外）

    http://127.0.0.1:8000/items-detail/bar
    → {"name": "Bar", "description": "The bartenders", "price": 62, "tax": 20.2}
       （明示的に設定された値はすべて含まれる）

    http://127.0.0.1:8000/items-detail/baz
    → {"name": "Baz", "description": null, "price": 50.2, "tax": 10.5, "tags": []}
       （デフォルト値と同じでも、明示的に設定されていれば含まれる）
    """
    return items_db[item_id]


# =============================================================================
# 4. response_model_include / response_model_exclude
# =============================================================================
# 特定のフィールドのみ含めたり除外したりできます。

@app.get(
    "/items-name/{item_id}",
    response_model=ItemDetail,
    response_model_include={"name", "description"},  # name と description のみ
)
async def read_item_name(item_id: str) -> Any:
    """
    response_model_include で指定したフィールドのみ返します。

    【試してみよう】
    http://127.0.0.1:8000/items-name/bar
    → {"name": "Bar", "description": "The bartenders"}
    """
    return items_db[item_id]


@app.get(
    "/items-public/{item_id}",
    response_model=ItemDetail,
    response_model_exclude={"tax"},  # tax を除外
)
async def read_item_public(item_id: str) -> Any:
    """
    response_model_exclude で指定したフィールドを除外します。

    【試してみよう】
    http://127.0.0.1:8000/items-public/bar
    → tax が除外されたレスポンス
    """
    return items_db[item_id]


# =============================================================================
# 【まとめ】
# - 戻り値の型アノテーション (-> Item) でレスポンスモデルを定義
# - response_model パラメータでも定義可能（型が異なる場合に便利）
# - 入力と出力のモデルを分けてセキュリティを確保（パスワード漏洩防止）
# - 継承を使うと型チェックも正しく機能する
# - response_model_exclude_unset で未設定フィールドを除外
# - response_model_include / response_model_exclude で細かく制御
# =============================================================================
