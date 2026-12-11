# 課題03 フィクスチャとスキーマ例

Codex課題03（PRTP_CadVeriOfficer: OpenSCAD・build123dパラメータスキーマ＋バリデーター）用の入力一式。
正本はブリーフ03（`../briefs/03-param-schema-validator.md`）。構成は課題04の前例（`../task04/`）に倣う。

## 構成

- `schema-example.json` — スキーマ例。既存テンプレートのSPEC項目（width / depth / thick / hole_d / hole_inset / fillet_r）をカバーする。閾値（`thresholds.minWallThickness`）と上下限は、バリデーター本体に固定値として埋め込まず、このファイルのようなスキーマ側パラメータとして外から与える形にした（ブリーフ03 §3・§7）。
- `fixtures/valid/` — 正常系4件。標準（既存SPEC値）、小型、大型（上限端）、フィレットなし。
- `fixtures/invalid/` — 異常系12件。制約ごとに最低1件、1件につき違反は1つだけ。期待エラー種別は `fixtures/invalid/manifest.md` に併記。

## 前提と案の明記

ブリーフ03に指定があり、そのまま反映したもの:

- パラメータファイル形式はJSON、単位はmmで統一
- 検証項目4種（型と必須項目／寸法の範囲／相互制約／単位と径の明示）
- 正常系の標準値は既存テンプレートのSPEC値（width=60.0, depth=40.0, thick=4.0, hole_d=3.4, hole_inset=8.0, fillet_r=2.0）
- 設計判断の数値（壁厚最小値等）は外から与えるパラメータとし、固定値として埋め込まない。`design-guidelines-fdm.md` の数値は取り込んでいない

ブリーフ03に指定がなく、案として置いたもの（課題側の確認・差し替え前提）:

- パラメータファイルの構造（`schema` / `schemaVersion` / `units` / `params` / `strictParams`）
- 上下限の数値（width/depth上限300.0、thick上限50.0、hole_d上限50.0、hole_inset上限100.0、fillet_r上限25.0）
- 閾値 `minWallThickness` の値1.5
- `hole_inset` の定義（幅方向の端から穴中心までの距離、奥行き方向は中央配置）
- フィレット制約の具体形（`fillet_r <= thick` かつ `fillet_r <= min(width, depth)/2`）
- `fillet_r` の0を「フィレットなし」として許容すること
- 径の直径・半径の区別をフィールド名の接尾辞（`_d` / `_r`）で表すこと
- 「厳密に守る寸法」の区別を `strictParams` 配列で保持すること（判定ロジックは範囲外、保持・報告のみ）
- エラー種別コードの命名（`missing-required` 等12種）

## 自己検証

作成時に簡単な検証スクリプトで確認済み:

- 正常系4件: 全制約を満たし、エラー0件
- 異常系12件: 各件とも意図した制約1つだけに違反し、期待エラー種別と一致

## リポジトリへの配置想定

ブリーフ03 §5の構成に合わせ、`schema-example.json` は `schema/` 配下、フィクスチャは `tests/fixtures/valid/` と `tests/fixtures/invalid/`（manifest.md含む）へ配置する想定。配置は親エージェントが行う。
