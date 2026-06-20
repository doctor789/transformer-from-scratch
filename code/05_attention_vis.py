"""
05_attention_vis.py  ―― Attentionの重みを「目で見る」最小実験（連想記憶）
=============================================================================

【このファイルのねらい】
 06 では本物の文章を生成して「学習している」ことを体感する。
 ここ 05 では、もっと小さく単純な課題で、Attention が実際に何をしているか
 ―― 「入力のどこに注目して答えを出しているか」―― を 重みとして可視化する。

 課題：連想記憶（キー→バリュー検索）
 ------------------------------------
 1つの「ペア」= キー文字 + 値の数字 の2文字。例) d3 は「d の値は 3」
   入力例:   d3,f2,a5,e4;f     ←「f の値は？」（最後の f が質問）
   正解:     2

 ポイント:
  ★ キーと値の対応は 毎回ランダム に作り直す（同じ問題は二度と出ない）
  ★ どのキーを問うかも 毎回ランダム
  → だから単純な「暗記」では解けない。「探して取り出す」やり方そのものを学ぶ。
  → そして その様子を Attention の重みで確認できる。

実行:
    python 05_attention_vis.py
"""

import math
import os
import random

import torch
import torch.nn as nn
import torch.nn.functional as F

torch.manual_seed(0)
torch.set_num_threads(min(4, torch.get_num_threads()))

from model import GPT

# ---- 課題の設定 ----
KEYS = "abcdef"
VALS = "0123456789"
N_PAIRS = 4
VOCAB = sorted(set(KEYS + VALS + ",;"))
STOI = {c: i for i, c in enumerate(VOCAB)}
ITOS = {i: c for i, c in enumerate(VOCAB)}
SEQ_LEN = 3 * N_PAIRS + 2        # d3,f2,a5,e4;f2 = 14文字

# ---- ハイパーパラメータ ----
BLOCK_SIZE = SEQ_LEN
D_MODEL    = 64
N_HEADS    = 4
N_LAYERS   = 2
D_FF       = 256     # 4 * D_MODEL
BATCH_SIZE = 64
LR         = 3e-3
MAX_ITERS  = int(os.environ.get("MAX_ITERS", 1500))
EVAL_EVERY = int(os.environ.get("EVAL_EVERY", 150))
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


# ------------------------------------------------------------------
# データ生成
# ------------------------------------------------------------------
def make_example():
    keys = random.sample(KEYS, N_PAIRS)
    vals = [random.choice(VALS) for _ in range(N_PAIRS)]
    body = ",".join(f"{k}{v}" for k, v in zip(keys, vals))
    qi = random.randrange(N_PAIRS)
    return f"{body};{keys[qi]}{vals[qi]}"


def make_batch(batch_size):
    seqs = [make_example() for _ in range(batch_size)]
    data = torch.tensor([[STOI[c] for c in s] for s in seqs], dtype=torch.long)
    x = data[:, :-1].to(DEVICE)
    y = data[:, 1:].to(DEVICE)
    return x, y, seqs


# ------------------------------------------------------------------
# 評価
# ------------------------------------------------------------------
@torch.no_grad()
def accuracy(model, n=500):
    x, y, _ = make_batch(n)
    logits, _ = model(x)
    pos = SEQ_LEN - 2
    pred = logits[:, pos, :].argmax(dim=-1)
    true = y[:, pos]
    return (pred == true).float().mean().item()


# ------------------------------------------------------------------
# Attentionの可視化
# ------------------------------------------------------------------
@torch.no_grad()
def show_attention(model):
    s = make_example()
    x = torch.tensor([[STOI[c] for c in s[:-1]]], dtype=torch.long, device=DEVICE)
    logits, _ = model(x)
    pos = SEQ_LEN - 2
    pred = ITOS[logits[0, pos].argmax().item()]

    attn = model.blocks[-1].attn.last_attn[0].mean(0)
    weights = attn[pos].tolist()

    print(f"  問題: {s[:-1]}   ('{s[-2]}' の値は？ 正解={s[-1]} / モデルの答え={pred})")
    print(f"  ↓ 質問キー '{s[-2]}' の位置が、各文字に どれだけ注目したか（最終層・ヘッド平均）")
    for i, ch in enumerate(s[:-1]):
        w = weights[i]
        bar = "#" * int(round(w * 40))
        mark = "  ← ここに注目！" if w == max(weights) else ""
        print(f"    [{i:2d}] '{ch}'  {w:4.2f} {bar}{mark}")


# ------------------------------------------------------------------
def main():
    model = GPT(
        vocab_size=len(VOCAB), block_size=BLOCK_SIZE, d_model=D_MODEL,
        n_heads=N_HEADS, n_layers=N_LAYERS, d_ff=D_FF,
        dropout=0.0, save_attn=True,
    ).to(DEVICE)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"デバイス: {DEVICE}  語彙: {VOCAB}  パラメータ数: {n_params:,}")
    print(f"課題: 連想記憶（キー→バリュー検索） 例 = '{make_example()}'")
    print("※ データは毎回ランダム生成。同じ問題は二度と出ない。\n")

    optimizer = torch.optim.AdamW(model.parameters(), lr=LR)
    print("=== 学習中（毎ステップ 新しいランダム問題で訓練）===")
    for it in range(MAX_ITERS + 1):
        x, y, _ = make_batch(BATCH_SIZE)
        _, loss = model(x, y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        if it % EVAL_EVERY == 0:
            print(f"  step {it:4d} | loss {loss.item():.3f} | 未知問題の正答率 {accuracy(model)*100:5.1f}%")

    print("\n=== 学習後：見たことのない問題を解かせる ===")
    for _ in range(5):
        s = make_example()
        x = torch.tensor([[STOI[c] for c in s[:-1]]], dtype=torch.long, device=DEVICE)
        logits, _ = model(x)
        pred = ITOS[logits[0, SEQ_LEN - 2].argmax().item()]
        ok = "○" if pred == s[-1] else "×"
        print(f"  {ok}  {s[:-1]}  → モデルの答え '{pred}' (正解 '{s[-1]}')")

    print("\n=== Attentionの可視化（本質！）===")
    show_attention(model)

    print("\n【まとめ】")
    print(" - データは毎回ランダム。学習で見ていない組み合わせでも正答 ＝ 暗記ではない。")
    print(" - 答えの位置が『一致するキーの値』に強く注目している。")
    print("   = Q（問い）がK（見出し）に一致し、V（中身）を取り出す。これがAttentionの本質。")


if __name__ == "__main__":
    main()
