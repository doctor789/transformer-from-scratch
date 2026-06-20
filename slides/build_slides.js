// Transformer入門スライド生成スクリプト（Plan C 全面再設計版）
// 実行: node build_slides.js  ->  Transformer入門.pptx
//
// スライド番号とコードファイル番号の対応:
//   0: タイトル           -
//   1: コース全体像        -
//   2: 言語モデル          01_tokenizer
//   3: トークン化と埋め込み 01_tokenizer
//   4: Self-Attention       02_attention
//   5: Transformer全体像   03_transformer
//   6: 学習 + 過学習       04_train
//   7: 文章生成            04_train
//   8: Attentionの本質     05_attention_vis
//   9: 本格文章生成        06_generation
//  10: ChatGPT風(finale)   07_chat
//  11: まとめ              -

const pptxgen = require("pptxgenjs");

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.author = "大学教材";
pres.title = "Transformerを一から作る";

// ---------- パレット ----------
const DARK = "12224A";
const DARK2 = "1B3263";
const BLUE = "1C7293";
const TEAL = "0E9F8E";
const MINT = "37D2B8";
const LIGHT = "F3F6FB";
const CARD = "FFFFFF";
const INK = "1E2A44";
const MUTED = "5B6B86";
const WHITE = "FFFFFF";
const CODEBG = "0E1A38";

const HF = "Meiryo";
const BF = "Meiryo";
const MONO = "Consolas";

const shadow = () => ({ type: "outer", color: "0B1733", blur: 9, offset: 3, angle: 90, opacity: 0.18 });

function header(slide, num, title, sub) {
  slide.addShape(pres.shapes.OVAL, { x: 0.6, y: 0.5, w: 0.62, h: 0.62, fill: { color: TEAL } });
  slide.addText(num, { x: 0.6, y: 0.5, w: 0.62, h: 0.62, align: "center", valign: "middle",
    fontFace: HF, fontSize: 22, bold: true, color: WHITE, margin: 0 });
  slide.addText(title, { x: 1.4, y: 0.46, w: 11.3, h: 0.6, fontFace: HF, fontSize: 28, bold: true, color: INK, margin: 0, valign: "middle" });
  if (sub) slide.addText(sub, { x: 1.42, y: 1.04, w: 11.3, h: 0.4, fontFace: BF, fontSize: 13, color: MUTED, margin: 0 });
}

function card(slide, x, y, w, h, fill) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.1,
    fill: { color: fill || CARD }, line: { color: "E3E9F2", width: 1 }, shadow: shadow() });
}

// ---------- コード解説＋実行結果スライド（slides_content.json から生成）----------
// 各モジュール（01〜07）のコード抜粋・実行結果・解説は slides_content.json に分離。
// 内容を直したいときは JSON を編集すればよい（build_slides.py とも共有）。
const fs = require("fs");
const path = require("path");
let CONTENT = {};
try {
  const arr = JSON.parse(fs.readFileSync(path.join(__dirname, "slides_content.json"), "utf-8"));
  arr.forEach((m) => { CONTENT[String(m.num)] = m; });
} catch (e) {
  console.log("※ slides_content.json を読めません（コード解説スライドは省略）:", e.message);
}

function codeRuns(lines) {
  return lines.map((ln) => ({
    text: ln || " ",
    options: { color: ln.replace(/^\s+/, "").startsWith("#") ? "6FB6A6" : "E6EEF8",
               fontFace: MONO, fontSize: 11, breakLine: true },
  }));
}
function termRuns(lines) {
  return lines.map((ln) => {
    const st = ln.trim();
    let col = "CFE0F0";
    if (st.startsWith("===")) col = MINT;
    else if (ln.indexOf("← 注目") >= 0 || st.startsWith("■")) col = "FFD27A";
    else if (st.startsWith("AI") || st.startsWith("あなた")) col = "BFE9DF";
    return { text: ln || " ", options: { color: col, fontFace: MONO, fontSize: 10.5, breakLine: true } };
  });
}
function noteRuns(notes, accent) {
  const marks = ["①", "②", "③", "④"];
  const runs = [];
  notes.forEach((nt, i) => {
    runs.push({ text: marks[i] + " ", options: { bold: true, color: accent } });
    runs.push({ text: nt.h, options: { bold: true, color: INK } });
    runs.push({ text: "：", options: { color: MUTED } });
    runs.push({ text: nt.t, options: { color: MUTED, breakLine: true } });
    if (i < notes.length - 1) runs.push({ text: " ", options: { fontSize: 5, breakLine: true } });
  });
  return runs;
}
function codeSlide(num) {
  const c = CONTENT[String(num)];
  if (!c) { console.log("  [警告] コード解説スライド省略 num=" + num); return; }
  const s2 = pres.addSlide();
  s2.background = { color: LIGHT };
  header(s2, c.num, c.title, c.sub);
  // 左：コード
  s2.addText("コード（核心部分）", { x: 0.6, y: 1.44, w: 6.1, h: 0.34, fontFace: HF, fontSize: 14, bold: true, color: BLUE, margin: 0 });
  s2.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.55, y: 1.82, w: 6.15, h: 2.98, rectRadius: 0.1, fill: { color: CODEBG }, line: { color: "223255", width: 1 }, shadow: shadow() });
  s2.addText(codeRuns(c.codeLines), { x: 0.78, y: 1.95, w: 5.72, h: 2.74, fontFace: MONO, fontSize: 11, color: "E6EEF8", lineSpacingMultiple: 1.1, margin: 0, valign: "top" });
  s2.addText(noteRuns(c.codeNotes, BLUE), { x: 0.6, y: 4.93, w: 6.15, h: 1.98, fontFace: BF, fontSize: 12, color: MUTED, lineSpacingMultiple: 1.12, margin: 0, valign: "top" });
  // 右：実行結果
  s2.addText("実行結果（ターミナル出力）", { x: 6.95, y: 1.44, w: 5.8, h: 0.34, fontFace: HF, fontSize: 14, bold: true, color: TEAL, margin: 0 });
  s2.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 6.9, y: 1.82, w: 5.85, h: 2.98, rectRadius: 0.1, fill: { color: DARK }, line: { color: "223255", width: 1 }, shadow: shadow() });
  s2.addText(termRuns(c.termLines), { x: 7.12, y: 1.95, w: 5.48, h: 2.74, fontFace: MONO, fontSize: 10.5, color: "CFE0F0", lineSpacingMultiple: 1.1, margin: 0, valign: "top" });
  s2.addText(noteRuns(c.resultNotes, TEAL), { x: 6.95, y: 4.93, w: 5.8, h: 1.98, fontFace: BF, fontSize: 12, color: MUTED, lineSpacingMultiple: 1.12, margin: 0, valign: "top" });
  // 下：深掘り 帯
  s2.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.55, y: 6.93, w: 12.2, h: 0.46, rectRadius: 0.08, fill: { color: DARK } });
  s2.addText([{ text: "深掘り　", options: { bold: true, color: MINT } }, { text: c.deep, options: { color: "E6EEF8" } }], { x: 0.85, y: 6.93, w: 12.0, h: 0.46, fontFace: BF, fontSize: 12.5, valign: "middle", margin: 0 });
}

