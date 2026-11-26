"""Toon: the cartoon-mascot brand direction.

A rubber-hose mascot on cream and pastel, with thick outlines, stickers and chunky type whose colours are stacked under it.
Turns one run's data into a brand board and a landing page (three hero layouts). Same interface as the other kits:
prepare(d), then board(d), site(d, layout), preview(d), posts(d). Every value comes from an agent or the audience, so every value is escaped.

    python kit_toon.py        render the sample startup into out/toon-preview/
"""
import re
import sys
from itertools import combinations

import kit_base as base
import objects
import screens
from kit_base import INERTIA, e, fit

CSS, MASCOTS, SITE, KIT, LAUNCH = base.read("toon", "brand.css", "mascots.svg", "site.html", "kit.html", "launch.html")
FONTS = "family=Titan+One&family=Rubik:wght@400..700"
TRACK = .03  # the giant type's letter-spacing, in ems; brand.css sets the same number
# How wide each Titan One letter is, in thousandths of an em, measured once in Chrome. With these the hero sizes its type to fill the width without a script.
WIDE = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 ", (int(n) / 1000 for n in (
    "738,705,656,731,610,586,674,727,359,410,709,544,880,734,756,707,746,716,654,651,726,727,1016,721,698,627,"
    "664,668,550,664,640,559,659,665,350,400,636,340,981,673,685,663,663,586,611,482,678,679,983,679,661,576,"
    "726,453,614,609,618,611,662,539,659,662,225").split(","))))
WIDE.update(zip(".,!?'-:;&", (.293, .293, .332, .599, .261, .553, .293, .293, .776)))  # the punctuation a headline ends on, measured the same way
STOPS = ".,!?'-:;"
INK = "#17141a"  # text, and the outline round everything

# Each palette: the cream page, the pastel ground, the mascot's colour, and the two colours stacked under the type. Ink is the same in all four.
# Every colour is light enough for ink to read on it, so there is one rule for text. The six names are for the board's swatches.
# They come from Kurian's references in startup-demo/styles/cartoon-character/: the butter-yellow type specimen with a coral pill and a green burst,
# the periwinkle one with orange, red and teal stacked under cream letters, the pink comic panel, and the sage green poster with a pink headline.
PALETTES = {
    "butter": dict(label="Butter", paper="#fff6dc", field="#ece58c", c=("#ffc914", "#f4625f", "#3cc47c"), names=("Butter", "Yolk", "Coral", "Clover", "Cream", "Ink")),
    "grape": dict(label="Grape", paper="#fff3dd", field="#9289f3", c=("#ffb321", "#ff7043", "#3ccfc4"), names=("Grape soda", "Mango", "Tomato", "Lagoon", "Cream", "Ink")),
    "gum": dict(label="Bubblegum", paper="#fff4e6", field="#ffa9d0", c=("#ffd23f", "#5cc8ff", "#62d9a5"), names=("Bubblegum", "Banana", "Sky", "Mint", "Cream", "Ink")),
    "mint": dict(label="Mint", paper="#fbf6df", field="#a9dcb4", c=("#ffcf33", "#ff6aa9", "#9a88ff"), names=("Mint", "Banana", "Flamingo", "Iris", "Cream", "Ink")),
}
# The symbols are the mascots: one body each, on a shared rig. The note tells the Designer agent when each one fits.
SYMBOLS = {
    "sunny": "a sun: mornings, energy, good news",
    "daisy": "a flower: calm, health, growing, a fresh start",
    "cuppa": "a takeaway cup: food and drink, the mess or canteen, a break",
    "globo": "a globe: getting around, travel, bringing people together",
    "bulby": "a light bulb: study, ideas, a clever shortcut",
    "twinkle": "a star: fun, events, rewards, or anything that fits nothing else",
}
LAYOUTS = {"stroll": "The stroll", "comic": "The comic", "stickers": "The sticker wall"}
# What each layout is, for the Developer agent and as the subtitle under its preview.
LAYOUT_NOTES = {"stroll": "the name as wide as the page on pastel, with the mascot walking across its letters on a checkerboard floor",
                "comic": "a comic page of black-ruled panels: the name in the top one, the mascot climbing out of the panel below it",
                "stickers": "a black wall with the headline set huge in cream, the startup's own photo slapped over the end of its widest line "
                            "as a die-cut sticker, and the mascot stuck on its corner"}
