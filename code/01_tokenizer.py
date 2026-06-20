"""
01_tokenizer.py  ―― 文字レベル・トークナイザ
=================================================

【このファイルで学ぶこと】
 - 「トークン化(tokenization)」とは何か
 - 文字レベルLM(言語モデル)では、文章を 1 文字 = 1 トークン に分解する
 - 文字 <-> 整数ID の相互変換テーブル (stoi / itos) の作り方

言語モデルはテキストをそのまま扱えません。必ず「整数の列」に変換します。
    "メロス" -> [35, 100, 72]   (encode)
    [35, 100, 72] -> "メロス"   (decode)
この対応表を作るのがトークナイザの仕事です。

実行:
    python 01_tokenizer.py
"""

from pathlib import Path


class CharTokenizer:
    """文字レベルのトークナイザ。

    語彙(vocabulary)= コーパスに出てくる「ユニークな文字の集合」。
    例) "ねこねこ" -> 語彙は {"ね", "こ"} の 2 種類。
    """

    def __init__(self, text: str):
        chars = sorted(set(text))
        self.vocab = chars
        self.vocab_size = len(chars)
        self.stoi = {ch: i for i, ch in enumerate(chars)}
        self.itos = {i: ch for i, ch in enumerate(chars)}

    def encode(self, s: str) -> list[int]:
        """文字列 -> 整数IDのリスト"""
        return [self.stoi[ch] for ch in s]

    def decode(self, ids: list[int]) -> str:
        """整数IDのリスト -> 文字列"""
        return "".join(self.itos[i] for i in ids)


def load_text(name: str = "aozora_melos.txt") -> str:
    """data/ フォルダからコーパスを読み込むヘルパ。"""
    data_path = Path(__file__).resolve().parent.parent / "data" / name
    return data_path.read_text(encoding="utf-8")


if __name__ == "__main__":
    text = load_text()
    tok = CharTokenizer(text)

    print("=== 文字レベル・トークナイザ ===")
    print(f"コーパス: 走れメロス（太宰治）")
    print(f"総文字数 : {len(text):,}")
    print(f"語彙サイズ(ユニーク文字数): {tok.vocab_size}")
    print(f"語彙の一部: {tok.vocab[:20]} ...")
    print()

    sample = "メロスは激怒した"
    ids = tok.encode(sample)
    print(f"encode('{sample}') = {ids}")
    print(f"decode({ids}) = '{tok.decode(ids)}'")
    print()
    print("【ポイント】")
    print(" - encode してから decode すると元に戻る（往復で情報が失われない）")
    print(" - 語彙にない文字を encode しようとすると KeyError になる")
    print(f" - 漢字・かな・記号すべてが 1 文字 = 1 トークン（語彙 {tok.vocab_size} 種類）")
