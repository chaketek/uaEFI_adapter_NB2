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
  - NA6 も外形 154 x 159 mm、取付穴 6 個の配置が Hellen NB2 と完全に同じ (NA/NB 共通ケース)。
  - uaEFI の配置や、どの補助コネクタを残すかの参考にできる。

## ドキュメントの入口

- **[docs/circuits.md](docs/circuits.md)**: 直結以外の回路の一覧と設計根拠 (Hellen / NA6 / NA8 / JDM 配線図 / Link / ユーザー決定のどれに基づくか)。まずここを見る。
- [docs/jdm-pin-review.md](docs/jdm-pin-review.md): JDM BP-VE の配線図・Link の資料との照合と、ピン割り付け v3。
- [docs/power-hold.md](docs/power-hold.md): 自己電源保持回路。
- [docs/pin-assignment.md](docs/pin-assignment.md): ネット名・ネットクラス・追加した部品の表 (v3)。前半のピン表は v2 (USDM ベース) のまま。
- **[docs/handover-astra.md](docs/handover-astra.md)**: 配線担当 (GPT-Astra) への引き継ぎ。Hellen NB2 とのクロスレビュー (作業 R)、回路図の整理 (作業 A)、基板の再配置・再配線 (作業 B)。作業 R と A は完了し、残りは作業 B (2026-12-21 に作業 B 用へ書き直した)。
- **[docs/handover-astra-c.md](docs/handover-astra-c.md)**: 作業 C (USB-C とオプションポートの配置・配線) の引き継ぎ。2026-12-21 作成。
- **[docs/handover-astra-d.md](docs/handover-astra-d.md)**: 作業 D (配線を整える引き直し。CAN と EGT を対にする、など) の引き継ぎ。2026-12-21 作成。作業 D は完了した (2026-12-21)。
- [docs/pcba-jlcpcb.md](docs/pcba-jlcpcb.md): JLCPCB で部品実装 (PCBA) する場合の調査 (2026-12-21、別セッションで作成)。条件、部品ごとの LCSC 候補、BOM / CPL の作り方、設計側で直す点。
- [docs/astra-result.md](docs/astra-result.md) / [docs/review-hellen.md](docs/review-hellen.md): Astra による作業 R と A の結果。
- **[docs/layout-result-4layer.md](docs/layout-result-4layer.md)**: 4 層での配置・配線 (作業 B) の結果。作業 C / D / E と配線の整理の結果も、この文書の後ろにある。各層の画像と検査結果は `docs/layout-4layer/`。
- [docs/layout-brief.md](docs/layout-brief.md) / [docs/layout-result.md](docs/layout-result.md): 1 回目の配置・配線の指示書と結果。

## 設計の前提条件

- **O2 センサは LSU 4.9 (ワイドバンド) を使う**。
  - 純正のフロント / リア O2 センサとヒータは配線しない。
  - LSU 4.9 は uaEFI 内蔵のワイドバンドコントローラ (E1〜E6) に、アダプタに追加する専用コネクタでつなぐ。
  - コネクタは Molex Mini-Fit Jr 5569-06A2 (2x3、uaEFI 単体版の J3 と同じ)。
- 部品実装 (PCBA) はしない。基板単体で発注し、部品は手はんだ。
- **基板は 4 層にする** (ユーザーが Astra に指定した。2026-12-21 に再確認)。
  - F.Cu / B.Cu は配線、In1.Cu は GND の全面ゾーン、In2.Cu は電源 (`KEY_12V` と `+12V_RAW` の 2 つのゾーン + 残りは GND)。
  - 製造条件 (発注先、板厚、内層の銅厚) は未確定。引き継ぎ文書では、板厚 1.6 mm、外層 35 µm、内層 17.5 µm を仮の値にしている。
  - 基板ファイルは 4 層になった (2026-12-21、作業 B)。板厚 1.6 mm、外層 35 µm、内層 17.5 µm の設定。
- **USB-C を基板の右辺に出す** (2026-12-21、ユーザーの決定)。
  - J7。uaEFI 本体の USB-C (J9) と同じ部品・同じ回路で、シンボル `misc:USB_C`、フットプリント `kicad6-libraries:USB_C`、CC のプルダウン 2 本 (R23 / R24、5.1k)。
  - M1 の J1〜J3 (VBUS / USB− / USB+) につながる。uaEFI 本体の USB-C と並列なので、両方に同時にケーブルを挿さない。
  - 位置は (272.2, 176.0)、向き 90°、固定。純正ケースの右側面に、USB 用の穴も必要になる。
- **空いている uaEFI のピンは、P1 のグループ 1 に出す (オプションポート)** (2026-12-23、ユーザーの決定。2026-12-21 からグループ 5 に出していたものを移した)。
  - JDM の車両にはグループ 1 / 5 のプラグがない。純正のプラグに手を入れずに、追加のハーネスを 1 個のプラグで足す (TE 353028-1、22 極。図面では嵌合する。現物は未確認)。
  - **太い端子 (316838) が入るのは、グループ 1 の左右端の 6 極 (1A / 1B / 1C / 1V / 1W / 1X)**。12V、GND、DC2 をここに置いた。グループ 5 には太い端子が入らない。表は [docs/circuits.md](docs/circuits.md) の「P1 の端子の太さ」。
  - 12V = 1A / 1B、GND = 1C / 1X、DC2 = 1V / 1W、IGN2 = 1D、IGN4 = 1G、アナログ入力 = 1M / 1N / 1Q / 1R、BUTTON3 = 1O、+5VP = 1J / 1K / 1L、GNDA = 1S / 1T / 1U。
  - Hellen NB2 の Options Port (グループ 5) とは並びが違う。
  - 端子ごとの表は [docs/circuits.md](docs/circuits.md) の「オプションポートと USB-C」。
  - グループ 5 は全極が未接続。グループ 2〜4 の空き穴に入れる案は取り下げた。
- スロットルはワイヤ式 (純正のまま)。ETB は使わない。
- クランク角センサ・カム角センサはどちらも Hall。
- スイッチ類 (ニュートラル、クラッチ、A/C 要求、パワステ) は GND に落とす方式。ブレーキだけは、踏むと 12 V が入る方式。
  - スイッチ入力 5 本 (4H / 4C / 4B / 4F / 1O) のすべてに、12 V へのプルアップと GND へのプルダウンのパッドがある (2027-01-01、ユーザーの決定)。実装するのは R3 (4C) と R5 (4F) の 4.7k だけ。
  - **プルアップ先は `+12V_RAW` (保持回路の後ろ)。`KEY_12V` にはつながない**。入力に残った 12 V が A7 (キー検出) へ回り込む。+5VP にもつながない (センサの 5 V が持ち上がる)。
  - 電圧の表と rusEFI の入力モードは [docs/circuits.md](docs/circuits.md) の「スイッチ入力の極性とプルアップ」。
- イモビライザはない。
- タコはローサイド駆動 + イグニッションへの 12V プルアップ (抵抗値は別途)。
  - JDM には 4S (IG 入力) がないので、v3 ではプルアップ先を IN_VIGN (= メインリレー出力 4AF) にしている。
- **MIL (2R) とチャージ警告灯 (3U) は配線しない** (2027-01-01、ユーザーの決定。それまでは「必要」としていた)。パージは必要。
  - 優先度が低く、故障診断はソフトをつないで行い、電源電圧は CAN のメーターなどで見るため。
  - 駆動に使っていた M1 の P15 / P17 (DC1 の DIR / PWM) は、**uaEFI の標準ファームでは出力として選べない**。LED_YELLOW / LED_GREEN も同じ。H ブリッジは 1 個につき 1 出力 (A5 / A6)。詳細は [docs/circuits.md](docs/circuits.md) の「MIL とチャージ警告灯は配線しない」。
  - **uaEFI のピンに機能を割り当てるときは、出力の一覧 (rusEFI の `rusefi_generated_uaefi.h`) に載っているかを先に確かめる**。
- **自己電源保持回路を持つ** (2026-12-20、ユーザーの決定。詳細は [docs/power-hold.md](docs/power-hold.md))。
  - JDM のメインリレーは IG1 で直接励磁されるので、IG オフと同時に 4AF が切れる。rusEFI (STM32F4) は回転中の Burn を回転停止まで保留するので、キー OFF 後も電源を保持しないと書き込みが失われる。
  - **ECU 本体 (A8) だけを 4AG で保持し、ほかの 12V はすべて 4AF (`KEY_12V`) から取る** (2026-12-22、ユーザーの決定。それまでは K1 の NC / NO で給電元を切り替えていた)。
    - `+12V_RAW` (A8、U2、スイッチ入力のプルアップ) への給電は 2 経路: `KEY_12V` → D4 (PMEG6030ELP)、4AG → F4 (3A) → K1 (Panasonic ACJ1112) の NO。K1 の NC は未接続。コイルは 4AG 側 → D2 → K1 → JP7 → uaEFI B9 (メインリレー出力)。
    - ISC (2P)、OCV (4D)、LSU のヒータ (F6 → J6)、J3 (F7)、J5、G1、オプションポートの 12V は `KEY_12V` から取る。10A ROOM ヒューズにはルームランプなどもつながっていて余裕がないため。M1 の E1 は未接続。
    - K1、F4、ROOM ヒューズのどれが切れていても、D4 経由で走れる (保持だけがなくなる)。
    - **uaEFI の還流ダイオード (D2〜D5、LS1〜LS4) の戻り先は A8 側**。4AF から給電する ISC と OCV には、アダプタ側の D5 / D6 をコイルの両端に入れてある。外さない。
    - D4 を一般的なショットキーで代用しない。熱いときの漏れで IN_VIGN が上がり、キー OFF を検出できなくなる。
  - **IN_VIGN (M1 の A7) は必ず KEY_12V から取る** (今は直結)。保持側から取ると rusEFI がキー OFF を検出できず、電源が切れなくなる。
  - **方針は「Hellen NB2 ベース + 保持回路」** (2026-12-20、ユーザーの決定)。JDM と USDM の差は小さいので、回路は Hellen NB2 に合わせ、JDM の差分と保持回路だけを足す。
    - Hellen NB2 に基板上の保持回路はない。純正メインリレーを 3H で握る方式で、キー検出は 4S。4AG は時計用のバックアップにしか使っていない。
    - JDM には 3H / 4S の端子がないので、この方式は使えない。その代わりに、基板上のリレー K1 を B9 で引く。
    - rusEFI がキー OFF 後にリレー出力を保つのは `mainRelayDisableTime` (既定 1 秒) だけ。書き込みを待たせるには、この設定を延ばす。

