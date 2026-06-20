# -*- coding: utf-8 -*-
"""
app.py ―― 自作GPT 太宰治ジェネレータ（Hugging Face Space / Gradio）
====================================================================
06 で学習した model_dazai.pt を読み込み、書き出しの続きを生成する体験デモ。
視聴者がブラウザだけで「次の1文字予測で文章が作られる」のを体験できる。

Space に置くときは、このフォルダに code/model.py と code/model_dazai.pt を一緒に入れる
（README 参照）。ローカルでは ../code から自動で探す。
    pip install -r requirements.txt
    python app.py
"""
import os
import sys

import torch
import gradio as gr

HERE = os.path.dirname(os.path.abspath(__file__))
for _cand in (HERE, os.path.join(HERE, "..", "code")):
    if os.path.exists(os.path.join(_cand, "model.py")):
        sys.path.insert(0, _cand)
        break
from model import GPT

CKPT = None
for _cand in (os.path.join(HERE, "model_dazai.pt"),
              os.path.join(HERE, "..", "code", "model_dazai.pt")):
    if os.path.exists(_cand):
        CKPT = _cand
        break
if CKPT is None:
    raise SystemExit("model_dazai.pt が見つかりません。code/ で 06_generation.py を実行して作成してください。")

ck = torch.load(CKPT, map_location="cpu", weights_only=False)
chars = ck["chars"]
stoi = {c: i for i, c in enumerate(chars)}
itos = {i: c for i, c in enumerate(chars)}
# 06_generation.py と同じハイパーパラメータ
model = GPT(vocab_size=len(chars), block_size=128, d_model=192, n_heads=6,
            n_layers=4, d_ff=768, dropout=0.0)
model.load_state_dict(ck["model"])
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
