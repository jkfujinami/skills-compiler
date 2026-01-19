# SOLID原則に基づくAntigravity Skills設計パターン

## 概要

本ドキュメントは、オブジェクト指向プログラミングの**SOLID原則**をAntigravityのSkills設計に適用するためのガイドラインです。

Antigravityの「Skills」機能は、エージェントの能力を拡張するためのモジュラーな仕組みですが、設計指針がないと肥大化・硬直化しやすくなります。SOLID原則を適用することで、**再利用性**、**保守性**、**拡張性**に優れたスキル群を構築できます。

---

## SOLID原則とは

SOLID原則は、Robert C. Martin（Uncle Bob）が提唱したオブジェクト指向設計の5つの原則です。

| 頭文字 | 原則名 | 概要 |
| :---: | :--- | :--- |
| **S** | Single Responsibility Principle (単一責任の原則) | クラスは1つの責務だけを持つべき |
| **O** | Open/Closed Principle (開放閉鎖の原則) | 拡張に対して開き、修正に対して閉じるべき |
| **L** | Liskov Substitution Principle (リスコフの置換原則) | 派生型は基底型と置換可能であるべき |
| **I** | Interface Segregation Principle (インターフェース分離の原則) | クライアントに不要なインターフェースへの依存を強制しない |
| **D** | Dependency Inversion Principle (依存性逆転の原則) | 具体ではなく抽象に依存すべき |

---

## 各原則のSkills設計への適用

### S: 単一責任の原則 (Single Responsibility)

> **1つのスキルは、1つの責務だけを持つべきである。**

#### オブジェクト指向での意味
クラスを変更する理由は1つだけであるべき。複数の責務を持つクラスは、1つの変更が他の機能に影響を与えるリスクがある。

#### スキル設計への適用

**❌ 悪い例：巨大な「何でもスキル」**
```
learn-your-way/
└── SKILL.md  # パーソナライズ、マインドマップ生成、スライド生成、クイズ生成を全て含む
```
このスキルを変更する理由が複数存在する（マインドマップのフォーマット変更、クイズの難易度調整など）。

**✅ 良い例：単一責任のスキル群**
```
personalize-content/   # 責務：コンテンツのパーソナライズ
generate-mindmap/      # 責務：マインドマップ生成
generate-slides/       # 責務：スライド生成
generate-quiz/         # 責務：クイズ生成
```
各スキルは1つの責務だけを持ち、変更理由は1つだけになる。

#### 判断基準
スキルを設計する際、以下を自問する：
- 「このスキルを変更する理由は何通りあるか？」
- 「このスキルの説明を "〜と〜と〜をする" と書いていないか？」

---

### O: 開放閉鎖の原則 (Open/Closed)

> **スキルは拡張に対して開いており、修正に対して閉じているべきである。**

#### オブジェクト指向での意味
既存のコードを変更せずに、新しい機能を追加できるように設計すべき。

#### スキル設計への適用

**❌ 悪い例：新機能のたびに既存スキルを修正**
```markdown
# generate-view スキル
## 対応フォーマット
- mindmap: mermaid形式で出力
- slides: Markdown形式で出力
- podcast: (新規追加のため、このスキルを編集する必要がある)
```

**✅ 良い例：新機能は新規スキルとして追加**
```
generate-mindmap/   # 既存：変更なし
generate-slides/    # 既存：変更なし
generate-podcast/   # 新規追加：既存スキルに影響なし
```

#### 実践方法
- **カテゴリ（後述）** を定義し、新しいスキルはそのカテゴリの「実装」として追加する。
- オーケストレーターは具体的なスキル名ではなく、カテゴリを参照する（依存性逆転と連携）。

---

### L: リスコフの置換原則 (Liskov Substitution)

> **同じカテゴリに属するスキルは、互いに置換可能であるべきである。**

#### オブジェクト指向での意味
派生クラスのオブジェクトは、基底クラスのオブジェクトと同じように振る舞えるべき。

#### スキル設計への適用

同じ「役割」を持つスキルは、**共通のインターフェース（入出力の約束事）** を守る必要がある。

**例：`view-generator` カテゴリ**

このカテゴリに属するスキルは、全て以下の契約を満たす：