// ============================================================
// 0. タイトルスライド
// ============================================================
let s = pres.addSlide();
s.background = { color: DARK };
s.addShape(pres.shapes.OVAL, { x: 9.6, y: -1.6, w: 5.5, h: 5.5, fill: { color: DARK2 } });
s.addShape(pres.shapes.OVAL, { x: 10.5, y: -0.7, w: 3.7, h: 3.7, fill: { color: BLUE, transparency: 35 } });
s.addShape(pres.shapes.OVAL, { x: 11.2, y: 0.0, w: 2.3, h: 2.3, fill: { color: TEAL, transparency: 20 } });

s.addText("大学教材 ｜ 学部中級", { x: 0.9, y: 1.6, w: 8, h: 0.4, fontFace: BF, fontSize: 15, color: MINT, charSpacing: 2 });
s.addText("Transformer を一から作る", { x: 0.85, y: 2.1, w: 11, h: 1.2, fontFace: HF, fontSize: 50, bold: true, color: WHITE });
s.addText("文字レベル言語モデルで学ぶ深層学習", { x: 0.9, y: 3.35, w: 11, h: 0.7, fontFace: HF, fontSize: 26, color: "CFE0F0" });
s.addShape(pres.shapes.LINE, { x: 0.95, y: 4.35, w: 3.4, h: 0, line: { color: MINT, width: 3 } });
s.addText([
  { text: "数式  ", options: { color: MINT, bold: true } },
  { text: "→  NumPyで実装  →  PyTorchで学習  →  文章生成  ", options: { color: "CFE0F0" } },
  { text: "→  ChatGPT風に対話！", options: { color: MINT, bold: true } },
], { x: 0.95, y: 4.6, w: 11.5, h: 0.5, fontFace: BF, fontSize: 18 });
s.addText("01 トークナイザ → 02 Attention → 03 Transformer → 04 学習 → 05 可視化 → 06 文章生成 → 07 対話", {
  x: 0.95, y: 6.55, w: 11, h: 0.4, fontFace: BF, fontSize: 13, color: "8FA6C4" });

// ============================================================
// 1. コース全体像（7モジュール）
// ============================================================
s = pres.addSlide();
s.background = { color: LIGHT };
header(s, "0", "このコースで作るもの", "ゴール：文字を1つずつ予測して文章を生成する小さなGPTを自作し、ChatGPT風に動かす");

const steps = [
  ["01", "トークン化", "文字↔ID", BLUE],
  ["02", "Attention", "文脈を見る", TEAL],
  ["03", "Transformer", "GPTを組む", "2E6E8E"],
  ["04", "学習", "実際に訓練", MINT],
  ["05", "可視化", "注意を見る", BLUE],
  ["06", "文章生成", "本格生成", "C28A2B"],
  ["07", "対話", "ChatGPT風", TEAL],
];
const bw = 1.65, gap = 0.14;
steps.forEach((st, i) => {
  const x = 0.4 + i * (bw + gap);
  card(s, x, 1.65, bw, 2.7);
  s.addShape(pres.shapes.OVAL, { x: x + (bw - 0.7) / 2, y: 1.9, w: 0.7, h: 0.7, fill: { color: st[3] } });
  s.addText(st[0], { x: x + (bw - 0.7) / 2, y: 1.9, w: 0.7, h: 0.7, align: "center", valign: "middle",
    fontFace: HF, fontSize: 18, bold: true, color: WHITE, margin: 0 });
  s.addText(st[1], { x: x + 0.1, y: 2.8, w: bw - 0.2, h: 0.45, align: "center",
    fontFace: HF, fontSize: 15, bold: true, color: INK, margin: 0 });
  s.addText(st[2], { x: x + 0.1, y: 3.3, w: bw - 0.2, h: 0.8, align: "center",
    fontFace: BF, fontSize: 12, color: MUTED, margin: 0 });
  if (i < steps.length - 1)
    s.addText("›", { x: x + bw - 0.02, y: 2.5, w: gap + 0.04, h: 0.6, align: "center",
      fontFace: HF, fontSize: 24, bold: true, color: "B9C6D9", margin: 0 });
});

card(s, 0.4, 4.6, 12.5, 1.0, "EAF3F1");
s.addText([
  { text: "設計思想：  ", options: { bold: true, color: TEAL } },
  { text: "NumPy版（01〜03）で中身を見る → PyTorch版（04〜07）で学習＆応用。全モジュール共通のGPTクラス（model.py）を使用。", options: { color: INK } },
], { x: 0.7, y: 4.7, w: 12, h: 0.8, fontFace: BF, fontSize: 15, valign: "middle" });

card(s, 0.4, 5.85, 12.5, 1.0, DARK);
s.addText([
  { text: "データ：  ", options: { bold: true, color: MINT } },
  { text: "太宰治「走れメロス」（青空文庫）を最初から最後まで使用。06 で複数作品にスケールアップ、07 で対話形式にアレンジ。", options: { color: "CFE0F0" } },
], { x: 0.7, y: 5.95, w: 12, h: 0.8, fontFace: BF, fontSize: 15, valign: "middle" });

// ============================================================
// 2. 言語モデルとは（01）
// ============================================================
s = pres.addSlide();
s.background = { color: LIGHT };
header(s, "1", "言語モデル ＝ 次の1文字を当てるゲーム", "確率モデル：これまでの文字列から「次に来る文字」の確率を予測する");

