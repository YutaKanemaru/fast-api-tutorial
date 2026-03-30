"""
=============================================================================
FastAPI チュートリアル Step 07: Middleware & CORS
=============================================================================
公式ドキュメント:
  - https://fastapi.tiangolo.com/tutorial/middleware/
  - https://fastapi.tiangolo.com/tutorial/cors/

【このステップで学ぶこと】
- ミドルウェアの作成と動作原理
- 処理時間の測定（X-Process-Time ヘッダー）
- CORS（Cross-Origin Resource Sharing）の設定
- ミドルウェアの実行順序

【実行方法】
    uvicorn 07_middleware_cors:app --reload

【確認方法】
    - http://127.0.0.1:8000/
    - ブラウザの開発者ツール → Network タブで X-Process-Time ヘッダーを確認
    - http://127.0.0.1:8000/docs → Swagger UI
=============================================================================
"""

import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()


# =============================================================================
# 1. ミドルウェアとは？
# =============================================================================
# ミドルウェアは、すべてのリクエスト/レスポンスに対して実行される関数です。
#
# リクエストの流れ:
#   クライアント → ミドルウェア → パスオペレーション → ミドルウェア → クライアント
#
# ミドルウェアでできること:
# - リクエストの前処理（認証、ログなど）
# - レスポンスの後処理（ヘッダー追加など）
# - 処理時間の計測


# =============================================================================
# 2. カスタムミドルウェアの作成
# =============================================================================
# @app.middleware("http") デコレータを使ってミドルウェアを定義します。

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """
    すべてのリクエストの処理時間を計測し、
    レスポンスヘッダーに X-Process-Time として追加します。

    引数:
    - request: クライアントからのリクエスト
    - call_next: リクエストを次の処理（パスオペレーション）に渡す関数

    【確認方法】
    ブラウザの開発者ツール（F12）→ Network タブ →
    任意のリクエストを選択 → Response Headers を確認
    → x-process-time ヘッダーが追加されています
    """
    # ----- リクエスト処理前 -----
    start_time = time.perf_counter()

    # リクエストを次の処理に渡す（パスオペレーションが実行される）
    response = await call_next(request)

    # ----- レスポンス処理後 -----
    process_time = time.perf_counter() - start_time
    response.headers["X-Process-Time"] = str(process_time)

    return response


@app.middleware("http")
async def add_custom_header(request: Request, call_next):
    """
    カスタムヘッダーを追加するミドルウェアの例。

    ミドルウェアは複数定義でき、スタック構造で実行されます:
    - リクエスト時: 後に定義したものから先に実行
    - レスポンス時: 先に定義したものから先に実行
    """
    response = await call_next(request)
    response.headers["X-Custom-Header"] = "FastAPI Tutorial"
    return response


# =============================================================================
# 3. CORS の設定
# =============================================================================
# CORS（Cross-Origin Resource Sharing）は、フロントエンドとバックエンドが
# 異なるオリジン（ドメイン、ポートなど）にある場合に必要な設定です。
#
# 例: フロントエンド http://localhost:3000
#     バックエンド   http://localhost:8000
#     → オリジンが異なるため CORS 設定が必要

# 許可するオリジンのリスト
origins = [
    "http://localhost",
    "http://localhost:3000",      # React のデフォルトポート
    "http://localhost:5173",      # Vite のデフォルトポート
    "http://localhost:8080",      # Vue.js のデフォルトポート
]

# CORSMiddleware を追加
app.add_middleware(
    CORSMiddleware,
    # 許可するオリジン（["*"] で全オリジン許可、ただし制限あり）
    allow_origins=origins,
    # Cookie や Authorization ヘッダーを許可
    allow_credentials=True,
    # 許可する HTTP メソッド（["*"] で全メソッド許可）
    allow_methods=["*"],
    # 許可する HTTP ヘッダー（["*"] で全ヘッダー許可）
    allow_headers=["*"],
)


# =============================================================================
# 4. エンドポイント
# =============================================================================

@app.get("/")
async def root():
    """
    ルートエンドポイント。
    ミドルウェアによって X-Process-Time と X-Custom-Header が追加されます。

    【試してみよう】
    http://127.0.0.1:8000/
    → レスポンスヘッダーを確認
    """
    return {"message": "Hello World with Middleware and CORS!"}


@app.get("/slow")
async def slow_endpoint():
    """
    わざと遅いエンドポイント（処理時間計測の確認用）。

    【試してみよう】
    http://127.0.0.1:8000/slow
    → X-Process-Time が約1秒になることを確認
    """
    time.sleep(1)  # 1秒待機
    return {"message": "This was a slow response"}


@app.get("/items/{item_id}")
async def read_item(item_id: int):
    """
    通常のエンドポイント。ミドルウェアは自動的に適用されます。
    """
    return {"item_id": item_id}


# =============================================================================
# 【CORS の補足】
# =============================================================================
# フロントエンドの JavaScript から以下のようなコードでこの API にアクセスできます:
#
# // fetch の例
# fetch("http://localhost:8000/items/42")
#   .then(response => response.json())
#   .then(data => console.log(data));
#
# CORS が設定されていないと、ブラウザがリクエストをブロックします。
# CORS はブラウザのセキュリティ機能で、サーバー間通信には影響しません。
#
# 開発時は ["*"] で全オリジン許可にすることもありますが、
# 本番環境では具体的なオリジンを指定することが推奨されます。
# =============================================================================

# =============================================================================
# 【まとめ】
# - @app.middleware("http") でカスタムミドルウェアを定義
# - call_next(request) でリクエストを次の処理に渡す
# - ミドルウェアはすべてのリクエスト/レスポンスに対して実行される
# - CORSMiddleware でフロントエンドからのクロスオリジンリクエストを許可
# - allow_origins に許可するオリジンを指定
# - ミドルウェアは定義順の逆順で実行される（スタック構造）
# =============================================================================
