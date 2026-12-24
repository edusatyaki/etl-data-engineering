#!/usr/bin/env python3
"""Build the ETL & Data Engineering course site from sessions/*.txt into dist/.

Usage:  python3 build.py            build decks, worksheets, quizzes, course outline and hub
        python3 build.py --pdf      also print every worksheet to worksheet.pdf (needs Google Chrome)
"""
import html, re, shutil, subprocess, sys, json, random, tempfile, time
from concurrent.futures import ThreadPoolExecutor
VER = str(int(time.time()))
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import icons as IC
import people as PP
import outline as OL
import setup_guides as SG

ROOT = Path(__file__).resolve().parent
SRC, ENG, OUT = ROOT / "sessions", ROOT / "engine", ROOT / "dist"
COURSE = "ETL & Data Engineering"
CLASS_MIN = 50          # length of one class
PER_WEEK = 1            # classes per week; week labels follow from this
MAX_SLIDES = 35         # one class; a timed question and its answer share one page
SITE = "https://edusatyaki.github.io/etl-data-engineering/"   # used for links inside outline.pdf
MCQ_CLASS = MCQ_POST = 10   # questions in class and after class
MCQ_SEC = 10            # countdown on every MCQ slide, then the deck moves to the answer
MIDSEM_AFTER = 16
PHOTOS = json.loads((ENG / "photos" / "credits.json").read_text())
SCREENS = json.loads((ENG / "screens" / "screens.json").read_text())

def week(lecture):
    return (int(lecture) - 1) // PER_WEEK + 1

def photo(key, cls=""):
    c = PHOTOS[key]
    return (f'<figure class="ph {cls}"><img src="../assets/photos/{key}.jpg" alt="{html.escape(c["alt"])}" style="object-position:{c.get("pos", "50% 50%")}">'
            f'<figcaption>Photo: {html.escape(c["artist"])} · {html.escape(c["lic"])}</figcaption></figure>')
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# ---------------------------------------------------------------- inline + code
def inline(t):
    parts = re.split(r"(`[^`]+`)", t)
    out = []
    for p in parts:
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            out.append("<code>" + html.escape(p[1:-1]) + "</code>")
            continue
        p = html.escape(p, quote=False)
        p = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", p)
        p = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r'<em class="hl">\1</em>', p)
        p = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', p)
        out.append(p)
    return "".join(out)

KW = {
 "python": "def return import from as if elif else for in while with class lambda None True False and or not is try except finally raise yield pass break continue global async await",
 "sql": "select from where group by order join left right inner outer full cross on as and or not in is null create table insert into values update set delete merge using when matched then having limit distinct over partition case end else with union all desc asc grant revoke to version of timestamp describe history optimize zorder alter add column use catalog schema replace view if exists drop show tables partitioned location format delta parquet csv between like cluster explain extended analyze compute statistics restore source target rows unbounded preceding following current row filter coalesce cast date interval true false primary key",
 "bash": "export cd ls cat echo if then fi for do done aws airflow spark-submit pip python git kafka-topics kafka-console-producer kafka-console-consumer",
 "yaml": "true false null",
 "json": "true false null",
}
KW = {k: set(v.split()) for k, v in KW.items()}
TOK = {
 "python": r"(?P<c>#[^\n]*)|(?P<s>\"\"\"[\s\S]*?\"\"\"|'''[\s\S]*?'''|f?\"[^\"\n]*\"|f?'[^'\n]*')|(?P<d>@[\w.]+)|(?P<n>\b\d[\d_.]*\b)|(?P<w>[A-Za-z_]\w*)",
 "sql": r"(?P<c>--[^\n]*)|(?P<s>'[^'\n]*')|(?P<n>\b\d[\d.]*\b)|(?P<w>[A-Za-z_]\w*)",
 "bash": r"(?P<c>#[^\n]*)|(?P<s>\"[^\"\n]*\"|'[^'\n]*')|(?P<n>\b\d[\d.]*\b)|(?P<w>[A-Za-z_][\w-]*)",
 "yaml": r"(?P<c>#[^\n]*)|(?P<s>\"[^\"\n]*\"|'[^'\n]*')|(?P<d>^\s*[\w.-]+(?=:))|(?P<n>\b\d[\d.]*\b)|(?P<w>[A-Za-z_]\w*)",
 "json": r"(?P<d>\"[^\"\n]*\"(?=\s*:))|(?P<s>\"[^\"\n]*\")|(?P<n>-?\b\d[\d.]*\b)|(?P<w>[A-Za-z_]\w*)",
}
def highlight(code, lang):
    if lang not in TOK:
        return html.escape(code)
    rx = re.compile(TOK[lang], re.M)
    out, i = [], 0
    for m in rx.finditer(code):
        out.append(html.escape(code[i:m.start()]))
        g, txt = m.lastgroup, m.group()
        e = html.escape(txt)
        if g == "w":
            low = txt.lower() if lang == "sql" else txt
            nxt = code[m.end():m.end() + 1]
            if low in KW.get(lang, ()):
                out.append(f'<span class="hk">{e}</span>')
            elif nxt == "(":
                out.append(f'<span class="hf">{e}</span>')
            else:
                out.append(e)
        else:
            out.append(f'<span class="h{g}">{e}</span>')
        i = m.end()
    out.append(html.escape(code[i:]))
    return "".join(out)

def codeblock(code, info):
    bits = info.split()
    lang = bits[0] if bits else ""
    size = " ".join(b for b in bits[1:] if b in ("sm", "xs"))
    label = f'<span class="lang">{html.escape(lang)}</span>' if lang else ""
    return f'<pre class="code {size}">{label}{highlight(code, lang)}</pre>'

# ---------------------------------------------------------------- diagrams (SVG)
def tw(t, fs):  # rough text width
    return len(t) * fs * 0.56

PAL = [("#e8f0fb", "#2f6fb5"), ("#fdf0e6", "#c2652a"), ("#e7f6ee", "#1f8a5b"), ("#f3ecfb", "#7a4bc2"), ("#fdeced", "#c8383e"), ("#fff7df", "#a07c12")]

def box(x, y, w, h, title, sub, pal, fs=17, icon=None):
    fill, stroke = pal
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    cx = x + w / 2
    if icon:
        r = 17
        s += f'<circle cx="{x+12+r}" cy="{y+h/2}" r="{r}" fill="#fff" stroke="{stroke}" stroke-width="1.5"/>'
        s += IC.g(icon, x + 12 + r - 11, y + h / 2 - 11, 22, stroke)
        cx = x + 12 + 2 * r + (w - 12 - 2 * r) / 2 - 2
    if sub:
        s += f'<text x="{cx}" y="{y+h/2-4}" text-anchor="middle" font-family="Poppins" font-weight="600" font-size="{fs}" fill="#174374">{html.escape(title)}</text>'
        s += f'<text x="{cx}" y="{y+h/2+16}" text-anchor="middle" font-family="Open Sans" font-size="{fs-4}" fill="#5a7190">{html.escape(sub)}</text>'
    else:
        s += f'<text x="{cx}" y="{y+h/2+6}" text-anchor="middle" font-family="Poppins" font-weight="600" font-size="{fs}" fill="#174374">{html.escape(title)}</text>'
    return s

ARROW = '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0L10 5L0 10z" fill="#7e95b1"/></marker></defs>'

def split_ts(item):
    t, _, s = item.partition("::")
    return t.strip(), s.strip()

