"""Minimal: the one-shape brand direction.

One plain shape, one colour and a lot of white space, set like a brand guideline. Turns one run's data into a brand board and a
landing page (three hero layouts). Same interface as the other kits: prepare(d), then board(d), site(d, layout), preview(d), posts(d).
Every value comes from an agent or the audience, so every value is escaped.

    python kit_minimal.py        render the sample startup into out/minimal-preview/
"""
import sys
from itertools import combinations

import kit_base as base
import objects
import screens
from kit_base import INERTIA, e, fit

CSS, MARKS, SITE, KIT, LAUNCH = base.read("minimal", "brand.css", "marks.svg", "site.html", "kit.html", "launch.html")
FONTS = "family=Geist:wght@300..800"
TRACK = -.055  # the giant type's letter-spacing, in ems; brand.css sets the same number
# How wide each Geist Bold letter is, in thousandths of an em, measured once in Chrome. With these the hero sizes its type to fill the width without a script.
WIDE = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,!?'’-:;&%₹", (int(n) / 1000 for n in (
    "730,703,734,716,622,604,738,721,300,627,689,589,915,750,776,672,769,697,681,599,703,730,1015,688,631,594,"
    "594,634,598,634,605,447,634,611,281,331,647,313,900,611,618,634,634,425,570,445,607,609,849,650,586,583,"
    "693,449,653,650,656,671,627,544,664,631,228,236,236,257,591,203,247,417,311,311,706,825,500").split(","))))

# Each palette: the page and a soft panel on it, ink, the quiet text on paper and on ink, a hairline, and the one colour with the text
# that reads on it. Where the colour is too dark or too light to show on ink, acc_i and on_acc_i give the shade it takes there. The six names are for the board, in the order the swatches are shown: colour, ink, grey, hairline, panel, page.
# They come from Kurian's references in startup-demo/styles/minimalist/: a white sheet with one blue, a warm ivory sheet with one red,
# a cream sheet with one deep green, and the black tiles on the white sheet.
PALETTES = {
    "blue": dict(label="Blue", paper="#ffffff", wash="#f5f5f7", ink="#1d1d1f", grey="#6e6e73", grey2="#a1a1a6", line="#d2d2d7", acc="#0071e3", on_acc="#ffffff",
                 names=("Blue", "Ink", "Graphite", "Silver", "Mist", "Paper")),
    "ember": dict(label="Ember", paper="#fbf7ef", wash="#f3ede1", ink="#141413", grey="#6a655c", grey2="#b0a99c", line="#ddd5c5", acc="#d63a14", on_acc="#ffffff",
                  names=("Ember", "Ink", "Stone", "Sand", "Linen", "Ivory")),
    "pine": dict(label="Pine", paper="#f6f0e4", wash="#ece4d4", ink="#12292b", grey="#4f6163", grey2="#a9b8b6", line="#d6ccb8", acc="#0f5a5c", on_acc="#ffffff", acc_i="#3ea8a5", on_acc_i="#12292b",
                 names=("Pine", "Ink", "Slate", "Clay", "Oat", "Cream")),
    "noir": dict(label="Noir", paper="#0b0b0c", wash="#18181a", ink="#f5f5f7", grey="#a1a1a6", grey2="#55555a", line="#2e2e31", acc="#ffd60a", on_acc="#0b0b0c", acc_i="#8f5c00", on_acc_i="#ffffff",
                 names=("Signal yellow", "Chalk", "Ash", "Coal", "Soot", "Black")),
}
# The brand is one plain shape. The note tells the Designer agent when each one fits.
SYMBOLS = {
    "dot": "one clear thing: a single place, a moment, a focus",
    "ring": "a loop or a daily habit, something you come back to",
    "half": "a start, mornings, something getting easier",
    "arc": "a turn or a shortcut, getting somewhere faster",
    "bar": "a queue or a wait, time saved, a line that moves",
    "square": "a place, a room, or anything that fits nothing else",
}
LAYOUTS = {"mark": "The mark", "statement": "The statement", "stack": "The stack"}
# What each layout is, for the Developer agent and as the subtitle under its preview.
LAYOUT_NOTES = {"mark": "the name as wide as the page on white, with the brand's one shape over its letters, which change colour under it",
                "statement": "the page turned to ink, the headline itself set huge, and the startup's own photo standing at the end of its first line",
                "stack": "the name in three rows, each a step lighter, with the app standing in front of them"}


def measure(name):
    """The name's width in ems as the hero sets it, and where the shape sits on it (see kit_base.measure)."""
    return base.measure(name, WIDE, TRACK)


