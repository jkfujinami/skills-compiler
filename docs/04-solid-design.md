# Skill Compiler - SOLID原則に基づく設計

## 概要

本ドキュメントでは、Skill CompilerをSOLID原則に従って設計する方法を詳述する。コンパイラ自体がSOLID原則を体現することで、拡張性と保守性に優れたシステムを構築する。

---

## S: 単一責任の原則 (Single Responsibility Principle)

### 原則
> 「クラスを変更する理由は1つだけであるべき」

### 適用

#### サービスの分離

各サービスは1つの責務だけを持つ：

| サービス | 責務 | 変更理由 |
| :--- | :--- | :--- |
| `DiscoveryService` | スキルの検出 | 検出ロジックの変更時のみ |
| `ValidatorService` | スキルの検証 | バリデーションルールの変更時のみ |
| `TransformerService` | スキルの変換 | 変換ロジックの変更時のみ |
| `OutputService` | スキルの出力 | 出力形式の変更時のみ |

#### バリデータの分離

バリデーションロジックを個別のバリデータクラスに分離：

```python
# ❌ 悪い例：1つのクラスに複数の責務
class Validator:
    def validate(self, skills):
        # 名前チェック
        # フィールドチェック
        # 依存チェック
        # 循環チェック
        pass

# ✅ 良い例：責務ごとにクラスを分離
class NameValidator:
    """名前の重複チェックのみ"""
    def validate(self, skills) -> ValidationResult:
        pass

class FrontmatterValidator:
    """フロントマターの検証のみ"""
    def validate(self, skills) -> ValidationResult:
        pass

class DependencyValidator:
    """依存関係の検証のみ"""
    def validate(self, skills) -> ValidationResult:
        pass
```

#### ユーティリティの分離

横断的な関心事を専用クラスに分離：

```python
class YamlParser:
    """YAMLのパースのみ"""
    pass

class PathResolver:
    """パス解決のみ"""
    pass

class NameNormalizer:
    """名前の正規化のみ"""
    pass
```

---

## O: 開放閉鎖の原則 (Open/Closed Principle)

### 原則
> 「拡張に対して開いており、修正に対して閉じているべき」

### 適用

#### バリデータの拡張

新しいバリデーションルールを追加する際、既存コードを修正せずに新しいバリデータを追加できる：

```python
# 基底クラス（閉じている）
class SkillValidator(ABC):
    @abstractmethod
    def validate(self, skills: list[SourceSkill]) -> ValidationResult:
        pass

# 既存のバリデータ（修正不要）
class NameValidator(SkillValidator):
    def validate(self, skills):
        # 既存ロジック
        pass

# 新しいバリデータ（追加のみ）
class LicenseValidator(SkillValidator):
    """新機能：ライセンスフィールドの検証"""
    def validate(self, skills):
        # 新しいロジック
        pass

# サービスへの登録
validator_service.register(LicenseValidator())
```

#### トランスフォーマーの拡張

変換処理をパイプラインとして構成し、新しい変換を追加可能に：

```python
class TransformPipeline:
    def __init__(self):
        self.pre_processors: list[PreProcessor] = []
        self.post_processors: list[PostProcessor] = []

    def add_pre_processor(self, processor: PreProcessor):
        """新しい前処理を追加（拡張に開いている）"""
        self.pre_processors.append(processor)

    def transform(self, skill: SourceSkill) -> CompiledSkill:
        """コアロジック（修正に閉じている）"""
        for pre in self.pre_processors:
            skill = pre.process(skill)

        compiled = self._core_transform(skill)

        for post in self.post_processors:
            compiled = post.process(compiled)

        return compiled
```

#### 出力フォーマットの拡張

将来的に異なる出力形式（JSON、YAMLバンドルなど）を追加可能に：

```python
class OutputWriter(ABC):
    @abstractmethod
    def write(self, skill: CompiledSkill, path: Path) -> None:
        pass

class MarkdownWriter(OutputWriter):
    """標準のSKILL.md出力"""
    def write(self, skill, path):
        pass

class JsonWriter(OutputWriter):
    """将来の拡張：JSON出力"""
    def write(self, skill, path):
        pass
```

---

## L: リスコフの置換原則 (Liskov Substitution Principle)

### 原則
> 「派生クラスは基底クラスと置換可能であるべき」

### 適用

#### バリデータの置換可能性

全てのバリデータは同じインターフェースを実装し、相互に置換可能：

```python
class SkillValidator(ABC):
    @abstractmethod
    def validate(self, skills: list[SourceSkill]) -> ValidationResult:
        """
        契約:
        - skills は非Noneのリストを受け取る
        - ValidationResult を必ず返す（例外ではなく）
        - 副作用を持たない（純粋関数）
        """
        pass

# どのバリデータも同じ方法で使用可能
def run_validators(validators: list[SkillValidator], skills: list[SourceSkill]):
    results = []
    for v in validators:
        # どのバリデータでも同じ呼び出し方
        result = v.validate(skills)
        results.append(result)
    return results
```

#### 結果オブジェクトの一貫性

