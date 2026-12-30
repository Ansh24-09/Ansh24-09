"""Draws the animated panels in ../assets. Run: pip install fonttools brotli && python build.py

Each panel comes in two layouts: wide (1200) for desktop and tall (600) for phones.
GitHub shows them as images, so fonts are subset and embedded and nothing loads from outside.
"""
import base64, io, random
from pathlib import Path
from xml.sax.saxutils import escape
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
BG, PANEL, LINE = "#150c0e", "#21130f", "#46291f"
INK, MUTED, EMBER, PEACH, COOL = "#f9ede6", "#c4a79c", "#ff6b45", "#ffd3b5", "#8cc3d1"
EASE = "cubic-bezier(.65,0,.2,1)"


def font(name, chars):
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["kern", "tnum"]
    f = TTFont(HERE / f"{name}.woff2")
    s = subset.Subsetter(o); s.populate(text=chars); s.subset(f)
    b = io.BytesIO(); f.flavor = "woff2"; f.save(b)
    return base64.b64encode(b.getvalue()).decode()


class Panel:
    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.css, self.body, self.chars = [], [], {"d": set(), "s": set()}

    def add(self, s): self.body.append(s)

    def text(self, x, y, s, size, fill=INK, face="s", anchor="start", weight=None, extra=""):
        self.chars[face] |= set(s)
        w = f' font-weight="{weight}"' if weight else ""
        self.add(f'<text x="{x}" y="{y}" class="{face}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{w} {extra}>{escape(s)}</text>')

    def lines(self, x, y, rows, size, lead, **k):
        for i, r in enumerate(rows): self.text(x, y + i * lead, r, size, **k)

    def save(self, name):
        d, s = (font(n, "".join(sorted(self.chars[k])) or " ") for n, k in (("Anybody", "d"), ("HankenGrotesk", "s")))
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img">
<title>{escape(self.title)}</title>
<style>
@font-face{{font-family:D;src:url(data:font/woff2;base64,{d}) format("woff2");font-weight:100 900;font-stretch:50% 150%}}
@font-face{{font-family:S;src:url(data:font/woff2;base64,{s}) format("woff2");font-weight:100 900}}
.d{{font-family:D,Arial,sans-serif;font-weight:700;font-stretch:88%;letter-spacing:-.015em}}
.s{{font-family:S,Arial,sans-serif;font-weight:450}}
{chr(10).join(self.css)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs>
<radialGradient id="g"><stop offset="0" stop-color="{EMBER}" stop-opacity=".34"/><stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient>
<linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PEACH}"/><stop offset="1" stop-color="{EMBER}"/></linearGradient>
<clipPath id="c"><rect width="{self.w}" height="{self.h}" rx="22"/></clipPath>
</defs>
<g clip-path="url(#c)"><rect width="{self.w}" height="{self.h}" fill="{BG}"/>
{chr(10).join(self.body)}
</g><rect x="1" y="1" width="{self.w-2}" height="{self.h-2}" rx="21" fill="none" stroke="{LINE}" stroke-width="2"/></svg>'''
        (OUT / f"{name}.svg").write_text(svg)
        # Finished frame, shown to people who ask their device for less motion.
        still = svg.replace("</style>", "*{animation:none!important}</style>")
        (OUT / f"{name}-still.svg").write_text(still)
        print(name, len(svg) // 1024, "KB")


def hero(m):
    W, H = (600, 860) if m else (1200, 640)
    p = Panel(W, H, "Shivansh Tripathi")
    p.css.append(f'''.glow{{animation:gl 16s ease-in-out infinite}}
