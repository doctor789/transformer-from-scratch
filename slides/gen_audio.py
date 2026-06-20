# -*- coding: utf-8 -*-
"""
gen_audio.py ―― ナレーション音声(MP3)とスピーカーアイコンを生成
================================================================
narration.json（19枚ぶんの読み上げ文）を edge-tts で MP3 にする。
出力: audio/slide00.mp3 ... audio/slide18.mp3, audio/_speaker.png

    pip install edge-tts pillow
    python gen_audio.py
"""
import asyncio
import json
import os

import edge_tts

VOICE = os.environ.get("TTS_VOICE", "ja-JP-NanamiNeural")  # 高音質オンライン音声
RATE = os.environ.get("TTS_RATE", "-5%")
HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(HERE, "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)


async def synth(text, path, retries=3):
    last = None
    for _ in range(retries):
        try:
            await edge_tts.Communicate(text, VOICE, rate=RATE).save(path)
            return os.path.getsize(path)
        except Exception as e:  # ネットワーク等の一時失敗を再試行
            last = e
            await asyncio.sleep(1.5)
    raise last


async def main():
    with open(os.path.join(HERE, "narration.json"), encoding="utf-8") as f:
        scripts = json.load(f)
    print(f"voice={VOICE} rate={RATE}  slides={len(scripts)}")
    total = 0
    for i, text in enumerate(scripts):
        path = os.path.join(AUDIO_DIR, f"slide{i:02d}.mp3")
        sz = await synth(text, path)
        total += sz
        print(f"  slide{i:02d}.mp3  {sz:6d} bytes  {text[:22]}…")
    print(f"完了: {len(scripts)}本  合計 {total/1024:.0f} KB")


if __name__ == "__main__":
    asyncio.run(main())
