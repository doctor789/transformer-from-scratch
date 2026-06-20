# Transformerを一から作って学ぶ ―― 大学教材一式

文字レベル言語モデル（GPT型）を題材に、Transformer を「数式 → NumPy 実装 →
PyTorch で実際に学習・生成 → **ChatGPT風に対話**」という流れで学ぶ、学部中級向けの教材です。
最後は自作の小さなGPTをチャットUI風に動かし、「ChatGPTも骨組みは同じ。違うのは規模だけ」
を体感します。

## ▶ 体験する（視聴者向けの入口）

- **動画で見る（YouTube）**：（公開後にURLを記入）
- **ブラウザで実行（Colab・インストール不要）**：[`notebooks/Transformer_hands_on.ipynb`](notebooks/Transformer_hands_on.ipynb)
- **その場で文章生成（Hugging Face Space）**：[`app/`](app/)（公開後にURLを記入）
- **ローカルで動かす**：下の「セットアップ」→「実行例」。`code/` を上から順に実行。
- **公開のしかた（動画化・YouTube・GitHub・Colab・Space の手順）**：➡ **[PUBLISH.md](PUBLISH.md)**

## 対象
- 学部中級（線形代数の基礎・基本的なPythonを既習）
- AI/深層学習の入門〜Transformerまで

## 教材の構成

```
教材/
├─ README.md              ← このファイル（全体の地図）
├─ slides/
│   ├─ Transformer入門_音声ナレーション版.pptx  ★音声＋右下に実写風の女性ナレーター付き（全19枚／自動再生）
│   ├─ Transformer入門_コード解説版.pptx  説明用スライド（講義用・全19枚／コード解説＋実行結果つき・音声なし）
│   ├─ build_slides.py         スライド生成スクリプト（python-pptx版・Node不要／音声・ナレーター埋め込みも担当）
│   ├─ build_slides.js         スライド生成スクリプト（pptxgenjs版・要Node／音声なしの図版のみ）
│   ├─ slides_content.json     各回のコード抜粋・実行結果・解説（両スクリプトが共有）
│   ├─ narration.json          各スライドの読み上げ原稿（全19枚ぶん・編集可）
│   ├─ gen_audio.py            ナレーション音声(MP3)生成スクリプト（edge-tts）
│   ├─ make_narrator_image.py  右下ナレーター（女性）の円形アバター画像を作るユーティリティ
│   └─ audio/                  音声 slide00.mp3〜slide18.mp3 と ナレーター画像 _narrator.png
├─ code/
│   ├─ requirements.txt        必要ライブラリ
│   ├─ model.py                共通GPTクラス（04〜07が共有）
│   ├─ 01_tokenizer.py         文字レベル・トークナイザ
│   ├─ 02_attention.py         Self-Attentionを一から（NumPy）
│   ├─ 03_transformer.py       GPT風Transformerの順伝播（NumPy）
│   ├─ 04_train.py             走れメロスで学習・文章生成（PyTorch）
│   ├─ 05_attention_vis.py     Attentionの重みを可視化（連想記憶タスク）
│   ├─ 06_generation.py        本格的な文章生成（太宰治の複数作品で学習）
│   └─ 07_chat.py              ★ChatGPT風に対話（フィナーレ）
├─ data/
│   ├─ aozora_melos.txt        走れメロス単体（~3万字・01/03/04で使用）
│   ├─ aozora_dazai.txt        太宰治の作品集（~5万字・06で使用）
│   └─ corpus_chat.txt         対話コーパス（▶◀■形式・07で使用）
└─ exercises/
    ├─ 練習問題.md             学生用（第1〜7部 = 01〜07に対応）
    └─ 解答例.md               教員用
```

## 学習の進め方（推奨カリキュラム）

| 回 | テーマ | スライド | コード | 練習問題 |
|----|--------|----------|--------|----------|
| 1 | 言語モデルとトークン化 | §1-1 | `01_tokenizer.py` | 第1部 |
| 2 | Self-Attention | §2 | `02_attention.py` | 第2部 |
| 3 | Transformerの全体像 | §3 | `03_transformer.py` | 第3部 |
| 4 | 学習と文章生成 | §4 | `04_train.py` | 第4部 |
| 5 | Attentionの本質を見る | §5 | `05_attention_vis.py` | 第5部 |
| 6 | 本格的な文章生成 | §6 | `06_generation.py` | 第6部 |
| 7 | **ChatGPT風の対話（フィナーレ）** | §7 | `07_chat.py` | 第7部 |

**設計思想**：
- NumPy 版（01〜03）は「中で何が起きているか」を完全に見るためのもので、順伝播のみ。
  誤差逆伝播と実際の学習は PyTorch 版（04〜07）に任せます。
- 04〜07 はすべて共通の `model.py`（GPTクラス）を import して使います。
  コピペではなく1つの定義を共有するので、「中身は同じGPT」であることが構造的に保証されます。
- 最後の 07 で「同じGPTに対話形式のデータと対話ループを足すだけでChatGPT風になる」
  ことを示し、コースの種明かしとします。

**データ戦略**：青空文庫の太宰治作品（著作権切れ）を最初から最後まで使用。
01〜04 は走れメロス単体、06 で複数作品にスケールアップ、07 は対話データ（性質が
異なるため別コーパス。「データの形を変えるだけでChatGPTになる」が教育ポイント）。

## セットアップ

```bash
cd 教材/code
pip install -r requirements.txt   # numpy と torch
```

NumPy 版（01〜03）は numpy だけで動きます。04 以降は torch が必要です。

## 実行例

