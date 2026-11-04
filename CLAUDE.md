# uaEFI adapter for Mazda Miata NB2 (JDM)

## プロジェクト概要

- オープンソース ECU **rusEFI** 向けの、**Mazda Miata (Roadster) NB2 / JDM 専用プラグイン式 (Plug & Play) PCB** を設計する。
- 構成は **親亀子亀方式**:
  - **親亀 (本プロジェクトで設計)**: 車両側 ECU コネクタを実装し、純正 ECU ケースに収まるアダプタ基板
  - **子亀**: MCU・周辺回路を持つ既製モジュール **uaEFI** ([rusefi/uaefi](https://github.com/rusefi/uaefi))。親亀にピンヘッダで載せる
- 次の 2 つのリポジトリの情報を統合して、NB2 用の子亀タイプ基板を作る。
  1. [rusefi/hellen-miata-NB2](https://github.com/rusefi/hellen-miata-NB2): 子亀方式ではない一体型 NB2 基板 (MCU・周辺回路も 1 枚の PCB に載っている)
  2. [rusefi/uaefi-adapter-template](https://github.com/rusefi/uaefi-adapter-template): 子亀方式アダプタ基板のひな形
- **基本方針**: Template (2) をベースにし、Hellen NB2 (1) から次の 3 点を取り込んで NB2 ボードにする。
  - **基板外形** (Edge.Cuts、取付穴位置)
  - **車両側コネクタ部品** (フットプリント / シンボル / 3D モデル、Gerber 上の配置)
  - **ピンコネクション** (車両コネクタの各ピンへの機能割り当て)
- 完成例として [rusefi/uaefi-NA6-adapter](https://github.com/rusefi/uaefi-NA6-adapter) (NA6 用アダプタ) が参考になる。

## ツールチェーン

- **KiCad 10.0** (ローカルにインストール済み。hellen-one の CI も KiCad 10 を使うので同じバージョンに揃える)
- Gerber / BOM / CPL は hellen-one の GitHub Actions ワークフロー (`andreika-git/hellen-one/.github/workflows/create-board.yaml`) で生成する。Template の `.github/workflows/create-board.yaml` はこれを呼ぶだけ。
- サブモジュール (Template 側):
  - `hellen-one`: https://github.com/andreika-git/hellen-one (モジュールのフットプリントとビルドスクリプト)
  - `kicad6-libraries`: https://github.com/rusefi/kicad6-libraries
- uaEFI モジュール本体の中身は closed source。KiCad 上ではモジュールのフットプリント/シンボルとしてしか見えず、最終 Gerber は CI がマージして作る。

## リポジトリの現状

- このフォルダは Template の `main` を git で取得したもの (2026-11-04、コミット `c3d9d11`)。
- リモートは `template` (= rusefi/uaefi-adapter-template)。自分用の fork / リモートは未設定なので、作る場合は `origin` として追加する。
- サブモジュールは Template が固定しているコミットのまま、`--recursive` で取得済み。
  - `hellen-one` は `a7f849a` (2025-08-21) で、上流 master より 57 コミット古い。
  - 上流の `update-hellen-one-reference` ワークフローでも更新できる。
- **プロジェクト用ライブラリテーブル**: Template には無かったので、uaefi-NA6-adapter に倣って作成した。すべて `${KIPRJMOD}` 相対で登録している。
  - `fp-lib-table`:
    - `hellen-one-common` → `hellen-one/kicad/footprints`
    - `hellen-one-uaefi-0.2` → `hellen-one/modules/uaefi/0.2`
    - `kicad6-libraries` → `kicad6-libraries`
  - `sym-lib-table`:
    - `hellen-one-uaefi-0.2` → `hellen-one/modules/uaefi/0.2/uaefi.kicad_sym`
    - `hellen-one-common` → `hellen-one/kicad/hellen-one-common.kicad_sym`
    - `misc` → `kicad6-libraries/misc.kicad_sym`
  - KiCad 標準ライブラリ (`Connector_Generic`、`power`、`Connector_Molex`) はグローバルテーブルから解決される。
  - 回路図・PCB が参照するシンボルとフットプリントは、次の `clipboard` 以外すべて解決できることを確認済み。
- Template の PCB には **`clipboard:…` フットプリント 6 個** がある。
  - 中身はクリップボードから貼り付けた NPTH 取付穴で、参照するライブラリが存在しない。
  - DRC で `lib_footprint_issues` の警告が出るのはこのため。
  - NB2 化のときに、Hellen の取付穴 (6 個) に置き換える予定。
- ライブラリの解決を確認するとき:
  - `kicad-cli sch erc` は、シンボルライブラリが見つからなくても違反として報告しない。シンボル側の確認には使えない。
  - フットプリント側は `kicad-cli pcb drc --severity-all` の `lib_footprint_issues` で確認できる。
  - シンボル側は、各 `lib_id` が実在するかを直接照合する。
  - `kicad-cli` を実行すると `.kicad_prl` (表示設定) が書き換わる。コミットしたくない場合は元に戻す。
- 車両コネクタ `8-5353015-1` は `kicad6-libraries` には無い。Hellen NB2 リポジトリから取り込む。
- システムの Git 設定が `core.autocrlf=true` なので、作業ツリーのファイルは CRLF になる (リポジトリ内は LF)。
  - KiCad は CRLF でも問題なく扱える。
  - hellen-one の `*.sh` をローカルの bash で直接実行すると失敗する可能性がある。

## 参照元の要点

### uaefi-adapter-template (ベース)

- ファイル: `uaefi-adapter.kicad_pro / .kicad_sch / .kicad_pcb`。KiCad 7 形式 (pcb `20221018`、sch `20230121`)
- uaEFI モジュール:
  - シンボル `hellen-one-uaefi-0.2:Module-uaefi-0.2`
  - フットプリント `hellen-one-uaefi-0.2:uaefi` (Ref `M1`)
  - スルーホールピンでアダプタに接続する
- uaEFI のピン群 (シンボルのピン番号):
  - `A*`: DC モータ出力、IN_VIGN、IN_V_MAIN、GND
  - `B*`: INJ1-6、IGN1-6、LS1-4、LS_HOT1-2
  - `C*` / `D*`: アナログ入力 (TPS/PPS/MAP/IAT/CLT/AUX)、VR/HALL、KNOCK、EGT、FLEX、CAN、+5VP、GNDA
  - `E*`: +12V_RAW、WBO (Heater/Un/Ip/Vm/Rtrim)
  - `J*`: USB
  - `P*`: DC_DIR/PWM、LED、UART
- 汎用の Molex Micro-Fit 3.0 コネクタ (J3/J4 など)、PAD-TH、PROTO_AREA が置かれている。NB2 化するときは車両コネクタに置き換える。
- 外形は汎用の約 207 x 156 mm。NB2 の外形に置き換える。
- `revision.txt`:
  - `BOARD_PREFIX=uaefi-adapter-`
  - `BOARD_SUFFIX=EDITMEREVISIONTXT` (要変更)
  - `BOARD_REVISION=a`
  - 「**内容を変更する前にリビジョンを上げる**」ルールがある。

### hellen-miata-NB2 (取り込み元)

- 最終更新は 2022 年。`hellen72_NB2.kicad_*` は KiCad 6 形式 (pcb `20211014`)。もとは Altium から変換したもので、`boards/*/AD/` に Altium 版が残っている。
- 最新リビジョンは `revision.txt` で `BOARD_SUFFIX=72_NB2`、`BOARD_REVISION=f`。`boards/hellen72_NB2-f/` に製造データ一式がある。
- **車両コネクタ**:
  - TE `8-5353015-1`
  - フットプリント `NB2:8-5353015-1` (PCB 上の座標 (36, 31.6)、locked)
  - 部品データはリポジトリ直下の `8-5353015-1.kicad_mod / .kicad_sym / .STEP`
- **ピン対応表**: `connector-mapping.txt`
  - Mazda のピン名 (1A..1X、2A..2R、3A..3Z、4A..4AH) とフットプリントのピン番号 1-94 の対応
  - 3 列構成: 1-30 / 31-65 / 66-94
- **機能割り当て**:
  - 正は `hellen72_NB2.kicad_sch` (コネクタシンボルの各ユニットに接続されたネット名)
  - `boards/hellen72_NB2-f/board/hellen72_NB2-f-schematic.pdf` でも確認できる
- **外形**: 約 154 x 159 mm。4.5 mm パッド付き取付穴が 6 個: (26.1/170.1, 16.8/98.8/165.6)。NB 純正ケース用の M4 x 10 mm ネジ。
- `hellen72-frame-specs.txt`: Hellen72 フレームの仕様。ジャンパ抵抗の選択肢がある (3L = AFR/IGN7、3Z = GNDA/IGN5、4K = V5A/IGN6、4U = MAP2/IGN8、IN_VIGN = 4S/4T)。
- `releaseNotes.md` に「2002 vign fix」など年式による差分の記述がある。
- ユーザードキュメント:
  - https://github.com/rusefi/rusefi/wiki/Hellen-NB2
  - https://github.com/rusefi/rusefi/wiki/Mazda-Miata-2001
  - https://github.com/rusefi/rusefi/wiki/Mazda-Miata-2003

## 作業の進め方 (想定)

1. ~~Template をこのフォルダに展開する (サブモジュール込み)~~ (完了)。~~`fp-lib-table` / `sym-lib-table` を作成~~ (完了)。続けて `revision.txt` の `BOARD_SUFFIX` を NB2 用に設定する。
2. Hellen NB2 から外形と取付穴を移植する。KiCad 6 形式の PCB を KiCad 10 で開き、Edge.Cuts と取付穴をコピーする。
3. 車両コネクタ `8-5353015-1` のフットプリント/シンボル/STEP をプロジェクトライブラリに取り込み、Hellen と同じ座標に配置する (ケースとの嵌合を保つため)。
4. Hellen の回路図から車両コネクタのピンごとの機能を抽出し、uaEFI のピンへの割り当て表を作る。uaEFI にない機能 (例: Hellen の IGN7/8、INJ7/8、一部の LS 出力など) は扱いを決める。
5. 回路図で車両コネクタと uaEFI のピンを接続し、必要な周辺部品 (ジャンパ、保護素子など) を追加する。
6. uaEFI モジュールの配置を決め、ケース内の高さと干渉を確認してから配線する。DRC を通し、CI で Gerber / BOM / CPL を生成する。

## 未確定事項・要確認

- **JDM と USDM の差異**: Hellen NB2 は主に USDM の 2001-2005 NB2 で検証されたもの。JDM NB2 (NB8C 後期、BP-VE) の ECU ピン配置や使用ピンの違い (O2 センサの数、イモビライザ、年式差など) は未確認。割り当て表を作るときに JDM の配線図で照合する。
- uaEFI はチャンネル数 (INJ6 / IGN6 など) が Hellen72 (8ch) と違う。NB2 (4 気筒) に必要な出力を満たしているか、割り当て時に確認する。
- 公開先 (GitHub に fork するか、新規リポジトリにするか) は未決定。CI (create-board) を動かすには GitHub 上のリポジトリが必要。

## 作業上の注意

- ファイルは KiCad 10 で編集・保存する。古い形式の Hellen ファイルは参照用として読むだけにし、直接書き換えない。
- `revision.txt` のリビジョンは内容を変更する前に上げる (上流の規約)。
- closed source の hellen-one モジュールの中身を推測で再現しない。
- ドキュメントとやり取りは日本語。KiCad のネット名・ピン名は上流 (英語) の表記に合わせる。