card(s, 0.6, 1.7, 7.0, 5.1);
s.addText("入力（これまでの文字）", { x: 0.95, y: 1.95, w: 6, h: 0.4, fontFace: HF, fontSize: 15, bold: true, color: MUTED, margin: 0 });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.95, y: 2.45, w: 5.2, h: 0.7, rectRadius: 0.08, fill: { color: CODEBG } });
s.addText("「メロスは激怒し」", { x: 0.95, y: 2.45, w: 5.2, h: 0.7, align: "center", valign: "middle", fontFace: MONO, fontSize: 22, color: MINT, margin: 0 });
s.addText("↓  モデルが予測", { x: 0.95, y: 3.35, w: 6, h: 0.4, fontFace: BF, fontSize: 14, color: MUTED, margin: 0 });

const preds = [["た", 0.72], ["て", 0.11], ["な", 0.05], ["、", 0.04]];
preds.forEach((p, i) => {
  const y = 3.95 + i * 0.62;
  s.addText("「" + p[0] + "」", { x: 0.95, y, w: 1.0, h: 0.5, fontFace: HF, fontSize: 18, bold: true, color: INK, margin: 0, valign: "middle" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 2.0, y: y + 0.08, w: 3.6 * p[1], h: 0.34, rectRadius: 0.05, fill: { color: i === 0 ? TEAL : "AFCBD8" } });
  s.addText((p[1] * 100).toFixed(0) + "%", { x: 2.0 + 3.6 * p[1] + 0.1, y, w: 1, h: 0.5, fontFace: BF, fontSize: 14, color: MUTED, margin: 0, valign: "middle" });
});

card(s, 7.9, 1.7, 4.8, 5.1, DARK);
s.addText("ここがポイント", { x: 8.2, y: 2.0, w: 4.2, h: 0.4, fontFace: HF, fontSize: 16, bold: true, color: MINT, margin: 0 });
s.addText([
  { text: "「次の1文字当て」を ", options: { breakLine: true } },
  { text: "何百万回も繰り返す", options: { bold: true, color: MINT, breakLine: true } },
  { text: "と、文法・言い回し・話の流れまで自然に身についていく。", options: { breakLine: true } },
  { text: " ", options: { fontSize: 8, breakLine: true } },
  { text: "GPT もこの単純な仕組みの巨大版にすぎない。", options: { color: "CFE0F0" } },
], { x: 8.2, y: 2.6, w: 4.2, h: 4.0, fontFace: BF, fontSize: 16, color: WHITE, lineSpacingMultiple: 1.2, margin: 0 });

// ============================================================
// 3. トークン化と埋め込み（01）
// ============================================================
s = pres.addSlide();
s.background = { color: LIGHT };
header(s, "1", "トークン化と埋め込み", "文字 → 整数ID → ベクトル。モデルが文字を計算で扱えるようにする2段階の変換");

card(s, 0.6, 1.75, 12.1, 2.0);
s.addText("「メロス」", { x: 0.9, y: 2.1, w: 2.0, h: 0.9, align: "center", valign: "middle", fontFace: HF, fontSize: 28, bold: true, color: INK, margin: 0 });
s.addText("encode →", { x: 2.9, y: 2.1, w: 1.8, h: 0.9, align: "center", valign: "middle", fontFace: MONO, fontSize: 18, color: TEAL, margin: 0 });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 4.7, y: 2.2, w: 2.8, h: 0.7, rectRadius: 0.08, fill: { color: CODEBG } });
s.addText("[42, 71, 15]", { x: 4.7, y: 2.2, w: 2.8, h: 0.7, align: "center", valign: "middle", fontFace: MONO, fontSize: 22, color: MINT, margin: 0 });
s.addText("← decode", { x: 7.6, y: 2.1, w: 1.8, h: 0.9, align: "center", valign: "middle", fontFace: MONO, fontSize: 18, color: BLUE, margin: 0 });
s.addText("「メロス」", { x: 9.5, y: 2.1, w: 2.5, h: 0.9, align: "center", valign: "middle", fontFace: HF, fontSize: 28, bold: true, color: INK, margin: 0 });

// 下段: 語彙 + stoi/itos + 埋め込み
card(s, 0.6, 4.05, 3.75, 2.75, "EAF3F1");
s.addText("語彙（vocabulary）", { x: 0.85, y: 4.25, w: 3.3, h: 0.4, fontFace: HF, fontSize: 16, bold: true, color: TEAL, margin: 0 });
s.addText([
  { text: "コーパスに出てくる", options: { breakLine: true } },
  { text: "ユニークな文字の集合", options: { bold: true, color: INK, breakLine: true } },
  { text: " ", options: { fontSize: 6, breakLine: true } },
  { text: "stoi : 文字 → ID", options: { fontFace: MONO, fontSize: 13, breakLine: true } },
  { text: "itos : ID → 文字", options: { fontFace: MONO, fontSize: 13 } },
], { x: 0.85, y: 4.75, w: 3.3, h: 1.8, fontFace: BF, fontSize: 14, color: INK, margin: 0, lineSpacingMultiple: 1.2 });

card(s, 4.6, 4.05, 4.0, 2.75, DARK);
s.addText("埋め込み（Embedding）", { x: 4.85, y: 4.25, w: 3.5, h: 0.4, fontFace: HF, fontSize: 16, bold: true, color: MINT, margin: 0 });
s.addText([
  { text: "整数IDのままでは計算できない。", options: { color: "CFE0F0", breakLine: true } },
  { text: "各文字に", options: { color: "CFE0F0" } },
  { text: " d次元のベクトル ", options: { bold: true, color: MINT } },
  { text: "を割り当てる。", options: { color: "CFE0F0", breakLine: true } },
  { text: " ", options: { fontSize: 6, breakLine: true } },
  { text: "ID 42 → [0.12, -0.33, 0.71, …]", options: { fontFace: MONO, fontSize: 12, color: "9FB6D4", breakLine: true } },
  { text: " ", options: { fontSize: 4, breakLine: true } },
  { text: "このベクトルも学習で更新される。", options: { color: "CFE0F0", fontSize: 12, italic: true } },
], { x: 4.85, y: 4.75, w: 3.5, h: 1.8, fontFace: BF, fontSize: 14, color: WHITE, margin: 0, lineSpacingMultiple: 1.15 });

