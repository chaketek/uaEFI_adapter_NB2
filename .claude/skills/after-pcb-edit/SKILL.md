---
name: after-pcb-edit
description: KiCad で基板 (PCB) や回路図を直したあとの確認と、JLCPCB 用ファイル (Gerber の zip、BOM、CPL) の作り直し。「PCB 直した」「基板を修正した」「回路図を変えた」「ガーバーを出し直して」「見積もり用ファイルを作り直して」「発注前の確認」と言われたときに使う。
---

# 基板を直したあとの手順

`tools/make_pcba.py` は作業コピー (`build/fab/work/`) に対して動く。**KiCad は開いたままでよいが、保存してあることが条件**。保存していない編集は反映されない。

## 1. 何が変わったかを見る

`git status` と `git diff --stat` を見て、ユーザーの説明と合わせて、次のどれに当たるかを決める。

| 変わったもの | 直すもの |
|---|---|
| 配線、ビア、ゾーン | なし |
| 部品の位置、向き | なし (CPL は自動で変わる) |
| 値、型番、DNP、部品の追加・削除 | `tools/pcba-parts.csv`、基準のネットリスト、[docs/circuits.md](../../../docs/circuits.md)。基板のシルクに直接書いた値 (`gr_text`) も探す |
| 接続 (ネット) | 意図した変更なら、基準のネットリスト、`docs/circuits.md`。ネット名を変えたら `.kicad_pro` のネットクラスの割り当ても |
| フットプリント、IC・ダイオード・コネクタの型番 | 上に加えて、`pcba-parts.csv` の `Rotation` と、タブやピンの対応 |
| 外形、穴、層構成、板厚 | [docs/pcba-jlcpcb.md](../../../docs/pcba-jlcpcb.md) の発注画面の設定。ケースとの干渉 |

`pcba-parts.csv` の列:

- `Assembly`: `smt` = JLCPCB が実装、`hand` = 手はんだ、`dnp` = 未実装、`none` = 部品なし。
- `LCSC`、`Class`、`UnitUSD`、`MinQty`、`Loss`: 部品ページ (`https://jlcpcb.com/partdetail/<LCSC 番号>`) の値。後ろの 3 つは概算にだけ使う。
- `Rotation`: KiCad の角度に足す補正。部品ページの「PCB Footprint/Symbol」の図 (0° の向き) と、KiCad のフットプリントを同じ番号のパッドで比べて決める。

## 2. 確認とファイルの作成

```
python tools/make_pcba.py
python tools/check_tracks.py uaefi-adapter-NB2.kicad_pcb
```

1 つ目は約 20 秒。DRC (回路図との整合を含む)、ERC、基準のネットリスト、部品表を確かめ、**すべて通ったときだけ** `build/fab/` に zip、BOM、CPL を作る。`NG` のときは古いファイルも消してある。

| `NG` の行 | 意味と対応 |
|---|---|
| `DRC …`、`unconnected …` | 基板の間違い。KiCad で直す。勝手に規則を緩めない |
| `parity …` | 回路図と基板が合っていない。KiCad の F8 で反映する |
| `ERC …` | 新しい指摘 (ふだんは 0 件) |
| `netlist, only in …` | 回路が基準から変わった。**ユーザーが意図した変更だと確かめてから**、`python tools/check_netlist.py dump build/fab/work/uaefi-adapter-NB2.net > docs/handover/netlist-baseline.txt` で基準を更新する |
| `list says …`、`is not in …` | `tools/pcba-parts.csv` を回路図に合わせる |

2 つ目は `RESULT: OK` を確かめる (配線の乱れ。製造はできるが、整えるのがこの基板の方針)。

## 3. スクリプトでは分からないこと

- KiCad の画面で F8 を開き、変更 0 件を見る (ユーザーに頼む)。「P1 のシンボルの関連付けを…変更します」の 1 件だけなら実害はない (CLAUDE.md の「作業上の注意」)。
- 動かした部品の周りを画像で見る: `kicad-cli pcb render --side top -o build/fab/top.png build/fab/work/uaefi-adapter-NB2.kicad_pcb`。シルクの重なり、コネクタの向き、基板端との距離。
- デカップリングの GND ビアなど、部品のそばに要るものが遠ざかっていないか (CLAUDE.md の「作業 F」)。

## 4. 文書とコミット

- 現在の状態が変わったら、CLAUDE.md の「現在の基板の状態」と [docs/layout-result-4layer.md](../../../docs/layout-result-4layer.md) に足す。費用や設定が変わったら `docs/pcba-jlcpcb.md` を直す。
- コミットとプッシュは、ユーザーに頼まれたときだけ。`.kicad_prl` は、変わっていても入れない。
- 作ったファイルは `build/fab/` (Git の管理対象外) にあるので、ユーザーに送る。

## 5. 発注の直前だけ

- 部品ページで在庫と単価を見直す。とくに U2、U1、R19。U2 は取り寄せの条件が `docs/pcba-jlcpcb.md` の 6 節にある。
- 発注画面の設定と、配置プレビューで見る点は `docs/pcba-jlcpcb.md` の「見積もりの材料と手順」。
- `revision.txt` は、一度製造したあとに内容を変えるなら、先に上げる。ファイル名に入る。
- JLCPCB へのアップロードは、ユーザーの了承を得てから。注文と支払いはユーザーがする。