| 項目 | 定義 |
| :--- | :--- |
| **入力** | テキストコンテンツ（Markdown形式推奨） |
| **出力** | 変換されたコンテンツ（形式はスキルにより異なる） |
| **責務** | コンテンツの「表現形式」を変換する。内容の「意味」は変えない。 |

**実装スキル（置換可能）:**
- `generate-mindmap`: 入力 → Mermaid形式
- `generate-slides`: 入力 → Markdownスライド
- `generate-visual`: 入力 → 画像ファイル

オーケストレーターは「view-generatorカテゴリのスキルを1つ呼び出す」という形で指示でき、どのスキルでも正しく動作する。

---

### I: インターフェース分離の原則 (Interface Segregation)

> **スキルは、必要最小限の入力だけを要求すべきである。**

#### オブジェクト指向での意味
クライアントは、使用しないメソッドへの依存を強制されるべきではない。

#### スキル設計への適用

**❌ 悪い例：過剰な入力を要求**
```markdown
# generate-mindmap スキル
## 必要な入力
- 対象コンテンツ
- ユーザーの興味（例：ゲーム） ← マインドマップ生成には不要
- ユーザーの学年レベル ← マインドマップ生成には不要
- クイズの出題数 ← 完全に無関係
```

**✅ 良い例：必要最小限の入力**
```markdown
# generate-mindmap スキル
## 必要な入力
- 対象コンテンツ

## オプション入力
- 階層の深さ（デフォルト: 3）
- 出力形式（デフォルト: mermaid）
```

#### 実践方法
- スキルの `SKILL.md` に「必須入力」と「オプション入力」を明確に分ける。
- パーソナライゼーション情報は、それを必要とするスキル（`personalize-content`）だけが要求する。

---

### D: 依存性逆転の原則 (Dependency Inversion)

> **高レベルのスキル（オーケストレーター）は、低レベルのスキルの具体的な実装ではなく、抽象（カテゴリ・役割）に依存すべきである。**

#### オブジェクト指向での意味
上位モジュールは下位モジュールに依存すべきではない。両者は抽象に依存すべき。

#### スキル設計への適用

**❌ 悪い例：具体的なスキル名に依存**
```markdown
# learn-your-way (Orchestrator)
## ワークフロー
3. `generate-mindmap` スキルを呼び出す
4. `generate-slides` スキルを呼び出す
5. `generate-quiz` スキルを呼び出す
```
新しいビュー生成スキル（`generate-podcast`）を追加するたびに、オーケストレーターを修正する必要がある。

**✅ 良い例：抽象（カテゴリ）に依存**
```markdown
# learn-your-way (Orchestrator)
## ワークフロー
3. ユーザーの希望に応じて、**view-generator カテゴリ**のスキルを1つ以上呼び出す。
   - 構造的な概要には: マインドマップ生成系スキル
   - プレゼン形式には: スライド生成系スキル
   - 視覚的な補助には: 画像生成系スキル
4. **assessor カテゴリ**のスキルを呼び出して理解度を評価する。
```

---

## スキルカテゴリの定義

SOLID原則（特にL, I, D）を実践するため、スキルを**カテゴリ**で分類し、各カテゴリに**インターフェース（契約）**を定義します。

### カテゴリ一覧

| カテゴリ名 | 責務 | インターフェース |
| :--- | :--- | :--- |
| `personalizer` | コンテンツをユーザー属性に合わせて書き換える | 入力: コンテンツ + ユーザー属性 → 出力: パーソナライズ済みコンテンツ |
| `view-generator` | コンテンツを特定の表現形式に変換する | 入力: コンテンツ → 出力: 変換済みコンテンツ |
| `assessor` | 学習内容の理解度を測る評価を生成する | 入力: コンテンツ + レベル → 出力: 評価問題 + フィードバック |
| `orchestrator` | 複数のスキルを連携させてワークフローを実行する | 入力: ユーザー要求 → 出力: 統合された成果物 |

### カテゴリごとのスキル例

```
.agent/skills/
├── orchestrators/
│   └── learn-your-way/
│       └── SKILL.md
├── personalizers/
│   └── personalize-content/
│       └── SKILL.md
├── view-generators/
│   ├── generate-mindmap/
│   │   └── SKILL.md
│   ├── generate-slides/
│   │   └── SKILL.md
│   └── generate-visual/
│       └── SKILL.md
└── assessors/
    ├── generate-quiz/
    │   └── SKILL.md
    └── generate-exercise/
        └── SKILL.md
```