POSES = {"wave": "", "walk": "", "thumb": "tn-thumb-front"}  # each pose, and the hand it has in front of the body, if any
TILT = {"stands": -4, "lies": -10, "top": -8}  # how far a photo sticker is slapped askew: an upright thing barely, one seen from above more
# The phone's text pairs (screens.py's --sc-* names), checked on every palette.
SCREEN_PAIRS = [("--sc-ink", "--sc-bg"), ("--sc-ink", "--sc-card"), ("--sc-dim", "--sc-bg"), ("--sc-dim", "--sc-card"),
                ("--sc-on-accent", "--sc-accent"), ("--sc-on-hero", "--sc-hero"), ("--sc-ink", "--sc-tab")]


def em(text):
    return sum(WIDE.get(ch, .66) for ch in text) + TRACK * max(len(text) - 1, 0)


def measure(name):
    """The name's width in ems as the hero sets it, and where the mascot stands on it: the gap between two letters nearest two thirds of the way
    along, so it hides a slice of each neighbour and never a whole letter. The spot is an offset in ems plus a count of letter gaps
    (a short name's gaps are stretched, so the two are kept apart)."""
    w = [WIDE.get(ch, .66) for ch in name] or [.66]
    total = em(name) or .66
    gaps = [sum(w[:i]) + TRACK * (i - .5) for i in range(1, len(w))]
    k = min(range(len(gaps)), key=lambda i: abs(gaps[i] / total - .68)) if gaps else 0
    return total + .1, (gaps[k] if gaps else total / 2) + .05, k + .5 if gaps else 0


def lines(text):
    """Break a headline into the one, two or three lines that set it largest, for the sticker wall. Returns the lines, the widest line's
    width in ems, and which line that is. The size is worked out for a 1280 by 800 screen: as wide as the widest line allows, but no
    taller than the screen has room for. Fewer lines win unless more are clearly bigger."""
    words = text.split() or ["·"]
    best = None
    for n in range(1, min(3, len(words)) + 1):
        for cuts in combinations(range(1, len(words)), n - 1):
            rows = [" ".join(words[a:b]) for a, b in zip((0, *cuts), (*cuts, len(words)))]
            wide = max(em(row) for row in rows)
            size = min(1060 / wide, 368 / n)
            if best is None or size > best[0] * 1.05:
                best = (size, rows, wide)
    _, rows, wide = best
    return rows, wide, max(range(len(rows)), key=lambda i: em(rows[i]))


def prepare(d):
    return base.prepare(d, PALETTES, SYMBOLS, "mascot")


def look(p):
    """A palette on screens.py's --sc-* properties: Toon's theme there, with this palette's paper, its three colours and its quiet ink."""
    return {**screens.THEMES["toon"], "--sc-bg": p["paper"], "--sc-tab": p["paper"], "--sc-dim": base.over(INK, .72, p["paper"]),
            "--sc-hero": p["c"][0], "--sc-accent": p["c"][1], "--sc-alt": p["c"][2]}


def tokens(d):
    """The palette as custom properties for <html>: brand.css reads the short names, the phone (screens.css) the --sc-* ones."""
    p = PALETTES[d["palette"]]
    t = {"paper": p["paper"], "field": p["field"], "c1": p["c"][0], "c2": p["c"][1], "c3": p["c"][2], "ink": INK, "mute": base.over(INK, .72, p["paper"])}
    return ";".join(f"--{k}:{v}" for k, v in t.items()) + ";" + e(";".join(f"{k}:{v}" for k, v in look(p).items()))


def use(part):
    return f'<use href="#{part}" x="-24" y="-8" width="288" height="288"/>'  # every part is drawn on the same sheet, so it is placed 1:1


def mascot(d, pose="wave", cls="", who=None):
    """The mascot, whole: the pose's limbs, then the body, then the face, then any hand that goes in front."""
    return (f'<svg class="toon{cls}" viewBox="-24 -8 288 288" aria-hidden="true">{use(f"tn-{pose}-back")}{use("tn-" + (who or d["mascot"]))}'
            f'{use("tn-face")}{use(POSES[pose]) if POSES[pose] else ""}</svg>')


