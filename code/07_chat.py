"""
07_chat.py  ―― 自作GPTを「ChatGPT風」に動かす（フィナーレ）
=============================================================

【このファイルで学ぶこと】最大の山場 ＆ 種明かし
 04 で作ったGPTと中身は同じ（model.py の同一クラス）。
 違うのは たった2つだけ:

   (1) 学習データの「形」を対話形式にする
       ▶ユーザの発言◀AIの返事■   という3つの目印(特別な文字)で区切る
         ▶ = ユーザの番のはじまり
         ◀ = AIの番のはじまり（ここから先をAIが書く）
         ■ = 会話の おわり（生成をここで止める）

   (2) 「対話ループ」を足す
       あなたが入力 → 「▶あなたの入力◀」をモデルに渡す
       → モデルが ■ が出るまで続きを書く → それがAIの返事

 ★つまり ChatGPT も、やっていることの骨組みは これと同じ。
   「次の1文字を予測するGPT」＋「対話フォーマット」＋「対話ループ」。
   違うのは "規模"（データ量・パラメータ数）だけ。

実行:
    python 07_chat.py          # 学習 → デモ → 対話モード
"""

import os
from pathlib import Path

import torch
import torch.nn.functional as F

torch.manual_seed(0)
torch.set_num_threads(min(4, torch.get_num_threads()))

from model import GPT

# ---- 対話の目印（特別な文字）----
USER, BOT, END = "▶", "◀", "■"

# ---- ハイパーパラメータ ----
BLOCK_SIZE = 48
D_MODEL    = 96
N_HEADS    = 4
N_LAYERS   = 3
D_FF       = 384     # 4 * D_MODEL
DROPOUT    = 0.1
BATCH_SIZE = 32
LR         = 3e-3
MAX_ITERS  = int(os.environ.get("MAX_ITERS", 2000))
EVAL_EVERY = int(os.environ.get("EVAL_EVERY", 250))
CORPUS     = "corpus_chat.txt"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


# ------------------------------------------------------------------
# データ
# ------------------------------------------------------------------
def load_data():
    text = (Path(__file__).resolve().parent.parent / "data" / CORPUS).read_text(encoding="utf-8")
    chars = sorted(set(text))
    stoi = {c: i for i, c in enumerate(chars)}
    itos = {i: c for i, c in enumerate(chars)}
    data = torch.tensor([stoi[c] for c in text], dtype=torch.long)
    return text, data, chars, stoi, itos


def get_batch(data):
    ix = torch.randint(len(data) - BLOCK_SIZE - 1, (BATCH_SIZE,))
    x = torch.stack([data[i:i + BLOCK_SIZE] for i in ix])
    y = torch.stack([data[i + 1:i + 1 + BLOCK_SIZE] for i in ix])
    return x.to(DEVICE), y.to(DEVICE)


# ------------------------------------------------------------------
# ★ここが「ChatGPT風」の本体: 返事を生成する関数
# ------------------------------------------------------------------
@torch.no_grad()
def reply(model, stoi, itos, user_text, max_new=120, temperature=0.7):
    """ユーザの発言を受け取り、AIの返事を文字列で返す。"""
    prompt = USER + "".join(c for c in user_text if c in stoi) + BOT
    ids = [stoi[c] for c in prompt]
    idx = torch.tensor([ids], dtype=torch.long, device=DEVICE)

    out_chars = []
    for _ in range(max_new):
        logits, _ = model(idx[:, -BLOCK_SIZE:])
        logits = logits[:, -1, :] / temperature
        probs = F.softmax(logits, dim=-1)
        next_id = torch.multinomial(probs, num_samples=1)
        ch = itos[next_id.item()]
        if ch in (END, USER):
            break
        idx = torch.cat([idx, next_id], dim=1)
        if ch == BOT:
            continue
        out_chars.append(ch)
    return "".join(out_chars).strip()


# ------------------------------------------------------------------
# 学習 → デモ → 対話モード
# ------------------------------------------------------------------
def main():
    text, data, chars, stoi, itos = load_data()
    model = GPT(
        vocab_size=len(chars), block_size=BLOCK_SIZE, d_model=D_MODEL,
        n_heads=N_HEADS, n_layers=N_LAYERS, d_ff=D_FF, dropout=DROPOUT,
    ).to(DEVICE)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"デバイス: {DEVICE}  語彙サイズ: {len(chars)}  パラメータ数: {n_params:,}")

    optimizer = torch.optim.AdamW(model.parameters(), lr=LR)
    print("\n=== 学習中（対話データで次の1文字を予測）===")
    for it in range(MAX_ITERS + 1):
        x, y = get_batch(data)
        _, loss = model(x, y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        if it % EVAL_EVERY == 0:
            print(f"  step {it:4d} | loss {loss.item():.4f}")

    print("\n=== デモ（自動）===")
    for q in ["こんにちは", "なまえは", "ありがとう", "つかれた", "さようなら"]:
        a = reply(model, stoi, itos, q)
        print(f"  あなた: {q}")
        print(f"  AI : {a}\n")

    print("=" * 48)
    print(" 対話モード開始！ 何か入力してEnterでAIが返事します。")
    print(" 終了するには 'quit' または Ctrl+C。")
    print("=" * 48)
    try:
        while True:
            user = input("\nあなた: ").strip()
            if user.lower() in ("quit", "exit", "q", ""):
                print("AI : またね！")
                break
            print(f"AI : {reply(model, stoi, itos, user)}")
    except (EOFError, KeyboardInterrupt):
        print("\nAI : またね！")


if __name__ == "__main__":
    main()
