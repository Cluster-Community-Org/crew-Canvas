"""The pitch deck: nine 16:9 slides the crew writes for the startup, drawn in the brand Kurian picked, as one self-contained page.

    page(d, kit)    the whole deck as one HTML page. d is kit.prepare(page); kit.dress(d) gives the brand's --sc-* colours, faces and app icon.

One deck design, dressed only by the kit's --sc-* properties on <html> (the ones screens.css reads), so it wears Signal, Tapri, Glass,
Minimal or Toon. The slides stack down one page and print one to a sheet. No script: the canvas shows the page in a sandboxed iframe
1280 wide and scaled down, so slide 1 is the thumbnail. Every value comes from an agent or the audience, so every value is escaped,
and anything a run left out falls back to what else it wrote; a slide with nothing to say is left out.

    python deck.py    draws every kit (two palettes; full, longest, half-finished and nearly empty content; a canned run each, through
                      crew.run) into out/deck-preview/, and runs the checks
"""
import html
import re
import sys
from pathlib import Path

import objects
import screens

HERE = Path(__file__).parent
TIME = re.compile(r"^(\d{1,2}[:.]\d{2}\s*(?:[ap]\.?m\.?)?|\d{1,2}\s*[ap]\.?m\.?)\s+(.+)$", re.I)  # "8:10 waits for an auto" -> 8:10 | waits for an auto

