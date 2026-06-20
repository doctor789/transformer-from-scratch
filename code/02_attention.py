"""
02_attention.py  ―― Self-Attention をNumPyで一から実装
=======================================================

【このファイルで学ぶこと】Transformer の心臓部 "Self-Attention"
 1. Query(Q) / Key(K) / Value(V) とは何か
 2. Attention(Q,K,V) = softmax(Q K^T / sqrt(d)) V  という式の意味
 3. 「因果マスク(causal mask)」= 未来の単語を見ないようにする仕組み
 4. Multi-Head Attention(複数の視点で見る)

数式だけ追っても腑に落ちません。ここでは実際に数字を流して、
"注意の重み(attention weights)" がどう計算されるかを目で見ます。

実行:
    python 02_attention.py
"""

import numpy as np

np.random.seed(0)


def softmax(x, axis=-1):
    """行ごとに合計が1になるよう正規化する関数。

    softmax(x)_i = exp(x_i) / Σ_j exp(x_j)
    数値安定化のため、最大値を引いてから exp する（オーバーフロー防止）。
    """
    x = x - np.max(x, axis=axis, keepdims=True)
    e = np.exp(x)
    return e / np.sum(e, axis=axis, keepdims=True)


def scaled_dot_product_attention(Q, K, V, mask=None):
    """Attention の本体。

    引数の形 (T=系列長, d=次元):
        Q: (T, d)   各位置が「何を探しているか」
        K: (T, d)   各位置が「自分は何者か」を表す見出し
        V: (T, d)   各位置が「実際に渡す中身」
    戻り値:
        out:     (T, d)   各位置の新しい表現
        weights: (T, T)   注意の重み（誰が誰にどれだけ注目したか）
    """
    d = Q.shape[-1]
    scores = Q @ K.T / np.sqrt(d)
    if mask is not None:
        scores = np.where(mask, -1e9, scores)
    weights = softmax(scores, axis=-1)
    out = weights @ V
    return out, weights


def causal_mask(T):
    """未来を隠すマスクを作る。mask[i,j]=True なら位置i は位置j を見れない。"""
    return np.triu(np.ones((T, T), dtype=bool), k=1)


def multi_head_attention(X, n_heads, Wq, Wk, Wv, Wo, mask=None):
    """Multi-Head Attention。

    次元を n_heads 個に分割し、それぞれ別々にAttentionして結合する
    → 複数の観点を同時に扱える。
    """
    T, d_model = X.shape
    d_head = d_model // n_heads
    Q, K, V = X @ Wq, X @ Wk, X @ Wv

    heads = []
    all_weights = []
    for h in range(n_heads):
        s = slice(h * d_head, (h + 1) * d_head)
        out_h, w_h = scaled_dot_product_attention(Q[:, s], K[:, s], V[:, s], mask)
        heads.append(out_h)
        all_weights.append(w_h)

    concat = np.concatenate(heads, axis=-1)
    out = concat @ Wo
    return out, all_weights


if __name__ == "__main__":
    T, d_model = 4, 8
    X = np.random.randn(T, d_model)

    print("=== 1. 単一ヘッドのSelf-Attention（因果マスクあり）===")
    out, w = scaled_dot_product_attention(X, X, X, mask=causal_mask(T))
    np.set_printoptions(precision=2, suppress=True)
    print("注意の重み weights (行=注目する側, 列=注目される側):")
    print(w)
    print()
    print("【読み方】")
    print(" - 各行の合計は必ず 1.0 になっている")
    print(" - 右上(未来)が 0 になっている = 未来を見ていない(因果マスクの効果)")
    print(" - 1行目は自分(位置0)しか見られないので weights[0,0]=1.0")
    print()

    print("=== 2. Multi-Head Attention（4ヘッド）===")
    n_heads = 4
    Wq = np.random.randn(d_model, d_model) * 0.1
    Wk = np.random.randn(d_model, d_model) * 0.1
    Wv = np.random.randn(d_model, d_model) * 0.1
    Wo = np.random.randn(d_model, d_model) * 0.1
    out, all_w = multi_head_attention(X, n_heads, Wq, Wk, Wv, Wo, mask=causal_mask(T))
    print(f"入力 X の形  : {X.shape}")
    print(f"出力 out の形: {out.shape}  (入力と同じ形に戻る点が重要)")
    print(f"ヘッド数     : {n_heads}, 各ヘッドの次元: {d_model // n_heads}")
    print("→ ヘッドごとに違う注意パターンを持てる（観点を分担している）")
