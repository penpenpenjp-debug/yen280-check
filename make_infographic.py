"""X投稿「10年後 1ドル280円」ファクトチェックのインフォグラフィック作成。
数字は依頼文に書かれた値のみ。データ取得なし。出力: yen280_check.png (1600px幅)。
実行: py -I -X utf8 make_infographic.py
"""
import os
import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, Rectangle

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "yen280_check.png")
names = {f.name for f in fm.fontManager.ttflist}
for fn in ("Yu Gothic", "Meiryo"):
    if fn in names:
        plt.rcParams["font.family"] = fn
        break
plt.rcParams["axes.unicode_minus"] = False

W, H, DPI = 1600, 2600, 100
INK = "#1f2933"; SUB = "#52606d"; BG = "#f7f5f0"; LINE = "#cbd2d9"
C_TRI = "#b7791f"   # 判定 △
C_X = "#b83280"     # 判定 ×に近い△
C_O = "#2f855a"     # 判定 ○
NAVY = "#243b53"

fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, W); bg.set_ylim(H, 0); bg.axis("off")
R = fig.canvas.get_renderer()


def tw(s, fs, weight="normal"):
    t = bg.text(0, 0, s, fontsize=fs, fontweight=weight)
    w = t.get_window_extent(R).width
    t.remove()
    return w


def wrap(s, fs, maxw, weight="normal"):
    if "\n" in s:
        return [l for part in s.split("\n") for l in wrap(part, fs, maxw, weight)]
    lines, cur = [], ""
    for ch in s:
        if tw(cur + ch, fs, weight) > maxw and cur:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def put(x, y, s, fs, color=INK, weight="normal", maxw=None, lh=1.45, ha="left"):
    """y は上端。折り返して描画し、次の y を返す。"""
    lines = wrap(s, fs, maxw, weight) if maxw else s.split("\n")
    step = fs * DPI / 72 * lh
    for i, ln in enumerate(lines):
        bg.text(x, y + i * step, ln, fontsize=fs, color=color, fontweight=weight, ha=ha, va="top")
    return y + len(lines) * step


def lines_h(s, fs, maxw, lh=1.45):
    return len(wrap(s, fs, maxw)) * fs * DPI / 72 * lh


M = 50  # 左右余白

# ---- タイトル ----
y = 40
y = put(M, y, "「10年後 1ドル280円・GDP半減・国民負担率70%超」は本当か？", 33, NAVY, "bold", maxw=W - 2 * M, lh=1.3)
y = put(M, y + 6, "X投稿の検証（2026年12月）", 21, SUB)

# ---- 総合判定 ----
y += 22
bh = 215
bg.add_patch(FancyBboxPatch((M, y), W - 2 * M, bh, boxstyle="round,pad=0,rounding_size=14", fc=NAVY, ec="none"))
put(M + 30, y + 22, "総合判定", 22, "#f0b429", "bold")
put(M + 30, y + 62, "4つが同時に起きる絵は描けるが、極端なストレスシナリオ。", 31, "white", "bold", maxw=W - 2 * M - 60, lh=1.3)
put(M + 30, y + 152, "「中立予想」とは言えない。", 31, "white", "bold")
y += bh + 40

# ---- ブロック1 ----
put(M, y, "1  投稿の主張と判定", 28, NAVY, "bold")
y += 52
cx = [M, 470, 700]            # 列x: 主張, 判定, 根拠
cw = [cx[1] - cx[0] - 20, cx[2] - cx[1] - 20, W - M - cx[2] - 10]
bg.add_patch(Rectangle((M, y), W - 2 * M, 44, fc=NAVY, ec="none"))
for x, t in zip(cx, ["投稿の主張", "判定", "根拠"]):
    put(x + 12, y + 8, t, 19, "white", "bold")