CSS = """
@page { size: 1280px 720px; margin: 0 }
/* One rem is an 80th of the slide's width (16px at 1280), so the deck scales to any screen and prints at 1280 by 720. */
html { font-size: calc(100vw / 80); scrollbar-width: none; background: var(--sc-ink, #18181b); -webkit-print-color-adjust: exact; print-color-adjust: exact;
  --dk-text: var(--sc-text, system-ui, "Segoe UI", sans-serif); --dk-disp: var(--sc-display, var(--dk-text)); --dk-label: var(--sc-label, var(--dk-text));
  --dk-dw: var(--sc-display-weight, 700); --dk-wide: var(--sc-display-width, 1); --dk-track: var(--sc-track, -.03em); --dk-case: var(--sc-case, none);
  --sans: var(--dk-text);  /* Signal's letter mark sets its glyph in var(--sans) */
  /* corners (DESIGN.md, rule 4): a card takes the phone's card radius, as screens.css works it out; what sits in a card is that minus the padding */
  --dk-r: var(--sc-card-r, max(0px, calc(var(--sc-r, 2.75em) - 1.25em))); --dk-pill: var(--sc-pill, 999px) }
body { margin: 0; display: grid; justify-content: center; gap: 1.25rem }
*, *::before, *::after { box-sizing: border-box }
h1, h2, h3, p, ol, ul, li, figure, blockquote { margin: 0; padding: 0; list-style: none }
img, svg { display: block }

.dk-s { position: relative; width: 80rem; height: 45rem; overflow: hidden; padding: 2.75rem 3.5rem 4.75rem; font: 400 1.25rem/1.45 var(--dk-text); -webkit-font-smoothing: antialiased }
/* three grounds: the page, the brand's loud panel (the phone's hero), and the one strong colour */
.dk-p { background: var(--sc-bg, #f4f3ef); color: var(--sc-ink, #18181b); --dk-quiet: var(--sc-dim, currentColor); --dk-big: var(--sc-ink, currentColor); --dk-mark: var(--sc-alt, var(--sc-accent)) }
.dk-h { background: var(--sc-hero, var(--sc-ink)); color: var(--sc-on-hero, var(--sc-bg)); --dk-quiet: currentColor; --dk-big: var(--sc-num, currentColor); --dk-shadow: var(--sc-num-shadow, none); --dk-mark: var(--sc-num, currentColor) }
.dk-a { background: var(--sc-accent, #2d5bff); color: var(--sc-on-accent, #fff); --dk-quiet: currentColor; --dk-big: currentColor; --dk-mark: currentColor }
.dk-card { font-size: 1.25rem; padding: 1.1em 1.25em; border: var(--sc-bw, 0px) solid var(--sc-line, transparent); border-radius: var(--dk-r);
  background: var(--sc-card, #fff); color: var(--sc-ink, #18181b); box-shadow: var(--sc-pop, none); --dk-quiet: var(--sc-dim, currentColor) }

/* type */
.dk-k { display: block; font: 600 calc(.85rem * var(--sc-label-scale, 1))/1.2 var(--dk-label); letter-spacing: var(--sc-label-track, .08em); text-transform: var(--sc-label-case, uppercase) }
.dk-t { font: var(--dk-dw) calc(var(--sz, 3.6rem) / var(--dk-wide))/1.04 var(--dk-disp); letter-spacing: var(--dk-track); text-transform: var(--dk-case); text-wrap: balance; overflow-wrap: break-word }
.dk-l { font: 400 1.35rem/1.45 var(--dk-text); text-wrap: pretty; overflow-wrap: break-word }
.dk-quiet { color: var(--dk-quiet) }
.dk-head { display: grid; gap: 1.1rem; align-content: start }

/* the logo and the page number on every slide but the cover */
.dk-mark { flex: none; width: 2.1rem; height: 2.1rem; color: var(--sc-accent) }
.dk-mark > svg { width: 100%; height: 100%; overflow: visible }
.dk-mark > svg, .sc-sym > svg { fill: currentColor }  /* Glass's glyphs are white for its own icon tile, and leave their fill to the page */
symbol[stroke="#fff"], symbol [stroke="#fff"] { stroke: currentColor }  /* ...and two of them draw in white strokes */
.dk-a .dk-mark > svg { color: var(--sc-on-accent) !important }  /* Glass's and Minimal's marks come in the accent, inline */
.dk-lock { display: inline-flex; align-items: center; gap: .6rem; min-width: 0; font: var(--dk-dw) calc(1.3rem / var(--dk-wide))/1.1 var(--dk-disp); letter-spacing: var(--dk-track); text-transform: var(--dk-case); white-space: nowrap }
.dk-foot { position: absolute; left: 3.5rem; right: 3.5rem; bottom: 1.6rem; display: flex; align-items: center; justify-content: space-between; gap: 2rem }
.dk-foot .dk-k { font-variant-numeric: tabular-nums }

/* 1. cover: the name huge, the startup's photo lying over the end of it (DESIGN.md, rule 1) */
.dk-cover { display: grid; grid-template-rows: auto 1fr auto; padding-bottom: 2.75rem }
.dk-top { display: flex; align-items: center; justify-content: space-between; gap: 2rem }
.dk-top .dk-k { display: flex; gap: 1.2rem; align-items: baseline }
.dk-hi { font: 600 1.25rem/1 "Nirmala UI", "Noto Sans Devanagari", "Kohinoor Devanagari", var(--dk-text); letter-spacing: 0; text-transform: none }
.dk-stage { position: relative; align-self: start; margin-top: 1.25rem }
.dk-name { display: block; width: max-content; font: var(--dk-dw) var(--fs)/.8 var(--dk-disp); letter-spacing: var(--dk-track); text-transform: var(--dk-case); color: var(--dk-big); text-shadow: var(--dk-shadow); white-space: nowrap; margin-left: -.03em }
.dk-photo { position: absolute; left: var(--x); top: var(--y); width: var(--pw); height: auto; transform: translateX(-50%) rotate(var(--tilt, 0deg)); filter: drop-shadow(0 1.2rem 1.3rem rgb(0 0 0 / .34)) }
.dk-tag { display: grid; gap: .9rem; max-width: 31rem }
.dk-credit { position: absolute; right: 3.5rem; bottom: 1.1rem; font-size: .7rem }

/* 2. problem: the number today, huge */
.dk-problem { display: grid; grid-template-columns: 1.3fr 1fr; grid-template-rows: auto 1fr; column-gap: 4rem; align-items: center }
.dk-problem > .dk-k { grid-column: 1 / -1 }
.dk-now { display: grid; gap: 1.1rem }
.dk-num { display: block; font: var(--dk-dw) var(--fs)/.86 var(--dk-disp); letter-spacing: var(--dk-track); text-transform: var(--dk-case); color: var(--dk-big); text-shadow: var(--dk-shadow); white-space: nowrap; margin-left: -.04em }
.dk-now .dk-l { font-size: 1.6rem; max-width: 18em }
.dk-quote { margin-top: .6rem; padding-top: 1.2rem; border-top: .14rem solid currentColor; display: grid; gap: .5rem }
.dk-quote p { font: 500 1.2rem/1.4 var(--dk-text) }

/* 3. who it's for: three students, each day as a timeline */
.dk-people { display: grid; grid-template-rows: auto 1fr; gap: 1.8rem }
.dk-cols { font-size: calc(var(--ps, 1) * 1rem); display: grid; grid-template-columns: repeat(var(--n, 3), minmax(0, 1fr)) }
.dk-per { display: grid; grid-template-rows: auto 1fr auto; gap: 1.6em; padding: 0 2.2rem; border-left: .07rem solid var(--sc-line, currentColor) }
.dk-per:first-child { padding-left: 0; border-left: 0 }
.dk-per:last-child { padding-right: 0 }
.dk-per header { display: grid; gap: .55rem }
.dk-per h3 { font: var(--dk-dw) calc(3em / var(--dk-wide))/1 var(--dk-disp); letter-spacing: var(--dk-track); text-transform: var(--dk-case); overflow-wrap: break-word }
.dk-day { display: grid; gap: 1.5em; align-content: start }
.dk-day li { position: relative; display: grid; gap: .2rem; padding-left: 1.75em; font-size: 1.2em; line-height: 1.3 }
.dk-day li::before { content: ""; position: absolute; left: 0; top: .25em; width: .83em; height: .83em; border-radius: 50%; background: var(--dk-mark) }
.dk-day li:not(:last-child)::after { content: ""; position: absolute; left: .36em; top: 1.08em; bottom: -1.5em; width: .12em; background: var(--dk-mark); opacity: .4 }
.dk-day b { font: var(--dk-dw) calc(1.17em / var(--dk-wide))/1.15 var(--dk-disp); letter-spacing: var(--dk-track); text-transform: var(--dk-case); font-variant-numeric: tabular-nums }
.dk-wh { display: grid; gap: .7rem; padding-top: 1.1em; border-top: .07rem solid var(--sc-line, currentColor); font-size: 1.1em; line-height: 1.35 }
.dk-wh .dk-k { font-size: calc(.72rem * var(--sc-label-scale, 1)); margin-bottom: .15rem }
.dk-voice { grid-template-rows: none; align-content: center; gap: 1.4rem }
.dk-said { font: var(--dk-dw) calc(var(--sz) / var(--dk-wide))/1.18 var(--dk-disp); letter-spacing: var(--dk-track); text-wrap: pretty }

/* 4. solution: the idea, and the three features as cards */
.dk-solution { display: grid; grid-template-columns: 1fr 1.05fr; column-gap: 4rem; align-items: center }
.dk-feats { display: grid; gap: 1.2rem }
.dk-feats .dk-card { font-size: 1.4rem }
.dk-feat { display: grid; grid-template-columns: auto 1fr; column-gap: 1em; align-items: start }
.dk-feat i { grid-row: span 2; display: grid; place-items: center; width: 2.2em; height: 2.2em; border-radius: var(--dk-pill); background: var(--sc-accent); color: var(--sc-on-accent);
  font: var(--dk-dw) calc(1.05em / var(--dk-wide))/1 var(--dk-disp); font-style: normal }
.dk-feat b { font: var(--dk-dw) calc(1.15em / var(--dk-wide))/1.15 var(--dk-disp); letter-spacing: var(--dk-track); text-transform: var(--dk-case) }
.dk-feat span { font-size: .85em; line-height: 1.35; color: var(--dk-quiet) }

/* 5. product: the three screens, in the brand */
.dk-product { display: grid; grid-template-rows: auto 1fr; gap: 1.2rem }
.dk-phones { --sc-fs: .78rem; display: flex; justify-content: center; align-items: start; gap: 4.5rem }
.dk-phones figure { display: grid; justify-items: center; gap: 1rem }
.dk-phones figcaption { display: grid; justify-items: center; gap: .15rem; text-align: center; max-width: 16rem }
.dk-phones figcaption b { font: var(--dk-dw) calc(1.45rem / var(--dk-wide))/1.1 var(--dk-disp); letter-spacing: var(--dk-track); text-transform: var(--dk-case) }
.dk-phones figcaption span { font-size: 1rem; line-height: 1.3 }

/* 6. why now: the gap, and what students use today next to us */
.dk-why { display: grid; grid-template-columns: 1fr 1.35fr; column-gap: 3.5rem; align-items: center }
.dk-table { padding: 0; overflow: hidden }
.dk-row { display: grid; grid-template-columns: 1fr 1.25fr 1.25fr; gap: 1.2rem; padding: .85rem 1.25rem; font-size: 1rem; line-height: 1.3; align-items: center }
.dk-row + .dk-row { border-top: .07rem solid var(--sc-line, currentColor) }
.dk-row b { font-weight: 700 }
.dk-row.dk-th { padding-block: .9rem .6rem; color: var(--dk-quiet) }
.dk-row.dk-th .dk-k { font-size: calc(.7rem * var(--sc-label-scale, 1)) }
.dk-row.dk-us { background: var(--sc-accent); color: var(--sc-on-accent); border-top-color: transparent }
.dk-row.dk-us b { font: var(--dk-dw) calc(1.25rem / var(--dk-wide))/1.1 var(--dk-disp); letter-spacing: var(--dk-track); text-transform: var(--dk-case) }
.dk-x { color: var(--dk-quiet) }

/* 7. business model: free next to paid, the price huge */
.dk-model { display: grid; grid-template-rows: auto 1fr; gap: 2rem }
.dk-tiers { display: grid; grid-template-rows: 1fr auto; gap: 1rem }
.dk-plans { display: grid; grid-template-columns: 1fr 1.35fr; gap: 1.6rem; align-items: stretch }
.dk-tier { display: grid; align-content: space-between; gap: 1rem; padding: 1.4em 1.5em }
.dk-tier.dk-h { border: var(--sc-bw, 0px) solid var(--sc-line, transparent); border-radius: var(--dk-r); box-shadow: var(--sc-pop, none); font-size: 1.25rem }
.dk-price { display: flex; align-items: baseline; flex-wrap: wrap; gap: .2em .5em }
.dk-price b { font: var(--dk-dw) var(--fs, 6rem)/.9 var(--dk-disp); letter-spacing: var(--dk-track); color: var(--dk-big); text-shadow: var(--dk-shadow); white-space: nowrap }
.dk-price span { font-size: 1rem }
.dk-tier p { font-size: 1.3rem; line-height: 1.4; max-width: 22em }
.dk-note { font-size: 1.05rem; font-style: italic }

/* 8. plan: three launch moves on a line, ending at the goal */
.dk-plan { display: grid; grid-template-rows: auto 1fr; gap: 1rem }
.dk-route { position: relative; display: grid; grid-template-columns: repeat(var(--n), minmax(0, 1fr)) minmax(17rem, 1.2fr); align-items: start; align-self: center }
.dk-route::before { content: ""; position: absolute; left: 1.6rem; right: 10%; top: 1.45rem; height: .3rem; border-radius: 999px; background: var(--dk-mark) }
.dk-stop { position: relative; display: grid; gap: 1.1rem; padding-right: 2.4rem; font-size: 1.4rem; line-height: 1.3 }
.dk-stop i { display: grid; place-items: center; width: 3.2rem; height: 3.2rem; border: var(--sc-bw, 0px) solid var(--sc-line, transparent); border-radius: 50%;
  background: var(--sc-card, #fff); color: var(--sc-ink, #18181b); box-shadow: 0 0 0 .35rem var(--sc-bg, #fff); font: var(--dk-dw) calc(1.35rem / var(--dk-wide))/1 var(--dk-disp); font-style: normal }
.dk-goal { position: relative; display: grid; gap: .4rem; margin-top: -2.4rem; padding: 1.1em 1.3em 1.2em; font-size: 1.25rem; border-radius: var(--dk-r);
  border: var(--sc-bw, 0px) solid var(--sc-line, transparent); box-shadow: var(--sc-pop, none) }
.dk-goal b { font: var(--dk-dw) var(--fs, 4rem)/.95 var(--dk-disp); letter-spacing: var(--dk-track); text-transform: var(--dk-case); color: var(--dk-big); text-shadow: var(--dk-shadow); white-space: nowrap }
.dk-goal span { font-size: .9rem; line-height: 1.3 }

/* 9. the ask */
.dk-ask { display: grid; grid-template-rows: auto 1fr auto; gap: 1.5rem }
.dk-ask .dk-head { position: relative; align-self: center }
.dk-ask .dk-photo { position: absolute; right: 3rem; top: 50%; max-height: 36rem; width: auto; max-width: var(--pw); transform: translateY(-50%) rotate(calc(var(--tilt) * -1)); filter: drop-shadow(0 1.2rem 1.3rem rgb(0 0 0 / .34)) }
.dk-end { position: relative; display: flex; align-items: center; gap: 2.5rem }
.dk-ask .dk-head .dk-l { font-size: 1.6rem; max-width: 30em }
.dk-end .dk-lock { font-size: calc(1.8rem / var(--dk-wide)) }
.dk-end .dk-lock .dk-l { font-size: 1.2rem; font-weight: 400; letter-spacing: 0; text-transform: none }
.dk-end .dk-mark { width: 3rem; height: 3rem }
.dk-cta { padding: .7em 1.3em; border-radius: var(--dk-pill); background: var(--sc-btn, var(--sc-accent)); color: var(--sc-on-btn, var(--sc-on-accent)); border: var(--sc-bw, 0px) solid var(--sc-line, transparent);
  box-shadow: var(--sc-pop, none); font: var(--dk-dw) calc(1.2rem / var(--dk-wide))/1 var(--dk-disp); letter-spacing: var(--dk-track); text-transform: var(--dk-case); white-space: nowrap }

@media print { html { background: none } body { gap: 0 } .dk-s { break-after: page } }
"""