card(s, 8.85, 4.05, 3.85, 2.75);
s.addText("位置埋め込み", { x: 9.1, y: 4.25, w: 3.4, h: 0.4, fontFace: HF, fontSize: 16, bold: true, color: BLUE, margin: 0 });
s.addText([
  { text: "Attentionは文字の順序を区別できない。", options: { breakLine: true } },
  { text: "位置ごとのベクトル", options: { bold: true, color: BLUE } },
  { text: "を足して「何番目か」を教える。", options: { breakLine: true } },
  { text: " ", options: { fontSize: 6, breakLine: true } },
  { text: "トークン埋め込み ＋ 位置埋め込み → Transformerへ入力", options: { fontSize: 12, color: MUTED, italic: true } },
], { x: 9.1, y: 4.75, w: 3.4, h: 1.8, fontFace: BF, fontSize: 14, color: INK, margin: 0, lineSpacingMultiple: 1.15 });

codeSlide("1");   // 01 トークナイザのコード解説＋実行結果

// ============================================================
// 4. Self-Attention（Q/K/V + 因果マスク）（02）
// ============================================================
s = pres.addSlide();
s.background = { color: LIGHT };
header(s, "2", "Self-Attention ― 文脈を見る仕組み", "各文字が「どの文字に注目すべきか」を自分で決める。Transformerの心臓部");

s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.7, w: 12.1, h: 0.85, rectRadius: 0.1, fill: { color: CODEBG } });
s.addText([
  { text: "Attention(Q, K, V) = softmax(", options: { color: WHITE } },
  { text: "Q Kᵀ / √d", options: { color: MINT, bold: true } },
  { text: ") ", options: { color: WHITE } },
  { text: "V", options: { color: "FFD27A", bold: true } },
], { x: 0.6, y: 1.7, w: 12.1, h: 0.85, align: "center", valign: "middle", fontFace: MONO, fontSize: 26, margin: 0 });

const qkv = [
  ["Q", "クエリ", "「何を探している？」", TEAL],
  ["K", "キー", "「私は何者？」見出し", BLUE],
  ["V", "バリュー", "渡す情報の中身", "C28A2B"],
];
qkv.forEach((q, i) => {
  const x = 0.6 + i * 4.1;
  card(s, x, 2.8, 3.85, 1.45);
  s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: 3.0, w: 0.65, h: 0.65, fill: { color: q[3] } });
  s.addText(q[0], { x: x + 0.25, y: 3.0, w: 0.65, h: 0.65, align: "center", valign: "middle", fontFace: HF, fontSize: 24, bold: true, color: WHITE, margin: 0 });
  s.addText(q[1], { x: x + 1.05, y: 3.0, w: 2.5, h: 0.4, fontFace: HF, fontSize: 16, bold: true, color: INK, margin: 0, valign: "middle" });
  s.addText(q[2], { x: x + 0.3, y: 3.7, w: 3.3, h: 0.45, fontFace: BF, fontSize: 13, color: MUTED, margin: 0 });
});

// 因果マスク（下半分）
card(s, 0.6, 4.5, 6.0, 2.6);
s.addText("因果マスク（Causal Mask）", { x: 0.85, y: 4.65, w: 5, h: 0.35, fontFace: HF, fontSize: 15, bold: true, color: INK, margin: 0 });
s.addText("未来の文字は見せない → スコアを −∞ にして softmax で 0 にする", { x: 0.85, y: 4.98, w: 5.5, h: 0.3, fontFace: BF, fontSize: 11.5, color: MUTED, margin: 0 });
const T = 4, cell = 0.55, ox = 1.2, oy = 5.45;
for (let i = 0; i < T; i++) {
  for (let j = 0; j < T; j++) {
    const masked = j > i;
    s.addShape(pres.shapes.RECTANGLE, { x: ox + j * cell, y: oy + i * cell, w: cell - 0.04, h: cell - 0.04,
      fill: { color: masked ? "D7DEEA" : TEAL }, line: { color: WHITE, width: 2 } });
    s.addText(masked ? "✕" : "✓", { x: ox + j * cell, y: oy + i * cell, w: cell - 0.04, h: cell - 0.04,
      align: "center", valign: "middle", fontFace: HF, fontSize: 14, bold: true, color: masked ? "8B97A8" : WHITE, margin: 0 });
  }
}
s.addText("見てよい／隠す（未来）→", { x: ox - 0.1, y: oy + T * cell + 0.05, w: 3, h: 0.3, fontFace: BF, fontSize: 10, color: MUTED, margin: 0 });

card(s, 6.85, 4.5, 5.85, 2.6, "EAF3F1");
s.addText("計算の流れ", { x: 7.1, y: 4.65, w: 5, h: 0.35, fontFace: HF, fontSize: 15, bold: true, color: TEAL, margin: 0 });
s.addText([
  { text: "① QとKの内積 → 類似度スコア", options: { breakLine: true } },
  { text: "② √d で割る（スケーリング）", options: { breakLine: true } },
  { text: "③ 因果マスク → 未来を −∞ に", options: { breakLine: true } },
  { text: "④ softmax → 合計1の重みに", options: { breakLine: true } },
  { text: "⑤ 重みで V を混ぜ合わせる", options: { breakLine: true } },
  { text: " ", options: { fontSize: 6, breakLine: true } },
  { text: "Multi-Head: 上記を複数ヘッドで並列実行し結合", options: { fontSize: 12, italic: true, color: MUTED } },
], { x: 7.1, y: 5.05, w: 5.3, h: 2.0, fontFace: BF, fontSize: 14, color: INK, margin: 0, lineSpacingMultiple: 1.15 });

codeSlide("2");   // 02 Self-Attention のコード解説＋実行結果

// ============================================================
// 5. Transformer全体像（03）
// ============================================================
s = pres.addSlide();
s.background = { color: LIGHT };
header(s, "3", "Transformer の全体像（GPT型）", "Attentionを含む「ブロック」を積み重ねたものが Transformer");

