"""
06_generation.py  ―― 本格的な文章生成（実際の文学作品で学習）
===============================================================

【このファイルのねらい】
 04 では走れメロス 1 作品（~3万字）で学習したが、ここでは太宰治の
 複数作品（~5万字）を結合したデータで、より大きなモデルを学習させる。

 一番の見どころ:
   ★ 学習が進むにつれて、生成される文章が
        でたらめな記号  →  かな文字のかたまり  →  それっぽい単語
        →  日本語の文の断片  へと "育っていく" 様子を観察する。

   これが「AIが学習している」ことの、最も分かりやすい証拠。
   暗記でもif文でもない。次の1文字を当て続けるうちに、
   文字の並び方・単語・文法を "自分で" つかんでいく。

使い方:
    python 06_generation.py            # 学習しながら生成を実演 → 重みを保存
    python 06_generation.py --generate # 保存済みモデルで すぐに生成（学習しない）
"""

import os
import sys
from pathlib import Path

import torch

torch.manual_seed(0)
torch.set_num_threads(min(4, torch.get_num_threads()))

from model import GPT

# ---- ハイパーパラメータ ----
BLOCK_SIZE = 128
D_MODEL    = 192
N_HEADS    = 6
N_LAYERS   = 4
D_FF       = 768     # 4 * D_MODEL
DROPOUT    = 0.1
BATCH_SIZE = 32
LR         = 3e-3
MAX_ITERS  = int(os.environ.get("MAX_ITERS", 4000))
EVAL_EVERY = int(os.environ.get("EVAL_EVERY", 500))
SEED_TEXT  = "メロスは"
CORPUS     = "aozora_dazai.txt"
CKPT       = Path(__file__).resolve().parent / "model_dazai.pt"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


# ------------------------------------------------------------------
# データ
# ------------------------------------------------------------------
def load_corpus():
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


def sample(model, stoi, itos, seed=SEED_TEXT, n=120, temperature=0.8):
    ids = [stoi[c] for c in seed if c in stoi] or [0]
    idx = torch.tensor([ids], dtype=torch.long, device=DEVICE)
    out = model.generate(idx, n, temperature)[0].tolist()
    return "".join(itos[i] for i in out)


@torch.no_grad()
def val_loss(model, val):
    losses = []
    for _ in range(20):
        x, y = get_batch(val)
        _, l = model(x, y)
        losses.append(l.item())
    return sum(losses) / len(losses)


# ------------------------------------------------------------------
def train():
    train_data, val_data, chars, stoi, itos = load_corpus()
    model = GPT(
        vocab_size=len(chars), block_size=BLOCK_SIZE, d_model=D_MODEL,
        n_heads=N_HEADS, n_layers=N_LAYERS, d_ff=D_FF, dropout=DROPOUT,
    ).to(DEVICE)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"デバイス: {DEVICE}  語彙(異なり文字数): {len(chars)}  パラメータ数: {n_params:,}")
    print(f"学習データ: {len(train_data):,}文字  検証データ: {len(val_data):,}文字\n")

    optimizer = torch.optim.AdamW(model.parameters(), lr=LR)

    print("=== 学習スタート。生成文が だんだん日本語になっていく様子に注目！ ===")
    print(f"--- step 0（学習前：でたらめ）---\n  {sample(model, stoi, itos)}\n")
    for it in range(1, MAX_ITERS + 1):
        x, y = get_batch(train_data)
        _, loss = model(x, y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        if it % EVAL_EVERY == 0:
            vl = val_loss(model, val_data)
            print(f"--- step {it} | train loss {loss.item():.3f} | val loss {vl:.3f} ---")
            print(f"  {sample(model, stoi, itos)}\n")

    torch.save({"model": model.state_dict(), "chars": chars}, CKPT)
    print(f"学習済みモデルを保存しました → {CKPT.name}")
    print("（次回からは  python 06_generation.py --generate  ですぐ生成できます）")

    print("\n=== 仕上げ：いろいろな書き出しから生成 ===")
    for seed in ["メロスは", "その夜、", "私は"]:
        print(f"\n■「{seed}」に続けて:")
        print("  " + sample(model, stoi, itos, seed=seed, n=140, temperature=0.7))


def generate_only():
    if not CKPT.exists():
        print("保存済みモデルがありません。先に学習してください: python 06_generation.py")
        return
    ckpt = torch.load(CKPT, map_location=DEVICE, weights_only=False)
    chars = ckpt["chars"]
    stoi = {c: i for i, c in enumerate(chars)}
    itos = {i: c for i, c in enumerate(chars)}
    model = GPT(
        vocab_size=len(chars), block_size=BLOCK_SIZE, d_model=D_MODEL,
        n_heads=N_HEADS, n_layers=N_LAYERS, d_ff=D_FF, dropout=DROPOUT,
    ).to(DEVICE)
    model.load_state_dict(ckpt["model"])
    model.eval()
    print("=== 保存済みモデルで生成 ===")
    for seed in ["メロスは", "その夜、", "私は", "人間は"]:
        print(f"\n■「{seed}」に続けて:")
        print("  " + sample(model, stoi, itos, seed=seed, n=160, temperature=0.7))


if __name__ == "__main__":
    if "--generate" in sys.argv:
        generate_only()
    else:
        train()
