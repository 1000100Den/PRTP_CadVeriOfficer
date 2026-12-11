# 異常系フィクスチャ manifest

各ファイルは正常系 `valid/valid-01-standard.json`（既存テンプレートのSPEC値: width=60.0, depth=40.0, thick=4.0, hole_d=3.4, hole_inset=8.0, fillet_r=2.0）から原則1点だけを変更したもので、検出されるべきエラーは下表の1種別のみである。
エラー報告には種別コード、JSONパス、期待値と実測値の対比が含まれること（ブリーフ03 §3）。

| ファイル | 検出されるべきエラー種別 | 違反箇所（JSONパス） | 違反内容 |
|---|---|---|---|
| invalid-01-missing-required.json | `missing-required` | `$.params.thick` | 必須パラメータ `thick` の欠落 |
| invalid-02-type-mismatch.json | `type-mismatch` | `$.params.width` | 数値であるべき値が文字列 `"60.0"` |
| invalid-03-unknown-key.json | `unknown-key` | `$.params.color` | `params` 内の未知キー `color` |
| invalid-04-non-positive.json | `non-positive` | `$.params.fillet_r` | `fillet_r` が -1.0（負の寸法） |
| invalid-05-value-out-of-range.json | `value-out-of-range` | `$.params.width` | `width` が400.0（スキーマ例の上限300.0を超過） |
| invalid-06-hole-diameter-exceeds-outline.json | `hole-diameter-exceeds-outline` | `$.params.hole_d` | `hole_d` 12.0 が `depth` 10.0 以上（穴径＜外形に違反） |
| invalid-07-hole-position-out-of-outline.json | `hole-position-out-of-outline` | `$.params.hole_inset` | `hole_inset`×2＋`hole_d`＝61.4 が `width` 60.0 以上（穴が外形からはみ出す） |
| invalid-08-fillet-too-large.json | `fillet-too-large` | `$.params.fillet_r` | `fillet_r` 5.0 が `thick` 4.0 を超過 |
| invalid-09-unit-missing.json | `unit-missing` | `$.units` | 単位フィールド `units` の欠落 |
| invalid-10-invalid-unit.json | `invalid-unit` | `$.units` | 固定値 `"mm"` に対し `"cm"` |
| invalid-11-wall-thickness-below-minimum.json | `wall-thickness-below-minimum` | `$.params.thick` | `thick` 1.2 がスキーマ側閾値 `minWallThickness` 1.5 未満 |
| invalid-12-unknown-strict-param.json | `unknown-strict-param` | `$.strictParams` | `strictParams` に存在しないパラメータ名 `height` |

注記:

- 上限値（width/depth 300.0等）と閾値 `minWallThickness` 1.5 はブリーフ03に指定がないため**案**である（`../../schema-example.json` 参照）。課題側が確定する前提で、バリデーター本体に固定値として埋め込まないこと。
- `hole_inset` は「幅方向の端から穴中心までの距離、奥行き方向は中央配置」という案定義に基づく。この定義により、穴径の制約（invalid-06）と穴位置の制約（invalid-07）を1点違反として分離できる。
- `fillet_r` の0は「フィレットなし」として許容する案（正常系 valid-04）。負の値は `non-positive`。
- 径の直径・半径の区別はフィールド名の接尾辞（`_d`＝直径、`_r`＝半径）で表す案。接尾辞のない径フィールドは未知キーとして検出される想定のため、単独フィクスチャは作っていない。
- 型違い・必須欠落の場合は、そのパラメータが関わる相互制約の判定をスキップし、派生エラーを出さないこと（1点違反の原則）。
- 正常系は `valid/` の4件（標準SPEC値・小型・大型（上限端）・フィレットなし）。いずれもエラー0件で受理されること。