const cx = 1.2, cwid = 4.6;
function flow(y, h, text, fill, txtcol) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: cx, y, w: cwid, h, rectRadius: 0.06, fill: { color: fill }, line: { color: "E3E9F2", width: 1 } });
  s.addText(text, { x: cx, y, w: cwid, h, align: "center", valign: "middle", fontFace: HF, fontSize: 14.5, bold: true, color: txtcol || INK, margin: 0 });
}
function arrow(y) {
  s.addText("↓", { x: cx, y, w: cwid, h: 0.28, align: "center", fontFace: HF, fontSize: 16, color: MUTED, margin: 0 });
}
flow(1.65, 0.5, "文字ID列", "DCE6F2");
arrow(2.17);
flow(2.48, 0.55, "トークン埋め込み ＋ 位置埋め込み", BLUE, WHITE);
arrow(3.06);
flow(3.36, 1.55, "", "EAF3F1");
s.addShape(pres.shapes.RECTANGLE, { x: cx, y: 3.36, w: 0.1, h: 1.55, fill: { color: TEAL } });
s.addText([
  { text: "Transformer ブロック  × N層", options: { bold: true, color: TEAL, breakLine: true } },
  { text: "LayerNorm → Self-Attention → ＋残差", options: { fontSize: 11.5, color: INK, breakLine: true } },
  { text: "LayerNorm → Feed-Forward → ＋残差", options: { fontSize: 11.5, color: INK } },
], { x: cx + 0.25, y: 3.5, w: cwid - 0.4, h: 1.3, valign: "middle", fontFace: BF, fontSize: 14, margin: 0, lineSpacingMultiple: 1.2 });
arrow(4.95);
flow(5.25, 0.55, "出力層 → 次の文字の確率", MINT, "11324A");

const notes = [
  ["埋め込み", "トークン埋め込み（文字→ベクトル）と位置埋め込み（何番目か）を加算。どちらも学習で更新される。", BLUE],
  ["残差接続  x = x + f(x)", "勾配が層を飛び越えて流れる。深くしても学習が壊れにくい。", TEAL],
  ["Feed-Forward (D_FF=4×D_MODEL)", "各位置で独立に2層の全結合＋GELUを通す。表現力を上げる。", "2E6E8E"],
];
notes.forEach((n, i) => {
  const y = 1.7 + i * 1.72;
  card(s, 6.4, y, 6.3, 1.5);
  s.addShape(pres.shapes.RECTANGLE, { x: 6.4, y, w: 0.12, h: 1.5, fill: { color: n[2] } });
  s.addText(n[0], { x: 6.7, y: y + 0.15, w: 5.8, h: 0.45, fontFace: HF, fontSize: 17, bold: true, color: INK, margin: 0 });
  s.addText(n[1], { x: 6.7, y: y + 0.62, w: 5.8, h: 0.8, fontFace: BF, fontSize: 13.5, color: MUTED, margin: 0, lineSpacingMultiple: 1.1 });
});

codeSlide("3");   // 03 順伝播のコード解説＋実行結果

// ============================================================
// 6. 学習の仕組み ＋ 過学習（04）
// ============================================================
s = pres.addSlide();
s.background = { color: LIGHT };
header(s, "4", "学習の仕組み ＋ 過学習", "入力xを1文字ずらしたもの＝正解y。各位置で「次の文字当て」をする");

card(s, 0.6, 1.7, 12.1, 1.6);
s.addText("入力 x", { x: 0.85, y: 1.85, w: 1.5, h: 0.4, fontFace: HF, fontSize: 13, bold: true, color: MUTED, margin: 0 });
const xs = ["メ", "ロ", "ス", "は", "激"];
const ys = ["ロ", "ス", "は", "激", "怒"];
xs.forEach((c, i) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 2.3 + i * 0.95, y: 1.8, w: 0.8, h: 0.5, rectRadius: 0.05, fill: { color: DARK2 } });
  s.addText(c, { x: 2.3 + i * 0.95, y: 1.8, w: 0.8, h: 0.5, align: "center", valign: "middle", fontFace: HF, fontSize: 18, bold: true, color: WHITE, margin: 0 });
});
s.addText("正解 y", { x: 0.85, y: 2.55, w: 1.5, h: 0.4, fontFace: HF, fontSize: 13, bold: true, color: MUTED, margin: 0 });
ys.forEach((c, i) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 2.3 + i * 0.95, y: 2.55, w: 0.8, h: 0.5, rectRadius: 0.05, fill: { color: TEAL } });
  s.addText(c, { x: 2.3 + i * 0.95, y: 2.55, w: 0.8, h: 0.5, align: "center", valign: "middle", fontFace: HF, fontSize: 18, bold: true, color: WHITE, margin: 0 });
});
s.addText("y は x を1文字ずらしただけ", { x: 7.5, y: 2.15, w: 4.9, h: 0.5, valign: "middle", fontFace: BF, fontSize: 14, italic: true, color: MUTED, margin: 0 });

const loop = [
  ["①", "予測", "次文字の確率を出す", BLUE],
  ["②", "損失", "交差エントロピーで測る", TEAL],
  ["③", "逆伝播", "勾配を計算", "2E6E8E"],
  ["④", "更新", "パラメータ更新", MINT],
];
loop.forEach((l, i) => {
  const x = 0.6 + i * 3.05;
  card(s, x, 3.6, 2.85, 1.55);
  s.addShape(pres.shapes.OVAL, { x: x + 0.2, y: 3.8, w: 0.6, h: 0.6, fill: { color: l[3] } });
  s.addText(l[0], { x: x + 0.2, y: 3.8, w: 0.6, h: 0.6, align: "center", valign: "middle", fontFace: HF, fontSize: 18, bold: true, color: WHITE, margin: 0 });
  s.addText(l[1], { x: x + 0.9, y: 3.82, w: 1.7, h: 0.55, valign: "middle", fontFace: HF, fontSize: 15, bold: true, color: INK, margin: 0 });
  s.addText(l[2], { x: x + 0.25, y: 4.4, w: 2.4, h: 0.65, fontFace: BF, fontSize: 12, color: MUTED, margin: 0 });
});

// 過学習
card(s, 0.6, 5.4, 12.1, 1.75, "12224A");
s.addText("過学習（overfitting）に注意！", { x: 0.9, y: 5.55, w: 11, h: 0.4, fontFace: HF, fontSize: 17, bold: true, color: MINT, margin: 0 });
s.addText([
  { text: "train loss ↓ なのに val loss ↑  = 訓練データを丸暗記して、未知のデータに対応できなくなっている。", options: { color: "E6EEF8", breakLine: true } },
  { text: "確認方法: データを 訓練90% / 検証10% に分割し、両方の loss を監視する。  対策: Dropout（ランダムに一部を無効化）、データを増やす。", options: { color: "9FB6D4", fontSize: 13 } },
], { x: 0.9, y: 6.0, w: 11.5, h: 1.0, fontFace: BF, fontSize: 14.5, margin: 0, lineSpacingMultiple: 1.2 });