def dress(d):
    """The brand for pages drawn outside this kit (deck.py, proto.py): the phone's --sc-* in this palette, the faces, the mascot's head and its sprite."""
    p = PALETTES[d["palette"]]  # the head's outlines and fills are brand.css's .m-* rules reading --line and the palette: both go along, scoped to the head
    style = f".hd{{--line:{INK};--c1:{p['c'][0]};--c2:{p['c'][1]};--c3:{p['c'][2]}}}" + "".join(re.findall(r"\.m-[\w-]+ \{[^}]*\}", CSS))
    return dict(vars=look(p), fonts=FONTS, symbol=head(d), defs=f"{MASCOTS}<style>{style}</style>")


def head(d, who=None):
    """The mascot's head alone: the logo's symbol and the app icon."""
    return f'<svg class="hd" viewBox="38 26 164 164" aria-hidden="true">{use("tn-" + (who or d["mascot"]))}{use("tn-face")}</svg>'


def part(kind, cls="", style=""):
    return f'<svg class="{kind}{cls}" style="{style}" aria-hidden="true"><use href="#tn-{kind}"/></svg>'


def burst(text, style=""):
    return f'<span class="stk burst" style="{style}"><svg aria-hidden="true"><use href="#tn-burst"/></svg><b>{e(text)}</b></span>'


def phone(d):
    """The product's phone (screens.py), with the mascot's head in its header. tokens() dresses it in the run's palette."""
    return screens.phone(d, head(d))


def stage(d, layout):
    """The hero's stage (DESIGN.md, rule 1): the type set huge, and the mascot over it; on the sticker wall, the startup's photo."""
    name = e(d["name"])
    rows = f'<div class="rows">{f"""<span class="nm">{name}</span>""" * 3}</div>'  # phones show three rows, wide screens one
    titles = [e(f["title"]) for f in d["features"]] + ["", "", ""]
    if layout == "stickers":  # the headline is the type, so here it is the real h1; the pins round it are two of the features
        # the photo follows the first line, so on a phone it lies across the middle of the rows; wide screens lift it out to the widest line's end
        die = f'<span class="die" aria-hidden="true">{objects.img(d["object"])}</span>'
        body = "".join(f'<span class="ln">{e(row)}</span> ' + die * (i == 0) for i, row in enumerate(lines(d["hero"])[0]))
        pins = "".join(f'<span class="stk pin p{i}">{t}</span>' for i, t in enumerate(titles[:2], 1))
        return (f'<div class="st"><h1 class="lines">{body}</h1><div class="pins" aria-hidden="true">{pins}{part("spark", " k1")}{part("spark", " k2")}</div>'
                f'<div class="slap" aria-hidden="true">{mascot(d, "wave", " cutout")}</div></div>')
    if layout == "comic":  # three panels of art; the fourth, with the headline and the button, is the page's own
        return (f'<div class="st" aria-hidden="true"><div class="pn pn-n t-field gridded">{part("cloud", " c1")}{rows}{part("spark", " k1")}</div>'
                f'<div class="pn pn-m">{mascot(d, "thumb")}</div>'
                f'<div class="pn pn-s"><span class="stk pin p1">{titles[0]}</span>{burst(d["price"] or d["cta"])}<span class="stk pin p2">{titles[1]}</span></div></div>')
    sky = part("cloud", " c1") + part("cloud", " c2") + part("spark", " k1") + part("spark", " k2")
    return f'<div class="st sky" aria-hidden="true">{sky}{rows}<div class="floor chk"></div><div class="walker follow">{mascot(d, "walk")}</div></div>'


def stage_vars(d, layout="stroll"):
    """What a stage needs to size its type and place its mascot, as custom properties."""
    if layout == "stickers":  # --nw is the widest line, --nl the number of lines, --lr the line the photo is slapped on
        rows, wide, i = lines(d["hero"])  # and --ov how much of its end the photo may cover: any stop it ends on, and a third of the letter before
        word = rows[i].rstrip(STOPS) or rows[i]
        return f"--nw:{wide + .1:.3f};--ng:1;--nl:{len(rows)};--lr:{i};--ov:{em(rows[i][len(word):]) + WIDE.get(word[-1], .66) / 3:.3f};" + sticker(objects.OBJECTS[d["object"]])
    width, at, k = measure(d["name"])
    return f"--nw:{width:.3f};--ng:{max(len(d['name']) - 1, 1)};--la:{at:.3f};--li:{k}"


def sticker(o):
    """A photo's size as a sticker, from its box: --ow its width in units of --u (set by the page, about the headline's height),
    --or its width over its height. Every shape gets the same area, but none is taller than 1.05 or wider than .9, so a tall bottle,
    a long pen drive and a round thali all sit at a similar weight. --ot is the tilt for its pose."""
    r = o["w"] / o["h"]
    return f"--ow:{min((.42 * r) ** .5, .9, 1.05 * r):.3f};--or:{r:.3f};--ot:{TILT[o['pose']]}deg"