## ツールチェーン

- **KiCad 10.0** (ローカルは 10.0.3)。hellen-one の CI も KiCad 10 を使うので、同じバージョンに揃える。
- **CI の状態 (2026-11-04)**:
  - **Create Board は GitHub 上で無効化してある** (`gh workflow disable`)。
    - PCBA をしない方針で、KiCad から直接出力した Gerber で足りるため。
    - 必要になったら `gh workflow enable "Create Board"` で有効に戻すか、Actions 画面から手動で実行する。
  - 毎日動く「Update hellen-one Reference」「Update kicad6-library Reference」は有効のまま。
    - 上流が更新されると、bot がサブモジュールの参照を上げるコミットを `main` に入れる。
    - 作業前に `git pull` すること。
- Gerber / BOM / CPL は、有効にすれば hellen-one の GitHub Actions ワークフロー (`andreika-git/hellen-one/.github/workflows/create-board.yaml@master`) でも生成できる。
  - Template の `.github/workflows/create-board.yaml` はこれを呼ぶだけ。
  - CI が実行するのは、サブモジュールで固定されたコミットの `hellen-one/kicad/bin/export.sh`。
  - `export.sh` は `revision.txt` の `$BOARD_PREFIX$BOARD_SUFFIX` を名前に持つ `.kicad_sch` / `.kicad_pcb` を探す。そのため、プロジェクトのファイル名は **`uaefi-adapter-NB2.*`** でなければならない。
  - PCB に `aux_axis_origin` が必要 (位置ファイル・ドリルの原点に使われる)。
- サブモジュール (Template 側):
  - `hellen-one`: https://github.com/andreika-git/hellen-one (モジュールのフットプリントとビルドスクリプト)
  - `kicad6-libraries`: https://github.com/rusefi/kicad6-libraries
- uaEFI を載せる部分は、hellen-one の `uaefi` モジュール (`modules/uaefi/0.2/`) で、KiCad 上は `M1` (`hellen-one-uaefi-0.2:uaefi`)。
  - このモジュールが表すのは、アダプタ側の接続部品 90 点。2x2 / 1x3 の 2.54 mm ヘッダや Molex SPOX 5 ピンなどで、BOM / CPL は `uaefi-BOM.csv` / `uaefi-CPL.csv`。
  - CI の合成工程 (Docker の step1〜3) は、このモジュールの Gerber と BOM / CPL をアダプタに重ねる。uaEFI 基板そのものは合成しない。
  - **モジュールの穴 137 個は、M1 フットプリントの TH パッド 137 個と位置 (0.01 mm 以内)・穴径とも一致する**。2026-11-04 に確認済み。
    - DRL では同じ穴が 2 回ずつ列挙されていて、計 274 個。
    - 銅箔層もほぼパッドだけ。
  - そのため、**部品実装 (PCBA) をしない基板単体の発注なら、KiCad から直接出力した Gerber で足りる**。合成が意味を持つのは、JLCPCB にヘッダ類まで実装させる場合 (BOM / CPL が必要になる) だけ。
  - 部品実装しない場合、ヘッダ類 90 点は自分で用意してはんだ付けする。`uaefi-BOM.csv` がその部品リストになる。
  - 参考: NA6 の合成済み Gerber は穴 764 個 (= アダプタ単体 490 + モジュール 274)。M1 の位置には穴が重複して入っている。

## リポジトリの現状

- このフォルダは Template の `main` を git で取得したもの (2026-11-04、コミット `c3d9d11`)。
- リモート:
  - `origin` = https://github.com/chaketek/uaEFI_adapter_NB2 (公開リポジトリ、`main` を追跡)
  - `template` = rusefi/uaefi-adapter-template (上流の更新取り込み用)
- サブモジュールは Template が固定しているコミットのまま、`--recursive` で取得済み。
  - `hellen-one` は、取得したときは `a7f849a` (2025-08-21) だった。毎日の更新ワークフローが参照を進めていて、2026-12-21 時点では `5076e80` (2026-10-30)。
  - 上流の `update-hellen-one-reference` ワークフローでも更新できる。
- **プロジェクトファイル**: `uaefi-adapter-NB2.kicad_pro / .kicad_sch / .kicad_pcb / .kicad_prl`
  - Template の `uaefi-adapter.*` から名前を変更した。
  - sch / pcb は KiCad 10 形式に変換済み (sch `20260306`、pcb `20260206`)。
  - 回路図の instances の project 名と、PCB の Sheetfile も新しい名前に合わせてある。
- **`revision.txt`**: `BOARD_PREFIX=uaefi-adapter-`、`BOARD_SUFFIX=NB2`、`BOARD_REVISION=a` → 基板名は `uaefi-adapter-NB2-a`
- **プロジェクト用ライブラリテーブル**: すべて `${KIPRJMOD}` 相対で登録している。
  - `fp-lib-table`:
    - `hellen-one-common` → `hellen-one/kicad/footprints`
    - `hellen-one-uaefi-0.2` → `hellen-one/modules/uaefi/0.2`
    - `NB2` → `NB2.pretty`
    - `kicad6-libraries` → `kicad6-libraries`
  - `sym-lib-table`:
    - `hellen-one-uaefi-0.2` → `hellen-one/modules/uaefi/0.2/uaefi.kicad_sym`
    - `hellen-one-common` → `hellen-one/kicad/hellen-one-common.kicad_sym`
    - `NB2` → `NB2.kicad_sym`
    - `misc` → `kicad6-libraries/misc.kicad_sym`
  - KiCad 標準ライブラリ (`Connector_Generic`、`power`、`Connector_Molex`、`MountingHole`) はグローバルテーブルから解決される。
  - 回路図・PCB が参照するシンボルとフットプリントは、すべて解決できることを確認済み。
- **NB2 ライブラリ (Hellen NB2 から取り込み、KiCad 10 形式に変換)**:
  - `NB2.pretty/8-5353015-1.kicad_mod`: パッドは Hellen 基板上の配置品と完全に一致。3D モデルのパスは `${KIPRJMOD}/NB2.3dshapes/8-5353015-1.STEP`。
  - `NB2.kicad_sym`: シンボル `8-5353015-1`。5 ユニット・122 ピンで、Hellen 回路図のキャッシュと一致。
  - `NB2.3dshapes/8-5353015-1.STEP`
- **3D モデル** (2026-12-22 に、表示されなかった 36 部品へ割り当て)。
  - 基板上のフットプリントのモデル指定だけを変えた。ライブラリ (サブモジュール) は変えていない。「ライブラリからフットプリントを更新」で 3D モデルも更新すると、元に戻る。
  - F1〜F7、0805 の抵抗・ジャンパ・コンデンサは、KiCad 標準のモデル。元の指定 (`:hellen-one-models:`) は、KiCad にその別名を登録しないと表示されない。
  - J3〜J6 は、KiCad 10 の標準ライブラリに Molex Micro-Fit / Mini-Fit のモデルがないので、簡略モデルを自作した (`NB2.3dshapes/Molex_*_approx.step`)。外形はフットプリント、高さは JLCPCB の部品ページの値 (9.91 mm / 9.6 mm)。内部の形、ラッチ、ピンの長さは概略。
  - uaEFI 本体 (M1) にはモデルがない。
- システムの Git 設定が `core.autocrlf=true` なので、作業ツリーのファイルは CRLF になる (リポジトリ内は LF)。
  - KiCad は CRLF でも問題なく扱える。
  - hellen-one の `*.sh` をローカルの bash で直接実行すると失敗する可能性がある。

## 現在の基板の状態 (手順 6 完了時点、2026-11-05)

手順 1〜3 で外形・取付穴・車両コネクタを入れ、手順 5 でネットをつないだ。手順 5 で変えた内容は下の「回路図」「PCB (手順 5)」にある。詳細な一覧は `docs/pin-assignment.md` の「ネット名とネットクラス」。

手順 6 (配置・配線) は GPT-Astra が実施した (コミット `869db74`)。結果は [docs/layout-result.md](docs/layout-result.md)。

- 追加部品 19 点は P1 と M1 の間に配置した。仮置きしていた JP15 / P4 / J3 などの最終位置も layout-result.md にある。
- 配線は 824 セグメント、ビア 111 個。GND ゾーンは両面とも充填済み。
- 未配線 0、パリティ 0、F8 の変更候補 0。