// ============================================================
// 7. 文章生成 ＋ temperature（04）
// ============================================================
s = pres.addSlide();
s.background = { color: LIGHT };
header(s, "4", "文章生成 ― 1文字ずつ書いていく", "学習後のモデルは「予測した文字を入力に継ぎ足す」を繰り返す（自己回帰生成）");

card(s, 0.6, 1.8, 7.4, 5.0);
const gen = ["メロス", "メロスは", "メロスは激", "メロスは激怒", "メロスは激怒し"];
gen.forEach((g, i) => {
  const y = 2.05 + i * 0.9;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.95, y, w: 4.6, h: 0.62, rectRadius: 0.06, fill: { color: i === gen.length - 1 ? "EAF3F1" : CARD }, line: { color: "E3E9F2", width: 1 } });
  s.addText("「" + g + "」", { x: 1.1, y, w: 4.3, h: 0.62, valign: "middle", fontFace: HF, fontSize: 19, bold: true, color: INK, margin: 0 });
  if (i < gen.length - 1) {
    s.addText("＋", { x: 5.65, y, w: 0.5, h: 0.62, align: "center", valign: "middle", fontFace: HF, fontSize: 16, color: TEAL, margin: 0 });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 6.2, y: y + 0.06, w: 0.7, h: 0.5, rectRadius: 0.05, fill: { color: TEAL } });
    s.addText(gen[i + 1].slice(-1), { x: 6.2, y: y + 0.06, w: 0.7, h: 0.5, align: "center", valign: "middle", fontFace: HF, fontSize: 18, bold: true, color: WHITE, margin: 0 });
  }
});

card(s, 8.3, 1.8, 4.4, 5.0, DARK);
s.addText("temperature（温度）", { x: 8.6, y: 2.05, w: 3.9, h: 0.4, fontFace: HF, fontSize: 17, bold: true, color: MINT, margin: 0 });
s.addText("生成の「大胆さ」を調整するつまみ", { x: 8.6, y: 2.5, w: 3.9, h: 0.4, fontFace: BF, fontSize: 13, color: "9FB6D4", margin: 0 });
const temps = [["低い (0.5)", "無難・繰り返しがち", "9FB6D4"], ["標準 (1.0)", "バランス", MINT], ["高い (1.5)", "多様だが乱れやすい", "F0B45C"]];
temps.forEach((t, i) => {
  const y = 3.15 + i * 1.15;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.6, y, w: 3.8, h: 0.95, rectRadius: 0.06, fill: { color: DARK2 } });
  s.addText(t[0], { x: 8.8, y: y + 0.12, w: 3.4, h: 0.4, fontFace: HF, fontSize: 15, bold: true, color: t[2], margin: 0 });
  s.addText(t[1], { x: 8.8, y: y + 0.5, w: 3.4, h: 0.4, fontFace: BF, fontSize: 12.5, color: "CFE0F0", margin: 0 });
});

codeSlide("4");   // 04 学習ループのコード解説＋実行結果

// ============================================================
// 8. Attentionの本質（連想記憶）（05）
// ============================================================
s = pres.addSlide();
s.background = { color: LIGHT };
header(s, "5", "Attentionの本質 ― 暗記やif文と何が違う？", "毎回ランダムな問題（暗記不能）を、入力から「探して取り出す」ことで解く");

card(s, 0.6, 1.7, 6.5, 5.1);
s.addText("毎回ランダムに作る問題（同じ問題は二度と出ない）", { x: 0.9, y: 1.95, w: 6, h: 0.4, fontFace: HF, fontSize: 13.5, bold: true, color: MUTED, margin: 0 });

const seq = "f7,a9,d2,b8;a".split("");
const matchedIdx = 4, queryIdx = 12;
const cw = 0.4, step = 0.45, sx = 0.9, cy = 3.15;
const qx = sx + queryIdx * step + cw / 2;
const mx = sx + matchedIdx * step + cw / 2;
const yarc = cy - 0.4;
s.addText("質問『a』→ 一致するキーを検索 → 値『9』を取り出す", { x: 0.9, y: yarc - 0.5, w: 6.2, h: 0.4, align: "center", fontFace: BF, fontSize: 13, bold: true, color: TEAL, margin: 0 });
s.addShape(pres.shapes.LINE, { x: mx, y: yarc, w: qx - mx, h: 0, line: { color: TEAL, width: 2.5 } });
s.addShape(pres.shapes.LINE, { x: qx, y: yarc, w: 0, h: 0.4, line: { color: TEAL, width: 2.5 } });
s.addShape(pres.shapes.LINE, { x: mx, y: yarc, w: 0, h: 0.4, line: { color: TEAL, width: 2.5 } });
s.addText("▼", { x: mx - 0.2, y: yarc + 0.18, w: 0.4, h: 0.3, align: "center", fontFace: HF, fontSize: 13, bold: true, color: TEAL, margin: 0 });
seq.forEach((ch, i) => {
  const x = sx + i * step;
  const isQ = i === queryIdx, isM = i === matchedIdx;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: cy, w: cw, h: 0.55, rectRadius: 0.05,
    fill: { color: isQ ? TEAL : isM ? "C28A2B" : CARD }, line: { color: "DCE4EF", width: 1 } });
  s.addText(ch, { x, y: cy, w: cw, h: 0.55, align: "center", valign: "middle", fontFace: MONO, fontSize: 16, bold: (isQ || isM), color: (isQ || isM) ? WHITE : INK, margin: 0 });
});
s.addText("未知の問題でも", { x: 0.9, y: 4.2, w: 6, h: 0.35, fontFace: HF, fontSize: 14, bold: true, color: INK, margin: 0 });
s.addText("100%", { x: 0.85, y: 4.55, w: 2.4, h: 1.0, fontFace: HF, fontSize: 54, bold: true, color: TEAL, margin: 0, valign: "middle" });
s.addText([
  { text: "正答率", options: { bold: true, color: INK, breakLine: true } },
  { text: "（毎回 新しい問題で）", options: { fontSize: 11, color: MUTED } },
], { x: 3.2, y: 4.55, w: 3.7, h: 1.0, fontFace: BF, fontSize: 15, valign: "middle", margin: 0 });
s.addText("Attention重みの可視化で「一致するキーの値に注目している」ことが見える", { x: 0.9, y: 5.7, w: 6.2, h: 0.7, fontFace: BF, fontSize: 11.5, italic: true, color: MUTED, margin: 0, lineSpacingMultiple: 1.1 });