def split_tsi(item):
    """title::sub with optional ':icon:' prefix -> (title, sub, icon)"""
    t, s = split_ts(item)
    ic, t = IC.explicit(t)
    if ic == None and not item.strip().startswith(":none:"):
        ic = IC.pick(t, s)
    if t.startswith(":none:"): t = t[6:].strip()
    return t, s, ic

def flow_svg(spec):
    cols = [[split_tsi(i) for i in re.split(r",(?!\d)", c)] for c in spec.split(">")]
    fs = 17
    widths = [max(max(tw(t, fs), tw(s, fs - 4)) + 34 + (46 if ic else 0) for t, s, ic in c) for c in cols]
    gap = 54
    total = sum(widths) + gap * (len(cols) - 1)
    scale = min(1.0, 1150 / total)
    h = 70 if any(s for c in cols for _, s, _ in c) else 56
    vg = 18
    maxn = max(len(c) for c in cols)
    H = maxn * h + (maxn - 1) * vg + 20
    x = 10
    parts, centers = [], []
    for ci, c in enumerate(cols):
        w = widths[ci]
        colh = len(c) * h + (len(c) - 1) * vg
        y0 = (H - colh) / 2
        cc = []
        for bi, (t, s, ic) in enumerate(c):
            y = y0 + bi * (h + vg)
            parts.append(box(x, y, w, h, t, s, PAL[ci % len(PAL)], fs, ic))
            cc.append((x, y + h / 2, x + w))
        centers.append(cc)
        x += w + gap
    lines = []
    for a, b in zip(centers, centers[1:]):
        pairs = list(zip(a, b)) if len(a) == len(b) > 1 else [(p, q) for p in a for q in b]
        for (_, ya, xa2), (xb, yb, _) in pairs:
            if True:
                lines.append(f'<path d="M{xa2+2} {ya} C{xa2+gap/2} {ya},{xb-gap/2} {yb},{xb-4} {yb}" fill="none" stroke="#7e95b1" stroke-width="2" marker-end="url(#ah)"/>')
    W = x - gap + 10
    return f'<svg viewBox="0 0 {W:.0f} {H:.0f}" width="{W*scale:.0f}" height="{H*scale:.0f}">{ARROW}{"".join(lines)}{"".join(parts)}</svg>'

def stack_svg(spec):
    items = [split_tsi(i) for i in spec.split("|")]
    W, h, g = 760, 62, 12
    H = len(items) * (h + g)
    p = []
    for i, (t, s, ic) in enumerate(items):
        inset = i * 26
        pal = PAL[(len(items) - 1 - i) % len(PAL)]
        p.append(f'<rect x="{inset}" y="{i*(h+g)}" width="{W-2*inset}" height="{h}" rx="10" fill="{pal[0]}" stroke="{pal[1]}" stroke-width="2"/>')
        tx = inset + 20
        if ic:
            p.append(IC.g(ic, inset + 18, i * (h + g) + h / 2 - 12, 24, pal[1])); tx += 36
        p.append(f'<text x="{tx}" y="{i*(h+g)+h/2+6}" font-family="Poppins" font-weight="700" font-size="19" fill="#174374">{html.escape(t)}</text>')
        p.append(f'<text x="{W-inset-20}" y="{i*(h+g)+h/2+6}" text-anchor="end" font-family="Open Sans" font-size="15" fill="#5a7190">{html.escape(s)}</text>')
    return f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">{"".join(p)}</svg>'

def tree_svg(spec):
    parent, _, kids = spec.partition(">")
    pt, ps, pic = split_tsi(parent)
    ks = [split_tsi(k) for k in re.split(r",(?!\d)", kids)]
    fs = 17
    kw = max(max(tw(t, fs), tw(s, fs - 4)) + 34 + (46 if ic else 0) for t, s, ic in ks)
    g = 30
    W = max(len(ks) * kw + (len(ks) - 1) * g, 300) + 20
    h = 70
    pw = max(tw(pt, fs), tw(ps, fs - 4)) + 50 + (46 if pic else 0)
    p = [box(W / 2 - pw / 2, 10, pw, h, pt, ps, PAL[0], fs, pic)]
    x0 = (W - (len(ks) * kw + (len(ks) - 1) * g)) / 2
    for i, (t, s, ic) in enumerate(ks):
        x = x0 + i * (kw + g)
        p.insert(0, f'<path d="M{W/2} {10+h} C{W/2} {10+h+50},{x+kw/2} {150-50},{x+kw/2} {148}" fill="none" stroke="#7e95b1" stroke-width="2" marker-end="url(#ah)"/>')
        p.append(box(x, 150, kw, h, t, s, PAL[2], fs, ic))
    H = 150 + h + 10
    return f'<svg viewBox="0 0 {W:.0f} {H}" width="{W:.0f}" height="{H}">{ARROW}{"".join(p)}</svg>'

def cover_art(seed):
    r = random.Random(seed)
    hues = [(206, 60), (218, 55), (195, 55), (226, 45)]
    p = ['<svg viewBox="0 0 520 720" preserveAspectRatio="xMidYMid slice"><defs><linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#16345c"/><stop offset="1" stop-color="#2f6fb5"/></linearGradient></defs><rect width="520" height="720" fill="url(#cg)"/>']
    for row in range(16):
        for col in range(9):
            if r.random() < 0.55:
                hh, ss = r.choice(hues)
                l = r.randint(38, 78)
                op = r.uniform(.25, .9)
                p.append(f'<rect x="{col*58+8}" y="{row*46+8}" width="{r.choice([42,42,100])}" height="30" rx="6" fill="hsl({hh},{ss}%,{l}%)" opacity="{op:.2f}"/>')
    for k in range(5):
        y = r.randint(60, 660)
        p.append(f'<path d="M0 {y} C140 {y-r.randint(-120,120)},300 {y+r.randint(-120,120)},520 {y+r.randint(-80,80)}" stroke="#f6c177" stroke-width="{r.choice([2,3,4])}" fill="none" opacity=".75"/>')
    for k in range(3):
        cx, cy = r.randint(60, 300), r.randint(80, 640)
        p.append(f'<g opacity=".9"><ellipse cx="{cx}" cy="{cy}" rx="34" ry="10" fill="#fff"/><rect x="{cx-34}" y="{cy}" width="68" height="44" fill="#e8f0fb"/><ellipse cx="{cx}" cy="{cy+44}" rx="34" ry="10" fill="#cfdcf0"/><ellipse cx="{cx}" cy="{cy}" rx="34" ry="10" fill="#fff" stroke="#9db6d8"/></g>')
    p.append("</svg>")
    return "".join(p)

# ---------------------------------------------------------------- body parser
# ---------------------------------------------------------------- infographic blocks
def lead(raw):
    """'**Term**: text' or '**Question?** text' -> (title, text)"""
    m = re.match(r"^\*\*(.+?)\*\*(:)?\s*(.*)$", raw)
    if m and (m.group(2) or m.group(1).rstrip().endswith(("?", ".", "!"))) and m.group(3):
        return m.group(1).rstrip("."), m.group(3)
    return None, raw

def fill_icons(cards):
    """numbers for all when most items have no icon; else a neutral arrow for the gaps"""
    have = sum(1 for c in cards if c[2])
    if have < len(cards) / 2:
        return [(t, x, None) for t, x, _ in cards]
    return [(t, x, ic or "arrow") for t, x, ic in cards]

