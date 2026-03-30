"""
=============================================================================
FastAPI チュートリアル Step 06: Handling Errors（エラーハンドリング）
=============================================================================
公式ドキュメント: https://fastapi.tiangolo.com/tutorial/handling-errors/

【このステップで学ぶこと】
- HTTPException の使い方
- カスタムヘッダー付きエラー
- カスタム例外ハンドラの作成
- デフォルト例外ハンドラのオーバーライド
- バリデーションエラーのカスタマイズ

【実行方法】
    uvicorn 06_handling_errors:app --reload

【確認方法】
    - http://127.0.0.1:8000/items/foo   → 正常レスポンス
    - http://127.0.0.1:8000/items/bar   → 404 エラー
    - http://127.0.0.1:8000/unicorns/yolo → カスタム例外
    - http://127.0.0.1:8000/docs          → Swagger UI
=============================================================================
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

app = FastAPI()

# サンプルデータ
items = {"foo": "The Foo Wrestlers"}


# =============================================================================
# 1. 基本的な HTTPException の使い方
# =============================================================================
# エラーをクライアントに返すには HTTPException を raise します。
# return ではなく raise であることに注意！（Python の例外として動作）

@app.get("/items/{item_id}")
async def read_item(item_id: str):
    """
    アイテムを取得。存在しない場合は 404 エラー。

    【試してみよう】
    ✅ http://127.0.0.1:8000/items/foo
    → {"item": "The Foo Wrestlers"}

    ❌ http://127.0.0.1:8000/items/bar
    → {"detail": "Item not found"} (404)
    """
    if item_id not in items:
        # raise で例外を投げる（return ではない！）
        raise HTTPException(status_code=404, detail="Item not found")
    return {"item": items[item_id]}


# =============================================================================
# 2. カスタムヘッダー付きエラー
# =============================================================================
# HTTPException には headers パラメータでカスタムヘッダーを追加できます。

@app.get("/items-header/{item_id}")
async def read_item_header(item_id: str):
    """
    カスタムヘッダー付きのエラーレスポンス。

    【試してみよう】
    ❌ http://127.0.0.1:8000/items-header/bar
    → 404 エラー + X-Error ヘッダー
    （ブラウザの開発者ツール > Network タブでヘッダーを確認できます）
    """
    if item_id not in items:
        raise HTTPException(
            status_code=404,
            detail="Item not found",
            headers={"X-Error": "There goes my error"},
        )
    return {"item": items[item_id]}


# =============================================================================
# 3. カスタム例外ハンドラ
# =============================================================================
# 独自の例外クラスを作成し、グローバルなハンドラで処理できます。

class UnicornException(Exception):
    """カスタム例外クラス"""

    def __init__(self, name: str):
        self.name = name


@app.exception_handler(UnicornException)
async def unicorn_exception_handler(request: Request, exc: UnicornException):
    """
    UnicornException が raise された場合のハンドラ。
    どのエンドポイントでも UnicornException が raise されると、
    このハンドラが呼ばれます。
    """
    return JSONResponse(
        status_code=418,
        content={
            "message": f"Oops! {exc.name} did something. There goes a rainbow..."
        },
    )


@app.get("/unicorns/{name}")
async def read_unicorn(name: str):
    """
    カスタム例外の例。

    【試してみよう】
    ✅ http://127.0.0.1:8000/unicorns/alice
    → {"unicorn_name": "alice"}

    ❌ http://127.0.0.1:8000/unicorns/yolo
    → {"message": "Oops! yolo did something. There goes a rainbow..."} (418)
    """
    if name == "yolo":
        raise UnicornException(name=name)
    return {"unicorn_name": name}


# =============================================================================
# 4. デフォルト例外ハンドラのオーバーライド
# =============================================================================
# FastAPI のデフォルトのエラーハンドラをカスタマイズできます。

# HTTPException のハンドラをオーバーライド
# 注意: StarletteHTTPException を使うことで、Starlette 内部のエラーも捕捉
@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
    """HTTPException をプレーンテキストで返すカスタムハンドラ"""
    return PlainTextResponse(
        str(exc.detail),
        status_code=exc.status_code,
    )


# RequestValidationError のハンドラをオーバーライド
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
):
    """
    バリデーションエラーをカスタマイズ。
    エラーの詳細をわかりやすい形式で返します。
    """
    errors = []
    for error in exc.errors():
        errors.append(
            {
                "field": " → ".join(str(loc) for loc in error["loc"]),
                "message": error["msg"],
                "type": error["type"],
            }
        )
    return JSONResponse(
        status_code=422,
        content={
            "message": "入力データにエラーがあります",
            "errors": errors,
        },
    )


# =============================================================================
# 5. バリデーションエラーの確認用エンドポイント
# =============================================================================

class CreateItem(BaseModel):
    title: str
    size: int


@app.post("/validated-items/")
async def create_validated_item(item: CreateItem):
    """
    バリデーションエラーの動作を確認するためのエンドポイント。

    【Swagger UI で試してみよう】
    ✅ 正しいリクエスト:
    {"title": "towel", "size": 5}

    ❌ 不正なリクエスト（size が文字列）:
    {"title": "towel", "size": "XL"}
    → カスタマイズされたバリデーションエラーメッセージが返ります
    """
    return item


@app.get("/validated-items/{item_id}")
async def read_validated_item(item_id: int):
    """
    パスパラメータのバリデーションエラーの確認。

    【試してみよう】
    ✅ http://127.0.0.1:8000/validated-items/42
    → {"item_id": 42}

    ❌ http://127.0.0.1:8000/validated-items/abc
    → バリデーションエラー（プレーンテキスト）

    ❌ http://127.0.0.1:8000/validated-items/3
    → "Nope! I don't like 3." (418)
    """
    if item_id == 3:
        raise HTTPException(status_code=418, detail="Nope! I don't like 3.")
    return {"item_id": item_id}


# =============================================================================
# 【まとめ】
# - HTTPException を raise してエラーレスポンスを返す
# - detail にはどんな JSON 変換可能な値でも渡せる（dict, list など）
# - headers パラメータでカスタムヘッダーを追加
# - @app.exception_handler() でカスタム例外ハンドラを登録
# - StarletteHTTPException でデフォルトの HTTP エラーハンドラをオーバーライド
# - RequestValidationError でバリデーションエラーをカスタマイズ
# =============================================================================
