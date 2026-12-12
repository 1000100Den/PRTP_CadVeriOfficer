# PRTP_CadVeriOfficer

OpenSCAD・build123d で部品を生成する前に、JSON の寸法、単位、相互制約を検証します。実行には Python 3.10 以上の標準ライブラリだけを使います。CAD ツールの起動や形状生成は行いません。

## 使い方

リポジトリ直下で実行します。[標準の入力例](tests/fixtures/valid/valid-01-standard.json) と穴位置が外形を超える例を試せます。

```bash
python -m param_validator tests/fixtures/valid/valid-01-standard.json
python -m param_validator tests/fixtures/invalid/invalid-07-hole-position-out-of-outline.json
```

正常時は終了コード 0、検証エラーや入力ファイルの読み込み失敗時は 1 です。標準出力にはエラーを 1 行 1 JSON オブジェクトで出し、最後に寸法の区分を 1 行で出します。

- `code` はエラー種別、`path` は対象の JSON パス、`constraint` は違反した制約です。
- `expected` は期待値や比較の境界、`actual` は入力値や計算結果です。例えば穴位置の例では、`$.params.hole_inset` に対し、幅 60.0 未満が必要なところ、計算結果は 61.4 です。
- `strictParams` は厳守する寸法、`flexibleParams` はそれ以外の定義済み寸法です。区分は報告のみに使います。

Python からはファイルを渡すか、読み込み済みのデータを `validate(data, schema=None)` に渡します。

```python
from param_validator import validate_file

report = validate_file("tests/fixtures/valid/valid-01-standard.json")
for error in report.errors:
    print(error.path, error.constraint, error.expected, error.actual)
print(report.strict_params, report.flexible_params)
```

## 入力とスキーマ

[同梱スキーマ](schema/schema-example.json) を既定で読み込みます。入力は UTF-8 の JSON オブジェクトです。標準ライブラリでオフライン検証できるよう JSON に限定し、YAML 対応は保留しています。

| キー | 内容 |
| --- | --- |
| `schema` / `schemaVersion` | 同梱例では `part-params` / `0.1.0` |
| `units` | `mm` |
| `params` | 必須の数値寸法。幅 `width`、奥行き `depth`、板厚 `thick`、穴の直径 `hole_d`、幅方向の端から穴中心までの距離 `hole_inset`、フィレット半径 `fillet_r` |
| `strictParams` | 任意。厳守する寸法名の配列。省略時は空配列 |

ルートと `params` の未知キーはエラーです。`requiredParams` で必須寸法を、`paramDefinitions` で正値条件と上下限（端点を含む）を指定します。フィレット半径だけは 0 を「フィレットなし」として許容します。

`mutualConstraints` の ID に対応する以下の式を Python で検証します。`rule` は報告用の説明文です。欠落や型違いで計算できない式はスキップします。

- 穴径は幅・奥行きの両方より小さいこと。
- 穴中心は奥行き方向の中央にあると仮定し、`2 * hole_inset + hole_d < width` を満たすこと。
- `fillet_r <= min(thick, width / 2, depth / 2)` を満たすこと。
- 板厚は `thresholds.minWallThickness` 以上であること。

数値や配置条件は[課題側の案](docs/fixtures-readme.md)です。設計上の閾値はスキーマから読み取ります。

## 検証

セットアップ時に pytest を導入してください。テストは同梱のフィクスチャと[異常系の期待結果](tests/fixtures/invalid/manifest.md)を使い、オフラインで完結します。

```bash
python -m pytest -q
```

## ライセンス

MIT License（[LICENSE](LICENSE) 参照）
