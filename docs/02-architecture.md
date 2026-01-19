# Skill Compiler - アーキテクチャ設計

## システム概要

### コンポーネント図

```
┌─────────────────────────────────────────────────────────────────────┐
│                         SKILL COMPILER                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐             │
│  │   CLI       │───►│   Core      │───►│   Output    │             │
│  │   Module    │    │   Engine    │    │   Module    │             │
│  └─────────────┘    └──────┬──────┘    └─────────────┘             │
│                            │                                        │
│         ┌──────────────────┼──────────────────┐                    │
│         │                  │                  │                    │
│         ▼                  ▼                  ▼                    │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐             │
│  │  Discovery  │    │  Validator  │    │ Transformer │             │
│  │  Service    │    │  Service    │    │  Service    │             │
│  └─────────────┘    └─────────────┘    └─────────────┘             │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                     Config Manager                          │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## コアモジュール

### 1. CLI Module

**責務**: コマンドライン引数のパースとユーザーインタラクション

```
skill-compiler <command> [options]

Commands:
  compile     ソーススキルをコンパイル
  validate    ソーススキルの検証のみ実行
  graph       依存関係グラフを生成
  init        新しいスキルの雛形を生成
  clean       コンパイル済みスキルを削除

Options:
  --config    設定ファイルのパス（デフォルト: _config.yaml）
  --dry-run   実際には出力しない
  --verbose   詳細ログを出力
  --only      特定のスキルのみ処理
```

### 2. Core Engine

**責務**: コンパイルパイプラインの制御

```python
class CompilerEngine:
    """
    コンパイルパイプラインを制御するメインエンジン
    """

    def __init__(
        self,
        config: CompilerConfig,
        discovery: DiscoveryService,
        validator: ValidatorService,
        transformer: TransformerService,
        output: OutputService,
    ):
        self.config = config
        self.discovery = discovery
        self.validator = validator
        self.transformer = transformer
        self.output = output

    def compile(self) -> CompileResult:
        # Phase 1: Discovery
        skills = self.discovery.discover()

        # Phase 2: Validation
        validation_result = self.validator.validate(skills)
        if validation_result.has_errors:
            return CompileResult.failed(validation_result.errors)

        # Phase 3: Transformation
        transformed = self.transformer.transform(skills)

        # Phase 4: Output
        self.output.write(transformed)

        return CompileResult.success(
            skills=transformed,
            warnings=validation_result.warnings
        )
```

### 3. Discovery Service

**責務**: ソースディレクトリからスキルを検出

```python
class DiscoveryService:
    """
    skills-src/ を探索してスキルを検出する
    """

    def discover(self) -> list[SourceSkill]:
        """
        SKILL.md を持つ全てのディレクトリを検出
        """
        pass

    def parse_skill(self, path: Path) -> SourceSkill:
        """
        SKILL.md をパースしてSourceSkillオブジェクトを生成
        """
        pass
```

### 4. Validator Service

**責務**: スキルの検証

```python
class ValidatorService:
    """
    スキルのバリデーションを実行
    """

    def __init__(self, validators: list[SkillValidator]):
        self.validators = validators

    def validate(self, skills: list[SourceSkill]) -> ValidationResult:
        """
        全てのバリデータを実行
        """
        errors = []
        warnings = []

        for validator in self.validators:
            result = validator.validate(skills)
            errors.extend(result.errors)
            warnings.extend(result.warnings)

        return ValidationResult(errors=errors, warnings=warnings)
```

### 5. Transformer Service

**責務**: ソーススキルをコンパイル済みスキルに変換

```python
class TransformerService:
    """
    SourceSkill を CompiledSkill に変換
    """

    def transform(self, skills: list[SourceSkill]) -> list[CompiledSkill]:
        """
        各スキルを変換
        """
        return [self._transform_single(skill, skills) for skill in skills]

    def _transform_single(
        self,
        skill: SourceSkill,
        all_skills: list[SourceSkill]
    ) -> CompiledSkill:
        """
        単一スキルの変換
        """
        # 名前の変換
        new_name = self._generate_compiled_name(skill)

        # Frontmatterの更新
        new_frontmatter = self._update_frontmatter(skill, new_name)

        # 本文内の参照を更新
        new_body = self._update_references(skill.body, all_skills)

        return CompiledSkill(
            name=new_name,
            frontmatter=new_frontmatter,
            body=new_body,
            source=skill,
        )
```

### 6. Output Service

**責務**: コンパイル済みスキルの出力

```python
class OutputService:
    """
    コンパイル済みスキルをファイルシステムに出力
    """

    def write(self, skills: list[CompiledSkill]) -> None:
        """
        スキルを出力ディレクトリに書き出す
        """
        if self.config.clean_build:
            self._clean_output_dir()

        for skill in skills:
            self._write_skill(skill)

    def _write_skill(self, skill: CompiledSkill) -> None:
        """
        単一スキルの出力
        """
        skill_dir = self.output_dir / skill.name
        skill_dir.mkdir(exist_ok=True)

        # SKILL.md を出力
        self._write_skill_md(skill_dir, skill)

        # 付随ディレクトリをコピー
        self._copy_resources(skill_dir, skill.source.path)
