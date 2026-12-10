# PRTP_CadVeriOfficer

OpenSCAD・build123dパラメータファイルのスキーマ＋バリデーター。部品生成に使うパラメータを生成前に検証し、寸法の範囲・型・必須項目・相互制約の不整合を、生成を実行する前に検出できるようにする。

## 状態

ChatGPT Plus無料トライアルのCodex課題として実施中。詳細は [docs/brief.md](docs/brief.md) を参照。

## 検証コマンド

```bash
python -m pytest -q
```

## ライセンス

MIT License（[LICENSE](LICENSE) 参照）
