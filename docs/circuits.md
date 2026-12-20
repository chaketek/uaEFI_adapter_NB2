# 回路一覧と設計根拠

> 2026-12-20 作成。アダプタ基板に載っている「直結以外の回路」を機能ごとに並べ、どの設計から持ってきたか (根拠) をまとめた索引。
> - 部品の値と接続は、同日の回路図のネットリストと照合してある。
> - 詳しい説明は既存の文書にある。この文書は入口で、各行から該当の文書へリンクしている。
> - 車両コネクタと uaEFI を 1 対 1 でつなぐだけのピン (インジェクタ、点火、センサなど) は載せていない。そちらは [jdm-pin-review.md](jdm-pin-review.md) の「端子のある PCM 端子」の表を見ること。

## 根拠にしている資料

| 略称 | 資料 | 何の根拠か |
|---|---|---|
| Hellen | rusefi/hellen-miata-NB2 rev f の回路図 (`hellen72_NB2.kicad_sch`) | NB2 用の一体型基板。車両ピンごとの回路の実例 (主に USDM) |
| NA6 | rusefi/uaefi-NA6-adapter の回路図 | uaEFI アダプタの完成例。uaEFI のどのピンで何を駆動するかの実例 |
| NA8 | `chaketek/NA8_m600_to_rusEFI` の `docs/power-switch.md` | 自己電源保持回路 (Pch FET) |
| uaEFI | rusEFI ファームの uaEFI ピン定義 (`connectors/*.yaml`、`board_configuration.cpp`) | 各ピンの入出力の種類、プルアップ / プルダウン、初期割り当て |
| JDM | 整備書の配線図 B-1a〜B-1d (BP-VE) | 対象車の実際の配線。[jdm-pin-review.md](jdm-pin-review.md) |
| Link | Link G4X MX5 NB2 プラグイン ECU のマニュアル (1.9 Pinouts) | 市販のプラグイン ECU での扱い。[jdm-pin-review.md](jdm-pin-review.md) の「Link G4X MX5 NB2 との照合」 |
| ユーザー | ユーザーの決定 | 設計の前提条件。[CLAUDE.md](../CLAUDE.md) の「設計の前提条件」 |

## 回路の一覧

### 電源

| 機能 | 車両ピン | uaEFI | 回路 (部品) | 根拠 | 詳細 |
|---|---|---|---|---|---|
| 自己電源保持 (キー OFF 後も Burn が終わるまで給電) | 4AG (常時 12V、10A ROOM) | A8 (IN_V_MAIN)、B9 (メインリレー出力) | F4 (5A) → D1 (TVS、SMBJ22CA) → Q4 (逆接保護) → Q5 (電源スイッチ) → +12V_RAW。ゲートまわりは ZD1 / ZD2 (BZT52C16)、R8 (100k)、R9 (10k)、R10 (1k)。B9 は JP7 経由で Q5 を ON にする | **NA8** の採用案をそのまま使用 (入力だけ 4AG に変更)。必要になった理由は **JDM**: メインリレーが IG1 で直接励磁され、PCM から保持できない | [power-hold.md](power-hold.md) |
| キー連動の起動 (オプション、未実装) | 4AF | - | Q6 (2N7002)、R11 / R12 (100k)。KEY_12V で直接 Q5 を ON にする | **NA8** (Key Start)。標準は B9 だけで起動するので未実装 | [power-hold.md](power-hold.md) |
| キー連動電源 KEY_12V | 4AF (メインリレー出力) | A7 (IN_VIGN) | F1 (ヒューズパッド) → KEY_12V → JP1 → IN_VIGN | F1 は **Hellen** (4AF を F1 ヒューズパッドで受ける)。JP1 は **Hellen** の IN_VIGN 選択ジャンパの名残。入力元が 4S でなく 4AF なのは **JDM** (4S に端子がない) | [jdm-pin-review.md](jdm-pin-review.md)、[power-hold.md](power-hold.md) |
| ISC バルブの 12V | 2P | - | F2 (ヒューズパッド)。KEY_12V → 2P | **Hellen** (2P を +12V_RAW に直結)、**JDM** (ISC の片側が 2P、もう片側が 2Q)、**Link** (2P = +14V) | [jdm-pin-review.md](jdm-pin-review.md) |
| OCV (VVT) の 12V | 4D | - | F3 (ヒューズパッド)。KEY_12V → 4D | **Hellen** (F6 ヒューズパッド経由で 4AF へ)、**JDM** (OCV は 4D と 4R の間)。**Link** は 4D をハイサイド駆動・4R を GND にしており方式が違うが、OCV にかかる電圧は同じ | [jdm-pin-review.md](jdm-pin-review.md) の「違いがあったもの」 |

