# 回路一覧と設計根拠

> 現行の点火・オルタ・タコ・警告灯の接続と設定条件は [TC4427](#tc4427) を参照。

> 2026-12-20 作成。アダプタ基板に載っている「直結以外の回路」を機能ごとに並べ、どの設計から持ってきたか (根拠) をまとめた索引。
> - 部品の値と接続は、同日の回路図のネットリストと照合してある。
> - 詳しい説明は既存の文書にある。この文書は入口で、各行から該当の文書へリンクしている。
> - 車両コネクタと uaEFI を 1 対 1 でつなぐだけのピン (インジェクタ、点火、センサなど) は載せていない。そちらは [jdm-pin-review.md](jdm-pin-review.md) の「端子のある PCM 端子」の表を見ること。

## 根拠にしている資料

| 略称 | 資料 | 何の根拠か |
|---|---|---|
| Hellen | rusefi/hellen-miata-NB2 rev f の回路図 (`hellen72_NB2.kicad_sch`) | NB2 用の一体型基板。車両ピンごとの回路の実例 (主に USDM) |
| NA6 | rusefi/uaefi-NA6-adapter の回路図 | uaEFI アダプタの完成例。uaEFI のどのピンで何を駆動するかの実例 |
| NA8 | `chaketek/NA8_m600_to_rusEFI` の `docs/power-switch.md` | 自己電源保持回路の最初の案 (Pch FET。リレー方式に変更した) |
| uaEFI | rusEFI ファームの uaEFI ピン定義 (`connectors/*.yaml`、`board_configuration.cpp`) | 各ピンの入出力の種類、プルアップ / プルダウン、初期割り当て |
| JDM | 整備書の配線図 B-1a〜B-1d (BP-VE) | 対象車の実際の配線。[jdm-pin-review.md](jdm-pin-review.md) |
| Link | Link G4X MX5 NB2 プラグイン ECU のマニュアル (1.9 Pinouts) | 市販のプラグイン ECU での扱い。[jdm-pin-review.md](jdm-pin-review.md) の「Link G4X MX5 NB2 との照合」 |
| ユーザー | ユーザーの決定 | 設計の前提条件。[CLAUDE.md](../CLAUDE.md) の「設計の前提条件」 |

## 回路の一覧

### 電源

| 機能 | 車両ピン | uaEFI | 回路 (部品) | 根拠 | 詳細 |
|---|---|---|---|---|---|
| 自己電源保持 (キー OFF 後も書き込みが終わるまで給電) | 4AG (常時 12V、10A ROOM)、4AF | A8 (IN_V_MAIN)、B9 (メインリレー出力) | K1 (ACJ1112、1c リレー) で `+12V_RAW` の給電元を切り替える。NC = KEY_12V (4AF)、NO = F4 (7.5A) → D1 (TVS、SMBJ22CA) の先の 4AG。コイルは D2 (B5819W、逆接止め) → K1 → JP7 → B9、D3 (B5819W) が還流 | 方式は **Hellen** / **uaEFI** (ECU がメインリレーを引いて電源を保つ)。**JDM** は車両のリレーを握れないので、基板に載せた。切り替え接点のリレーにしたのは **ユーザー** (2026-12-20 夜) | [power-hold.md](power-hold.md) |
| キー連動電源 KEY_12V | 4AF (メインリレー出力) | A7 (IN_VIGN) | F1 (ヒューズパッド) → KEY_12V → JP1 → IN_VIGN。KEY_12V は K1 の NC にもつながる | F1 は **Hellen** (4AF を F1 ヒューズパッドで受ける)。JP1 は **Hellen** の IN_VIGN 選択ジャンパの名残。入力元が 4S でなく 4AF なのは **JDM** (4S に端子がない) | [jdm-pin-review.md](jdm-pin-review.md)、[power-hold.md](power-hold.md) |
| ISC バルブの 12V | 2P | - | F2 (ヒューズパッド)。+12V_RAW → 2P (uaEFI 内の還流ダイオードの戻り先と同じレール) | **Hellen** (2P を +12V_RAW に直結)、**JDM** (ISC の片側が 2P、もう片側が 2Q)、**Link** (2P = +14V) | [jdm-pin-review.md](jdm-pin-review.md) |
| OCV (VVT) の 12V | 4D | - | F3 (ヒューズパッド)。+12V_RAW → 4D (同上) | **Hellen** (F6 ヒューズパッド経由で 4AF へ)、**JDM** (OCV は 4D と 4R の間)。**Link** は 4D をハイサイド駆動・4R を GND にしており方式が違うが、OCV にかかる電圧は同じ | [jdm-pin-review.md](jdm-pin-review.md) の「違いがあったもの」 |

- **IN_VIGN は必ず KEY_12V から取る**。保持される +12V_RAW から取ると、rusEFI がキー OFF を検出できず電源が切れない。
- ISC / OCV の 12V をキー連動側に置いているのは、キー OFF 後に動かす必要がなく、保持側 (ROOM ヒューズ) の電流を増やさないため。

### 出力

| 機能 | 車両ピン | uaEFI | 回路 (部品) | 根拠 | 詳細 |
|---|---|---|---|---|---|
| タコメータ | 3O | B10 (IGN6) | U1 B、R14 / R16、R18 100Ω、C3 10nF | Hellen PP2。Q1 とプルアップ R1 は撤去 | [変更点](#tc4427) |
| MIL (チェックエンジン) | 2R | P15 (DC1_DIR、PC8) | Q2 ZXMS6005DG (タブ = ドレイン)、R21 47kΩ プルダウン | F3 のロジック信号。DC1 無効化が前提 | [変更点](#tc4427) |
| チャージ警告灯 | 3U | P17 (DC1_PWM、PC7) | Q3 ZXMS6005DG (タブ = ドレイン)、R22 47kΩ プルダウン | 同上 | [変更点](#tc4427) |
| オルタネータ発電制御 | 3M | B13 (IGN5) | U1 A、R13 / R15、R17 100Ω、C2 10nF、R6 0Ω、C1 100nF | Hellen PP1 とフレーム側の RC | [変更点](#tc4427) |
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
| USB-C (設定・ログ用) | J1 / J2 / J3 (VBUS / USB− / USB+) | J7 (USB-C、16 ピン、右辺に配置)、R23 / R24 (CC のプルダウン 5.1k) | **uaEFI** (本体の J9 と同じシンボル・フットプリント・回路)。右辺に出すのは **ユーザー** | [オプションポートと USB-C](#オプションポートと-usb-c) |
| オプションポート (P1 のグループ 5) | B11 / B12、A2 / A6、C4 / C9 / C14 / C15、D6 | グループ 5 の 28 極のうち 18 極。F5、R25、R26 (どれも未実装) | **Hellen** (Options Port の並び)、**ユーザー** (空いている uaEFI のピンをグループ 5 に出す) | 同上 |
| CAN | D7 / D8 | J3 (Molex Micro-Fit 2x3、未実装) | Template のまま。**NA6** も残している。**Link** も CAN は車両コネクタでなく別コネクタで出している | [CLAUDE.md](../CLAUDE.md) の「現在の基板の状態」 |
| EGT | C10 / C20 | J4 (Molex Micro-Fit 2x1) | Template のまま。**NA6** も残している | 同上 |
| 補助の +12V / GND | A8 と同じ +12V_RAW | J5 (Molex Micro-Fit 2x2)。1 番と 4 番は未接続 | Template のまま。FLEX 端子は、D5 をニュートラル入力に使うので切り離した。+12V は保持側 (**ユーザー**) | [pin-assignment.md](pin-assignment.md) の「テンプレートから変えた箇所」 |
| プロトエリア、DC 用テストパッド、予備ジャンパ | - | G1 / G2、P3 / P4 / P8 / P30 / P32、JP15 | Template のまま。**NA6** も残している | [CLAUDE.md](../CLAUDE.md) の「現在の基板の状態」 |

## TC4427

**回路図と PCB に反映済み (2026-12-20 夜)。PCB は仮置き・未配線。** [Hellen NB2 rev F](https://github.com/rusefi/hellen-miata-NB2/blob/df5ec4d98d6994c9d71157fa669119bb8b1fc9a1/boards/hellen72_NB2-f/board/hellen72_NB2-f-schematic.pdf) の p.1 と p.6 を参照。A5 は NC とし、IGN5 / 6 を [U1 TC4427VOA](https://ww1.microchip.com/downloads/en/devicedoc/20001422g.pdf) に入力する。各入力に 1kΩ 直列と 10kΩ プルダウンを置く。出力は両方とも非反転。タコの旧ローサイド回路とは極性が変わる。

### 電源と部品選定

- 保持側 +12V_RAW から [U2 TPS7B8601QKVURQ1](https://www.ti.com/lit/ds/symlink/tps7b86-q1.pdf) の IN と EN へ給電する。U1 の動作上限は 18 V のため専用の LDO を追加した。KVU のタブは 3 番 GND。R19 / R20 は 0.1% とし、VDRV の公称値は 0.65 × (1 + 174k / 10k) = 11.96 V。入力が低いときは電圧も下がる。
- **U2 は残す (2026-12-21、ユーザーの決定)**。Hellen NB2 に LDO はない。Hellen は TC4427 を 12V 系から、出力モジュール 0.3 の過電圧遮断回路を通して給電する ([output-schematic.pdf](../hellen-one/modules/output/0.3/output-schematic.pdf))。
  - Hellen の経路: V12P → F300 → Q313 (PJM2319PSA) → V12PROT → R310 (0Ω) → VCC_PP1 → U302 の VDD。入力が上がりすぎると、D304 (PSM712-LF) と Q314 が Q313 を切る。
  - この基板の +12V_RAW には保護がないので、同じ役目を U2 に持たせる。Hellen と違うのは、VDRV が約 12 V で頭打ちになる点。
  - 比べた案: Hellen と同じ遮断回路 (6 点、部品は減らない)、抵抗 + ツェナー (2 点、実績なし)。
- C6 は入力用 1µF / 50V、C7 は出力用 10µF / 25V 以上を候補とする。直流バイアスと温度を含め C7 の実効容量を 2.2µF 以上確保する。C4 (10µF) と C5 (100nF) は U1 の 6 番と 3 番の直近に置く。入力過渡・逆流・短絡時の抵抗発熱は要評価。
- **Q2 / Q3 は ZXMS6005DGTA (タブ = ドレイン) を使う** (2026-12-22 に ZXMS6005SGTA から変更。LCSC C174045)。
  - フットプリント `SOT-223-3_TabPin2` は、タブを 2 番 (ドレイン = 出力の `/OUT_MIL`・`/OUT_CHARGE`) につなぐ。タブがソースの SG を載せると、出力が GND に短絡したままになる。**SG で代用しない**。
  - ピンの並び (1 = IN、2 = D、3 = S) と主な定格 (60 V、2 A、オン抵抗、入力 High 3 V 以上) は、SG と DG で同じ (データシート DS32249 と DS46242 の数値で比べた)。タブの接続先は Diodes の製品ページでも確かめた (DG は TAB = Drain)。
  - 見たデータシート DS46242 の注文型番は ZXMS6005DG-13 (13 インチリール)。ZXMS6005DGTA は同じ ZXMS6005DG の 7 インチリール品として扱っている。
  - NA6 アダプタは SG を、タブを未接続にしたフットプリント (`SOT-223`) で使っている。v2 でこの回路を足したときに、フットプリントだけ取り違えていた。
- H2 の回り込みは、保持回路をリレー方式に変えて解消した ([power-hold.md](power-hold.md))。キー OFF、片側欠電、起動・リセットを含め、電流制限付き模擬負荷で VDRV、3M、3O、2R、3U を測る。3M は停止要求と PWM 0 / 50 / 100% の電位・極性を照合する。

### uaEFI F3 とファーム設定

- 点火は IGN1 / 2 の車両配線を維持。IGN3 (B12) は TP1、IGN4 (B11) は TP2 に取り出す。いずれもロジック信号。独立点火には追加ハーネスと気筒割り当てが必要。2O は燃料ポンプのまま。
- [uaEFI の初期設定](https://github.com/rusefi/rusefi/blob/5813725a21ef9f7b27b6fb38fbbd2bf3e24a4fe3/firmware/config/boards/hellen/uaefi121/mega-uaefi.cpp) では IGN5 / 6 も点火出力。両方を点火から外し、PE2 をオルタ、PB8 をタコに割り当てる。オルタに 2×2 接点のある B13 を優先。タコ用 B10 は単極接点などでの接続が必要。
- [F3 回路図](https://github.com/rusefi/uaefi/blob/9fc98028122e8b602046d5617a0fecc4cb88122d/boards/uaefi-f3/board/uaefi-f3-schematic.pdf) の P15 / P17 は TLE9201 の DIR / PWM 入力と共用。M1 の同名パッドに接点を実装し、P4 / P30 まで導通を確認する。DC1 の ETB・ステッパ等の割り当てを解除し、DIS (PB14) を High に保持する。A1 / A5 は開放。PC8 / PC7 を MIL / チャージ警告灯の GPIO に割り当て、[ZXMS6005DG](https://www.diodes.com/datasheet/download/ZXMS6005DG-13.pdf) の入力が High 時に 3 V 以上になるか確認する。使用する FW での選択可否や起動挙動は未検証。

## オプションポートと USB-C

2026-12-21 に追加した (ユーザーの決定)。回路図と基板に反映済みで、基板は未配線 ([handover-astra-c.md](handover-astra-c.md))。

### オプションポート (P1 のグループ 5)

- JDM の車両には、グループ 1 と 5 に挿さるプラグがない。空いていた uaEFI のピンを、グループ 5 にまとめて出した。純正のプラグには手を入れずに、追加のハーネスを 1 個のプラグで足せる。
- 並びは **Hellen** に合わせた (rev f の回路図のネットリストと、ファームの `hellenMiataNB2/connectors/main.yaml`)。Hellen は追加の入出力をグループ 5 に出していて、wiki では「Options Port」と呼んでいる。
- Hellen に同じ機能がない IGN3 / IGN4 は、Hellen で割り付けのない 5J と、出力のジャンパだった 5K に置いた。
- グループ 1 は使わない (**ユーザー**)。
- 相手側のプラグは TE 353030-1 (040 III、28 極) とみている。rusEFI の wiki にある同じ系列の品番 (22 極 = 353028-1 など) と販売店の情報からの推定で、**現物での嵌合は未確認**。

| 端子 | パッド | ネット | uaEFI | Hellen での機能 | 備考 |
|---|---|---|---|---|---|
| 5P | 97 | `/IN_PPS1` | D6 | PPS1 | 汎用アナログ入力 |
| 5M | 96 | `/IN_PPS2` | C4 | PPS2 / 温度センサ | 汎用アナログ入力。R26 (2.7k、未実装) で +5VP へプルアップできる |
| 5N | 52 | `/IN_TPS2` | C14 | TPS2 | 汎用アナログ入力 |
| 5A | 92 | `/IN_AUX3` | C15 | 圧力センサ入力 | アナログ兼スイッチ入力。uaEFI 側にプルダウンがある |
| 5C | 8 | `/IN_BUTTON3` | C9 | デジタル入力 | uaEFI 側に 10k のプルダウンがある。R25 (1k、未実装) で +5VP へプルアップできる |
| 5L / 5R / 5S | 51 / 53 / 12 | `+5VP` | C1 / C2 | +5V | 追加センサの電源 |
| 5T / 5U | 54 / 13 | `GNDA` | C11〜C13 | GNDA | 追加センサの GND |
| 5H / 5X | 94 / 14 | `GND` | - | GND | |
| 5V / 5W | 98 / 55 | `/OPT_12V` | - | +12V (ヒューズ経由) | F5 (ヒューズパッド、未実装) で `+12V_RAW` から取る |
| 5E | 49 | `/OUT_DC2+` | A6 | ソレノイド出力 | H ブリッジ 2。A6 だけでも ON/OFF 出力として使える |
| 5F | 9 | `/OUT_DC2-` | A2 | ハイサイド出力 | H ブリッジ 2 の反対側 |
| 5J | 10 | `/OUT_IGN3` | B12 | 割り付けなし (パッドのみ) | 点火 3 (ロジック出力)。TP1 と並列 |
| 5K | 95 | `/OUT_IGN4` | B11 | INJ8 のジャンパ | 点火 4 (ロジック出力)。TP2 と並列 |

- 使っていない端子: 5B、5D、5I、5O、5Z、5AA、5AB、5AC、5AD、5AE。Hellen は 5Z〜5AE に LSU 4.9 を出しているが、この基板は J6 を使う。
- Hellen の IGN_3 は 2O だが、**JDM** の 2O は燃料ポンプなので使えない。
- DC1 (A1 / A5) は出していない。DC1 の制御ピン (P15 / P17) を MIL とチャージ警告灯に使っているため。
- **A2、A6、C9 は、uaEFI 側に 2×2 ヘッダの相手がない極** ([review-hellen.md](review-hellen.md) の H3)。DC2 と BUTTON3 を使うには、Mini-Fit 位置の単極接点がつながっている必要がある。
- VR 入力 (C16〜C19) と CAN は、グループ 5 に出していない。CAN は J3 にある。
- R25 の値は R4 / R5 (同じ種類の入力のプルアップ) に合わせた。R26 の 2.7k は rusEFI の温度センサ用プルアップの標準値。どちらも、つなぐ機器が決まったら見直す。

### USB-C (J7)

- uaEFI 本体の USB-C (J9) は、アダプタの下辺を向いていて、差し込み口は下辺から約 8 mm 内側にある。ケースに入れると届きにくいので、アダプタの右辺に同じ信号を出した (**ユーザー**)。
- 部品と回路は **uaEFI** と同じ。シンボル `misc:USB_C`、フットプリント `kicad6-libraries:USB_C` (XKB U262-161N-4BVC11 相当、16 ピン)、CC1 / CC2 をそれぞれ抵抗 (R23 / R24) で GND へ落とす。ESD 保護は uaEFI にもない。
- CC の抵抗は、uaEFI が 5.6 kΩ、この基板は 5.1 kΩ (USB Type-C の規格の標準値)。
- VBUS / D− / D+ は、M1 の J1 / J2 / J3 (5 ピンの位置。uaEFI では J7) につながる。**uaEFI 本体の USB-C と並列**なので、両方に同時にケーブルを挿さない。
- 位置は右辺の (272.2, 176.0)、向き 90°、固定。J3 (CAN) と右下の取付穴の間で、LSU の J6 からは約 66 mm 下。差し込み口は基板の端から 0.33 mm 内側 (uaEFI の基板での位置と同じ)。
- 16 ピン・0.5 mm ピッチなので、手はんだは細かい作業になる。
- 3D モデルは `kicad6-libraries/u262-16xn-4bvc11.stp` (サブモジュールに入っている)。3D ビューで、シェルの足がパッドに合い、差し込み口が右辺の外を向くことを確かめた (2026-12-21)。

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
| タコ | B10 の接触、3O の負荷、非反転出力の極性・パルス数を確認する |
| R5 (A/C 要求のプルアップ) | 実装するか。4F の方式を G-2 システムの図で確認する |
| R7 (MAF のプルダウン) | 値。実機で MAF の出力を見て決める |
| 自己電源保持 | ROOM ヒューズのほかの負荷、起動順序・Burn 中の保持・待機電流の実機確認 |
| オルタネータ出力 | 3M の停止電位、入力負荷、PWM 周波数・極性と VDRV の過渡応答を確認する |
| 点火 | コイル No.1 (3I) / No.2 (3F) と気筒の対応 (rusEFI の設定) |
| オプションポート | 相手側プラグ (TE 353030-1 とみている) と端子の現物確認。A2 / A6 / C9 の単極接点。F5 / R25 / R26 を実装するかは、つなぐ機器で決める |
| USB-C | フットプリントと現物の照合、ケースの開口の位置、基板間の J1〜J3 の接続 |

## 部品ごとの値と接続

部品番号順の一覧 (値、フットプリント、接続、実装するかどうか) は、[pin-assignment.md](pin-assignment.md) の「追加した部品」の表にある。