```

### 7. Config Manager

**責務**: 設定ファイルの読み込みと管理

```python
@dataclass
class CompilerConfig:
    """
    コンパイラの設定
    """
    # 入出力
    source_dir: Path = Path("skills-src")
    output_dir: Path = Path(".agent/skills")

    # ビルド設定
    clean_build: bool = True
    dry_run: bool = False

    # 命名規則
    separator: str = "-"
    singularize_category: bool = True
    add_category_prefix: bool = True

    # カテゴリマッピング
    category_map: dict[str, str] = field(default_factory=dict)

    # 保護対象
    protected_prefixes: list[str] = field(default_factory=lambda: ["_", "user-"])
```

---

## データモデル

### SourceSkill

```python
@dataclass
class SourceSkill:
    """
    ソースディレクトリ内のスキル
    """
    path: Path                    # スキルディレクトリのパス
    category: str | None          # カテゴリ名（ディレクトリから推論）
    original_name: str            # 元のスキル名
    frontmatter: dict[str, Any]   # YAML frontmatter
    body: str                     # SKILL.md の本文

    @property
    def description(self) -> str:
        return self.frontmatter.get("description", "")

    @property
    def depends_on(self) -> list[str]:
        return self.frontmatter.get("depends_on", [])
```

### CompiledSkill

```python
@dataclass
class CompiledSkill:
    """
    コンパイル済みスキル
    """
    name: str                     # コンパイル後の名前
    frontmatter: dict[str, Any]   # 更新された frontmatter
    body: str                     # 更新された本文
    source: SourceSkill           # 元のソーススキル

    def to_skill_md(self) -> str:
        """
        SKILL.md 形式の文字列を生成
        """
        fm_str = yaml.dump(self.frontmatter, allow_unicode=True)
        return f"---\n{fm_str}---\n\n{self.body}"
```

### ValidationResult

```python
@dataclass
class ValidationResult:
    """
    バリデーション結果
    """
    errors: list[ValidationError]
    warnings: list[ValidationWarning]

    @property
    def has_errors(self) -> bool:
        return len(self.errors) > 0

    @property
    def is_valid(self) -> bool:
        return not self.has_errors
```

---

## ディレクトリ構造

### プロジェクト構造

```
skill-compiler/
├── pyproject.toml              # プロジェクト設定
├── README.md
│
├── src/
│   └── skill_compiler/
│       ├── __init__.py
│       ├── __main__.py         # エントリーポイント
│       │
│       ├── cli/                # CLI Module
│       │   ├── __init__.py
│       │   ├── commands.py
│       │   └── formatters.py
│       │
│       ├── core/               # Core Engine
│       │   ├── __init__.py
│       │   ├── engine.py
│       │   └── result.py
│       │
│       ├── services/           # Services
│       │   ├── __init__.py
│       │   ├── discovery.py
│       │   ├── validator.py
│       │   ├── transformer.py
│       │   └── output.py
│       │
│       ├── validators/         # Individual Validators
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── name_validator.py
│       │   ├── frontmatter_validator.py
│       │   └── dependency_validator.py
│       │
│       ├── models/             # Data Models
│       │   ├── __init__.py
│       │   ├── skill.py
│       │   └── config.py
│       │
│       └── utils/              # Utilities
│           ├── __init__.py
│           ├── yaml_parser.py
│           └── path_utils.py
│
└── tests/
    ├── conftest.py
    ├── test_discovery.py
    ├── test_validator.py
    ├── test_transformer.py
    └── fixtures/
        └── skills-src/
```

---

## 処理フロー詳細

### コンパイルフロー

```mermaid
sequenceDiagram
    participant CLI
    participant Engine
    participant Discovery
    participant Validator
    participant Transformer
    participant Output

    CLI->>Engine: compile()

    Engine->>Discovery: discover()
    Discovery-->>Engine: list[SourceSkill]

    Engine->>Validator: validate(skills)
    Validator-->>Engine: ValidationResult

    alt has errors
        Engine-->>CLI: CompileResult.failed()
    else no errors
        Engine->>Transformer: transform(skills)
        Transformer-->>Engine: list[CompiledSkill]

        Engine->>Output: write(compiled_skills)
        Output-->>Engine: void

        Engine-->>CLI: CompileResult.success()
    end
```

---

## 拡張ポイント

### 1. カスタムバリデータの追加

```python
class CustomValidator(SkillValidator):
    def validate(self, skills: list[SourceSkill]) -> ValidationResult:
        # カスタム検証ロジック
        pass

# 登録
validator_service.register(CustomValidator())
```

### 2. カスタムトランスフォーマーの追加

```python
class CustomTransformer(SkillTransformer):
    def transform(self, skill: SourceSkill) -> SourceSkill:
        # カスタム変換ロジック
        pass

# パイプラインに追加
transformer_service.add_pre_processor(CustomTransformer())
```

### 3. 出力フォーマットの追加

```python
class JsonOutputWriter(OutputWriter):
    def write(self, skill: CompiledSkill, path: Path) -> None:
        # JSON形式で出力
        pass
```

---

## 次のステップ

- [実装計画](./03-implementation-plan.md) を参照
- [SOLID設計ドキュメント](./04-solid-design.md) を参照