def icard(title, text, ic, k):
    bg, col = PAL[k % len(PAL)]
    ib = f'<span class="ib">{IC.svg(ic)}</span>' if ic else f'<span class="ib num">{k+1}</span>'
    h = f"<h4>{inline(title)}</h4>" if title else ""
    p = f"<p>{inline(text)}</p>" if text else ""
    return f'<div class="ii" style="--bg:{bg};--c:{col}">{ib}<div>{h}{p}</div></div>'

def grid_cols(n, longest, incol):
    if incol: return 1
    if n in (2, 3) and longest <= 95: return n
    if n == 4 and longest <= 45: return 4
    if n == 4 and longest <= 110: return 2
    if n in (5, 6) and longest <= 75: return 3
    if n in (5, 6) and longest <= 110: return 2
    return 1

def ilist(cards, incol=False, cls=""):
    """cards: [(title, text, icon)]"""
    cards = fill_icons(cards)
    longest = max(len(IC.strip((t or "") + " " + (x or ""))) for t, x, _ in cards)
    n = grid_cols(len(cards), longest, incol)
    body = "".join(icard(t, x, ic, k) for k, (t, x, ic) in enumerate(cards))
    return f'<div class="ilist {cls}" style="--n:{n}">{body}</div>'

def leads(items):
    """split '**Term**: text' leads only when every item in the list has one"""
    sp = [lead(x) for x in items]
    return sp if all(t for t, _ in sp) else [(None, x) for x in items]

def bullet_cards(items):
    cards = []
    exp = [IC.explicit(r) for r in items]
    for (ic, _), (t, x) in zip(exp, leads([r for _, r in exp])):
        if ic is None: ic = IC.pick(t or x, x)
        cards.append((t, x, ic))
    return cards

def step_txt(tx):
    t, x = tx
    return (f"<h4>{inline(t)}</h4>" if t else "") + f"<p>{inline(x)}</p>"

def steps_html(items, incol=False):
    L = max(len(IC.strip(x)) for x in items)
    if not incol and ((len(items) <= 3 and L <= 120) or (len(items) == 4 and L <= 90) or (len(items) == 5 and L <= 70)):
        st = "".join(f'<div class="st" style="--c:{PAL[k % len(PAL)][1]};--bg:{PAL[k % len(PAL)][0]}"><b>{k+1}</b><div class="sx">{step_txt(x)}</div></div>' for k, x in enumerate(leads(items)))
        return f'<div class="steps" style="--n:{len(items)}">{st}</div>'
    st = "".join(f'<div class="tr" style="--c:{PAL[k % len(PAL)][1]}"><b>{k+1}</b><div class="sx">{step_txt(x)}</div></div>' for k, x in enumerate(leads(items)))
    return f'<div class="tline">{st}</div>'

NUMERIC = re.compile(r"^[\d,.\s%x×:+\-–]+$")

def table_html(rows, info, incol, dense=False):
    if (info and not dense and len(rows[0]) == 2 and 2 <= len(rows) - 1 <= 6
            and all(len(IC.strip(c)) <= 110 for r in rows for c in r)
            and not any(NUMERIC.match(IC.strip(r[0])) for r in rows[1:])
            and all(len(r) == 2 for r in rows)):
        cards = []
        for r in rows[1:]:
            ic, t = IC.explicit(r[0])
            cards.append((t, r[1], ic or IC.pick(t, r[1])))
        cap = f'<div class="tcap"><span>{inline(rows[0][0])}</span><i></i><span>{inline(rows[0][1])}</span></div>'
        return cap + ilist(cards, incol, "tcards")
    first = [IC.strip(r[0]) for r in rows[1:]]
    picks = [IC.pick(c) for c in first]
    use_ic = (info and len(rows) <= 9 and max(len(c) for c in first) <= 30
              and sum(1 for x in picks if x) >= 0.6 * len(picks))
    h = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
    b = ""
    for k, r in enumerate(rows[1:]):
        tds = []
        for j, c in enumerate(r):
            if j == 0 and use_ic:
                tds.append(f'<td class="c0"><span class="ti">{IC.svg(picks[k] or "arrow")}</span>{inline(c)}</td>')
            else:
                tds.append(f'<td{" class=c0" if j == 0 else ""}>{inline(c)}</td>')
        b += "<tr>" + "".join(tds) + "</tr>"
    return f'<table class="t"><tr>{h}</tr>{b}</table>'