y += 44
rows = [
    ("1ドル280円が中立予想", "△", "ありえなくはないが裾", C_TRI,
     "今159円。据え置き基準で約2%の確率。金利差のフォワードは約127円。"),
    ("政策金利6%", "△", "物価4〜5%が定着すれば", C_TRI,
     "物価4〜5%が定着すれば。今は1.25%。"),
    ("1人あたりGDP半減\n（35,400→17,700ドル）、ナウル並み", "×", "×に近い△", C_X,
     "280円でも半減には実質1人あたりで10年に約2〜5割の縮小が必要。ナウルは約14,600ドル。"),
    ("国民負担率70%超（今45.7%）", "○", "半減が起きるなら整合的", C_O,
     "72〜93%。半減しない円安・高金利なら50%台。"),
    ("原因は高齢者医療福祉", "△", "主因とは言いにくい", C_TRI,
     "高齢化の追加給付は10年でGDP比+1.5ptと小さい。効くのは利払いと、縮小時も給付を守ること。"),
]
FS = 18
for i, (claim, mark, lab, col, why) in enumerate(rows):
    h = max(lines_h(claim, FS, cw[0]), lines_h(why, FS, cw[2]), 2 * FS * DPI / 72 * 1.4) + 30
    if i % 2 == 0:
        bg.add_patch(Rectangle((M, y), W - 2 * M, h, fc="#ece8df", ec="none"))
    put(cx[0] + 12, y + 14, claim, FS, INK, "bold", maxw=cw[0])
    bg.text(cx[1] + 12, y + h / 2, mark, fontsize=30, color=col, fontweight="bold", va="center")
    put(cx[1] + 56, y + 14, lab, 17, col, "bold", maxw=cw[1] - 46, lh=1.35)
    put(cx[2] + 12, y + 14, why, FS, INK, maxw=cw[2])
    y += h
bg.plot([M, W - M], [y, y], color=LINE, lw=1)
put(M, y + 10, "判定の書き方：○＝成り立つ　△＝条件つき・裾　×＝成り立ちにくい（記号と文字ラベルを併記）", 15, SUB)
y += 62

# ---- ブロック2 ----
put(M, y, "2  2036年のシナリオ比較", 28, NAVY, "bold")
y += 48
put(M, y, "範囲のある値は帯（区間）、単一値は菱形で表示。右端に数値。", 17, SUB)
y += 40

scen = [
    ("A 政府の現状投影を延長", "159円", (47700, 47700), "47,700ドル\n（+35%）", (47, 47), "約47%", "#486581"),
    ("B 円安・物価5%・\n長期金利7%", "280円", (28000, 33000), "28,000〜33,000ドル\n（−8〜−20%）", (50, 54), "50〜54%", "#b7791f"),
    ("C 280円で半減\n（長期金利7%が最後の1年だけ）", "280円", (17700, 17700), "17,700ドル\n（−50%）", (72, 86), "72〜86%", "#c05621"),
    ("D 280円で半減\n（長期金利7%が10年）", "280円", (17700, 17700), "17,700ドル\n（−50%）", (78, 93), "78〜93%", "#9b2c2c"),
]