def t(v, limit=160):
    """Any value as one line of escaped text, cut at a word near `limit` with an ellipsis. Only text and numbers count."""
    if not isinstance(v, (str, int, float)) or isinstance(v, bool):
        return ""
    s = " ".join(str(v).split())
    if len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0].rstrip(",;:-–") + "…"
    return html.escape(s)


def dicts(v, n):
    return [x for x in v if isinstance(x, dict)][:n] if isinstance(v, list) else []


def texts(v, n, limit):
    return [s for s in (t(x, limit) for x in v) if s][:n] if isinstance(v, list) else []


def fit(text, sizes):
    """A size for the text's length: sizes is [(max_chars, size), ...] and the last size is the floor."""
    return next((s for n, s in sizes if len(text) <= n), sizes[-1][1])


def number(v, default):
    m = re.match(r"\s*(-?\d*\.?\d+)", str(v or ""))
    return float(m[1]) if m else default


def ems(text, look):
    """Roughly how wide text sets in the brand's display face, in ems: a plain bold face's letter widths, times how much wider this face
    runs, plus its tracking. Within about a tenth; giant type aims a little short of the edge, so a miss only touches it."""
    w = sum(.28 if c in "iljI.,:;!|'’" else .34 if c == " " else .4 if c in "frt" else .92 if c in "mwMW" else .72 if c.isupper() else .58 for c in text)
    return max(w * look["wide"] + look["track"] * len(text), .6)


