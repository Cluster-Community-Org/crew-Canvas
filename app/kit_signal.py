"""Signal: the transit-signage brand direction.

Turns one run's data into a brand board and a landing page (three hero layouts).
Every value comes from an agent or the audience, so every value is escaped.

    python kit_signal.py        render the sample startup into out/signal-preview/
"""
import html
import json
import os
import sys
from pathlib import Path

import objects
import screens

HERE = Path(__file__).parent
read = lambda name: (HERE / "templates" / name).read_text(encoding="utf-8")
CSS, JS, INERTIA = read("signal.css"), read("signal.js"), read("inertia.js")  # inertia.js is shared by every kit (DESIGN.md, rule 5)
# Runs before the page paints: `js` lets the stylesheet hide first frames it is about to animate, `rm` turns motion off.
HEAD = ("<script>document.documentElement.classList.add('js');if(matchMedia('(prefers-reduced-motion: reduce)').matches"
        "||/[?&]reduce\\b/.test(location.search))document.documentElement.classList.add('rm')</script>")
FONTS = "family=Inter+Tight:wght@400;500;600;700;800;900&family=Anton&family=JetBrains+Mono:wght@400;600"
INK, FLAP = "#141414", "#252523"  # black, and the dark grey of a flap on the departure board
# Letter widths in thousandths of an em, measured in a browser, so giant type can be sized to fill a width exactly.
GLYPHS = " ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,!?'\"-:&"
FACE = {  # cap: the height of a capital. track: the letter-spacing the type is set with. other: a letter not in GLYPHS.
    "sans": dict(weight=800, cap=.734, track=-.045, other=600, widths="188,743,636,732,702,589,557,738,720,257,551,674,542,896,701,760,624,762,634,632,649,697,743,1035,710,717,652,"
                 "562,610,568,610,573,369,612,610,256,256,566,256,900,608,591,610,610,393,547,369,607,567,834,557,567,554,681,414,610,639,662,633,650,563,653,650,327,343,334,554,329,564,443,327,656"),
    "poster": dict(weight=400, cap=.859, track=.005, other=480, widths="234,485,479,474,493,412,399,485,499,227,466,472,397,746,498,486,472,494,477,461,396,474,469,712,484,446,410,"
                   "483,501,491,498,488,280,504,505,243,263,491,248,758,499,497,501,498,347,475,305,499,461,696,459,461,386,494,331,494,494,494,494,494,494,494,494,229,236,229,492,214,429,311,242,520"),
}
for face in FACE.values():
    face["widths"] = dict(zip(GLYPHS, map(int, face["widths"].split(","))))

# Each palette: the loud colour, the text colour on it, three line colours, and five named swatches for the board.
PALETTES = {
    "yellow": dict(label="Yellow line", pri="#fccc0a", on="#141414", lines=["#ee352e", "#0039a6", "#00933c"],
                   names=[("Platform Black", INK), ("Signal Yellow", "#fccc0a"), ("Tile White", "#f1f0ec"), ("Exit Red", "#ee352e"), ("Express Blue", "#0039a6")]),
    "orange": dict(label="Orange line", pri="#ff5a1f", on="#141414", lines=["#1f4fff", "#00865a", "#b933ad"],
                   names=[("Platform Black", INK), ("Flare Orange", "#ff5a1f"), ("Tile White", "#f1f0ec"), ("Cobalt", "#1f4fff"), ("Depot Green", "#00865a")]),
    "red": dict(label="Red line", pri="#e1251b", on="#ffffff", lines=["#f5b700", "#1d4ed8", "#0a8f5b"],
                names=[("Platform Black", INK), ("Signal Red", "#e1251b"), ("Tile White", "#f1f0ec"), ("Lamp Amber", "#f5b700"), ("Express Blue", "#1d4ed8")]),
}
# The symbol is always a round line bullet; the glyph inside carries the idea.
SYMBOLS = {
    "bullet": "initial letter, like a line on the map",
    "arrow": "a shortcut or a direction",
    "interchange": "connecting people or places",
    "loop": "something you come back to daily",
    "queue": "waiting, time or a line that moves",
}
# The three hero layouts of the landing page, and a note for the Developer agent on what each one is.
LAYOUTS = {"a": "Platform", "b": "Poster", "c": "Board"}
LAYOUT_NOTES = {"a": "the name as wide as the page, with the startup's own photo (whatever fits its problem: an auto, a thali, a stack of notebooks) "
                     "standing in front of its foot on the platform edge",
                "b": "the headline as a giant poster on the loud colour, a round sign wedged into it",
                "c": "the name on a split-flap departure board, with a ticket lying on it"}
e = html.escape


def light(hex_color):
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return r * .299 + g * .587 + b * .114 > 150


def arrow(turn=0):
    """A square-cut arrow pointing up-right; `turn` rotates it in degrees."""
    return (f'<svg viewBox="0 0 24 24" aria-hidden="true"><g transform="rotate({turn} 12 12)" fill="none" stroke="currentColor" '
            f'stroke-width="3.6" stroke-linecap="square"><path d="M5.5 18.5 17.5 6.5M8 6h10.2v10.2"/></g></svg>')