**2026-12-20: JDM BP-VE の割り付け (v3) を回路図と PCB に反映した** (詳細は「作業の進め方」の手順 4 と docs/jdm-pin-review.md)。

- 自己電源保持回路も追加した (docs/power-hold.md)。2026-12-20 夜にリレー方式へ変えた。未配線が 65 件、仮置きが 27 点あり、まとめて配置・配線を直す。
- 製造用の Gerber は、配線が終わってから出す。

**2026-12-21: 4 層での配置・配線 (作業 B) が終わり、そのあとで USB-C とオプションポートを回路図と基板に入れた**。

- 追加した部品は 6 点: J7 (右辺に固定)、R23 / R24、F5 / R25 / R26 (未実装)。R23 / R24 は J7 の左、F5 / R25 / R26 はグループ 5 の下 (Y 79 付近) に置いた (F5 と R26 は、作業 M で動かした)。
- **作業 C (Astra、コミット `a534ee9`、`77638ea`、`3eebba3`) で 5 点を配置し、31 か所を配線した。未配線 0**。1013 セグメント、ビア 216 個。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「作業 C」。
- 受け取り後の確認 (2026-12-21): ネットリストは基準 (59 部品・375 ピン) と一致。ERC は既知の 3 件だけ。DRC は J4 / J5 の警告 2 件だけ。パリティ 0、F8 相当 0。
  - 動いた部品は仮置きの 5 点だけで、固定部品 (P1、M1、H1〜H6、J6、J7) と外形は変わっていない。
  - 配線は F.Cu / B.Cu だけ。In1.Cu の GND と In2.Cu の `+12V_RAW` は、充填後も 1 ポリゴンずつ。
  - USB の D+ / D− は 0.25 mm 幅で並走し、長さはどちらも約 51.3 mm。D+ はコネクタ本体の下 (表面) で折り返している。uaEFI 本体も USB の配線を本体の下に通しているので、同じ作り。
- **作業 C で穴径 0.3 mm のビアが 35 個入った** (グループ 5 まわりの信号と GNDA、USB の D−。パッド径は、整理のときに 0.65 mm にそろえた)。
  - それまでのビアは、すべて穴径 0.4 mm 以上だった。DRC は通る (基板の最小値は穴 0.3 mm)。
  - 発注先を決めるときは、最小穴径 0.3 mm、ランド幅 0.175 mm で作れることを確かめる。
- 配置と配線の指示は [docs/handover-astra-c.md](docs/handover-astra-c.md)。
- **配線を機械的に整えた** (2026-12-21。配線の座標を直接編集。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「配線の整理」)。
  - 行き止まりの枝 (CAN の v2 の名残 2 本、`/OUT_IAC` の切れ端)、同じ線の重なり、半端な角度、ビアのずれを直し、小径ビアを 0.65 / 0.3 mm にそろえた。
  - 今は 1000 セグメント、ビア 213 個。全配線が 0 / 45 / 90 / 135°。ネットリスト一致、DRC は警告 2 件、未配線 0、パリティ 0、F8 相当 0。
  - 引き直しが要るので残したもの (CAN と EGT が対になっていない、`/OUT_IGN2` の遠回り、インジェクタと DC2 の束のすき間の不ぞろい) は、作業 D で Astra が直した。
  - ユーザーは、見た目の整然さ (曲げの規則性、束のそろい方) まで仕上げたいと考えている (2026-12-21)。
- **作業 D (Astra、コミット `77c0a2b`、`5c2198e`) で、指示した 5 項目をすべて直した** (2026-12-21)。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「作業 D」。
  - CAN は並走 80%・すき間 0.30 mm・長さの差 3.2 mm、EGT は並走 90%・すき間 0.30 mm。`/OUT_IGN2` は 176 → 127 mm。インジェクタの束は 0.46 mm、DC2 は 0.30 mm にそろった。
- **作業 E (Astra、コミット `9530bdb`、2026-12-22) は、ユーザーが Astra に直接出した指示**。指示書はなく、内容は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「作業 E」にだけある。
  - 表裏とも 0.10 mm グリッドを基本にし、機能の近い線を並べた: IGN1・2、IGN3・4、IGN5・6、CAM・CRANK、ファン、LSU の信号 4 本、J3 の予備線。
  - CAN、EGT、USB、DC2、INJ1〜4 の経路は作業 D のまま。
  - 作業 E の時点で 1005 セグメント、ビア 219 個、配線長 5699 mm。
- **作業 D・E の受け取り後の確認 (2026-12-22)**: ネットリストは基準と一致、ERC は既知の 3 件、DRC は J4 / J5 の警告 2 件だけ、未配線 0、パリティ 0、F8 相当 0、`tools/check_tracks.py` は `RESULT: OK`。
  - 作業 D の前 (`ca941b5`) と比べて、65 個のフットプリント、外形、シルク、ゾーンの定義、基板の設定はテキストが一致した。変わったのは配線、ビア、ゾーンの充填だけ。
  - 配線は F.Cu / B.Cu だけ。In1.Cu の GND と In2.Cu の `+12V_RAW` は 1 ポリゴンずつ。保存されている充填は、充填し直した結果と一致した。
  - センサ線とノイズ源の並走は、作業 D の前とほぼ同じ。増えたのは `/EGT-` と `/OUT_IAC` の 12 mm (B.Cu、すき間 0.53 mm) で、`/IN_CAM` と `/OUT_IGN6` の並走はなくなった。

- **作業 F: 直線主体への引き直し** (2026-12-22、Claude がスクリプトで実施)。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「作業 F」。
  - **配線の方針 (ユーザー、2026-12-22)**: グリッドに沿って並べ、層をまたいでも同じ規則にする。無駄な迂回を避ける。同じ機能の線 (点火など) は並走させる。単独で長く斜めに渡さず、「直線 + 約 5 mm の 45° の折り返し」にそろえる。
  - 規則にした内容: 幹線は 0.5 mm 格子、表は縦・裏は横が基本、折り返しは縦横 3.5 mm ずつ、アナログ入力は点火・噴射・PWM の隣を避ける。
  - 1 回目 (`db8e195`) のあと、2 回目で INJ1〜4 と IGN3 / 4 を同じ形の束にそろえた。
  - 3 回目で、固定していた USB-C のコネクタ側、LDO の GND、`/VDRV` を同じ方針で直した (2026-12-22)。
  - **GND ビアには、部品のための役目があるもの (デカップリングの GND など) と、面をつなぐだけのものがある**。1 回目では配線が付いていないものをすべて動かし、C7 と R20 の GND を遠ざけてしまった。動かすときは、GND の SMD パッドから近いビアまでの距離を前後で比べる。
- **作業 G: JLCPCB の設計ルールを入れて、指摘をすべて直した** (2026-12-22、ユーザーの指示)。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「作業 G」。
  - 作業 G の時点で 779 セグメント、ビア 169 個。**DRC は 0 件**、未配線 0、パリティ 0、F8 相当 0。KiCad の画面での F8 は未確認。
- **作業 H: uaEFI を支える M3 穴を 3 か所足した** (2026-12-22、ユーザーの決定)。H7〜H9、直径 3.2 mm、メッキなし。`/IN_VIGN`、`/MIL_CMD`、`+5VP` を少しよけた。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「作業 H」。
  - 作業 H の時点で 784 セグメント、ビア 169 個。
- **作業 I: 電源の合流と、4AF / 4AG の面の分割** (2026-12-22、ユーザーの決定)。D4、D5、D6、F6 を追加し、In2.Cu の電源の面を `KEY_12V` と `+12V_RAW` に分けた。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「作業 I」。
  - 作業 I の時点で 789 セグメント、ビア 174 個。部品 63 点・383 ピン (基準のネットリストも更新)。DRC 0 件、未配線 0、パリティ 0、F8 相当 0。KiCad の画面での F8 は未確認。
- **作業 J: J3〜J5 とピンヘッダ (P3 / P4 / P8 / P30 / P32) に端子名のシルクを足した** (2026-12-23)。表裏とも。名前の意味は [docs/circuits.md](docs/circuits.md) の「J3〜J5 とピンヘッダの端子」。
  - P30 / P4 (「CHG SIG」「MIL SIG」) は、作業 O で外した。
  - 空きだった P3 は GND につないだ (ユーザーの決定)。信号を測るときと、DC2 の信号を外へ出すときの基準。基準のネットリストも更新した。
- **作業 K: J3 を CAN と電源のコネクタに変えた** (2026-12-23、ユーザーの決定)。1 番 = GND、4 番 = +12V (`KEY_12V` → F7)、3 / 6 番 = CAN H / L、2 / 5 番 = 未接続。uaEFI の LED (P3 / P4) と UART2 (P7 / P8) は使わない。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「作業 K」。
- **作業 L: J3 の +12V に F7 (5A) を足した** (2026-12-23、ユーザーの決定)。F6 と同じ部品を F6 の右隣に置いた。ネット `/CAN_12V` (POWER)。
  - 作業 L の時点で 771 セグメント、ビア 174 個。部品 64 点・385 ピン (基準のネットリストも更新)。DRC 0 件、未配線 0、パリティ 0。KiCad の画面での F8 も変更 0 件 (2026-12-23、ユーザーが確認)。
  - J5 の +12V には専用のヒューズがない (F1 の後)。つなぐ機器の側にヒューズを入れる。
- **作業 M: オプションポートをグループ 5 からグループ 1 へ移した** (2026-12-23、ユーザーの決定)。F5 と R26 も動かした。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「作業 M」。
  - 作業 M の時点で 768 セグメント、ビア 176 個。部品の数とピンの数は同じ (基準のネットリストも更新)。DRC 0 件、未配線 0、パリティ 0。KiCad の画面での F8 も変更 0 件 (2026-12-23、ユーザーが確認)。
