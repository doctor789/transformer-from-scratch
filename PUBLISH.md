# 公開ガイド ― 動画をYouTubeへ、資料を配布＆体験できるように

このスライド教材を「YouTube動画」＋「ダウンロードして触れる資料」として公開する手順です。

## 全体像（何をどこに置くか）

| 成果物 | 置き場所 | 視聴者の体験 |
|--------|----------|--------------|
| ナレーション動画(MP4) | YouTube | 見て学ぶ |
| コード・データ・スライド一式 | GitHub | ダウンロードして自分で実行 |
| 体験ノートブック | Google Colab | ブラウザで01〜07を実行（インストール不要） |
| 自作GPTチャット/生成 | Hugging Face Space | ブラウザでその場で生成体験 |

---

## ステップ0：公開用の音声に差し替える（重要）

いまのナレーションは `edge-tts`（Microsoft Edge読み上げ）で、**公開・収益化動画への利用は規約上グレー**です。
公開版は商用利用OKの **VOICEVOX**（要クレジット表記）に差し替えます。

```bash
# 1) VOICEVOX を入手・起動（無料）: https://voicevox.hiroshiba.jp/
cd 教材/slides
python gen_audio_voicevox.py --list      # 話者IDを確認
VOICEVOX_SPEAKER=2 python gen_audio_voicevox.py   # 好きな話者IDで生成（audio/slideNN.wav）
python build_slides.py                    # 音声版・動画用・字幕・チャプターを作り直し
```

- 自分の声で録る場合は、PowerPointの「スライドショー → 録画」でナレーションを上書きしてもOK。
- 公開時は説明欄やエンドロールに「**VOICEVOX:話者名**」を必ず記載。

---

## ステップ1：スライドを動画(MP4)にする

**自動（推奨・PowerPoint不要）** … LibreOffice＋ffmpeg でスライドを画像化し、ナレーター写真と
音声を合成してMP4を書き出します。

```bash
# 一度だけ：必要ツールを用意（winget の例。Mac は brew、Linux は apt 等で）
winget install -e --id TheDocumentFoundation.LibreOffice
winget install -e --id Gyan.FFmpeg
pip install pymupdf pillow mutagen

cd 教材/slides
python make_video.py            # -> Transformer入門.mp4（1920x1080・ナレーター/音声入り）
```

音声をVOICEVOX等に差し替えた後は、`python build_slides.py` → `python make_video.py` の順で再実行すれば最終版が出ます。

**手動（PowerPointがある場合）**

1. `slides/Transformer入門_動画用.pptx` を PowerPoint で開く（各スライドはナレーション長で自動送りに設定済み）。
2. **ファイル → エクスポート → ビデオの作成** → **フルHD(1080p)** →「**記録されたタイミングとナレーションを使用する**」→ **ビデオの作成**。

> `_動画用.pptx` は動画書き出し専用（自動送り）。講義で手送りしたいときは `_音声ナレーション版.pptx` を使ってください。

---

## ステップ2：YouTube にアップロード

1. https://www.youtube.com/upload で MP4 をアップロード。
2. **タイトル/説明**：`slides/youtube_description.md` の内容を貼り付け、リンクを自分のものに置換。
3. **チャプター**：`slides/youtube_chapters.txt` の内容を説明欄に貼ると、章ごとに飛べるようになります（先頭が `0:00`）。
4. **字幕**：字幕 → 追加 → ファイルをアップロード → `slides/subtitles.srt` を選択（日本語）。
5. 公開範囲（公開／限定公開／非公開）を選んで公開。

---

## ステップ3：コードをGitHubで公開（ダウンロード用）

この `教材/` フォルダは **git初期化＋初回コミット済み**です。あとはリモートに上げるだけ：

```bash
cd 教材
# 1) GitHubで空のリポジトリを作る（例: transformer-from-scratch）
# 2) リモートを登録して push
git remote add origin https://github.com/doctor789/transformer-from-scratch.git
git branch -M main
git push -u origin main
```

- 視聴者は「**Code → Download ZIP**」または `git clone` で入手し、`code/` で実行できます（手順は README）。
- 大きいファイルの方針は `.gitignore` 参照（音声・音声入りpptxは各自ローカル生成）。
- `code/model_dazai.pt`（学習済みモデル）は同梱されるので、`python 06_generation.py --generate` がすぐ動きます。

---

## ステップ4：ブラウザで“体験”できるようにする

### A. Google Colab（01〜07をブラウザ実行）
1. `notebooks/Transformer_hands_on.ipynb` の `REPO_URL` を自分のリポジトリに変更してコミット＆push。
2. Colab で **GitHub → リポジトリ → notebooks/Transformer_hands_on.ipynb** を開く。
3. README に「Open in Colab」バッジを貼っておくと視聴者がワンクリックで開けます：
   `https://colab.research.google.com/github/doctor789/transformer-from-scratch/blob/main/notebooks/Transformer_hands_on.ipynb`

### B. Hugging Face Space（自作GPTでその場で生成）
`app/README.md` の手順どおり、`app/` ＋ `code/model.py` ＋ `code/model_dazai.pt` を Space にアップロードすると、
視聴者がブラウザで「書き出し → 続きを生成」を体験できます。完成URLを動画の説明欄に貼りましょう。

---

## 公開前チェックリスト

- [ ] 音声を VOICEVOX 等の商用OKな声に差し替えた（`build_slides.py` 再実行）
- [ ] `_動画用.pptx` から MP4 を書き出した
- [ ] YouTube に動画＋字幕(SRT)＋チャプターを設定
- [ ] GitHub に push（README・LICENSE 込み）
- [ ] Colab の `REPO_URL` を自分のものに変更
- [ ] HF Space を作成し、URLを説明欄に記載
- [ ] クレジット記載：VOICEVOX話者名 / 顔画像はAI生成 / データは青空文庫

## 権利・クレジット

- コード：MIT（`LICENSE`）。データ：青空文庫の太宰治作品＝パブリックドメイン。
- ナレーター画像：AI生成（実在しない人物）。ナレーション音声：公開版は VOICEVOX 等（要クレジット）。

## 補足：MP4を自動で作りたい場合（任意）
PowerPointを使わず自動化したいときは、各スライドを画像化（LibreOfficeの `soffice --headless --convert-to pdf` → 画像、または PowerPoint COM）して、`ffmpeg` で `audio/slideNN.*` と結合すれば作れます。専用スクリプトが必要なら相談してください。