def em(text):
    return sum(WIDE.get(ch, .6) for ch in text) + TRACK * max(len(text) - 1, 0)


def stack(text, pw=0, up=0):
    """Break a headline into the one, two or three lines that set it largest, for the statement layout, with room for the photo (pw ems
    wide) at the end of the first line, and for the part of it that rises above that line (up ems). Returns the lines and the width they
    need in ems. The size is worked out for a 1440 by 900 screen: as wide as the widest line allows, but no taller than the screen has
    room for. Fewer lines win unless more are clearly bigger."""
    words = text.split() or ["·"]
    best = None
    for n in range(1, min(3, len(words)) + 1):
        for cuts in combinations(range(1, len(words)), n - 1):
            lines = [" ".join(words[a:b]) for a, b in zip((0, *cuts), (*cuts, len(words)))]
            wide = max(em(lines[0]) + pw, *map(em, lines))
            size = min(1392 / wide, 522 / (n + up))
            if best is None or size > best[0] * 1.05:
                best = (size, lines, wide)
    return best[1:]


def photo(d):
    """The startup's photo in the statement, in ems of the headline's type: its width, and how far it rises above the first line. It stands
    at the end of that line and reaches .3 em down into the tops of the letters under it. Every photo gets about the same area, so a tall
    bottle and a long pen drive weigh the same, but none is taller than 2.2 ems or wider than 3."""
    o = objects.OBJECTS[d["object"]]
    ar = o["w"] / o["h"]
    pw = min((2.2 * ar) ** .5, 2.2 * ar, 3)
    return pw, max(0, pw / ar - 1.28)


def prepare(d):
    return base.prepare(d, PALETTES, SYMBOLS, "shape")


def tokens(d):
    """The palette as custom properties for <html>, and the phone's --sc-* ones. brand.css and screens.css read these and nothing else about colour."""
    p = PALETTES[d["palette"]]
    rgb = lambda colour: " ".join(str(v) for v in bytes.fromhex(colour[1:]))
    t = {"paper": p["paper"], "wash": p["wash"], "ink": p["ink"], "grey": p["grey"], "grey2": p["grey2"], "line": p["line"],
         "acc-p": p["acc"], "on-acc-p": p["on_acc"], "acc-i": p.get("acc_i", p["acc"]), "on-acc-i": p.get("on_acc_i", p["on_acc"]),
         "ink3": rgb(p["ink"]), "paper3": rgb(p["paper"])}
    return ";".join(f"--{k}:{v}" for k, v in {**t, **{k[2:]: v for k, v in look(p).items()}}.items()).replace('"', "&quot;")


def look(p):
    """The phone (screens.py) in this palette: paper for the device and its cards, the panel for the screen, ink, grey, the hairline and
    the one colour. For Blue this is screens.THEMES["minimal"]; square cards and the type stay the same in every palette."""
    return {**screens.THEMES["minimal"], "--sc-frame": p["paper"], "--sc-frame-shadow": f"0 0 0 .125em {p['ink']}", "--sc-bg": p["wash"],
            "--sc-ink": p["ink"], "--sc-dim": p["grey"], "--sc-card": p["paper"], "--sc-line": p["line"], "--sc-accent": p["acc"],
            "--sc-on-accent": p["on_acc"], "--sc-hero": p["paper"], "--sc-on-hero": p["ink"]}


def mark(d, shape=None, cls=""):
    return f'<svg class="mk{cls}" aria-hidden="true"><use href="#mk-{shape or d["shape"]}"/></svg>'


def dress(d):
    """The brand for pages drawn outside this kit (deck.py, proto.py): the phone's --sc-* in this palette, the face, the shape and its sprite."""
    return dict(vars=look(PALETTES[d["palette"]]), fonts=FONTS, symbol=f'<svg aria-hidden="true" style="color:var(--sc-accent)"><use href="#mk-{d["shape"]}"/></svg>', defs=MARKS)


def phone(d):
    """The app's home screen, drawn by screens.py and dressed by the --sc-* properties tokens() puts on the page. Its symbol is the app icon."""
    return screens.phone(d, f'<span class="icon"><svg aria-hidden="true"><use href="#mk-{d["shape"]}"/></svg></span>')