- **IN_VIGN は必ず KEY_12V から取る**。保持される +12V_RAW から取ると、rusEFI がキー OFF を検出できず電源が切れない。
- ISC / OCV の 12V をキー連動側に置いているのは、キー OFF 後に動かす必要がなく、保持側 (ROOM ヒューズ) の電流を増やさないため。

### 出力

| 機能 | 車両ピン | uaEFI | 回路 (部品) | 根拠 | 詳細 |
|---|---|---|---|---|---|
| タコメータ | 3O | B13 (IGN5、ロジックレベル) | Q1 (ZXMS6005SG、ローサイド) + R1 (IN_VIGN へのプルアップ、値 TBD) | 方式は **ユーザー** (ローサイド駆動 + 12V プルアップ)。部品は **NA6** (IGN5 → ZXMS6005SG + プルアップ)。**Hellen** は TC4427 のプッシュプル + 直列 100Ω / 10nF で、方式が違う | [pin-assignment.md](pin-assignment.md) の「タコ出力の参考回路」 |
| MIL (チェックエンジン) | 2R | B10 (IGN6、ロジックレベル) | Q2 (ZXMS6005SG、ローサイド) | **uaEFI** (ローサイド出力を使い切ったので IGN 出力を使う。IGN 出力はランプを直接引けない)。部品は **NA6** のタコ用と同じ。2R = MIL の確認は **Link** | [pin-assignment.md](pin-assignment.md) の「配線するピン」、[jdm-pin-review.md](jdm-pin-review.md) |
| チャージ警告灯 | 3U | B12 (IGN3、ロジックレベル) | Q3 (ZXMS6005SG、ローサイド) | MIL と同じ。**Hellen** は駆動回路なし (未接続)。3U = チャージ警告灯の確認は **Link** | 同上 |
| オルタネータ発電制御 | 3M | A5 (DC1+、12V プッシュプル) | R6 (0Ω) + C1 (100nF) | **Hellen** (TC4427 の 12V プッシュプル出力に 0Ω / 100nF を通す)。A5 も 12V プッシュプルなので同じ形にした | [pin-assignment.md](pin-assignment.md) の「配線するピン」の 3M |
| コンデンサ (A/C) ファンリレー | 2C | B2 (INJ5) | JP3 (ジャンパ、実装) | **Hellen** (INJ5 をジャンパ経由で割り当て) | [pin-assignment.md](pin-assignment.md) の「配線するピン」の 2C |

### 入力

| 機能 | 車両ピン | uaEFI | 回路 (部品) | 根拠 | 詳細 |
|---|---|---|---|---|---|
| パワステ圧力スイッチ | 4C | D1 (AUX1、アナログ、500k プルダウン) | R3 (4.7k、+5VP へプルアップ) | **JDM** (スイッチが GND に落とす方式) と **uaEFI** (D1 はプルダウン入力なので、プルアップがないと読めない。0〜5V 入力なので 12V へは引かない) | [pin-assignment.md](pin-assignment.md) の「配線するピン」の 4C |
| ブレーキスイッチ | 4B | D2 (BUTTON1、10k プルダウン、12V 耐圧) | R4 (1k、+5VP へプルアップ、**未実装**) | **JDM** (ストップランプ・スイッチから 12V が入る方式)。プルアップは不要なので未実装。パッドは v2 のときの保険で残っている | [jdm-pin-review.md](jdm-pin-review.md) |
| A/C 要求 | 4F | D10 (BUTTON2、10k プルダウン) | R5 (1k、+5VP へプルアップ、**未実装**) | **JDM** の矢印の向きから、GND に落とす方式と推定 (△)。確定したら実装する | [jdm-pin-review.md](jdm-pin-review.md) の「ユーザーが埋める項目」2 |
| エアフロ (MAF) | 4X | C3 (AUX2、アナログ、500k プルダウン) | R7 (GNDA へプルダウン、値 TBD、**未実装**) | **Link** (純正 MAF を使うときは入力のプルダウンをジャンパで入れる)。値は実機で MAF の出力を見て決める (**ユーザー**) | [jdm-pin-review.md](jdm-pin-review.md) の「ユーザーが埋める項目」11 |