card(s, 7.3, 1.7, 5.4, 5.1, DARK);
s.addText("なぜ「暗記」や if文 ではダメ？", { x: 7.6, y: 1.95, w: 4.8, h: 0.45, fontFace: HF, fontSize: 17, bold: true, color: MINT, margin: 0 });
const why = [
  "キーと値の対応は毎回バラバラ。どれを問われるかも毎回違う。",
  "同じ問題は二度と出ない → 暗記も if文も 原理的に不可能。",
  "なのに未知の問題で正答率100% → 「探して取り出す」手順そのものを学んだ。",
];
why.forEach((t, i) => {
  const y = 2.55 + i * 0.92;
  s.addShape(pres.shapes.OVAL, { x: 7.6, y: y + 0.02, w: 0.38, h: 0.38, fill: { color: TEAL } });
  s.addText(String(i + 1), { x: 7.6, y: y + 0.02, w: 0.38, h: 0.38, align: "center", valign: "middle", fontFace: HF, fontSize: 13, bold: true, color: WHITE, margin: 0 });
  s.addText(t, { x: 8.1, y, w: 4.35, h: 0.85, fontFace: BF, fontSize: 13.5, color: "E6EEF8", margin: 0, lineSpacingMultiple: 1.1 });
});
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.6, y: 5.45, w: 4.8, h: 1.1, rectRadius: 0.08, fill: { color: TEAL } });
s.addText([
  { text: "Q（問い）→ K（見出し）に一致 → V（中身）を取り出す。", options: { bold: true, color: WHITE, breakLine: true } },
  { text: "ChatGPTがプロンプトの情報を使えるのも同じ＝文脈内検索。", options: { color: "E8FFFA", fontSize: 12 } },
], { x: 7.85, y: 5.45, w: 4.3, h: 1.1, valign: "middle", fontFace: BF, fontSize: 13.5, margin: 0, lineSpacingMultiple: 1.15 });

codeSlide("5");   // 05 連想記憶＆可視化のコード解説＋実行結果

// ============================================================
// 9. 本格的な文章生成（06）
// ============================================================
s = pres.addSlide();
s.background = { color: LIGHT };
header(s, "6", "本格的な文章生成 ― 学習で文章が\"育つ\"", "太宰治の複数作品（~5万字）で学習。やることは「次の1文字予測」だけ");

const stages = [
  ["学習前", "step 0", "C0564B",
   "メロスは痴北極尚応僻セ墓辛嗇躊景互皇申煽メ婿朗済追ョ浦愛文欺魅截譲射落ぐ庇皆曲束頗駭妄梅歩宅藁朝柵謂惨颯影果…",
   "ランダムな記号の羅列（でたらめ）"],
  ["学習の途中", "step 1000", "C28A2B",
   "メロスは、深い官に泣きなった。陽がりの佳い。むだ。とてられたと、と笑んだ。…「よ。」「おままぬの無いいない。」",
   "かな・助詞・かぎ括弧「」が現れ、日本語らしくなってくる"],
  ["学習後", "step 4000", TEAL,
   "メロスは、ほど登岸の交番呼び、まっぱれ、下役を上った。同じ様が、羊とたちには、まだして、首を振って、一週間も…",
   "単語・文の断片に。作品の言い回しも出現"],
];
stages.forEach((st, i) => {
  const y = 1.6 + i * 1.55;
  card(s, 0.6, y, 12.1, 1.4);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.85, y: y + 0.2, w: 1.7, h: 1.0, rectRadius: 0.08, fill: { color: st[2] } });
  s.addText([
    { text: st[0], options: { bold: true, breakLine: true } },
    { text: st[1], options: { fontSize: 12, color: "F0F4F8" } },
  ], { x: 0.85, y: y + 0.2, w: 1.7, h: 1.0, align: "center", valign: "middle", fontFace: HF, fontSize: 16, color: WHITE, margin: 0, lineSpacingMultiple: 1.1 });
  s.addText(st[3], { x: 2.75, y: y + 0.16, w: 9.7, h: 0.82, fontFace: BF, fontSize: 13.5, color: INK, margin: 0, lineSpacingMultiple: 1.15 });
  s.addText([
    { text: "→ ", options: { color: st[2], bold: true } },
    { text: st[4], options: { color: MUTED } },
  ], { x: 2.75, y: y + 0.98, w: 9.7, h: 0.32, fontFace: BF, fontSize: 11.5, italic: true, margin: 0 });
});

s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 6.35, w: 12.1, h: 0.75, rectRadius: 0.08, fill: { color: DARK } });
s.addText([
  { text: "これが「AIが言葉の規則を学んでいる」証拠。", options: { bold: true, color: MINT } },
  { text: "  暗記でもif文でもない。この“次の1文字予測”を巨大にしたものが ChatGPT → 次のスライドで種明かし！", options: { color: "E6EEF8" } },
], { x: 0.6, y: 6.35, w: 12.1, h: 0.75, align: "center", valign: "middle", fontFace: BF, fontSize: 14, margin: 0 });

codeSlide("6");   // 06 本格生成のコード解説＋実行結果

// ============================================================
// 10. ChatGPT風（フィナーレ）（07）
// ============================================================
s = pres.addSlide();
s.background = { color: LIGHT };
header(s, "7", "ChatGPT風に動かす ― 種明かし（フィナーレ）", "中身は今まで作ったGPTと同じ。「データの形」と「対話ループ」を足すだけ");

card(s, 0.6, 1.7, 6.4, 5.1, "ECF1F8");
function bubble(y, w, txt, mine, h) {
  const x = mine ? (0.6 + 6.4 - 0.35 - w) : 0.95;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12,
    fill: { color: mine ? TEAL : CARD }, line: { color: mine ? TEAL : "DCE4EF", width: 1 }, shadow: shadow() });
  s.addText(txt, { x: x + 0.2, y, w: w - 0.4, h, valign: "middle", fontFace: BF, fontSize: 14.5,
    color: mine ? WHITE : INK, margin: 0, lineSpacingMultiple: 1.1 });
}
bubble(2.05, 2.7, "こんにちは", true, 0.55);
bubble(2.75, 4.7, "こんにちは！きょうも がんばりましょう。", false, 0.7);
bubble(3.65, 2.3, "なまえは", true, 0.55);
bubble(4.35, 4.7, "わたしは ちいさな ことばの モデルです。", false, 0.7);
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.95, y: 5.45, w: 4.6, h: 0.7, rectRadius: 0.35, fill: { color: CARD }, line: { color: "C7D2E0", width: 1 } });
s.addText("メッセージを入力…", { x: 1.25, y: 5.45, w: 3.8, h: 0.7, valign: "middle", fontFace: BF, fontSize: 13, color: "9AA8BD", margin: 0 });
s.addShape(pres.shapes.OVAL, { x: 5.75, y: 5.45, w: 0.7, h: 0.7, fill: { color: TEAL } });
s.addText("↑", { x: 5.75, y: 5.45, w: 0.7, h: 0.7, align: "center", valign: "middle", fontFace: HF, fontSize: 22, bold: true, color: WHITE, margin: 0 });