- **作業 N: 点火を 3I = IGN1 (1・4 番気筒)、3F = IGN3 (2・3 番気筒) に変えた** (2027-01-01、ユーザーのレビューでの指摘と決定)。IGN2 は IGN3 の代わりに TP1 と 1D へ。TP1 も動かした。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「作業 N」。
  - 2・3 番に IGN3 を使うのは、rusEFI の同時点火が点火出力 1 と 3 を使うため。uaEFI の初期値のまま動く ([docs/circuits.md](docs/circuits.md) の「uaEFI F3 とファーム設定」)。IGN2 に戻さない。
  - 作業 N の時点で 774 セグメント、ビア 176 個。部品の数とピンの数は同じ (基準のネットリストも更新)。DRC 0 件、未配線 0、パリティ 0。
- **作業 O: MIL とチャージ警告灯の回路 (Q2 / Q3、R21 / R22、P4 / P30) を外した** (2027-01-01、ユーザーの決定)。2R、3U、M1 の P15 / P17 は未接続。回路図のブロック 11 もなくなった。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「作業 O」。
  - 作業 O の時点で 726 セグメント、ビア 170 個。部品 58 点・373 ピン。DRC 0 件、未配線 0、パリティ 0。
- **作業 P: ジャンパ JP1 (IN_VIGN) と JP3 (2C) を外して直結し、予備の JP15 も外した** (2027-01-01、ユーザーの決定)。JP1 と JP3 は Hellen の選択用ジャンパを写したもので、この基板では切り替える相手がなかった。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「作業 P」。
  - 2C は `/OUT_AC_FAN`、M1 の A7 は `/KEY_12V` (In2.Cu の面から直接)。ネット `/2C` と `/IN_VIGN` はなくなった。
  - Hellen の部品を写すときは、この基板での役目があるかを先に確かめる。
  - 作業 P の時点で 711 セグメント、ビア 170 個。部品 55 点・367 ピン。DRC 0 件、**ERC 0 件**、未配線 0、パリティ 0。
- **作業 Q: スイッチ入力のすべてに、プルアップとプルダウンのパッドを付けた** (2027-01-01、ユーザーの決定)。R3 / R4 / R5 / R25 のプルアップ先を +5VP から `+12V_RAW` へ変えて 4.7k にそろえ、R27〜R32 を足した。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md) の「作業 Q」。
  - 今は 722 セグメント、ビア 174 個。部品 61 点・379 ピン (基準のネットリストも更新)。DRC 0 件、ERC 0 件、未配線 0、パリティ 0。KiCad の画面での F8 は未確認。

### PCB

- **外形**:
  - Hellen NB2 の角丸長方形 (154 x 159 mm、角 R7) をそのまま移植した。
  - 座標は x 122.2〜276.2、y 43.3〜202.3 で、Hellen 座標に (+101.10168, +31.59466) を足した位置。
  - Hellen の Edge.Cuts にある余分な円 5 個は移植していない (NA6 と同じ扱い)。
  - `aux_axis_origin` は左下角 (122.2, 202.3)。
- **取付穴**:
  - `H1`〜`H6`。`NB2:MountingHole_5mm_Pad_7mm` で、Hellen と同じ相対位置にある。
  - **穴径 5.0 mm / パッド径 7.0 mm で、Hellen NB2・NA6 アダプタと同じ** (2026-12-21、コミット `5180fbf` で Astra が変更)。
    - Hellen と NA6 は、KiCad 標準の `MountingHole_4.5mm_Pad` を基板上で 5.0 mm / 7.0 mm に変えて使っている。Hellen のドリルデータも 5.0 mm。
    - この基板は、最初はライブラリのままの 4.5 mm / 9.0 mm で置いていた (移植のときの見落とし)。
    - 外形、取付穴 6 個の位置、P1 のパッド 125 個の位置は、Hellen の基板ファイルと数値で一致することを確かめた (2026-12-21)。
  - 属性は board-only、BOM / 位置ファイル対象外。
- **車両コネクタ `P1`** (`NB2:8-5353015-1`):
  - (137.10168, 63.19466)、0°、表面、locked。
  - 外形・取付穴に対する位置は Hellen と同一。
- **uaEFI `M1`**:
  - Template の位置 (149.2, 194.69) のまま。
  - 外形に対する位置は NA6 と同じ (左下取付穴 + (22.0, −2.51))。
- **GND ゾーン**: 新しい外形の外接矩形に変更した。手順 6 で両面とも充填済み (CI を使わないので、KiCad で充填したものを保存している)。
- **削除したもの**:
  - Template の `clipboard` 取付穴 6 個と旧外形
  - J1 (PPS) / J2 (ETB・TPS) と、そのシルク表記
  - コネクタ位置に残っていた裏シルク (FLEX / Rtrim / Vm / HTR+)
  - ネットのない浮きトラック 1 本
- **残したもの** (NA6 も同じ構成で残している):
  - J3 (CAN、DNP)
  - J4 (EGT)
  - J5 (+12V / FLEX)
  - プロトエリア G1 / G2
  - DC 用テストパッド (P3 / P8 / P32。P4 / P30 と JP15 は 2027-01-01 に外した)
- **手順 5 で暫定的に動かしたもの** (最終位置は手順 6 で決めた。docs/layout-result.md を参照):
  - JP15 → (183.45, 82.0)
  - P4 → (240.0, 89.0) (手順 6 で P4 は (154.0, 198.0) へ移した)
  - J3 → (261.0, 150.0) (取付穴 H4 と重なっていたため)
- **P1 の位置決めピン用の穴 (番号なし 3.5 mm、3 個) は NPTH** (2026-11-05)。
  - Hellen の定義は「銅のランドがないメッキ穴」で、DRC の指摘 (`annular_width` / `padstack` 各 3 件) になっていた。
  - `NB2.pretty/8-5353015-1.kicad_mod` と基板上の P1 の両方で、パッドの種類を `np_thru_hole` にした。レイヤは `*.Cu` / `*.Mask` で、パッド上の F.SilkS は外した。
  - ドリルデータでは、3.5 mm の穴が NPTH 側のファイルに入る。
  - 保存済みの GND ゾーン充填は、変更後に再充填した結果と一致することを確認した (充填し直し不要)。

### 回路図

- Template の「ETB Upgrade option」枠を削除した。
  - 中身は J1 / J2、電源シンボル 5 個、ラベル・ワイヤ・バスエントリなど。
  - M1 側のラベル (IN_TPS1/2、IN_PPS1/2、ETB_P/N) は残してある。IN_TPS1 は NB2 の TPS に使える。
  - 枠があった位置に、バスの端が少し残っている (見た目だけで、接続には影響しない)。
- **`P1` (`NB2:8-5353015-1`)** を左側の空き領域に置いた。
  - ユニット A〜E を (50.8, 160.02〜261.62)、25.4 mm 間隔で配置。
- **手順 5 のネット接続**:
  - P1 の使用ピン 43 本は、ピン端に置いたネットラベル (または電源シンボル) で M1 や追加部品とつないだ。未使用ピンにはノーコネクトフラグを付けている。
  - M1 側も同じく、空いていたピンにラベルを追加した。
  - 追加部品 20 点 (F1〜F3、JP1〜JP6、Q1〜Q3、R1〜R6、C1、J6) は、シートの下側 (y 300〜385) に置いた。
  - DNP (未実装) にしたのは F2 / F3 / JP4〜JP6 / R4 / R5。R1 (タコのプルアップ) の値は `TBD`。
  - 変更したテンプレートのラベル: `ETB_P`→`ALT_DRV`、`IN_FLEX`→`IN_NEUTRAL`、`OUT_FUEL_PUMP`→`OUT_PUMP`。
  - `ETB_N` のワイヤは削除し、A1 をノーコネクトにした。
  - J5 の FLEX 端子は D5 から切り離した。

### PCB (手順 5)

- 追加部品 20 点のフットプリントを、**基板の右外側 (x 290〜332、y 50〜92) に仮置き**した。最終配置は手順 6 で決める。
- 全フットプリントのパッドのネットを回路図に合わせた (158 パッド)。Template 由来の M1 のネット名の不一致も解消した。
- **ネットクラス** (`uaefi-adapter-NB2.kicad_pro` にネット名パターンで割り当て):

  | クラス | 配線幅 | ネット |
  |---|---|---|
  | POWER | 1.5 mm | +12V_RAW / KEY_12V / 4AF / 4AG / 2P / 4D / BATT_FUSED / OPT_12V / CAN_12V |
  | GND | 1.5 mm | GND |
  | WBO_HTR | 1.0 mm | LSU ヒータ |
| DC_OUT | 1.0 mm | DC2 出力 (OUT_DC2+ / OUT_DC2-)。2026-12-21 に追加。最小幅 0.8 mm |
  | INJ | 0.6 mm | インジェクタ |
  | SOLENOID | 0.6 mm | IAC / VVT / パージ |
  | LOAD | 0.4 mm | リレー、タコ、VDRV、USB_VBUS |
  | SENSOR_PWR | 0.4 mm | +5VP / GNDA |
  | Default | 0.25 mm | その他 |

  - 根拠は 2 層・35 µm 銅、IPC-2221 の外層・温度上昇 10°C。4 層にしたあとも、外層の配線にはそのまま当てはまる。内層は銅が薄いので、電流はゾーンで運ぶ。