成功・失敗に関わらず、同じ型を返す：

```python
@dataclass
class ValidationResult:
    errors: list[str]
    warnings: list[str]

    @classmethod
    def success(cls, warnings: list[str] = None) -> "ValidationResult":
        return cls(errors=[], warnings=warnings or [])

    @classmethod
    def failure(cls, errors: list[str], warnings: list[str] = None) -> "ValidationResult":
        return cls(errors=errors, warnings=warnings or [])

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0

# 使用側は結果の種類を気にせず扱える
result = validator.validate(skills)
if result.is_valid:
    proceed()
```

---

## I: インターフェース分離の原則 (Interface Segregation Principle)

### 原則
> 「クライアントに不要なインターフェースへの依存を強制しない」

### 適用

#### 細分化されたインターフェース

大きなインターフェースを役割ごとに分割：

```python
# ❌ 悪い例：巨大なインターフェース
class SkillProcessor(ABC):
    @abstractmethod
    def discover(self): pass

    @abstractmethod
    def validate(self): pass

    @abstractmethod
    def transform(self): pass

    @abstractmethod
    def output(self): pass

# ✅ 良い例：役割ごとのインターフェース
class Discoverer(ABC):
    @abstractmethod
    def discover(self) -> list[SourceSkill]: pass

class Validator(ABC):
    @abstractmethod
    def validate(self, skills: list[SourceSkill]) -> ValidationResult: pass

class Transformer(ABC):
    @abstractmethod
    def transform(self, skill: SourceSkill) -> CompiledSkill: pass

class Writer(ABC):
    @abstractmethod
    def write(self, skill: CompiledSkill, path: Path) -> None: pass
```

#### 設定の分離

必要な設定だけを各コンポーネントに渡す：

```python
# ❌ 悪い例：全設定を渡す
class DiscoveryService:
    def __init__(self, config: CompilerConfig):
        self.config = config  # 多くの設定は使わない

# ✅ 良い例：必要な設定だけを渡す
@dataclass
class DiscoveryConfig:
    source_dir: Path
    exclude_patterns: list[str]

class DiscoveryService:
    def __init__(self, config: DiscoveryConfig):
        self.config = config  # 必要なものだけ
```

#### 読み取り専用インターフェース

変更の必要がない場合は読み取り専用インターフェースを提供：

```python
class SkillReader(ABC):
    """読み取り専用インターフェース"""
    @abstractmethod
    def get_name(self) -> str: pass

    @abstractmethod
    def get_description(self) -> str: pass

class SkillWriter(ABC):
    """書き込みインターフェース"""
    @abstractmethod
    def set_name(self, name: str) -> None: pass

class SourceSkill(SkillReader):
    """ソーススキルは読み取りのみ"""
    pass

class MutableSkill(SkillReader, SkillWriter):
    """変更可能なスキル"""
    pass
```

---

## D: 依存性逆転の原則 (Dependency Inversion Principle)

### 原則
> 「上位モジュールは下位モジュールに依存すべきではない。両者は抽象に依存すべき」

### 適用

#### 依存性注入

`CompilerEngine` は具体的なサービスではなく、抽象に依存：

```python
# 抽象（インターフェース）
class Discoverer(ABC):
    @abstractmethod
    def discover(self) -> list[SourceSkill]: pass

class Validator(ABC):
    @abstractmethod
    def validate(self, skills: list[SourceSkill]) -> ValidationResult: pass

# 上位モジュール（抽象に依存）
class CompilerEngine:
    def __init__(
        self,
        discoverer: Discoverer,      # 抽象に依存
        validator: Validator,         # 抽象に依存
        transformer: Transformer,     # 抽象に依存
        writer: Writer,               # 抽象に依存
    ):
        self.discoverer = discoverer
        self.validator = validator
        self.transformer = transformer
        self.writer = writer

    def compile(self) -> CompileResult:
        skills = self.discoverer.discover()
        validation = self.validator.validate(skills)
        # ...

# 下位モジュール（抽象を実装）
class FileSystemDiscoverer(Discoverer):
    def discover(self) -> list[SourceSkill]:
        # ファイルシステムからスキルを検出
        pass

class InMemoryDiscoverer(Discoverer):
    """テスト用のモック実装"""
    def discover(self) -> list[SourceSkill]:
        return self.predefined_skills
```

#### ファクトリーパターン

依存関係の組み立てを専用クラスに委譲：

```python
class CompilerFactory:
    """依存関係の組み立てを担当"""

    @staticmethod
    def create(config: CompilerConfig) -> CompilerEngine:
        # 具体的な実装を組み立て
        discoverer = FileSystemDiscoverer(config.source_dir)

        validators = [
            NameValidator(),
            FrontmatterValidator(),
            DependencyValidator(),
        ]
        validator = CompositeValidator(validators)

        transformer = DefaultTransformer(config)
        writer = MarkdownWriter(config.output_dir)

        return CompilerEngine(
            discoverer=discoverer,
            validator=validator,
            transformer=transformer,
            writer=writer,
        )

    @staticmethod
    def create_for_testing() -> CompilerEngine:
        """テスト用の構成"""
        return CompilerEngine(
            discoverer=InMemoryDiscoverer([]),
            validator=NoopValidator(),
            transformer=IdentityTransformer(),
            writer=InMemoryWriter(),
        )
```

