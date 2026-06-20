"""
model.py  ―― GPTモデル（共通モジュール）
==========================================

04〜07 のすべてのスクリプトが、このファイルの GPT クラスを使う。
「同じモデル構造」が本当に同じコードであることを保証する共通部品。

ハイパーパラメータはすべてコンストラクタの引数で渡す。
各スクリプトの冒頭で定義した値を渡すだけなので、実験しやすい。

使い方:
    from model import GPT
    model = GPT(vocab_size=100, block_size=32, d_model=64,
                n_heads=4, n_layers=3, d_ff=256)
"""

import math

import torch
import torch.nn as nn
import torch.nn.functional as F


class CausalSelfAttention(nn.Module):
    """因果マスク付き Multi-Head Self-Attention。

    save_attn=True にすると self.last_attn に注意の重みを保存する
    （05 の可視化用）。通常は False でよい。
    """

    def __init__(self, d_model, n_heads, block_size, dropout=0.1, save_attn=False):
        super().__init__()
        self.n_heads = n_heads
        self.save_attn = save_attn
        self.qkv = nn.Linear(d_model, 3 * d_model)
        self.proj = nn.Linear(d_model, d_model)
        self.drop = nn.Dropout(dropout)
        mask = torch.tril(torch.ones(block_size, block_size))
        self.register_buffer("mask", mask.view(1, 1, block_size, block_size))
        self.last_attn = None

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = self.qkv(x).split(C, dim=2)
        hd = C // self.n_heads
        q = q.view(B, T, self.n_heads, hd).transpose(1, 2)
        k = k.view(B, T, self.n_heads, hd).transpose(1, 2)
        v = v.view(B, T, self.n_heads, hd).transpose(1, 2)

        att = (q @ k.transpose(-2, -1)) / math.sqrt(hd)
        att = att.masked_fill(self.mask[:, :, :T, :T] == 0, float("-inf"))
        att = F.softmax(att, dim=-1)

        if self.save_attn:
            self.last_attn = att.detach()

        att = self.drop(att)
        out = (att @ v).transpose(1, 2).contiguous().view(B, T, C)
        return self.drop(self.proj(out))


class Block(nn.Module):
    """Transformer ブロック 1 つ（Pre-LN 方式）。"""

    def __init__(self, d_model, n_heads, d_ff, block_size, dropout=0.1, save_attn=False):
        super().__init__()
        self.ln1 = nn.LayerNorm(d_model)
        self.attn = CausalSelfAttention(d_model, n_heads, block_size, dropout, save_attn)
        self.ln2 = nn.LayerNorm(d_model)
        self.ff = nn.Sequential(
            nn.Linear(d_model, d_ff),
            nn.GELU(),
            nn.Linear(d_ff, d_model),
            nn.Dropout(dropout),
        )

    def forward(self, x):
        x = x + self.attn(self.ln1(x))
        x = x + self.ff(self.ln2(x))
        return x


class GPT(nn.Module):
    """GPT 型 Transformer（Decoder-only）。

    引数:
        vocab_size : 語彙サイズ（文字の種類数）
        block_size : 文脈長（一度に見る最大文字数）
        d_model    : 埋め込み・隠れ層の次元
        n_heads    : Attention のヘッド数
        n_layers   : Transformer ブロックの層数
        d_ff       : Feed-Forward 中間層の次元（標準は 4*d_model）
        dropout    : ドロップアウト率
        save_attn  : True なら各ブロックの Attention 重みを保存
    """

    def __init__(self, vocab_size, block_size, d_model, n_heads, n_layers, d_ff,
                 dropout=0.1, save_attn=False):
        super().__init__()
        self.block_size = block_size
        self.tok_emb = nn.Embedding(vocab_size, d_model)
        self.pos_emb = nn.Embedding(block_size, d_model)
        self.blocks = nn.ModuleList([
            Block(d_model, n_heads, d_ff, block_size, dropout, save_attn)
            for _ in range(n_layers)
        ])
        self.ln_f = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, vocab_size)

    def forward(self, idx, targets=None):
        B, T = idx.shape
        x = self.tok_emb(idx) + self.pos_emb(torch.arange(T, device=idx.device))
        for blk in self.blocks:
            x = blk(x)
        logits = self.head(self.ln_f(x))

        loss = None
        if targets is not None:
            loss = F.cross_entropy(
                logits.reshape(-1, logits.size(-1)),
                targets.reshape(-1),
            )
        return logits, loss

    @torch.no_grad()
    def generate(self, idx, max_new_tokens, temperature=1.0):
        """文字を 1 つずつ生成する（自己回帰生成）。"""
        for _ in range(max_new_tokens):
            idx_cond = idx[:, -self.block_size:]
            logits, _ = self(idx_cond)
            logits = logits[:, -1, :] / temperature
            probs = F.softmax(logits, dim=-1)
            nxt = torch.multinomial(probs, num_samples=1)
            idx = torch.cat([idx, nxt], dim=1)
        return idx