def slots(d):
    """Every {{slot}} the templates use: the ones every kit shares, then this kit's own markup."""
    s, p = base.common(d), PALETTES[d["palette"]]
    others = [k for k in SYMBOLS if k != d["mascot"]]
    s.update(tokens=tokens(d), fonts=FONTS, css=CSS, screen_css=screens.CSS, mascots=MASCOTS, name_vars=stage_vars(d), stroll_stage=stage(d, "stroll"),
             head=head(d), mascot_name=d["mascot"].capitalize(), m_wave=mascot(d, "wave"), m_walk=mascot(d, "walk"), m_thumb=mascot(d, "thumb"),
             m_cut=mascot(d, "thumb", " cutout"), m_cut_walk=mascot(d, "walk", " cutout"), m_cut_wave=mascot(d, "wave", " cutout"),
             spark=part("spark"), price_burst=burst(d["price"] or d["cta"]),
             logo_ls=f"{min(96, 330 / em(d['name'])):.0f}", logo_ls2=f"{min(48, 250 / (1.4 + em(d['name']))):.0f}",
             pfs=str(fit(d["problem"], [(48, 48), (90, 40), (150, 32), (0, 26)])), ifs=str(fit(d["idea"], [(50, 44), (90, 36), (0, 30)])),
             ig_fs=str(fit(d["hero"], [(14, 60), (24, 50), (36, 42), (0, 34)])), story_fs=str(fit(d["tagline"], [(16, 42), (28, 36), (0, 28)])),
             faqs="".join(f'<details><summary class="d-4">{e(x["q"])}<i></i></summary><p class="b-2">{e(x["a"])}</p></details>' for x in d["faq"]),
             swatches="".join(f'<div class="chip" style="background:{c};color:{p["paper"] if c == INK else INK}"><b>{n}</b><small>{c.upper()}</small></div>'
                              for n, c in zip(p["names"], (p["field"], *p["c"], p["paper"], INK))),
             # the cast: on the page the brand's own mascot leads and the other five follow; on the board all six stand in a row
             gang="".join(mascot(d, pose, " cutout", who) for who, pose in zip(others, ("walk", "wave", "thumb", "walk", "wave"))),
             cast="".join(f'<div class="cast{" on" if k == d["mascot"] else ""}">{mascot(d, "wave", " cutout", k)}<b>{k}</b></div>' for k in SYMBOLS),
             phone=phone(d))
    s["launch"] = base.fill(LAUNCH, s)  # the launch posts are a template of their own, filled from the slots above
    return s


def render(template, d, **extra):
    return base.fill(template, {**slots(d), **extra})


def site(d, layout="stroll"):
    layout = layout if layout in LAYOUTS else "stroll"
    wall = layout == "stickers"  # the sticker wall sets the headline as the giant type, so its quiet line is the sub-line
    line = f'<p class="h-in" style="--d:420ms">{e(d["sub"])}</p>' if wall else f'<h1 class="h-in" style="--d:420ms">{e(d["hero"])}</h1>'
    credit = objects.credit(d["object"]) if wall else ""  # only the sticker wall shows the photo
    return render(SITE, d, hero_layout=layout, stage=stage(d, layout), stage_vars=stage_vars(d, layout), hero_line=line, hero_tone="t-ink" if wall else "",
                  credit=e(credit), inertia=INERTIA, page_js=base.PAGE_JS)


def board(d):
    return render(KIT, d)


preview = board  # the top of the board is the cover: the name with the mascot walking across it, and what the brand is

# The three launch posts side by side, for the canvas's "Launch posts" card: drawn 1250 wide and shown at 0.8, to fill its 1000 by 430 frame.
POSTS = ('<!doctype html><html lang="en" style="{{tokens}}"><head><meta charset="utf-8"><title>{{name}} launch posts</title><style>{{css}}\n'
         'body { zoom: .8 } .launch { padding: 28px } .cap { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden }'
         '</style></head><body>{{mascots}}{{launch}}<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{{fonts}}&display=swap"></body></html>')