def mark(d, bg="var(--pri)", fg="var(--on-pri)"):
    glyph = {
        "arrow": f'<g fill="none" stroke="{fg}" stroke-width="12" stroke-linecap="square"><path d="M33 67 65 35M40 33h27v27"/></g>',
        "interchange": f'<rect x="19" y="36" width="62" height="28" rx="14" fill="{fg}"/><circle cx="34" cy="50" r="7.5" fill="{bg}"/><circle cx="66" cy="50" r="7.5" fill="{bg}"/>',
        "loop": f'<path d="M50 25a25 25 0 1 1-24 18" fill="none" stroke="{fg}" stroke-width="12"/><circle cx="26" cy="43" r="10" fill="{fg}"/>',
        "queue": f'<circle cx="31" cy="62" r="13" fill="{fg}"/><circle cx="56" cy="47" r="9.5" fill="{fg}"/><circle cx="73" cy="34" r="6.5" fill="{fg}"/>',
    }.get(d["mark"]) or (f'<text x="50" y="52" text-anchor="middle" dominant-baseline="central" fill="{fg}" '
                         f'style="font:800 58px var(--sans);letter-spacing:-.02em">{e(d["name"][:1].upper())}</text>')
    return f'<svg viewBox="0 0 100 100" role="img" aria-label="{e(d["name"])} symbol"><circle cx="50" cy="50" r="50" fill="{bg}"/>{glyph}</svg>'


def lock(d, bg="var(--pri)", fg="var(--on-pri)"):
    return f'<span class="lock">{mark(d, bg, fg)}<span>{e(d["name"])}</span></span>'


def bul(text, color=INK, on=None):
    return f'<i class="bul" style="--c:{color};--k:{on or ("#141414" if color.startswith("#") and light(color) else "#fff")}">{e(str(text))}</i>'


def lines(d):
    """Bullets 1, 2, 3 in the palette's line colours: one per feature."""
    return [bul(i + 1, c) for i, c in enumerate(d["pal"]["lines"])]


def spell(d, fifth="#ffffff"):
    """The name spelled out in line bullets. `fifth` is the neutral bullet: white on dark, black on light."""
    colors = [d["pal"]["lines"][0], d["pal"]["pri"], d["pal"]["lines"][1], d["pal"]["lines"][2], fifth]
    return '<span class="buls">' + "".join(bul(ch.upper(), colors[i % len(colors)]) for i, ch in enumerate(d["name"]) if ch.strip()) + "</span>"


def fit(text, sizes):
    """Pick a type size for the text length: sizes is [(max_chars, size), ...] and the last size is the floor."""
    return next((s for n, s in sizes if len(text) <= n), sizes[-1][1])


def span(text, font):
    """How wide the text sets, in em, from the measured letter widths."""
    f = FACE[font]
    return max(sum(f["widths"].get(ch, f["other"]) for ch in text) / 1000 + f["track"] * len(text), .4)


def big(text, font="sans"):
    """One line of giant type, as an SVG that fills its box edge to edge. The size comes from the letter widths;
    textLength then takes up the last few percent, so it still fills before the web font has loaded.
    Returns the SVG and its height in thousandths of its width."""
    f, size = FACE[font], 1000 / span(text, font)
    hang = .21 if font == "sans" and set(text) & set("gjpqy") else .02  # room under the line for a g or a y
    tall = size * (f["cap"] + .02 + hang)
    return (f'<svg class="big" viewBox="0 0 1000 {tall:.0f}" aria-hidden="true"><text y="{size * (f["cap"] + .02):.0f}" textLength="1000" '
            f'style="font:{f["weight"]} {size:.0f}px var(--{font});letter-spacing:{f["track"]}em">{e(text)}</text></svg>'), tall


def stack(text, target=370, most=460):
    """A headline as one to three lines of poster capitals, each line as wide as the page. Of every way to break
    it, take the one whose height is nearest `target` (thousandths of the width). Returns the lines, as big()
    gives them, and how much to narrow the stack if even its best break is taller than `most`."""
    words = text.upper().split() or ["·"]
    best = None
    for i in range(1, len(words) + 1):
        for j in range(i, len(words) + 1):
            rows = [big(" ".join(part), "poster") for part in (words[:i], words[i:j], words[j:]) if part]
            tall = sum(h for _, h in rows) + 24 * (len(rows) - 1)
            score = abs(tall - target) + (1000 if tall > most else 0)
            if best is None or score < best[0]:
                best = (score, rows, min(1, most / tall))
    return best[1], best[2]


def seal(d, bg=INK, fg="#fff", uid="seal"):
    """A round sign: the tagline runs round the rim and the symbol sits in the middle."""
    ring = e(f'{d["tagline"]} · {d["name"]} · '.upper())
    return (f'<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="50" fill="{bg}"/><path id="{uid}" d="M50 50m-37.5 0a37.5 37.5 0 1 1 75 0a37.5 37.5 0 1 1-75 0" fill="none"/>'
            f'<text fill="{fg}" style="font:700 9px var(--sans);letter-spacing:.14em"><textPath href="#{uid}" textLength="231">{ring}</textPath></text>'
            f'<g transform="translate(31 31) scale(.38)">{mark(d)}</g></svg>')


def contrast(a, b):
    """WCAG contrast ratio of two #rrggbb colours."""
    lum = lambda h: sum(w * (c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4) for w, c in zip((.2126, .7152, .0722), (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))))
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + .05) / (lo + .05)


def num(d, i):
    """A headline number, shrunk when it runs long so it never breaks its tile."""
    s = d["stats"][i]["num"]
    return f'<span style="font-size:{min(1, 6.5 / max(len(s), 1)):.2f}em">{e(s)}</span>'