def slide(d, key):
    """The deck agent's title and line for one slide, escaped; "" for whatever it didn't write."""
    s = d.get("deck") if isinstance(d.get("deck"), dict) else {}
    s = s.get(key) if isinstance(s.get(key), dict) else {}
    return t(s.get("title"), 70), t(s.get("line"), 170)


def head(kicker, title, line, sz):
    """A slide's kicker, title and line, with the title sized by its length from `sz`."""
    raw = html.unescape(title)
    return (f'<div class="dk-head"><span class="dk-k dk-quiet">{kicker}</span>'
            + (f'<h2 class="dk-t" style="--sz:{fit(raw, sz)}rem">{title}</h2>' if title else "") + (f'<p class="dk-l">{line}</p>' if line else "") + "</div>")


def photo(d, area, tall=31, style=""):
    """The startup's photo cut-out and its width in rem. Every photo gets the same area, a tall bottle and a long pen drive alike, but none
    is taller than `tall` rem, so none runs off the slide; a photo lying down or seen from above is laid a little askew. "" and 0 for no photo."""
    o = objects.OBJECTS.get(d.get("object")) if isinstance(d.get("object"), str) else None
    if not o:
        return "", 0
    ar = o["w"] / o["h"]
    pw = min((area * ar) ** .5, tall * ar, 31)
    tilt = {"lies": -7, "top": -5}.get(o["pose"], 0)
    return objects.img(d["object"], "dk-photo").replace("<img ", f'<img style="--pw:{pw:.1f}rem;--tilt:{tilt}deg;{style}" ', 1), pw


# ---- the slides: each returns (ground, label, inner html), or None when the run gave it nothing to say ----
def cover(d, b):
    name = t(d.get("name"), 14) or "Untitled"
    raw = html.unescape(name)
    fs = min(70 / ems(raw, b["look"]), 26.5)  # rem: a little short of the slide's width (a wide face can run a tenth over), no taller than it has room for
    stage = f'<h1 class="dk-name" style="--fs:{fs:.2f}rem">{name}</h1>'
    tall = 37 - fs * .6  # the photo's top sits low on the letters (a lowercase name is mostly x-height), and its foot stays on the slide
    _, pw = photo(d, 480, tall)
    if pw:  # over the name's last letters, clear of the tagline under it, at most a little off the edge
        x = min(max(.68 * min(72, ems(raw, b["look"]) * fs), 36 + pw / 2), 76 - pw / 2)
        stage += photo(d, 480, tall, f"--x:{x:.1f}rem;--y:{fs * .6:.1f}rem")[0]
    tag, idea = t(d.get("tagline"), 60), t(d.get("idea"), 130)
    hi = t(d.get("name_hi"), 20)
    credit = t(objects.credit(d["object"]), 120) if pw else ""
    return "dk-h", "Cover", (
        f'<div class="dk-top"><span class="dk-lock">{b["mark"]}<span>{name}</span></span>'
        f'<span class="dk-k">{f"""<span class="dk-hi" lang="hi">{hi}</span>""" if hi else ""}<span>Pitch deck</span></span></div>'
        f'<div class="dk-stage">{stage}</div>'
        f'<div class="dk-tag">{f"""<p class="dk-t" style="--sz:{fit(html.unescape(tag), [(18, 3), (30, 2.5), (99, 2.1)])}rem">{tag}</p>""" if tag else ""}'
        f'{f"""<p class="dk-l">{idea}</p>""" if idea else ""}</div>{f"""<small class="dk-credit">{credit}</small>""" if credit else ""}')


