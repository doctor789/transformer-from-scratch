# -*- coding: utf-8 -*-
"""
make_narrator_image.py ―― 右下ナレーターの円形アバター画像を作る
==================================================================
好きな正方形に近いポートレート写真を、白＋ティールの縁取り付き円形PNG
（audio/_narrator.png）に加工する。build_slides.py がこれを音声クリップの
アイコン（＝ナレーター）として各スライド右下に配置する。

    python make_narrator_image.py [入力画像パス]
        入力を省略すると、AI生成の顔(thispersondoesnotexist.com)を1枚取得して使う。
        （実在しない人物なので肖像権・ライセンスの心配がない）
"""
import os
import sys
import urllib.request

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "audio", "_narrator.png")
SZ = 512


def load_source(arg):
    if arg and os.path.exists(arg):
        return Image.open(arg).convert("RGB")
    ua = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    req = urllib.request.Request("https://thispersondoesnotexist.com/", headers=ua)
    tmp = os.path.join(HERE, "_narrator_src.jpg")
    with open(tmp, "wb") as f:
        f.write(urllib.request.urlopen(req, timeout=30).read())
    print("AI生成の顔を取得:", os.path.basename(tmp))
    return Image.open(tmp).convert("RGB")


def main():
    os.makedirs(os.path.join(HERE, "audio"), exist_ok=True)
    im = load_source(sys.argv[1] if len(sys.argv) > 1 else None)
    w, h = im.size
    side = min(w, h)
    # 中央やや上をトリミングして正方形に
    left = (w - side) // 2
    top = max(0, int((h - side) * 0.35))
    im = im.crop((left, top, left + side, top + side)).resize((SZ, SZ), Image.LANCZOS)

    mask = Image.new("L", (SZ, SZ), 0)
    ImageDraw.Draw(mask).ellipse((8, 8, SZ - 8, SZ - 8), fill=255)
    out = Image.new("RGBA", (SZ, SZ), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    dr = ImageDraw.Draw(out)
    dr.ellipse((8, 8, SZ - 8, SZ - 8), outline=(255, 255, 255, 255), width=16)
    dr.ellipse((3, 3, SZ - 3, SZ - 3), outline=(14, 159, 142, 255), width=9)
    out.save(OUT)
    print("保存:", os.path.relpath(OUT, HERE))


if __name__ == "__main__":
    main()