def plate(d, extra=""):
    return f'<div class="plate"><b>{e(d["name"])}</b><span class="buls">{"".join(lines(d))}</span>{extra}</div>'


def qr(url):
    try:
        import qrcode
    except ImportError:  # no QR library: leave a labelled slot rather than a fake code
        return '<span class="cap" style="display:grid;place-items:center;height:100%;color:#141414">QR</span>'
    code = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
    code.add_data(url)
    code.make()
    m = code.get_matrix()
    cells = "".join(f'<rect x="{x}" y="{y}" width="1.03" height="1.03"/>' for y, row in enumerate(m) for x, on in enumerate(row) if on)
    return f'<svg viewBox="0 0 {len(m)} {len(m)}" role="img" aria-label="QR code" fill="#141414" shape-rendering="crispEdges">{cells}</svg>'


def sc(p):
    """A palette on the phone's --sc-* properties. The yellow line gives exactly screens.THEMES["signal"]; every line puts its
    loud colour where yellow is and its second line colour where Express Blue is."""
    return {**screens.THEMES["signal"], "--sc-accent": p["pri"], "--sc-on-accent": p["on"], "--sc-num": p["pri"], "--sc-alt": p["lines"][1]}


def dress(d):
    """The brand for pages drawn outside this kit (deck.py, proto.py): the phone's --sc-* in this palette, the faces, the app icon and the
    sprite it needs (none: the icon is drawn whole)."""
    return dict(vars={**sc(d["pal"]), "--pri": d["pal"]["pri"], "--on-pri": d["pal"]["on"], "--sans": screens.THEMES["signal"]["--sc-text"]},  # the letter mark is set in var(--sans)
                fonts=FONTS, symbol=mark(d, INK, "var(--pri)"), defs="")


def phone(d):
    """The product's screen (screens.py) in the run's palette, with the app icon in its header. Its holder sets --sc-fs."""
    look = ";".join(f"{k}:{v}" for k, v in sc(d["pal"]).items())
    return f'<div style="{e(look)}">{screens.phone(d, mark(d, INK, "var(--pri)"))}</div>'


def poster(d):
    size = fit(d["hero"], [(22, 9.6), (30, 8.6), (42, 7.2), (60, 6.1)])
    return f'''<div class="art poster"><div class="in">
      <div class="bar"><span class="buls">{"".join(lines(d))}</span><span class="cap">{e(d["campus"])} · Platform 1</span></div>
      <h2 style="--fs:{size}em;top:{4.2 / size + .22:.2f}em">{e(d["hero"])}</h2>
      <div class="disc">{arrow(90)}</div>
      <p class="sub">{e(d["sub"])}</p>
      <div class="ft">{lock(d)}<div class="scan"><span class="cap">Scan to board</span><span class="chev">&gt;&gt;&gt;&gt;&gt;&gt;&gt;&gt;</span></div><div class="qr">{qr(d["url"])}</div></div>
    </div></div>'''


def ig(d):
    letters = len(d["name"].replace(" ", ""))
    return f'''<div class="art ig"><div class="in">
      <div class="plate"><span class="cap">Now boarding · {e(d["campus"])}</span><b style="--fs:{fit(d["hero"], [(24, 4.6), (34, 4), (48, 3.3), (70, 2.7)])}em">{e(d["hero"])}</b></div>
      <div class="spell" style="--bs:{min(3.3, 18.6 / max(letters, 1)):.2f}em">{spell(d)}</div>
      <div class="ft">{lock(d)}<span class="go">{arrow()}</span></div>
    </div></div>'''


def story(d):
    return f'''<div class="art story"><div class="in">
      <span class="cap">Now boarding · {e(d["campus"])}</span>
      <div class="disc">{arrow()}</div>
      <h2 style="font-size:{fit(d["tagline"], [(22, 3.4), (32, 2.9), (48, 2.4)])}em">{e(d["tagline"])}</h2>
      <div class="sign">{lock(d)}<span class="chev">&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt; LINK IN BIO</span></div>
    </div></div>'''


def wa(d):
    return f'''<div class="art wa"><div class="in">
      <div class="hd"><span class="buls">{bul("H", d["pal"]["lines"][1])}</span><div><b>Hostel group</b><small>142 members</small></div></div>
      <div class="msgs">
        <div class="m"><b>Classmate</b>{e(d["problem"])}<time>1:04 PM</time></div>
        <div class="m me"><div class="link"><div class="img">{lock(d)}<span class="go">{arrow()}</span></div>
          <div class="tx"><b>{e(d["name"])}: {e(d["tagline"])}</b><span>{e(d["host"])}</span></div></div>{e(d["whatsapp"])}<time>1:07 PM ✓✓</time></div>
      </div>
    </div></div>'''


