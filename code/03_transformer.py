"""
03_transformer.py  ―― GPT風Transformerの順伝播をNumPyで一から
=================================================================

【このファイルで学ぶこと】
 02 で作ったAttentionを組み合わせて、1つのTransformer(GPT型)を作る。
 部品は次の通り:

    トークン埋め込み (Token Embedding)   : 文字ID -> ベクトル
  + 位置埋め込み   (Positional Embedding) : 「何番目か」の情報を足す
    ↓
  [ Transformer ブロック ] × N 層
      ├─ LayerNorm
      ├─ Multi-Head Self-Attention (因果マスク付き)
      ├─ 残差接続 (residual / skip connection)
      ├─ LayerNorm
      ├─ Feed-Forward (2層の全結合 + GELU)
      └─ 残差接続
    ↓
    最終 LayerNorm -> 出力層 -> 各文字の「次に来そうな度合い(logits)」

※ ここでは「順伝播(forward)」のみ。学習(誤差逆伝播)は
   04_train.py で PyTorch に任せます（手計算は大変なため）。
   このファイルの目的は「中で何が起きているか」を完全に見ることです。

実行:
    python 03_transformer.py
"""

import sys
from pathlib import Path
import numpy as np

# 02 で作った関数を再利用
sys.path.insert(0, str(Path(__file__).resolve().parent))
from importlib import import_module
_att = import_module("02_attention")
softmax = _att.softmax
scaled_dot_product_attention = _att.scaled_dot_product_attention
causal_mask = _att.causal_mask

np.random.seed(0)


def gelu(x):
    """活性化関数 GELU（Transformerで定番）。ReLUの滑らかな版。"""
    return 0.5 * x * (1 + np.tanh(np.sqrt(2 / np.pi) * (x + 0.044715 * x ** 3)))


def layer_norm(x, gamma, beta, eps=1e-5):
    """LayerNorm: 各位置のベクトルを平均0・分散1に整える。"""
    mu = x.mean(axis=-1, keepdims=True)
    var = x.var(axis=-1, keepdims=True)
    return gamma * (x - mu) / np.sqrt(var + eps) + beta


class TransformerNumpy:
    """ランダム初期化のGPT風Transformer（順伝播のデモ用）。

    04 の PyTorch 版 (model.py の GPT) と同じ構造:
    - 位置埋め込みは学習可能な Embedding（ランダム初期化）
    - Pre-LN 方式（LayerNorm → Attention/FF → 残差接続）
    """

    def __init__(self, vocab_size, d_model=32, n_heads=4, n_layers=2, d_ff=128, block_size=64):
        self.d_model = d_model
        self.n_heads = n_heads
        self.n_layers = n_layers
        self.block_size = block_size

        rng = np.random.default_rng(0)
        scale = 0.02
        self.tok_emb = rng.normal(0, scale, (vocab_size, d_model))
        self.pos_emb = rng.normal(0, scale, (block_size, d_model))

        self.layers = []
        for _ in range(n_layers):
            self.layers.append({
                "ln1_g": np.ones(d_model),  "ln1_b": np.zeros(d_model),
                "Wq": rng.normal(0, scale, (d_model, d_model)),
                "Wk": rng.normal(0, scale, (d_model, d_model)),
                "Wv": rng.normal(0, scale, (d_model, d_model)),
                "Wo": rng.normal(0, scale, (d_model, d_model)),
                "ln2_g": np.ones(d_model), "ln2_b": np.zeros(d_model),
                "W1": rng.normal(0, scale, (d_model, d_ff)), "b1": np.zeros(d_ff),
                "W2": rng.normal(0, scale, (d_ff, d_model)), "b2": np.zeros(d_model),
            })
        self.lnf_g = np.ones(d_model)
        self.lnf_b = np.zeros(d_model)
        self.head = rng.normal(0, scale, (d_model, vocab_size))

    def _mha(self, X, p, mask):
        T, d = X.shape
        d_head = d // self.n_heads
        Q, K, V = X @ p["Wq"], X @ p["Wk"], X @ p["Wv"]
        heads = []
        for h in range(self.n_heads):
            s = slice(h * d_head, (h + 1) * d_head)
            o, _ = scaled_dot_product_attention(Q[:, s], K[:, s], V[:, s], mask)
            heads.append(o)
        return np.concatenate(heads, axis=-1) @ p["Wo"]

    def forward(self, ids):
        """文字IDの列 -> 各位置での次文字logits。"""
        T = len(ids)
        mask = causal_mask(T)

        x = self.tok_emb[ids] + self.pos_emb[:T]

        for p in self.layers:
            a = self._mha(layer_norm(x, p["ln1_g"], p["ln1_b"]), p, mask)
            x = x + a
            h = layer_norm(x, p["ln2_g"], p["ln2_b"])
            h = gelu(h @ p["W1"] + p["b1"]) @ p["W2"] + p["b2"]
            x = x + h

        x = layer_norm(x, self.lnf_g, self.lnf_b)
        logits = x @ self.head
        return logits


if __name__ == "__main__":
    from importlib import import_module
    tok_mod = import_module("01_tokenizer")
    text = tok_mod.load_text()
    tok = tok_mod.CharTokenizer(text)

    model = TransformerNumpy(vocab_size=tok.vocab_size)

    prompt = "メロスは"
    ids = tok.encode(prompt)
    logits = model.forward(ids)

    np.set_printoptions(precision=2, suppress=True)
    print("=== GPT風Transformerの順伝播（NumPy・未学習）===")
    print(f"語彙サイズ: {tok.vocab_size},  層数: {model.n_layers},  次元: {model.d_model}")
    print(f"入力 '{prompt}' -> ID {ids}")
    print(f"出力 logits の形: {logits.shape}  = (系列長, 語彙サイズ)")
    print()

    last = softmax(logits[-1])
    top5 = np.argsort(last)[::-1][:5]
    print(f"'{prompt}' の次に来る文字の予測 上位5（未学習なのでデタラメ）:")
    for i in top5:
        print(f"   '{tok.itos[i]}'  確率 {last[i]:.3f}")
    print()
    print("【ポイント】")
    print(" - 形(shape)の流れを追うのが理解の近道:")
    print("   ID列 -> 埋め込み(T,d) -> ブロック×N -> logits(T,語彙)")
    print(" - いまは重みがランダムなので予測はデタラメ。")
    print("   次の 04 で PyTorch を使い、実際に『学習』させると意味のある予測になる。")