#### 設定の外部化

設定は外部から注入し、ハードコードしない：

```python
# ❌ 悪い例：設定のハードコード
class DiscoveryService:
    def discover(self):
        source_dir = Path("skills-src")  # ハードコード
        # ...

# ✅ 良い例：設定の注入
class DiscoveryService:
    def __init__(self, config: DiscoveryConfig):
        self.source_dir = config.source_dir  # 注入

    def discover(self):
        # self.source_dir を使用
        pass
```

---

## クラス図

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              <<interface>>                                   │
│                               Discoverer                                     │
│ ─────────────────────────────────────────────────────────────────────────── │
│ + discover(): list[SourceSkill]                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                      △
                                      │
              ┌───────────────────────┴───────────────────────┐
              │                                               │
┌─────────────────────────────┐             ┌─────────────────────────────┐
│   FileSystemDiscoverer      │             │    InMemoryDiscoverer       │
│ ─────────────────────────── │             │ ─────────────────────────── │
│ - source_dir: Path          │             │ - skills: list[SourceSkill] │
│ + discover()                │             │ + discover()                │
└─────────────────────────────┘             └─────────────────────────────┘


┌─────────────────────────────────────────────────────────────────────────────┐
│                              <<interface>>                                   │
│                            SkillValidator                                    │
│ ─────────────────────────────────────────────────────────────────────────── │
│ + validate(skills): ValidationResult                                        │
└─────────────────────────────────────────────────────────────────────────────┘
                                      △
                                      │
      ┌───────────────┬───────────────┼───────────────┬───────────────┐
      │               │               │               │               │
┌───────────┐   ┌───────────┐   ┌───────────┐   ┌───────────┐   ┌───────────┐
│   Name    │   │Frontmatter│   │Dependency │   │ Circular  │   │Composite  │
│ Validator │   │ Validator │   │ Validator │   │ Validator │   │ Validator │
└───────────┘   └───────────┘   └───────────┘   └───────────┘   └───────────┘


┌─────────────────────────────────────────────────────────────────────────────┐
│                            CompilerEngine                                    │
│ ─────────────────────────────────────────────────────────────────────────── │
│ - discoverer: Discoverer                                                    │
│ - validator: SkillValidator                                                 │
│ - transformer: Transformer                                                  │
│ - writer: Writer                                                            │
│ ─────────────────────────────────────────────────────────────────────────── │
│ + compile(): CompileResult                                                  │
│ + validate_only(): ValidationResult                                         │
└─────────────────────────────────────────────────────────────────────────────┘
           │
           │ uses
           ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            CompilerFactory                                   │
│ ─────────────────────────────────────────────────────────────────────────── │
│ + create(config): CompilerEngine                                            │
│ + create_for_testing(): CompilerEngine                                      │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## テスタビリティ

SOLID原則に従うことで、テストが容易になる：

### モックの注入

```python
def test_compile_with_validation_errors():
    # モックバリデータを作成
    mock_validator = Mock(spec=SkillValidator)
    mock_validator.validate.return_value = ValidationResult.failure(
        errors=["Test error"]
    )

    # エンジンにモックを注入
    engine = CompilerEngine(
        discoverer=InMemoryDiscoverer([mock_skill]),
        validator=mock_validator,
        transformer=Mock(),
        writer=Mock(),
    )

    # テスト実行
    result = engine.compile()

    # アサーション
    assert not result.success
    assert "Test error" in result.errors
```

### 単体テストの独立性

```python
# NameValidator のテスト（他のバリデータに依存しない）
def test_name_validator_detects_duplicates():
    validator = NameValidator()
    skills = [
        SourceSkill(name="foo", category="cat"),
        SourceSkill(name="foo", category="cat"),  # 重複
    ]

    result = validator.validate(skills)

    assert not result.is_valid
    assert "duplicate" in result.errors[0].lower()
```

---

## チェックリスト

実装時に以下を確認する：

### SRP チェック
- [ ] 各クラスの責務を1文で説明できるか？
- [ ] クラスを変更する理由は1つだけか？

### OCP チェック
- [ ] 新機能追加時に既存コードの修正は不要か？
- [ ] 拡張ポイント（抽象クラス、インターフェース）が定義されているか？

### LSP チェック
- [ ] 派生クラスは基底クラスの契約を満たしているか？
- [ ] 派生クラスは例外的な振る舞いをしていないか？

### ISP チェック
- [ ] インターフェースは十分に小さいか？
- [ ] クライアントは使わないメソッドへの依存を強制されていないか？

### DIP チェック
- [ ] 上位モジュールは具体ではなく抽象に依存しているか？
- [ ] 依存関係は外部から注入されているか？

---

## 参考資料

- Robert C. Martin, "Clean Architecture"
- [SOLID Skill Design Pattern](../SOLID-Skill-Design-Pattern.md)