def stickers(d):
    # a die-cut sticker: its corner is its content's corner plus the white border, unless it is a circle or a pill
    die = lambda box, inner, look="": f'<div class="s" style="{box}"><div class="die" style="{look}">{inner}</div></div>'
    cta = (f'<span class="sign" style="display:flex;gap:.6em;align-items:center;font-weight:800;font-size:1.3em;letter-spacing:-.03em;white-space:nowrap">'
           f'{e(d["cta"])}<span class="go" style="font-size:.7em;background:var(--pri);color:var(--on-pri)">{arrow()}</span></span>')
    stop = f'<div class="plate" style="box-shadow:inset 0 0 0 1.5px var(--ink)"><b>{e(d["features"][0]["title"])}</b><span class="buls">{lines(d)[0]}</span></div>'
    name = f'<span style="display:block;font-size:{min(1.55, 9.6 / max(len(d["name"]), 1)):.2f}em">{spell(d, INK)}</span>'
    fare = (f'<div class="tkt pro" style="--cut:66%;height:10.6em"><span class="cap">Pro pass</span><div class="amt">{e(d["price"])}</div>'
            f'<span class="perf"></span><div class="stub"><span class="cap">{e(d["price_period"])}</span>{lines(d)[1]}</div></div>')
    return f'''<div class="art stk"><div class="in">
      {die("left:1.5em;top:4.4em;width:12.4em;--r:-8deg", mark(d), "--rad:50%")}
      {die("right:1.2em;top:3.4em;--r:5deg", cta)}
      {die("right:1.6em;top:10.6em;width:15.6em;--r:-4deg", stop)}
      {die("left:1.5em;top:18.6em;--r:5deg", name, "--rad:999px;padding:.5em .6em")}
      {die("left:2.2em;top:26.2em;width:13.4em;--r:-6deg", seal(d, uid="ring"), "--rad:50%")}
      {die("right:1.63em;top:28.4em;width:16.7em;font-size:.86em;--r:7deg", fare)}
    </div></div>'''


def passcard(d):
    c = d["pal"]["lines"]
    bend = lambda y, r, col: f'<path d="M0 {y}H{300 - r}a{r} {r} 0 0 1 {r} {r}V252" fill="none" stroke="{col}" stroke-width="24"/>'
    return f'''<div class="art pass"><div class="in"><svg viewBox="0 0 400 252" preserveAspectRatio="none" aria-hidden="true">{bend(98, 92, c[1])}{bend(122, 68, c[0])}{bend(146, 44, INK)}</svg>
      <div class="nm">{e(d["name"])}Pass</div><span class="kind pill">Pro</span>
      <div class="foot"><span class="chev">&lt;&lt;&lt;&lt; TAP TO BOARD</span><span>{e(d["price"])} {e(d["price_period"])}</span></div>
    </div></div>'''


def ticket(d, pro):
    if pro:
        return f'''<div class="tkt pro"><div class="top">{lines(d)[0]}{lines(d)[1]}{lines(d)[2]}<span class="cap" style="margin-left:auto">Pro pass</span></div>
          <div class="amt">{e(d["price"])} <small>{e(d["price_period"])}</small></div><p>{e(d["paid_includes"])}</p><span class="perf"></span>
          <div class="stub"><span class="chev">&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;</span><span class="cap">All lines</span></div></div>'''
    return f'''<div class="tkt"><div class="top">{lines(d)[0]}<span class="cap" style="margin-left:auto">Single ride</span></div>
      <div class="amt">₹0</div><p>{e(d["free_tier"])}</p><span class="perf"></span>
      <div class="stub"><span class="chev">&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;</span><span class="cap">Free</span></div></div>'''


def pitch(d):
    judges = "".join(f'<div class="judge">{bul(j["verdict"], "var(--in)" if j["verdict"] == "IN" else "var(--out)", "#fff")}<span>{e(j["line"])}</span></div>' for j in d["judges"][:3])
    feats = "".join(f'<div class="ln">{b}<span>{e(f["title"])}</span><small>{e(f["line"])}</small></div>' for b, f in zip(lines(d), d["features"]))
    return f'''<div class="art pitch"><div class="in">
      <div class="hd">{lock(d)}<span class="cap">Pitch · one page · {e(d["campus"])}</span></div>
      <div class="cols">
        <div class="col"><span class="cap">The problem</span><div class="num">{num(d, 0)}</div><p>{e(d["stats"][0]["label"])}</p><div class="big">{e(d["problem"])}</div></div>
        <div class="col"><span class="cap">Three lines</span><div class="big">{e(d["tagline"])}</div>{feats}</div>
        <div class="col"><span class="cap">Fares</span><div class="num">{e(d["price"])}</div><p>{e(d["price_period"])}: {e(d["paid_includes"])}</p><p><b>Free:</b> {e(d["free_tier"])}</p></div>
        <div class="col"><span class="cap">The Shark's verdict</span>{judges}<div class="fix"><span class="cap">One fix, applied</span><br><s>{e(d["fix"]["before"])}</s><br><b>{e(d["fix"]["after"])}</b></div></div>
      </div>
      <div class="ft"><span class="chev">&gt;&gt;&gt;&gt;&gt;&gt;&gt;&gt; NEXT STOP: LAUNCH</span><span class="cap">{e(d["host"])}</span></div>
    </div></div>'''


def receipt(d):
    r = d["receipt"]
    rows = [("Time", r["time"]), ("Agents", r["agents"]), ("Human calls", r["calls"]), ("Tokens", r["tokens"])]
    return f'''<div class="art rcpt"><div class="in">
      {lock(d, INK, "#fff")}<span>RUN RECEIPT · {e(d["campus"]).upper()}</span><hr>
      <dl>{"".join(f"<dt>{k}</dt><dd>{e(str(v))}</dd>" for k, v in rows)}</dl><hr>
      <div class="tot"><span>COST (EST.)</span><b>{e(r["cost"])}</b></div><hr>
      <div class="log">{"".join(f"<span>{e(x)}</span>" for x in r["log"][:7])}</div>
      <div class="code"></div><span>THANK YOU FOR RIDING</span>
    </div></div>'''


