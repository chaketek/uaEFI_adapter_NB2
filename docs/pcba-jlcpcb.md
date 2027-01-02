# JLCPCB で部品実装 (PCBA) する場合の調査

> **発注するときは [発注の手順](#発注の手順) だけ見ればよい**。PCBA で進めることは、2027-01-02 にユーザーが決めた。
>
> 2026-12-21 作成。JLCPCB に部品実装つきで発注する前提で、この基板に何が要るかを調べた。
> - 基板はコミット `ca941b5` の状態で調べた (同じ日に作業 D で配線を直している最中。部品の位置は変わらない条件)。
> - JLCPCB の条件・料金・部品の在庫は、**2026-12-21 に公開ページで確認した** (ログインなし)。どれも変わるので、発注の前に見直す。
> - 文中の「確認済み」は、出どころのページか、基板・回路図のファイルで確かめたもの。「推測」「未確認」はそのとおり書いてある。
> - 作業用の出力 (試しに出した BOM、位置ファイル、参照したほかの基板の BOM) は `build/pcba/` にある (Git の管理対象外)。
> - **2027-01-01 に MIL とチャージ警告灯の回路 (Q2、Q3、R21、R22) と、ジャンパ JP1、JP3、JP15 を外した** ([理由](circuits.md#mil-とチャージ警告灯は配線しない))。点数、種類、費用は、外したあとの値に直してある。Q2 / Q3 と JP1 / JP3 / JP15 についての記述は調査のときの記録で、今の基板には当てはまらない。

## 結論

- **できる。Economic PCBA の条件に入る** (確認済み)。4 層、1.6 mm、緑、部品はすべて表面、最小部品は 0805、最小ピッチは 0.5 mm (USB-C)。Standard PCBA にする理由は、今のところない。
- **2026-12-22 に見積もり用のファイルを作り、点数と費用を今の回路に合わせた**。作り方と発注画面の設定は [発注の手順](#発注の手順)。
- **JLCPCB に載せさせるのは SMD の 38 点 (21 種類)**。車両コネクタ P1、リレー K1、Molex のコネクタ、M1 のヘッダ類は手はんだ、という前提でそのまま成り立つ。J7 (USB-C) は、uaEFI 本体と同じ LCSC 部品 (C2927038) が Economic で載る。
- **いちばん効く条件は 3 つ**。
  1. **Extended 部品の種類数**。Economic では Extended 1 種類ごとに 3.07 ドルかかる。今の案は 11 種類で 33.77 ドル。実装の固定費 (段取り 8.18 ドル + ステンシル 1.53 ドル) より大きい。
  2. **部品の在庫**。U2 (TPS7B8601QKVURQ1) は JLCPCB の在庫が **3 個だけ**。Q2 / Q3 の ZXMS6005SGTA は **在庫 1 個で、実質なし** (2026-12-22 に、在庫のある ZXMS6005DGTA へ変更済み)。
  3. **LCSC 番号**。回路図にはほとんど入っていないので、`tools/pcba-parts.csv` に持たせた (2026-12-22)。
- **PCBA と関係なく、先に直す必要がある点が 1 つ見つかった (2026-12-22 に修正済み。部品を ZXMS6005DGTA に変えた)**。以下は見つけたときの内容。Q2 / Q3 (ZXMS6005**SG**) はタブがソースの部品だが、基板のフットプリントはタブをドレイン (`/OUT_MIL`、`/OUT_CHARGE`) につないでいる。このまま載せると、出力が GND に短絡したままになる ([4 節](#4-設計側で直す必要がありそうな点) の 1 番)。
- **費用の目安** (単価は 2026-12-22、構成は 2027-01-02): 基板 5 枚 + 実装 2 枚で約 123 ドル。5 枚とも実装して U2 だけ自分で付けると、約 119 ドル + U2 の代金。無鉛 HASL、日本への送料こみ、消費税と手はんだの部品は別 ([5 節](#5-費用の目安))。

## 発注の手順

> **カートに入れてあるもの (2027-01-02 の午前まで) は古い基板なので、そのまま払わない**。その後、車両コネクタ P1 を 72 ピン版に、拡張用の端子を J8 に変えた。ファイルは作り直してあるので、カートの注文を消して、新しい Gerber の zip、BOM、CPL で入れ直す (F5 を実装に変えたので、BOM と CPL も 1 点増えた)。

> 2026-12-22 に見積もり用として作り、2027-01-02 に発注用に直した。部品の在庫は 2027-01-02 に 21 種類とも見て、2 枚分は足りている (いちばん少ないのは U2 の 3 個、次は U1 の 374 個)。

発注に要るファイルは `build/fab/` にある (今のものは 2027-01-02、P1 と J8 を変え、F5 を実装にしたあとの基板から)。作り直すときは、KiCad で保存してから次を実行する (作業コピーに対して動くので、KiCad を開いたままでよい)。基板を直したあとの手順の全体は [after-pcb-edit](../.claude/skills/after-pcb-edit/SKILL.md) にある。

```
python tools/make_pcba.py
```

| ファイル (`build/fab/`、Git の管理対象外) | 中身 |
|---|---|
| `uaefi-adapter-NB2-a-gerber.zip` | 銅箔 4 層、レジスト、シルク、ペースト、外形、ドリル (PTH / NPTH)。13 ファイル |
| `uaefi-adapter-NB2-a-BOM.csv` | SMD 38 点、21 行 (= 21 種類) |
| `uaefi-adapter-NB2-a-CPL.csv` | 同じ 38 点の位置と向き。原点は基板の左下、mm |

- **LCSC 番号と向きの補正は [tools/pcba-parts.csv](../tools/pcba-parts.csv) に持たせた** (回路図のフィールドではない)。実装 / 手はんだ / DNP の区分もここにある。スクリプトは、DRC、ERC、基準のネットリスト、部品表と回路図の照合が全部通ったときだけファイルを作る。
- 確かめたこと: ドリルの穴数が基板と一致 (メッキ 486 = 部品穴 317 + ビア 169、メッキなし 20)、外形が 154 × 159 mm、BOM と CPL の番号が一致、向きを変えると壊れる 8 点の向き ([3.3](#33-部品の向きの補正))。

**発注画面 (https://cart.jlcpcb.com/jp/quote) の設定**。書いていない項目は初期値のまま。

| 項目 | 値 |
|---|---|
| Gerber | zip を入れる。層数 (4) と寸法 (154 × 159 mm) は自動で入る。内層の順は L2 = `In1_Cu.g1`、L3 = `In2_Cu.g2` |
| 枚数、板厚、色 | 5 枚、1.6 mm、緑。Delivery Format は Single PCB |
| 表面処理 | ENIG を勧める (無鉛 HASL でも可。差は 13.80 ドル) |
| 銅厚 | 外層 1 oz、内層 0.5 oz |
| ビア | Tented。最小穴径 0.3 mm (ランド 0.4/0.45 mm の選択肢) |
| Confirm Production file | **Yes**。製造データを見てから進める |
| Mark on PCB | Remove Mark (注文番号を印字しない) |
| Electrical Test | Flying Probe Fully Test |
| PCB Assembly | 有効にする。Economic、Top Side、**2 枚** (U2 の在庫が 3 個。初めて作る基板でもある) |
| Tooling holes | **Added by Customer** (2027-01-01 に 3 個置いた) |
| Confirm Parts Placement | Yes (0.45 ドル)。「Do not confirm automatically」も選ぶ (選ばないと 72 時間で自動承認) |
| BOM / CPL | 上の 2 つの CSV を入れる |

**支払う前に見る点**

1. 選ばれた部品が 21 種類・38 点で、U2 が不足 (Shortfall) になっていないこと。
2. 未実装の 11 点 (J3、R4、R7、R25〜R32) と、手はんだの P1、K1、J4〜J6、J8 が入っていないこと。
3. 配置プレビュー: U1 と U2 (1 番ピン)、D2〜D6 (帯の側)、J7 (差し込み口が右の外側)。JLCPCB の部品の中心は KiCad の原点と違うことがあるので、U2 と J7 は位置のずれも見る。プレビューは参考表示で、実装は下の配置図で行われる。

**注文のあと、承認する前に見る点**

1. 製造データ: 穴はメッキあり 486 個、メッキなし 20 個 (ツーリング穴 3 個を含む)。穴が増えていないこと。内層の順。中央のくり抜き。J7 の長穴 4 個。
2. 部品配置図 (Confirm Parts Placement): 上の 3 と同じ点を、もう一度見る。D2〜D6 の「−」がシルクの帯の側にあること。
3. 問い合わせが来たときの答え: J7 は基板端から約 0.3 mm 内側で設計どおり。D1 の本体は端から約 2.2 mm。

届いたあと、通電する前の確認は [review-pcba.md](review-pcba.md) の「届いたあと、通電前の確認」。

## 車両コネクタ P1 と J8 の入手性

**2027-01-02 に、P1 を 122 ピン版から 72 ピン版 (TE 353830-5) に変え、拡張用の端子は J8 (TE 9-6437287-8) に移した** (ユーザーの決定)。どちらも手はんだなので、JLCPCB の外で買う。在庫と値段は 2027-01-02 に見たもの。買う前に見直す。

| 部品 | 状態 | 在庫 |
|---|---|---|
| **P1: TE 353830-5 (72 ピン)** | [Active](https://www.te.com/en/product-353830-5.html) | **[RS 720-1257](https://jp.rs-online.com/web/p/pcb-sockets/7201257) で 1 個 2,333 円 (税抜)**。207 個の表示は 2027-01-04 の入荷予定分。Mouser に 205 個 (13.37 ドル) |
| **J8: TE 9-6437287-8 (SUPERSEAL 1.0、26 極)** | [Active](https://www.te.com/ja/product-9-6437287-8.html) | TE の直販に 216 個 (24.63 ドル)。Mouser に 228 個 (20.83 ドル) |
| J8 の相手: プラグ TE 3-1437290-7 | [Active](https://www.te.com/en/product-3-1437290-7.html) | 端子と栓も要る ([circuits.md](circuits.md#オプションポートと-usb-c)) |
| (以前の P1) TE 8-5353015-1 (122 ピン) | [Pending Obsolescence](https://www.te.com/en/product-8-5353015-1.html)。DigiKey は Obsolete | TE、RS、TTI、Sager、JLCPCB になし。独立系の販売店に在庫の表示はあるが、本物かどうかも含めて未確認 |

- 相手のプラグ (車両側のハーネス) は 353027 (17 極)、353029 (24 極)、353031 (31 極) で、122 ピン版のグループ 2 / 3 / 4 と同じ。太い端子の並びも同じ。
- 72 ピン版の穴は、以前の 122 ピン版のグループ 2〜4 とまったく同じ位置。フットプリントの照合は [circuits.md](circuits.md#p1-と-j8-の照合)。
- 353830-5 の接点は全極すずメッキ (金メッキがあるのは -4、-7 など)。
- **買う順番**: 基板を発注する前に、P1 と J8 の在庫をもう一度見る。現物が先に届けば、ケースに入れて位置と高さも確かめられる。

## 1. JLCPCB の条件にこの基板が合うか

### 1.1 基板 (PCB) の製造条件

基板の値は、基板ファイルと `uaefi-adapter-NB2.kicad_pro` から読んだ。JLCPCB の値は [PCB Capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) の表 (Drilling / Traces / Soldermask / Outline)。

| 項目 | この基板 | JLCPCB の条件 | 判定 |
|---|---|---|---|
| 層数、板厚 | 4 層、1.6 mm | 1〜32 層、0.4〜4.5 mm | 合う |
| 外形 | 154 × 159 mm (245 cm²) | 4 層は最大 663 × 593 mm | 合う。実装の「大型」追加料金 (650 cm² 超) にもかからない |
| 銅厚 | 外層 35 µm、内層 17.5 µm (仮の値) | 外層 1 oz / 2 oz、内層は標準で 0.5 oz | 合う。**仮の値が JLCPCB の標準と同じ** |
| 最小の配線幅 / 間隔 | 0.25 / 0.15 mm (ルールの下限は 0.20 / 0.15 mm) | 多層 1 oz で 0.09 / 0.09 mm | 合う |
| ビア | 1.0 / 0.5、0.8 / 0.4、0.65 / 0.3 mm (径 / 穴)。計 174 個 (2026-12-22) | 多層の最小は 0.25 / 0.15 mm。径は穴より 0.1 mm 以上大きく (0.15 mm 推奨)。穴 0.2〜0.25 mm で径 0.45 mm 未満は割増 | 合う。割増にもかからない |
| 最小穴径 0.3 mm のランド幅 | 0.175 mm (ビア) | 上と同じ (ビアは径 − 穴 ≥ 0.1 mm) | 合う |
| 部品穴のランド幅 | 最小 0.20 mm (P1 の 72 個: 穴 1.2 / パッド 1.6 mm) | 多層 1 oz は 0.20 mm 以上を推奨、下限 0.15 mm | 合う (推奨値ちょうど) |
| 長穴 (メッキ) | J7 のシェル 4 個: 0.6 × 1.7、0.6 × 1.2 mm | 多層は幅 0.35 mm 以上、長さは幅の 2 倍以上 | 合う |
| メッキなしの穴 | 最小 0.65 mm (J7 の位置決め)。ほかに 1.0 / 1.02 / 3.0 / 3.5 mm | 最小 0.50 mm | 合う |
| 銅と外形の距離 | ルールは 0.2 mm 以上 | ルータ加工で 0.2 mm 以上 | 合う (Economic の注意は [1.3](#13-フィデューシャルツーリング穴基板端の部品)) |
| ビアのテンティング | 基板の設定で両面とも「テント」。ビアごとの上書きなし | 「Tented」を選べば追加料金なし。穴埋め (Plugged) は穴 0.5 mm 以下が条件 | 合う。発注時は Via Covering = Tented |
| 内側のくり抜き | M1 の位置に、約 79.5 × 80.5 mm の範囲 (段のある形、角 R2 / R7) | メッキなしスロットは幅 1.0 mm 以上。くり抜きの大きさの制限は、調べたページにはない | 合う (PCB として)。実装での扱いは [1.3](#13-フィデューシャルツーリング穴基板端の部品) |
| レジスト、シルク | 緑、白 (基板ファイルの設定) | 全色あり | 合う。Economic は 4 層だと緑だけ |
| 表面処理 | 基板ファイルでは未指定 (`copper_finish "None"`) | HASL (有鉛 / 無鉛)、ENIG、OSP | 発注時に選ぶ ([6 節](#6-未確認のまま残ることとユーザーに決めてもらうこと)) |

- 基板ファイルの層構成 (プリプレグ 0.1 mm、コア 1.275 mm) は、JLCPCB の標準の層構成とは寸法が違う。インピーダンス指定をしていないので、発注には影響しない (推測。Economic は「標準の層構成のみ」が条件で、発注画面で標準を選べば足りる)。
- JLCPCB の表にある「内層の部品穴と銅の距離 0.3 mm」「部品穴どうしの間隔 0.45 mm」は、この基板の DRC ルール (穴と銅 0.2 mm、穴どうし 0.2 mm) より厳しい。部品穴にはランド (0.2 mm 以上) があるので、穴と他ネットの銅の距離は 0.35 mm 以上になる。穴どうしの間隔は数えていない。JLCPCB の DFM (データ確認) に任せる。

### 1.2 Economic と Standard のどちらになるか

**Economic PCBA で発注できる**。[PCBA Capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) の表と、この基板を照らした結果。

| 条件 | Economic | Standard | この基板 |
|---|---|---|---|
| 実装面 | 片面だけ (SMT / スルーホール) | 片面・両面 | **全 65 フットプリントが表面 (F.Cu)**。片面で足りる (基板ファイルで確認) |
| 層数 | 2 / 4 / 6 層 | 1〜32 層 | 4 層 |
| 板厚 | 0.8〜1.6 mm | 制限なし | 1.6 mm |
| 基板 1 枚の大きさ | 10 × 10〜470 × 500 mm | 70 × 70〜460 × 500 mm | 154 × 159 mm |
| 枚数 | 2〜50 枚 | 2〜80000 枚 | 2 枚か 5 枚 |
| 色と表面処理 | 4 層 1.6 mm は緑だけ。HASL (有鉛 / 無鉛) か ENIG。2〜50 枚 | 制限なし | 緑 |
| 層構成 | 標準だけ | 自由 | 標準でよい |
| 端面スルーホール、端面メッキ、金フィンガ | 不可 | 可 | 使っていない |
| エッジレール | 不要 | 必要 | なし |
| フィデューシャル | 不要 | 必要 | なし |
| 最小部品 | 0402 | 01005 | 0805 |
| IC の最小ピッチ | 0.4 mm | 0.35 mm | 0.5 mm (J7) |
| リフロー温度 | 255 ± 5 °C (変えられない) | 240 ± 5 °C | - |
| 検査 | AOI、目視 (SPI なし) | SPI、AOI、目視 | - |
| 実装の日数 | 1〜3 日 | 4 日以上 | - |

料金の違い ([PCB Assembly Cost](https://jlcpcb.com/help/article/pcb-assembly-price)、2026-10-22 更新)。

| 費目 | Economic | Standard |
|---|---|---|
| 段取り (Setup) | 8.18 ドル | 25.56 ドル (片面) |
| ステンシル | 1.53 ドル | 8.21 ドル (片面) |
| 部品の段取り (Feeder Loading) | Extended だけ 1 種類 3.07 ドル。Basic は無料 | Basic も Extended も 1 種類 1.53 ドル |
| SMT のはんだ付け | 1 点 0.0016 ドル | 同じ |
| 手はんだ (スルーホール) | 1 注文 3.58 ドル + 1 点 0.0164 ドル | 同じ |
| 治具 | なし | 1 個 8.21 ドル。1〜29 枚は 2 個 (16.42 ドル) |
| 梱包 | 無料 | 0.50 ドル + 面積ぶん |
| 取扱料 | なし | Economic との差が 14.93 ドル以上になるように加算 |

- この基板の 21 種類 (Basic 10 + Extended 11) だと、部品の段取りは Economic 33.77 ドル、Standard 32.13 ドルでほぼ同じ。固定費の差 (段取り + ステンシルで約 24 ドル、治具がかかれば + 16 ドル) のぶん、Standard が高い。
- **Standard にせざるをえなくなるのは次の場合**: レジストを緑以外にする、板厚を 2.0 mm にする、裏面にも部品を置く、JLCPCB の確認で「エッジレールが必要」と言われる (下の基板端の件)。
- 部品ページの「PCBA Type」は、候補にした部品すべてで「Economic and Standard」だった (ページのデータを機械的に読み取り、J7、U2、2×2 ヘッダの 3 点は画面の表示でも確かめた)。

### 1.3 フィデューシャル、ツーリング穴、基板端の部品

| 項目 | JLCPCB の要求 | 今の基板 | 足りないもの |
|---|---|---|---|
| ツーリング穴 | **Economic では必須**。直径 1.152 mm のメッキなし穴を 2〜3 個、対角の隅に、できるだけ離して。レジストの逃げ 0.148 mm。置いていなければ JLCPCB が足す ([出どころ](https://jlcpcb.com/help/article/how-to-add-tooling-holes-for-pcb-assembly-order)) | **ある** (2027-01-01 に 3 個置いた。H10〜H12) | 発注画面で「Added by Customer」を選ぶ |
| フィデューシャル | Economic は不要。Standard は必要 (銅の丸 1 mm、レジスト開口 2 mm、3〜4 個、基板端から 3.35 mm 以上)。FAQ には「JLCPCB が足す」とある ([出どころ](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order)) | ない | Economic なら不要 |
| エッジレール | Economic は不要。Standard は必要 (幅 5 mm 以上) | ない | Economic なら不要 |
| 部品と基板端の距離 | 規約: 部品の本体と基板端は **2.5 mm 以上** ([Terms 2-3](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service))。Economic の注意書き: 面付けして切り離すので、配線と部品は端から **0.3 mm より離す** ([FAQ Part 2 の 14](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2)) | J7 の差し込み口は端から 0.33 mm 内側。D1 はパッドの外端が端から約 1.1 mm、本体が約 2.2 mm。ほかの SMD は 2.5 mm 以上離れている | 下の説明 |

- **J7 (USB-C) は、規約の 2.5 mm を満たさない**。0.3 mm の条件は満たすが、余裕は 0.03 mm しかない。D1 も、本体で 0.3 mm ほど足りない。
  - USB コネクタを基板端に置く基板は多く、uaEFI 本体も同じ位置関係 (端から 0.33 mm) で作られている。そのため通る見込みは高い (推測)。JLCPCB がどう判定するかは、発注後のデータ確認まで分からない (未確認)。
  - 断られた場合の逃げ道は、Standard PCBA + エッジレール (右辺に 5 mm のレールを足し、実装後に切り離す)。
- J6 (LSU、右辺) は手はんだにする前提なので、実装の条件には関係しない。
- **M1 の位置の大きなくり抜き**について、実装での制限は、調べたページには書かれていなかった (未確認)。同じ M1 のフットプリント (同じ開口) を持つ NA6 アダプタは、JLCPCB 向けの BOM / CPL を出している。実装された実績までは確かめていない。
- Economic では、ほかの客の基板と一緒に面付けして作る。規約には「基板 5 枚・実装 2 枚で頼むと、**実装しない 3 枚にもはんだが乗ることがある**」とある ([Terms 5-7](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service))。手はんだには支障ないが、見た目は変わる。

### 1.4 最小発注数と実装する枚数

- 基板は 5 枚 (依頼の前提どおり。JLCPCB の基板の最小枚数は、今回は確かめていない)。
- 実装は 2 枚から (Economic は 2〜50 枚、確認済み)。5 枚の基板に対して、2 枚だけ実装するか、5 枚とも実装するかを選ぶ (選べる枚数の刻みは未確認)。
- **2 枚を勧める**。ただし、U2 を自分で付けるなら、5 枚でも費用はほぼ同じ ([5 節](#5-費用の目安))。
  - 固定費 (段取り、ステンシル、Extended の段取りで約 47 ドル) は枚数で変わらない。増えるのは部品代 (1 枚あたり約 12 ドル) だけ。
  - U2 の在庫が 3 個なので、U2 まで載せた 5 枚は今は作れない。
  - まだ一度も作っていない基板で、現物での確認 (K1、J7、uaEFI との接点) が残っている。直しが入る可能性がある。
- 使わなかった部品は送られてこない。小さい部品は最小購入数ぶんが請求される ([FAQ Part 2 の 4、15](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2))。

## 2. 部品ごとの扱い

### 2.1 分け方の案

| 扱い | 点数 | 部品 |
|---|---|---|
| JLCPCB に実装させる (SMT) | 38 点、21 種類 | C1〜C7、D1〜D6、F1〜F7、J7、R3、R5、R6、R13〜R20、R23、R24、R33、R34、U1、U2 |
| ユーザーが手はんだ | 5 点 + M1 のヘッダ類 | P1、K1、J4、J5、J6、M1 のヘッダ類 (89 点のうち使うもの) |
| 未実装 (DNP) | 11 点 | J3、R4、R7、R25〜R32 |
| 部品がない (パッドや銅箔だけ) | 9 点 | G1、G2、JP7、M1、P3、P8、P32、TP1、TP2 |

- 38 点のはんだ付けは 104 点 (J7 の 20 点を含む)。

### 2.2 部品の表

- 在庫と単価は **2026-12-21 に JLCPCB の部品ページで確認した値** (JLCPCB の倉庫の在庫。LCSC の在庫とは別)。2026-12-22 に採用した 23 種類を見直し、U2 以外は足りることを確かめた (その日の単価は `tools/pcba-parts.csv`)。単価は 1 個のときのドル。
- 「区分」は JLCPCB の Basic / Extended。調べた部品に「Preferred Extended」(段取り料が無料になる区分) はなかった。
- 「出どころ」は、rusEFI のほかの基板が同じ番号を使っているかどうか。uaEFI = [rusefi/uaefi](https://github.com/rusefi/uaefi) の `uaefi-f3-BOM-JLC.csv`、NA6 = [rusefi/uaefi-NA6-adapter](https://github.com/rusefi/uaefi-NA6-adapter) の rev b の BOM、Hellen = [rusefi/hellen-miata-NB2](https://github.com/rusefi/hellen-miata-NB2) の rev f の BOM と `bom_replace_hellen72_NB2-f.csv`、output = `hellen-one/modules/output/0.3` の BOM。

#### JLCPCB に実装させる部品

| 番号 | 値 | フットプリント | 扱い | LCSC 候補 | 区分 | 備考 (在庫、単価、出どころ) |
|---|---|---|---|---|---|---|
| C1、C5 | 100nF | `hellen-one-common:C0805` | 実装 | C49678 (YAGEO、50V X7R) | Basic | 在庫 1347 万、0.017。Hellen 系は 0603 を使うので、同じ番号の実例はない |
| C2、C3 | 10nF | `hellen-one-common:C0805` | 実装 | C1710 (Samsung、50V X7R) | Basic | 在庫 223 万、0.007 |
| C4、C7 | 10uF | `Capacitor_SMD:C_1210_3225Metric` | 実装 | C596319 (YAGEO、50V X7R) | Extended | 在庫 4.5 万、0.49。別候補: C432929 (TDK、50V、在庫 1.6 万、0.30)、C2918497 (Samwha、25V、在庫 4.6 万、0.21)。C7 は「25V 以上、実効 2.2µF 以上」([circuits.md](circuits.md#tc4427)) なので、50V 品が余裕がある |
| C6 | 1uF | `Capacitor_SMD:C_1206_3216Metric` | 実装 | C1848 (Samsung、50V X7R) | Basic | 在庫 93 万、0.041 |
| D1 | SMBJ22CA | `Diode_SMD:D_SMB` | 実装 | C224016 (Littelfuse) | Extended | 在庫 3348、0.30。別候補: C113994 (MDD、在庫 8019、0.057)。双方向なので向きは問わない |
| D2、D3、D5、D6 | B5819W | `Diode_SMD:D_SOD-123` | 実装 | C8598 (長晶) | Basic | 在庫 148 万、0.024。**uaEFI、NA6、Hellen と同じ番号** |
| D4 | PMEG6030ELP | `Diode_SMD:D_SOD-128` | 実装 | C2908821 (Nexperia PMEG6030ELPX) | Extended | 在庫 3178 (2026-12-22)。低漏れの品種なので、一般的なショットキーで代用しない ([power-hold.md](power-hold.md)) |
| F1 | 10A (2026-12-22 に決定) | `hellen-one-common:PAD-1206-PAD` | 実装 | C207003 (Littelfuse 0501010.WR1、10A 32V、遮断 150A) | Extended | 在庫 1360、0.16 (2026-12-22)。別候補: C136354 (JDTfuse JFC1206-2100FS、10A 32V、在庫 1.5 万、0.069)、C311033 (AEM AF1206F10.0TM、在庫 3485、0.28) |
| F2、F3、F6、F7 | 5A (2026-12-22 に決定) | `hellen-one-common:PAD-1206-PAD` | 実装 | C553924 (SART S1206-F-5.0A、5A 32V) | Extended | 在庫 3942、0.059。**Hellen rev f が F1〜F6 に使っている番号**。別候補: C182446 (lanson 12H1500D、5A、在庫 3368、0.039。uaEFI、NA6 が使用)、C99541 (Littelfuse 0437005.WR、5A 35V、在庫 3235、0.13) |
| F4 | 3A (2026-12-22 に決定) | `hellen-one-common:PAD-1206-PAD` | 実装 | C99539 (Littelfuse 0437003.WR、3A 32V) | Extended | 在庫 4405 (2026-12-22)。別候補: C845163 (SART S1206-F-3.0A、在庫 9165) |
| J7 | USB_C | `kicad6-libraries:USB_C` | 実装 | C2927038 (DEALON USB-TYPE-C-018) | Extended | 在庫 14.5 万、0.063。**uaEFI の J9 と同じ番号・同じフットプリント**。別候補: C319148 (XKB U262-161N-4BVC11、在庫 2.9 万、0.41。フットプリントの説明に書かれている元の部品) |
| R3、R5、R33、R34 | 4.7k | `hellen-one-common:R0805` | 実装 | C17673 | Basic | 在庫 516 万、0.002 |
| R6 | 0R | `hellen-one-common:R0805` | 実装 | C17477 | Basic | 在庫 520 万、0.003 |
| R13、R14 | 1k | `hellen-one-common:R0805` | 実装 | C17513 | Basic | 在庫 3270 万、0.003 |
| R15、R16 | 10k | `hellen-one-common:R0805` | 実装 | C17414 | Basic | 在庫 3665 万、0.003 |
| R17、R18 | 100R | `hellen-one-common:R0805` | 実装 | C17408 | Basic | 在庫 451 万、0.003 |
| R19 | 174k (0.1%) | `hellen-one-common:R0805` | 実装 | C47115960 (RESI PTFR0805B174KP9、0.1% 25ppm) | Extended | 在庫 818、0.39。別候補: C2083549 (TE、0.1% 10ppm、在庫 26、0.76)。回路図の値は「174k」だけで、0.1% は [circuits.md](circuits.md#tc4427) にある |
| R20 | 10k (0.1%) | `hellen-one-common:R0805` | 実装 | C110775 (YAGEO RT0805BRD0710KL、0.1% 25ppm) | Extended | 在庫 49 万、0.036。R15 / R16 (1%) と値が同じなので、BOM では別の行に分ける必要がある |
| R23、R24 | 5.1k | `hellen-one-common:R0805` | 実装 | C27834 | Basic | 在庫 367 万、0.003 |
| U1 | TC4427VOA | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` | 実装 | C624947 (TC4427VOA713) | Extended | 在庫 374、1.06。値どおりの品番 (−40〜125 °C)。別候補: C624944 (TC4427**A**VOA713、在庫 6331、0.60)、C20551 (TC4427**A**EOA713、−40〜85 °C、在庫 2.9 万、0.75。**output モジュールが使っている番号**) |
| U2 | TPS7B8601QKVURQ1 | `Package_TO_SOT_SMD:TO-252-5_TabPin3` | 実装 | C5220148 | Extended | **在庫 3 個**、5.19。2 枚なら足りる。5 枚は、今は作れない |

- 0805 の抵抗とコンデンサの Basic 品は、どれも JLCPCB の定番 (UNI-ROYAL、YAGEO、Samsung)。パッケージは今のフットプリント (`R0805` / `C0805`、パッドの中心間 1.9〜2.0 mm) に合う。
- `PAD-1206-PAD` / `PAD-0805-PAD` の SMD パッドは、KiCad 標準の 1206 / 0805 とほぼ同じ寸法 (中心 ±1.45 mm / ±0.95 mm)。両端のスルーホール (穴 0.81 mm) にはペーストが乗らないので、SMT の邪魔にならない。

#### ユーザーが手はんだする部品

LCSC 番号は、部品を買うときの手がかりとして載せた。JLCPCB の部品ライブラリの部品は、基板に載せる用途でしか買えない (部品だけの発送はしない、と部品ページにある)。手はんだの部品は LCSC やほかの販売店で買う。

| 番号 | 値 | フットプリント | 扱い | LCSC 候補 | 区分 | 備考 |
|---|---|---|---|---|---|---|
| P1 | 353830-5 | `NB2:TE_353830-5` | 手はんだ | - | - | 72 ピン。RS か Mouser で買う ([入手性](#車両コネクタ-p1-と-j8-の入手性))。2027-01-02 に 8-5353015-1 (122 ピン、廃番予定) から変えた |
| J8 | 9-6437287-8 | `NB2:TE_9-6437287-8` | 手はんだ | - | - | オプションポート。26 極。Mouser などで買う (同上)。裏からタッピンねじ (3 × 8) 2 本で留める |
| K1 | ACJ1212 | `NB2:Relay_SPDT_Panasonic_ACJ1` | 手はんだ | 調べていない | - | 2027-01-02 に ACJ1112 (C1524362、JLCPCB の在庫 0) から変えた。モノタロウの注文コード 40818305 (当日出荷、税込 571 円)。フットプリントは現物で未確認なので、どのみち自分で合わせる |
| J4 | 43045-0212 | `Connector_Molex:Molex_Micro-Fit_3.0_43045-0212_2x01_P3.00mm_Vertical` | 手はんだ | C293362 (Molex) | Extended | 在庫 3433、0.39。回路図に番号あり (Template 由来)。NA6 は JLCPCB に載せさせている |
| J5 | 43045-0412 | `Connector_Molex:Molex_Micro-Fit_3.0_43045-0412_2x02_P3.00mm_Vertical` | 手はんだ | C277721 (Molex) | Extended | 在庫 3.2 万、0.37 |
| J6 | 5569-06A2 | `Connector_Molex:Molex_Mini-Fit_Jr_5569-06A2_2x03_P4.20mm_Horizontal` | 手はんだ | C19188572 (HanElectricity 9357WR-2X3P) | Extended | 在庫 1576、0.12。**uaEFI の J3 と同じ番号**。純正品は C114098 (Molex 39-30-1060、在庫 4676、0.52) |
| M1 | Module:uaefi/0.2 | `hellen-one-uaefi-0.2:uaefi` | 手はんだ (ヘッダ類) | [2.3](#23-m1-のヘッダ類) | - | モジュールの行そのものは部品ではない |

- J4〜J6 は、JLCPCB に載せさせることもできる。部品ページの表示は「Wave Soldering」「Economic and Standard」で、FAQ によると実際は手作業で付ける。追加の費用は、手はんだの基本料 3.58 ドル + Extended 1 種類 3.07 ドル + 1 点 0.0164 ドル ([5 節](#5-費用の目安))。

#### 未実装 (DNP) と、部品がないもの

| 番号 | 値 | フットプリント | 扱い | LCSC 候補 | 区分 | 備考 |
|---|---|---|---|---|---|---|
| J3 | 43045-0612 | `Connector_Molex:Molex_Micro-Fit_3.0_43045-0612_2x03_P3.00mm_Vertical` | DNP | C234188 (Molex、在庫 1.5 万、0.62) | Extended | DNP の印が旧式のフィールド (`MyComment` = `DNP`) で、KiCad の DNP 属性ではない ([4 節](#4-設計側で直す必要がありそうな点) の 8 番) |
| R4、R25、R27 | 4.7k | `hellen-one-common:R0805` | DNP | (載せるなら C17673) | Basic | スイッチ入力 (4B、J8 の 1 番、4H) のプルアップ |
| R28〜R32 | 10k | `hellen-one-common:R0805` | DNP | (載せるなら C17414) | Basic | スイッチ入力 (4C、4B、4F、4H、J8 の 1 番) のプルダウン |
| R7 | TBD | `hellen-one-common:R0805` | DNP | - | - | MAF のプルダウン。値が未定 |
| R26 | 2.7k | `hellen-one-common:R0805` | DNP | (C17530、在庫 145 万) | Basic | J8 の 15 番のプルアップ |
| G1、G2 | PROTO_AREA | `kicad6-libraries:PROTO_AREA` | 部品なし | - | - | プロトエリア |
| JP7 | SolderJumper_2_Bridged | `Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm` | 部品なし | - | - | 銅箔で短絡ずみ。BOM と位置ファイルの対象外 |
| P3、P8、P32 | Pad | `kicad6-libraries:PAD-TH` | 部品なし | - | - | テストパッド |
| TP1、TP2 | IGN2、IGN4 | `TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm` | 部品なし | - | - | BOM と位置ファイルの対象外 |

### 2.3 M1 のヘッダ類

`hellen-one/modules/uaefi/0.2/uaefi-BOM.csv` と `uaefi-CPL.csv` を、基板の M1 のパッドと位置で突き合わせた (全 89 点が、対応するパッドに 0.2 mm 以内で重なった)。「90 点」と呼んできたのは、モジュール自身の行 (M801) を含む数。

| モジュール内の番号 | 部品 | LCSC | 点数 | M1 のパッド | この基板で要るか |
|---|---|---|---|---|---|
| J801 | Molex SPOX 5 ピン | C492404 (在庫 18.8 万) | 1 | J1〜J5 (USB) | 要る (J7 の USB-C を使うため) |
| J802 | 1×3 ピンヘッダ | C49257 (在庫 30.5 万) | 1 | P15 / P16 / P17 | 要らない (P16 は DC2 のテストパッド P8 用。P15 / P17 は 2027-01-01 に未接続にした) |
| J803〜J816 | 2×2 ピンヘッダ | C492419 (在庫 8.8 万) | 14 | 56 極 (穴 1.0 mm 側) | 要る (主な接続) |
| P801〜P805 | 1×1 ピン | C81276 (在庫 2.9 万) | 5 | P7、P8、P3、P4、P18 | P18 は DC2 のテストパッド (P32) 用。P7 / P8 / P3 / P4 は、2026-12-23 に J3 から外したので不要 |
| P806〜P873 | JST RT-01T-1.0B | C265321 (在庫 43.9 万) | 68 | 68 極 (穴 1.2 mm 側) | 下の説明 |

- どの番号も、JLCPCB では手作業で付ける扱い (表示は「Wave Soldering」、Extended)。在庫はある。
- **NA6 アダプタは、J801〜J816 と P801〜P805 を JLCPCB に載せさせ、P806〜P873 (RT-01T) の 68 点は `bom_replace_*.csv` で外している**。
- **この基板は、NA6 と違って RT-01T の一部が要る**。2×2 ヘッダに相手のない極を使っているため ([review-hellen.md](review-hellen.md) の H3)。

  | 極 | ネット | モジュール内の番号 |
  |---|---|---|
  | B1 | `/OUT_AC_RELAY` | P814 |
  | B10 | `/OUT_IGN6` (タコ) | P823 |
  | C10、C20 | `/EGT+`、`/EGT-` | P841、P851 |
  | E3、E6 | `/WBO_HTR-`、`/WBO_Vm` | P870、P873 |
  | A2、A6 | `/OUT_DC2-`、`/OUT_DC2+` (オプションポート) | P807、P811 |
  | C9 | `/IN_BUTTON3` (オプションポート) | P840 |

  - 使わない極の RT-01T は 10 点 (A1、A5、C16〜C19、D3、D4、D11、D12 = P806、P810、P847〜P850、P854、P855、P862、P863)。
- **案: M1 のヘッダ類は手はんだのままにする** (ユーザーの前提どおり)。
  - uaEFI との積層は、端子の相性、支持方法、裏面の干渉が現物で未確認 (H3)。どの穴に何を付けるかは、現物を合わせてから決めるほうが安全。
  - JLCPCB に載せさせる場合の追加の費用は [5 節](#5-費用の目安)。

### 2.4 値が未定の部品と DNP の部品の扱い

- JLCPCB は、BOM にあって発注画面で選んだ部品だけを載せる ([FAQ Part 2 の 7](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2))。DNP の部品は、BOM から外す (LCSC 番号を空にする) だけでよい。
- R7 (値 `TBD`) は、値が決まるまで DNP のまま。実機で MAF の出力を見て決めるので、PCBA には入れられない。
- R4、R25〜R32 は、つなぐ機器や車両の方式が決まってから手はんだする。0805 なので、あとからでも付けられる。
- R5 (A/C 要求のプルアップ) は、実装すると決まった (2026-12-22)。2027-01-01 に 4.7k へ変え、R3 と同じ Basic 品 (C17673) になったので追加の費用はほぼない。
- 逆に、JLCPCB に載せさせたあとで外す可能性があるのは R6 (0Ω)。0805 で、手で外せる。

### 2.5 Fuse-Pad と Jumper に載せるもの

`misc:Jumper-Pad-Pad` は、SMD のパッド 1 組の両外側にスルーホールを 1 個ずつ持つフットプリントにつながっている。**SMD の部品を載せても、スルーホールに線材やリード部品を通してもよい**作り。

| 種類 | フットプリント | Hellen 系で載せているもの | 出どころ |
|---|---|---|---|
| Jumper (JP1、JP3、JP15) | `PAD-0805-PAD` | **0Ω の 0805 抵抗 (C17477)**。使わないジャンパは番号を空にして未実装 | Hellen rev f の `72_NB2-BOM.csv` (R8、R9 など 21 点が C17477、R1、R5 など 7 点が空)。NA6 の BOM (29 点が C17477) |
| Fuse-Pad (F1〜F5) | `PAD-1206-PAD` | **1206 のチップヒューズ**。Hellen rev f は `bom_replace` で「Fuse-5A-1206」(C553924、5A) に差し替えている。回路図の既定値は C182446 (5A)。uaEFI と NA6 は C182446 のまま | Hellen の `bom_replace_hellen72_NB2-f.csv` の `#fuses`、NA6 の `BOM-JLC.csv` (F12、F32)、uaEFI の `BOM-JLC.csv` (F1〜F4) |

- **F1 は 10A、F2 / F3 は 5A に決まった** (2026-12-22、ユーザー)。Hellen はどれも 5A。
  - F1 は 4AF → KEY_12V。キー ON 直後 (K1 が引かれる前) は、基板全体の電流がここを通る ([power-hold.md](power-hold.md))。
  - F2 / F3 は ISC / OCV の 12V。
  - 定格は、回路図の値に書いた (BOM の Comment になる)。
- F4 は 3A に決まった (2026-12-22。7.5A から変更)。通るのは ECU 本体と K1 のコイルだけになった。
- ヒューズを 1 種類にそろえると、Extended が 1 種類減る (3.07 ドル)。

## 3. BOM と配置データ (CPL) の作り方

JLCPCB が受け取る形 ([BOM](https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly)、[CPL](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly))。

- BOM: `Comment`、`Designator`、`Footprint`、`LCSC Part #` (または `JLCPCB Part #`)。csv / xls / xlsx。
- CPL: `Designator`、`Mid X`、`Mid Y`、`Layer`、`Rotation`。単位は mm。回転は反時計回りが正。

### 3.1 2 つの方法の比較

| | hellen-one の `Create Board` を使う | KiCad から直接出して直す |
|---|---|---|
| 何が出るか | `gerber/` に KiCad の出力、`boards/uaefi-adapter-NB2-a/board/` に合成ずみの Gerber、`-BOM-JLC.csv`、`-CPL.csv`、回路図 PDF、iBOM、レンダリング画像 | `kicad-cli` の BOM と位置ファイル。列名と回転を直して JLCPCB の形にする |
| LCSC 番号 | 回路図の `LCSC` フィールド。番号が空の行は `-BOM-JLC.csv` から落ちる | 同じ (フィールド名は自由だが、`LCSC` にそろえる) |
| DNP | KiCad の DNP 属性か、`MyComment` = `DNP` で番号を空にする | `--exclude-dnp`。`MyComment` は見ない |
| 部品の差し替え | `bom_replace_uaefi-adapter-NB2-a.csv`。**このファイルがないと `process_BOM.py` が止まる** (今はない) | 回路図のフィールドを直す |
| 回転の補正 | `bin/jlc_kicad_tools/cpl_rotations_db.csv` で自動 (フットプリント名の先頭で判定) | 自分で持つ ([3.3](#33-部品の向きの補正)) |
| M1 のヘッダ類 | モジュールの BOM / CPL が自動で足される。Gerber も合成される (M1 の穴が二重になる) | 載せさせるなら、`uaefi-CPL.csv` から行を足す ([3.4](#34-m1-のヘッダ類を実装に含める場合)) |
| リポジトリへの影響 | **push のたびに動き、`gerber/` と `boards/` を `main` にコミットする**。作業中の担当者 (Astra) の push と競合しやすい | なし。出力は `build/` に置ける |
| 製造に出す Gerber | 合成ずみのもの | 手順 7 で出す予定のものと同じ |
| 手元で確かめられるか | Docker が要る。ふつうは GitHub 上で動かす | できる (試した。下) |

**この基板には「KiCad から直接出す」ほうが向く**。

- JLCPCB に載せさせるのは 21 種類・38 点だけで、M1 のヘッダ類は手はんだの前提。合成の利点 (モジュールの BOM / CPL が自動で足される) を使わない。
- 基板単体の発注では「KiCad から直接出した Gerber で足りる」と確認ずみ (CLAUDE.md の「ツールチェーン」)。PCBA でも、同じ Gerber に BOM と CPL を足すだけになる。
- `Create Board` は生成物をリポジトリにコミットする。ほかの担当者が同じリポジトリで作業している今は、手元で作れるほうが扱いやすい。
- 欠点は、列名と回転を直す小さなスクリプトを自分で持つこと。2026-12-22 に `tools/make_pcba.py` として作った。

M1 のヘッダ類まで JLCPCB に載せさせると決めた場合は、`Create Board` を使う意味が出てくる (NA6 と同じ流れ)。そのときに要るもの。

- `bom_replace_uaefi-adapter-NB2-a.csv` (使わない RT-01T を外す行。NA6 の同名ファイルが手本)。
- `revision.txt` に `BOARD_LAYERS=4` (NA6 にはある。なくても既定値は 4)。
- ワークフローの有効化 (`gh workflow enable "Create Board"`)。push のたびに動く点は変わらない。
- BOM の値に ASCII 以外の文字 (Ω、µ) があると止まる。今の値 (`100R`、`10uF` など) は問題ない。

JLCPCB の案内は、KiCad のプラグイン「Fabrication Toolkit」を勧めている ([出どころ](https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad))。画面から pcbnew を動かすプラグインで、この基板では試していない。使うなら、基板を保存しない設定で動くかを先に確かめる。

#### 試しに出した結果 (形式の確認だけ。最終版ではない)

作業コピー (`build/pcba/work/`) に対して、KiCad 10.0.3 の `kicad-cli` で出した。実ファイルと `.kicad_prl` には触れていない。

```
kicad-cli sch export bom --fields 'Value,Reference,Footprint,LCSC,${DNP},${QUANTITY}' \
  --labels 'Comment,Designator,Footprint,LCSC Part #,DNP,Qty' \
  --group-by 'Value,Footprint,LCSC,${DNP}' --ref-delimiter ',' --exclude-dnp \
  -o build/pcba/bom-kicad-jlc.csv uaefi-adapter-NB2.kicad_sch
kicad-cli pcb export pos --format csv --units mm --use-drill-file-origin --side front --exclude-dnp \
  -o build/pcba/pos-kicad-front.csv uaefi-adapter-NB2.kicad_pcb
```

- BOM は 31 行。列は JLCPCB の形にそのままなる。LCSC 番号が入っているのは J4、JP15、Q2 / Q3 の 3 行だけ。
- 位置ファイルは 50 行。原点は基板の左下 (`aux_axis_origin`)、Y は上向き。列名は `Ref,Val,Package,PosX,PosY,Rot,Side` で、`Designator,Mid X,Mid Y,Layer,Rotation` に直す必要がある。
- **`--smd-only` を付けると、C1 / C2 / C3 / C5 が落ちる**。`hellen-one-common:C0805` に `attr smd` がないため。付けずに出して、BOM にない行は JLCPCB に無視させる。
- J3 は KiCad の DNP 属性がないので、BOM に残る (番号が空なので実装はされない)。
- 同じ値の 10k でも、R20 (0.1%) は LCSC 番号が違えば別の行になる。

### 3.2 回路図に入れるフィールド

- **`LCSC`** (Template と hellen-one の流儀。今ある 4 点もこの名前)。2.2 の表で「実装」にした 21 種類・38 点に入れる。**見積もりは `tools/pcba-parts.csv` で足りるので、必須ではなくなった** (2026-12-22)。
- 値 (`Value`) を具体的にする: JP1 / JP3 の「Jumper」。BOM の Comment になり、JLCPCB の担当者が部品と照らす手がかりになる。R19 / R20 の「0.1%」も値か別のフィールドに書く。
- 入れ方は 2 通り。
  - KiCad の画面: 回路図エディタの「シンボルフィールドの一括編集」で `LCSC` の列を足して入力する。そのあと「回路図から PCB を更新」(F8)。
  - スクリプト: 回路図のテキストを編集し、基板のフットプリントにも同じフィールドを足す (F8 相当の項目に「フィールド」が入っているため。CLAUDE.md の「作業上の注意」)。KiCad を閉じてから行う。
- どちらの場合も、`docs/handover/netlist-baseline.txt` は変わらない見込み (比べているのは番号・値・フットプリント・フラグ)。値を書き換えた部品 (ヒューズなど) だけ、基準を更新する。

### 3.3 部品の向きの補正

JLCPCB の 0° は「テープに入っている向き」で、KiCad のフットプリントの 0° と合わない部品がある ([FAQ Part 2 の 2、3](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2))。合っていなくても、JLCPCB の担当者がシルクを見て直す、とある。確実にするには、発注画面の配置プレビューで確かめる (「Confirm Parts Placement」0.45 ドルで、製造前の確認も頼める)。

**2026-12-22 に、JLCPCB の部品ページの「PCB Footprint/Symbol」の図 (0° の向き) と、KiCad のフットプリントのパッド番号を突き合わせた**。補正は Q2 / Q3 が +180°、U1 が +270°、ほかは 0° で、`tools/pcba-parts.csv` の `Rotation` に入れてある。D2〜D6、J7、Q2、Q3、U1、U2 の 10 点で、補正後の向きがパッドと合うことを計算で確かめた。中心のずれは図からは分からないので、プレビューで見る。

| 部品 | フットプリント | hellen-one の補正表 | 注意 |
|---|---|---|---|
| Q2、Q3 | SOT-223 | +180° (`^SOT-223`) | 直接出す場合は自分で足す |
| U1 | SOIC-8 | +270° (`footprints.csv` で `SO8` に読み替えたうえで `^SO[1-9]`) | 同上。1 番ピンの丸印をプレビューで確かめる |
| U2 | TO-252-5 | **補正表にない** (`^DPAK` は TO-252-2 だけが読み替えの対象) | **補正は 0°** (部品ページの図で確認。「DPAK と同じなら +180°」という以前の推測は誤り)。プレビューで向きと中心を確かめる |
| D2、D3、D5、D6 (SOD-123)、D4 (SOD-128) | SOD-123 / SOD-128 | なし | 極性がある。シルクのカソード印とプレビューで確かめる |
| D1 | SMB | なし | 双方向なので向きは問わない |
| J7 | USB-C | なし | 差し込み口が基板の外を向くこと。uaEFI は同じフットプリントと同じ LCSC 部品を、補正なしで出している (uaEFI の CPL と JLCPCB 側の扱いの照合まではしていない) |
| 抵抗、コンデンサ、ヒューズ | 0805 / 1206 / 1210 | なし | 向きを問わない |

- KiCad の位置ファイルの座標は、フットプリントの原点。JLCPCB が想定する部品の中心とずれる部品 (U2、J7 など) は、プレビューで位置も見る。

### 3.4 M1 のヘッダ類を実装に含める場合

**含めないことを勧める** ([2.3](#23-m1-のヘッダ類))。含める場合の仕組みは次のとおり。

- **hellen-one を使う場合** (CLAUDE.md の「ツールチェーン」にある合成)。
  - 枠 (アダプタ) の BOM に `Module:uaefi/0.2` の行 (M1) があると、`process_board.py` が `modules/uaefi/0.2/` の Gerber、BOM、CPL を M1 の位置に重ねる。
  - モジュール内の番号 (J801〜、P801〜) がそのまま BOM / CPL に入る。使わないものは `bom_replace_*.csv` に番号だけの行を書いて外す。
  - Gerber も合成されるので、M1 の位置の穴は二重に入る (NA6 と同じ。実害は報告されていない)。
- **KiCad から直接出す場合**。
  - `uaefi-CPL.csv` の座標は、M1 の原点からの距離 (X は右、Y は上)。基板の座標は「M1 の位置 (149.2, 194.69) + (X, −Y)」。位置ファイルの原点 (左下) に直すと「(27.0 + X, 7.61 + Y)」。
  - この式で、89 点すべてが M1 のパッドに重なることを確かめた ([2.3](#23-m1-のヘッダ類))。BOM / CPL に足す行は、この式で機械的に作れる。
  - Gerber は KiCad のものをそのまま使う (M1 のフットプリントに、穴とパッドが全部入っている)。
- どちらの場合も、スルーホールの部品は JLCPCB では手はんだ扱いになり、費用が足される ([5 節](#5-費用の目安))。

## 4. 設計側で直す必要がありそうな点

直すこと自体は今回の範囲外。優先度は、発注までに片づける必要の強さ。

| 番号 | 優先度 | 点 | 内容 | 対応の案 |
|---|---|---|---|---|
| 1 | **高** (**修正済み**: 2026-12-22 に (a) を採用し、回路図と基板の値・LCSC 番号を ZXMS6005DGTA / C174045 にした) | Q2 / Q3 のタブがドレインにつながっている | ZXMS6005**SG** のタブはソース (データシート DS32249 の 1 ページ目のピン配置図で確認。Diodes の製品ページの表記も、SG はタブ = Source、DG はタブ = Drain)。基板のフットプリント `SOT-223-3_TabPin2` は、タブのパッドを 2 番 (ドレイン、`/OUT_MIL`・`/OUT_CHARGE`) と同じネットにしている。このまま載せると、ドレインとソース (GND) が部品の中でつながり、2R / 3U が GND に落ちたままになる (MIL とチャージ警告灯が点きっぱなし)。**PCBA に関係なく起きる**。NA6 アダプタは同じ部品に `SOT-223` (タブが独立した 4 番パッドで、未接続) を使っている | (a) 部品を ZXMS6005**DG**TA (タブがドレイン、C174045、在庫 1009) に変える。ピンの並びは SG と同じで、フットプリントはそのまま使える。(b) フットプリントを NA6 と同じ `SOT-223` に変え、タブを GND か未接続にする (配線が変わる)。(c) NCV8402ASTT1G (タブがドレイン) に変える。入力のしきい値と耐圧の確認が要る |
| 2 | **高** (**対応済み**: 2026-12-22 に `tools/pcba-parts.csv` に入れた) | LCSC 番号が入っていない | 入っているのは J4、JP15、Q2、Q3 だけ。PCBA には 21 種類ぶんが要る | [2.2](#22-部品の表) の候補を `LCSC` フィールドに入れる。基板のフットプリントにも同じフィールドを足す |
| 3 | **高** | Q2 / Q3 と U2 の在庫 | C174042 (ZXMS6005SGTA) は在庫 1 個。C5220148 (TPS7B8601QKVURQ1) は在庫 3 個 | Q2 / Q3 は 1 番の対応 (ZXMS6005DGTA、在庫 1009) で解消した。U2 は、実装を 2 枚にする、取り寄せる、手はんだにする、のどれか |
| 4 | 中 | ヒューズの値 | 2026-12-22 に解決 (F1 10A、F2 / F3 / F6 / F7 5A、F4 3A) | - |
| 5 | 中 (**対応済み**: 2027-01-01 に 3 個置いた) | ツーリング穴がない | Economic では必須。なければ JLCPCB が足すが、場所を選べない | 1.152 mm のメッキなし穴を 2〜3 個、配線のない場所に自分で置く (発注時に「Added by Customer」)。置く場所の候補は調べていない |
| 6 | 中 | J7 が基板端に近い | 規約の 2.5 mm を満たさない。Economic の 0.3 mm は満たすが、余裕は 0.03 mm | 位置はユーザーの決定で固定。JLCPCB の判定を待ち、断られたら Standard + エッジレールにする。先に問い合わせる手もある |
| 7 | 低 | `hellen-one-common:C0805` に SMD の属性がない | C1 / C2 / C3 / C5 が、位置ファイルの `--smd-only` や、SMD だけを拾う道具から落ちる | 基板上の 4 点の属性を SMD にする (サブモジュールのライブラリは変えない)。または `--smd-only` を使わない |
| 8 | 低 | J3 の DNP が旧式 | `MyComment` = `DNP` だけで、KiCad の DNP 属性がない。直接出す BOM に行が残る (番号が空なので実装はされない) | DNP 属性を付ける。`netlist-baseline.txt` のフラグが変わるので基準を更新する |
| 9 | 低 | JP15 に LCSC 番号がある | 予備のジャンパ (両側とも未接続) が実装される | 番号を消すか、DNP にする |
| 10 | 低 | R19 / R20 の 0.1% が回路図にない | 値は「174k」「10k」だけ。0.1% は文書にしかない。R20 は R15 / R16 と値が同じ | 値に「0.1%」を入れるか、LCSC 番号で区別する |
| 11 | 低 | 表面処理が未指定 | 基板ファイルは `copper_finish "None"` | 発注時に選ぶ。基板ファイルにも書いておくと、あとで迷わない |
| 12 | 低 (hellen-one を使う場合だけ) | `bom_replace_uaefi-adapter-NB2-a.csv` がない、`revision.txt` に `BOARD_LAYERS` がない | 前者がないと `process_BOM.py` が止まる | NA6 を手本に作る |

- 1 番は、回路の作りに関わる指摘なので、作業 D (配線の整理) とは別に判断が要る。(a) なら配線は変わらない。
- **CLAUDE.md の記載と違っていた点** (設計ではなく文書の話): `hellen-one` サブモジュールは `a7f849a` ではなく `5076e80` (2026-10-30) になっている (毎日の更新ワークフローが進めた)。M1 のヘッダ類は 89 点 (+ モジュール自身の行で 90 行)。

## 5. 費用の目安

**2027-01-01 に、部品構成 (SMD 37 点、21 種類) で計算し直し、2027-01-02 に F5 の分 (38 点) を足した** (単価は 2026-12-22 のまま)。実装の料金は [PCB Assembly Cost](https://jlcpcb.com/help/article/pcb-assembly-price) (2026-10-22 更新)、部品の単価は 2026-12-22 の部品ページ、基板代と送料は 2026-12-22 の見積もり画面。Gerber や BOM を入れた正式な見積もりではない。

### 合計 (ドル、基板 5 枚)

| 費目 | 2 枚に実装 | 5 枚に実装、U2 は自分で付ける | 5 枚に実装 (U2 がそろった場合) |
|---|---|---|---|
| 基板 5 枚 (無鉛 HASL) | 45.70 | 45.70 | 45.70 |
| 段取り + ステンシル | 9.71 | 9.71 | 9.71 |
| Extended の段取り (3.07 × 種類) | 33.77 (11 種類) | 30.70 (10 種類) | 33.77 (11 種類) |
| SMT のはんだ付け | 0.30 | 0.75 | 0.75 |
| 部品代 | 25.11 | 23.00 | 48.95 |
| 送料 (OCS、4〜6 営業日) | 8.66 | 8.66 | 8.66 |
| **合計** | **約 123** | **約 119 + U2 を 5 個** | **約 148** |

- **5 枚とも実装して U2 だけ自分で付けると、2 枚の場合とほとんど変わらない**。固定費が大きく、部品代の半分近くが U2 だから。U2 (5.19 ドル) は、別に買って手はんだする (TO-252。裏のタブが広いので、こてには熱量が要る)。
- 今の在庫 (3 個) では、右の列は作れない。
- ENIG にすると +13.80、DHL (1〜3 営業日) にすると +9.81、有鉛 HASL にすると −5.60。
- 入っていないもの: 輸入時の消費税、クーポンの値引き、手はんだの部品 (P1 が約 15 ドル、J8 が約 21〜25 ドル、K1、Molex、ヘッダ類)、「Confirm Parts Placement」0.45 ドル。
- 部品代は、部品ページのデータにある最小数と、実装のロスの数を足して計算した (数え方は推測)。まとめ買いの値引きは入れていない。

### 基板代と送料の内訳 (見積もり画面、4 層、154 × 159 mm、1.6 mm、緑、5 枚)

| 費目 | ドル |
|---|---|
| 技術料 | 25.00 |
| 基板 | 15.10 |
| 表面処理 | 有鉛 HASL 0、無鉛 HASL 5.60、ENIG 19.40 |
| 製造日数 | 3〜4 日は 0 (2〜3 日は +66.20) |

日本への送料 (重さ 0.55 kg の表示): OCS 8.66 (4〜6 営業日)、UPS 9.53 (3〜5 営業日)、S.F Express 16.39 (5〜9 営業日)、DHL 18.47 (1〜3 営業日)、FedEx 22.63 (2〜4 営業日)。部品を載せた重さでは変わることがある。

### 部品代の内訳 (1 枚)

U2 5.19、U1 1.06、C4 / C7 0.97、R19 0.39、D4 0.35、D1 0.30、ヒューズ 5 個 0.53、J7 0.06、残り (Basic の抵抗とコンデンサ、D2 / D3 / D5 / D6、R20) 約 0.3。

- Extended を減らす余地: ヒューズを 1 種類にそろえる (−6.14) と安くなるが、F1 / F4 の定格は回路から決めたものなので、費用のためには変えない。

### 追加の選択肢

| 選択肢 | 追加の費用 (2 枚 / 5 枚) | 計算 |
|---|---|---|
| M1 の J801〜J816 と P801〜P805 を JLCPCB に載せさせる (NA6 と同じ範囲、21 点・69 点のはんだ付け) | 約 19 / 約 25 ドル | 手はんだの基本料 3.58 + 69 点 × 0.0164 × 枚数 + Extended 4 種類 × 3.07 + 部品 0.59 × 枚数 |
| さらに RT-01T を 9 点 | 約 3.8 / 約 5.0 ドル | Extended 1 種類 3.07 + (9 点 × 0.0164 + 部品 0.23) × 枚数 |
| J4〜J6 を JLCPCB に載せさせる | 約 15 / 約 18 ドル (M1 のヘッダ類と同時なら、基本料が 1 回で済んで約 11 / 約 15 ドル) | 基本料 3.58 + Extended 3 種類 × 3.07 + (12 点 × 0.0164 + 部品 0.88) × 枚数 |
| Standard PCBA にする | + 約 26 ドル (治具がかかれば + 約 42 ドル) | [1.2](#12-economic-と-standard-のどちらになるか) の表 |

- スルーホールの部品にも Extended の段取り料がかかる、という前提で計算した (未確認。料金表の説明は SMT の段取りについて書かれている)。

## 6. 未確認のまま残ることと、ユーザーに決めてもらうこと

### ユーザーに決めてもらうこと

| 番号 | 決めること | 選択肢と、勧める案 |
|---|---|---|
| 1 | PCBA にするか | **する予定** (2027-01-01、ユーザー)。全部手はんだのままでも作れる。PCBA にすると、J7 (0.5 mm ピッチ) と SMD 38 点の手はんだがなくなる。基板代と別に約 69 ドル (2 枚) |
| 2 | **Q2 / Q3 をどう直すか** ([4 節](#4-設計側で直す必要がありそうな点) の 1 番) | **不要になった (2027-01-01 に Q2 / Q3 を外した)**。2026-12-22 の決定は (a)。選択肢は (a) ZXMS6005DGTA に変える (勧める。配線が変わらず、在庫もある)、(b) フットプリントを変える、(c) NCV8402A に変える。**PCBA にしない場合でも決める必要がある** |
| 3 | 実装する枚数 | 2 枚 (U2 まで載る) か、5 枚 (U2 だけ自分で付ける)。費用はほぼ同じ |
| 4 | U2 の調達 | 在庫 3 個のうちに発注する / 取り寄せる / U2 だけ手はんだにして別に買う。**急がなければ、取り寄せで 5 枚とも実装できる見込み** (2026-12-22): 部品ページで 4 個以上を入れると Pre-order になる (最小 2 個、目安 5.19 ドル)。JLCPCB の倉庫に届いてから PCBA を発注する。支払い後 (Pre-order は見積もり確定後) は取り消せず、不足が 3 個未満だと補充ではなく返金になるので、7〜8 個頼む。Pre-order と Global Sourcing (9〜15 日) の在庫は、同じ注文で混ぜられない。出どころ: [Pre-order](https://jlcpcb.com/help/article/pre-ordering-parts-terms-conditions)、[Global Sourcing](https://jlcpcb.com/help/article/global-sourcing-parts-order-terms-conditions) |
| 5 | U1 の品番 | TC4427VOA713 (値どおり、在庫 374) か、TC4427AVOA713 (A 版、在庫 6331、安い)。A 版でよいかは設計の判断 |
| 6 | ヒューズの値 | 決定済み (F1 10A、F2 / F3 / F6 / F7 5A、F4 3A) |
| 7 | J7 の部品 | C2927038 (uaEFI と同じ。勧める) か、C319148 (XKB の元の品番、0.41 ドル) |
| 8 | M1 のヘッダ類と J4〜J6 | 手はんだ (勧める) か、JLCPCB に載せさせるか |
| 9 | 表面処理 | 無鉛 HASL か ENIG。0.5 mm ピッチの J7 と手はんだのしやすさでは ENIG が有利、費用は無鉛 HASL が 13.80 ドル安い (2026-12-22) |
| 10 | ツーリング穴 | **自分で置いた** (2027-01-01、ユーザー)。発注画面で「Added by Customer」を選ぶ |
| 11 | BOM / CPL の作り方 | KiCad から直接出す形で、`tools/make_pcba.py` を作った (2026-12-22) |
| 12 | R5 などの DNP | R5 は実装に決定 (2026-12-22)。ほかは DNP のまま |

### 未確認のまま残ること

- **正式な見積もり**。基板代と送料は 2026-12-22 に見積もり画面で確かめた ([5 節](#5-費用の目安))。Gerber、BOM、CPL を入れた金額はまだ見ていない。
- **J7 の位置 (端から 0.33 mm) で Economic の実装が通るか**。JLCPCB の判定しだい。
- **M1 の位置のくり抜きが、実装で問題にならないか**。条件のページに記載がなかった。
- **実装する枚数の刻み** (2 枚と全数のほかに選べるか)。
- **スルーホール部品の Extended の段取り料**、治具代がかかる条件。
- **ZXMS6005DGTA に変えた場合の動作**。ピンの並び (1 = IN、2 = D、3 = S、タブ = D) と定格 (60 V、入力 3.3 V / 5 V 対応) はデータシート (DS46242) の 1 ページ目で見た。SG との細かい特性の差は比べていない。→ 2026-12-22 に、主な定格 (耐圧、連続・パルス電流、オン抵抗、入力のしきい値と High / Low の条件) が SG と同じ数値であることをデータシートで見た。JLCPCB の C174045 が ZXMS6005DGTA (Extended、在庫 1009) であることも部品ページで確かめた。実機での動作は未確認。
- **部品の中心のずれ** (特に U2、J7)。向きは部品ページの図で確かめた ([3.3](#33-部品の向きの補正))。位置は発注画面のプレビューで見る。
- **LCSC (販売) 側の在庫**。調べたのは JLCPCB (実装) 側の在庫だけ。手はんだの部品を LCSC で買う場合は、別に確かめる。
- 部品の在庫と単価は日々変わる。発注の直前に見直す。

## 調べたページ

確認日はすべて 2026-12-21。

**JLCPCB の条件と料金**

- PCBA の条件 (Economic / Standard の表): https://jlcpcb.com/capabilities/pcb-assembly-capabilities
- PCB の製造条件: https://jlcpcb.com/capabilities/pcb-capabilities
- 実装の料金 (2026-10-22 更新): https://jlcpcb.com/help/article/pcb-assembly-price
- ツーリング穴 (2026-09-09 更新): https://jlcpcb.com/help/article/how-to-add-tooling-holes-for-pcb-assembly-order
- エッジレールとフィデューシャル (2026-09-09 更新): https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order
- 実装サービスの規約 (2026-12-08 更新): https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service
- PCBA の FAQ (2026-09-09 更新。料金の数字は料金ページより古い): https://jlcpcb.com/help/article/pcb-assembly-faqs
- PCBA の FAQ Part 2 (向き、Economic の注意): https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2
- BOM の形式: https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly
- CPL の形式: https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly
- KiCad 10 からの BOM / CPL の出し方 (2026-11-10 更新): https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad
- FR4 の価格改定の告知 (2026-08-03): https://jlcpcb.com/news/jlcpcb-fr4-pcb-price-adjustment-august2026

**JLCPCB の部品ページ** (在庫、区分、単価)

- 部品ごとのページ: `https://jlcpcb.com/partdetail/<LCSC 番号>` (例: https://jlcpcb.com/partdetail/C2927038)。2.2 と 2.3 の表にある番号をすべて見た。
- 部品の検索: `https://jlcpcb.com/parts/componentSearch?searchTxt=<語>`。検索した語: SMBJ22CA、TPS7B8601、TC4427、ZXMS6005、NCV8402、1210 10uF 50V X7R、1210 10uF 25V X7R、0805 174kΩ 0.1%、0805 10kΩ 0.1% 25ppm、1206 fuse 7.5A / 7A / 8A、430450412、430450612、ACJ1112、5353015、U262-161N-4BVC11、39301060。

**データシート**

- ZXMS6005SG (DS32249 Rev. 3-2): https://www.diodes.com/datasheet/download/ZXMS6005SG.pdf
- ZXMS6005DG-13 (DS46242 Rev. 1-2): https://www.diodes.com/datasheet/download/ZXMS6005DG-13.pdf
- Diodes の製品ページ (タブの接続先): https://www.diodes.com/part/view/ZXMS6005SG 、https://www.diodes.com/part/view/ZXMS6005DG (検索結果の要約で見た。ページそのものは開いていない)

**rusEFI のリポジトリ** (BOM と差し替えの実例)

- NA6 アダプタ: https://github.com/rusefi/uaefi-NA6-adapter (`bom_replace_uaefi-adapter-NA-90-95-b.csv`、`boards/uaefi-adapter-NA-90-95-b/` の BOM と CPL、`revision.txt`、基板ファイルの Q1)
- Hellen NB2: https://github.com/rusefi/hellen-miata-NB2 (`boards/hellen72_NB2-f/frame/72_NB2-BOM.csv`、`bom_replace_hellen72_NB2-f.csv`)
- uaEFI: https://github.com/rusefi/uaefi (`boards/uaefi-f3/board/uaefi-f3-BOM-JLC.csv`)
- hellen-one (このリポジトリのサブモジュール、`5076e80`): `kicad/bin/export.sh`、`kicad/hellen-one-kicad-bom-plugin.py`、`bin/copy_from_Kicad.py`、`bin/process_BOM.py`、`bin/jlc_kicad_tools/cpl_rotations_db.csv`、`modules/uaefi/0.2/`
