# Skill Compiler

Antigravity Skills Compiler - ネストされたスキル構造をフラットな形式にコンパイルするツール

## 概要

Antigravityではスキルはフラットなディレクトリ構造（`.agent/skills/スキル名/`）でしか認識されませんが、開発時はカテゴリごとにネストした構造で管理したい場合があります。

このツールは、開発用のネスト構造（`skills-src/カテゴリ/スキル名/`）をAntigravityが認識できるフラット構造にコンパイルします。

### 変換例

```
skills-src/
├── orchestrators/
│   └── learn-your-way/      →  orchestrator-learn-your-way/
├── tools/
│   └── code-reviewer/       →  tool-code-reviewer/
└── my-standalone-skill/     →  my-standalone-skill/
```

## インストール

```bash
# uvを使用（推奨）
uv pip install -e .

# または pip
pip install -e .
```

## クイックスタート

```bash
# スキルをコンパイル
skill-compiler compile --source skills-src --output .agent/skills

# 検証のみ実行
skill-compiler validate --source skills-src

# ドライランモード（実際には出力しない）
skill-compiler compile --dry-run

# 新しいスキルの雛形を作成
skill-compiler init my-new-skill --category tools

# 依存関係グラフを生成
skill-compiler graph --format mermaid
```

## コマンド

### `compile`

ソーススキルをコンパイルして出力します。

```bash
skill-compiler compile [OPTIONS]

Options:
  -s, --source PATH   ソースディレクトリ [default: skills-src]
  -o, --output PATH   出力ディレクトリ [default: .agent/skills]
  -c, --config PATH   設定ファイル
  --dry-run           実際には出力しない
  --only TEXT         特定のスキルのみ処理
```

### `validate`

スキルの検証のみを実行します。

```bash
skill-compiler validate [OPTIONS]

Options:
  -s, --source PATH   ソースディレクトリ
  -c, --config PATH   設定ファイル
```

### `init`

新しいスキルの雛形を生成します。

```bash
skill-compiler init SKILL_NAME [OPTIONS]

Options:
  -c, --category TEXT   カテゴリ名
  -s, --source PATH     ソースディレクトリ
```

### `graph`

依存関係グラフを生成します。

```bash
skill-compiler graph [OPTIONS]

Options:
  -s, --source PATH       ソースディレクトリ
  -f, --format [mermaid|dot]  出力形式 [default: mermaid]
```

### `clean`

コンパイル済みスキルを削除します。

```bash
skill-compiler clean [OPTIONS]

Options:
  -o, --output PATH   出力ディレクトリ
  -f, --force         確認なしで削除
```

## 設定ファイル

`_config.yaml` で詳細な設定が可能です：

```yaml
# 入出力
source_dir: skills-src
output_dir: .agent/skills

# ビルド設定
clean_build: true      # 出力前にディレクトリをクリーン
dry_run: false

# 命名規則
separator: "-"               # カテゴリとスキル名の区切り
singularize_category: true   # orchestrators → orchestrator
add_category_prefix: true    # カテゴリプレフィックスを追加

# カテゴリマッピング
category_map:
  utils: utility

# 保護対象（クリーン時に削除しない）
protected_prefixes:
  - "_"
  - "user-"
```

## バリデーション

以下のバリデーションが実行されます：

- **NAME001**: 名前重複チェック
- **FIELD001**: 必須フィールド（description）の確認
- **CAT001**: ディレクトリとfrontmatterのカテゴリ整合性
- **DEP001**: 依存スキルの存在確認
- **DEP002**: 循環依存の検出

## 開発

```bash
# 開発環境のセットアップ
uv sync

# テスト実行
uv run pytest

# リントチェック
uv run ruff check src tests

# 型チェック
uv run mypy src
```

## ライセンス

MIT License
