"""対話テスト用の一時スクリプト"""
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
os.environ.setdefault('MAX_ITERS', '2000')
os.environ.setdefault('EVAL_EVERY', '500')
from pathlib import Path
import torch
import torch.nn.functional as F
torch.manual_seed(0)
torch.set_num_threads(min(4, torch.get_num_threads()))
from model import GPT

USER, BOT, END = "▶", "◀", "■"
BLOCK_SIZE, D_MODEL, N_HEADS, N_LAYERS, D_FF = 48, 96, 4, 3, 384
DEVICE = "cpu"

text = (Path(__file__).resolve().parent.parent / "data" / "corpus_chat.txt").read_text(encoding="utf-8")
chars = sorted(set(text))
stoi = {c: i for i, c in enumerate(chars)}
itos = {i: c for i, c in enumerate(chars)}
data = torch.tensor([stoi[c] for c in text], dtype=torch.long)

model = GPT(len(chars), BLOCK_SIZE, D_MODEL, N_HEADS, N_LAYERS, D_FF, dropout=0.1).to(DEVICE)
optimizer = torch.optim.AdamW(model.parameters(), lr=3e-3)
print("=== 学習中 ===")
for it in range(2001):
    ix = torch.randint(len(data) - BLOCK_SIZE - 1, (32,))
    x = torch.stack([data[i:i + BLOCK_SIZE] for i in ix])
    y = torch.stack([data[i + 1:i + 1 + BLOCK_SIZE] for i in ix])
    _, loss = model(x, y)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    if it % 500 == 0:
        print(f"  step {it} | loss {loss.item():.4f}")

@torch.no_grad()
def reply(user_text):
    prompt = USER + "".join(c for c in user_text if c in stoi) + BOT
    ids = [stoi[c] for c in prompt]
    idx = torch.tensor([ids], dtype=torch.long, device=DEVICE)
    out = []
    for _ in range(120):
        logits, _ = model(idx[:, -BLOCK_SIZE:])
        logits = logits[:, -1, :] / 0.7
        probs = F.softmax(logits, dim=-1)
        nid = torch.multinomial(probs, num_samples=1)
        ch = itos[nid.item()]
        if ch in (END, USER):
            break
        idx = torch.cat([idx, nid], dim=1)
        if ch == BOT:
            continue
        out.append(ch)
    return "".join(out).strip()

print("\n=== カスタム対話テスト ===")
questions = ["あなたはだれ", "すきなたべものは", "にほんごをおしえて", "おはよう", "たすけて"]
for q in questions:
    print(f"\n  あなた: {q}")
    print(f"  AI : {reply(q)}")