def route_map(d):
    c, pri = d["pal"]["lines"], d["pal"]["pri"]
    stop = lambda x, y: f'<circle cx="{x}" cy="{y}" r="9" fill="#141414" stroke="#fff" stroke-width="5"/>'
    return f'''<div class="art map"><svg viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice" fill="none" stroke-width="16" stroke-linecap="round">
      <path d="M-20 70H150a40 40 0 0 1 40 40v70a40 40 0 0 0 40 40H420" stroke="{pri}"/>
      <path d="M90-20V120a40 40 0 0 0 40 40H260a40 40 0 0 1 40 40V320" stroke="{c[0]}"/>
      <path d="M-20 250H110a40 40 0 0 0 28-12L290 86a40 40 0 0 1 28-12H420" stroke="{c[1]}"/>
      <path d="M340-20V320" stroke="{c[2]}"/>
      {stop(90, 70)}{stop(190, 160)}{stop(214, 162)}{stop(300, 220)}{stop(340, 74)}{stop(340, 220)}{stop(60, 250)}
    </svg></div>'''


def tile(cls, w, h, tag, body, tone=""):
    return f'<section class="t t-{cls} {tone}" style="--w:{w};--h:{h}"><span class="tag cap">{tag}</span>{body}</section>'


def board(d):
    pal = d["pal"]
    swatches = "".join(f'<div class="sw" style="--c:{c};--k:{"#141414" if light(c) else "#fff"}"><b>{n}</b><span>{c.upper()}</span></div>' for n, c in pal["names"])
    feats = "".join(f'<div class="ln">{b}<span>{e(f["title"])}</span><small>{e(f["line"])}</small></div>' for b, f in zip(lines(d), d["features"]))
    tiles = [
        tile("logo", 7, 3, "Logo", f'<div class="mid">{lock(d)}</div>', "k"),
        tile("icon", 2, 3, "App icon", f'<div class="mid">{mark(d, INK, "var(--pri)")}</div>', "p"),
        tile("meta", 3, 3, "Brand identity", f'<h1>{e(d["idea"])}</h1><dl><dt>Direction</dt><dd>Signal</dd><dt>Palette</dt><dd>{pal["label"]}</dd><dt>Symbol</dt><dd>{d["mark"].title()}</dd></dl>'),
        tile("plate", 5, 4, "Station plate", f'{plate(d)}<div class="stops">{feats}</div><div class="dir"><span class="go">{arrow()}</span>{e(d["tagline"])}</div>', "w"),
        tile("pal", 4, 4, "Colour", swatches),
        tile("type", 3, 4, "Type", f'<div class="aa">Aa</div><div class="fam"><b>Inter Tight</b><span class="abc">ABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789 ₹</span><span class="an">Anton for posters</span></div>', "k"),
        tile("phone", 3, 6, "Product", f'<div class="mid">{phone(d)}</div>', "p"),
        tile("poster", 3, 6, "Notice-board poster", f'<div class="mid">{poster(d)}</div>', "none"),
        tile("pass", 6, 3, "Pass", f'{passcard(d)}<div class="tx"><b>{e(d["price"])} {e(d["price_period"])}</b><p>{e(d["paid_includes"])}</p></div>', "w"),
        tile("tkt", 3, 3, "Ticket, free", ticket(d, False), "none"),
        tile("tkt", 3, 3, "Ticket, pro", ticket(d, True), "none"),
        *([tile("ig", 4, 4, "", ig(d), "k"), tile("story", 2, 4, "", story(d), "p"), tile("wa", 3, 4, "", wa(d))] if d.get("whatsapp") else []),
        tile("stk", 3, 4, "Stickers", stickers(d), "none"),
        tile("voice", 6, 3, "Voice", f'<h2>{e(d["tagline"])}</h2><div class="words">{"".join(f"<span class=pill>{e(w)}</span>" for w in d["voice"][:3])}</div>', "p"),
        tile("stat", 3, 3, "The number", f'<div><div class="n was">{num(d, 0)}</div><div class="to cap">{bul("↓", INK)}the goal</div><div class="n">{num(d, 1)}</div></div><p>{e(d["stats"][1]["label"])}</p>'),
        tile("map", 3, 3, "Pattern", route_map(d), "k"),
        *([tile("pitch", 9, 6, "Pitch one-pager", f'<div class="mid">{pitch(d)}</div>', "none")] if d.get("judges") else []),
        *([tile("rcpt", 3, 6, "Run receipt", f'<div class="mid">{receipt(d)}</div>', "none")] if d.get("receipt") else []),
    ]
    run = d.get("receipt") or {"time": "", "cost": ""}
    return page(d, f'{d["name"]} · brand board', "board", f'''<div class="wrap">
      <div class="top">{lock(d, INK, "var(--pri)")}<span class="cap"><span>Brand identity</span><span>Signal · {pal["label"]}</span><span>{e(d["campus"])}</span></span></div>
      <div class="grid">{"".join(tiles)}</div>
      <div class="foot cap"><span>Built live by ten AI agents and one human</span><span>{e(run["time"])} {e(run["cost"])}</span></div>
    </div>''')