def problem(d, b):
    title, line = slide(d, "problem")
    title, line = title or t(d.get("problem"), 120), line or t(d.get("pain"), 170)
    now = (dicts(d.get("stats"), 2) or [{}])[0]
    num, label = t(now.get("num"), 12), t(now.get("label"), 70)
    quote = (dicts(d.get("quotes"), 1) or [{}])[0]
    said, who = t(quote.get("quote"), 140), t(quote.get("who"), 40)
    if not (title or num):
        return None
    big = (f'<div class="dk-now"><b class="dk-num" style="--fs:{min(17, 44 / ems(html.unescape(num), b["look"])):.2f}rem">{num}</b>'
           f'{f"""<p class="dk-l">{label}</p>""" if label else ""}</div>') if num else "<div></div>"
    said = f'<blockquote class="dk-quote"><p>“{said}”</p><span class="dk-k">{who + " · " if who else ""}simulated interview</span></blockquote>' if said else ""
    return "dk-a", "The problem", (f'<span class="dk-k">The problem</span>{big}'
                                   f'<div class="dk-head"><h2 class="dk-t" style="--sz:{fit(html.unescape(title), [(30, 3), (60, 2.4), (99, 2)])}rem">{title}</h2>'
                                   f'{f"""<p class="dk-l">{line}</p>""" if line else ""}{said}</div>')


def people(d, b):
    cols = []
    for p in dicts(d.get("personas"), 3):
        day = []
        for moment in texts(p.get("day"), 3, 70):
            m = TIME.match(html.unescape(moment))
            day.append(f"<li><b>{html.escape(m[1])}</b><span>{html.escape(m[2])}</span></li>" if m else f"<li><span>{moment}</span></li>")
        wants, hates = t(p.get("wants"), 70), t(p.get("hates"), 70)
        wh = "".join(f'<p><span class="dk-k dk-quiet">{k}</span>{v}</p>' for k, v in (("Wants", wants), ("Can't stand", hates)) if v)
        name = t(p.get("name"), 16)
        if name or day:
            cols.append(f'<div class="dk-per"><header><h3>{name}</h3><span class="dk-k dk-quiet">{t(p.get("who"), 60)}</span></header>'
                        f'<ol class="dk-day">{"".join(day)}</ol>{f"""<div class="dk-wh">{wh}</div>""" if wh else ""}</div>')
    if not cols:  # no personas: the interviews they would have come from
        said = [(t(q.get("quote"), 140), t(q.get("who"), 40)) for q in dicts(d.get("quotes"), 3) if t(q.get("quote"))]
        sz = fit("x" * max((len(html.unescape(q)) for q, _ in said), default=0), [(70, 2.6), (110, 2.2), (999, 1.9)])
        cols = [f'<div class="dk-per dk-voice"><p class="dk-said" style="--sz:{sz}rem">“{q}”</p><span class="dk-k dk-quiet">{w + " · " if w else ""}simulated interview</span></div>'
                for q, w in said]
    if not cols:
        return None
    most = max(len(re.sub(r"<[^>]+>", "", c)) for c in cols)  # the wordiest column sets the size for all three
    return "dk-p", "Who it's for", f'<span class="dk-k dk-quiet">Who it’s for</span><div class="dk-cols" style="--n:{len(cols)};--ps:{fit("x" * most, [(190, 1.15), (230, 1.02), (270, .92), (320, .84), (999, .78)])}">{"".join(cols)}</div>'


def solution(d, b):
    title, line = slide(d, "solution")
    title, line = title or t(d.get("tagline"), 70), line or t(d.get("idea"), 170)
    feats = [(t(f.get("title"), 40), t(f.get("line"), 90)) for f in dicts(d.get("features"), 3)]
    feats = [f for f in feats if f[0] or f[1]]
    if not (title or line or feats):
        return None
    cards = "".join(f'<li class="dk-card dk-feat"><i>{n}</i><b>{a}</b><span>{z}</span></li>' for n, (a, z) in enumerate(feats, 1))
    return "dk-h", "The solution", head("The solution", title, line, [(24, 4), (40, 3.3), (99, 2.6)]) + (f'<ol class="dk-feats">{cards}</ol>' if cards else "")


def product(d, b):
    shots = [s for s in dicts(d.get("screens"), 3) or dicts([d.get("screen")], 1) if s]
    if not (shots or d.get("features") or d.get("stats")):
        return None
    figs = []
    for n, s in enumerate(shots or [{}]):
        tabs = texts(s.get("tabs"), 3, 14)
        cap = (f'<b>{tabs[n]}</b>' if n < len(tabs) else "") + (f'<span class="dk-quiet">{t(s.get("title"), 40)}</span>' if t(s.get("title")) else "")
        figs.append(f'<figure>{screens.phone({**d, "screen": s}, b["symbol"])}{f"<figcaption>{cap}</figcaption>" if cap else ""}</figure>')
    return "dk-a", "The product", f'<span class="dk-k">The product</span><div class="dk-phones">{"".join(figs)}</div>'