```bash
python 01_tokenizer.py            # トークン化の確認
python 02_attention.py            # 注意の重みを目で見る
python 03_transformer.py          # 順伝播の形(shape)の流れを追う
python 04_train.py                # 走れメロスで学習 → 文章生成（CPUで数分）
python 05_attention_vis.py        # 連想記憶タスク → 注意を可視化（CPUで数分）
python 06_generation.py           # 太宰治の複数作品で学習 → 文章が育つ（CPUで十数分）
python 06_generation.py --generate  # 学習済みモデルから即生成（学習しない）
python 07_chat.py                 # 学習 → ChatGPT風に対話（CPUで数分）
```

`06` は大きなデータで学習するためCPUでは十数分かかることがあります。まずは
`MAX_ITERS=800` 程度で「生成文が育っていく」様子だけ見るのがおすすめです。
一度学習すると `model_dazai.pt` が保存され、次回は `--generate` で即生成できます。

`07` は学習後にデモを表示し、そのまま対話モードに入ります。`あなた:` の後に
入力してEnterするとAIが返事します（終了は `quit` か Ctrl+C）。

### 環境変数で学習ステップ数を変える

全モジュール共通で `MAX_ITERS` と `EVAL_EVERY` を環境変数で変えられます。

```powershell
# PowerShell（速く試したいとき）
$env:MAX_ITERS=600; python 07_chat.py
```
```bat
:: コマンドプロンプト(cmd)
set MAX_ITERS=600 && python 07_chat.py
```

> 文字化けする場合（Windows）：先に文字コードをUTF-8にします。
> PowerShell は `$env:PYTHONIOENCODING="utf-8"`、cmd は `set PYTHONIOENCODING=utf-8`。

> ⚠️ このモデルは教材用にとても小さいため、学習した質問に近い入力にはそれらしく
> 返しますが、知らない入力には崩れた返事をします。`data/corpus_chat.txt` に
> 質問→応答ペアを足して再学習すると、答えられる範囲が広がります（＝「データを
> 増やすほど賢くなる」体験）。

### スライドについて

スライドは全19枚。各回（01〜07）は「コンセプト解説 → コード解説＋実行結果」の2枚構成で、
**実際のソースコードの抜粋・本物のターミナル出力・詳しい読み解き**を載せている
（実行結果は `python 0X_*.py` を実機で走らせて採取したもの）。コード抜粋・実行結果・
解説テキストは `slides_content.json` に分離してあり、ここを編集すれば下記どちらの
スクリプトにも反映される。

### スライドを作り直す（任意）

Python版（Node不要・この環境で生成済み・推奨）:
```bash
cd 教材/slides
pip install python-pptx
python build_slides.py        # -> Transformer入門_コード解説版.pptx を生成
```

Node版（pptxgenjs。Node.js がある環境向け。※音声なしの図版のみ）:
```bash
cd 教材/slides
npm install pptxgenjs
node build_slides.js          # -> Transformer入門.pptx を再生成（slides_content.json を読む）
```

### 音声ナレーション＋ナレーター（任意）

各スライドに音声ナレーションを付け、右下に**実写風の女性ナレーター（円形写真）**を置いた
`Transformer入門_音声ナレーション版.pptx` を生成できる。音声はスライドショー（F5）で
各ページに入ると**自動再生**され、ナレーターの写真をクリックしても再生できる。

```bash
cd 教材/slides
pip install edge-tts pillow
python make_narrator_image.py # 右下の女性アバター audio/_narrator.png を用意（同梱済み・任意で作り直し）
python gen_audio.py           # narration.json -> audio/slide00.mp3〜slide18.mp3（要インターネット）
python build_slides.py        # -> Transformer入門_音声ナレーション版.pptx（音声＋ナレーター埋め込み）
```

- ナレーターの人物は `audio/_narrator.png`（円形・縁取り済み）。**好きな顔写真に差し替え可**で、
  `python make_narrator_image.py 写真.jpg` を実行すると正方形クロップ＋円形加工して上書きする。
  同梱の顔は **AI生成（実在しない人物）** なので、肖像権・ライセンスの心配がない。
- ※ これは静止画＋音声で「話している風」に見せるもので、**口は動かない**（リップシンクではない）。
  口まで動く“しゃべるアバター動画”が必要なら、D-ID / HeyGen / Synthesia 等の外部サービスが要る。
- 読み上げ文は `narration.json`（全19枚ぶん）を編集 → `gen_audio.py` 再実行で差し替えられる。
- 音声合成は **edge-tts**（Microsoft の高音質オンライン音声 `ja-JP-NanamiNeural`）を使うため、
  実行時に**インターネット接続が必要**で、読み上げ文が Microsoft の TTS サービスに送信される。
  別の声は環境変数 `TTS_VOICE`（例 `ja-JP-KeitaNeural`）や `TTS_RATE` で変更できる。
- オフライン音声は Windows 標準の日本語音声 Microsoft Haruka(SAPI)でも代替可能。
- `build_slides.py` は `audio/slideNN.mp3` と `audio/_narrator.png` が揃うときだけ音声版を生成する。

## ライセンス / 出典
- `aozora_melos.txt` / `aozora_dazai.txt` は青空文庫（https://www.aozora.gr.jp/）
  所収の太宰治作品（走れメロス／駈込み訴え／愛と美について／姥捨 ほか）を
  結合・抜粋したものです。著作権保護期間が満了したパブリックドメイン作品で、
  ルビ・注記を除去し本文のみを抽出しています。別の作品に差し替えても構いません。
- `corpus_chat.txt` は著作権配慮のため独自に書き起こしたオリジナルテキストです。
  自由に改変・差し替えできます。
- コードは教育目的での利用・改変自由。