preview = board  # as a brand option: the top of the board is the logo, the idea, the colours and the type


def posts(d):
    """The three launch posts side by side, for the canvas."""
    return page(d, f'{d["name"]} · launch posts', "board", f'<div class="row3">{ig(d)}{story(d)}{wa(d)}</div>')


def hero(d, layout):
    """The top of the landing page. In every layout the type is the stage and one object lies across it: the startup's own photo in a,
    the brand's round sign in b, its ticket in c."""
    name = "".join(d["name"].split())
    cta = f'<a class="btn" href="#exit">{e(d["cta"])}<span class="go">{arrow()}</span></a>'
    now = f'<span class="pill">{bul("1", d["pal"]["lines"][0])}Now boarding · {e(d["campus"])}</span>'
    line = f'<h1>{e(d["hero"])}</h1><p class="sub">{e(d["sub"])}</p>{cta}'
    if layout == "b":  # the headline is the type: stacked lines, the round sign in front of the first and behind the second
        rows, narrow = stack(d["hero"])
        top = (rows[0][1] - min(120, rows[0][1] * .38)) * narrow  # the sign covers about the bottom third of line one
        on_light = d["pal"]["on"] != "#ffffff"
        body = "".join(f'<span class="row rise{" front" if i == 1 else ""}" style="--d:{i * 120}">{svg}</span>' for i, (svg, _) in enumerate(rows))
        return f'''<section class="hero b"><div class="wrap">{now}
          <div class="stage" style="--y:{top / 10:.1f};--fit:{narrow:.3f}"><h1><span class="vh">{e(d["hero"])}</span>{body}</h1>
            <div class="obj">{seal(d, "#ffffff" if on_light else INK, INK if on_light else "#ffffff")}</div></div>
          <div class="quiet"><p class="sub">{e(d["sub"])}</p>{cta}</div></div></section>'''
    if layout == "c":  # the name on split flaps; on a phone a long name takes two rows
        cells = "".join(f'<i style="--k:{k}"><b>{e(ch)}</b></i>' for k, ch in enumerate(name))
        return f'''<section class="hero c"><div class="wrap"><div class="stage" style="--n:{len(name)};--m:{len(name) if len(name) < 6 else -(-len(name) // 2)};--rows:{1 if len(name) < 6 else 2}">{now}
          <div class="flaps" aria-hidden="true">{cells}</div>
          <div class="obj" aria-hidden="true">{ticket(d, False)}</div>
          <div class="quiet">{line}</div></div></div></section>'''
    word, tall = big(name)
    foot = 1000 / span(name, "sans") * (FACE["sans"]["cap"] * .75 + .02) / 10  # in cqw from the top: the photo covers the lower quarter of the letters
    photo = objects.img(d["object"], f'cut {objects.OBJECTS.get(d["object"], {}).get("pose")}')
    again = e(f"{name} " * (3 + 24 // len(name)))  # on a phone: three rows of the name running off both edges
    return f'''<section class="hero a"><div class="wrap"><div class="stage" style="--h:{tall / 10:.1f};--y:{foot:.1f}">
      <div class="word rise" aria-hidden="true">{word}</div>
      <div class="rows" aria-hidden="true"><span>{again}</span><span>{again}</span><span>{again}</span></div>
      {f'<div class="obj" aria-hidden="true">{photo}</div>' if photo else ""}
      <div class="quiet">{now}{line}</div></div></div></section>'''


def site(d, layout="a"):
    layout = layout if layout in LAYOUTS else "a"
    three = list(enumerate(zip(lines(d), d["features"], d["pal"]["lines"]), 1))
    go = f'<a class="btn" href="#exit">{e(d["cta"])}<span class="go">{arrow()}</span></a>'
    flaps = "".join(f'<i style="--k:{k}">{ch}</i>' for k, ch in enumerate("BOARDING"))
    departures = "".join(f'''<a class="r" href="#line-{i}" data-r style="--k:{i};--row:{i}">{b}<b>{e(f["title"])}</b><span class="lead"></span>
        <em class="flap"><span class="vh">Boarding</span><span aria-hidden="true">{flaps}</span></em><span class="go">{arrow(90)}</span></a>''' for i, (b, f, c) in three)
    after = [f'Next stop · {e(f["title"])}' for i, (b, f, c) in three[1:]] + ["Last stop · change here for fares"]
    stops = "".join(f'''<article class="stop" id="line-{i}" style="--c:{c}"><div class="no">{b}</div>
        <div><span class="cap">Line {i} of {len(three)}</span><h3>{e(f["title"])}</h3><p>{e(f["line"])}</p></div>
        <div class="way"><i></i><span class="cap">{after[i - 1]}</span></div></article>''' for i, (b, f, c) in three)
    credit = objects.credit(d["object"]) if layout == "a" else ""  # only layout a shows the photo
    pager = "".join(f'<a href="#line-{i}" aria-label="Line {i}: {e(f["title"])}">{b}</a>' for i, (b, f, c) in three)
    notes = "".join(f'<figure data-r="t" style="--k:{k}"><blockquote>“{e(q["quote"])}”</blockquote><figcaption><span>{e(q["who"])}</span><span class="pill">Simulated</span></figcaption></figure>'
                    for k, q in enumerate(d["quotes"][:3]))
    faq = "".join(f'<details{" open" if k == 0 else ""}><summary>{e(x["q"])}<span class="go">{arrow()}</span></summary><p>{e(x["a"])}</p></details>' for k, x in enumerate(d["faq"][:3]))
    stat = lambda k, cls, label, r: f'<div class="{cls}" data-r="{r}"><span class="cap">{label}</span><div class="n">{num(d, k)}</div><p>{e(d["stats"][k]["label"])}</p></div>'
    return page(d, f'{d["name"]} · {d["tagline"]}', f"site lay-{layout}", f'''<a class="skip" href="#main">Skip to the page</a>
      <header class="bar"><div class="nav wrap"><a class="lock" href="#">{mark(d, INK, "var(--pri)") if layout == "b" else mark(d)}<span>{e(d["name"])}</span></a>
        <nav aria-label="Sections"><a href="#lines">Lines</a><a href="#why">Why</a><a href="#fares">Fares</a><a href="#info">Info</a></nav>{go}</div></header>
      <main id="main">{hero(d, layout)}
        <section class="dep" aria-label="Departures"><div class="wrap">
          <div class="r hdr"><span>Line</span><span>Service</span><span></span><span>Status</span><span></span></div>{departures}</div></section>
        <section class="lines" id="lines"><div class="pin">
          <div class="hd wrap"><div><span class="pill">Lines</span><h2>Three lines.<br>One stop.</h2></div>
            <div class="side"><p>{e(d["idea"])}</p><nav class="pager" aria-label="Jump to a line">{pager}</nav></div></div>
          <div class="rail" tabindex="0" role="group" aria-label="The three lines. Scroll sideways, or use the left and right arrow keys."><div class="track">{stops}</div></div>
          <div class="wrap"><div class="prog" aria-hidden="true"><i></i></div></div></div></section>
        <section class="why" id="why"><div class="wrap"><span class="pill">Why this stop · heard on campus</span>
          <h2 class="say" data-r style="--fs:{fit(d["problem"], [(30, 1), (56, .8), (96, .62), (150, .48), (0, .38)])}">“{e(d["problem"])}”</h2>
          <div class="nums">{stat(0, "was", "Today", "l")}<span class="go" data-r>{arrow(45)}</span>{stat(1, "goal", "The goal", "r")}</div>
          <div class="notes">{notes}</div></div></section>
        <section class="sec wrap" id="fares"><div class="hd"><div><span class="pill">Fares</span><h2>Ride free.<br>Or ride more.</h2></div><p>{e(d["price_note"])}</p></div>
          <div class="fares"><div data-r="l">{ticket(d, False)}</div><div data-r style="--k:1">{ticket(d, True)}</div><div class="hold" data-r="r" style="--k:2">{passcard(d)}</div></div></section>
        <section class="sec wrap" id="info" style="padding-top:0"><div class="faq"><div><span class="pill">Passenger info</span><h2 style="margin-top:14px">Before you board.</h2></div><div>{faq}</div></div></section>
        <section class="exit" id="exit"><div class="sign" data-r="t"><span>Exit this way</span><span class="chev">&gt;&gt;&gt;&gt;&gt;&gt;</span></div>
          <div class="wrap"><h2>{e(d["cta"])}</h2><div><form onsubmit="return false"><input type="email" placeholder="you@college.edu" aria-label="Email address"><button class="btn">{e(d["cta"])}<span class="go">{arrow()}</span></button></form>
          <p class="fine">Built live on stage by ten AI agents and one human. This form is a demo and collects nothing.</p></div></div></section>
      </main>
      <footer><div class="wrap">{lock(d)}<span class="buls">{"".join(lines(d))}</span><span>{e(d["campus"])} · {e(d["host"])}</span>{f"<small>{e(credit)}</small>" if credit else ""}</div></footer>''', moves=True)


def page(d, title, kind, body, moves=False):
    """One self-contained file. `moves` adds the landing page's scripts; without them the page is still complete."""
    p = d["pal"]
    lit = p["pri"] if contrast(p["pri"], FLAP) >= 4.5 else "#ffffff"  # small text that glows on black: the loud colour if it reads, else white
    tokens = f'--pri:{p["pri"]};--on-pri:{p["on"]};--lit:{lit};--l1:{p["lines"][0]};--l2:{p["lines"][1]};--l3:{p["lines"][2]}'
    return f'''<!doctype html>
<html lang="en" style="{tokens}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{HEAD if moves else ""}
<style>{CSS}{screens.CSS if 'class="sc ' in body else ""}</style></head>
<body class="{kind}">{body}
<!-- Fonts load last so slow wifi can't hold the page blank. -->
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{FONTS}&display=swap">
{f"<script>{JS}</script><script>{INERTIA}</script>" if moves else ""}
</body></html>'''


def prepare(d):
    """Fill in what the pieces need but the agents don't write: palette, defaults, the made-up web address."""
    d = dict(d)
    d["pal"] = PALETTES.get(d.get("palette"), PALETTES["yellow"])
    d.setdefault("mark", "bullet")
    d["object"] = objects.choose(d)
    d.setdefault("campus", os.environ.get("CREW_CAMPUS", "Galgotias University"))
    d.setdefault("url", os.environ.get("CREW_QR_URL", "https://example.com/waitlist"))
    d["host"] = "".join(ch for ch in d["name"].lower() if ch.isalnum()) + ".page"
    return d


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sample = json.loads((HERE / "sample_kit.json").read_text(encoding="utf-8"))
    out = HERE / "out" / "signal-preview"
    out.mkdir(parents=True, exist_ok=True)
    for pal in PALETTES:
        d = prepare({**sample, "palette": pal, "mark": {"yellow": "bullet", "orange": "arrow", "red": "queue"}[pal]})
        (out / f"board-{pal}.html").write_text(board(d), encoding="utf-8")
        for layout in "abc":
            (out / f"site-{pal}-{layout}.html").write_text(site(d, layout), encoding="utf-8")
    links = "".join(f'<h2>{PALETTES[p]["label"]}</h2><p><a href="board-{p}.html">Brand board</a>' + "".join(f' · <a href="site-{p}-{x}.html">Site, hero {x.upper()}</a>' for x in "abc") + "</p>" for p in PALETTES)
    (out / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><title>Signal preview</title><body style="font:18px/1.6 system-ui;max-width:640px;margin:48px auto;padding:0 20px"><h1>Signal: brand kit preview</h1>{links}', encoding="utf-8")
    # Stress content (DESIGN.md): the longest name, headline, sub-line and feature lines the agents may write, then the shortest.
    long_one = {**sample, "name": "Queuelessly", "hero": "Find your quiet study spot before the rush", "tagline": "Every seat on campus, live, before you walk",
                "sub": "See which rooms are free right now, hold a seat for ten minutes, and get a ping when your usual spot opens.",
                "problem": "The library is always full before exams and nobody knows which rooms are free until they have walked all the way there",
                "features": [{"title": f["title"], "line": f["line"] + " for every single hostel block"} for f in sample["features"]]}
    short_one = {**sample, "name": "Ola", "hero": "Skip lines.", "tagline": "Eat now.", "sub": "No queue.", "problem": "long queues", "cta": "Join"}
    for tag, data in (("long", long_one), ("short", short_one)):
        for layout in LAYOUTS:
            (out / f"site-stress-{tag}-{layout}.html").write_text(site(prepare({**data, "palette": "red"}), layout), encoding="utf-8")
    hostile = prepare({**sample, "name": "<b>x", "hero": '<script>alert(1)</script>'})
    assert "<script>alert" not in board(hostile) + "".join(site(hostile, x) for x in LAYOUTS), "audience text must be escaped"
    # Contrast, computed (WCAG): text needs 4.5:1, giant type and symbols 3:1.
    for a, b, need, what in [("#696863", "#f1f0ec", 4.5, "muted text on paper"), ("#4b4a45", "#f1f0ec", 4.5, "body text on paper"), ("#b9b8b2", INK, 4.5, "muted text on black"),
                             ("#8f8e88", INK, 4.5, "labels on black"), ("#77766f", INK, 3, "the struck number on black")]:
        assert contrast(a, b) >= need, f"{what}: {contrast(a, b):.2f}"
    for key, p in PALETTES.items():
        assert contrast(p["on"], p["pri"]) >= 4.5, f"{key}: text on the loud colour is {contrast(p['on'], p['pri']):.2f}"
        assert contrast(p["pri"], FLAP) >= 3, f"{key}: the loud colour on a flap is {contrast(p['pri'], FLAP):.2f}"
    # The photo (DESIGN.md, rule 1): every layout draws with a tall, a wide, a round and an upright one, layout a shows it, and its credit is printed.
    for oid in ("bottle", "usb", "thali", "auto", "notebooks", "phone"):
        d = prepare({**sample, "object": oid})
        pages = {x: site(d, x) for x in LAYOUTS}
        assert objects.img(oid, f'cut {objects.OBJECTS[oid]["pose"]}') in pages["a"], oid
        assert (e(objects.credit(oid)) in pages["a"]) if objects.credit(oid) else "Photo:" not in pages["a"], oid
    # The phone (screens.py): the yellow line is screens.THEMES["signal"], every kind draws in every palette, and its text pairs pass.
    from kit_base import over, ratio
    assert sc(PALETTES["yellow"]) == screens.THEMES["signal"]
    for key, p in PALETTES.items():
        t = sc(p)
        for a, b, need in [("--sc-on-accent", "--sc-accent", 4.5), ("--sc-num", "--sc-hero", 3)]:
            assert ratio(t[a], t[b]) >= need, (key, a, b)
        assert all(ratio(t["--sc-ink"], over(t[k], .22, t["--sc-card"])) >= 4.5 for k in ("--sc-alt", "--sc-accent")), key  # ink on a tinted tile
        for kind in screens.KINDS:
            assert f'class="sc sc-{kind}"' in board(prepare({**sample, "palette": key, "screen": {**sample["screen"], "kind": kind}})), (key, kind)
    # Corners (DESIGN.md, rule 4): every radius is a token, a calc from tokens, 0, 50% or 999px.
    import re
    odd = [v for v in re.findall(r"border-radius:\s*([^;}]+)", CSS) if not re.fullmatch(r"(var|calc|max)\(.*\)|0|50%|999px", v.strip())]
    assert not odd, f"radius set by hand: {odd}"
    # The giant type really is sized to its box: a 3-letter and a 10-letter name both set 1000 units wide.
    for word in ("Ola", "Queuelessy"):
        size = float(re.search(r"font:800 (\d+)px", big(word)[0]).group(1))
        assert abs(size * span(word, "sans") - 1000) < 12, word
    print("wrote", len(list(out.glob("*.html"))), "files to", out)
