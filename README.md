# FastAPI チュートリアル

FastAPI 公式ドキュメント (https://fastapi.tiangolo.com/learn/) に基づいた、
ステップバイステップで学べるハンズオンチュートリアルです。

## セットアップ

### 1. 仮想環境を作成して有効化

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 2. 依存パッケージをインストール

```bash
pip install -r requirements.txt
```

## チュートリアルの構成

各ファイルは独立して実行できます。  
ファイルごとに `uvicorn` でサーバーを起動し、ブラウザや Swagger UI で動作を確認してください。

| # | ファイル | 学べること | 公式ドキュメント |
|---|---------|-----------|----------------|
| 01 | `01_first_steps.py` | Hello World、Swagger UI の確認 | [First Steps](https://fastapi.tiangolo.com/tutorial/first-steps/) |
| 02 | `02_path_params.py` | パスパラメータ、型変換、Enum | [Path Parameters](https://fastapi.tiangolo.com/tutorial/path-params/) |
| 03 | `03_query_params.py` | クエリパラメータ、オプション、型変換 | [Query Parameters](https://fastapi.tiangolo.com/tutorial/query-params/) |
| 04 | `04_request_body.py` | リクエストボディ、Pydantic モデル | [Request Body](https://fastapi.tiangolo.com/tutorial/body/) |
| 05 | `05_response_model.py` | レスポンスモデル、データフィルタリング | [Response Model](https://fastapi.tiangolo.com/tutorial/response-model/) |
| 06 | `06_handling_errors.py` | HTTPException、カスタム例外ハンドラ | [Handling Errors](https://fastapi.tiangolo.com/tutorial/handling-errors/) |
| 07 | `07_middleware_cors.py` | ミドルウェア、CORS 設定 | [Middleware](https://fastapi.tiangolo.com/tutorial/middleware/) / [CORS](https://fastapi.tiangolo.com/tutorial/cors/) |
| 08 | `08_dependencies.py` | 依存性注入（Depends） | [Dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/) |
| 09 | `09_background_tasks.py` | バックグラウンドタスク | [Background Tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/) |

## 実行方法

各ステップのファイルを以下のように実行します：

```bash
uvicorn 01_first_steps:app --reload
```

サーバーが起動したら、ブラウザで以下にアクセスしてください:

- **API の確認**: http://127.0.0.1:8000
- **Swagger UI (対話型ドキュメント)**: http://127.0.0.1:8000/docs
- **ReDoc (代替ドキュメント)**: http://127.0.0.1:8000/redoc

> **ヒント**: `--reload` オプションをつけると、ファイルを編集するたびに自動でリロードされます。

## 学習の進め方

1. 各ファイルのコメントを読みながらコードを理解する
2. `uvicorn` でサーバーを起動する
3. Swagger UI (`/docs`) で API を実際に試す
4. コードを変更して動作の変化を確認する
5. 次のステップに進む