def panel(top, height, title, idx, xmax, refs, fmt_lab, xlabel, unit_fmt):
    put(M, top, title, 22, INK, "bold")
    axh = height - 56
    left, right = 420, 1150
    ax = fig.add_axes([left / W, 1 - (top + 54 + axh) / H, (right - left) / W, axh / H], facecolor="#fffdf8")
    ax.set_xlim(0, xmax); ax.set_ylim(3.6, -0.6)
    ax.set_yticks([])
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="x", labelsize=14, colors=SUB)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(unit_fmt))
    ax.grid(axis="x", color="#e4e7eb", lw=1, zorder=0)
    for k, s in enumerate(scen):
        lo, hi = s[idx]
        col = s[-1]
        if lo == hi:
            ax.plot([lo], [k], marker="D", ms=17, color=col, zorder=4)
        else:
            ax.barh(k, hi - lo, left=lo, height=0.5, color=col, zorder=3)
            ax.plot([lo, hi], [k, k], "|", ms=26, color=col, zorder=4)
    for val, lab, dy, cc in refs:
        ax.axvline(val, color=cc, lw=2, ls="--", zorder=2)
        ax.text(val, 3.45 if dy else -0.45, lab, fontsize=14, color=cc, ha="center", va="center", fontweight="bold",
                bbox=dict(fc="#fffdf8", ec="none", pad=1.5), zorder=6)
    ax.set_xlabel(xlabel, fontsize=14, color=SUB)
    # シナリオ名・数値は図の外側に描く
    fh = axh / 4.2  # 1行あたりのpx（ylim幅4.2）
    for k, s in enumerate(scen):
        cy = top + 54 + (k + 0.6) / 4.2 * axh
        for j, ln in enumerate(s[0].split("\n")):
            n = len(s[0].split("\n"))
            bg.text(M, cy + (j - (n - 1) / 2) * 24, ln, fontsize=15, color=INK, fontweight="bold" if j == 0 else "normal",
                    va="center")
        lab = fmt_lab(s); n2 = len(lab.split("\n"))
        for j, ln in enumerate(lab.split("\n")):
            bg.text(right + 18, cy + (j - (n2 - 1) / 2) * 24, ln, fontsize=16, color=INK, va="center")
    return top + height


def lab_gdp(s):
    return s[3]


def lab_burden(s):
    return s[5]


y = panel(y, 400, "1人あたりGDP（ドル）　※円相場：A 159円、B〜D 280円", 2, 55000,
          [(35400, "現在 35,400", 0, "#2b6cb0"), (14600, "ナウル 14,600", 0, "#718096")],
          lab_gdp, "ドル", lambda v, p: f"{int(v):,}")
y += 70
y = panel(y, 400, "国民負担率（%）", 4, 100,
          [(45.7, "現在 45.7%", 0, "#2b6cb0"), (70, "70%", 0, "#c53030")],
          lab_burden, "%", lambda v, p: f"{int(v)}%")
y += 80

# ---- ブロック3 ----
put(M, y, "3  モデル同士の議論（Codex・Fable・Claude）で直した点", 28, NAVY, "bold")
y += 52
fixes = [
    "財政の計算を「借金の比率を保つのに要る黒字」で直した → 半減なら70%超はほぼ付いてくる。",
    "「ギリシャ危機級」の表現は撤回 →「歴史的にも極端な縮小」。",
    "フォワードは予想の基準として弱い → 据え置き基準で見ても280円は裾。",
]
for f in fixes:
    bg.add_patch(Rectangle((M, y + 8), 10, 34, fc="#f0b429", ec="none"))
    y = put(M + 28, y, f, 21, INK, maxw=W - 2 * M - 40) + 14

# ---- ブロック4 ----
y += 14
txt = ("注意：簡単な年次モデル。債務GDP比183%を保ち、増える支出は税・保険料で賄い、縮小時も実質給付を保つ仮定に強く依存。"
       "日銀当座預金の付利・対外純資産の所得は未計算。")
hh = lines_h(txt, 17, W - 2 * M - 40) + 30
bg.add_patch(Rectangle((M, y), W - 2 * M, hh, fc="#fff5dc", ec="#d69e2e", lw=1.5))
put(M + 20, y + 15, txt, 17, "#744210", maxw=W - 2 * M - 40)
y += hh + 24
put(M, y, "出所：日本銀行、内閣府「中長期の経済財政に関する試算」2026年7月、IMF WEO 2026年10月、社会保障の将来見通し（2018）、"
          "財務省 国民負担率。ナウルは二次資料。", 14, SUB, maxw=W - 2 * M, lh=1.4)
y = y + 60
print("content end y =", y, "of", H)
fig.savefig(OUT, dpi=DPI, facecolor=BG)
print("saved", OUT)
