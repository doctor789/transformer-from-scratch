# -*- coding: utf-8 -*-
"""
app.py ―― 自作GPT 太宰治ジェネレータ（Hugging Face Space / Gradio）
====================================================================
06で学習した model_dazai.pt で、書き出しの続きを生成する体験デモ。
model.py と model_dazai.pt は、ローカルに無ければ GitHub の公開リポジトリから
自動ダウンロードする。だから Space には app.py と requirements.txt を置くだけでよい。

    pip install -r requirements.txt
    python app.py
"""
import os
import sys
import urllib.request

import torch
import gradio as gr

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = "https://raw.githubusercontent.com/doctor789/transformer-from-scratch/main/code"


def ensure(name):
    """ローカル(app/ か ../code/)にあればそれを、無ければGitHubから取得して返す。"""
    for cand in (os.path.join(HERE, name), os.path.join(HERE, "..", "code", name)):
        if os.path.exists(cand):
            return cand
    dst = os.path.join(HERE, name)
    print(f"downloading {name} from GitHub ...")
    urllib.request.urlretrieve(f"{RAW}/{name}", dst)
    return dst


# GPTクラス（model.py）と学習済み重み（model_dazai.pt）を用意
model_py = ensure("model.py")
sys.path.insert(0, os.path.dirname(os.path.abspath(model_py)))
from model import GPT

ckpt = torch.load(ensure("model_dazai.pt"), map_location="cpu", weights_only=False)
chars = ckpt["chars"]
stoi = {c: i for i, c in enumerate(chars)}
itos = {i: c for i, c in enumerate(chars)}
# 06_generation.py と同じハイパーパラメータ
model = GPT(vocab_size=len(chars), block_size=128, d_model=192, n_heads=6,
            n_layers=4, d_ff=768, dropout=0.0)
model.load_state_dict(ckpt["model"])
model.eval()


@torch.no_grad()
def generate(seed, length, temperature):
    seed = (seed or "メロスは").strip()
    ids = [stoi[c] for c in seed if c in stoi] or [0]
    idx = torch.tensor([ids], dtype=torch.long)
    out = model.generate(idx, int(length), float(temperature))[0].tolist()
    return "".join(itos[i] for i in out)


demo = gr.Interface(
    fn=generate,
    inputs=[
        gr.Textbox(value="メロスは", label="書き出し（この続きをAIが書きます）"),
        gr.Slider(40, 400, value=160, step=10, label="生成する文字数"),
        gr.Slider(0.3, 1.5, value=0.8, step=0.1, label="temperature（高いほど大胆）"),
    ],
    outputs=gr.Textbox(label="生成された文章", lines=8),
    title="自作GPTで太宰治風の文章を生成",
    description=("文字レベルの小さなGPT（約140万パラメータ）を太宰治作品で学習したモデルです。"
                 "暗記ではなく『次の1文字予測』を繰り返して文章を作ります。"
                 "教材『Transformerを一から作る』のフィナーレ体験版。"),
    examples=[["メロスは", 160, 0.8], ["その夜、", 160, 0.7], ["私は", 160, 0.9]],
)

if __name__ == "__main__":
    demo.launch()
