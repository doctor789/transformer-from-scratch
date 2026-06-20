# -*- coding: utf-8 -*-
"""
make_video.py ―― スライド＋ナレーション音声から動画(MP4)を作る（ヘッドレス）
==================================================================================
LibreOffice(headless) でスライドを画像化し、右下にナレーター写真を重ね、
各スライドに対応する音声(audio/slideNN.mp3|wav)を ffmpeg で合成してMP4にする。
PowerPoint不要・デスクトップ非対話でも動く。

必要ツール:  LibreOffice / ffmpeg / pip install pymupdf pillow mutagen
    python make_video.py            # -> Transformer入門.mp4 (1920x1080)

音声をVOICEVOX等に差し替えたら build_slides.py を再実行 → 本スクリプトを再実行で最終版。
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

import fitz  # pymupdf
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(HERE, "audio")
DECK = os.path.join(HERE, "Transformer入門_コード解説版.pptx")   # 音声なしの綺麗な版を画像化
PORTRAIT = os.path.join(AUDIO, "_narrator.png")
OUT = os.path.join(HERE, "Transformer入門.mp4")
W, H, PPI, FPS = 1920, 1080, 144.0, 30


def find_tool(names, extra_globs):
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    for g in extra_globs:
        hits = glob.glob(g, recursive=True)
        if hits:
            return hits[0]
    return None


def px(inch):
    return int(round(inch * PPI))


def overlay_narrator(img):
    """1920x1080 のスライド画像に、右下のナレーター写真＋話し中バッジを重ねる。"""
    if os.path.exists(PORTRAIT):
        d = px(0.95)
        face = Image.open(PORTRAIT).convert("RGBA").resize((d, d), Image.LANCZOS)
        img.paste(face, (px(12.27), px(6.33)), face)
    dr = ImageDraw.Draw(img)
    dr.rounded_rectangle([px(12.84), px(6.99), px(12.84 + 0.45), px(6.99 + 0.24)],
                         radius=px(0.12), fill=(14, 159, 142), outline=(255, 255, 255), width=2)
    for bx, by, bh in ((12.96, 7.06, 0.10), (13.03, 7.02, 0.18), (13.10, 7.07, 0.08)):
        dr.rounded_rectangle([px(bx), px(by), px(bx + 0.035), px(by + bh)], radius=2,
                             fill=(255, 255, 255))
    return img


def audio_len(path):
    if path.lower().endswith(".wav"):
        import wave
        with wave.open(path) as w:
            return w.getnframes() / float(w.getframerate())
    from mutagen.mp3 import MP3
    return float(MP3(path).info.length)


def main():
    soffice = find_tool(
        ["soffice", "soffice.exe"],
        [r"C:\Program Files\LibreOffice\program\soffice.exe",
         r"C:\Program Files (x86)\LibreOffice\program\soffice.exe"])
    ffmpeg = find_tool(
        ["ffmpeg", "ffmpeg.exe"],
        [os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Links\ffmpeg.exe"),
         os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\**\bin\ffmpeg.exe")])
    if not soffice:
        sys.exit("LibreOffice(soffice) が見つかりません。インストールしてください。")
    if not ffmpeg:
        sys.exit("ffmpeg が見つかりません。インストールしてください。")
    if not os.path.exists(DECK):
        sys.exit(f"スライドがありません: {DECK}（先に build_slides.py を実行）")

    work = tempfile.mkdtemp(prefix="tfvid_")
    deck_tmp = os.path.join(work, "deck.pptx")
    shutil.copy(DECK, deck_tmp)

    print("1/4 スライドをPDF化（LibreOffice headless）...")
    profile = "file:///" + os.path.join(work, "lo_profile").replace("\\", "/")
    subprocess.run([soffice, "-env:UserInstallation=" + profile, "--headless",
                    "--convert-to", "pdf", "--outdir", work, deck_tmp],
                   check=True, timeout=300)
    pdf = os.path.join(work, "deck.pdf")

    print("2/4 各スライドを画像化＋ナレーター合成...")
    doc = fitz.open(pdf)
    frames = []
    zoom = W / (13.333 * 72)
    for i, page in enumerate(doc):
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        if img.size != (W, H):
            img = img.resize((W, H), Image.LANCZOS)
        overlay_narrator(img)
        fp = os.path.join(work, f"frame{i:02d}.png")
        img.save(fp)
        frames.append(fp)
    doc.close()

    print("3/4 各スライドに音声を合成...")
    segs = []
    for i, fp in enumerate(frames):
        a = None
        for ext in ("mp3", "wav"):
            cand = os.path.join(AUDIO, f"slide{i:02d}.{ext}")
            if os.path.exists(cand):
                a = cand
                break
        dur = (audio_len(a) + 0.6) if a else 4.0
        seg = os.path.join(work, f"seg{i:02d}.mp4")
        cmd = [ffmpeg, "-y", "-loop", "1", "-framerate", str(FPS), "-i", fp]
        if a:
            cmd += ["-i", a, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-t", f"{dur:.3f}", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", seg]
        else:
            cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-t", f"{dur:.3f}", "-an", seg]
        subprocess.run(cmd, check=True, capture_output=True)
        segs.append(seg)
        print(f"  slide{i:02d}  {dur:.1f}s")

    print("4/4 連結してMP4出力...")
    listf = os.path.join(work, "list.txt")
    with open(listf, "w", encoding="utf-8") as f:
        for s in segs:
            f.write(f"file '{s.replace(os.sep, '/')}'\n")
    if os.path.exists(OUT):
        try:
            os.remove(OUT)
        except Exception:
            pass
    subprocess.run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", listf,
                    "-c", "copy", OUT], check=True, capture_output=True)
    shutil.rmtree(work, ignore_errors=True)

    if os.path.exists(OUT) and os.path.getsize(OUT) > 100000:
        print(f"完成: {OUT}  {os.path.getsize(OUT)/1024/1024:.1f} MB")
    else:
        print("MP4生成に失敗しました。")


if __name__ == "__main__":
    main()