@keyframes gl{{0%,100%{{transform:translateX({-W*.3:.0f}px)}}50%{{transform:translateX({W*.3:.0f}px)}}}}
.l{{animation:wd 1.5s {EASE} backwards}}@keyframes wd{{0%{{font-stretch:50%}}45%{{font-stretch:135%}}}}''')
    p.add(f'<ellipse class="glow" cx="{W/2}" cy="{H}" rx="{W*.62}" ry="{H*.6}" fill="url(#g)"/>')
    words = ["Shivansh", "Tripathi"]
    p.chars["d"] |= set("Shivansh Tripathi")
    n, spans = 0, []
    for word in words:
        spans.append("".join(f'<tspan class="l" style="animation-delay:{(n:=n+1)*.045:.2f}s">{c}</tspan>' for c in word))
    if m:
        for i, s in enumerate(spans): p.add(f'<text x="36" y="{138+i*112}" class="d" font-size="122" fill="{INK}">{s}</text>')
        p.lines(40, 316, ["I build machine learning into systems,", "test it against the default it aims", "to replace, and report where it loses."], 29, 40, fill=PEACH)
    else:
        p.add(f'<text x="54" y="166" class="d" font-size="136" fill="{INK}">{spans[0]} {spans[1]}</text>')
        p.lines(60, 232, ["I build machine learning into systems, test it against", "the default it aims to replace, and report where it loses."], 31, 43, fill=PEACH)
    # The queue: every bar is a request, as tall as the answer it needs.
    count, floor = (18 if m else 34), H - 74
    top, x0 = (330 if m else 270), (40 if m else 60)
    step = (W - 2 * x0) / count; bw = step * .66
    rnd = random.Random(11)
    hs = [top * (.07 + .93 * (i / (count - 1)) ** 1.7) for i in range(count)]
    order = list(range(count)); rnd.shuffle(order)
    for slot, rank in enumerate(order):
        fin, off = x0 + rank * step, (slot - rank) * step
        a = 14 + 34 * rank / count      # shortest are picked first
        p.css.append(f"@keyframes q{rank}{{0%,{a:.1f}%{{transform:translateX({off:.1f}px)}}{a+9:.1f}%,86%{{transform:none}}96%,100%{{transform:translateX({off:.1f}px)}}}}")
        p.add(f'<rect x="{fin:.1f}" y="{floor-hs[rank]:.1f}" width="{bw:.1f}" height="{hs[rank]:.1f}" rx="{min(5,bw/3):.1f}" fill="url(#b)" style="animation:q{rank} 13s {EASE} infinite"/>')
    p.add(f'<path d="M{x0} {floor+8}H{W-x0}" stroke="{LINE}" stroke-width="2"/>')
    p.css.append("@keyframes A{0%,15%{opacity:1}20%,88%{opacity:0}95%,100%{opacity:1}}@keyframes B{0%,50%{opacity:0}58%,84%{opacity:1}88%,100%{opacity:0}}.A{opacity:0;animation:A 13s infinite}.B{animation:B 13s infinite}")
    fs = 25 if m else 24
    p.add('<g class="A">'); p.text(x0, H - 28, "Requests in the order they arrived", fs, MUTED); p.add("</g>")
    p.add('<g class="B">'); p.text(x0, H - 28, "The same requests, shortest answer first", fs, INK); p.add("</g>")
    p.save("hero" + "-phone" * m)


def shell(name, title, blurb, blurb_m, metric, note, note_m, m, alt):
    """Left column (or top, on phones) shared by all four project panels. Returns panel and scene box."""
    W, H = (600, 800) if m else (1200, 440)
    p = Panel(W, H, alt)
    if m:
        p.add(f'<ellipse cx="300" cy="800" rx="420" ry="420" fill="url(#g)" opacity=".6"/>')
        p.text(36, 78, title, 54 if len(title) < 20 else 45, face="d")
        p.lines(38, 126, blurb_m, 28, 37, fill=MUTED)
        p.text(36, 268, metric, 76, EMBER, "d")
        p.lines(38, 310, note_m, 26, 34, fill=INK)
        return p, (38, 390, 524, 370)
    p.add(f'<ellipse cx="900" cy="440" rx="560" ry="380" fill="url(#g)" opacity=".6"/>')
    p.text(54, 92, title, 52 if len(title) < 20 else 46, face="d")
    p.lines(56, 138, blurb, 25, 34, fill=MUTED)
    p.text(54, 300, metric, 88, EMBER, "d")
    p.lines(56, 344, note, 24, 32, fill=INK)
    return p, (610, 56, 534, 328)


def predserve(m):
    p, (x, y, w, h) = shell("predserve", "predserve", ["An LLM server that predicts how long each", "answer will be and runs the shortest first."],
        ["Predicts how long each LLM answer", "will be and runs the shortest first."], "+11%",
        ["requests served with P99 time to first token", "under 2 s, vs vLLM's default (simulated GPU)"],
        ["requests served in the same latency", "target vs vLLM's default (simulated GPU)"], m, "predserve")
    T = 83
    p.css.append("@keyframes run{0%,4%{transform:scaleX(0)}74%,94%{transform:scaleX(1)}100%{transform:scaleX(1)}}.run{animation:run 11s linear infinite;transform-origin:0 0}"
                 f"@keyframes head{{0%,4%{{transform:translateX({-w}px)}}74%,100%{{transform:none}}}}.head{{animation:head 11s linear infinite}}")
    lanes = [("First come, first served", "38 s average wait", [22, 3, 3, 2, 10, 15, 14, 8, 6], COOL),
             ("Shortest predicted first", "31 s average wait", [3, 3, 6, 15, 22, 2, 8, 10, 14], EMBER)]
    bh = 74; gap = h / 2 + 4
    for i, (a, b, jobs, col) in enumerate(lanes):
        ly = y + 22 + i * gap
        p.text(x, ly, a, 25, INK, weight=600); p.text(x + w, ly, b, 25, col, anchor="end", weight=600)
        t = 0; back, front = [], []
        for j in jobs:
            r = f'<rect x="{x+t/T*w+2:.1f}" y="{ly+20:.0f}" width="{j/T*w-4:.1f}" height="{bh}" rx="5"'
            back.append(r + f' fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>'); front.append(r + f' fill="{col}"/>'); t += j
        p.add("".join(back))
        p.add(f'<clipPath id="r{i}"><rect class="run" width="{w}" height="{bh+8}" style="transform-box:fill-box"  x="{x}" y="{ly+16:.0f}"/></clipPath><g clip-path="url(#r{i})">{"".join(front)}</g>')
        p.add(f'<rect class="head" x="{x+w-2}" y="{ly+12:.0f}" width="4" height="{bh+16}" rx="2" fill="{INK}"/>')
    p.text(x, y + h - 2, "A small example: nine answers, one at a time", 22, MUTED)
    p.save("predserve" + "-phone" * m)


def fraud(m):
    p, (x, y, w, h) = shell("fraud", "Fraud Gateway", ["Payment checks that keep answering when the", "model is slow or down, by switching to rules."],
        ["Payment checks that keep answering", "when the model is slow or down."], "86.7%",
        ["of fraud caught, vs 38.9% for rules at the same", "false-positive rate (synthetic data)"],
        ["of fraud caught, vs 38.9% for rules at", "the same false-positive rate (synthetic)"], m, "Fraud Gateway")
    gx = x + w * .5; lane_h = h * .56
    p.add(f'<rect x="{gx-5}" y="{y}" width="10" height="{lane_h:.0f}" rx="5" fill="{INK}"/>')
    p.text(x, y + 20, "Payments", 23, MUTED); p.text(x + w, y + 20, "Approved", 23, MUTED, anchor="end")
    rnd = random.Random(4); T = 12
    # Paths begin off-panel: animated dots get their own clip so none cross the text.
    p.add(f'<clipPath id="k"><rect x="{x}" y="{y-10}" width="{w}" height="{h+20}"/></clipPath><g clip-path="url(#k)">')
    p.css.append(f"@keyframes go{{0%{{transform:translateX({-w/2-20:.0f}px)}}50%,100%{{transform:translateX({w/2+20:.0f}px)}}}}.go{{animation:go {T}s linear infinite}}")
    rows = 6
    for i in range(54):
        row = (i * 7 + rnd.randrange(3)) % rows if i % 2 else (i * 5 + 2) % rows
        cy = y + 48 + row * (lane_h - 62) / (rows - 1)
        d = -(i * T / 54 + rnd.random() * .3)
        fx = x + 10 + rnd.random() * (w - 20)
        p.add(f'<circle class="go" cx="{gx}" cy="{cy:.0f}" r="7" fill="{PEACH}" opacity=".8" style="transform:translateX({fx-gx:.0f}px);animation-delay:{d:.2f}s"/>')
    # 15 frauds: 13 stopped (86.7%), 2 get through.
    r = 13; step = w / 13; tray = y + h - 34; caught = 0
    for i in range(15):
        cy = y + 48 + ((i * 5) % rows) * (lane_h - 62) / (rows - 1); s = 3 + i * 4.3
        if i in (5, 11):
            p.css.append(f"@keyframes f{i}{{0%,{s:.1f}%{{transform:translateX({-w/2-20:.0f}px)}}{s+20:.1f}%,100%{{transform:translateX({w/2+20:.0f}px)}}}}")
            p.add(f'<circle cx="{gx}" cy="{cy:.0f}" r="{r}" fill="{BG}" stroke="{EMBER}" stroke-width="4" style="transform:translateX({w*(.18+i*.02):.0f}px);animation:f{i} {T}s linear infinite"/>'); continue
        tx = x + step * (caught + .5); caught += 1
        p.css.append(f"@keyframes f{i}{{0%,{s:.1f}%{{transform:translate({x-20-tx:.0f}px,{cy-tray:.0f}px)}}{s+10:.1f}%{{transform:translate({gx-r-6-tx:.0f}px,{cy-tray:.0f}px)}}{s+15:.1f}%,95%{{transform:none;opacity:1}}98%,100%{{transform:none;opacity:0}}}}")
        p.add(f'<circle cx="{tx:.0f}" cy="{tray:.0f}" r="{r}" fill="{EMBER}" style="animation:f{i} {T}s linear infinite"/>')
    p.add("</g>")
    p.add(f'<path d="M{x} {tray+20:.0f}H{x+w}" stroke="{LINE}" stroke-width="2"/>')
    p.text(x, y + h + 12, "Fraud stopped: 13 of 15 in this sketch", 22, MUTED)
    p.save("fraud-gateway" + "-phone" * m)


def sql(m):
    p, (x, y, w, h) = shell("sql", "SQL Regression Detector", ["A GitHub Action for Postgres that predicts which", "queries a migration will slow down."],
        ["A GitHub Action that predicts which", "queries a migration will slow down."], "86\u201389%",
        ["of injected slowdowns caught, vs 67\u201372% for", "Postgres's own cost estimate, on two machines"],
        ["of injected slowdowns caught, vs 67\u201372%", "for Postgres's own cost estimate"], m, "SQL Regression Detector")
    p.text(x, y + 20, "Drop a primary key: how much slower?", 25, INK, weight=600)
    mx = 9.6; k = w / mx
    p.css.append("@keyframes grow{0%,6%{transform:scaleX(0)}30%,92%{transform:scaleX(1)}100%{transform:scaleX(0)}}.gr{transform-box:fill-box;transform-origin:0 0;animation:grow 9s cubic-bezier(.2,.8,.2,1) infinite backwards}"
                 "@keyframes st{0%,30%{opacity:0;transform:scale(1.5)}35%,92%{opacity:1;transform:none}98%,100%{opacity:0}}.st{transform-box:fill-box;transform-origin:50% 50%;animation:st 9s infinite}")
    lx = x + 1.5 * k
    for i, (n, v, c, lab) in enumerate([("Postgres cost estimate", 1.11, COOL, "1.11\u00d7"), ("My model", 7.8, EMBER, "7.8\u00d7"), ("Measured", 9.0, PEACH, "9.0\u00d7")]):
        by = y + 50 + i * 76
        p.add(f'<rect class="gr" x="{x}" y="{by}" width="{v*k:.0f}" height="58" rx="6" fill="{c}" style="animation-delay:{i*.35:.2f}s"/>')
        inside = v > 5
        p.text(x + 1.5 * k + 14, by + 38, f"{n}  {lab}" if not inside else n, 25, BG if inside else INK, weight=650)
        if inside: p.text(x + v * k - 14, by + 38, lab, 25, BG, anchor="end", weight=700)
    p.add(f'<path d="M{lx:.0f} {y+40}V{y+276}" stroke="{INK}" stroke-width="3" stroke-dasharray="7 6"/>')
    p.text(x, y + h - 4, "Dashed line: 1.5\u00d7 limit", 22, MUTED)
    p.add('<g class="st">'); p.add(f'<rect x="{x+w-168}" y="{y+h-38}" width="168" height="46" rx="8" fill="{EMBER}"/>')
    p.text(x + w - 84, y + h - 7, "Check fails", 25, BG, anchor="middle", weight=700); p.add("</g>")
    p.save("sql-regression" + "-phone" * m)


def cache(m):
    p, (x, y, w, h) = shell("cache", "Learned Cache", ["A C++ simulator that asks whether a model can", "beat LRU at choosing what to evict."],
        ["Can a model beat LRU at choosing", "what a full cache should evict?"], "9 of 15",
        ["test setups won against the best classical", "policy. It lost the other six, and it is slower."],
        ["setups won against the best classical", "policy. It lost six, and it is slower."], m, "Learned Cache")
    # Learned minus best baseline, in points of hit rate: learned-cache-sim/results/summary.md
    data = [("zipf", [.66, .14, -.22]), ("scan", [.51, .20, .63]), ("shift", [.46, .22, .66]), ("loop", [.09, -3.44, -.03]), ("life", [-1.66, -1.39, -3.83])]
    lab = 74; cw = (w - lab) / 3; ch = 50
    for j, c in enumerate(["1,000", "5,000", "20,000"]): p.text(x + lab + cw * (j + .5), y + 16, c, 22, MUTED, anchor="middle")
    n = 0
    for i, (name, vals) in enumerate(data):
        cy = y + 30 + i * (ch + 6); p.text(x, cy + 33, name, 24, INK)
        for j, v in enumerate(vals):
            s = 4 + n * 2.6; n += 1; win = v > 0
            p.css.append(f"@keyframes t{n}{{0%,{s:.1f}%{{transform:scaleY(0)}}{s+4:.1f}%,94%{{transform:none}}99%,100%{{transform:scaleY(0)}}}}")
            bx = x + lab + cw * j + 3
            p.add(f'<rect x="{bx:.0f}" y="{cy}" width="{cw-6:.0f}" height="{ch}" rx="6" fill="{PANEL}"/>')
            p.add(f'<g style="transform-box:fill-box;transform-origin:50% 50%;animation:t{n} 12s {EASE} infinite">')
            p.add(f'<rect x="{bx+1:.0f}" y="{cy+1}" width="{cw-8:.0f}" height="{ch-2}" rx="6" fill="{EMBER if win else PANEL}" stroke="{EMBER if win else COOL}" stroke-width="2"/>')
            p.text(bx + (cw - 6) / 2, cy + 33, f"{'+' if win else '\u2212'}{abs(v):.2f}", 24, BG if win else COOL, anchor="middle", weight=700); p.add("</g>")
    p.text(x, y + h + 6, "Points of hit rate vs best classical, by cache size", 22, MUTED)
    p.save("learned-cache" + "-phone" * m)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for f in (hero, predserve, fraud, sql, cache):
        for phone in (False, True): f(phone)
