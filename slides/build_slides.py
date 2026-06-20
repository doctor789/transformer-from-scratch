# -*- coding: utf-8 -*-
"""
build_slides.py ―― Transformer入門スライド生成（python-pptx 版）
==================================================================
build_slides.js（pptxgenjs版）と同じデザインを Python で再現し、さらに
各モジュール（01〜07）の「コード解説＋実行結果」スライドを追加した拡張版。

Node.js が無い環境でも生成できるようにするための Python ポート。
    pip install python-pptx
    python build_slides.py        # -> Transformer入門_コード解説版.pptx

スライド構成（全19枚）:
   0 タイトル / 1 コース全体像
   2 言語モデル(01)          3 トークン化と埋め込み(01)
  [C1 コード解説:01]
   4 Self-Attention(02)
  [C2 コード解説:02]
   5 Transformer全体像(03)
  [C3 コード解説:03]
   6 学習+過学習(04)         7 文章生成+temperature(04)
  [C4 コード解説:04]
   8 Attentionの本質(05)
  [C5 コード解説:05]
   9 本格文章生成(06)
  [C6 コード解説:06]
  10 ChatGPT風(07)
  [C7 コード解説:07]
  11 まとめ
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml

# ---------- パレット ----------
DARK   = "12224A"
DARK2  = "1B3263"
BLUE   = "1C7293"
TEAL   = "0E9F8E"
MINT   = "37D2B8"
LIGHT  = "F3F6FB"
CARD   = "FFFFFF"
INK    = "1E2A44"
MUTED  = "5B6B86"
WHITE  = "FFFFFF"
CODEBG = "0E1A38"

HF = "Meiryo"
BF = "Meiryo"
MONO = "Consolas"

A_NS = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'

ALIGN = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}
ANCHOR = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


# ---------- 低レベルヘルパ ----------
def new_slide(bg=None):
    s = prs.slides.add_slide(BLANK)
    if bg:
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = RGBColor.from_string(bg)
    return s


def _strip_style(shape):
    """テーマ由来の自動スタイル（影・枠線）を除去してフラットにする。"""
    el = shape._element
    style = el.find(qn("p:style"))
    if style is not None:
        el.remove(style)


def _set_fill_alpha(shape, opaque_pct):
    """塗りに透明度を付ける。opaque_pct=不透明度%（例 65 = 35%透明）。"""
    spPr = shape._element.spPr
    solid = spPr.find(qn("a:solidFill"))
    srgb = solid.find(qn("a:srgbClr"))
    srgb.append(parse_xml(f'<a:alpha {A_NS} val="{int(opaque_pct*1000)}"/>'))


def add_shadow(shape):
    """カード用のやわらかい外側シャドウ。"""
    spPr = shape._element.spPr
    spPr.append(parse_xml(
        f'<a:effectLst {A_NS}><a:outerShdw blurRad="114300" dist="38100" '
        f'dir="5400000" rotWithShape="0"><a:srgbClr val="0B1733">'
        f'<a:alpha val="18000"/></a:srgbClr></a:outerShdw></a:effectLst>'))


def shape(slide, kind, x, y, w, h, fill=None, line=None, line_w=1.0,
          radius=None, alpha=None, shadow=False):
    shp = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    _strip_style(shp)
    if radius is not None:  # 角丸量（インチ）→ adjustment 比率
        try:
            shp.adjustments[0] = min(0.5, radius / min(w, h))
        except Exception:
            pass
    if fill is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = RGBColor.from_string(fill)
        if alpha is not None:
            _set_fill_alpha(shp, alpha)
    else:
        shp.fill.background()
    if line is not None:
        shp.line.color.rgb = RGBColor.from_string(line)
        shp.line.width = Pt(line_w)
    else:
        shp.line.fill.background()
    if shadow:
        add_shadow(shp)
    return shp


def rrect(slide, x, y, w, h, **kw):
    return shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, **kw)


def rect(slide, x, y, w, h, **kw):
    return shape(slide, MSO_SHAPE.RECTANGLE, x, y, w, h, **kw)


def oval(slide, x, y, w, h, **kw):
    return shape(slide, MSO_SHAPE.OVAL, x, y, w, h, **kw)


def line(slide, x, y, w, h, color, width):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                                   Inches(x), Inches(y), Inches(x + w), Inches(y + h))
    c.line.color.rgb = RGBColor.from_string(color)
    c.line.width = Pt(width)
    return c


def _set_font(run, name):
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = parse_xml(f'<{tag} {A_NS} typeface="{name}"/>')
            rPr.append(el)
        else:
            el.set("typeface", name)


def _set_char_spacing(run, pts):
    run._r.get_or_add_rPr().set("spc", str(int(pts * 100)))


def text(slide, x, y, w, h, content, *, font=BF, size=14, color=INK, bold=False,
         italic=False, align="left", valign="top", margin0=True,
         line_spacing=None, char_spacing=None, wrap=True):
    """テキストボックス。content は文字列、または run 辞書のリスト。

    run 辞書キー: text, font, size, color, bold, italic, breakLine, char_spacing
    breakLine=True の run の直後で改行（pptxgenjs と同じ挙動）。
    """
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.auto_size = None
    if margin0:
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = ANCHOR[valign]

    runs = [{"text": content}] if isinstance(content, str) else content

    def new_para(first=False):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        p.alignment = ALIGN[align]
        if line_spacing:
            p.line_spacing = line_spacing
        return p

    para = new_para(first=True)
    n = len(runs)
    for i, d in enumerate(runs):
        r = para.add_run()
        r.text = d.get("text", "")
        r.font.size = Pt(d.get("size", size))
        r.font.bold = d.get("bold", bold)
        r.font.italic = d.get("italic", italic)
        r.font.color.rgb = RGBColor.from_string(d.get("color", color))
        _set_font(r, d.get("font", font))
        cs = d.get("char_spacing", char_spacing)
        if cs is not None:
            _set_char_spacing(r, cs)
        if d.get("breakLine") and i < n - 1:
            para = new_para()
    return tb


# ---------- 共通パーツ ----------
def header(slide, num, title, sub=None):
    oval(slide, 0.6, 0.5, 0.62, 0.62, fill=TEAL)
    text(slide, 0.6, 0.5, 0.62, 0.62, num, font=HF, size=22, bold=True,
         color=WHITE, align="center", valign="middle")
    text(slide, 1.4, 0.46, 11.3, 0.6, title, font=HF, size=28, bold=True,
         color=INK, valign="middle")
    if sub:
        text(slide, 1.42, 1.04, 11.3, 0.4, sub, font=BF, size=13, color=MUTED)


def card(slide, x, y, w, h, fill=CARD):
    return rrect(slide, x, y, w, h, radius=0.1, fill=fill, line="E3E9F2",
                 line_w=1, shadow=True)


# ============================================================
# 0. タイトルスライド
# ============================================================
def slide_title():
    s = new_slide(DARK)
    oval(s, 9.6, -1.6, 5.5, 5.5, fill=DARK2)
    oval(s, 10.5, -0.7, 3.7, 3.7, fill=BLUE, alpha=65)
    oval(s, 11.2, 0.0, 2.3, 2.3, fill=TEAL, alpha=80)
    text(s, 0.9, 1.6, 8, 0.4, "大学教材 ｜ 学部中級", font=BF, size=15,
         color=MINT, char_spacing=2)
    text(s, 0.85, 2.1, 11, 1.2, "Transformer を一から作る", font=HF, size=50,
         bold=True, color=WHITE)
    text(s, 0.9, 3.35, 11, 0.7, "文字レベル言語モデルで学ぶ深層学習",
         font=HF, size=26, color="CFE0F0")
    line(s, 0.95, 4.35, 3.4, 0, MINT, 3)
    text(s, 0.95, 4.6, 11.5, 0.5, [
        {"text": "数式  ", "color": MINT, "bold": True},
        {"text": "→  NumPyで実装  →  PyTorchで学習  →  文章生成  ", "color": "CFE0F0"},
        {"text": "→  ChatGPT風に対話！", "color": MINT, "bold": True},
    ], font=BF, size=18)
    text(s, 0.95, 6.55, 11, 0.4,
         "01 トークナイザ → 02 Attention → 03 Transformer → 04 学習 → "
         "05 可視化 → 06 文章生成 → 07 対話", font=BF, size=13, color="8FA6C4")


# ============================================================
# 1. コース全体像
# ============================================================
def slide_overview():
    s = new_slide(LIGHT)
    header(s, "0", "このコースで作るもの",
           "ゴール：文字を1つずつ予測して文章を生成する小さなGPTを自作し、ChatGPT風に動かす")
    steps = [
        ["01", "トークン化", "文字↔ID", BLUE],
        ["02", "Attention", "文脈を見る", TEAL],
        ["03", "Transformer", "GPTを組む", "2E6E8E"],
        ["04", "学習", "実際に訓練", MINT],
        ["05", "可視化", "注意を見る", BLUE],
        ["06", "文章生成", "本格生成", "C28A2B"],
        ["07", "対話", "ChatGPT風", TEAL],
    ]
    bw, gap = 1.65, 0.14
    for i, st in enumerate(steps):
        x = 0.4 + i * (bw + gap)
        card(s, x, 1.65, bw, 2.7)
        oval(s, x + (bw - 0.7) / 2, 1.9, 0.7, 0.7, fill=st[3])
        text(s, x + (bw - 0.7) / 2, 1.9, 0.7, 0.7, st[0], font=HF, size=18,
             bold=True, color=WHITE, align="center", valign="middle")
        text(s, x + 0.1, 2.8, bw - 0.2, 0.45, st[1], font=HF, size=15, bold=True,
             color=INK, align="center")
        text(s, x + 0.1, 3.3, bw - 0.2, 0.8, st[2], font=BF, size=12,
             color=MUTED, align="center")
        if i < len(steps) - 1:
            text(s, x + bw - 0.02, 2.5, gap + 0.04, 0.6, "›", font=HF, size=24,
                 bold=True, color="B9C6D9", align="center")
    card(s, 0.4, 4.6, 12.5, 1.0, fill="EAF3F1")
    text(s, 0.7, 4.7, 12, 0.8, [
        {"text": "設計思想：  ", "bold": True, "color": TEAL},
        {"text": "NumPy版（01〜03）で中身を見る → PyTorch版（04〜07）で学習＆応用。"
                 "全モジュール共通のGPTクラス（model.py）を使用。", "color": INK},
    ], font=BF, size=15, valign="middle")
    card(s, 0.4, 5.85, 12.5, 1.0, fill=DARK)
    text(s, 0.7, 5.95, 12, 0.8, [
        {"text": "データ：  ", "bold": True, "color": MINT},
        {"text": "太宰治「走れメロス」（青空文庫）を最初から最後まで使用。"
                 "06 で複数作品にスケールアップ、07 で対話形式にアレンジ。", "color": "CFE0F0"},
    ], font=BF, size=15, valign="middle")


# ============================================================
# 2. 言語モデルとは（01）
# ============================================================
def slide_langmodel():
    s = new_slide(LIGHT)
    header(s, "1", "言語モデル ＝ 次の1文字を当てるゲーム",
           "確率モデル：これまでの文字列から「次に来る文字」の確率を予測する")
    card(s, 0.6, 1.7, 7.0, 5.1)
    text(s, 0.95, 1.95, 6, 0.4, "入力（これまでの文字）", font=HF, size=15,
         bold=True, color=MUTED)
    rrect(s, 0.95, 2.45, 5.2, 0.7, radius=0.08, fill=CODEBG)
    text(s, 0.95, 2.45, 5.2, 0.7, "「メロスは激怒し」", font=MONO, size=22,
         color=MINT, align="center", valign="middle")
    text(s, 0.95, 3.35, 6, 0.4, "↓  モデルが予測", font=BF, size=14, color=MUTED)
    preds = [["た", 0.72], ["て", 0.11], ["な", 0.05], ["、", 0.04]]
    for i, p in enumerate(preds):
        y = 3.95 + i * 0.62
        text(s, 0.95, y, 1.0, 0.5, "「" + p[0] + "」", font=HF, size=18,
             bold=True, color=INK, valign="middle")
        rrect(s, 2.0, y + 0.08, 3.6 * p[1], 0.34, radius=0.05,
              fill=(TEAL if i == 0 else "AFCBD8"))
        text(s, 2.0 + 3.6 * p[1] + 0.1, y, 1, 0.5, f"{p[1]*100:.0f}%",
             font=BF, size=14, color=MUTED, valign="middle")
    card(s, 7.9, 1.7, 4.8, 5.1, fill=DARK)
    text(s, 8.2, 2.0, 4.2, 0.4, "ここがポイント", font=HF, size=16, bold=True,
         color=MINT)
    text(s, 8.2, 2.6, 4.2, 4.0, [
        {"text": "「次の1文字当て」を ", "breakLine": True},
        {"text": "何百万回も繰り返す", "bold": True, "color": MINT, "breakLine": True},
        {"text": "と、文法・言い回し・話の流れまで自然に身についていく。", "breakLine": True},
        {"text": " ", "size": 8, "breakLine": True},
        {"text": "GPT もこの単純な仕組みの巨大版にすぎない。", "color": "CFE0F0"},
    ], font=BF, size=16, color=WHITE, line_spacing=1.2, valign="top")


# ============================================================
# 3. トークン化と埋め込み（01）
# ============================================================
def slide_tokenize():
    s = new_slide(LIGHT)
    header(s, "1", "トークン化と埋め込み",
           "文字 → 整数ID → ベクトル。モデルが文字を計算で扱えるようにする2段階の変換")
    card(s, 0.6, 1.75, 12.1, 2.0)
    text(s, 0.9, 2.1, 2.0, 0.9, "「メロス」", font=HF, size=28, bold=True,
         color=INK, align="center", valign="middle")
    text(s, 2.9, 2.1, 1.8, 0.9, "encode →", font=MONO, size=18, color=TEAL,
         align="center", valign="middle")
    rrect(s, 4.7, 2.2, 2.8, 0.7, radius=0.08, fill=CODEBG)
    text(s, 4.7, 2.2, 2.8, 0.7, "[42, 71, 15]", font=MONO, size=22, color=MINT,
         align="center", valign="middle")
    text(s, 7.6, 2.1, 1.8, 0.9, "← decode", font=MONO, size=18, color=BLUE,
         align="center", valign="middle")
    text(s, 9.5, 2.1, 2.5, 0.9, "「メロス」", font=HF, size=28, bold=True,
         color=INK, align="center", valign="middle")

    card(s, 0.6, 4.05, 3.75, 2.75, fill="EAF3F1")
    text(s, 0.85, 4.25, 3.3, 0.4, "語彙（vocabulary）", font=HF, size=16,
         bold=True, color=TEAL)
    text(s, 0.85, 4.75, 3.3, 1.8, [
        {"text": "コーパスに出てくる", "breakLine": True},
        {"text": "ユニークな文字の集合", "bold": True, "color": INK, "breakLine": True},
        {"text": " ", "size": 6, "breakLine": True},
        {"text": "stoi : 文字 → ID", "font": MONO, "size": 13, "breakLine": True},
        {"text": "itos : ID → 文字", "font": MONO, "size": 13},
    ], font=BF, size=14, color=INK, line_spacing=1.2)

    card(s, 4.6, 4.05, 4.0, 2.75, fill=DARK)
    text(s, 4.85, 4.25, 3.5, 0.4, "埋め込み（Embedding）", font=HF, size=16,
         bold=True, color=MINT)
    text(s, 4.85, 4.75, 3.5, 1.8, [
        {"text": "整数IDのままでは計算できない。", "color": "CFE0F0", "breakLine": True},
        {"text": "各文字に", "color": "CFE0F0"},
        {"text": " d次元のベクトル ", "bold": True, "color": MINT},
        {"text": "を割り当てる。", "color": "CFE0F0", "breakLine": True},
        {"text": " ", "size": 6, "breakLine": True},
        {"text": "ID 42 → [0.12, -0.33, 0.71, …]", "font": MONO, "size": 12,
         "color": "9FB6D4", "breakLine": True},
        {"text": " ", "size": 4, "breakLine": True},
        {"text": "このベクトルも学習で更新される。", "color": "CFE0F0", "size": 12,
         "italic": True},
    ], font=BF, size=14, color=WHITE, line_spacing=1.15)

    card(s, 8.85, 4.05, 3.85, 2.75)
    text(s, 9.1, 4.25, 3.4, 0.4, "位置埋め込み", font=HF, size=16, bold=True,
         color=BLUE)
    text(s, 9.1, 4.75, 3.4, 1.8, [
        {"text": "Attentionは文字の順序を区別できない。", "breakLine": True},
        {"text": "位置ごとのベクトル", "bold": True, "color": BLUE},
        {"text": "を足して「何番目か」を教える。", "breakLine": True},
        {"text": " ", "size": 6, "breakLine": True},
        {"text": "トークン埋め込み ＋ 位置埋め込み → Transformerへ入力",
         "size": 12, "color": MUTED, "italic": True},
    ], font=BF, size=14, color=INK, line_spacing=1.15)


# ============================================================
# 4. Self-Attention（02）
# ============================================================
def slide_attention():
    s = new_slide(LIGHT)
    header(s, "2", "Self-Attention ― 文脈を見る仕組み",
           "各文字が「どの文字に注目すべきか」を自分で決める。Transformerの心臓部")
    rrect(s, 0.6, 1.7, 12.1, 0.85, radius=0.1, fill=CODEBG)
    text(s, 0.6, 1.7, 12.1, 0.85, [
        {"text": "Attention(Q, K, V) = softmax(", "color": WHITE},
        {"text": "Q Kᵀ / √d", "color": MINT, "bold": True},
        {"text": ") ", "color": WHITE},
        {"text": "V", "color": "FFD27A", "bold": True},
    ], font=MONO, size=26, align="center", valign="middle")

    qkv = [
        ["Q", "クエリ", "「何を探している？」", TEAL],
        ["K", "キー", "「私は何者？」見出し", BLUE],
        ["V", "バリュー", "渡す情報の中身", "C28A2B"],
    ]
    for i, q in enumerate(qkv):
        x = 0.6 + i * 4.1
        card(s, x, 2.8, 3.85, 1.45)
        oval(s, x + 0.25, 3.0, 0.65, 0.65, fill=q[3])
        text(s, x + 0.25, 3.0, 0.65, 0.65, q[0], font=HF, size=24, bold=True,
             color=WHITE, align="center", valign="middle")
        text(s, x + 1.05, 3.0, 2.5, 0.4, q[1], font=HF, size=16, bold=True,
             color=INK, valign="middle")
        text(s, x + 0.3, 3.7, 3.3, 0.45, q[2], font=BF, size=13, color=MUTED)

    card(s, 0.6, 4.5, 6.0, 2.6)
    text(s, 0.85, 4.65, 5, 0.35, "因果マスク（Causal Mask）", font=HF, size=15,
         bold=True, color=INK)
    text(s, 0.85, 4.98, 5.5, 0.3,
         "未来の文字は見せない → スコアを −∞ にして softmax で 0 にする",
         font=BF, size=11.5, color=MUTED)
    T, cell, ox, oy = 4, 0.55, 1.2, 5.45
    for i in range(T):
        for j in range(T):
            masked = j > i
            rect(s, ox + j * cell, oy + i * cell, cell - 0.04, cell - 0.04,
                 fill=("D7DEEA" if masked else TEAL), line=WHITE, line_w=2)
            text(s, ox + j * cell, oy + i * cell, cell - 0.04, cell - 0.04,
                 ("✕" if masked else "✓"), font=HF, size=14, bold=True,
                 color=("8B97A8" if masked else WHITE), align="center", valign="middle")
    text(s, ox - 0.1, oy + T * cell + 0.05, 3, 0.3, "見てよい／隠す（未来）→",
         font=BF, size=10, color=MUTED)

    card(s, 6.85, 4.5, 5.85, 2.6, fill="EAF3F1")
    text(s, 7.1, 4.65, 5, 0.35, "計算の流れ", font=HF, size=15, bold=True, color=TEAL)
    text(s, 7.1, 5.05, 5.3, 2.0, [
        {"text": "① QとKの内積 → 類似度スコア", "breakLine": True},
        {"text": "② √d で割る（スケーリング）", "breakLine": True},
        {"text": "③ 因果マスク → 未来を −∞ に", "breakLine": True},
        {"text": "④ softmax → 合計1の重みに", "breakLine": True},
        {"text": "⑤ 重みで V を混ぜ合わせる", "breakLine": True},
        {"text": " ", "size": 6, "breakLine": True},
        {"text": "Multi-Head: 上記を複数ヘッドで並列実行し結合", "size": 12,
         "italic": True, "color": MUTED},
    ], font=BF, size=14, color=INK, line_spacing=1.15)


# ============================================================
# 5. Transformer全体像（03）
# ============================================================
def slide_transformer():
    s = new_slide(LIGHT)
    header(s, "3", "Transformer の全体像（GPT型）",
           "Attentionを含む「ブロック」を積み重ねたものが Transformer")
    cx, cwid = 1.2, 4.6

    def flow(y, h, t, fill, txtcol=INK):
        rrect(s, cx, y, cwid, h, radius=0.06, fill=fill, line="E3E9F2", line_w=1)
        if t:
            text(s, cx, y, cwid, h, t, font=HF, size=14.5, bold=True,
                 color=txtcol, align="center", valign="middle")

    def arrow(y):
        text(s, cx, y, cwid, 0.28, "↓", font=HF, size=16, color=MUTED, align="center")

    flow(1.65, 0.5, "文字ID列", "DCE6F2")
    arrow(2.17)
    flow(2.48, 0.55, "トークン埋め込み ＋ 位置埋め込み", BLUE, WHITE)
    arrow(3.06)
    flow(3.36, 1.55, "", "EAF3F1")
    rect(s, cx, 3.36, 0.1, 1.55, fill=TEAL)
    text(s, cx + 0.25, 3.5, cwid - 0.4, 1.3, [
        {"text": "Transformer ブロック  × N層", "bold": True, "color": TEAL, "breakLine": True},
        {"text": "LayerNorm → Self-Attention → ＋残差", "size": 11.5, "color": INK, "breakLine": True},
        {"text": "LayerNorm → Feed-Forward → ＋残差", "size": 11.5, "color": INK},
    ], font=BF, size=14, valign="middle")
    arrow(4.95)
    flow(5.25, 0.55, "出力層 → 次の文字の確率", MINT, "11324A")

    notes = [
        ["埋め込み", "トークン埋め込み（文字→ベクトル）と位置埋め込み（何番目か）を加算。どちらも学習で更新される。", BLUE],
        ["残差接続  x = x + f(x)", "勾配が層を飛び越えて流れる。深くしても学習が壊れにくい。", TEAL],
        ["Feed-Forward (D_FF=4×D_MODEL)", "各位置で独立に2層の全結合＋GELUを通す。表現力を上げる。", "2E6E8E"],
    ]
    for i, n in enumerate(notes):
        y = 1.7 + i * 1.72
        card(s, 6.4, y, 6.3, 1.5)
        rect(s, 6.4, y, 0.12, 1.5, fill=n[2])
        text(s, 6.7, y + 0.15, 5.8, 0.45, n[0], font=HF, size=17, bold=True, color=INK)
        text(s, 6.7, y + 0.62, 5.8, 0.8, n[1], font=BF, size=13.5, color=MUTED,
             line_spacing=1.1)


# ============================================================
# 6. 学習の仕組み ＋ 過学習（04）
# ============================================================
def slide_training():
    s = new_slide(LIGHT)
    header(s, "4", "学習の仕組み ＋ 過学習",
           "入力xを1文字ずらしたもの＝正解y。各位置で「次の文字当て」をする")
    card(s, 0.6, 1.7, 12.1, 1.6)
    text(s, 0.85, 1.85, 1.5, 0.4, "入力 x", font=HF, size=13, bold=True, color=MUTED)
    xs = ["メ", "ロ", "ス", "は", "激"]
    ys = ["ロ", "ス", "は", "激", "怒"]
    for i, c in enumerate(xs):
        rrect(s, 2.3 + i * 0.95, 1.8, 0.8, 0.5, radius=0.05, fill=DARK2)
        text(s, 2.3 + i * 0.95, 1.8, 0.8, 0.5, c, font=HF, size=18, bold=True,
             color=WHITE, align="center", valign="middle")
    text(s, 0.85, 2.55, 1.5, 0.4, "正解 y", font=HF, size=13, bold=True, color=MUTED)
    for i, c in enumerate(ys):
        rrect(s, 2.3 + i * 0.95, 2.55, 0.8, 0.5, radius=0.05, fill=TEAL)
        text(s, 2.3 + i * 0.95, 2.55, 0.8, 0.5, c, font=HF, size=18, bold=True,
             color=WHITE, align="center", valign="middle")
    text(s, 7.5, 2.15, 4.9, 0.5, "y は x を1文字ずらしただけ", font=BF, size=14,
         italic=True, color=MUTED, valign="middle")

    loop = [
        ["①", "予測", "次文字の確率を出す", BLUE],
        ["②", "損失", "交差エントロピーで測る", TEAL],
        ["③", "逆伝播", "勾配を計算", "2E6E8E"],
        ["④", "更新", "パラメータ更新", MINT],
    ]
    for i, l in enumerate(loop):
        x = 0.6 + i * 3.05
        card(s, x, 3.6, 2.85, 1.55)
        oval(s, x + 0.2, 3.8, 0.6, 0.6, fill=l[3])
        text(s, x + 0.2, 3.8, 0.6, 0.6, l[0], font=HF, size=18, bold=True,
             color=WHITE, align="center", valign="middle")
        text(s, x + 0.9, 3.82, 1.7, 0.55, l[1], font=HF, size=15, bold=True,
             color=INK, valign="middle")
        text(s, x + 0.25, 4.4, 2.4, 0.65, l[2], font=BF, size=12, color=MUTED)

    card(s, 0.6, 5.4, 12.1, 1.75, fill="12224A")
    text(s, 0.9, 5.55, 11, 0.4, "過学習（overfitting）に注意！", font=HF, size=17,
         bold=True, color=MINT)
    text(s, 0.9, 6.0, 11.5, 1.0, [
        {"text": "train loss ↓ なのに val loss ↑  = 訓練データを丸暗記して、未知のデータに対応できなくなっている。",
         "color": "E6EEF8", "breakLine": True},
        {"text": "確認方法: データを 訓練90% / 検証10% に分割し、両方の loss を監視する。  対策: Dropout（ランダムに一部を無効化）、データを増やす。",
         "color": "9FB6D4", "size": 13},
    ], font=BF, size=14.5, line_spacing=1.2)


# ============================================================
# 7. 文章生成 ＋ temperature（04）
# ============================================================
def slide_generation_temp():
    s = new_slide(LIGHT)
    header(s, "4", "文章生成 ― 1文字ずつ書いていく",
           "学習後のモデルは「予測した文字を入力に継ぎ足す」を繰り返す（自己回帰生成）")
    card(s, 0.6, 1.8, 7.4, 5.0)
    gen = ["メロス", "メロスは", "メロスは激", "メロスは激怒", "メロスは激怒し"]
    for i, g in enumerate(gen):
        y = 2.05 + i * 0.9
        rrect(s, 0.95, y, 4.6, 0.62, radius=0.06,
              fill=("EAF3F1" if i == len(gen) - 1 else CARD), line="E3E9F2", line_w=1)
        text(s, 1.1, y, 4.3, 0.62, "「" + g + "」", font=HF, size=19, bold=True,
             color=INK, valign="middle")
        if i < len(gen) - 1:
            text(s, 5.65, y, 0.5, 0.62, "＋", font=HF, size=16, color=TEAL,
                 align="center", valign="middle")
            rrect(s, 6.2, y + 0.06, 0.7, 0.5, radius=0.05, fill=TEAL)
            text(s, 6.2, y + 0.06, 0.7, 0.5, gen[i + 1][-1], font=HF, size=18,
                 bold=True, color=WHITE, align="center", valign="middle")

    card(s, 8.3, 1.8, 4.4, 5.0, fill=DARK)
    text(s, 8.6, 2.05, 3.9, 0.4, "temperature（温度）", font=HF, size=17, bold=True,
         color=MINT)
    text(s, 8.6, 2.5, 3.9, 0.4, "生成の「大胆さ」を調整するつまみ", font=BF, size=13,
         color="9FB6D4")
    temps = [["低い (0.5)", "無難・繰り返しがち", "9FB6D4"],
             ["標準 (1.0)", "バランス", MINT],
             ["高い (1.5)", "多様だが乱れやすい", "F0B45C"]]
    for i, t in enumerate(temps):
        y = 3.15 + i * 1.15
        rrect(s, 8.6, y, 3.8, 0.95, radius=0.06, fill=DARK2)
        text(s, 8.8, y + 0.12, 3.4, 0.4, t[0], font=HF, size=15, bold=True, color=t[2])
        text(s, 8.8, y + 0.5, 3.4, 0.4, t[1], font=BF, size=12.5, color="CFE0F0")


# ============================================================
# 8. Attentionの本質（連想記憶）（05）
# ============================================================
def slide_attn_essence():
    s = new_slide(LIGHT)
    header(s, "5", "Attentionの本質 ― 暗記やif文と何が違う？",
           "毎回ランダムな問題（暗記不能）を、入力から「探して取り出す」ことで解く")
    card(s, 0.6, 1.7, 6.5, 5.1)
    text(s, 0.9, 1.95, 6, 0.4, "毎回ランダムに作る問題（同じ問題は二度と出ない）",
         font=HF, size=13.5, bold=True, color=MUTED)
    seq = list("f7,a9,d2,b8;a")
    matchedIdx, queryIdx = 4, 12
    cw, step, sx, cy = 0.4, 0.45, 0.9, 3.15
    qx = sx + queryIdx * step + cw / 2
    mx = sx + matchedIdx * step + cw / 2
    yarc = cy - 0.4
    text(s, 0.9, yarc - 0.5, 6.2, 0.4,
         "質問『a』→ 一致するキーを検索 → 値『9』を取り出す", font=BF, size=13,
         bold=True, color=TEAL, align="center")
    line(s, mx, yarc, qx - mx, 0, TEAL, 2.5)
    line(s, qx, yarc, 0, 0.4, TEAL, 2.5)
    line(s, mx, yarc, 0, 0.4, TEAL, 2.5)
    text(s, mx - 0.2, yarc + 0.18, 0.4, 0.3, "▼", font=HF, size=13, bold=True,
         color=TEAL, align="center")
    for i, ch in enumerate(seq):
        x = sx + i * step
        isQ, isM = i == queryIdx, i == matchedIdx
        rrect(s, x, cy, cw, 0.55, radius=0.05,
              fill=(TEAL if isQ else ("C28A2B" if isM else CARD)),
              line="DCE4EF", line_w=1)
        text(s, x, cy, cw, 0.55, ch, font=MONO, size=16, bold=(isQ or isM),
             color=(WHITE if (isQ or isM) else INK), align="center", valign="middle")
    text(s, 0.9, 4.2, 6, 0.35, "未知の問題でも", font=HF, size=14, bold=True, color=INK)
    text(s, 0.85, 4.55, 2.4, 1.0, "100%", font=HF, size=54, bold=True, color=TEAL,
         valign="middle")
    text(s, 3.2, 4.55, 3.7, 1.0, [
        {"text": "正答率", "bold": True, "color": INK, "breakLine": True},
        {"text": "（毎回 新しい問題で）", "size": 11, "color": MUTED},
    ], font=BF, size=15, valign="middle")
    text(s, 0.9, 5.7, 6.2, 0.7,
         "Attention重みの可視化で「一致するキーの値に注目している」ことが見える",
         font=BF, size=11.5, italic=True, color=MUTED, line_spacing=1.1)

    card(s, 7.3, 1.7, 5.4, 5.1, fill=DARK)
    text(s, 7.6, 1.95, 4.8, 0.45, "なぜ「暗記」や if文 ではダメ？", font=HF, size=17,
         bold=True, color=MINT)
    why = [
        "キーと値の対応は毎回バラバラ。どれを問われるかも毎回違う。",
        "同じ問題は二度と出ない → 暗記も if文も 原理的に不可能。",
        "なのに未知の問題で正答率100% → 「探して取り出す」手順そのものを学んだ。",
    ]
    for i, t in enumerate(why):
        y = 2.55 + i * 0.92
        oval(s, 7.6, y + 0.02, 0.38, 0.38, fill=TEAL)
        text(s, 7.6, y + 0.02, 0.38, 0.38, str(i + 1), font=HF, size=13, bold=True,
             color=WHITE, align="center", valign="middle")
        text(s, 8.1, y, 4.35, 0.85, t, font=BF, size=13.5, color="E6EEF8",
             line_spacing=1.1)
    rrect(s, 7.6, 5.45, 4.8, 1.1, radius=0.08, fill=TEAL)
    text(s, 7.85, 5.45, 4.3, 1.1, [
        {"text": "Q（問い）→ K（見出し）に一致 → V（中身）を取り出す。", "bold": True,
         "color": WHITE, "breakLine": True},
        {"text": "ChatGPTがプロンプトの情報を使えるのも同じ＝文脈内検索。",
         "color": "E8FFFA", "size": 12},
    ], font=BF, size=13.5, valign="middle", line_spacing=1.15)


# ============================================================
# 9. 本格的な文章生成（06）
# ============================================================
def slide_real_gen():
    s = new_slide(LIGHT)
    header(s, "6", "本格的な文章生成 ― 学習で文章が\"育つ\"",
           "太宰治の複数作品（~5万字）で学習。やることは「次の1文字予測」だけ")
    stages = [
        ["学習前", "step 0", "C0564B",
         "メロスは痴北極尚応僻セ墓辛嗇躊景互皇申煽メ婿朗済追ョ浦愛文欺魅截譲射落ぐ庇皆曲束頗駭妄梅歩宅藁朝柵謂惨颯影果…",
         "ランダムな記号の羅列（でたらめ）"],
        ["学習の途中", "step 1000", "C28A2B",
         "メロスは、深い官に泣きなった。陽がりの佳い。むだ。とてられたと、と笑んだ。…「よ。」「おままぬの無いいない。」",
         "かな・助詞・かぎ括弧「」が現れ、日本語らしくなってくる"],
        ["学習後", "step 4000", TEAL,
         "メロスは、ほど登岸の交番呼び、まっぱれ、下役を上った。同じ様が、羊とたちには、まだして、首を振って、一週間も…",
         "単語・文の断片に。作品の言い回しも出現"],
    ]
    for i, st in enumerate(stages):
        y = 1.6 + i * 1.55
        card(s, 0.6, y, 12.1, 1.4)
        rrect(s, 0.85, y + 0.2, 1.7, 1.0, radius=0.08, fill=st[2])
        text(s, 0.85, y + 0.2, 1.7, 1.0, [
            {"text": st[0], "bold": True, "breakLine": True},
            {"text": st[1], "size": 12, "color": "F0F4F8"},
        ], font=HF, size=16, color=WHITE, align="center", valign="middle", line_spacing=1.1)
        text(s, 2.75, y + 0.16, 9.7, 0.82, st[3], font=BF, size=13.5, color=INK,
             line_spacing=1.15)
        text(s, 2.75, y + 0.98, 9.7, 0.32, [
            {"text": "→ ", "color": st[2], "bold": True},
            {"text": st[4], "color": MUTED},
        ], font=BF, size=11.5, italic=True)

    rrect(s, 0.6, 6.35, 12.1, 0.75, radius=0.08, fill=DARK)
    text(s, 0.6, 6.35, 12.1, 0.75, [
        {"text": "これが「AIが言葉の規則を学んでいる」証拠。", "bold": True, "color": MINT},
        {"text": "  暗記でもif文でもない。この“次の1文字予測”を巨大にしたものが ChatGPT → 次のスライドで種明かし！",
         "color": "E6EEF8"},
    ], font=BF, size=14, align="center", valign="middle")


# ============================================================
# 10. ChatGPT風（フィナーレ）（07）
# ============================================================
def slide_chat():
    s = new_slide(LIGHT)
    header(s, "7", "ChatGPT風に動かす ― 種明かし（フィナーレ）",
           "中身は今まで作ったGPTと同じ。「データの形」と「対話ループ」を足すだけ")
    card(s, 0.6, 1.7, 6.4, 5.1, fill="ECF1F8")

    def bubble(y, w, txt, mine, h):
        x = (0.6 + 6.4 - 0.35 - w) if mine else 0.95
        rrect(s, x, y, w, h, radius=0.12, fill=(TEAL if mine else CARD),
              line=(TEAL if mine else "DCE4EF"), line_w=1, shadow=True)
        text(s, x + 0.2, y, w - 0.4, h, txt, font=BF, size=14.5,
             color=(WHITE if mine else INK), valign="middle", line_spacing=1.1)

    bubble(2.05, 2.7, "こんにちは", True, 0.55)
    bubble(2.75, 4.7, "こんにちは！きょうも がんばりましょう。", False, 0.7)
    bubble(3.65, 2.3, "なまえは", True, 0.55)
    bubble(4.35, 4.7, "わたしは ちいさな ことばの モデルです。", False, 0.7)
    rrect(s, 0.95, 5.45, 4.6, 0.7, radius=0.35, fill=CARD, line="C7D2E0", line_w=1)
    text(s, 1.25, 5.45, 3.8, 0.7, "メッセージを入力…", font=BF, size=13,
         color="9AA8BD", valign="middle")
    oval(s, 5.75, 5.45, 0.7, 0.7, fill=TEAL)
    text(s, 5.75, 5.45, 0.7, 0.7, "↑", font=HF, size=22, bold=True, color=WHITE,
         align="center", valign="middle")

    card(s, 7.2, 1.7, 5.5, 5.1, fill=DARK)
    text(s, 7.5, 1.95, 4.9, 0.45, "ChatGPTとの違いは？", font=HF, size=18, bold=True,
         color=MINT)
    rrect(s, 7.5, 2.55, 4.9, 0.95, radius=0.08, fill=CODEBG)
    text(s, 7.5, 2.55, 4.9, 0.95, [
        {"text": "▶", "color": MINT, "bold": True},
        {"text": "あなたの発言", "color": "CFE0F0"},
        {"text": "◀", "color": "FFD27A", "bold": True},
        {"text": "AIの返事", "color": "CFE0F0"},
        {"text": "■", "color": "FF9F9F", "bold": True},
    ], font=MONO, size=16, align="center", valign="middle")
    text(s, 7.5, 3.5, 4.9, 0.35, "▶ユーザの番  ◀AIの番  ■会話の終わり", font=BF,
         size=11.5, color="8FA6C4", align="center")

    adds = [
        ["① データの形を対話に", "質問→応答のペアを ▶◀■ で区切って学習させる"],
        ["② 対話ループを足す", "「▶入力◀」を渡し、■ が出るまで続きを書かせる"],
    ]
    for i, a in enumerate(adds):
        y = 4.0 + i * 0.95
        oval(s, 7.5, y + 0.05, 0.4, 0.4, fill=TEAL)
        text(s, 7.5, y + 0.05, 0.4, 0.4, str(i + 1), font=HF, size=14, bold=True,
             color=WHITE, align="center", valign="middle")
        text(s, 8.05, y, 4.4, 0.4, a[0], font=HF, size=14.5, bold=True, color=WHITE)
        text(s, 8.05, y + 0.38, 4.4, 0.5, a[1], font=BF, size=12, color="9FB6D4")
    rrect(s, 7.5, 6.0, 4.9, 0.65, radius=0.08, fill=TEAL)
    text(s, 7.5, 6.0, 4.9, 0.65, "ChatGPT も骨組みは同じ。違うのは規模だけ。",
         font=HF, size=13.5, bold=True, color=WHITE, align="center", valign="middle")


# ============================================================
# 11. まとめ
# ============================================================
def slide_summary():
    s = new_slide(DARK)
    oval(s, -1.5, 4.5, 5, 5, fill=DARK2)
    oval(s, -0.6, 5.4, 3, 3, fill=TEAL, alpha=65)
    text(s, 0.9, 0.7, 11, 0.8, "まとめ ＆ 次にやること", font=HF, size=34, bold=True,
         color=WHITE)
    line(s, 0.95, 1.6, 3.0, 0, MINT, 3)
    sums = [
        ["01 トークン化", "文字 ↔ ID、埋め込みベクトル"],
        ["02 Self-Attention", "softmax(QKᵀ/√d)V + 因果マスク"],
        ["03 Transformer", "埋め込み＋ブロック×N＋出力層"],
        ["04 学習と生成", "次文字当て → 損失 → 更新 → 生成"],
        ["05 Attentionの本質", "連想記憶で「探して取り出す」を可視化"],
        ["06 本格文章生成", "太宰治の文体が育つ過程を観察"],
        ["07 ChatGPT風", "データ形式＋対話ループ＝ChatGPTの骨組み"],
    ]
    for i, m in enumerate(sums):
        col = 0 if i < 4 else 1
        row = i if i < 4 else i - 4
        x = 0.9 + col * 6.1
        y = 1.9 + row * 0.85
        oval(s, x, y + 0.05, 0.4, 0.4, fill=MINT)
        text(s, x, y + 0.05, 0.4, 0.4, "✓", font=HF, size=14, bold=True, color=DARK,
             align="center", valign="middle")
        text(s, x + 0.55, y, 5.3, 0.55, [
            {"text": m[0] + "  ", "bold": True, "color": WHITE, "size": 14},
            {"text": m[1], "color": "9FB6D4", "size": 12},
        ], font=BF, valign="middle")
    rrect(s, 0.9, 5.5, 11.5, 1.3, radius=0.1, fill=TEAL)
    text(s, 1.2, 5.5, 11, 1.3, [
        {"text": "▶ 手を動かそう：  ", "bold": True, "color": WHITE},
        {"text": "code/ の 01〜07 を順に実行 ｜ exercises/練習問題.md（第1部〜第7部）",
         "color": "E8FFFA"},
    ], font=BF, size=15.5, valign="middle", line_spacing=1.2)


# ============================================================
# コード解説＋実行結果スライド（共通テンプレート）
# ============================================================
def _code_runs(lines):
    runs = []
    n = len(lines)
    for i, ln in enumerate(lines):
        is_comment = ln.lstrip().startswith("#")
        runs.append({"text": ln if ln else " ", "color": ("6FB6A6" if is_comment else "E6EEF8"),
                     "font": MONO, "size": 11, "breakLine": (i < n - 1)})
    return runs


def _term_runs(lines):
    runs = []
    n = len(lines)
    for i, ln in enumerate(lines):
        st = ln.strip()
        if st.startswith("==="):
            col = MINT
        elif "← 注目" in ln or ln.strip().startswith("■"):
            col = "FFD27A"
        elif st.startswith("AI") or st.startswith("あなた"):
            col = "BFE9DF"
        else:
            col = "CFE0F0"
        runs.append({"text": ln if ln else " ", "color": col, "font": MONO,
                     "size": 10.5, "breakLine": (i < n - 1)})
    return runs


def _note_runs(notes, accent):
    marks = ["①", "②", "③", "④"]
    runs = []
    for i, nt in enumerate(notes):
        runs.append({"text": marks[i] + " ", "bold": True, "color": accent})
        runs.append({"text": nt["h"], "bold": True, "color": INK})
        runs.append({"text": "：", "color": MUTED})
        runs.append({"text": nt["t"], "color": MUTED, "breakLine": True})
        if i < len(notes) - 1:
            runs.append({"text": " ", "size": 5, "breakLine": True})
    return runs


def code_slide(c):
    s = new_slide(LIGHT)
    header(s, c["num"], c["title"], c.get("sub"))

    # ---- 左：コード ----
    text(s, 0.6, 1.44, 6.1, 0.34, "コード（核心部分）", font=HF, size=14, bold=True,
         color=BLUE)
    rrect(s, 0.55, 1.82, 6.15, 2.98, radius=0.1, fill=CODEBG, line="223255",
          line_w=1, shadow=True)
    text(s, 0.78, 1.95, 5.72, 2.74, _code_runs(c["codeLines"]), font=MONO, size=11,
         color="E6EEF8", line_spacing=1.1, valign="top")
    text(s, 0.6, 4.93, 6.15, 1.98, _note_runs(c["codeNotes"], BLUE), font=BF,
         size=12, color=MUTED, line_spacing=1.12, valign="top")

    # ---- 右：実行結果 ----
    text(s, 6.95, 1.44, 5.8, 0.34, "実行結果（ターミナル出力）", font=HF, size=14,
         bold=True, color=TEAL)
    rrect(s, 6.9, 1.82, 5.85, 2.98, radius=0.1, fill=DARK, line="223255",
          line_w=1, shadow=True)
    text(s, 7.12, 1.95, 5.48, 2.74, _term_runs(c["termLines"]), font=MONO,
         size=10.5, color="CFE0F0", line_spacing=1.1, valign="top")
    text(s, 6.95, 4.93, 5.35, 1.98, _note_runs(c["resultNotes"], TEAL), font=BF,
         size=12, color=MUTED, line_spacing=1.12, valign="top")

    # ---- 下：深掘り 帯 ----
    rrect(s, 0.55, 6.93, 12.2, 0.46, radius=0.08, fill=DARK)
    text(s, 0.85, 6.93, 12.0, 0.46, [
        {"text": "深掘り　", "bold": True, "color": MINT},
        {"text": c["deep"], "color": "E6EEF8"},
    ], font=BF, size=12.5, valign="middle")


# ============================================================
# ナレーター（右下マスコット）＋ 音声ナレーション（自動再生）
# ============================================================
_PML = "http://schemas.openxmlformats.org/presentationml/2006/main"


def _autoplay_timing(spid):
    """スライドを開くと音声を自動再生するタイミングXML（spid=音声図形のID）。"""
    return parse_xml(
        f'<p:timing xmlns:p="{_PML}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" '
        f'restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" '
        f'nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
        f'<p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/>'
        f'</p:stCondLst><p:childTnLst><p:par><p:cTn id="4" fill="hold"><p:stCondLst>'
        f'<p:cond delay="0"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="5" '
        f'presetClass="mediaCall" presetID="0" fill="hold" nodeType="afterEffect">'
        f'<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
        f'<p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="6" dur="indefinite"/>'
        f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:cmd></p:childTnLst>'
        f'</p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
        f'</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl>'
        f'<p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" '
        f'delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
        f'<p:audio><p:cMediaNode vol="85000"><p:cTn id="7" fill="hold" display="0">'
        f'<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:endCondLst><p:cond '
        f'evt="onStopAudio" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:endCondLst>'
        f'</p:cTn><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cMediaNode></p:audio>'
        f'</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')


# 右下に置く女性ナレーター（円形写真）の位置・サイズ
NARR_X, NARR_Y, NARR_D = 12.27, 6.33, 0.95


def add_narrator(s, audio_path, mime, portrait_path):
    """右下に実写風の女性ナレーター（円形写真）を置き、音声を埋め込んで自動再生する。
    写真そのものが音声クリップ（poster=写真）なので、クリックでも再生できる。"""
    # 1) ドロップシャドウ用の土台（円）
    oval(s, NARR_X, NARR_Y, NARR_D, NARR_D, fill=WHITE, shadow=True)
    # 2) 円形の顔写真＝音声クリップ
    mv = s.shapes.add_movie(audio_path, Inches(NARR_X), Inches(NARR_Y),
                            Inches(NARR_D), Inches(NARR_D),
                            poster_frame_image=portrait_path, mime_type=mime)
    nvPr = mv._element.find(qn("p:nvPicPr")).find(qn("p:nvPr"))
    vf = nvPr.find(qn("a:videoFile"))
    if vf is not None:
        vf.tag = qn("a:audioFile")           # 動画ではなく「音声クリップ」として扱わせる
    s._element.append(_autoplay_timing(mv.shape_id))
    # 3) 「話し中」サウンドバッジ（写真の上）
    rrect(s, 12.84, 6.99, 0.45, 0.24, radius=0.12, fill=TEAL, line=WHITE, line_w=1.0, shadow=True)
    for bx, by, bh in ((12.96, 7.06, 0.10), (13.03, 7.02, 0.18), (13.10, 7.07, 0.08)):
        rrect(s, bx, by, 0.035, bh, radius=0.015, fill=WHITE)


def slide_audio_path(adir, i):
    """slideNN.mp3 / slideNN.wav のどちらかを返す（VOICEVOXのwavにも対応）。"""
    import os as _os
    for ext, mime in (("mp3", "audio/mpeg"), ("wav", "audio/x-wav")):
        p = _os.path.join(adir, f"slide{i:02d}.{ext}")
        if _os.path.exists(p):
            return p, mime
    return None, None


def audio_duration(path):
    """音声ファイルの長さ（秒）。"""
    if path.lower().endswith(".wav"):
        import wave
        with wave.open(path) as w:
            return w.getnframes() / float(w.getframerate())
    from mutagen.mp3 import MP3
    return float(MP3(path).info.length)


def add_advance(s, ms):
    """スライドに自動送り時間（ミリ秒）を設定する（動画書き出し用）。"""
    sld = s._element
    timing = sld.find(qn("p:timing"))
    tr = parse_xml(f'<p:transition xmlns:p="{_PML}" spd="med" advClick="1" '
                   f'advTm="{ms}"><p:fade/></p:transition>')
    if timing is not None:
        timing.addprevious(tr)     # 順序: transition は timing より前
    else:
        sld.append(tr)


# 字幕用：TTS向けの読み（カタカナ）を画面表示用の正式表記に直す（長い語から先に置換）
_SRT_REPL = [
    ("チャットジーピーティー", "ChatGPT"), ("ジーピーティー", "GPT"),
    ("セルフアテンション", "Self-Attention"), ("マルチヘッド", "Multi-Head"),
    ("キャラトークナイザー", "CharTokenizer"), ("フィードフォワード", "Feed-Forward"),
    ("クロスエントロピー", "交差エントロピー"), ("アダムダブリュー", "AdamW"),
    ("ソフトマックス", "softmax"), ("テンパレチャー", "temperature"),
    ("リプライ関数", "reply関数"), ("ルートディー", "√d"),
    ("ナムパイ", "NumPy"), ("パイトーチ", "PyTorch"),
    ("入力エックス", "入力x"), ("正解ワイ", "正解y"),
    ("トランスフォーマー", "Transformer"), ("アテンション", "Attention"),
    ("エーアイ", "AI"), ("アイディー", "ID"), ("イフ文", "if文"),
    ("エックス", "x"), ("ワイ", "y"),
]


def write_subtitles(durations, gap=1.0, out="subtitles.srt"):
    """各スライドのナレーションを文単位の字幕(SRT)にする。durations=各スライドの音声秒。"""
    import json as _json
    import os as _os
    import re as _re
    here = _os.path.dirname(_os.path.abspath(__file__))
    with open(_os.path.join(here, "narration.json"), encoding="utf-8") as f:
        scripts = _json.load(f)

    def disp(t):
        for k, v in _SRT_REPL:
            t = t.replace(k, v)
        return t

    def fmt(sec):
        ms = int(round(sec * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        sft, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{sft:02d},{ms:03d}"

    def chunk(text):
        out = []
        for sent in (p for p in _re.split(r"(?<=。)", text) if p.strip()):
            if len(sent) <= 34:
                out.append(sent.strip())
                continue
            cur = ""                       # 長い文は読点で読みやすく分割
            for piece in _re.split(r"(?<=、)", sent):
                if cur and len(cur) + len(piece) > 30:
                    out.append(cur.strip())
                    cur = piece
                else:
                    cur += piece
            if cur.strip():
                out.append(cur.strip())
        return out

    blocks, idx, t = [], 1, 0.0
    for text, dur in zip(scripts, durations):
        parts = chunk(disp(text))
        total = sum(len(p) for p in parts) or 1
        st = t
        for p in parts:
            seg = dur * len(p) / total
            blocks.append(f"{idx}\n{fmt(st)} --> {fmt(st + seg)}\n{p}\n")
            idx += 1
            st += seg
        t += dur + gap
    with open(_os.path.join(here, out), "w", encoding="utf-8") as f:
        f.write("\n".join(blocks))
    return idx - 1


# YouTube用チャプター（19スライド）。先頭は必ず 0:00。
CHAPTERS = [
    "はじめに（コース紹介）", "このコースで作るもの（全体像）", "言語モデルとは",
    "トークン化と埋め込み", "コード解説①：トークナイザ", "Self-Attention",
    "コード解説②：Self-Attention", "Transformerの全体像", "コード解説③：順伝播",
    "学習の仕組みと過学習", "文章生成とtemperature", "コード解説④：学習ループ",
    "Attentionの本質（連想記憶）", "コード解説⑤：可視化", "本格的な文章生成",
    "コード解説⑥：本格生成", "ChatGPT風に動かす", "コード解説⑦：対話ループ", "まとめ",
]


def write_chapters(durations, gap=1.0, out="youtube_chapters.txt"):
    """各スライドの開始時刻を YouTube チャプター形式で出力する。"""
    import os as _os
    here = _os.path.dirname(_os.path.abspath(__file__))
    lines, t = [], 0.0
    for i, d in enumerate(durations):
        ms = int(t)
        h, m, s = ms // 3600, (ms % 3600) // 60, ms % 60
        ts = f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
        title = CHAPTERS[i] if i < len(CHAPTERS) else f"スライド{i}"
        lines.append(f"{ts} {title}")
        t += d + gap
    with open(_os.path.join(here, out), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


# ============================================================
# 全体の組み立て
# ============================================================
import json
import os

CONTENT = {}
_cpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "slides_content.json")
if os.path.exists(_cpath):
    with open(_cpath, encoding="utf-8") as f:
        for item in json.load(f):
            CONTENT[str(item["num"])] = item


def code_slide_by_num(n):
    c = CONTENT.get(str(n))
    if c is None:
        print(f"  [警告] slides_content.json に num={n} が無いためコード解説スライドを省略")
        return
    code_slide(c)


slide_title()
slide_overview()
slide_langmodel()
slide_tokenize()
code_slide_by_num(1)      # 01 トークナイザ
slide_attention()
code_slide_by_num(2)      # 02 Self-Attention
slide_transformer()
code_slide_by_num(3)      # 03 順伝播
slide_training()
slide_generation_temp()
code_slide_by_num(4)      # 04 学習ループ
slide_attn_essence()
code_slide_by_num(5)      # 05 連想記憶＆可視化
slide_real_gen()
code_slide_by_num(6)      # 06 本格生成
slide_chat()
code_slide_by_num(7)      # 07 対話ループ
slide_summary()

OUT = "Transformer入門_コード解説版.pptx"
try:
    prs.save(OUT)
    print("生成完了:", OUT, "  総スライド数 =", len(prs.slides._sldIdLst))
except Exception as e:
    print("※", OUT, "を保存できません（使用中?）:", e)

# ---- 音声ナレーション版（右下ナレーター＋自動再生）----
# audio/ に slideNN.mp3 が揃っていれば、同じデッキに音声とナレーターを足して別名保存する。
# 音声は  python gen_audio.py  で生成（edge-tts）。
_adir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio")
_portrait = os.path.join(_adir, "_narrator.png")
_n = len(prs.slides._sldIdLst)
_audio = [slide_audio_path(_adir, i) for i in range(_n)]
if os.path.exists(_portrait) and all(a[0] for a in _audio):
    for i, sld in enumerate(prs.slides):
        add_narrator(sld, _audio[i][0], _audio[i][1], _portrait)
    NAR = "Transformer入門_音声ナレーション版.pptx"
    try:
        prs.save(NAR)
        print("ナレーション版を生成:", NAR, " （右下ナレーター＋自動再生音声つき）")
    except Exception as e:
        print("※ ナレーション版を保存できません（使用中?）:", e)

    # ---- 動画書き出し用（自動送り）＋ 字幕SRT ----
    # PowerPointの「ファイル→エクスポート→ビデオの作成」で、各スライドがナレーション長で
    # 自動的に送られる動画(MP4)を書き出せるよう、自動送り時間を設定する。字幕(SRT)も出力。
    try:
        _durs = [audio_duration(a[0]) for a in _audio]
        _ncap = write_subtitles(_durs)
        write_chapters(_durs)
        for sld, d in zip(prs.slides, _durs):
            add_advance(sld, int(round((d + 1.0) * 1000)))
        VID = "Transformer入門_動画用.pptx"
        prs.save(VID)
        _tot = sum(_durs) + 1.0 * len(_durs)
        print(f"動画用(自動送り)を生成: {VID} ＋ subtitles.srt"
              f"（字幕{_ncap}件 / 想定尺 約{int(_tot // 60)}分{int(_tot % 60)}秒）")
    except Exception as e:
        print("動画用/字幕の生成をスキップ:", e)
else:
    print("audio/slideNN.(mp3|wav) か audio/_narrator.png が無いため音声埋め込みはスキップ"
          "（音声: python gen_audio.py / ナレーター画像: audio/_narrator.png を用意）")
