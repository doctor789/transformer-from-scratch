"""
04_train.py  ―― 走れメロスで学習して文章を生成する
====================================================

【このファイルで学ぶこと】
 03 のNumPy版と「同じ構造」の GPT を model.py から読み込み、
 PyTorch で実際に学習させる。

 流れ:
   1. データを (入力x, 正解y) のミニバッチに切り出す
      x = "メロスは激" のとき、y は1文字ずらした "ロスは激怒"
      → 「各位置で "次の1文字" を当てる」課題になる
   2. モデルが出した logits と正解 y のズレ(交差エントロピー損失)を計算
   3. 損失を小さくする方向にパラメータを更新（最適化）
   4. 学習後、文字を1つずつ生成して文章を作る(generate)

実行:
    python 04_train.py
"""

import os
from pathlib import Path

import torch

torch.manual_seed(0)
torch.set_num_threads(min(4, torch.get_num_threads()))

from model import GPT

# ------------------------------------------------------------------
# ハイパーパラメータ（学生はここを変えて実験する）
# ------------------------------------------------------------------
BLOCK_SIZE = 64
D_MODEL    = 64
N_HEADS    = 4
N_LAYERS   = 3
D_FF       = 256     # 4 * D_MODEL（標準比率）
DROPOUT    = 0.1
BATCH_SIZE = 32
LR         = 3e-3
MAX_ITERS  = int(os.environ.get("MAX_ITERS", 2000))
EVAL_EVERY = int(os.environ.get("EVAL_EVERY", 200))
CORPUS     = "aozora_melos.txt"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


# ------------------------------------------------------------------
# データ準備
# ------------------------------------------------------------------
def load_data():
    text = (Path(__file__).resolve().parent.parent / "data" / CORPUS).read_text(encoding="utf-8")
    chars = sorted(set(text))
    stoi = {c: i for i, c in enumerate(chars)}
    itos = {i: c for i, c in enumerate(chars)}
    data = torch.tensor([stoi[c] for c in text], dtype=torch.long)
    n = int(0.9 * len(data))
    return data[:n], data[n:], chars, stoi, itos


def get_batch(data):
    ix = torch.randint(len(data) - BLOCK_SIZE - 1, (BATCH_SIZE,))
    x = torch.stack([data[i:i + BLOCK_SIZE] for i in ix])
    y = torch.stack([data[i + 1:i + 1 + BLOCK_SIZE] for i in ix])
    return x.to(DEVICE), y.to(DEVICE)


# ------------------------------------------------------------------
# 学習ループ
# ------------------------------------------------------------------
def main():
    train_data, val_data, chars, stoi, itos = load_data()
    model = GPT(
        vocab_size=len(chars), block_size=BLOCK_SIZE, d_model=D_MODEL,
        n_heads=N_HEADS, n_layers=N_LAYERS, d_ff=D_FF, dropout=DROPOUT,
    ).to(DEVICE)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"デバイス: {DEVICE}  語彙サイズ: {len(chars)}  パラメータ数: {n_params:,}")
    print(f"学習データ: {len(train_data):,}文字  検証データ: {len(val_data):,}文字")

    optimizer = torch.optim.AdamW(model.parameters(), lr=LR)

    print("\n=== 学習開始 ===")
    for it in range(MAX_ITERS + 1):
        x, y = get_batch(train_data)
        _, loss = model(x, y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        if it % EVAL_EVERY == 0:
            print(f"  step {it:4d} | loss {loss.item():.4f}")

    # 生成
    print("\n=== 学習後の文章生成 ===")
    seed = "メロスは"
    ids = [stoi[c] for c in seed if c in stoi]
    start = torch.tensor([ids], device=DEVICE)
    out = model.generate(start, max_new_tokens=200, temperature=0.8)[0].tolist()
    print("".join(itos[i] for i in out))

    print("\n【観察ポイント】")
    print(" - loss が下がるほど予測が上手になっている")
    print(" - 生成文は走れメロスの文体を真似るようになる")
    print(" - MAX_ITERS や D_MODEL を増やすと、よりそれらしくなる（練習問題参照）")


if __name__ == "__main__":
    main()