def why(d, b):
    title, line = slide(d, "why_now")
    gap = t(d.get("gap"), 140)
    title, line = title or ("Why now" if gap else ""), line or gap
    rivals = [(t(r.get("name"), 32), t(r.get("does"), 60), t(r.get("gap"), 60)) for r in dicts(d.get("rivals"), 4)]
    rivals = [r for r in rivals if r[0]]
    if not (title or rivals):
        return None
    name = t(d.get("name"), 14)
    rows = "".join(f'<div class="dk-row"><b>{a}</b><span>{z}</span><span class="dk-x">{g}</span></div>' for a, z, g in rivals)
    table = (f'<div class="dk-card dk-table"><div class="dk-row dk-th"><span class="dk-k">What students use</span><span class="dk-k">What it does</span><span class="dk-k">Where it falls short</span></div>'
             f'{rows}<div class="dk-row dk-us"><b>{name}</b><span>{t(d.get("idea"), 90) or t(d.get("tagline"), 60)}</span><span>{gap}</span></div></div>') if rivals else ""
    return "dk-p", "Why now", head("Why now", title, line if rivals else "", [(24, 3.6), (40, 3), (99, 2.4)]) + (table or (f'<p class="dk-t" style="--sz:2.6rem">{line}</p>' if line else ""))


def model(d, b):
    title, line = slide(d, "model")
    price, period, paid, free = t(d.get("price"), 12), t(d.get("price_period"), 24), t(d.get("paid_includes"), 110), t(d.get("free_tier"), 110)
    if not (title or price or free):
        return None
    big = lambda v, most: f'<b style="--fs:{min(most, 22 / ems(html.unescape(v), b["look"])):.2f}rem">{v}</b>'
    plans = (f'<div class="dk-card dk-tier"><span class="dk-k dk-quiet">Free</span><div class="dk-price">{big("₹0", 5)}</div>'
             f'<p>{free or "Free to start."}</p></div>' if free or price else "")
    plans += (f'<div class="dk-tier dk-h"><span class="dk-k">Paid</span><div class="dk-price">{big(price, 8)}<span>{period}</span></div>'
              f'{f"<p>{paid}</p>" if paid else ""}</div>' if price else "")
    note = t(d.get("price_note"), 110)
    return "dk-p", "Business model", (head("Business model", title, line, [(24, 3.2), (40, 2.7), (99, 2.3)])
                                      + (f'<div class="dk-tiers"><div class="dk-plans">{plans}</div>{f"""<p class="dk-note dk-quiet">{note}</p>""" if note else ""}</div>' if plans else ""))


def plan(d, b):
    s = d.get("deck") if isinstance(d.get("deck"), dict) else {}
    steps = texts((s.get("plan") if isinstance(s.get("plan"), dict) else {}).get("steps"), 3, 70)
    title, line = slide(d, "plan")
    goal = (dicts(d.get("stats"), 2) + [{}, {}])[1]
    num, label = t(goal.get("num"), 12), t(goal.get("label"), 70)
    if not (title or steps or num):
        return None
    stops = "".join(f'<li class="dk-stop"><i>{n}</i><span>{v}</span></li>' for n, v in enumerate(steps, 1))
    end = (f'<li class="dk-goal dk-h"><span class="dk-k">Goal</span><b style="--fs:{min(6.5, 15 / ems(html.unescape(num), b["look"])):.2f}rem">{num}</b>'
           f'{f"<span>{label}</span>" if label else ""}</li>') if num else ""
    route = f'<ol class="dk-route" style="--n:{len(steps)}">{stops}{end}</ol>' if stops or end else ""
    return "dk-p", "The plan", head("The plan", title or "The plan", line, [(24, 3.6), (40, 3), (99, 2.4)]) + route


def ask(d, b):
    title, line = slide(d, "ask")
    cta = t(d.get("cta"), 30)
    title = title or cta or "Join the waitlist"
    name, tag = t(d.get("name"), 14) or "Untitled", t(d.get("tagline"), 60)
    pic, pw = photo(d, 400, 34)
    return "dk-h", "The ask", (f'<span class="dk-k">The ask</span>{pic}'
                               f'<div class="dk-head" style="max-width:{min(60, 70 - pw):.0f}rem"><h2 class="dk-t" style="--sz:{fit(html.unescape(title), [(20, 6), (34, 4.8), (50, 4), (99, 3.2)])}rem">{title}</h2>'
                               f'{f"""<p class="dk-l">{line}</p>""" if line else ""}</div>'
                               f'<div class="dk-end"><span class="dk-lock">{b["mark"]}<span>{name}</span>{f"""<span class="dk-l">{tag}</span>""" if tag else ""}</span>'
                               f'{f"""<span class="dk-cta">{cta}</span>""" if cta else ""}</div>')


SLIDES = (cover, problem, people, solution, product, why, model, plan, ask)


