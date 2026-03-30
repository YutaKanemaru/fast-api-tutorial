"""
=============================================================================
FastAPI チュートリアル Step 02: Path Parameters（パスパラメータ）
=============================================================================
公式ドキュメント: https://fastapi.tiangolo.com/tutorial/path-params/

【このステップで学ぶこと】
- パスパラメータの宣言方法
- 型アノテーションによるバリデーションと自動変換
- パスの順序の重要性
- Enum を使った定義済み値の制限
- パスを含むパスパラメータ

【実行方法】
    uvicorn 02_path_params:app --reload

【確認方法】
    - http://127.0.0.1:8000/items/42     → int に自動変換
    - http://127.0.0.1:8000/items/foo     → バリデーションエラー
    - http://127.0.0.1:8000/users/me      → 固定パスが先にマッチ
    - http://127.0.0.1:8000/models/alexnet → Enum 値の例
    - http://127.0.0.1:8000/docs          → Swagger UI
=============================================================================
"""

from enum import Enum

from fastapi import FastAPI

app = FastAPI()


# =============================================================================
# 1. 基本的なパスパラメータ
# =============================================================================
# URL のパスに {変数名} を使って、パスパラメータを宣言します。
# Python のフォーマット文字列と同じ構文です。

@app.get("/items/{item_id}")
async def read_item(item_id: int):
    """
    パスパラメータ item_id を int 型で受け取ります。

    【試してみよう】
    ✅ http://127.0.0.1:8000/items/3     → {"item_id": 3}
       値が int に自動変換されます（文字列 "3" → 整数 3）

    ❌ http://127.0.0.1:8000/items/foo   → バリデーションエラー
       "foo" は int に変換できないため、自動でエラーレスポンスが返ります

    ❌ http://127.0.0.1:8000/items/4.2   → バリデーションエラー
       float も int ではないのでエラーになります
    """
    return {"item_id": item_id}


# =============================================================================
# 2. パスの順序が重要！
# =============================================================================
# FastAPI はパスオペレーションを定義順に評価します。
# 固定パス（/users/me）は、パスパラメータ付きパス（/users/{user_id}）より
# 先に定義する必要があります。

@app.get("/users/me")
async def read_user_me():
    """
    現在のユーザー情報を返す固定パス。
    /users/{user_id} より先に定義することで、
    "me" がパスパラメータとして解釈されるのを防ぎます。

    【試してみよう】
    http://127.0.0.1:8000/users/me → {"user_id": "the current user"}
    """
    return {"user_id": "the current user"}


@app.get("/users/{user_id}")
async def read_user(user_id: str):
    """
    特定のユーザーの情報を返します。

    【試してみよう】
    http://127.0.0.1:8000/users/42    → {"user_id": "42"}
    http://127.0.0.1:8000/users/alice → {"user_id": "alice"}
    """
    return {"user_id": user_id}


# =============================================================================
# 3. Enum を使った定義済み値（プリセット値）
# =============================================================================
# パスパラメータに指定できる値を制限したい場合、Enum を使います。
# str を継承することで、API ドキュメントに値が文字列として正しく表示されます。

class ModelName(str, Enum):
    """利用可能な機械学習モデル名"""
    alexnet = "alexnet"
    resnet = "resnet"
    lenet = "lenet"


@app.get("/models/{model_name}")
async def get_model(model_name: ModelName):
    """
    Enum で定義された値のいずれかを受け取ります。

    【試してみよう】
    http://127.0.0.1:8000/models/alexnet → alexnet のメッセージ
    http://127.0.0.1:8000/models/resnet  → resnet のメッセージ
    http://127.0.0.1:8000/models/lenet   → lenet のメッセージ
    http://127.0.0.1:8000/models/other   → バリデーションエラー

    Swagger UI (/docs) ではドロップダウンで選択できます！
    """
    # Enum メンバーとの比較（is を使用）
    if model_name is ModelName.alexnet:
        return {"model_name": model_name, "message": "Deep Learning FTW!"}

    # .value で実際の文字列値を取得して比較
    if model_name.value == "lenet":
        return {"model_name": model_name, "message": "LeCNN all the images"}

    # resnet の場合
    return {"model_name": model_name, "message": "Have some residuals"}


# =============================================================================
# 4. パスを含むパスパラメータ
# =============================================================================
# ファイルパスのように `/` を含む値を受け取りたい場合、
# :path コンバータを使います。

@app.get("/files/{file_path:path}")
async def read_file(file_path: str):
    """
    パスを含むパスパラメータの例。
    `:path` を使うとスラッシュを含む値を受け取れます。

    【試してみよう】
    http://127.0.0.1:8000/files/home/user/myfile.txt
    → {"file_path": "home/user/myfile.txt"}

    http://127.0.0.1:8000/files//home/user/myfile.txt
    → {"file_path": "/home/user/myfile.txt"} （先頭のスラッシュ付き）
    """
    return {"file_path": file_path}


# =============================================================================
# 【まとめ】
# - パスパラメータは {変数名} で URL に埋め込む
# - 型アノテーション (: int, : str) で自動変換 & バリデーション
# - 固定パスはパスパラメータ付きパスより先に定義する
# - Enum で指定可能な値を制限できる
# - :path コンバータでスラッシュを含むパスを受け取れる
# - すべて Swagger UI に自動反映される
# =============================================================================
