# -*- coding: utf-8 -*-
"""
gen_audio_voicevox.py ―― VOICEVOX でナレーション音声(WAV)を作る（商用利用OK・要クレジット）
=================================================================================
公開動画用に、edge-tts の代わりに VOICEVOX（ローカルエンジン）で音声を生成する。
VOICEVOX アプリ/エンジンを起動して http://127.0.0.1:50021 で待ち受けさせてから実行する。

    1) VOICEVOX を入手・起動:  https://voicevox.hiroshiba.jp/
    2) 話者IDを確認:           python gen_audio_voicevox.py --list
    3) 生成:                    python gen_audio_voicevox.py
                                VOICEVOX_SPEAKER=2 python gen_audio_voicevox.py   # 話者を変更

出力: audio/slide00.wav 〜 slide18.wav（同名の .mp3 は削除して wav を優先させる）
生成後は  python build_slides.py  で音声版・動画用を作り直す。
★公開時は「VOICEVOX:話者名」のクレジット表記が必要です（VOICEVOX利用規約）。
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

ENGINE = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
SPEAKER = int(os.environ.get("VOICEVOX_SPEAKER", "3"))   # 例: 3=ずんだもん(ノーマル)
HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(HERE, "audio")


def _post(path, data=None, ctype=None):
    req = urllib.request.Request(ENGINE + path, data=data, method="POST")
    if ctype:
        req.add_header("Content-Type", ctype)
    return urllib.request.urlopen(req, timeout=120).read()


def list_speakers():
    raw = urllib.request.urlopen(ENGINE + "/speakers", timeout=30).read()
    for sp in json.loads(raw):
        for st in sp["styles"]:
            print(f'  id={st["id"]:>3}  {sp["name"]} / {st["name"]}')


def synth(text):
    query = _post(f"/audio_query?speaker={SPEAKER}&text=" + urllib.parse.quote(text))
    return _post(f"/synthesis?speaker={SPEAKER}", data=query, ctype="application/json")


def main():
    os.makedirs(AUDIO, exist_ok=True)
    try:
        urllib.request.urlopen(ENGINE + "/version", timeout=5)
    except Exception:
        print(f"VOICEVOX エンジンに接続できません（{ENGINE}）。")
        print("VOICEVOX アプリ/エンジンを起動してから再実行してください: https://voicevox.hiroshiba.jp/")
        sys.exit(1)

    if "--list" in sys.argv:
        list_speakers()
        return

    with open(os.path.join(HERE, "narration.json"), encoding="utf-8") as f:
        scripts = json.load(f)
    print(f"VOICEVOX speaker={SPEAKER}  slides={len(scripts)}")
    for i, text in enumerate(scripts):
        wav = synth(text)
        with open(os.path.join(AUDIO, f"slide{i:02d}.wav"), "wb") as f:
            f.write(wav)
        mp3 = os.path.join(AUDIO, f"slide{i:02d}.mp3")
        if os.path.exists(mp3):
            os.remove(mp3)        # wav を使わせる（build は mp3 を優先するため）
        print(f"  slide{i:02d}.wav  {len(wav)//1024} KB")
    print("完了。  python build_slides.py  で音声版・動画用を作り直してください。")
    print("★公開時は『VOICEVOX:話者名』のクレジットを忘れずに。")


if __name__ == "__main__":
    main()