def stage(d, layout):
    """The hero's stage (DESIGN.md, rule 1): the type set huge, and the brand's shape lying over it, under which the type changes colour;
    in the statement, the startup's own photo instead."""
    name = e(d["name"])
    if layout == "statement":  # the headline is the type, so here it is the real h1, and the startup's photo takes the shape's place
        first, *rest = stack(d["hero"], *photo(d))[0]
        ob = objects.img(d["object"], f'ob {objects.OBJECTS[d["object"]]["pose"]}')  # the pose decides whether it may be turned
        body = f'<span class="ln">{e(first)}{ob}</span> ' + "".join(f'<span class="ln">{e(line)}</span> ' for line in rest)
        return f'<div class="st"><h1 class="lines">{body}</h1></div>'
    if layout == "stack":  # the name runs in rows off both edges: a short name is repeated more times, so its rows are as long
        run = " ".join([name] * max(3, -int(-10 // measure(d["name"])[0])))
        return f'<div class="st" aria-hidden="true"><div class="rows">{f"""<span class="nm">{run}</span>""" * 3}</div><div class="obj">{phone(d)}</div></div>'
    rows = f'<div class="rows">{f"""<span class="nm">{name}</span>""" * 3}</div>'  # phones show three rows, wide screens one
    return f'<div class="st" aria-hidden="true">{rows}<div class="cut follow"><div class="cut-in">{rows}</div></div></div>'


def stage_vars(d, layout="mark"):
    """What a stage needs to size its type and place its shape, as custom properties."""
    if layout == "statement":  # --w covers the lines and the photo, --pw is the photo's width and --up how far it rises above them
        pw, up = photo(d)
        lines, wide = stack(d["hero"], pw, up)
        return f"--w:{wide + .06:.3f};--gaps:1;--n:{len(lines)};--pw:{pw:.3f};--up:{up:.3f}"
    width, at, k = measure(d["name"])
    return f"--w:{width:.3f};--gaps:{max(len(d['name']) - 1, 1)};--la:{at:.3f};--li:{k}"


def slots(d):
    """Every {{slot}} the templates use: the ones every kit shares, then this kit's own markup."""
    s, p = base.common(d), PALETTES[d["palette"]]
    width, half = measure(d["name"])[0], max(1, round(len(d["name"]) * .55))
    s.update(tokens=tokens(d), fonts=FONTS, css=CSS, marks=MARKS, name_vars=stage_vars(d), mark_stage=stage(d, "mark"),
             logo_ls=f"{min(64, 300 / (1.2 + width)):.0f}", ex_a=e(d["name"][:half]), ex_b=e(d["name"][half:]),
             pfs=str(fit(d["problem"], [(48, 48), (90, 40), (150, 32), (0, 26)])), ifs=str(fit(d["idea"], [(50, 40), (0, 30)])),
             ig_fs=str(fit(d["hero"], [(14, 68), (24, 56), (36, 46), (0, 38)])), story_fs=str(fit(d["tagline"], [(16, 46), (28, 38), (0, 30)])),
             faqs="".join(f'<details><summary class="t-1">{e(x["q"])}<i></i></summary><p class="b-2">{e(x["a"])}</p></details>' for x in d["faq"]),
             swatches="".join(f'<div class="sw-c"><i style="background:{c}"></i><b>{n}</b><small>{c.upper()}</small></div>'
                              for n, c in zip(p["names"], (p["acc"], p["ink"], p["grey"], p["line"], p["wash"], p["paper"]))),
             shape_row="".join(f'<div class="shape{" on" if k == d["shape"] else ""}">{mark(d, k)}{k}</div>' for k in SYMBOLS),
             phone=phone(d), sc_css=screens.CSS)
    s["launch"] = base.fill(LAUNCH, s)  # the launch posts are a template of their own, filled from the slots above
    return s


def render(template, d, **extra):
    return base.fill(template, {**slots(d), **extra})


def site(d, layout="mark"):
    layout = layout if layout in LAYOUTS else "mark"
    say = layout == "statement"  # the statement layout sets the headline as the giant type, so its quiet line is the sub-line
    line = f'<p class="h-in" style="--how:from-l;--d:380ms">{e(d["sub"])}</p>' if say else f'<h1 class="h-in" style="--how:from-l;--d:380ms">{e(d["hero"])}</h1>'
    credit = objects.credit(d["object"]) if say else ""  # only the statement shows the photo, so only it owes the photographer a line
    return render(SITE, d, hero_layout=layout, stage=stage(d, layout), stage_vars=stage_vars(d, layout), hero_line=line, hero_tone="inv" if say else "",
                  credit=f'<small class="cr">{e(credit)}</small>' if credit else "", inertia=INERTIA, page_js=base.PAGE_JS)


def board(d):
    return render(KIT, d)


preview = board  # the top of the board is the cover: the name with the shape on it, the voice and the idea

# The three launch posts side by side, for the canvas's "Launch posts" card: drawn 1250 wide and shown at 0.8, to fill its 1000 by 430 frame.
POSTS = ('<!doctype html><html lang="en" data-shape="{{shape}}" style="{{tokens}}"><head><meta charset="utf-8"><title>{{name}} launch posts</title><style>{{css}}\n'
         'body { zoom: .8 } .launch { padding: 28px } .cap { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden }'
         '</style></head><body>{{marks}}{{launch}}<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{{fonts}}&display=swap"></body></html>')


def posts(d):
    return render(POSTS, d)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    me = sys.modules[__name__]
    out, sample = base.previews(me, "Minimal", "shape")
    base.check(me, sample, CSS + SITE + KIT + LAUNCH, SITE + KIT + LAUNCH + POSTS, ["hero_layout", "stage", "stage_vars", "hero_line", "hero_tone", "credit", "inertia", "page_js"])
    # The type fills the width: a 3-letter and a 10-letter name both measure, and the shape lands on one of their letters.
    for word in ("Ola", "Queuelessy"):
        width, at, k = measure(word)
        assert 0 < at < width and 0 < k < len(word), word
    # The statement layout keeps every word, in order, on one to three lines, and leaves room for the photo at the end of the first.
    for text in ("Eat now.", "Lunch break, not lunch line.", "Find your quiet study spot before the rush"):
        lines, wide = stack(text, 1.5, .5)
        assert " ".join(lines) == text and 1 <= len(lines) <= 3 and wide >= em(lines[0]) + 1.5, text
    # Every layout draws with any photo: a tall one, a long flat one, one seen from above, a big one and a pile. The statement shows it,
    # no wider than 3 ems nor taller than 2.2, and a Creative Commons photo's credit is in that page's footer.
    for ob in ("bottle", "usb", "thali", "auto", "notebooks"):
        d = prepare({**sample, "object": ob})
        pages = {layout: site(d, layout) for layout in LAYOUTS}
        o, (pw, up) = objects.OBJECTS[ob], photo(d)
        assert objects.img(ob, f'ob {o["pose"]}') in pages["statement"] and pw <= 3 and pw * o["h"] / o["w"] <= 2.2 + 1e-9 and "<img" not in pages["mark"], ob
        credit = e(objects.credit(ob))
        assert not credit or credit in pages["statement"] and credit not in pages["mark"] + pages["stack"], ob
    assert objects.credit("auto"), "auto is the Creative Commons photo these checks lean on"
    # The phone draws every kind of screen in every palette, Blue dresses it exactly as screens.THEMES does, and its text reads (4.5:1).
    for key, p in PALETTES.items():
        for kind in screens.KINDS:
            assert f'class="sc sc-{kind}"' in board(prepare({**sample, "palette": key, "screen": {"kind": kind, "stat": "7", "items": [{"name": "A"}]}})), (key, kind)
        t = look(p)
        faint = [(a, b) for a, b in (("ink", "bg"), ("ink", "card"), ("dim", "bg"), ("dim", "card"), ("on-accent", "accent"), ("on-hero", "hero"))
                 if base.ratio(t[f"--sc-{a}"], t[f"--sc-{b}"]) < 4.5]
        assert not faint, f"the phone's text is too faint in palette {key}: {faint}"
    assert look(PALETTES["blue"]) == screens.THEMES["minimal"]
    # DESIGN.md: reading text passes 4.5:1, giant type and the shape 3:1. Everything here is flat, so each pair is two plain colours.
    for key, p in PALETTES.items():
        pairs = {"ink on paper": (p["ink"], p["paper"], 4.5), "ink on the panel": (p["ink"], p["wash"], 4.5),
                 "quiet text on paper": (p["grey"], p["paper"], 4.5), "quiet text on the panel": (p["grey"], p["wash"], 4.5),
                 "paper on ink": (p["paper"], p["ink"], 4.5), "quiet text on ink": (p["grey2"], p["ink"], 4.5),
                 "text on the colour": (p["on_acc"], p["acc"], 4.5), "text on the colour, on ink": (p.get("on_acc_i", p["on_acc"]), p.get("acc_i", p["acc"]), 4.5),
                 "the colour on paper": (p["acc"], p["paper"], 3), "the colour on the panel": (p["acc"], p["wash"], 3), "the colour on ink": (p.get("acc_i", p["acc"]), p["ink"], 3)}
        faint = {what: round(base.ratio(a, b), 2) for what, (a, b, need) in pairs.items() if base.ratio(a, b) < need}
        assert not faint, f"too faint to read in palette {key}: {faint}"
    print("wrote", len(list(out.rglob("*.html"))), "files to", out)