---

## オーケストレーターパターン

複数のスキルを連携させる「オーケストレーター」は、以下のパターンで設計します。

### 構造

```mermaid
graph TD
    A[Orchestrator: learn-your-way] --> B[Personalizer: personalize-content]
    A --> C[View Generator: generate-mindmap]
    A --> D[View Generator: generate-slides]
    A --> E[View Generator: generate-visual]
    A --> F[Assessor: generate-quiz]
```

### SKILL.md テンプレート

```markdown
---
name: learn-your-way
description: Orchestrates a personalized learning experience by coordinating multiple specialized skills.
---

# Learn Your Way - オーケストレーター

このスキルは、複数の専門スキルを連携させて、包括的でパーソナライズされた学習体験を提供します。

## 前提条件
- 対象となるコンテンツ（ファイルパスまたはテキスト）
- ユーザーの習熟度レベル（オプション）
- ユーザーの興味・関心（オプション）

## ワークフロー

### Step 1: ユーザーニーズの把握
対象コンテンツと、ユーザーの属性（レベル、興味）を確認する。不足している場合はユーザーに質問する。

### Step 2: コンテンツのパーソナライズ
`personalizer` カテゴリのスキル（例: personalize-content）を適用し、コンテンツをユーザーに最適化する。

### Step 3: マルチビュー生成
ユーザーの希望を確認し、`view-generator` カテゴリのスキルを1つ以上適用する：
- 構造的な概要が必要な場合 → マインドマップ生成スキル
- プレゼン形式が必要な場合 → スライド生成スキル
- 視覚的な補助が必要な場合 → 画像生成スキル

### Step 4: 理解度評価
学習の締めくくりとして、`assessor` カテゴリのスキル（例: generate-quiz）を適用し、インタラクティブな評価を行う。

## 注意事項
- 各ステップは独立しており、ユーザーが特定のステップをスキップしたい場合は対応する。
- 具体的なスキル名ではなく、カテゴリ（役割）を意識して連携を行う。
```

---

## 連鎖呼び出しの仕組み

Antigravityでは、スキルが直接他のスキルを「呼び出す」のではなく、エージェントがコンテキストに応じて適切なスキルを選択します。

オーケストレーターの `SKILL.md` に「次は〇〇カテゴリのスキルを適用せよ」と記述することで、エージェントは自律的に適切なスキルを発見・実行します。

### 連鎖のフロー

```
ユーザー: 「このコードをRPGゲームに例えて解説して」
    ↓
エージェント: learn-your-way スキルを発見・有効化
    ↓
learn-your-way: 「personalize-contentを適用せよ」と指示
    ↓
エージェント: personalize-content スキルを発見・有効化・実行
    ↓
learn-your-way: 「view-generatorカテゴリのスキルを適用せよ」と指示
    ↓
エージェント: generate-mindmap スキルを発見・有効化・実行
    ↓
learn-your-way: 「assessorカテゴリのスキルを適用せよ」と指示
    ↓
エージェント: generate-quiz スキルを発見・有効化・実行
    ↓
完了
```

---

## ベストプラクティスまとめ

| 原則 | Do (推奨) | Don't (非推奨) |
| :--- | :--- | :--- |
| **S** | 1スキル = 1責務 | 「〜と〜と〜をする」スキル |
| **O** | 新機能は新規スキルとして追加 | 既存スキルに機能を継ぎ足す |
| **L** | 同カテゴリのスキルに共通インターフェースを持たせる | スキルごとにバラバラな入出力 |
| **I** | 必要最小限の入力だけを要求 | 使わないパラメータを必須にする |
| **D** | オーケストレーターはカテゴリ（抽象）を参照 | 具体的なスキル名をハードコード |

---

## 参考文献

- Robert C. Martin, "Clean Architecture: A Craftsman's Guide to Software Structure and Design"
- Antigravity Skills Documentation: [skills.md](./Antigravity-Docs-JP/skills.md)
- Learn Your Way Paper: [learn-your-way-paper.md](./Learn-your-way/learn-your-way-paper.md)