- **設計ルール `uaefi-adapter-NB2.kicad_dru`** は 2 部構成 (2026-12-22)。KiCad は最後に一致した規則を使うので、順番を変えない。
  - 第 1 部: JLCPCB の 4 層 1 oz 用。[Cimos/kicad-druid](https://github.com/Cimos/kicad-druid) の `JLCPCB/JLCPCB.kicad_dru` (コミット `8af046d`) を無変更で入れた。MIT ライセンス (`LICENSE-kicad-druid.txt`)。AFM コンバータ (NA6 / NA8) の基板は、同じコミットの 2 層用を使っている。
  - 第 2 部: この基板の規則。電源・負荷のクラスの間隔 0.2 mm (第 1 部だけだと一部が緩む)、シルクの外形線の扱い、クラスごとの最小幅。
  - シルクの文字は、高さ 1.0 mm、線 0.15 mm 以上にする。
  - Gerber を出すときは、シルクをレジストの開口で切り取る設定を有効にする (基板ファイルでは有効にしてある。`kicad-cli` なら `--subtract-soldermask`)。
- **最小幅ルール**: `uaefi-adapter-NB2.kicad_dru` の第 2 部に、クラスごとの最小幅を書いた。
  - ネットクラスの幅は配線時の初期値でしかないため、細すぎる配線はこのルールで DRC に指摘させる。
  - 細い POWER トラックを足したテストで、エラーになることを確認済み。

### 検証結果と既知の指摘

- DRC のスケマティック・パリティ: **不一致 0 件**。未配線 0 件 (2026-11-05、NPTH 化の後に確認)。
- F8 相当の確認 (path / シート / フィルタ / ユニット / フィールド / パッドのネット・pinfunction・pintype): 変更 0 件。
- **ERC: 指摘は 0 件** (2027-01-01)。最後まで残っていた未接続ピン 2 件は、Template の予備ジャンパ JP15 を外して解消した。新しい指摘が出たら、直すべきものとして扱う。
- **残っている DRC 指摘はない** (2026-12-22、作業 G。JLCPCB の設計ルールを入れた状態で 0 件)。以前のものは次のとおり解消した:
  - 四隅の取付穴の `copper_edge_clearance` 4 件は、パッド径を 7.0 mm にして解消した (2026-12-21)。
    - 原因はパッド径 9.0 mm で、角で 0.26 mm はみ出していた。7.0 mm では外形まで 0.74 mm 残る。
    - 以前の「Hellen 由来」という記載は誤りだった (2026-12-21 に訂正)。
  - J4 / J5 のフットプリントがライブラリと違う (`lib_footprint_mismatch` 2 件、Template 由来) のは、KiCad 10 のライブラリの版に更新して解消した (2026-12-22)。
- J5 の横のシルク表記 (Template 由来で、ピンの内容と合っていなかった) は、手順 6 で「GND」「+12V」に直した。

## 参照元の要点

### uaefi-adapter-template (ベース)

- 元のファイル: `uaefi-adapter.kicad_pro / .kicad_sch / .kicad_pcb`。KiCad 7 形式 (pcb `20221018`、sch `20230121`)
- uaEFI モジュール:
  - シンボル `hellen-one-uaefi-0.2:Module-uaefi-0.2`
  - フットプリント `hellen-one-uaefi-0.2:uaefi` (Ref `M1`)
  - スルーホールピンでアダプタに接続する
  - モジュールの開口 (Edge.Cuts) はフットプリントに含まれている
- uaEFI のピン群 (シンボルのピン番号):
  - `A*`: DC モータ出力、IN_VIGN、IN_V_MAIN、GND
  - `B*`: INJ1-6、IGN1-6、LS1-4、LS_HOT1-2
  - `C*` / `D*`: アナログ入力 (TPS/PPS/MAP/IAT/CLT/AUX)、VR/HALL、KNOCK、EGT、FLEX、CAN、+5VP、GNDA
  - `E*`: +12V_RAW、WBO (Heater/Un/Ip/Vm/Rtrim)
  - `J*`: USB
  - `P*`: DC_DIR/PWM、LED、UART
- 回路図では、M1 のピンから出たワイヤにローカルラベルを付けている。バスは見た目のためのもので、接続はラベル名で決まる。
- Template の GND ゾーン (122.9〜275.9 x 45.7〜197.2) は、もともと NA/NB の枠に合わせた大きさになっていた。

### hellen-miata-NB2 (取り込み元)

- 最終更新は 2022 年。`hellen72_NB2.kicad_*` は KiCad 6 形式 (pcb `20211014`)。もとは Altium から変換したもので、`boards/*/AD/` に Altium 版が残っている。
- 最新リビジョンは `revision.txt` で `BOARD_SUFFIX=72_NB2`、`BOARD_REVISION=f`。`boards/hellen72_NB2-f/` に製造データ一式がある。
- **車両コネクタ**:
  - TE `8-5353015-1`
  - Hellen 上の Ref は `P2`、座標 (36, 31.6)
  - 部品データはリポジトリ直下の `8-5353015-1.kicad_mod / .kicad_sym / .STEP`
- **ピン番号とピン名**:
  - フットプリントのパッド番号とシンボルのピン番号は **1〜122** で、両者は一致している。
  - **シンボルのピン名が Mazda のピン名** (1C、1F、…、4AF、5H など) になっている。
  - 例: pin 1 = 1C、pin 31 = 4F、pin 40 = 1B、pin 122 = 4AF
- **`connector-mapping.txt` はこのフットプリントと番号が合わない**。番号 1〜94 の別体系 (旧 Hellen72 フレーム用と思われる) なので、使わないこと。
  - 例: txt では 31 = 1B だが、フットプリントでは 31 = 4F。
- **機能割り当て**:
  - 正は `hellen72_NB2.kicad_sch` (コネクタシンボル各ユニットのピンに接続されたネット名)
  - `boards/hellen72_NB2-f/board/hellen72_NB2-f-schematic.pdf` でも確認できる
- **外形**: 角丸長方形 21.1〜175.1 x 11.7〜170.7 (154 x 159 mm、角 R7)。
  - 4.5 mm パッド付き取付穴が 6 個: x 26.1 / 170.1、y 16.8 / 98.8 / 165.6。
  - NB 純正ケース用の M4 x 10 mm ネジ。
- `hellen72-frame-specs.txt`: Hellen72 フレームの仕様。ジャンパ抵抗の選択肢がある (3L = AFR/IGN7、3Z = GNDA/IGN5、4K = V5A/IGN6、4U = MAP2/IGN8、IN_VIGN = 4S/4T)。
- `releaseNotes.md` に「2002 vign fix」など年式による差分の記述がある。
- ユーザードキュメント:
  - https://github.com/rusefi/rusefi/wiki/Hellen-NB2
  - https://github.com/rusefi/rusefi/wiki/Mazda-Miata-2001
  - https://github.com/rusefi/rusefi/wiki/Mazda-Miata-2003

## 作業の進め方

1. ~~Template をこのフォルダに展開 (サブモジュール込み)、ライブラリテーブル作成、`revision.txt` 設定とファイル名変更~~ (完了)
2. ~~Hellen NB2 から外形と取付穴を移植~~ (完了)
3. ~~車両コネクタ `8-5353015-1` をプロジェクトライブラリに取り込み、Hellen と同じ相対位置に配置~~ (完了)
4. Hellen の回路図から車両コネクタのピンごとの機能を抽出し、uaEFI のピンへの割り当て表を作る。
   - **案 v2: [docs/pin-assignment.md](docs/pin-assignment.md)** (2026-11-04、ユーザーの決定を反映済み)。
     - 122 ピンの内訳は、接続 40 / 任意 3 / 不要 4 / 未使用 75。
     - uaEFI の LS 出力 12 本はすべて使用。タコ / MIL / チャージ警告灯は、IGN5 / IGN6 / IGN3 + 外付けローサイドドライバで駆動する。オルタネータは A5。
     - 空いているのは IGN4 と A6。
   - 残り: 表の「残っている確認事項」(2P / 4D の接続先、ブレーキ / A/C の方式、A5 のファーム設定、タコのプルアップ値、JDM 配線図との照合、グループ 1 / 5 の有無)。
   - **JDM はピンアサインが USDM (Hellen) と違う可能性が高い** (2026-11-05、ユーザー)。
     - ユーザーが JDM の整備書からアサインを決めて渡す。
     - 受け取ったら、案 v2 と 1 ピンずつ突き合わせて、差分 (ピン名・機能・追加 / 削除する出力) を表にする。
     - そのうえで、回路図 (手順 5) と配線 (手順 6) のどこを直すかを洗い出す。
   - **対象車のエンジンは BP-VE (1.8 L、VVT 付き)** (2026-11-05、ユーザーが確認)。
   - **照合結果 (v3 案): [docs/jdm-pin-review.md](docs/jdm-pin-review.md)** (2026-11-05、JDM 配線図 B-1a〜B-1d「BP-VE [RS]」から読み取り)。
     - v2 との主な違い:
       - メインリレーは PCM 制御でない (IG1 で直接励磁)。3H / 4S は端子なし。IN_VIGN は 4AF から取る。
       - 燃料ポンプは 2M ではなく 2O。
       - 4I は MT 車の GND (クラッチスイッチはニュートラルスイッチと並列に 4H)。
       - 2P (ISC) と 4D (OCV) は PCM から 12V を出す端子 → F2 / F3 を実装する。
       - 4AE は吸気圧センサ → D9 IN_MAP へ直結 (2026-12-20 ユーザー決定)。
       - ブレーキは 12V 入力 (R4 不要)。A/C 要求は GND に落とす方式と推定 (R5 を実装)。
     - 点火は 3I = コイル No.1 (1・4 番気筒) = IGN1、3F = コイル No.2 (2・3 番気筒) = IGN3 (2027-01-01、ユーザーの決定。それまでは Hellen の並びのまま、3F = IGN1、3I = IGN2 だった)。Hellen (USDM) と Link とは、気筒の対応が逆。
     - B1-01 のグループ 2〜4 の端子配列は P1 のパッド配置と一致した。グループ 1 / 5 の端子はない。
     - 最初に誤って受け取った B6-ZE 用 (B-2a〜B-2d) とは、4R / 4D (OCV) とコイルの構成だけが違う。
   - **Link G4X の MX5 NB2 プラグイン ECU のマニュアル (1.9 Pinouts) とも照合した** (2026-12-20、https://downloads.linkecu.com/docs/plugin-ecus/mx5xnb2.pdf の P15〜16)。
     - v3 案とほぼ一致した。3H / 4S は Mazdaspeed のみ、2R = MIL、3U = チャージ警告灯、3Q / 4E / 4T は未使用。
     - Link は燃料ポンプを 2M と 2O の両方につないでいる。
       - ユーザー決定 (2026-12-20): この基板は 2O だけにする。2M はノーコネクト。
     - Link は 4D をハイサイド駆動、4R を GND にして OCV を動かす。v3 案 (Hellen と同じ、4D = 12V、4R = ローサイド) でも OCV にかかる電圧は同じなので変更しない。
     - **純正 MAF には入力のプルダウンが要る** (Link はジャンパで入れる)。v3 案に抵抗の追加を足した。
       - ユーザー決定 (2026-12-20): IN_MAF ↔ GNDA に抵抗のパッドだけ用意し、未実装 (DNP、値 `TBD`) にする。値は実機で MAF の出力を見て決める。
   - jdm-pin-review.md の「ユーザーが埋める項目」(11 項目) は、回路図に関わるものがすべて決まった (2026-12-20)。
     - Link の資料で解決: 6 項目。ユーザーが決定: MAF のプルダウン (パッドのみ)、2M (ノーコネクト)、4AE (D9 に直結)。
     - 残っていた 2 つも決まった: 点火コイルと気筒の対応は 2027-01-01 (上の「点火は…」)、4F は 2026-12-22 に R5 の実装で。R1 は TC4427 への変更でなくなった。
   - **v3 を回路図と PCB に反映した** (2026-12-20)。
     - 回路図: JP2 / JP4〜JP6 / R2 を削除。P1 の 2M / 3H / 3W / 3X / 4I / 4S / 4AD と M1 の B9 / C9 / C15 をノーコネクトに。2O = OUT_PUMP、4AE と M1 D9 = IN_MAP、JP1 の 1 番を +12V_RAW に。F2 / F3 を実装に。R7 (MAF のプルダウン、DNP、値 TBD) を追加。
     - PCB: 消えたネットの配線と、削除した部品につながっていた配線の切れ端を削除し、GND ゾーンを充填し直した。R7 は基板の右外側 (300, 60) に仮置き。
     - ネットクラスのパターンから `/3H`、`/4S`、`/OUT_MAIN_RELAY` を外した。
     - 確認: パリティ 0、F8 相当の変更 0、DRC は既知の 6 件だけ、ERC は前と同じ (未接続ピン 3、孤立ラベル 4)。
     - **未配線 5 件**: M1 B16 → P1 2O (OUT_PUMP)、P1 4AE → M1 D9 (IN_MAP)、JP1 の 1 番 → +12V_RAW、R7 の 2 本 (IN_MAF / GNDA)。
   - **自己電源保持回路を回路図と PCB に入れた** (2026-12-20、[docs/power-hold.md](docs/power-hold.md))。
     - 13 点 (F4、D1、Q4、Q5、Q6 (DNP)、ZD1、ZD2、R8〜R10、R11 / R12 (DNP)、JP7) を追加。PCB では基板の右外側 (x 295〜336、y 75〜104) に仮置き。
     - Q4 / Q5 のフットプリントは NA8 から `NB2.pretty/TO-252-2_TabExtension1.8mm` に複製した。
     - +12V_RAW は接続先が変わるので既存の配線をすべて削除した。
     - ネットクラス POWER に `/KEY_12V`、`/4AG`、`/BATT_FUSED`、`/BATT_PROT` を追加。
     - 確認: パリティ 0、F8 相当 0、DRC は既知の 6 件だけ、ERC に新しい指摘なし。**未配線 34 件**。
   - **保持回路をリレー方式に変え、Astra の TC4427 への変更とあわせて PCB に反映した** (2026-12-20 夜)。
     - 回路図: Q4 / Q5 / Q6、ZD1 / ZD2、R8〜R12 を削除。K1 (ACJ1112)、D2 (コイル直列)、D3 (コイル還流。どちらも B5819W) を追加。F2 / F3 の 2 番を `+12V_RAW` へ。F4 を 7.5A に。
     - フットプリント `NB2.pretty/Relay_SPDT_Panasonic_ACJ1` を新規作成 (データシートの基板加工図から。パッド 11 = COM、12 = NC、14 = NO、A1 / A2 = コイル)。**現物での確認はまだ**。
     - PCB: 回路図にない 12 点 (FET まわり 10 点と Q1、R1) を削除。接続が変わった 5 ネット (`/ALT_DRV`、`/OUT_IGN3`、`/OUT_IGN5`、`/OUT_IGN6`、`/OUT_TACH`) の配線と、R1 への枝を削除。23 点を追加して基板の右外側に仮置き (x 295〜340、y 118〜193)。P15 / P17 の既存配線は、ネット名を `/MIL_CMD` / `/CHG_CMD` に変えただけ。
     - ネットクラス: POWER から `/BATT_PROT` を外し、LOAD に `/VDRV` を追加。
     - 確認: ERC は既知の 3 件と孤立ラベル 3 件、パリティ 0、F8 相当 0、DRC は既知の 6 件だけ。**未配線 65 件、仮置き 27 点**。584 セグメント、ビア 89 個。
     - `docs/handover/netlist-baseline.txt` を更新した (53 部品、348 ピン)。
     - 作業には `build/relay/` (作業コピー、`.gitignore` 対象) を使った。
   - **U2 (TC4427 用の LDO、TPS7B8601) は残す** (2026-12-21、ユーザーの決定)。
     - Hellen NB2 にはない部品 (Astra が追加)。Hellen は出力モジュール内の過電圧遮断回路で TC4427 の電源を守っている。この基板ではその役目を U2 が持つ。
     - 詳細は [docs/circuits.md](docs/circuits.md) の「TC4427」。
   - **作業 B (4 層での再配置・再配線) は Astra が完了した** (2026-12-21、コミット `cd8ac0b`、`3885b9d`、`5180fbf`。結果は [docs/layout-result-4layer.md](docs/layout-result-4layer.md))。
     - 受け取り後の確認 (2026-12-21): ネットリストは基準と一致 (53 部品、348 ピン)。ERC は既知の 3 件と孤立ラベル 3 件。未配線 0、パリティ 0、F8 相当 0。DRC は J4 / J5 の `lib_footprint_mismatch` 2 件だけ。793 セグメント、ビア 166 個。
     - ネットクラスの定義・割り当てと DRC の重大度は変わっていない。`.kicad_pro` の差分は KiCad が書く既定値だけ。
     - K1 の 3D モデル (`NB2.3dshapes/ACJ1112.step`) も Astra が追加した。
   - **作業 C (USB-C とオプションポートの配置・配線) は Astra が完了した** (2026-12-21、コミット `a534ee9`、`77638ea`、`3eebba3`)。引き継ぎ文書は [docs/handover-astra-c.md](docs/handover-astra-c.md)。
   - **作業 D (配線を整える引き直し) と作業 E (グリッドの統一と機能別の並走) は Astra が完了した** (2026-12-21、2026-12-22)。引き継ぎ文書は [docs/handover-astra-d.md](docs/handover-astra-d.md)。作業 E は、ユーザーが Astra に直接指示した。
   - **次: 手順 7 (Gerber とドリルの出力)**。その前に、製造条件 (発注先、板厚、内層の銅厚、最小穴径 0.3 mm) を決め、現物での確認 (K1、J7、ケース、uaEFI との接点) を進める。
   - 以下は作業 B を依頼したときの記録。作業 R と A は Astra が完了した (2026-12-20、コミット `d3fd390`、`6e61e31`、`494526e`)。
     - **引き継ぎ文書: [docs/handover-astra.md](docs/handover-astra.md)** (2026-12-20 作成、2026-12-21 に作業 B 用へ書き直し)。配線担当 (GPT-Astra) に渡す。
     - 作業 R (2026-12-20 にユーザーの指示で追加): 動作実績のある Hellen NB2 の回路と突き合わせるクロスレビュー。結果は `docs/review-hellen.md` にまとめさせる。回路は直させず、報告だけ。
       - 重大度「高」の指摘が出たら、作業 A までで止めて、ユーザーの判断を待つ (回路が変わると配線がやり直しになるため)。
       - 端子の有無とピンの機能は JDM の配線図を優先し、回路の作り (駆動方式、保護、プルアップなど) は Hellen を実績のある例として見る、という前提にしてある。
     - 作業 A: 回路図を回路ブロックごとに読みやすく描き直す (接続・ネット名・部品番号は変えない。シンボルは移動だけ、置き直さない)。
     - 作業 B: 基板を 4 層にし、仮置きの 27 点を配置し、未配線 65 か所を配線する ([handover-astra.md](docs/handover-astra.md) の 7 節)。自己電源保持回路 (リレー K1) は基板の右上 (4AG / 4AF の近く) にまとめる。G1 / G2 は動かしてよい。
       - ユーザーが作業 B に進むと決めた (2026-12-21)。レビューの「高」3 件は、H1 = TC4427 への変更、H2 = リレー方式で対応済み。H3 (uaEFI との積層接点) は組み立てのときの確認事項として残る。
     - 受け取ったら、`tools/check_netlist.py` で接続が変わっていないことを確かめる (下の「作業上の注意」)。
   - 整備書の画像はリポジトリに入れない (著作物、公開リポジトリのため)。
   - **JDM の配線図 (B-1a〜B-1d) をもう一度読み直し、端子の対応に誤りがないことを確かめた** (2026-12-22)。51 端子のうち 39 本を使い、残りは意図して開放。
   - 読み直しの結果を受けて、ユーザーが次の値を決めた (2026-12-22、回路図と基板に反映済み。配線は変わっていない)。
     - **R5 (A/C 要求 4F のプルアップ) を実装する**。相手はプレッシャスイッチとフロストスイッチの直列で、GND に落ちる方式。今は 4.7k で `+12V_RAW` へ (2027-01-01)。
     - **F1 = 10A、F2 / F3 = 5A**。1206 の現物の候補は [docs/pcba-jlcpcb.md](docs/pcba-jlcpcb.md)。F4 は 3A、F6 (LSU のヒータ) は 5A (2026-12-22 の回路変更で決定)。F7 (J3 の +12V) は 5A (2026-12-23)。
   - **uaEFI の 2×2 ヘッダで届かない極がある** ([docs/circuits.md](docs/circuits.md) の「uaEFI との接点」)。必ず要るのは B1、B10、E3、E6 (P15 / P17 は 2027-01-01 から不要)。
     - uaEFI は、直接はんだ付けかピンソケットのどちらかで載せる (2026-12-22、ユーザー)。今の基板のままで、どちらでも組める。どちらも uaEFI に Mini-Fit が付いていないことが前提。
     - 直接なら JST RT-01T-1.0B (直径 1.0 mm)、ソケットなら 1 極のピンソケットとピンヘッダでつなぐ。ソケットのときは H7〜H9 にスペーサを立てる。
5. ~~回路図で P1 と uaEFI のピンを接続し、周辺部品を追加する。PCB に反映し、ネットクラスを設定する~~ (完了、2026-11-04)。
   - 未確定項目は DNP や値 `TBD` にしてある。確定したら実装 / 値を変える。
     - 2P / 4D: F2 / F3 を DNP
     - ブレーキ / A/C 要求のプルアップ: R4 / R5 を DNP
     - タコのプルアップ: R1 の値が `TBD`
     - オルタネータを A5 で駆動できるかのファーム確認
6. ~~部品の最終配置 (コネクタと uaEFI の間の領域、JP15 / P4 / J3 / J4 / J5 など) と配線を行う~~ (GPT-Astra が実施、2026-11-05 にコミット `869db74`。JDM の割り付けしだいで修正する)。
   - 結果: [docs/layout-result.md](docs/layout-result.md)。
   - **作業の指示書: [docs/layout-brief.md](docs/layout-brief.md)**。画面操作で配置・配線する担当者 (GPT-Astra など) に渡す。
     - 中身: 禁止事項、配置先、配線ルール、完了条件、報告内容。
   - 準備として、M1 を固定 (locked) にした。P1 と H1〜H6 は手順 3 から固定済み。
   - **J6 (LSU コネクタ) は右辺に配置して固定した** (ユーザー決定)。
     - 位置 (261.65, 110.0)、向き 270°。嵌合面は基板の右端から 0.5 mm 内側で、外側を向く。
     - 純正ケースの右側面に、LSU のハーネスを通す穴が必要になる。
   - 残り: ケース内の高さと干渉を確認する (Astra の環境では J3〜J6 の 3D モデルが表示されず、未確認)。
7. JDM の割り付けを反映したあと、DRC を通し、KiCad から Gerber とドリルファイルを出力する (PCBA をする場合だけ CI を有効にして BOM / CPL も生成する)。
   - ドリルは PTH / NPTH の 2 ファイルに分かれる (P1 の位置決め穴は NPTH 側)。

## 未確定事項・要確認

- **JDM と USDM の差異**: Hellen NB2 は主に USDM の 2001-2005 NB2 で検証されたもの。JDM NB2 (NB8C 後期、BP-VE) の ECU ピン配置や使用ピンの違い (O2 センサの数、イモビライザ、年式差など) は未確認。
  - ユーザーが JDM の整備書からアサインを決めて渡す予定 (2026-11-05)。違う可能性が高い。
  - エンジンは BP-VE と確定 (2026-11-05)。BP-VE 用の配線図で照合した結果は docs/jdm-pin-review.md (v3 案、未反映)。
- uaEFI の出力数: 必要な出力はすべて収まっている。
  - 必要な出力: インジェクタ 4、IGN 2、メインリレー、燃料ポンプ、ファン 2、A/C リレー、VVT、IAC、パージ、オルタネータ、タコ。
  - キャニスタ (CDCV)、VTCS、EGR、COP 用の予備 (2O / 3N) は見送り。
- 補助コネクタ J3 (CAN) / J4 (EGT) / J5 (FLEX) を最終的に残すかどうか (現在は NA6 に倣って残している)。
- 自己電源保持回路 (2026-12-20 に回路図へ追加済み) で残っていること:
  - 実機での確認: 保持中に IN_VIGN が下がること、4AG の電流 (0.5 A 程度の見込み) で K1 の接点が導通すること、JP7 を切った状態で走れること、起動の順序 (A7 → B9 → A8)、クランキング中の保持、キー OFF から B9 が OFF になるまでの時間、待機電流。
  - rusEFI の `mainRelayDisableTime` の値 (既定の 1 秒では、回転停止の検出と書き込みに足りない可能性がある)。
  - リレー K1 (ACJ1112) の現物でフットプリントを確かめる (端子の位置と穴径)。ケース内の高さ (13.5 mm) も確かめる。
  - NA8 のリポジトリはローカルの `D:\NA8_m600_to_rusEFI` (GitHub は非公開の `chaketek/NA8_m600_to_rusEFI`)。設計メモは `docs/power-switch.md`。
- **JLCPCB での PCBA を検討中** (2026-12-21、ユーザー)。大物のコネクタとリレーは手はんだの前提。
  - 調査結果は [docs/pcba-jlcpcb.md](docs/pcba-jlcpcb.md)。Economic PCBA で SMD 35 点 (21 種類) を実装できる見込み。
  - **見積もり用のファイルは `python tools/make_pcba.py` で作る** (2026-12-22)。Gerber の zip、BOM、CPL が `build/fab/` に出る。作業コピーに対して動くので、KiCad を開いたままでよい。DRC、ERC、基準のネットリスト、部品表の照合も行い、1 つでも通らなければファイルを作らない。
    - **基板や回路図を直したあとの手順は、Skill の [after-pcb-edit](.claude/skills/after-pcb-edit/SKILL.md) にまとめた** (`/after-pcb-edit`)。
    - LCSC 番号、実装 / 手はんだ / DNP の区分、向きの補正は `tools/pcba-parts.csv` にある。部品や値を変えたら、この表も直す (食い違うとスクリプトが止まる)。
    - 概算は、基板 5 枚 + 実装 2 枚で約 123 ドル。U2 (TPS7B8601) は JLCPCB の在庫が 3 個しかない。
  - 残り: 実装する枚数、表面処理、ツーリング穴。
  - PCBA にするかどうかは未決定。決まったら、「設計の前提条件」の「部品実装 (PCBA) はしない」を直す。
- オプションポートと USB-C (2026-12-21 に追加) で残っていること:
  - グループ 1 の相手側プラグ (TE 353028-1、端子 316838 / 316836) が、このヘッダに嵌合するか (図面では合う。現物は未確認)。
  - M1 の A2 / A6 / C9 は、uaEFI 側に 2×2 ヘッダの相手がない極 (docs/review-hellen.md の H3)。DC2 と BUTTON3 を使うには、単極接点がつながっている必要がある。
  - USB の J1〜J3 (5 ピンの位置) が、アダプタと uaEFI の間でつながること。
  - J7 のフットプリントと現物の照合、ケースの右側面の開口の位置。
  - F5 / R25 / R26 / R32 を実装するか (つなぐ機器で決める)。

## 作業上の注意

- **タブ付きの部品 (SOT-223 など) は、型番ごとのタブの接続先と、フットプリントのタブのパッド番号を突き合わせる**。
  - 同じシリーズでも、型番の 1 文字でタブの接続先が変わる (ZXMS6005SG はソース、DG はドレイン)。ERC、DRC、パリティでは見つからない (2026-12-21 の Q2 / Q3。この 2 つは 2027-01-01 に外した)。
  - **全部品の照合は 2026-12-22 に済み、ほかに食い違いはなかった** ([docs/circuits.md](docs/circuits.md) の「ピン配置の照合」)。型番を変えたら、その部品だけやり直す。
- **部品やネットを外したら、行き止まりの枝が残っていないかを確かめる**。
  - v3 で CAN のジャンパを外したとき、M1 の D7 / D8 から伸びる枝 (計 40 mm、ビア 3 個) が残り、2026-12-21 のレビューまで気づかなかった。
  - 両端がつながった枝は、DRC の未配線にも「ぶら下がり」にも出ない。ネットごとに、パッドで終わらない端から順にたどって調べる。
- **KiCad が開いているあいだは、回路図・基板・`.kicad_pro` を書き換えない**。ロックファイル (`~*.lck`) と `tasklist` で確かめる。
  - 作業コピー (`build/opt/` など) で変更と検証を済ませ、KiCad を閉じてもらってから実ファイルに反映する。
  - 作業コピーにライブラリのジャンクションを張ったときは、`rm -rf` で消さない (リンク先のサブモジュールまで消える)。PowerShell の `(Get-Item <path>).Delete()` でジャンクションだけ外す。

- **回路図は、左を入力、右を出力にして描く** (2026-12-22、ユーザー)。ダイオードやヒューズも、電流が左から右へ流れる向きに置く。GND へ落ちる部品と還流ダイオードは縦でよい。
  - **電源の流れは、同じブロックの中ではラベルで飛ばさず、線でつなぐ** (2026-12-23、ユーザー)。ネットリストを見なくても、4AF から 2P / 4D / A8 まで追えるようにする。
  - このために、ブロック 03 (4AF、F1) と 04 (保持回路、F2 / F3、D4) の枠を 1 つにまとめ、見出しを「03 + 04」にした。ほかのブロックの番号は変えていない。
- **部品の値を変えたら、基板のシルクに直接書いた文字 (`gr_text`) も探す**。F4 の横の「7.5A」が、値を 3A に変えたあとも残っていた (2026-12-22)。DRC、パリティ、F8 では見つからない。
- ファイルは KiCad 10 で編集・保存する。Hellen のファイルは参照用として読むだけにし、直接書き換えない。
- `revision.txt` のリビジョンは内容を変更する前に上げる (上流の規約)。まだ一度も製造していないので、現在は `a` のまま。
- closed source の hellen-one モジュールの中身を推測で再現しない。
- ドキュメントとやり取りは日本語。KiCad のネット名・ピン名は上流 (英語) の表記に合わせる。
- **KiCad 10.0.3 の Python (pcbnew) で `BOARD.Remove()` を使わない**。
  - 削除したアイテムの Python オブジェクトが解放されると SWIG の型情報が壊れ、座標が `SwigPyObject` で返るようになる。
  - その状態で処理を続けると、wx のアサートダイアログ (kimathLogOverflow) が出て止まる。
  - 削除や移動は S 式のテキスト編集で行い、pcbnew API は追加だけに使う。
- pcbnew をスクリプトで動かすと、GUI のダイアログが出て処理が止まることがある。`timeout` を付けて実行する。
- ライブラリの解決を確認するとき:
  - `kicad-cli sch erc` は、シンボルライブラリが見つからなくても違反として報告しない。シンボル側は各 `lib_id` が実在するかを直接照合する。
  - フットプリント側は `kicad-cli pcb drc --severity-all` の `lib_footprint_issues` で確認できる。
  - 回路図との整合は `kicad-cli pcb drc --schematic-parity` で確認できる。
- `kicad-cli` で DRC / ERC / render を実行すると `.kicad_prl` (表示設定) が書き換わる。コミットしない場合は元に戻す。
- ネットクラスの割り当ては、ネット名の完全一致パターン (`.kicad_pro` の `netclass_patterns`)。ネット名を変えたり追加したりしたら、パターンも更新する。
- 回路図の接続を変えたら、PCB に反映する。GUI なら「回路図から PCB を更新」、スクリプトなら pcbnew でパッドのネットを同期する (`Remove()` は使わない)。
  - 反映後は `kicad-cli pcb drc --schematic-parity` で不一致 0 件を確認する。
- `pcbnew` の `FOOTPRINT` に `AddField` はない。ユーザーフィールドは `SetField(name, value)` で追加する。DNP は `SetDNP(True)`。
- **`kicad-cli pcb drc --schematic-parity` が 0 件でも、F8 が 0 件とは限らない**。
  - パリティチェックは、フットプリントの `path` (シンボルとの対応) が無くても、リファレンスで照合して通ってしまう。
  - 2026-11-04 に、P1 と追加部品 20 点の `path` が空のままだった。原因は、ネットリストの `(sheetpath (tstamps "/"))` をシンボルの UUID と取り違えたこと。
    - 配線担当の F8 で「21 点を新規追加」と出て発覚し、修正済み。
- スクリプトで PCB を回路図に合わせるときは、F8 (`pcbnew/netlist_reader/board_netlist_updater.cpp`) と同じ項目をすべてそろえる。そうしないと、F8 に変更が出る。
  - フットプリント: `path` (= "/" + シンボル UUID)、`sheetname` / `sheetfile`、`ki_fp_filters`、`units` (ユニット情報)、フィールド
  - パッド: ネット、`pinfunction`、`pintype`
  - `units` は Python から扱えない (vector がラップされていない) ので、テキストで書く。書式は `(units (unit (name "A") (pins "1" "2")))`。
- KiCad は、ノーコネクトのピンに同じ番号のパッドが複数あると、2 個目以降を `<ネット名>_1` などの別ネットに分ける。
  - M1 の D3 / D4 / D9 / D11 / D12 / C16〜C18 がこれに当たり、正しい動作。
  - F8 のプレビュー (ドライラン) は、基板に保存されている古い `pintype` で判定する。そのため、プレビューにだけ誤った分割が出ることがある (以前の E1 / E2 / E4 / E5)。
- **配線の規則性の確認**: `tools/check_tracks.py` (2026-12-21 追加)。`python tools/check_tracks.py uaefi-adapter-NB2.kicad_pcb`。
  - DRC では見えない乱れを数える: 0 / 45 / 90 / 135° 以外の線、同じネットの重なり、行き止まりの枝、空き地の 45° 以外の曲げ、ビアの種類。この 5 項目で `RESULT: OK / NG` を出す。
  - 対 (USB、CAN、EGT、DC2) の並走の割合とすき間、インジェクタの束のすき間、遠回りの度合いも出す。対と束の一覧は、スクリプトの先頭にある。
  - 基板ファイルを読むだけ。保存済みのファイルを調べるので、KiCad で編集中の内容は保存してから実行する。
- **配線を直接書き換えるとき** (2026-12-21 に実施): セグメントとビアは、基板ファイルのテキストを編集する。編集したら `kicad-cli pcb drc --refill-zones --save-board` で全層を充填し直し、DRC・パリティ・F8 相当・`check_tracks.py` で確かめる。
  - **ビアを動かしたら、古いゾーンの塗り (`filled_polygon`) をファイルから消してから充填し直す**。塗りが残っていると、KiCad が読み込み時に、動かした先の塗りに合わせてビアのネットを付け替える (GND のビアが `+12V_RAW` になった。2026-12-22)。充填の前後で、ビアのネットが変わっていないことも確かめる。
  - 向いているのは、規則がはっきりした直し (重なりの削除、半端な角度、面取り、ビアの寸法)。経路を通し直す配線は、画面の配線ツールを使う Astra のほうが向いている。
- **回路図の接続が変わっていないことの確認**: `tools/check_netlist.py` (2026-12-20 追加)。
  - `kicad-cli sch export netlist --format kicadsexpr -o build/sch.net uaefi-adapter-NB2.kicad_sch` のあと、`python tools/check_netlist.py compare docs/handover/netlist-baseline.txt build/sch.net`。
  - 部品 (番号・値・フットプリント・DNP などのフラグ) と、ピンごとのネット名を基準と比べる。電源シンボルの増減は無視する。
  - 回路を意図して変えたときは、`python tools/check_netlist.py dump build/sch.net > docs/handover/netlist-baseline.txt` で基準を更新する。
  - `build/` と `.history/` は `.gitignore` に入れてある。
- **Astra から戻ったら、Astra のコミットと結果の文書 ([docs/astra-result.md](docs/astra-result.md) など) を先に読む**。
  - ユーザーが Astra に直接出した指示が、そこにしか書かれていないことがある (例: 4 層化。2026-12-21 に気づいた)。
- 最終確認は、KiCad の画面で F8 を開いて「変更 0 件」を見ること。`kicad-cli` には F8 に相当するコマンドがない。
  - **「P1 のシンボルの関連付けを … から … へ変更します」だけは、出ても実害がない** (2027-01-01 に確認)。
    - P1 は 5 ユニットのシンボルで、KiCad はそのうち 1 つの ID を代表に選ぶ。選ばれるユニットは回路図の読み込み順で変わるので、P1 に触っていなくても出る。
    - 2 つの ID がどちらも P1 のユニットなら、更新してもしなくてもよい。F8 はどのユニットの ID でも P1 と照合するので、部品の置き直しやネットの変更は起きない ([board_netlist_updater.cpp](https://gitlab.com/kicad/code/kicad/-/blob/10.0/pcbnew/netlist_reader/board_netlist_updater.cpp))。
    - P1 の ID: 45dbb865 (A)、c310ec1b (B)、990326a7 (C)、08ca08d4 (D)、f554969f (E)。これ以外の ID か、P1 以外の部品で出たら、原因を調べる。
  - どうしても対応が崩れたときは、F8 の「リファレンス指定子に基づいてフットプリントをシンボルに再リンク」を使う手もある。
