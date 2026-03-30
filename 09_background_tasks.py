"""
=============================================================================
FastAPI チュートリアル Step 09: Background Tasks（バックグラウンドタスク）
=============================================================================
公式ドキュメント: https://fastapi.tiangolo.com/tutorial/background-tasks/

【このステップで学ぶこと】
- BackgroundTasks を使った非同期タスクの実行
- レスポンス返却後のバックグラウンド処理
- 複数のバックグラウンドタスクの登録
- 依存関係でのバックグラウンドタスク

【実行方法】
    uvicorn 09_background_tasks:app --reload

【確認方法】
    - http://127.0.0.1:8000/docs → Swagger UI で各エンドポイントを試す
    - ターミナルのログ出力を確認
    - log.txt ファイルの内容を確認
=============================================================================
"""

from fastapi import BackgroundTasks, Depends, FastAPI

app = FastAPI()


# =============================================================================
# 1. バックグラウンドタスクとは？
# =============================================================================
# バックグラウンドタスクは、レスポンスを返した後に実行される処理です。
#
# 使用例:
# - メール送信（送信完了を待たずにレスポンスを返す）
# - ログの書き込み
# - 時間のかかるデータ処理
# - 通知の送信
#
# 注意: 重い処理には Celery などのタスクキューの利用を検討してください。


# =============================================================================
# 2. 基本的なバックグラウンドタスク
# =============================================================================

def write_log(message: str):
    """
    バックグラウンドで実行されるタスク関数。
    ファイルにログを書き込みます。
    """
    with open("log.txt", mode="a", encoding="utf-8") as f:
        f.write(f"{message}\n")
    print(f"[Background] ログを書き込みました: {message}")


@app.post("/send-notification/{email}")
async def send_notification(email: str, background_tasks: BackgroundTasks):
    """
    メール通知を送信する例（実際にはログファイルに書き込み）。

    BackgroundTasks をパラメータとして受け取り、
    add_task() でバックグラウンドタスクを登録します。

    レスポンスはタスクの完了を待たずにすぐ返されます。

    【Swagger UI で試してみよう】
    1. POST /send-notification/user@example.com を実行
    2. レスポンスがすぐに返ることを確認
    3. ターミナルのログ出力を確認
    4. プロジェクトディレクトリに log.txt が作成されたか確認
    """
    # バックグラウンドタスクを登録
    background_tasks.add_task(
        write_log,  # 実行する関数
        f"notification sent to {email}",  # 関数に渡す引数
    )
    return {"message": "Notification sent in the background"}


# =============================================================================
# 3. 複数のバックグラウンドタスク
# =============================================================================

def write_notification(email: str, message: str = ""):
    """通知をログファイルに書き込む"""
    with open("log.txt", mode="a", encoding="utf-8") as f:
        f.write(f"notification for {email}: {message}\n")
    print(f"[Background] 通知を書き込みました: {email}")


def send_analytics(event: str):
    """分析データを送信する（模擬）"""
    with open("log.txt", mode="a", encoding="utf-8") as f:
        f.write(f"analytics event: {event}\n")
    print(f"[Background] 分析イベントを送信しました: {event}")


@app.post("/items/{item_id}/notify")
async def notify_item_update(
    item_id: int,
    email: str,
    background_tasks: BackgroundTasks,
):
    """
    複数のバックグラウンドタスクを登録する例。
    タスクは登録した順番に実行されます。

    【Swagger UI で試してみよう】
    POST /items/42/notify?email=user@example.com
    → 2つのバックグラウンドタスクが順番に実行されます
    """
    # タスク1: 通知を書き込み
    background_tasks.add_task(
        write_notification,
        email,
        message=f"Item {item_id} has been updated",
    )
    # タスク2: 分析イベントを送信
    background_tasks.add_task(
        send_analytics,
        f"item_updated:{item_id}",
    )

    return {"message": f"Notifications for item {item_id} are being processed"}


# =============================================================================
# 4. 依存関数でのバックグラウンドタスク
# =============================================================================
# 依存関数の中でもバックグラウンドタスクを追加できます。

def write_internal_log(background_tasks: BackgroundTasks, q: str | None = None):
    """
    依存関数内でバックグラウンドタスクを追加する例。
    """
    if q:
        message = f"query received: {q}"
        background_tasks.add_task(write_log, message)
    return q


@app.post("/items-log/")
async def create_item_with_log(
    q: str = Depends(write_internal_log),
):
    """
    依存関数がバックグラウンドタスクを追加する例。

    【Swagger UI で試してみよう】
    POST /items-log/?q=hello
    → レスポンス返却後にバックグラウンドでログが書き込まれます
    """
    return {"q": q, "message": "Item created with background logging"}


# =============================================================================
# 5. ログファイルの確認用エンドポイント
# =============================================================================

@app.get("/logs")
async def read_logs():
    """
    log.txt の内容を確認するためのエンドポイント。

    【試してみよう】
    http://127.0.0.1:8000/logs
    → これまでのバックグラウンドタスクで書き込まれたログが表示されます
    """
    try:
        with open("log.txt", mode="r", encoding="utf-8") as f:
            content = f.read()
        return {"logs": content.split("\n")}
    except FileNotFoundError:
        return {"logs": [], "message": "No logs yet. Try sending some notifications first!"}


@app.delete("/logs")
async def clear_logs():
    """
    log.txt をクリアするエンドポイント。

    【試してみよう】
    DELETE http://127.0.0.1:8000/logs → ログファイルをクリア
    """
    with open("log.txt", mode="w", encoding="utf-8") as f:
        f.write("")
    return {"message": "Logs cleared"}


# =============================================================================
# 【まとめ】
# - BackgroundTasks をパラメータとして受け取る
# - add_task(関数, *引数) でバックグラウンドタスクを登録
# - レスポンスが先に返され、タスクは後から実行される
# - 複数のタスクを登録可能（順番に実行）
# - 依存関数内でもバックグラウンドタスクを追加できる
# - 重い処理には Celery などのタスクキューを検討
# =============================================================================