def page(d, kit):
    """The whole deck as one self-contained HTML page, in the brand `kit` dresses d in. Never raises: a kit that can't dress the run
    leaves the deck in plain colours, and a slide that has nothing to show is left out."""
    d = d if isinstance(d, dict) else {}
    try:
        b = kit.dress(d)
        b = b if isinstance(b, dict) else {}
    except Exception:  # a stage demo keeps going: a plain deck beats a stopped run
        b = {}
    v = {k: str(x) for k, x in (b.get("vars") if isinstance(b.get("vars"), dict) else {}).items() if isinstance(k, str) and k.startswith("--")}
    symbol = b.get("symbol") if isinstance(b.get("symbol"), str) else ""
    name = t(d.get("name"), 14) or "Untitled"
    ctx = {"symbol": symbol, "mark": f'<span class="dk-mark">{symbol}</span>' if symbol else "",
           "look": {"wide": number(v.get("--sc-display-width"), 1), "track": number(v.get("--sc-track"), -.03)}}
    drawn = []
    for draw in SLIDES:
        try:
            got = draw(d, ctx)
        except Exception:  # one odd value must not cost the whole deck
            got = None
        if got:
            drawn.append((draw.__name__, *got))
    parts = []
    for i, (cls, ground, label, inner) in enumerate(drawn, 1):
        foot = "" if i in (1, len(drawn)) else f'<footer class="dk-foot"><span class="dk-lock">{ctx["mark"]}<span>{name}</span></span><span class="dk-k">{i:02d} / {len(drawn):02d}</span></footer>'
        parts.append(f'<section class="dk-s {ground} dk-{cls}" aria-label="Slide {i}: {label}">{inner}{foot}</section>')
    style = html.escape(";".join(f"{k}:{x}" for k, x in v.items()))
    fonts = b.get("fonts") if isinstance(b.get("fonts"), str) else ""
    return (f'<!doctype html><html lang="en" style="{style}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{name} pitch deck</title><style>{CSS}{screens.CSS}</style></head><body>{b.get("defs") if isinstance(b.get("defs"), str) else ""}{"".join(parts)}'
            + (f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{html.escape(fonts)}&amp;display=swap">' if fonts else "") + "</body></html>")


# ---- the preview and the checks: python deck.py ----
def samples():
    """A believable run (sample_kit.json plus what the persona, screens, research and deck agents add), the longest content the agents
    are allowed to write, a half-finished run, and a nearly empty one."""
    import json
    s = json.loads((HERE / "sample_kit.json").read_text(encoding="utf-8"))
    tabs = s["screen"]["tabs"]
    item = lambda name, meta, value, state="": dict(name=name, meta=meta, value=value, state=state)
    full = {**s, "name_hi": "थाली", "pain": "About 18 minutes in line every day. Plenty of us skip lunch twice a week.",
            "gap": "Nobody shows the live mess crowd with bookable slots, for free.", "object": "thali",
            "personas": [dict(name="Riya", who="2nd yr CSE, hosteller in Block C", day=["12:55 leaves the lab for lunch", "1:05 line reaches the stairs", "1:40 runs late to the 1:45 lab"],
                              wants="Lunch inside her 50-minute break", hates="Guessing when the rush ends"),
                         dict(name="Aman", who="3rd yr ECE, mess committee member", day=["7:30 hears complaints at breakfast", "1:15 counts plates by hand", "9:00 pm food left over again"],
                              wants="Know how many will eat, and when", hates="Throwing away forty plates a night"),
                         dict(name="Sneha", who="1st yr BBA, day scholar from Noida", day=["9:10 reaches campus by the 8:20 bus", "1:30 skips the mess, eats chips", "4:00 hungry through the last class"],
                              wants="A quick, cheap lunch she can plan on", hates="Standing in a line of strangers")],
            "screens": [{**s["screen"], "tabs": tabs},
                        dict(kind="finder", tabs=tabs, place="Hostel mess", title="Crowd right now", stat="38%", stat_label="of seats taken right now", stat_pct="38",
                             chips=["Mess A", "Mess B", "Canteen"], action="Ping me when quiet", ping="Mess B is almost empty.",
                             items=[item("Mess B", "Ground floor, 120 seats", "Quiet", "on"), item("Mess A", "First floor, 200 seats", "Busy"),
                                    item("Night canteen", "Opens at 7 pm", "Closed", "off"), item("Juice corner", "Near Gate 2", "Short")]),
                        dict(kind="tracker", tabs=tabs, place="Room C-214", title="Your 1:20 slot", stat="6 min", stat_label="until your slot opens", stat_pct="70",
                             chips=["Today", "Week", "Saved"], action="Hold my slot", ping="Your plate is being served.",
                             items=[item("Booked", "Lunch, Mess A", "12:41"), item("Reminder sent", "Ten minutes before", "1:10"),
                                    item("Walk in", "Show the QR at the door", "1:20", "on"), item("Eat", "No line, no stairs", "", "off")])],
            "rivals": [dict(name="The mess notice board", does="Prints the week's menu", gap="Says nothing about the crowd"),
                       dict(name="Hostel WhatsApp group", does="Friends ask if it's busy", gap="Answers come too late"),
                       dict(name="Swiggy and Zomato", does="Deliver food from outside", gap="Costly, and not the mess"),
                       dict(name="Just going early", does="Beat the rush at 12:30", gap="Clashes with classes")],
            "deck": dict(problem=dict(title="Lunch breaks die in a line", line="Students lose 18 minutes a day in the mess queue, and many skip lunch twice a week."),
                         solution=dict(title="See the crowd, book a slot", line="A live crowd meter from ID taps, and 10-minute slots the mess staff can see."),
                         why_now=dict(title="Nobody shows the line", line="Notice boards, group chats and delivery apps all miss the one thing students need: when to walk in."),
                         model=dict(title="Free to see, ₹29 to skip", line="The crowd meter stays free. Unlimited slots and pings cost less than two samosas a month."),
                         plan=dict(title="Two messes, then the campus", line="Start where the line is worst, prove the minutes saved, then go hostel by hostel.",
                                   steps=["Pilot in Mess A with 200 hostellers", "Mess staff dashboard live in week two", "Every hostel mess by week four"]),
                         ask=dict(title="A pilot in two messes", line="Give us the ID tap data from Mess A and B for four weeks, and we'll cut the wait to five minutes."))}
    words = lambda n, w: " ".join([w] * n)
    long = {**full, "name": "Queuelessy", "name_hi": "क्यूलेसी", "tagline": "Every seat on campus, live, before you walk", "object": "bottle",
            "idea": "See which rooms are free right now, hold a seat for ten minutes, and get a ping when it opens.",
            "stats": [dict(num="18 mins", label="average wait in the mess line on a weekday"), dict(num="3 in 10", label="students who still wait more than five minutes")],
            "personas": [dict(name="Raghavendra", who="4th yr Mechanical, hosteller, Block C, floor 3", day=["12:55 pm leaves the workshop with greasy hands again"] * 3,
                              wants="Lunch inside the break, without running around", hates="Guessing when the rush will finally be over") for _ in range(3)],
            "rivals": [dict(name="Hostel WhatsApp group chats", does="Friends ask each other if it is busy", gap="Answers arrive after you have already left")] * 4,
            "deck": {k: dict(title="Lunch breaks disappear inside queues everywhere", line=words(18, "students")) for k in ("problem", "solution", "why_now", "model", "ask")}
            | {"plan": dict(title="Two messes first, then everything", line=words(18, "hostel"), steps=["Pilot in Mess A with two hundred hostellers first"] * 3)},
            "price": "₹1,499", "price_period": "per semester", "paid_includes": "Unlimited slots, quiet-time pings and priority at every mess",
            "free_tier": "Live crowd meter, two slots a week, and the menu", "price_note": "Less than what you spend on canteen samosas in one single week"}
    half = {"name": "Tiffin", "tagline": "Order ahead, skip the queue", "problem": "The canteen line eats the whole break.",
            "stats": [{"num": "25 min", "label": "wait at the canteen counter at 1 pm"}], "features": full["features"]}
    return full, long, half, {"name": "Ola"}


if __name__ == "__main__":
    import kit_glass
    import kit_minimal
    import kit_signal
    import kit_tapri
    import kit_toon

    sys.stdout.reconfigure(encoding="utf-8")
    kits = {"signal": (kit_signal, "mark"), "tapri": (kit_tapri, "emblem"), "glass": (kit_glass, "glyph"), "minimal": (kit_minimal, "shape"), "toon": (kit_toon, "mascot")}
    full, long, half, bare = samples()
    out = HERE / "out" / "deck-preview"
    out.mkdir(parents=True, exist_ok=True)
    links = []
    for name, (kit, key) in kits.items():
        pals, syms = list(kit.PALETTES), list(kit.SYMBOLS)
        for n, pal in enumerate((pals[0], pals[-1])):
            for tag, d, slides in (("full", full, 9), ("long", long, 9), ("half", half, 5), ("bare", bare, 2)):
                deck = page(kit.prepare({**d, "palette": pal, key: syms[n]}), kit)
                assert deck.count('class="dk-s ') == slides, (name, pal, tag, deck.count('class="dk-s '))
                (out / f"{name}-{pal}-{tag}.html").write_text(deck, encoding="utf-8")
                links.append(f'<a href="{name}-{pal}-{tag}.html">{name} · {pal} · {tag}</a>')
    print(f"ok  every kit draws: {len(kits)} kits, two palettes each, full, longest, half-finished and nearly empty content")

    hostile = "<script>alert(1)</script>"
    poison = lambda v: {k: poison(x) for k, x in v.items()} if isinstance(v, dict) else [poison(x) for x in v] if isinstance(v, list) else hostile
    for name, (kit, key) in kits.items():
        bad = page(kit.prepare({**poison(full), "palette": next(iter(kit.PALETTES))}), kit)
        assert "<script" not in bad and bad.count("&lt;script&gt;") > 20, name
    print("ok  a <script> in any field comes out escaped")

    junk = [{}, None, [], "x", {"deck": "x", "stats": "x", "personas": [None, 3, {"day": "x"}], "screens": {}, "rivals": [{}], "features": [[]], "object": ["x"]},
            {"name": 7, "deck": {"plan": {"steps": None}, "ask": []}, "stats": [{"num": None}, 5], "price": {}, "quotes": [{"quote": None}]}]
    for d in junk:
        for name, (kit, key) in kits.items():
            assert page(d, kit).startswith("<!doctype html>"), (name, d)
        for draw in SLIDES:  # each slide copes on its own; page()'s try/except is only a net
            draw(d if isinstance(d, dict) else {}, {"symbol": "", "mark": "", "look": {"wide": 1, "track": 0}})
    print(f"ok  empty and mistyped input still draws a deck: {len(junk)} cases in every kit, nothing raised")

    assert objects.credit("auto") and html.escape(objects.credit("auto")) in page(kit_signal.prepare({**full, "object": "auto"}), kit_signal)
    assert "Photo:" not in page(kit_signal.prepare(full), kit_signal)
    print("ok  the photo is credited when its licence asks, and only then")

    import shutil
    import tempfile
    import crew  # a canned run per kit, drawn by the real pipeline: crew.run builds the page and calls page(kit.prepare(page), kit)
    crew.time.sleep = lambda secs: None  # the pauses are for the room, not for a check
    for system, s in zip(crew.KITS, crew.SAMPLES):
        crew.FAKE_KITS, picks = [system], iter([0, 0, 0, 0])  # name, brand (the system named comes first), layout, launch
        with tempfile.TemporaryDirectory() as tmp:
            crew.run(s["_problem"], lambda event: None, lambda options: next(picks), Path(tmp) / "run", crew.fake_turn, beat=0)
            shutil.copy(Path(tmp) / "run" / "deck.html", out / f"run-{system}.html")
        links.append(f'<a href="run-{system}.html">{system} · a canned run: {html.escape(s["_problem"][:60])}</a>')
    print(f"ok  {len(crew.KITS)} canned runs drawn through crew.run, one per kit")

    (out / "index.html").write_text('<!doctype html><meta charset="utf-8"><title>Deck preview</title><body style="font:18px/1.8 system-ui;max-width:640px;margin:48px auto">'
                                    "<h1>Pitch deck preview</h1>" + "<br>".join(links), encoding="utf-8")
    print(f"wrote {len(links)} decks: {out / 'index.html'}")