### コネクタ

| 機能 | uaEFI | 部品 | 根拠 | 詳細 |
|---|---|---|---|---|
| LSU 4.9 (ワイドバンド O2) | E1〜E6 | J6 (Molex Mini-Fit Jr 5569-06A2、2x3、右辺に配置) | **ユーザー** (純正 O2 は使わず LSU 4.9 を専用コネクタでつなぐ)。コネクタとピン順は uaEFI 単体版の J3 と同じ | [pin-assignment.md](pin-assignment.md) の「決定事項」、[CLAUDE.md](../CLAUDE.md) の手順 6 |
| CAN | D7 / D8 | J3 (Molex Micro-Fit 2x3、未実装) | Template のまま。**NA6** も残している。**Link** も CAN は車両コネクタでなく別コネクタで出している | [CLAUDE.md](../CLAUDE.md) の「現在の基板の状態」 |
| EGT | C10 / C20 | J4 (Molex Micro-Fit 2x1) | Template のまま。**NA6** も残している | 同上 |
| 補助の +12V / GND | A8 と同じ +12V_RAW | J5 (Molex Micro-Fit 2x2)。1 番と 4 番は未接続 | Template のまま。FLEX 端子は、D5 をニュートラル入力に使うので切り離した。+12V は保持側 (**ユーザー**) | [pin-assignment.md](pin-assignment.md) の「テンプレートから変えた箇所」 |
| プロトエリア、DC 用テストパッド、予備ジャンパ | - | G1 / G2、P3 / P4 / P8 / P30 / P32、JP15 | Template のまま。**NA6** も残している | [CLAUDE.md](../CLAUDE.md) の「現在の基板の状態」 |

## 検討して、入れなかった・外した回路

| 回路 | 以前の扱い (v2) | 外した理由 | 詳細 |
|---|---|---|---|
| メインリレー制御 (3H ↔ JP2 ↔ B9) | Hellen と同じくジャンパ経由で接続 | **JDM** に 3H の端子がない。メインリレーは IG1 で直接励磁される。**Link** でも Mazdaspeed のみ。B9 は自己電源保持に使う | [jdm-pin-review.md](jdm-pin-review.md) |
| IG 入力を 4S から取る | 4S ↔ JP1 ↔ A7 | **JDM** に 4S の端子がない。**Link** でも Mazdaspeed のみ | 同上 |
| クラッチスイッチ入力 (4I ↔ C9 + R2) | プルアップ付きで接続 | **JDM** の 4I は MT 車で GND に落ちているだけ。クラッチスイッチはニュートラルスイッチと並列に 4H | 同上 |
| CAN を 3W / 3X に出す (JP5 / JP6)、燃料残量 4AD (JP4) | 未実装のジャンパ | **JDM** に端子がない | 同上 |
| 燃料ポンプを 2M にもつなぐ | 2M に接続 | **JDM** は 2O で、2M に端子がない。**Link** は両方につないでいるが、この基板は 2O だけ (**ユーザー**) | 同上の「ユーザーが埋める項目」10 |
| 純正 O2 センサとヒータ (4W、3J) | - | LSU 4.9 を使う (**ユーザー**) | [pin-assignment.md](pin-assignment.md) の「前提」 |
| EGR (2E / 2F / 2H / 2I) | - | 不要 (**ユーザー**) | [jdm-pin-review.md](jdm-pin-review.md) |
| 診断端子 (3Q / 4E)、オルタネータ電圧 (4T) | - | **Link** でも未使用 | 同上 |

## まだ決まっていない値・実装

| 対象 | 残っていること |
|---|---|
| R1 (タコのプルアップ) | 値。メータ側にプルアップがあるかを確認する |
| R5 (A/C 要求のプルアップ) | 実装するか。4F の方式を G-2 システムの図で確認する |
| R7 (MAF のプルダウン) | 値。実機で MAF の出力を見て決める |
| 自己電源保持 | ROOM ヒューズのほかの負荷、起動順序・Burn 中の保持・待機電流の実機確認 |
| オルタネータ出力 | rusEFI で A5 をオルタネータ出力に設定できるか |
| 点火 | コイル No.1 (3I) / No.2 (3F) と気筒の対応 (rusEFI の設定) |

## 部品ごとの値と接続

部品番号順の一覧 (値、フットプリント、接続、実装するかどうか) は、[pin-assignment.md](pin-assignment.md) の「追加した部品」の表にある。