def posts(d):
    return render(POSTS, d)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    me = sys.modules[__name__]
    out, sample = base.previews(me, "Toon", "mascot")
    base.check(me, sample, CSS + SITE + KIT + LAUNCH, SITE + KIT + LAUNCH + POSTS, ["hero_layout", "stage", "stage_vars", "hero_line", "hero_tone", "credit", "inertia", "page_js"])
    # Other kits' stages are sized by custom properties with these names, and a :root token of the same name once collapsed every hero.
    # Toon's stage has its own names (--nw, --ng, --fs, --spread, --tall, --room); none of either set may be a root token.
    taken = re.findall(r"^:root[^{]*\{[^}]*?--(up|down|ox|oy|cap|F|sp|w|nw|ng|fs|spread|tall|room)\s*:", CSS, re.M)
    assert not taken, f"a root token reuses a name a stage needs: {taken}"
    # Every mascot, pose and decoration the pages point at is drawn in mascots.svg.
    drawn = set(re.findall(r'id="(tn-[\w-]+)"', MASCOTS))
    asked = set(re.findall(r'href="#(tn-[\w-]+)"', "".join(board(prepare({**sample, "mascot": k})) + site(prepare({**sample, "mascot": k}), x) for k in SYMBOLS for x in LAYOUTS)))
    assert asked <= drawn, f"not drawn in mascots.svg: {sorted(asked - drawn)}"
    # The type fills the width: a 3-letter and a 10-letter name both measure, and the mascot stands in a gap inside the name.
    for word in ("Ola", "Queuelessy"):
        width, at, k = measure(word)
        assert 0 < at < width and 0 < k < len(word) - 1, word
    # The sticker wall keeps every word, in order, on one to three lines, and knows which line is widest.
    for text in ("Eat now.", "Lunch break, not lunch line.", "Find your quiet study spot before the rush"):
        rows, wide, i = lines(text)
        assert " ".join(rows) == text and 1 <= len(rows) <= 3 and abs(em(rows[i]) - wide) < 1e-9, text
    # The photo hero draws any object, tall, wide or round; a Creative Commons photo's credit is in the footer of the page that shows it, and only there.
    for obj in ("bottle", "microphone", "usb", "coins", "thali", "bucket", "auto", "notebooks"):
        d, c = prepare({**sample, "object": obj}), e(objects.credit(obj))
        for x in LAYOUTS:
            page = site(d, x)
            assert ('class="die" aria-hidden="true"><img' in page) == (x == "stickers") and (bool(c) and c in page) == (x == "stickers" and bool(c)), (obj, x)
    assert objects.credit("auto") and e(objects.credit("auto")) in site(prepare({**sample, "object": "auto"}), "stickers")
    # The phone: the first palette reproduces screens.THEMES["toon"], every kind draws in every palette, and its text pairs are checked below.
    assert look(PALETTES["butter"]) == screens.THEMES["toon"], "the first palette must map onto the phone exactly as screens.THEMES has it"
    kinds = screens.samples()
    for key in PALETTES:
        for kind, run in kinds.items():
            d = prepare({**sample, "palette": key, "screen": run["screen"]})
            assert all(f'class="sc sc-{kind}"' in page for page in (board(d), site(d))), (key, kind)
    # DESIGN.md: reading text passes 4.5:1, giant type and outlines 3:1. Everything here is flat, so each pair is two plain colours.
    for key, p in PALETTES.items():
        mute, floor, t = base.over(INK, .72, p["paper"]), base.over(p["field"], .6, p["paper"]), look(p)
        pairs = {"ink on paper": (INK, p["paper"], 4.5), "ink on the field": (INK, p["field"], 4.5), "ink on the floor": (INK, floor, 4.5), "ink on white": (INK, "#ffffff", 4.5),
                 **{f"ink on colour {i}": (INK, c, 4.5) for i, c in enumerate(p["c"], 1)},
                 "quiet text on paper": (mute, p["paper"], 4.5), "quiet text on white": (mute, "#ffffff", 4.5), "paper on ink": (p["paper"], INK, 4.5),
                 "the story's headline on ink": (p["c"][0], INK, 4.5), "the outline on the field": (INK, p["field"], 3),
                 **{f"the phone's {a} on {b}": (t[a], t[b], 4.5) for a, b in SCREEN_PAIRS}}
        faint = {what: round(base.ratio(a, b), 2) for what, (a, b, need) in pairs.items() if base.ratio(a, b) < need}
        assert not faint, f"too faint to read in palette {key}: {faint}"
    print("wrote", len(list(out.rglob("*.html"))), "files to", out)