def render_body(lines, ctx=None):
    """Generic block renderer. Returns HTML string."""
    out, i = [], 0
    para = []
    info = bool(ctx and ctx.get("info"))
    incol = False
    dense = any(l.strip().startswith(("flow:", "stack:", "tree:", "```")) for l in lines)
    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s.startswith("```"):
            flush()
            info = s[3:].strip()
            buf = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i]); i += 1
            out.append(codeblock("\n".join(buf), info)); i += 1; continue
        if not s:
            flush(); i += 1; continue
        if s.startswith("### "):
            flush(); out.append(f"<h3>{inline(s[4:])}</h3>"); i += 1; continue
        if s == "<<":
            flush(); incol = True
            out.append('<div class="two"><div>'); i += 1; continue
        if s == "<<<":
            flush(); incol = True; out.append('<div class="two wide-left"><div>'); i += 1; continue
        if s == "||":
            flush(); out.append('</div><div>'); i += 1; continue
        if s == ">>":
            flush(); incol = False; out.append('</div></div>'); i += 1; continue
        if s.startswith("stat:"):
            flush(); st = []
            while i < len(lines) and lines[i].strip().startswith("stat:"):
                b = [x.strip() for x in lines[i].strip()[5:].split("|")]
                ic = b[2] if len(b) > 2 and b[2] in IC.ICONS else IC.pick(b[1] if len(b) > 1 else b[0])
                st.append((b[0], b[1] if len(b) > 1 else "", ic)); i += 1
            h = ""
            for k, (v, l, ic) in enumerate(st):
                bg, col = PAL[k % len(PAL)]
                h += (f'<div class="stat" style="--bg:{bg};--c:{col}">' + (f'<span class="ib">{IC.svg(ic)}</span>' if ic else "")
                      + f'<div class="sv">{inline(v)}</div><div class="sl">{inline(l)}</div></div>')
            out.append(f'<div class="stats" style="--n:{len(st)}">{h}</div>'); continue
        if s.startswith("* "):
            flush(); cards = []
            while i < len(lines) and lines[i].strip().startswith("* "):
                b = [x.strip() for x in lines[i].strip()[2:].split("|")]
                ic = b[2] if len(b) > 2 and b[2] in IC.ICONS else IC.pick(b[0], b[1] if len(b) > 1 else "")
                cards.append((b[0], b[1] if len(b) > 1 else "", ic)); i += 1
            out.append(ilist(cards, incol)); continue
        if s.startswith("|"):
            flush(); rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            out.append(table_html(rows, info, incol, dense)); continue
        m = re.match(r"^(\d+)\.\s+(.*)", s)
        if s.startswith("- ") or m:
            flush(); tag = "ol" if m else "ul"; items = []
            while i < len(lines):
                t = lines[i].strip()
                mm = re.match(r"^(\d+)\.\s+(.*)", t)
                if tag == "ul" and t.startswith("- "): items.append(t[2:])
                elif tag == "ol" and mm: items.append(mm.group(2))
                else: break
                i += 1
            if info and tag == "ul" and 2 <= len(items) <= 6:
                out.append(ilist(bullet_cards(items), incol)); continue
            if info and tag == "ol" and 2 <= len(items) <= 7:
                out.append(steps_html(items, incol)); continue
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); continue
        if s.startswith("[] "):
            flush(); items = []
            while i < len(lines) and lines[i].strip().startswith("[] "):
                items.append(lines[i].strip()[3:]); i += 1
            out.append('<ul class="chk">' + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>"); continue
        if s.startswith("+ "):
            flush(); cards = []
            while i < len(lines) and lines[i].strip().startswith("+ "):
                bits = [b.strip() for b in lines[i].strip()[2:].split("|")]
                cards.append(bits); i += 1
            n = min(len(cards), 4) if len(cards) != 4 else 2
            if len(cards) == 4: n = 4 if all(len(" ".join(c)) < 90 for c in cards) else 2
            cs = []
            for c in cards:
                body = "".join(f"<p>{inline(x)}</p>" for x in c[1:2])
                if len(c) > 2 and c[2].startswith("http"):
                    body += f'<p class="cap"><a href="{html.escape(c[2])}" target="_blank" rel="noopener">{html.escape(c[2])}</a></p>'
                cs.append(f'<div class="card"><h3>{inline(c[0])}</h3>{body}</div>')
            out.append(f'<div class="cards" style="--n:{n}">' + "".join(cs) + "</div>"); continue
        if s.startswith("? "):
            flush(); cards = []
            while i < len(lines) and lines[i].strip().startswith(("? ", "! ")):
                t = lines[i].strip()
                if t.startswith("? "):
                    lbl, _, q = t[2:].partition("|"); cards.append([lbl.strip(), q.strip(), ""])
                else:
                    cards[-1][2] = t[2:]
                i += 1
            n = len(cards) if len(cards) <= 3 else 2
            cs = "".join(f'<div class="rc"><div class="lbl">{inline(l)}</div><div class="q">{inline(q)}</div>' + (f'<div class="a step">{inline(a)}</div>' if a else "") + "</div>" for l, q, a in cards)
            out.append(f'<div class="recap" style="--n:{n}">{cs}</div>'); continue
        if s.startswith("opt:"):
            flush(); opts = []
            while i < len(lines) and lines[i].strip().startswith("opt:"):
                opts.append(lines[i].strip()[4:].strip()); i += 1
            ans = ctx.get("ans", "") if ctx is not None else ""
            o = []
            for k, x in enumerate(opts):
                L = "ABCD"[k]
                o.append(f'<div class="opt{" right-ans" if L == ans else ""}"><b>{L}</b><span>{inline(x)}</span></div>')
            out.append('<div class="opts">' + "".join(o) + "</div>"); continue
        if s.startswith("ans:"):
            flush(); continue
        for key, fn in (("flow:", flow_svg), ("stack:", stack_svg), ("tree:", tree_svg)):
            if s.startswith(key):
                flush(); out.append('<div class="dia">' + fn(s[len(key):].strip()) + "</div>"); break
        else:
            if s.startswith("> "):
                flush(); out.append(f'<p class="take">{inline(s[2:])}</p>')
            elif s.startswith("~ "):
                flush(); out.append(f'<p class="cap">{inline(s[2:])}</p>')
            elif s.startswith("@ "):
                flush(); out.append(f'<p class="done">Done when: <b>{inline(s[2:])}</b></p>')
            elif s.startswith("where:"):
                flush(); out.append(f'<p class="where">{inline(s[6:].strip())}</p>')
            elif s.startswith("= "):
                flush(); buf = []
                while i < len(lines) and lines[i].strip().startswith("= "):
                    buf.append(lines[i].strip()[2:]); i += 1
                out.append('<div class="out"><div class="lbl">Output</div>' + html.escape("\n".join(buf)) + "</div>"); continue
            elif s.startswith("!! "):
                flush(); out.append(f'<div class="step"><p class="take">{inline(s[3:])}</p></div>')
            else:
                para.append(s)
            i += 1
            continue
        i += 1
    flush()
    return "\n".join(out)

def pull(lines, key):
    for k, ln in enumerate(lines):
        if ln.strip().startswith(key):
            v = ln.strip()[len(key):].strip()
            return v, lines[:k] + lines[k + 1:]
    return None, lines

def timer(mins, label="Time for this task"):
    sec = int(round(float(mins) * 60))
    return f'<div class="timer" data-sec="{sec}"><div class="tl">{label}</div><div class="tv">00:00</div><div class="tb"><button class="go">Start</button><button class="rs">Reset</button></div></div>'

def split_out(lines):
    """separate '= ' output lines from the rest"""
    o = [l.strip()[2:] for l in lines if l.strip().startswith("= ")]
    rest = [l for l in lines if not l.strip().startswith("= ")]
    return o, rest

# ---------------------------------------------------------------- slide renderers
def render_slide(kind, arg, lines, meta, num):
    cls, inner, extra = "", "", ""
    if kind == "cover":
        cls = "cover"
        inner = (f'<div class="art">{cover_art(meta["id"])}</div><div class="ct"><div class="num">{meta["lecture"]}</div>'
                 f'<h1>{inline(meta["title"])}</h1><div class="course">{COURSE}</div>'
                 f'<div class="meta">Lecture {meta["lecture"]} · Week {week(meta["lecture"])} · {CLASS_MIN} minutes · {meta.get("co","")}</div></div>')
        return cls, inner
    if kind == "section":
        sic = f'<div class="sic">{IC.svg(IC.pick(arg) or "arrow")}</div>'
        return "section", f'<div class="c">{sic}<h2>{inline(arg)}</h2></div>'
    if kind == "statement":
        return "statement", f'<div class="c"><h2>{inline(" ".join(l.strip() for l in lines if l.strip()))}</h2></div>'
    if kind == "attendance":
        b = render_body(lines)
        return "has-timer", f'<div class="body"><h2>Check-in</h2>{b}</div>{timer(arg or 3, "Attendance closes in")}'
    if kind == "homework":
        sub, lines = pull(lines, "sub:")
        return "", f'<div class="body"><h2>Homework check</h2>' + (f'<p class="sub">{inline(sub)}</p>' if sub else "") + render_body(lines) + "</div>"
    if kind in ("key", "watch", "note"):
        lbl = {"key": "Key idea", "watch": "Watch out", "note": "Note"}[kind]
        bic = IC.svg({"key": "idea", "watch": "alert", "note": "book"}[kind], "bic")
        title = f"<h2>{inline(arg)}</h2>" if arg else ""
        return "", f'<div class="body">{title}<div class="box {kind}">{bic}<div class="lbl">{lbl}</div>{render_body(lines)}</div></div>'
    if kind == "def":
        outs, rest = split_out(lines)
        code = []
        txt = []
        inside = False; info = ""
        for l in rest:
            if l.strip().startswith("```"):
                if inside: inside = False
                else: inside = True; info = l.strip()[3:].strip()
                continue
            (code if inside else txt).append(l)
        ex = ""
        if code:
            o = ('<div class="out"><div class="lbl">Output</div>' + html.escape("\n".join(outs)) + "</div>") if outs else ""
            ex = f'<div class="cap" style="color:#2f6fb5">Example</div><div class="ex">{codeblock(chr(10).join(code), info)}{o}</div>'
        return "", f'<div class="body"><div class="box def"><div class="lbl">Definition</div><div class="term">{html.escape(arg)}</div>{render_body(txt)}</div>{ex}</div>'
    if kind == "predict":
        outs, rest = split_out(lines)
        code, txt, inside, info = [], [], False, ""
        for l in rest:
            if l.strip().startswith("```"):
                inside = not inside
                if inside: info = l.strip()[3:].strip()
                continue
            (code if inside else txt).append(l)
        o = '<div class="out step"><div class="lbl">Output</div>' + html.escape("\n".join(outs)) + "</div>"
        expl = render_body(txt)
        return "", f'<div class="body"><h3>{inline(arg or "What does this print?")}</h3>{codeblock(chr(10).join(code), info)}{o}<div class="step">{expl}</div></div>'
    if kind == "handson":
        mins, _, title = arg.partition(" ")
        ans, lines = pull(lines, "answers:")
        foot = f'<div class="ans-ref">Answers: {inline(ans)}</div>' if ans else ""
        return "has-timer", f'<div class="body"><div class="kicker">Hands-on</div><h2>{inline(title)}</h2>{render_body(lines)}</div>{timer(mins)}{foot}'
    if kind == "activity":
        mins, _, rest = arg.partition(" ")
        label, _, title = rest.partition("|")
        return "has-timer", f'<div class="body"><div class="kicker">Activity · {inline(label.strip())}</div><h2>{inline(title.strip())}</h2>{render_body(lines)}</div>{timer(mins)}'
    if kind in ("recap", "checkpoint"):
        t = arg or ("Section recap" if kind == "recap" else "Checkpoint")
        return "", f'<div class="body"><h2>{inline(t)}</h2>{render_body(lines)}</div>'
    if kind == "agenda":
        segs = arg
        bar = "".join(f'<div class="sg" style="--c:{PAL[k % len(PAL)][1]};--bg:{PAL[k % len(PAL)][0]};flex:{m}"><b>{m}</b></div>' for k, (t, m, ic) in enumerate(segs))
        t0, rows = 0, ""
        for k, (t, m, ic) in enumerate(segs):
            rows += (f'<div class="ar" style="--c:{PAL[k % len(PAL)][1]};--bg:{PAL[k % len(PAL)][0]}"><span class="at">{t0:02d}–{t0+m:02d}</span>'
                     f'<span class="ib">{IC.svg(ic)}</span><p>{inline(t)}</p><em>{m} min</em></div>')
            t0 += m
        return "agenda", (f'<div class="body"><div class="kicker">One class, {CLASS_MIN} minutes</div><h2>Plan for today</h2><div class="sgs">{bar}</div>'
                          f'<div class="ars">{rows}</div><p class="cap">{MCQ_CLASS} quick questions in class, {MCQ_SEC} seconds each. {MCQ_POST} more in the post-class quiz.</p></div>')
    if kind == "story":
        key, _, title = arg.partition("|")
        where, lines = pull(lines, "where:")
        out = ""
        for l in lines:
            m = re.match(r"^(\w+): (.+)$", l.strip())
            if m and m.group(1) in PP.CAST:
                role, col, _ = PP.CAST[m.group(1)]
                out += (f'<div class="say" style="--c:{col}">{PP.avatar(m.group(1))}<div class="bub"><div class="who"><b>{m.group(1)}</b> {role}</div>{inline(m.group(2))}</div></div>')
            elif l.strip().startswith("> "):
                out += f'<p class="take">{inline(l.strip()[2:])}</p>'
            elif l.strip(): raise SystemExit(f"story line not understood in {meta['id']}: {l}")
        return "story", (f'{photo(key.strip(), "left")}<div class="scene"><small>Scene</small>{inline(where or "")}</div>'
                         f'<div class="body"><h2>{inline(title.strip())}</h2><div class="says">{out}</div></div>')
    if kind == "tool":
        key, _, title = arg.partition("|"); key = key.strip(); sc = SCREENS[key]
        notes, marks, cap = "", "", ""
        for l in lines:
            m = re.match(r"^- (\d+),(\d+) \| (.+)$", l.strip())
            if m:
                n = marks.count("<i") + 1
                marks += f'<i style="left:{m[1]}%;top:{m[2]}%">{n}</i>'; notes += f"<li><b>{n}</b><p>{inline(m[3])}</p></li>"
            elif l.strip().startswith("~ "): cap = f'<p class="cap">{inline(l.strip()[2:])}</p>'
            elif l.strip(): raise SystemExit(f"tool line not understood in {meta['id']}: {l}")
        wide = sc["w"] / sc["h"] > 2.25
        W, H = (1168, 400) if wide else (800, 540)
        z = min(W / sc["w"], H / sc["h"]); w, h = round(sc["w"] * z), round(sc["h"] * z)
        return "tool" + (" wide" if wide else ""), (f'<div class="body"><div class="kicker">The real tool</div><h2>{inline(title.strip())}</h2><div class="tw"><button class="shot" type="button" title="Click to enlarge" style="width:{w}px;height:{h}px">'
                        f'<img src="../assets/screens/{key}.webp" alt="{html.escape(sc["alt"])}">{marks}</button><ol class="tn">{notes}</ol></div>{cap}</div>')
    if kind == "real":
        key, _, title = arg.partition("|")
        rows, take, k = "", "", 0
        for l in lines:
            l = l.strip()
            if l.startswith("> "): take = f'<p class="take">{inline(l[2:])}</p>'
            elif l:
                a, eq, b = l.partition(" = ")
                if not eq: raise SystemExit(f"real line needs ' = ' in {meta['id']}: {l}")
                bg, col = PAL[k % len(PAL)]; k += 1
                rows += f'<div class="rl" style="--bg:{bg};--c:{col}"><p>{inline(a)}</p>{IC.svg("arrow")}<p><b>{inline(b)}</b></p></div>'
        return "real", (f'{photo(key.strip(), "right")}<div class="body"><div class="kicker">In real life</div><h2>{inline(title.strip())}</h2>'
                        f'<div class="rlh"><span>In real life</span><span>In data engineering</span></div><div class="rls">{rows}</div>{take}</div>')
    if kind in ("mcq", "mcqans"):
        ansline = next((l.strip()[4:].strip() for l in lines if l.strip().startswith("ans:")), "")
        L, _, why = ansline.partition("|")
        L = L.strip()
        q = [l for l in lines if not l.strip().startswith(("opt:", "ans:"))]
        opts = [l.strip()[4:].strip() for l in lines if l.strip().startswith("opt:")]
        qn = arg[1:]
        ql = f"Practice question {qn}" if arg[0] == "x" else f"Question {qn} of {MCQ_CLASS}"
        who = list(PP.CAST)[(int(meta["lecture"]) * 5 + int(qn)) % len(PP.CAST)]
        done = kind == "mcqans"
        ob = ""
        for k, x in enumerate(opts):
            c = "opt" + ((" right" if "ABCD"[k] == L else " dim") if done else "")
            ob += (f'<div class="{c}" data-l="{"ABCD"[k]}"' + ("" if done else ' role="button" tabindex="0"') + f'><b>{"ABCD"[k]}</b><span>{inline(x)}</span></div>')
        body = render_body(q)
        if done:
            return "mcqans", (f'<div class="body"><div class="kicker">{ql} · answer</div><div class="mq">{body}</div><div class="opts">{ob}</div>'
                              f'<div class="why">{PP.avatar(who)}<div class="bub"><div class="who"><b>{who}</b> <span class="verdict"></span></div><b>{L}.</b> {inline(why.strip())}</div></div></div>')
        return "mcq", (f'<div class="body"><div class="kicker">{ql}</div><h2>Which one is correct?</h2><div class="mq">{body}</div><div class="opts">{ob}</div></div>'
                       f'<div class="count" data-sec="{MCQ_SEC}"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="52"/><circle class="run" cx="60" cy="60" r="52" pathLength="100"/></svg><b>{MCQ_SEC}</b></div>'
                       f'<div class="mctl"><button class="mp">Pause</button><button class="ma">+10 s</button><button class="ms">Show answer</button></div>'
                       f'<div class="host">{PP.avatar(who)}<span><b>{who}</b> asks</span></div>')
    if kind == "takeaways":
        items = [re.sub(r"^\d+\.\s*", "", l.strip()) for l in lines if l.strip()]
        tk = "".join(f"<b>{k+1}</b><p>{inline(x)}</p>" for k, x in enumerate(items))
        return "", f'<div class="body"><h2>Takeaways</h2><div class="tk">{tk}</div></div>'
    if kind == "explore":
        return "", f'<div class="body"><div class="kicker">Explore</div><h2>Explore after class</h2>{render_body(lines)}</div>'
    if kind == "thanks":
        nxt, lines = pull(lines, "next:")
        b = '<div class="cap" style="color:#2f6fb5">Homework</div>' + render_body(lines)
        if nxt: b += f'<p class="take">{inline(nxt)}</p>'
        return "thanks", f'<div class="body"><h2>Thank you</h2>{b}</div>'
    if kind == "appendix":
        return "section", f'<div class="c"><h2>Extra slides</h2><p class="sub">Lecture {meta["lecture"]}: check values, reference tables and practice for after class</p></div>'
    # generic
    kick, lines = pull(lines, "kicker:")
    sub, lines = pull(lines, "sub:")
    head = (f'<div class="kicker">{inline(kick)}</div>' if kick else "") + (f"<h2>{inline(arg)}</h2>" if arg else "") + (f'<p class="sub">{inline(sub)}</p>' if sub else "")
    return "", f'<div class="body">{head}{render_body(lines, {"info": True})}</div>'

def questions(meta):
    """questions/qNN.txt -> {"class": [...], "post": [...]}, options in a fixed shuffled order"""
    bank = {}
    for sec in (ROOT / "questions" / f'q{int(meta["lecture"]):02d}.txt').read_text().split("## ")[1:]:
        name, _, body = sec.partition("\n")
        items = [("\n" + x).split("\n")[1:] for x in re.split(r"(?m)^Q: ", body)[1:]]
        keys = list("ABCD" * (len(items) // 4 + 1)); random.Random(f'{meta["lecture"]}{name}').shuffle(keys)
        qs = []
        for (q, *rest), key in zip(items, keys):
            right = next(l[2:] for l in rest if l.startswith("+ "))
            opts = [l[2:] for l in rest if l.startswith("- ")]
            random.Random(q).shuffle(opts); opts.insert("ABCD".index(key), right)
            qs.append({"q": q, "opts": opts, "ans": key, "why": next(l[2:] for l in rest if l.startswith("> "))})
        bank[name.strip()] = qs
    if len(bank["post"]) != MCQ_POST: sys.exit(f'q{meta["lecture"]}: {len(bank["post"])} post-class questions')
    return bank

def mcq_lines(q):
    return [q["q"]] + ["opt: " + o for o in q["opts"]] + [f'ans: {q["ans"]} | {q["why"]}']

def pages(slides):
    return sum(1 for s in slides if s[0] != "mcqans")

def parse_session(path):
    text = path.read_text()
    deck_txt, _, ws_txt = text.partition("\n=== worksheet")
    meta, slides = {}, []
    cur = None
    for ln in deck_txt.split("\n"):
        if ln.startswith("== "):
            head = ln[3:].strip()
            kind, _, arg = head.partition(" ")
            cur = [kind, arg.strip(), []]
            slides.append(cur)
        elif cur is None:
            if ":" in ln:
                k, _, v = ln.partition(":"); meta[k.strip()] = v.strip()
        else:
            cur[2].append(ln)
    meta["id"] = path.stem
    meta["bank"] = questions(meta)
    main = next((i for i, x in enumerate(slides) if x[0] == "appendix"), len(slides))
    at = next((i for i, x in enumerate(slides[:main]) if x[0] == "quiz"), None)
    if at is not None: del slides[at]; main -= 1
    else: at = next(i for i, x in enumerate(slides[:main]) if x[0] in ("handson", "takeaways"))
    slides[at:at] = [["mcq", "q0", mcq_lines(q)] for q in meta["bank"]["class"]]
    n = 0
    for x in slides:
        if x[0] == "appendix": break
        if x[0] == "mcq": n += 1; x[1] = f"q{n}"
    if n != MCQ_CLASS: sys.exit(f"{path.stem} has {n} in-class questions, not {MCQ_CLASS}")
    for x in slides:
        if x[0] == "thanks" and int(meta["lecture"]) + 1 in SG.BY_LEC: x[2].insert(0, f'- Before next class: follow the setup guide "{SG.BY_LEC[int(meta["lecture"]) + 1]["name"]}" on the course site')
        if x[0] == "thanks": x[2].insert(0, f"- Post-class quiz: {MCQ_POST} questions on the course site (10 min)")
    slides = [x for s in slides for x in ((s, ["mcqans", s[1], s[2]]) if s[0] == "mcq" else (s,))]
    slides[0:0] = [["cover", "", []], ["agenda", agenda(slides, meta["lecture"] == "30"), []]]
    return meta, slides, ws_txt

def agenda(slides, last=False):
    """Split the class hour over the sections of the deck."""
    fixed = [("Check-in and homework", 4, "check"), ("The story", 2, "chat" if "chat" in IC.ICONS else "users")]
    secs, hand = [], None
    for kind, arg, lines in slides:
        if kind == "takeaways": break
        if kind == "section":
            if arg.lower() in ("studio",) or arg.startswith("Lab "): continue
            secs.append([arg, 0, 0])
        elif kind == "handson":
            m, _, t = arg.partition(" "); hand = (("Hands-on: " + t) if "sprint" not in t else t, int(m), "pencil")
        elif kind == "activity" and secs: secs[-1][2] += int(arg.split()[0])
        elif secs: secs[-1][1] += 1
    wrap = ("Takeaways and homework", 4, "target")
    quiz = ("Quick quiz", 4, "clock")
    left = CLASS_MIN - 14 - hand[1]
    w = [n + 2 + 2 * a for _, n, a in secs]
    mins = [max(3, round(left * x / sum(w))) for x in w]
    mins[mins.index(max(mins))] += left - sum(mins)
    mid = [(t, m, IC.pick(t) or "idea") for (t, _, _), m in zip(secs, mins)]
    return fixed + mid + ([hand, quiz] if last else [quiz, hand]) + [wrap]

MARK = f'<div class="mark"><span>ETL &amp; Data<br>Engineering</span><i></i></div>'

def build_deck(meta, slides, extra=False):
    out = []
    n = 0
    for kind, arg, lines in slides:
        n += kind != "mcqans"
        cls, inner = render_slide(kind, arg, lines, meta, n)
        pg = "" if kind == "cover" else f'<div class="pg">{n:02d}</div>'
        out.append(f'<section class="slide {cls}" data-p="{n}">{MARK}{inner}{pg}</section>')
    title = f'L{meta["lecture"]} · {meta["title"]}'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(re.sub(r"[*`]", "", title))} · {COURSE}</title><link rel="stylesheet" href="../assets/deck.css?v={VER}"></head><body>
<div id="stage"><div id="deck">
{chr(10).join(out)}
</div></div><div id="prog"></div><div id="ov"></div>
<div id="bar"><button id="bf" title="Full screen (F)">⤢</button><button id="bp" title="Previous">←</button><button id="bn" title="Next">→</button><button id="bo" title="Overview (O)">▦</button><span class="cnt"><b id="n">1</b> / <span id="tot"></span></span><span class="ttl">{html.escape(COURSE)} · Lecture {meta["lecture"]}{" · Extra slides" if extra else ""}</span></div>
<script src="../assets/deck.js?v={VER}"></script></body></html>'''

# ---------------------------------------------------------------- worksheet
def build_ws(meta, ws_txt):
    lines = ws_txt.split("\n")[1:]
    wmeta = {}
    body = []
    exn = 0
    i = 0
    while i < len(lines) and re.match(r"^(sub|starter):", lines[i].strip()):
        k, _, v = lines[i].strip().partition(":"); wmeta[k] = v.strip(); i += 1
    # first pass: parts and counts for the header and roadmap
    parts = []
    for l in lines[i:]:
        m = re.match(r"^## Part (\d+)\.\s*(.*)$", l.strip())
        if m: parts.append((m.group(1), m.group(2)))
    n_ex = sum(1 for l in lines if l.strip().startswith(("ex ", "exlist")))
    n_chk = sum(1 for l in lines if l.strip().startswith("check |"))
    mins = sum(int(x) for x in re.findall(r"\((\d+) min\)", ws_txt))
    pal = PAL[0]
    para = []
    def flush():
        if para: body.append("<p>" + inline(" ".join(para)) + "</p>"); para.clear()
    def sty(pl): return f'style="--bg:{pl[0]};--c:{pl[1]}"'
    while i < len(lines):
        s = lines[i].strip()
        if not s: flush(); i += 1; continue
        if s.startswith("```"):
            flush(); buf = []; i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i]); i += 1
            body.append("<pre>" + html.escape("\n".join(buf)) + "</pre>"); i += 1; continue
        if s.startswith("## "):
            flush()
            m = re.match(r"^Part (\d+)\.\s*(.*)$", s[3:])
            if m:
                k = int(m.group(1)) - 1; pal = PAL[k % len(PAL)]
                ic = IC.pick(m.group(2)) or "pencil"
                body.append(f'<h2 class="part" {sty(pal)}><b>{m.group(1)}</b><span class="pi">{IC.svg(ic)}</span><span><small>Part {m.group(1)}</small>{inline(m.group(2))}</span></h2>')
            else:
                ic = "book" if s[3:].strip().lower() == "notes" else (IC.pick(s[3:]) or "arrow")
                pal = PAL[0]
                body.append(f'<h2 class="part plain" {sty(pal)}><span class="pi">{IC.svg(ic)}</span><span>{inline(s[3:])}</span></h2>')
        elif s.startswith("#### "):
            flush(); t = s[5:]
            ic, pl = ("star", PAL[5]) if "early" in t.lower() else (("target", PAL[2]) if "final" in t.lower() else ("arrow", PAL[0]))
            body.append(f'<h4 class="sh" {sty(pl)}><span class="pi">{IC.svg(ic)}</span>{inline(t)}</h4>')
        elif s.startswith("ex "):
            flush(); exn += 1
            n, _, q = s[3:].partition("|"); q = q.strip()
            tm = re.match(r"^([\d.]+)?\s*\((\d+) min\)\s*(.*)$", q)
            num, pill = "", ""
            if tm:
                num = tm.group(1) or ""; pill = f'<span class="pill">{IC.svg("clock")}{tm.group(2)} min</span>'; q = tm.group(3)
            else:
                nm = re.match(r"^([\d.]+)\s+(.*)$", q)
                if nm: num, q = nm.group(1), nm.group(2)
            body.append(f'<div class="ex" {sty(pal)}><div class="h"><span class="pi">{IC.svg("pencil")}</span>EXERCISE {exn}'
                        + (f'<em>{num}</em>' if num else "") + f'{pill}</div><div class="q">{inline(q)}'
                        + '<div class="ln"></div>' * int(n.strip() or 1) + "</div></div>")
        elif s.startswith("exlist"):
            flush(); exn += 1; items = []; i += 1
            while i < len(lines) and re.match(r"^\d+\.", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s*", "", lines[i].strip())); i += 1
            body.append(f'<div class="ex final" {sty(PAL[2])}><div class="h"><span class="pi">{IC.svg("target")}</span>EXERCISE {exn}</div><div class="q"><ol>' + "".join(f"<li>{inline(x)}</li>" for x in items) + '</ol><div class="bigbox"></div></div></div>'); continue
        elif s.startswith("check |"):
            flush(); body.append(f'<div class="chk"><div class="h"><span class="pi">{IC.svg("check")}</span>CHECK</div><div class="q">{inline(s[7:].strip())}<div class="init"><i></i> Instructor checked <u></u> initials</div></div></div>')
        elif s.startswith("|"):
            flush(); rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            h = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            b = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            body.append(f'<table {sty(pal)}><tr>{h}</tr>{b}</table>'); continue
        elif s.startswith("- "):
            flush(); items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append(lines[i].strip()[2:]); i += 1
            cards = "".join(f'<div class="nc" {sty(PAL[k % len(PAL)])}><span class="pi">{IC.svg(IC.pick(x) or "idea")}</span><p>{inline(x)}</p></div>' for k, x in enumerate(items))
            body.append(f'<div class="notes">{cards}</div>'); continue
        else:
            para.append(s)
        i += 1
    flush()
    starter = f'<div class="starter"><span class="pi">{IC.svg("file")}</span><p>{inline(wmeta["starter"])}</p></div>' if wmeta.get("starter") else ""
    road = ""
    if parts:
        road = '<div class="road">' + "".join(
            f'<div class="rs" {sty(PAL[(int(n)-1) % len(PAL)])}><b>{n}</b><span class="pi">{IC.svg(IC.pick(t) or "pencil")}</span><p>{inline(t)}</p></div>'
            for n, t in parts) + "</div>"
    pl = lambda n, w: f"{w}{'' if n == 1 else 's'}"
    facts = [(str(len(parts)), pl(len(parts), "part"), "layers"), (str(n_ex), pl(n_ex, "exercise"), "pencil"), (str(n_chk), pl(n_chk, "check"), "check")]
    if mins: facts.append((f"{mins}", "min of timed work", "clock"))
    fx = "".join(f'<div class="fact"><span class="pi">{IC.svg(ic)}</span><b>{v}</b><small>{l}</small></div>' for v, l, ic in facts if v != "0")
    t = f'Lecture {meta["lecture"]}: {meta["title"]}'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Worksheet · {html.escape(re.sub(r"[*`]", "", t))}</title><link rel="stylesheet" href="../assets/worksheet.css?v={VER}"></head><body>
<div class="tools"><a href="worksheet.pdf" target="_blank">PDF</a><button onclick="print()">Print</button></div>
<div class="page"><div class="band"><div class="lno"><small>Lecture</small>{meta["lecture"]}</div><div class="bt"><div class="eyebrow">{COURSE} · Worksheet · Week {week(meta["lecture"])} · {meta.get("co","")}</div><h1>{inline(meta["title"])}</h1><div class="wsub">{inline(wmeta.get("sub",""))}</div></div></div>
<div class="facts">{fx}</div>
<div class="who"><b style="font-weight:400">Name</b><span></span><b style="font-weight:400">Roll no.</b><span></span><b style="font-weight:400">Date</b><span></span></div>
{starter}{road}{chr(10).join(body)}<div class="foot">etl-{meta["id"]} · {COURSE} · Lecture {meta["lecture"]} worksheet</div></div></body></html>'''

# ---------------------------------------------------------------- hub
def build_hub(entries):
    rows = []
    for e in entries:
        if int(e["lecture"]) in SG.BY_LEC:
            g = SG.BY_LEC[int(e["lecture"])]
            rows.append(f'<a class="su" href="setup/{g["id"]}.html" data-id="{g["id"]}" data-before="{e["id"]}" data-q="{html.escape(("setup install " + g["name"]).lower())}"><small>Setup, before L{int(e["lecture"])}</small><span>{html.escape(g["name"])}</span></a>')
        q = html.escape(f'{e["id"]} l{e["lecture"]} {re.sub(r"[*`]", "", e["title"]).lower()} {e["co"].lower()}')
        rows.append(f'<a class="s" href="{e["id"]}/index.html#/1" data-id="{e["id"]}" data-deck="{e["id"]}/index.html#/1" data-sheet="{e["id"]}/worksheet.html" data-quiz="{e["id"]}/quiz.html" data-outline="{e["id"]}/outline.html" data-extra="{e["id"] + "/extra.html" if e["x"] else ""}" data-q="{q}"><b>L{e["lecture"]}</b><span>{inline(e["title"])}</span><small>Week {week(e["lecture"])} · {CLASS_MIN} min · {e["co"]} · {e["n"]} slides</small></a>')
        if int(e["lecture"]) == MIDSEM_AFTER:
            rows.append(f'<div class="sep">Mid-semester examination · Lectures 1 to {MIDSEM_AFTER}</div>')
    tpl = (ENG / "hub.html").read_text()
    return tpl.replace("{{ROWS}}", "\n".join(rows)).replace("{{N}}", str(len(entries))).replace("{{COURSE}}", COURSE).replace("{{MIN}}", str(CLASS_MIN)).replace("{{MC}}", str(MCQ_CLASS)).replace("{{MP}}", str(MCQ_POST))

def build_credits():
    li = "".join(f'<tr><td><img src="assets/photos/{k}.jpg" alt="" loading="lazy"></td><td><a href="{html.escape(c["page"])}">{html.escape(c["title"])}</a></td><td>{html.escape(c["artist"])}</td><td>{html.escape(c["lic"])}</td></tr>' for k, c in sorted(PHOTOS.items()))
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Photo and screen credits</title>'
            '<style>body{font:15px/1.5 system-ui,sans-serif;max-width:960px;margin:32px auto;padding:0 16px;color:#1f2937}h1{color:#174374}table{border-collapse:collapse;width:100%}td{padding:8px;border-bottom:1px solid #e5e7eb;vertical-align:middle;overflow-wrap:anywhere}img{width:110px;height:70px;object-fit:cover;border-radius:6px;display:block}</style></head><body>'
            f'<h1>Photo and screen credits</h1><p>Real-life photos come from Wikimedia Commons under the licences below, resized and cropped to fit the slides. The people named in the stories are fictional and are not the people in the photos. <a href="index.html">Back to the lectures</a></p><table>{li}</table>'
            '<h2>Tool screens</h2><p>The Spark, Jupyter, Delta Lake, Airflow, Kafka, Great Expectations, pytest and AWS CLI screens were recorded for this course with made-up BazaarKart data. Terminal windows show the real output of the commands, shortened where it was long. Apache Spark, Apache Airflow and Apache Kafka are trademarks of the Apache Software Foundation.</p>'
            '<p>The Databricks screens come from <a href="https://github.com/MicrosoftLearning/mslearn-databricks">Microsoft Learning, mslearn-databricks</a>, copyright Microsoft Corporation, used under the MIT licence and cropped to fit.</p></body></html>')

def main():
    if OUT.exists():
        for p in OUT.iterdir():
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    OUT.mkdir(exist_ok=True)
    (OUT / "assets").mkdir()
    for f in ("deck.css", "deck.js", "worksheet.css"):
        shutil.copy(ENG / f, OUT / "assets" / f)
    fonts = [l for l in (ENG / "deck.css").read_text().split("\n") if l.startswith("@font-face")]
    (OUT / "assets" / "pages.css").write_text("\n".join(fonts) + "\n" + (ENG / "pages.css").read_text())
    shutil.copytree(ENG / "fonts", OUT / "assets" / "fonts")
    shutil.copytree(ENG / "photos", OUT / "assets" / "photos")
    shutil.copytree(ENG / "screens", OUT / "assets" / "screens", ignore=shutil.ignore_patterns("*.json"))
    (OUT / "setup").mkdir()
    for g in SG.GUIDES: (OUT / "setup" / f'{g["id"]}.html').write_text(SG.setup_page(g, COURSE, inline, VER, SCREENS))
    (OUT / "credits.html").write_text(build_credits())
    entries = []
    for path in sorted(SRC.glob("s*.txt")):
        meta, slides, ws = parse_session(path)
        d = OUT / path.stem
        d.mkdir()
        cut = next((i for i, x in enumerate(slides) if x[0] == "appendix"), len(slides))
        slides, extra = slides[:cut], slides[cut:]
        if pages(slides) > MAX_SLIDES:
            sys.exit(f"{path.stem} has {pages(slides)} slides, the limit is {MAX_SLIDES}. Move some below '== appendix'.")
        (d / "index.html").write_text(build_deck(meta, slides))
        if extra: (d / "extra.html").write_text(build_deck(meta, extra, True))
        (d / "worksheet.html").write_text(build_ws(meta, ws))
        entries.append({"id": path.stem, "lecture": meta["lecture"], "co": meta.get("co", ""), "title": meta["title"], "n": pages(slides), "x": bool(extra), "slides": slides})
        (d / "outline.html").write_text(OL.class_page(meta, slides[1][1], COURSE, VER, MIDSEM_AFTER))
        (d / "quiz.html").write_text(OL.quiz_page(meta, COURSE, inline, VER))
        print(f"{path.stem}: {pages(slides)} slides + {pages(extra)} extra")
    (OUT / "index.html").write_text(build_hub(entries))
    (OUT / "outline.html").write_text(OL.outline_page(entries, COURSE, inline, VER, CLASS_MIN, MCQ_CLASS, MCQ_POST, MIDSEM_AFTER))
    (OUT / "lectures.html").write_text(OL.lectures_page(entries, COURSE, VER, CLASS_MIN, MCQ_CLASS, MCQ_POST, MIDSEM_AFTER))
    (OUT / ".nojekyll").write_text("")
    shutil.copy(ROOT / "README.md", OUT / "README.md") if (ROOT / "README.md").exists() else None
    if "--pdf" in sys.argv and Path(CHROME).exists():
        web = {OUT / f: (OUT / f).read_text() for f in ("outline.html", "lectures.html")}
        for p, t in web.items(): p.write_text(t.replace('href="index.html#', f'href="{SITE}index.html#'))
        def to_pdf(h):
            pdf = h.with_suffix(".pdf")
            with tempfile.TemporaryDirectory() as prof: subprocess.run([CHROME, "--headless=new", f"--user-data-dir={prof}", "--disable-gpu", "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
                            f"--print-to-pdf={pdf}", h.as_uri()], capture_output=True, timeout=120)
            return f"pdf {h.parent.name} {pdf.exists()}"
        with ThreadPoolExecutor(4) as pool:
            print("\n".join(pool.map(to_pdf, [OUT / e["id"] / "worksheet.html" for e in entries] + list(web))))
        for p, t in web.items(): p.write_text(t)

if __name__ == "__main__":
    main()
