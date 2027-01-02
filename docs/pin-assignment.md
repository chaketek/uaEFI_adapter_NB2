# NB2 車両コネクタ → uaEFI ピン割り当て表 (v2、回路図に反映済み)

> **TC4427 への変更は回路図と PCB に反映済み (2026-12-20 夜。PCB は仮置き・未配線)。** 以下の旧版の表より本欄と[回路一覧](circuits.md#tc4427)を優先する。
>
> | uaEFI | 今回の接続 |
> |---|---|
> | B15 / B12 (IGN1 / 3) | 3I (1・4 番気筒) / 3F (2・3 番気筒)。2027-01-01 に変更 |
> | B14 / B11 (IGN2 / 4) | TP1 と J8 の 12 番 / TP2 と J8 の 13 番、将来の独立点火用 |
> | B13 (IGN5) | U1 A → 3M オルタ |
> | B10 (IGN6) | U1 B → 3O タコ |
> | P15 / P17 | NC。MIL (2R) とチャージ警告灯 (3U) は 2027-01-01 に外した ([理由](circuits.md#mil-とチャージ警告灯は配線しない)) |
> | A1 / A5 | NC |
>
> 手順 4 の成果物。2026-11-04 にユーザーの決定を反映 (v2)。**JDM の配線図との全ピン照合はまだ**。照合して確定したら、手順 5 (回路図の配線) の入力にする。
>
> 2026-11-05: JDM はピンアサインが USDM (Hellen) と違う可能性が高い。ユーザーが JDM の整備書からアサインを決めて渡す予定。受け取ったらこの表と突き合わせて v3 を作り、回路図と配線を直す。
>
> 2026-11-05: JDM の配線図 (BP-VE) との照合結果と v3 案は [jdm-pin-review.md](jdm-pin-review.md)。
>
> **回路ごとの設計根拠の一覧は [circuits.md](circuits.md)** (2026-12-20)。
>
> **2026-12-20: v3 を回路図と PCB に反映した**。
> - 「ネット名とネットクラス」の表 (P1 のネット、追加した部品) は v3 に更新済み。
> - それより前の節 (配線するピン、uaEFI ピンの使用状況、全ピン一覧など) は v2 (USDM / Hellen ベース) のまま残している。v3 での違いは jdm-pin-review.md の「v3 案での回路図・PCB の変更」を見ること。

## 前提

- 対象: Mazda Roadster NB2 (JDM、BP-VE、4 気筒、ウェイストスパーク、VVT 付き)。スロットルはワイヤ式。
- **O2 センサは LSU 4.9 (ワイドバンド) を使う**。純正のフロント / リア O2 センサとヒータは配線しない。
- LSU 4.9 は uaEFI 内蔵のワイドバンドコントローラ (E1〜E6) に、**アダプタ基板に追加する専用コネクタ**でつなぐ。
- クランク角センサ・カム角センサはどちらも Hall。
- 各スイッチ (ニュートラル、クラッチなど) は GND に落とす方式。
- イモビライザはない。
- 基板は部品実装 (PCBA) なしで発注する。
- 車両コネクタは TE 8-5353015-1 (122 ピン)。ピン名 = Mazda のピン名、パッド番号 = フットプリント (P1) のパッド番号。
  - **2027-01-02 に TE 353830-5 (72 ピン、グループ 2〜4 だけ) へ変えた**。ピン名は同じで、パッド番号は 1〜72 に変わった。以下の表のパッド番号は 122 ピン版のもの ([照合](circuits.md#p1-と-j8-の照合))。

## 情報源

- Hellen NB2 rev f の回路図 (`hellen72_NB2.kicad_sch`、コネクタ P2 の各ピンのネットを追跡)
- rusEFI ファームの Hellen NB2 ピン定義 (`firmware/config/boards/hellen/hellenMiataNB2/connectors/main.yaml`)
- rusEFI ファームの uaEFI ピン定義と初期設定 (`firmware/config/boards/hellen/uaefi/connectors/*.yaml`、`board_configuration.cpp`)
- rusEFI の NB2 エンジン設定 (`firmware/config/engines/mazda/mazda_miata_vvt.cpp`: 順次噴射、ウェイストスパーク、オルタネータ制御あり、タコ 2 パルス/回転)
- uaefi-NA6-adapter の回路図 (NA6 での割り当ての実例)

## 集計

- 接続: 40 ピン
- 任意: 3 ピン
- 不要: 4 ピン
- 未使用: 75 ピン

状態の意味:
- **接続**: 配線する。
- **任意**: ジャンパパッドを用意し、初期状態は開放にする。
- **不要**: 前提により配線しない。
- **未使用**: 純正で未使用、または今回は使わないピン。

## 配線するピン (接続 / 任意)

| Mazda | パッド | 機能 | uaEFI | 接続方法 | 状態 | 備考 |
|---|---|---|---|---|---|---|
| 2A | 101 | インジェクタ #1 | B6 OUT_INJ1 | 直結 | 接続 |  |
| 2B | 58 | ラジエータファンリレー (ECF) | B8 OUT_LS_HOT2 | 直結 | 接続 | uaEFI ファームの初期値 (fanPin = B8) |
| 2C | 17 | A/C (コンデンサ) ファンリレー | B2 OUT_INJ5 | ジャンパ | 接続 | Hellen も INJ5 をジャンパ経由で割り当て |
| 2D | 102 | インジェクタ #2 | B5 OUT_INJ2 | 直結 | 接続 |  |
| 2G | 103 | インジェクタ #3 | B4 OUT_INJ3 | 直結 | 接続 |  |
| 2J | 104 | インジェクタ #4 | B3 OUT_INJ4 | 直結 | 接続 |  |
| 2K | 61 | A/C リレー | B1 OUT_INJ6 | 直結 | 接続 | NA6 は A/C リレーを INJ5 に割り当て |
| 2M | 105 | 燃料ポンプリレー | B16 OUT_LS4 | 直結 | 接続 | uaEFI ファームの初期値 (fuelPumpPin = B16) |
| 2P | 106 | IAC (+) / メインリレー +12V | 12V_MAIN ネット | 直結 | 接続 | Hellen は +12V_RAW に直結。ハーネス側でメインリレー出力につながっているかは要確認 |
| 2Q | 63 | アイドル制御バルブ IAC (−) | B18 OUT_LS2 | 直結 | 接続 | B18 は「Idle」用でフライバックダイオード付き。NA6 も Idle を B18 に割り当て |
| 2R | 21 | チェックエンジンランプ (MIL) | B10 OUT_IGN6 → ローサイドドライバ | 追加回路 | 接続 | rusEFI は MIL で OBD エラーコードを点滅表示できるので必要 (malfunction_indicator.cpp)。ランプなので NA6 のタコと同じ ZXMS6005 などのローサイドドライバで足りる |
| 3A | 107 | インジェクタ GND | A3/A4/C8 GND | 直結 | 接続 |  |
| 3B | 64 | ECU GND | A3/A4/C8 GND | 直結 | 接続 |  |
| 3C | 22 | パージソレノイド | B17 OUT_LS3 | 直結 | 接続 | ソレノイドなので、フライバックダイオード付きの B17 を使う。Hellen は INJ7 |
| 3F | 23 | イグニッションコイル #1/#4 (ウェイストスパーク) | B15 OUT_IGN1 | 直結 | 接続 | NB2 のコイルはイグナイタ内蔵 (Hellen: Smart Ignition Coil)。uaEFI の IGN 出力はロジックレベルでそのまま使える |
| 3H | 66 | メインリレー制御 | B9 OUT_LS_HOT1 | ジャンパ | 接続 | uaEFI ファームの初期値 (mainRelayPin = B9)。Hellen もジャンパ経由 |
| 3I | 24 | イグニッションコイル #2/#3 (ウェイストスパーク) | B14 OUT_IGN2 | 直結 | 接続 | 同上 |
| 3M | 110 | オルタネータ発電制御 (PWM) | A5 OUT_DC1+ (オンオフ出力) | 直結 + RC (0Ω/100nF) | 接続 | NB2 はオルタネータを ECU が制御するので必須。Hellen NB2 は TC4427 のプッシュプル出力を 12V 駆動 (bom_replace で R309 を外す) し、100Ω/10nF + 0Ω/100nF を通す。A5 も 12V プッシュプルなので同じ形になる。A1 (DC1−) は未接続にする。rusEFI でオルタネータ出力に A5 を設定できるかは要ファーム確認 |
| 3O | 26 | タコメータ出力 | B13 OUT_IGN5 → ローサイドドライバ + IG へのプルアップ | 追加回路 | 接続 | ローサイド駆動 + 12V プルアップ (プルアップ先はイグニッション 4S)。抵抗値は別途検討。参考: Hellen72 は 12V プッシュプル (TC4427) で直列 100Ω + 10nF、NA6 は ZXMS6005 + 220Ω→B5819W→750Ω のプルアップ (メインリレー 12V から、100nF と TVS 付き) |
| 3T | 27 | 車速 (VSS) | C6 IN_HALL2 | 直結 | 接続 | NA6 も HALL2 |
| 3U | 112 | チャージ警告灯 | B12 OUT_IGN3 → ローサイドドライバ | 追加回路 | 接続 | Hellen は駆動回路なし (R44 の先が未接続)。ランプなのでローサイドドライバで足りる |
| 3V | 71 | カム角センサ (Hall) | C5 IN_HALL1 | 直結 | 接続 | Hall で確定。Hellen は 4.7k で +5V にプルアップ |
| 3Y | 72 | クランク角センサ (Hall) | C7 IN_HALL3 | 直結 | 接続 | Hall で確定。uaEFI の HALL 入力は 4.7k プルアップ内蔵。NA6 も HALL3 |
| 4A | 114 | パワー GND | A3/A4/C8 GND | 直結 | 接続 |  |
| 4B | 73 | ブレーキスイッチ | D2 IN_BUTTON1 | 直結 + プルアップ抵抗用パッド | 接続 | D2 は 10k プルダウン、12V 耐圧。GND に落とす方式ならプルアップ (+5VP へ) を実装する |
| 4C | 30 | パワステ圧力スイッチ (GND に落とす方式) | D1 IN_AUX1 | 直結 + プルアップ抵抗 | 接続 | D1 は 500k プルダウンのアナログ入力 (0〜5V) なので、+5VP へのプルアップが必須 (12V へは引かない) |
| 4D | 115 | VVT OCV (+) / メインリレー +12V | 12V_MAIN ネット | ヒューズパッド経由 | 接続 | Hellen は F6 ヒューズパッド経由で 4AF へ。ハーネス側の接続は要確認 |
| 4F | 31 | A/C 要求 (A/C 圧力スイッチ) | D10 IN_BUTTON2 | 直結 + プルアップ抵抗用パッド | 接続 | D10 は uaEFI の「A/C Request」入力 (10k プルダウン)。GND に落とす方式ならプルアップを実装する。Hellen はアナログ入力 + 680k プルダウン |
| 4H | 75 | ニュートラルスイッチ (GND に落とす方式) | D5 IN_FLEX | 直結 | 接続 | D5 は 10k プルアップのデジタル入力なので、そのまま使える。J5 の FLEX 端子とは共用できない |
| 4I | 32 | クラッチスイッチ (GND に落とす方式) | C9 IN_BUTTON3 | 直結 + プルアップ抵抗 | 接続 | C9 は 10k プルダウンなので、アダプタ側で +5VP へのプルアップが必須 (値は手順 5 で決める) |
| 4L | 116 | センサ用 +5V | C1/C2/D3/D4 +5VP | 直結 | 接続 | TPS などのセンサ電源 |
| 4M | 77 | ノックセンサ | D14 IN_KNOCK_RAW | 直結 | 接続 | Hellen はジャンパ経由 |
| 4N | 34 | 吸気温センサ (IAT) | D15 IN_IAT | 直結 | 接続 | Hellen はジャンパ経由 (4R との切替あり) |
| 4O | 117 | センサ GND | C11/C12/C13 GNDA | 直結 | 接続 |  |
| 4P | 78 | 水温センサ (CLT) | D16 IN_CLT | 直結 | 接続 |  |
| 4R | 118 | VVT オイルコントロールバルブ (−) | B7 OUT_LS1 | 直結 | 接続 | B7 は「VVT1」用でフライバックダイオード付き |
| 4S | 79 | イグニッション (IG1, 走行/始動時 +12V) | A7 IN_VIGN | ジャンパ | 接続 | uaEFI の起動とメインリレー制御 (B9) の起点。Hellen は 4S / 4T をジャンパで選択 |
| 4V | 80 | スロットル開度センサ (TPS) | D13 IN_TPS1 | 直結 | 接続 |  |
| 4X | 81 | エアフロメータ (MAF) | C3 IN_AUX2 | 直結 | 接続 | Hellen rev f はパッド (P20) のみで入力に未接続。NA6 は MAF を C3 に割り当て。uaEFI 内蔵 MAP を使うスピードデンシティでも、ログ用として接続しておく |
| 4AF | 122 | メインリレー出力 +12V (ECU 電源) | A8 IN_V_MAIN | ヒューズパッド経由 | 接続 | Hellen は F1 ヒューズパッド経由で +12V_RAW へ |
| 3W | 28 | (Hellen ファーム定義では NC) Hellen では CAN H | D7 CAN+ | ジャンパ (初期は開放) | 任意 | CAN は J3 コネクタからも取り出せる |
| 3X | 113 | (Hellen ファーム定義では NC) Hellen では CAN L | D8 CAN− | ジャンパ (初期は開放) | 任意 | 同上 |
| 4AD | 83 | 燃料残量センサ | C15 IN_AUX3 | ジャンパ (初期は開放) | 任意 | Hellen はパッドのみ |

## uaEFI ピンの使用状況

| uaEFI | 機能 | 割り当て |
|---|---|---|
| A1 | OUT_DC1− | 未接続 (+ 側をオンオフ出力として使うため) |
| A2 | OUT_DC2− | 未接続 (+ 側をオンオフ出力として使うため) |
| A3 | GND | 3A (インジェクタ GND)<br>3B (ECU GND)<br>4A (パワー GND) |
| A4 | GND | 3A (インジェクタ GND)<br>3B (ECU GND)<br>4A (パワー GND) |
| A5 | OUT_DC1+ | 3M (オルタネータ発電制御 (PWM)) |
| A6 | OUT_DC2+ | **空き** |
| A7 | IN_VIGN | 4S (イグニッション (IG1, 走行/始動時 +12V)) |
| A8 | IN_V_MAIN | 4AF (メインリレー出力 +12V (ECU 電源)) |
| B1 | OUT_INJ6 | 2K (A/C リレー) |
| B2 | OUT_INJ5 | 2C (A/C (コンデンサ) ファンリレー) |
| B3 | OUT_INJ4 | 2J (インジェクタ #4) |
| B4 | OUT_INJ3 | 2G (インジェクタ #3) |
| B5 | OUT_INJ2 | 2D (インジェクタ #2) |
| B6 | OUT_INJ1 | 2A (インジェクタ #1) |
| B7 | OUT_LS1 (VVT1、フライバック付き) | 4R (VVT オイルコントロールバルブ (−)) |
| B8 | OUT_LS_HOT2 (弱 LS、ファン初期値) | 2B (ラジエータファンリレー (ECF)) |
| B9 | OUT_LS_HOT1 (弱 LS、メインリレー初期値) | 3H (メインリレー制御) |
| B10 | OUT_IGN6 | 2R (チェックエンジンランプ (MIL)) |
| B11 | OUT_IGN4 | **空き** |
| B12 | OUT_IGN3 | 3U (チャージ警告灯) |
| B13 | OUT_IGN5 | 3O (タコメータ出力) |
| B14 | OUT_IGN2 | 3I (イグニッションコイル #2/#3 (ウェイストスパーク)) |
| B15 | OUT_IGN1 | 3F (イグニッションコイル #1/#4 (ウェイストスパーク)) |
| B16 | OUT_LS4 (燃料ポンプ初期値、フライバック付き) | 2M (燃料ポンプリレー) |
| B17 | OUT_LS3 (フライバック付き) | 3C (パージソレノイド) |
| B18 | OUT_LS2 (Idle/VVT2、フライバック付き) | 2Q (アイドル制御バルブ IAC (−)) |
| C1 | +5VP | 4L (センサ用 +5V) |
| C2 | +5VP | 4L (センサ用 +5V) |
| C3 | IN_AUX2 (アナログ、500k PD) | 4X (エアフロメータ (MAF)) |
| C4 | IN_PPS2 (アナログ) | **空き** |
| C5 | IN_HALL1 (4.7k PU) | 3V (カム角センサ (Hall)) |
| C6 | IN_HALL2 (4.7k PU) | 3T (車速 (VSS)) |
| C7 | IN_HALL3 (4.7k PU) | 3Y (クランク角センサ (Hall)) |
| C8 | GND | 3A (インジェクタ GND)<br>3B (ECU GND)<br>4A (パワー GND) |
| C9 | IN_BUTTON3 (10k PD) | 4I (クラッチスイッチ (GND に落とす方式)) |
| C10 | EGT+ | J4 (EGT、テンプレートのまま) |
| C11 | GNDA | 4O (センサ GND) |
| C12 | GNDA | 4O (センサ GND) |
| C13 | GNDA | 4O (センサ GND) |
| C14 | IN_TPS2 (アナログ) | **空き** |
| C15 | IN_AUX3 (アナログ、500k PD) | 4AD (燃料残量センサ、任意) |
| C16 | VR_MAX9924+ | **空き** |
| C17 | VR_MAX9924−/HALL | **空き** |
| C18 | VR_DISCRETE+ | **空き** |
| C19 | VR_DISCRETE− | **空き** |
| C20 | EGT− | J4 (EGT、テンプレートのまま) |
| D1 | IN_AUX1 (アナログ、500k PD) | 4C (パワステ圧力スイッチ (GND に落とす方式)) |
| D2 | IN_BUTTON1 (10k PD) | 4B (ブレーキスイッチ) |
| D3 | +5VP | 4L (センサ用 +5V) |
| D4 | +5VP | 4L (センサ用 +5V) |
| D5 | IN_FLEX (10k PU) | 4H (ニュートラルスイッチ (GND に落とす方式)) |
| D6 | IN_PPS1 (アナログ) | **空き** |
| D7 | CAN+ | 3W ((Hellen ファーム定義では NC) Hellen では CAN H、任意) |
| D8 | CAN− | 3X ((Hellen ファーム定義では NC) Hellen では CAN L、任意) |
| D9 | IN_MAP (外付け MAP 用アナログ) | **空き** |
| D10 | IN_BUTTON2 (A/C 要求、10k PD) | 4F (A/C 要求 (A/C 圧力スイッチ)) |
| D11 | GNDA | GNDA (4O) |
| D12 | GNDA | GNDA (4O) |
| D13 | IN_TPS1 | 4V (スロットル開度センサ (TPS)) |
| D14 | IN_KNOCK_RAW | 4M (ノックセンサ) |
| D15 | IN_IAT | 4N (吸気温センサ (IAT)) |
| D16 | IN_CLT | 4P (水温センサ (CLT)) |
| E1 | +12V_RAW (WBO ヒータ +) | J_LSU (LSU 4.9 専用コネクタ) |
| E2 | WBO_Rtrim | J_LSU (LSU 4.9 専用コネクタ) |
| E3 | WBO_Heater (−) | J_LSU (LSU 4.9 専用コネクタ) |
| E4 | WBO_Un (Vs) | J_LSU (LSU 4.9 専用コネクタ) |
| E5 | WBO_Ip | J_LSU (LSU 4.9 専用コネクタ) |
| E6 | WBO_Vm | J_LSU (LSU 4.9 専用コネクタ) |

補足:
- J3 (CAN、DNP)、J4 (EGT)、J5 (+12V / FLEX) はテンプレートのまま残っている。
- D5 (FLEX) はニュートラルスイッチに使うので、**J5 の FLEX 端子は外す** (J5 を残すなら +12V / GND だけにする)。
- 空いている出力は IGN4 (B11、ロジックレベル) と A6 (DC2+、12V オンオフ出力)。空いている入力は C4 / C14 / D6 / D9 (アナログ) と VR 入力 4 本。

## 決定事項 (2026-11-04)

| 項目 | 決定 |
|---|---|
| LSU 4.9 | アダプタ基板に専用コネクタを追加する。uaEFI 単体版の WBO コネクタ (J3) と同じ Molex Mini-Fit Jr 5569-06A2 (2x3、4.2 mm) を使う |
| タコメータ | ローサイド駆動 + 12V プルアップ。プルアップ先はイグニッション (4S)、抵抗値は別途検討 |
| パージ (3C) / チャージ警告灯 (3U) | 必要。パージは B17、チャージ警告灯は IGN3 + ローサイドドライバ |
| MIL (2R) | rusEFI がエラーコードを点滅表示できるので必要。IGN6 + ローサイドドライバ |
| D5 (FLEX) | ニュートラル判定に使う |
| クランク / カム | どちらも Hall |
| スイッチ類 | GND に落とす方式 (ブレーキだけは 12 V が入る方式)。プルアップとプルダウンの場所をアダプタに置く ([circuits.md](circuits.md) の「スイッチ入力の極性とプルアップ」) |
| イモビライザ | なし |
| COP 用の予備 (2O / 3N) | 見送り (IGN3 をチャージ警告灯に使うため) |

## アダプタに追加する部品 (手順 5 で反映済み。Ref は「追加した部品」の表を参照)

| 部品 | 用途 | 接続 | メモ |
|---|---|---|---|
| J_LSU: Molex Mini-Fit Jr 5569-06A2 (2x3) | LSU 4.9 | M1 E1〜E6 | ピン順は uaEFI 単体版の J3 に合わせる (uaEFI の回路図で確認する)。ケースから配線を出す方法は手順 6 で検討 |
| ローサイドドライバ x3 (例: ZXMS6005SG、SOT-223、NA6 と同じ。この基板の Q2 / Q3 は、タブがドレインの ZXMS6005DGTA にした) | タコ / MIL / チャージ警告灯 | 入力 = B13 / B10 / B12 (IGN5 / IGN6 / IGN3)、出力 = 3O / 2R / 3U | 保護機能付きのローサイドスイッチ |
| タコのプルアップ抵抗 | タコ出力の 12V プルアップ | 3O ↔ IG (4S) | 値は別途検討。参考は下の「タコ出力の参考回路」 |
| プルアップ抵抗 x2〜4 (+5VP へ) | GND に落とすスイッチ入力 | C9 (クラッチ)、D1 (パワステ)、D2 (ブレーキ)、D10 (A/C) | クラッチとパワステは必須。ブレーキと A/C は方式を確認してから実装する (パッドは用意しておく) |
| 0Ω + 100nF | オルタネータ出力の RC | A5 → 3M | Hellen と同じ |
| ヒューズパッド | 4AF / 4D の 12V | Hellen の F1 / F6 に相当 | 2P / 4D の接続先が確認できてから決める |

### タコ出力の参考回路

- **Hellen72 (NB2 rev f)**: 出力モジュールの PP2。TC4427 (MOSFET ゲートドライバ) によるプッシュプル出力で、電源は 12V (bom_replace で R309 を外して VCC_PP1 = 12V)。直列 100Ω (R316) + 10nF (C302) を通して 3O に出る。プルアップ抵抗はない。
- **NA6 アダプタ**: IGN5 (B13) → ZXMS6005SG (Q1) のローサイド。プルアップはメインリレー 12V → 220Ω (R25) → [100nF (C1) と TVS PSM712 (D2) で GND へ] → B5819W (D1) → 750Ω (R1) → タコ出力。合計約 970Ω。
- 今回はプルアップ先をイグニッション (4S) にする。Hellen の直列 100Ω は駆動能力の目安、NA6 の約 970Ω はプルアップ方式での実例になる。

## 残っている確認事項

- 2P / 4D がハーネス側でどこにつながっているか (メインリレー出力の +12V か)。
- ブレーキスイッチ (4B) と A/C 要求 (4F) が GND に落とす方式か、+12V を入れる方式か。
- rusEFI でオルタネータ出力に A5 (H ブリッジ) を設定できるか。
- タコのプルアップ抵抗の値。
- JDM 配線図との全ピン照合。この表は Hellen (主に USDM 2001-2005) と rusEFI ファームの定義をもとにしている。
- グループ 1 / グループ 5 の端子が実車のハーネスにあるか。

## 「グループ」について

この表では、ピン名の先頭の数字が同じピンのまとまりを「グループ」と呼んでいる。

| グループ | ピン名 | ピン数 | シンボルのユニット | 内容 |
|---|---|---|---|---|
| 1 | 1A〜1X | 22 | P1A | rusEFI の NB2 ピン定義に記載がない。Hellen は 1A / 1D / 1G / 1J をテスト用パッドに出しているだけ |
| 2 | 2A〜2R | 17 | P1B | インジェクタ、リレー類、IAC など |
| 3 | 3A〜3Z | 24 | P1C | GND、イグニッション、各種出力、クランク / カム / 車速 |
| 4 | 4A〜4AH | 31 | P1D | 電源、センサ、スイッチ類 |
| 5 | 5A〜5AE | 28 | P1E | Hellen が独自の追加機能 (WBO、PPS、TPS2、MAP、追加の +5V / +12V / GND) に使っている |

- 車両コネクタ 8-5353015-1 は 122 ピンで、Mazda のピン名の付け方に合わせて 5 つのグループに分かれている。
- NB2 の純正配線で使われるのは、主にグループ 2〜4。
  - 旧 Hellen72 の `connector-mapping.txt` はグループ 1〜4 だけの 94 ピンで、グループ 5 を含まない。
  - そのため、純正ハーネスにグループ 5 の端子はない可能性がある (推測)。
- グループ 1 の用途は分かっていない。AT 車用 (TCM) の可能性がある (推測)。
- 実車の確認方法: ECU のカプラを外して、どの区画に配線 (端子) が入っているかを見る。JDM の配線図でピン名がグループ 1〜4 しか出てこないかを見る方法もある。

## ネット名とネットクラス (v3、2026-12-20 に回路図と PCB に反映済み)

- 回路図ではネットラベルで接続している。ネット名は KiCad 上では先頭に `/` が付く (例: `/OUT_INJ1`)。
- ネットクラスは `uaefi-adapter-NB2.kicad_pro` にネット名のパターンで割り当てている。
- 最小幅は `uaefi-adapter-NB2.kicad_dru` のルールで DRC が確認する。

| クラス | 配線幅 | 最小幅 (DRC) | クリアランス | ビア (径/穴) | ネット |
|---|---|---|---|---|---|
| POWER | 1.50 mm | 1.00 mm | 0.20 mm | 1.0 / 0.5 mm | `+12V_RAW`, `/4AF`, `/2P`, `/4D`, `/KEY_12V`, `/4AG`, `/BATT_FUSED`, `/OPT_12V`, `/CAN_12V` |
| GND | 1.50 mm | 1.00 mm | 0.20 mm | 1.0 / 0.5 mm | `GND` |
| WBO_HTR | 1.00 mm | 0.80 mm | 0.20 mm | 0.8 / 0.4 mm | `/WBO_HTR+`, `/WBO_HTR-` |
| DC_OUT | 1.00 mm | 0.80 mm | 0.20 mm | 0.8 / 0.4 mm | `/OUT_DC2+`, `/OUT_DC2-` (2026-12-21 に追加) |
| INJ | 0.60 mm | 0.50 mm | 0.20 mm | 0.8 / 0.4 mm | `/OUT_INJ1`, `/OUT_INJ2`, `/OUT_INJ3`, `/OUT_INJ4` |
| SOLENOID | 0.60 mm | 0.50 mm | 0.20 mm | 0.8 / 0.4 mm | `/OUT_IAC`, `/OUT_VVT`, `/OUT_PURGE` |
| LOAD | 0.40 mm | 0.30 mm | 0.20 mm | 0.8 / 0.4 mm | `/OUT_PUMP`, `/OUT_RAD_FAN`, `/OUT_AC_FAN`, `/OUT_AC_RELAY`, `/OUT_TACH`, `/VDRV`, `/USB_VBUS` |
| SENSOR_PWR | 0.40 mm | 0.30 mm | 0.20 mm | 0.8 / 0.4 mm | `+5VP`, `GNDA` |
| Default | 0.25 mm | 0.20 mm | 0.15 mm | 0.8 / 0.4 mm | 上記以外 (センサ、スイッチ、IGN ロジック、CAN、LSU 信号線、オルタネータ制御など) |

### 車両コネクタ P1 のネット

| Mazda | ネット | クラス |
|---|---|---|
| 2A | `/OUT_INJ1` | INJ |
| 2B | `/OUT_RAD_FAN` | LOAD |
| 2C | `/OUT_AC_FAN` | LOAD |
| 2D | `/OUT_INJ2` | INJ |
| 2G | `/OUT_INJ3` | INJ |
| 2J | `/OUT_INJ4` | INJ |
| 2K | `/OUT_AC_RELAY` | LOAD |
| 2O | `/OUT_PUMP` | LOAD |
| 2P | `/2P` | POWER |
| 2Q | `/OUT_IAC` | SOLENOID |
| 3A | `GND` | GND |
| 3B | `GND` | GND |
| 3C | `/OUT_PURGE` | SOLENOID |
| 3F | `/OUT_IGN3` | Default |
| 3I | `/OUT_IGN1` | Default |
| 3M | `/OUT_ALT` | Default |
| 3O | `/OUT_TACH` | LOAD |
| 3T | `/IN_VSS` | Default |
| 3V | `/IN_CAM` | Default |
| 3Y | `/IN_CRANK` | Default |
| 4A | `GND` | GND |
| 4B | `/IN_BRAKE` | Default |
| 4C | `/IN_PS` | Default |
| 4D | `/4D` | POWER |
| 4F | `/IN_AC_REQ` | Default |
| 4H | `/IN_NEUTRAL` | Default |
| 4L | `+5VP` | SENSOR_PWR |
| 4M | `/IN_KNOCK` | Default |
| 4N | `/IN_IAT` | Default |
| 4O | `GNDA` | SENSOR_PWR |
| 4P | `/IN_CLT` | Default |
| 4R | `/OUT_VVT` | SOLENOID |
| 4V | `/IN_TPS1` | Default |
| 4X | `/IN_MAF` | Default |
| 4AE | `/IN_MAP` | Default |
| 4AF | `/4AF` | POWER |
| 4AG | `/4AG` | POWER (自己電源保持回路の入力、2026-12-20) |

上記以外の P1 のピンには、回路図でノーコネクトフラグを付けている。

**オプションポートは J8 (TE 9-6437287-8) の 25 極** (2026-12-21 に P1 のグループ 5 へ追加し、2026-12-23 にグループ 1 へ、2027-01-02 に J8 へ移して CAN H / L を足し、並びを変えた)。端子ごとのネットは [circuits.md](circuits.md#オプションポートと-usb-c) の表にある。

### 追加した部品

手順 6 で P1 と M1 の間に配置した (位置は docs/layout-result.md)。v3 で追加した R7 と、自己電源保持回路 (リレー方式) と TC4427 まわりの部品 (あわせて 27 点) は、基板の右外側に仮置きしている。

| Ref | 部品 | 値 | フットプリント | 実装 | 接続 | 用途 |
|---|---|---|---|---|---|---|
| F1 | misc:Jumper-Pad-Pad | 10A | `hellen-one-common:PAD-1206-PAD` | 実装 | 1=`/4AF`, 2=`/KEY_12V` | メインリレー出力 (4AF、キー ON 中) → KEY_12V |
| F2 | misc:Jumper-Pad-Pad | 5A | `hellen-one-common:PAD-1206-PAD` | 実装 (v3) | 1=`/2P`, 2=`/KEY_12V` | 2P (ISC の片側) へ 12V |
| F3 | misc:Jumper-Pad-Pad | 5A | `hellen-one-common:PAD-1206-PAD` | 実装 (v3) | 1=`/4D`, 2=`/KEY_12V` | 4D (OCV の片側) へ 12V |
| R6 | Device:R | 0R | `hellen-one-common:R0805` | 実装 | 1=`/ALT_DRV`, 2=`/OUT_ALT` | Alternator control series |
| C1 | Device:C | 100nF | `hellen-one-common:C0805` | 実装 | 1=`/OUT_ALT`, 2=`GND` | Alternator control filter |
| U1 | Driver_FET:TC4427xOA | TC4427VOA | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` | 実装 | 1=`NC`, 2=`Net-(U1-IN_A)`, 3=`GND`, 4=`Net-(U1-IN_B)`, 5=`Net-(U1-OUT_B)`, 6=`/VDRV`, 7=`Net-(U1-OUT_A)`, 8=`NC` | オルタ / タコ |
| U2 | NB2:TPS7B8601QKVURQ1 | TPS7B8601QKVURQ1 | `Package_TO_SOT_SMD:TO-252-5_TabPin3` | 実装 | 1=`+12V_RAW`, 2=`+12V_RAW`, 3=`GND`, 4=`Net-(U2-FB)`, 5=`/VDRV` | VDRV 用 LDO |
| R13 | Device:R | 1k | `hellen-one-common:R0805` | 実装 | 1=`Net-(U1-IN_A)`, 2=`/OUT_IGN5` | オルタ入力 |
| R14 | Device:R | 1k | `hellen-one-common:R0805` | 実装 | 1=`Net-(U1-IN_B)`, 2=`/OUT_IGN6` | タコ入力 |
| R15 | Device:R | 10k | `hellen-one-common:R0805` | 実装 | 1=`Net-(U1-IN_A)`, 2=`GND` | オルタ入力プルダウン |
| R16 | Device:R | 10k | `hellen-one-common:R0805` | 実装 | 1=`Net-(U1-IN_B)`, 2=`GND` | タコ入力プルダウン |
| R17 | Device:R | 100R | `hellen-one-common:R0805` | 実装 | 1=`/ALT_DRV`, 2=`Net-(U1-OUT_A)` | オルタ直列 |
| R18 | Device:R | 100R | `hellen-one-common:R0805` | 実装 | 1=`/OUT_TACH`, 2=`Net-(U1-OUT_B)` | タコ直列 |
| R19 | Device:R | 174k | `hellen-one-common:R0805` | 実装 | 1=`/VDRV`, 2=`Net-(U2-FB)` | 帰還上側 0.1% |
| R20 | Device:R | 10k | `hellen-one-common:R0805` | 実装 | 1=`Net-(U2-FB)`, 2=`GND` | 帰還下側 0.1% |
| C2 | Device:C | 10nF | `hellen-one-common:C0805` | 実装 | 1=`GND`, 2=`/ALT_DRV` | オルタ出力 |
| C3 | Device:C | 10nF | `hellen-one-common:C0805` | 実装 | 1=`/OUT_TACH`, 2=`GND` | タコ出力 |
| C4 | Device:C | 10uF | `Capacitor_SMD:C_1210_3225Metric` | 実装 | 1=`/VDRV`, 2=`GND` | U1 電源 |
| C5 | Device:C | 100nF | `hellen-one-common:C0805` | 実装 | 1=`/VDRV`, 2=`GND` | U1 電源 |
| C6 | Device:C | 1uF | `Capacitor_SMD:C_1206_3216Metric` | 実装 | 1=`+12V_RAW`, 2=`GND` | U2 入力 |
| C7 | Device:C | 10uF | `Capacitor_SMD:C_1210_3225Metric` | 実装 | 1=`/VDRV`, 2=`GND` | U2 出力 |
| TP1 | misc:Pad | IGN2 | `TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm` | パッドのみ | 1=`/OUT_IGN2` | 点火 2 |
| TP2 | misc:Pad | IGN4 | `TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm` | パッドのみ | 1=`/OUT_IGN4` | 点火 4 |
| J6 | Connector_Generic:Conn_02x03_Top_Bottom | 5569-06A2 | `Connector_Molex:Molex_Mini-Fit_Jr_5569-06A2_2x03_P4.20mm_Horizontal` | 実装 | 1=`/WBO_HTR+`, 2=`/WBO_Rtrim`, 3=`/WBO_HTR-`, 4=`/WBO_Vs`, 5=`/WBO_Ip`, 6=`/WBO_Vm` | LSU 4.9 (same pinout as uaEFI J3) |
| R3 | Device:R | 4.7k | `hellen-one-common:R0805` | 実装 | 1=`+12V_RAW`, 2=`/IN_PS` | 4C パワステ圧力スイッチのプルアップ (2027-01-01 に +5VP から変更) |
| R4 | Device:R | 4.7k | `hellen-one-common:R0805` | 未実装 (DNP) | 1=`+12V_RAW`, 2=`/IN_BRAKE` | 4B ブレーキのプルアップ (スイッチが 12 V を出すので付けない) |
| R5 | Device:R | 4.7k | `hellen-one-common:R0805` | 実装 | 1=`+12V_RAW`, 2=`/IN_AC_REQ` | 4F A/C 要求のプルアップ (2027-01-01 に 1k、+5VP から変更) |
| R27 | Device:R | 4.7k | `hellen-one-common:R0805` | 未実装 (DNP) | 1=`+12V_RAW`, 2=`/IN_NEUTRAL` | 4H ニュートラル / クラッチのプルアップ (2027-01-01 に追加) |
| R28 | Device:R | 10k | `hellen-one-common:R0805` | 未実装 (DNP) | 1=`/IN_PS`, 2=`GND` | 4C プルダウン (2027-01-01 に追加) |
| R29 | Device:R | 10k | `hellen-one-common:R0805` | 未実装 (DNP) | 1=`/IN_BRAKE`, 2=`GND` | 4B プルダウン (2027-01-01 に追加) |
| R30 | Device:R | 10k | `hellen-one-common:R0805` | 未実装 (DNP) | 1=`/IN_AC_REQ`, 2=`GND` | 4F プルダウン (2027-01-01 に追加) |
| R31 | Device:R | 10k | `hellen-one-common:R0805` | 未実装 (DNP) | 1=`/IN_NEUTRAL`, 2=`GND` | 4H プルダウン (2027-01-01 に追加) |
| R32 | Device:R | 10k | `hellen-one-common:R0805` | 未実装 (DNP) | 1=`/IN_BUTTON3`, 2=`GND` | J8 の 1 番のプルダウン (2027-01-01 に追加) |
| R7 | Device:R | TBD | `hellen-one-common:R0805` | 未実装 (DNP) | 1=`/IN_MAF`, 2=`GNDA` | MAF 入力のプルダウン (v3。値は実機で MAF の出力を見て決める) |
| F4 | misc:Jumper-Pad-Pad | 3A | `hellen-one-common:PAD-1206-PAD` | 実装 | 1=`/4AG`, 2=`/BATT_FUSED` | 自己電源保持回路の入力ヒューズ (docs/power-hold.md、以下同じ) |
| D1 | Device:D_TVS | SMBJ22CA | `Diode_SMD:D_SMB` | 実装 | 1=`/BATT_FUSED`, 2=`GND` | 入力の双方向 TVS |
| K1 | Relay:Relay_SPDT | ACJ1212 | `NB2:Relay_SPDT_Panasonic_ACJ1` | 実装 | 11=`+12V_RAW`, 12=未接続, 14=`/BATT_FUSED`, A1=`/RELAY_COIL`, A2=`/PWR_CTRL` | 4AG の保持スイッチ (NO = 4AG 側、COM = +12V_RAW) |
| D2 | Device:D_Schottky | B5819W | `Diode_SMD:D_SOD-123` | 実装 | K=`/RELAY_COIL`, A=`/BATT_FUSED` | K1 のコイルの直列ダイオード (逆接でリレーが引かれないようにする) |
| D3 | Device:D_Schottky | B5819W | `Diode_SMD:D_SOD-123` | 実装 | K=`/RELAY_COIL`, A=`/PWR_CTRL` | K1 のコイルの還流ダイオード |
| D4 | Device:D_Schottky | PMEG6030ELP | `Diode_SMD:D_SOD-128` | 実装 | K=`+12V_RAW`, A=`/KEY_12V` | 4AF から A8 への合流 (2026-12-22) |
| D5 | Device:D_Schottky | B5819W | `Diode_SMD:D_SOD-123` | 実装 | K=`/2P`, A=`/OUT_IAC` | ISC のコイルの還流 (2026-12-22) |
| D6 | Device:D_Schottky | B5819W | `Diode_SMD:D_SOD-123` | 実装 | K=`/4D`, A=`/OUT_VVT` | OCV のコイルの還流 (2026-12-22) |
| R33 | Device:R | 4.7k | `hellen-one-common:R0805` | 実装 | 1=`/KEY_12V`, 2=`GND` | 保持中に KEY_12V へ出る漏れ電流を逃がす (2027-01-01) |
| R34 | Device:R | 4.7k | `hellen-one-common:R0805` | 実装 | 1=`/KEY_12V`, 2=`GND` | 保持中に KEY_12V へ出る漏れ電流を逃がす (2027-01-01) |
| F6 | misc:Jumper-Pad-Pad | 5A | `hellen-one-common:PAD-1206-PAD` | 実装 | 1=`/KEY_12V`, 2=`/WBO_HTR+` | LSU 4.9 のヒータの 12V (2026-12-22)。M1 の E1 は未接続 |
| F7 | misc:Jumper-Pad-Pad | 5A | `hellen-one-common:PAD-1206-PAD` | 実装 | 1=`/KEY_12V`, 2=`/CAN_12V` | J3 (CAN コネクタ) の 4 番の 12V (2026-12-23) |
| J7 | misc:USB_C | USB_C | `kicad6-libraries:USB_C` | 実装 | A4/A9/B4/B9=`/USB_VBUS`, A6/B6=`/USB_D+`, A7/B7=`/USB_D-`, A5=`Net-(J7-CC1)`, B5=`Net-(J7-CC2)`, A1/A12/B1/B12/S1=`GND`, A8/B8=未接続 | USB-C (2026-12-21。uaEFI の J9 と同じ部品。右辺に固定) |
| R23 | Device:R | 5.1k | `hellen-one-common:R0805` | 実装 | 1=`Net-(J7-CC1)`, 2=`GND` | USB-C の CC1 プルダウン |
| R24 | Device:R | 5.1k | `hellen-one-common:R0805` | 実装 | 1=`Net-(J7-CC2)`, 2=`GND` | USB-C の CC2 プルダウン |
| F5 | misc:Jumper-Pad-Pad | 5A | `hellen-one-common:PAD-1206-PAD` | 実装 | 1=`/KEY_12V`, 2=`/OPT_12V` | オプションポートの 12V (J8 の 25 / 26 番)。2027-01-02 に未実装から変更 |
| R25 | Device:R | 4.7k | `hellen-one-common:R0805` | 未実装 (DNP) | 1=`+12V_RAW`, 2=`/IN_BUTTON3` | J8 の 1 番のプルアップ (GND に落とすスイッチをつなぐとき。2027-01-01 に 1k、+5VP から変更) |
| R26 | Device:R | 2.7k | `hellen-one-common:R0805` | 未実装 (DNP) | 1=`+5VP`, 2=`/IN_PPS2` | J8 の 15 番のプルアップ (温度センサや GND に落とすスイッチをつなぐとき) |
| JP7 | Jumper:SolderJumper_2_Bridged | SolderJumper_2_Bridged | `Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm` | 実装 (標準で短絡、BOM 対象外) | 1=`/PWR_CTRL`, 2=`/OUT_MAIN_RELAY` | uaEFI B9 で保持。切るとキー連動だけ |

### テンプレートから変えた箇所

- M1 A1 と A5 は NC。現在の `ALT_DRV` は R17 と R6 の間。
- M1 D5 のラベル `IN_FLEX` を `IN_NEUTRAL` に変更した。J5 の FLEX 端子 (pin 1) は D5 から切り離してノーコネクトにした。
- M1 B16 のラベル `OUT_FUEL_PUMP` を `OUT_PUMP` に変更した (P1 側のラベルを短くするため)。
- M1 の空きピン (A1、A5、C16〜C19 など) にノーコネクトを付けた。A2 / A6 / C9 / C15 と J1〜J3 は、2026-12-21 にオプションポートと USB-C へつないだ。
- WBO の 6 本のラベル (`WBO_*`) にあったノーコネクトを外し、J6 につないだ。
- PCB の M1 のパッドに残っていた別設計のネット名 (`/TACHO`、`/Wastegate_Control` など) を、回路図に合わせて更新した。

## 全ピン一覧

| Mazda | パッド | 機能 | Hellen での接続先 | uaEFI | 状態 | 備考 |
|---|---|---|---|---|---|---|
| 1A | 85 | (グループ 1) Hellen では未使用 | パッドのみ | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1B | 40 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1C | 1 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1D | 86 | (グループ 1) Hellen では未使用 | パッドのみ | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1E | 41 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1F | 2 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1G | 87 | (グループ 1) Hellen では未使用 | パッドのみ | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1H | 42 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1J | 88 | (グループ 1) Hellen では未使用 | パッドのみ | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1K | 43 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1L | 3 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1M | 89 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1N | 44 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1O | 4 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1Q | 45 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1R | 5 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1S | 90 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1T | 46 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1U | 6 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1V | 91 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1W | 47 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 1X | 7 | (グループ 1) Hellen では未使用 | 未接続 | - | 未使用 | 用途は不明 (AT 車の TCM 関連の可能性あり、推測)。Hellen は 1A/1D/1G/1J をパッドに出しているだけ |
| 2A | 101 | インジェクタ #1 | /OUT_INJ1 | B6 OUT_INJ1 | 接続 |  |
| 2B | 58 | ラジエータファンリレー (ECF) | /OUT_ECF_RELAY | B8 OUT_LS_HOT2 | 接続 | uaEFI ファームの初期値 (fanPin = B8) |
| 2C | 17 | A/C (コンデンサ) ファンリレー | /OUT_INJ5 (ジャンパ/部品経由) | B2 OUT_INJ5 | 接続 | Hellen も INJ5 をジャンパ経由で割り当て |
| 2D | 102 | インジェクタ #2 | /OUT_INJ2 | B5 OUT_INJ2 | 接続 |  |
| 2E | 59 | (不明) | パッドのみ | - | 未使用 |  |
| 2F | 18 | (不明) | パッドのみ | - | 未使用 |  |
| 2G | 103 | インジェクタ #3 | /OUT_INJ3 | B4 OUT_INJ3 | 接続 |  |
| 2H | 60 | (不明) | パッドのみ | - | 未使用 |  |
| 2I | 19 | (不明) | パッドのみ | - | 未使用 |  |
| 2J | 104 | インジェクタ #4 | /OUT_INJ4 | B3 OUT_INJ4 | 接続 |  |
| 2K | 61 | A/C リレー | /OUT_AC_RELAY | B1 OUT_INJ6 | 接続 | NA6 は A/C リレーを INJ5 に割り当て |
| 2M | 105 | 燃料ポンプリレー | /OUT_PUMP_RELAY | B16 OUT_LS4 | 接続 | uaEFI ファームの初期値 (fuelPumpPin = B16) |
| 2N | 62 | VTCS 制御 | /OUT_INJ6 (ジャンパ/部品経由) | - | 未使用 | Hellen は INJ6 ジャンパ |
| 2O | 20 | (純正の用途は要確認) Hellen では IGN3 | /OUT_IGN3 | - | 未使用 | Hellen は COP 化用に IGN3 を割り当て。今回は IGN3 をチャージ警告灯のドライバに使うので見送り |
| 2P | 106 | IAC (+) / メインリレー +12V | +12V_RAW | 12V_MAIN ネット | 接続 | Hellen は +12V_RAW に直結。ハーネス側でメインリレー出力につながっているかは要確認 |
| 2Q | 63 | アイドル制御バルブ IAC (−) | /OUT_IDLE | B18 OUT_LS2 | 接続 | B18 は「Idle」用でフライバックダイオード付き。NA6 も Idle を B18 に割り当て |
| 2R | 21 | チェックエンジンランプ (MIL) | /OUT_CHECK_ENGINE | B10 OUT_IGN6 → ローサイドドライバ | 接続 | rusEFI は MIL で OBD エラーコードを点滅表示できるので必要 (malfunction_indicator.cpp)。ランプなので NA6 のタコと同じ ZXMS6005 などのローサイドドライバで足りる |
| 3A | 107 | インジェクタ GND | GND | A3/A4/C8 GND | 接続 |  |
| 3B | 64 | ECU GND | GND | A3/A4/C8 GND | 接続 |  |
| 3C | 22 | パージソレノイド | /OUT_INJ7 (ジャンパ/部品経由) | B17 OUT_LS3 | 接続 | ソレノイドなので、フライバックダイオード付きの B17 を使う。Hellen は INJ7 |
| 3D | 108 | EGR / ブースト用ソレノイド | /OUT_INJ8_BOOST (ジャンパ/部品経由) | - | 未使用 | Hellen は INJ8 ジャンパ |
| 3E | 65 | キャニスタ (CDCV) 制御 | /OUT_CANIST (ジャンパ/部品経由) | - | 未使用 | 出力が不足するため見送り。Hellen は LS 出力 |
| 3F | 23 | イグニッションコイル #1/#4 (ウェイストスパーク) | /OUT_IGN1 | B15 OUT_IGN1 | 接続 | NB2 のコイルはイグナイタ内蔵 (Hellen: Smart Ignition Coil)。uaEFI の IGN 出力はロジックレベルでそのまま使える |
| 3H | 66 | メインリレー制御 | /OUT_MAIN_RELAY (ジャンパ/部品経由) | B9 OUT_LS_HOT1 | 接続 | uaEFI ファームの初期値 (mainRelayPin = B9)。Hellen もジャンパ経由 |
| 3I | 24 | イグニッションコイル #2/#3 (ウェイストスパーク) | /OUT_IGN2 | B14 OUT_IGN2 | 接続 | 同上 |
| 3J | 109 | フロント O2 ヒータ | /OUT_O2H (ジャンパ/部品経由) | - | 不要 | LSU 4.9 を使うため配線しない |
| 3K | 67 | (Hellen ファーム定義では NC) | /IN_SENS2 | - | 未使用 |  |
| 3L | 25 | (純正の用途は要確認) Hellen では AFR 入力 / IGN7 | /IN_AFR | - | 未使用 |  |
| 3M | 110 | オルタネータ発電制御 (PWM) | /OUT_ALTERNATOR | A5 OUT_DC1+ (オンオフ出力) | 接続 | NB2 はオルタネータを ECU が制御するので必須。Hellen NB2 は TC4427 のプッシュプル出力を 12V 駆動 (bom_replace で R309 を外す) し、100Ω/10nF + 0Ω/100nF を通す。A5 も 12V プッシュプルなので同じ形になる。A1 (DC1−) は未接続にする。rusEFI でオルタネータ出力に A5 を設定できるかは要ファーム確認 |
| 3N | 68 | (純正の用途は要確認) Hellen では IGN4 | /OUT_IGN4 | - | 未使用 | 同上。IGN4 (B11) は空きとして残す |
| 3O | 26 | タコメータ出力 | /OUT_TACH | B13 OUT_IGN5 → ローサイドドライバ + IG へのプルアップ | 接続 | ローサイド駆動 + 12V プルアップ (プルアップ先はイグニッション 4S)。抵抗値は別途検討。参考: Hellen72 は 12V プッシュプル (TC4427) で直列 100Ω + 10nF、NA6 は ZXMS6005 + 220Ω→B5819W→750Ω のプルアップ (メインリレー 12V から、100nF と TVS 付き) |
| 3P | 111 | リア O2 ヒータ | /OUT_O2H2 (ジャンパ/部品経由) | - | 不要 | LSU 4.9 を使うため配線しない |
| 3Q | 69 | K-Line (診断通信) | パッドのみ | - | 未使用 |  |
| 3S | 70 | イモビライザ通信 | パッドのみ | - | 未使用 | 対象車両にイモビライザはない |
| 3T | 27 | 車速 (VSS) | /IN_VSS | C6 IN_HALL2 | 接続 | NA6 も HALL2 |
| 3U | 112 | チャージ警告灯 | /OUT_ALT_WARNING (ジャンパ/部品経由) | B12 OUT_IGN3 → ローサイドドライバ | 接続 | Hellen は駆動回路なし (R44 の先が未接続)。ランプなのでローサイドドライバで足りる |
| 3V | 71 | カム角センサ (Hall) | /IN_CAM | C5 IN_HALL1 | 接続 | Hall で確定。Hellen は 4.7k で +5V にプルアップ |
| 3W | 28 | (Hellen ファーム定義では NC) Hellen では CAN H | /CAN+ (ジャンパ/部品経由) | D7 CAN+ | 任意 | CAN は J3 コネクタからも取り出せる |
| 3X | 113 | (Hellen ファーム定義では NC) Hellen では CAN L | /CAN- (ジャンパ/部品経由) | D8 CAN− | 任意 | 同上 |
| 3Y | 72 | クランク角センサ (Hall) | /IN_CRANK | C7 IN_HALL3 | 接続 | Hall で確定。uaEFI の HALL 入力は 4.7k プルアップ内蔵。NA6 も HALL3 |
| 3Z | 29 | (純正の用途は要確認) Hellen では IGN5 / GNDA | GNDA / /OUT_IGN5 (ジャンパ/部品経由) | - | 未使用 | 外付け MAP センサ用の GND として使う案もある |
| 4A | 114 | パワー GND | GND | A3/A4/C8 GND | 接続 |  |
| 4B | 73 | ブレーキスイッチ | /IN_BRAKE | D2 IN_BUTTON1 | 接続 | D2 は 10k プルダウン、12V 耐圧。GND に落とす方式ならプルアップ (+5VP へ) を実装する |
| 4C | 30 | パワステ圧力スイッチ (GND に落とす方式) | /IN_STEERING | D1 IN_AUX1 | 接続 | D1 は 500k プルダウンのアナログ入力 (0〜5V) なので、+5VP へのプルアップが必須 (12V へは引かない) |
| 4D | 115 | VVT OCV (+) / メインリレー +12V | /4AF / /OUT_INJ8_BOOST (ジャンパ/部品経由) | 12V_MAIN ネット | 接続 | Hellen は F6 ヒューズパッド経由で 4AF へ。ハーネス側の接続は要確認 |
| 4E | 74 | 診断端子 (DTM) | パッドのみ | - | 未使用 |  |
| 4F | 31 | A/C 要求 (A/C 圧力スイッチ) | /IN_AC_PRESSURE | D10 IN_BUTTON2 | 接続 | D10 は uaEFI の「A/C Request」入力 (10k プルダウン)。GND に落とす方式ならプルアップを実装する。Hellen はアナログ入力 + 680k プルダウン |
| 4H | 75 | ニュートラルスイッチ (GND に落とす方式) | /IN_NEUTRAL | D5 IN_FLEX | 接続 | D5 は 10k プルアップのデジタル入力なので、そのまま使える。J5 の FLEX 端子とは共用できない |
| 4I | 32 | クラッチスイッチ (GND に落とす方式) | /IN_CLUTCH | C9 IN_BUTTON3 | 接続 | C9 は 10k プルダウンなので、アダプタ側で +5VP へのプルアップが必須 (値は手順 5 で決める) |
| 4J | 76 | VTCS スイッチ | /IN_VTCS | - | 未使用 | Hellen は AUX4 |
| 4K | 33 | (純正の用途は要確認) Hellen では IGN6 / +5V | /OUT_IGN6 / +5VA (ジャンパ/部品経由) | - | 未使用 | 外付け MAP センサ用の +5V として使う案もある |
| 4L | 116 | センサ用 +5V | +5VA | C1/C2/D3/D4 +5VP | 接続 | TPS などのセンサ電源 |
| 4M | 77 | ノックセンサ | /IN_KNOCK_RAW (ジャンパ/部品経由) | D14 IN_KNOCK_RAW | 接続 | Hellen はジャンパ経由 |
| 4N | 34 | 吸気温センサ (IAT) | /IN_IAT (ジャンパ/部品経由) | D15 IN_IAT | 接続 | Hellen はジャンパ経由 (4R との切替あり) |
| 4O | 117 | センサ GND | GNDA | C11/C12/C13 GNDA | 接続 |  |
| 4P | 78 | 水温センサ (CLT) | /IN_CLT | D16 IN_CLT | 接続 |  |
| 4R | 118 | VVT オイルコントロールバルブ (−) | /OUT_VVT / /IN_IAT (ジャンパ/部品経由) | B7 OUT_LS1 | 接続 | B7 は「VVT1」用でフライバックダイオード付き |
| 4S | 79 | イグニッション (IG1, 走行/始動時 +12V) | /IN_VIGN (ジャンパ/部品経由) | A7 IN_VIGN | 接続 | uaEFI の起動とメインリレー制御 (B9) の起点。Hellen は 4S / 4T をジャンパで選択 |
| 4T | 35 | オルタネータ出力電圧 | 未接続 | - | 未使用 | Hellen ではイグニッション入力の代替ジャンパ候補 (未接続) |
| 4U | 119 | (Hellen ファーム定義では NC) Hellen では MAP2 / IGN8 | /IN_MAP2 | - | 未使用 |  |
| 4V | 80 | スロットル開度センサ (TPS) | /IN_TPS | D13 IN_TPS1 | 接続 |  |
| 4W | 36 | フロント O2 センサ | /IN_AFR / /IN_O2S2 (ジャンパ/部品経由) | - | 不要 | LSU 4.9 を使うため配線しない (Hellen は O2S2 / AFR をジャンパで選択) |
| 4X | 81 | エアフロメータ (MAF) | パッドのみ | C3 IN_AUX2 | 接続 | Hellen rev f はパッド (P20) のみで入力に未接続。NA6 は MAF を C3 に割り当て。uaEFI 内蔵 MAP を使うスピードデンシティでも、ログ用として接続しておく |
| 4Z | 120 | TCM 通信 (AT 車) | パッドのみ | - | 未使用 |  |
| 4AA | 82 | リア O2 センサ | /IN_O2S3 | - | 不要 | LSU 4.9 を使うため配線しない |
| 4AB | 37 | 燃料タンク圧センサ | パッドのみ | - | 未使用 | Hellen はパッドのみ |
| 4AC | 121 | TCM 通信 (AT 車) | パッドのみ | - | 未使用 |  |
| 4AD | 83 | 燃料残量センサ | パッドのみ | C15 IN_AUX3 | 任意 | Hellen はパッドのみ |
| 4AE | 38 | EGR ブースト圧センサ | /IN_EGR_BOOST (ジャンパ/部品経由) | - | 未使用 | Hellen は AUX3 ジャンパ |
| 4AF | 122 | メインリレー出力 +12V (ECU 電源) | +12V_RAW / /5AE / +12V_ETB / Net-(P2D-4D) (ジャンパ/部品経由) | A8 IN_V_MAIN | 接続 | Hellen は F1 ヒューズパッド経由で +12V_RAW へ |
| 4AG | 84 | バッテリ常時 +12V | +12V_PERM | - | 未使用 | uaEFI に常時電源の入力ピンはない (Hellen は power12 モジュールの V12_PERM) |
| 4AH | 39 | エバポ | パッドのみ | - | 未使用 |  |
| 5A | 92 | グループ 5: in_map1 | /IN_MAP1 | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5B | 48 | グループ 5: /IN_RES3 | /IN_RES3 | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5C | 8 | グループ 5: digital | /IN_D4 | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5D | 93 | グループ 5: Optional sensor input | /IN_SENS3 | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5E | 49 | グループ 5: Output | /OUT_SOLENOID_B2 | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5F | 9 | グループ 5: /OUT_HIGH1 | /OUT_HIGH1 | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5H | 94 | グループ 5: Power/Chassis GND ground | GND | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5I | 50 | グループ 5: digital | /IN_DIGITAL | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5J | 10 | グループ 5: パッドのみ | パッドのみ | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5K | 95 | グループ 5: /OUT_INJ8_BOOST (ジャンパ/部品経由) | /OUT_INJ8_BOOST (ジャンパ/部品経由) | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5L | 51 | グループ 5: +5v | +5VA | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5M | 96 | グループ 5: PPS | /IN_PPS2 | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5N | 52 | グループ 5: TPS | /IN_TPS2 | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5O | 11 | グループ 5: TPS | /IN_TPS | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5P | 97 | グループ 5: 5P - PPS1 | /IN_PPS | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5R | 53 | グループ 5: +5V | +5VA | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5S | 12 | グループ 5: +5v | +5VA | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5T | 54 | グループ 5: Power/Chassis GND ground | GNDA | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5U | 13 | グループ 5: Power/Chassis GND ground | GNDA | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5V | 98 | グループ 5: +12V | +12V_RAW (ジャンパ/部品経由) | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5W | 55 | グループ 5: +12V | +12V_RAW (ジャンパ/部品経由) | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5X | 14 | グループ 5: Power/Chassis GND ground | GND | - | 未使用 | Hellen が独自に使っているピン。純正ハーネスにこのグループの端子があるかは要確認 |
| 5Z | 99 | グループ 5: WBO_Vs/Ip | /WBO_Vs/Ip | - | 未使用 | Hellen は LSU 用に使用。LSU 4.9 の接続方法を決めるまで保留 (未接続) |
| 5AA | 56 | グループ 5: WBO_Vs | /WBO_Vs | - | 未使用 | Hellen は LSU 用に使用。LSU 4.9 の接続方法を決めるまで保留 (未接続) |
| 5AB | 15 | グループ 5: WBO_R_TRIM | /WBO_R_Trim | - | 未使用 | Hellen は LSU 用に使用。LSU 4.9 の接続方法を決めるまで保留 (未接続) |
| 5AC | 100 | グループ 5: WBO_Ip | /WBO_Ip | - | 未使用 | Hellen は LSU 用に使用。LSU 4.9 の接続方法を決めるまで保留 (未接続) |
| 5AD | 57 | グループ 5: WBO_H- | /WBO_H- | - | 未使用 | Hellen は LSU 用に使用。LSU 4.9 の接続方法を決めるまで保留 (未接続) |
| 5AE | 16 | グループ 5: WBO_H+ | /4AF (ジャンパ/部品経由) | - | 未使用 | Hellen は LSU 用に使用。LSU 4.9 の接続方法を決めるまで保留 (未接続) |
