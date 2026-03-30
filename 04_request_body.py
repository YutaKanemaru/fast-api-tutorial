"""
=============================================================================
FastAPI チュートリアル Step 04: Request Body（リクエストボディ）
=============================================================================
公式ドキュメント: https://fastapi.tiangolo.com/tutorial/body/

【このステップで学ぶこと】
- Pydantic モデルを使ったリクエストボディの定義
- 必須フィールドとオプションフィールド
- リクエストボディ + パスパラメータ
- リクエストボディ + パスパラメータ + クエリパラメータ
- モデルの活用方法

【実行方法】
    uvicorn 04_request_body:app --reload

【確認方法】
    - http://127.0.0.1:8000/docs → Swagger UI で POST/PUT を試す
=============================================================================
"""

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


# =============================================================================
# 1. Pydantic モデルの定義
# =============================================================================
# リクエストボディのデータ構造を Pydantic の BaseModel を継承して定義します。
# 標準の Python 型アノテーションを使います。

class Item(BaseModel):
    """
    アイテムのデータモデル。

    - name: 必須（デフォルト値なし）
    - description: オプション（デフォルト値 None）
    - price: 必須
    - tax: オプション（デフォルト値 None）
    """
    name: str 
    description: str | None = None
    price: float
    tax: float | None = None


# =============================================================================
# 2. 基本的なリクエストボディ
# =============================================================================
# Pydantic モデルを関数パラメータの型として宣言すると、
# FastAPI は自動的にリクエストボディとして解釈します。

@app.post("/items/")
async def create_item(item: Item):
    """
    アイテムを作成します。

    FastAPI は自動的に:
    1. リクエストボディを JSON として読み取り
    2. 対応する型に変換
    3. データをバリデーション
    4. item パラメータに Pydantic モデルとして渡す

    【Swagger UI で試してみよう】
    http://127.0.0.1:8000/docs で "POST /items/" を開き、
    "Try it out" をクリックして以下の JSON を送信:

    {
        "name": "Awesome Item",
        "description": "An amazing item",
        "price": 45.2,
        "tax": 3.5
    }

    description と tax はオプションなので、以下でも OK:
    {
        "name": "Simple Item",
        "price": 29.9
    }
    """
    return item


# =============================================================================
# 3. モデルの活用
# =============================================================================
# Pydantic モデルのインスタンスとして受け取るので、
# 属性に直接アクセスしたり、辞書に変換したりできます。

@app.post("/items-with-tax/")
async def create_item_with_tax(item: Item):
    """
    税込み価格を計算して返す例。
    item.price, item.tax のようにモデルの属性に直接アクセスできます。

    【Swagger UI で試してみよう】
    {
        "name": "Taxed Item",
        "price": 100.0,
        "tax": 10.0
    }
    → {"name": "Taxed Item", "price": 100.0, "tax": 10.0, "price_with_tax": 110.0}
    """
    # model_dump() で辞書に変換
    item_dict = item.model_dump()
    if item.tax is not None:
        price_with_tax = item.price + item.tax
        item_dict.update({"price_with_tax": price_with_tax})
    return item_dict


# =============================================================================
# 4. リクエストボディ + パスパラメータ
# =============================================================================
# パスパラメータとリクエストボディを同時に宣言できます。
# FastAPI は自動的に:
# - パスに含まれるパラメータ → パスパラメータ
# - Pydantic モデル → リクエストボディ
# と判別します。

@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item):
    """
    既存のアイテムを更新します。

    - item_id: パスパラメータ（URL から）
    - item: リクエストボディ（JSON から）

    【Swagger UI で試してみよう】
    PUT /items/42 に以下の JSON:
    {
        "name": "Updated Item",
        "price": 55.0
    }
    → {"item_id": 42, "name": "Updated Item", ...}
    """
    return {"item_id": item_id, **item.model_dump()}


# =============================================================================
# 5. リクエストボディ + パスパラメータ + クエリパラメータ
# =============================================================================
# 3つを同時に使うこともできます。FastAPI は以下のルールで判別します:
# - パスに含まれる → パスパラメータ
# - Pydantic モデル → リクエストボディ
# - 単純な型（int, str, bool など） → クエリパラメータ

@app.put("/items-full/{item_id}")
async def update_item_full(
    item_id: int,           # パスパラメータ
    item: Item,             # リクエストボディ
    q: str | None = None,   # クエリパラメータ
):
    """
    パスパラメータ + リクエストボディ + クエリパラメータの組み合わせ。

    【Swagger UI で試してみよう】
    PUT /items-full/42?q=hello に以下の JSON:
    {
        "name": "Full Item",
        "price": 35.0,
        "tax": 5.0
    }
    → {"item_id": 42, "q": "hello", "name": "Full Item", ...}
    """
    result = {"item_id": item_id, **item.model_dump()}
    if q:
        result.update({"q": q})
    return result


# =============================================================================
# 【まとめ】
# - Pydantic の BaseModel を継承してデータモデルを定義
# - デフォルト値なし → 必須フィールド
# - デフォルト値 None → オプションフィールド
# - FastAPI は自動で JSON → Pydantic モデルに変換 & バリデーション
# - パスパラメータ / リクエストボディ / クエリパラメータは自動判別
# - model_dump() で辞書に変換、属性に直接アクセスも可能
# - Swagger UI で送信する JSON のスキーマも自動生成
# =============================================================================