card(s, 7.2, 1.7, 5.5, 5.1, DARK);
s.addText("ChatGPTとの違いは？", { x: 7.5, y: 1.95, w: 4.9, h: 0.45, fontFace: HF, fontSize: 18, bold: true, color: MINT, margin: 0 });

s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.5, y: 2.55, w: 4.9, h: 0.95, rectRadius: 0.08, fill: { color: CODEBG } });
s.addText([
  { text: "▶", options: { color: MINT, bold: true } },
  { text: "あなたの発言", options: { color: "CFE0F0" } },
  { text: "◀", options: { color: "FFD27A", bold: true } },
  { text: "AIの返事", options: { color: "CFE0F0" } },
  { text: "■", options: { color: "FF9F9F", bold: true } },
], { x: 7.5, y: 2.55, w: 4.9, h: 0.95, align: "center", valign: "middle", fontFace: MONO, fontSize: 16, margin: 0 });
s.addText("▶ユーザの番  ◀AIの番  ■会話の終わり", { x: 7.5, y: 3.5, w: 4.9, h: 0.35, align: "center", fontFace: BF, fontSize: 11.5, color: "8FA6C4", margin: 0 });

const adds = [
  ["① データの形を対話に", "質問→応答のペアを ▶◀■ で区切って学習させる"],
  ["② 対話ループを足す", "「▶入力◀」を渡し、■ が出るまで続きを書かせる"],
];
adds.forEach((a, i) => {
  const y = 4.0 + i * 0.95;
  s.addShape(pres.shapes.OVAL, { x: 7.5, y: y + 0.05, w: 0.4, h: 0.4, fill: { color: TEAL } });
  s.addText(String(i + 1), { x: 7.5, y: y + 0.05, w: 0.4, h: 0.4, align: "center", valign: "middle", fontFace: HF, fontSize: 14, bold: true, color: WHITE, margin: 0 });
  s.addText(a[0], { x: 8.05, y, w: 4.4, h: 0.4, fontFace: HF, fontSize: 14.5, bold: true, color: WHITE, margin: 0 });
  s.addText(a[1], { x: 8.05, y: y + 0.38, w: 4.4, h: 0.5, fontFace: BF, fontSize: 12, color: "9FB6D4", margin: 0 });
});
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.5, y: 6.0, w: 4.9, h: 0.65, rectRadius: 0.08, fill: { color: TEAL } });
s.addText("ChatGPT も骨組みは同じ。違うのは規模だけ。", { x: 7.5, y: 6.0, w: 4.9, h: 0.65, align: "center", valign: "middle", fontFace: HF, fontSize: 13.5, bold: true, color: WHITE, margin: 0 });

codeSlide("7");   // 07 対話ループのコード解説＋実行結果

// ============================================================
// 11. まとめ（結び・ダーク）
// ============================================================
s = pres.addSlide();
s.background = { color: DARK };
s.addShape(pres.shapes.OVAL, { x: -1.5, y: 4.5, w: 5, h: 5, fill: { color: DARK2 } });
s.addShape(pres.shapes.OVAL, { x: -0.6, y: 5.4, w: 3, h: 3, fill: { color: TEAL, transparency: 35 } });

s.addText("まとめ ＆ 次にやること", { x: 0.9, y: 0.7, w: 11, h: 0.8, fontFace: HF, fontSize: 34, bold: true, color: WHITE });
s.addShape(pres.shapes.LINE, { x: 0.95, y: 1.6, w: 3.0, h: 0, line: { color: MINT, width: 3 } });

const sums = [
  ["01 トークン化", "文字 ↔ ID、埋め込みベクトル"],
  ["02 Self-Attention", "softmax(QKᵀ/√d)V + 因果マスク"],
  ["03 Transformer", "埋め込み＋ブロック×N＋出力層"],
  ["04 学習と生成", "次文字当て → 損失 → 更新 → 生成"],
  ["05 Attentionの本質", "連想記憶で「探して取り出す」を可視化"],
  ["06 本格文章生成", "太宰治の文体が育つ過程を観察"],
  ["07 ChatGPT風", "データ形式＋対話ループ＝ChatGPTの骨組み"],
];
sums.forEach((m, i) => {
  const col = i < 4 ? 0 : 1;
  const row = i < 4 ? i : i - 4;
  const x = 0.9 + col * 6.1, y = 1.9 + row * 0.85;
  s.addShape(pres.shapes.OVAL, { x, y: y + 0.05, w: 0.4, h: 0.4, fill: { color: MINT } });
  s.addText("✓", { x, y: y + 0.05, w: 0.4, h: 0.4, align: "center", valign: "middle", fontFace: HF, fontSize: 14, bold: true, color: DARK, margin: 0 });
  s.addText([
    { text: m[0] + "  ", options: { bold: true, color: WHITE, fontSize: 14 } },
    { text: m[1], options: { color: "9FB6D4", fontSize: 12 } },
  ], { x: x + 0.55, y, w: 5.3, h: 0.55, valign: "middle", fontFace: BF, margin: 0 });
});

s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.9, y: 5.5, w: 11.5, h: 1.3, rectRadius: 0.1, fill: { color: TEAL } });
s.addText([
  { text: "▶ 手を動かそう：  ", options: { bold: true, color: WHITE } },
  { text: "code/ の 01〜07 を順に実行 ｜ exercises/練習問題.md（第1部〜第7部）", options: { color: "E8FFFA" } },
], { x: 1.2, y: 5.5, w: 11, h: 1.3, valign: "middle", fontFace: BF, fontSize: 15.5, margin: 0, lineSpacingMultiple: 1.2 });

// ---------- 出力 ----------
pres.writeFile({ fileName: "Transformer入門.pptx" }).then(f => console.log("生成完了:", f));
