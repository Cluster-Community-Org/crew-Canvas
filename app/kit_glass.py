"""Glass: the liquid-glass brand direction.

Clear glass over one soft, grainy colour field. Turns one run's data into a brand board and a landing page (three hero layouts).
Same interface as the other kits: prepare(d), then board(d), site(d, layout), preview(d), posts(d).
Every value comes from an agent or the audience, so every value is escaped.

    python kit_glass.py        render the sample startup into out/glass-preview/
"""
import re
import sys

import kit_base as base
import objects
import screens
from kit_base import INERTIA, e, fit

CSS, GLYPHS, SITE, KIT, LAUNCH = base.read("glass", "brand.css", "glyphs.svg", "site.html", "kit.html", "launch.html")
FONTS = "family=Outfit:wght@300..800"
TRACK = -.045  # the giant name's letter-spacing, in ems; brand.css sets the same number
# How wide each Outfit Bold letter is, in thousandths of an em, measured once in Chrome. With these the hero sizes the name to fill the width without a script.
WIDE = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 ", (int(n) / 1000 for n in (
    "729,641,689,754,615,590,785,730,293,532,705,561,858,738,806,628,819,652,583,639,702,713,1002,715,687,608,"
    "595,595,496,595,548,436,584,572,261,273,546,261,873,572,576,595,595,444,458,399,539,537,785,536,534,481,"
    "666,378,564,559,609,560,573,527,562,573,190").split(","))))

# Each palette: the sheet, the text on it, the field's three colours and the text that reads on all three, the one strong colour,
# the glow in the app icon, the dark stage, and five named swatches for the board. `dark` puts the whole page on the dark stage.
# The four come from Kurian's references in startup-demo/styles/glass style/: a grainy sunset behind a frosted card, the pale blue-grey of
# soft neumorphic controls, the cobalt, shell and aqua seen through fluted glass, and a dark card lit by mauve and ember.
PALETTES = {
    "sunset": dict(label="Sunset", bg="#f3f0f4", ink="#241a33", mute="#5a4d6b", c=("#a8a6e6", "#ffc7a6", "#ff9552"), on_c="#241a33", acc="#c7411a", i2="#ff9552", deep="#241a33",
                   names=("Lavender", "Peach", "Tangerine", "Paper", "Aubergine")),
    "frost": dict(label="Frost", bg="#e9edf3", ink="#1c2636", mute="#4d5a70", c=("#b9c6ea", "#cfe3ee", "#9fb2f5"), on_c="#1c2636", acc="#3f5fe0", i2="#9fb2f5", deep="#1c2636",
                  names=("Haze", "Ice", "Periwinkle", "Frost", "Slate")),
    "tide": dict(label="Tide", bg="#eef3f6", ink="#14233f", mute="#44557a", c=("#7f93e8", "#f6d9c4", "#a9dfe0"), on_c="#14233f", acc="#2f55d4", i2="#7f93e8", deep="#14233f",
                 names=("Cobalt", "Shell", "Lagoon", "Foam", "Navy")),
    "dusk": dict(label="Dusk", bg="#15101a", ink="#f6f8ff", mute="#c5cde4", c=("#9a86d6", "#ff8a4c", "#ee7f96"), on_c="#15101a", acc="#c9471f", i2="#ff8a4c", deep="#15101a", dark=True,
                 names=("Mauve", "Ember", "Rose", "Night", "Starlight")),
}
# One symbol sits in the app icon. The note tells the Designer agent when each one fits.
SYMBOLS = {
    "drop": "something essential you use every day: food, water, money",
    "lens": "finding, searching, seeing something clearly",
    "spark": "speed, energy, a clever shortcut",
    "pair": "people coming together: sharing, matching, community",
    "wave": "calm, health, time, a steady rhythm",
    "prism": "study, ideas, or anything that fits nothing else",
}
LAYOUTS = {"lens": "The lens", "pane": "The pane", "phone": "The phone"}
# What each layout is, for the Developer agent and as the subtitle under its preview.
LAYOUT_NOTES = {"lens": "the name as wide as the page on soft colour, with a round glass lens magnifying its letters",
                "pane": "a dark stage: the name huge, the startup's own photo standing half behind a tall pane of fluted glass over its last letters, the button at its foot",
                "phone": "the name running in rows off both edges, with the app standing in front as a slab of glass"}


def measure(name):
    """The name's width in ems as the hero sets it, and where the lens sits on it (see kit_base.measure)."""
    return base.measure(name, WIDE, TRACK)


def prepare(d):
    return base.prepare(d, PALETTES, SYMBOLS, "glyph")


rgb = lambda colour: " ".join(str(v) for v in bytes.fromhex(colour[1:]))  # "#241a33" as "36 26 51", for see-through mixes


def sc(p):
    """The palette on screens.py's --sc-* properties: the phone is a slab of clear glass round a sheet of the palette, its tiles raised out of
    the sheet, the big number on the grainy field, the button in ink. For the first palette this is exactly screens.THEMES["glass"]."""
    dark, (c1, c2, c3), ink, deep = p.get("dark"), p["c"], rgb(p["ink"]), rgb(p["deep"])
    # the glass and the soft shadows: a dark sheet takes them the way brand.css's .dark does, with less light and deeper shade
    frame, rim, lift, pop, light = (".14", ".3", ".5", ".4", ".05") if dark else (".4", ".85", ".2", ".16", ".95")
    return {**screens.THEMES["glass"], "--sc-frame": f"rgb(255 255 255 / {frame})", "--sc-frame-shadow": f"0 2.75em 5em -1.9em rgb({deep} / .58), inset 0 0 0 .07em rgb(255 255 255 / {rim})",
            "--sc-bg": p["bg"], "--sc-ink": p["ink"], "--sc-dim": p["mute"], "--sc-card": base.over("#ffffff", .07 if dark else .7, p["bg"]), "--sc-line": f"rgb({ink} / .14)",
            "--sc-accent": p["acc"], "--sc-btn": p["ink"], "--sc-on-btn": p["bg"],
            "--sc-hero": f"{screens.GRAIN}, radial-gradient(120% 130% at 0% 100%, {c1}, #0000 64%), radial-gradient(110% 120% at 100% 0%, {c3}, #0000 60%), {c2}",
            "--sc-on-hero": p["on_c"], "--sc-tab": f"rgb({ink} / .06)",
            "--sc-lift": f".12em .19em .44em rgb({deep} / {lift}), -.12em -.12em .38em rgb(255 255 255 / {light})",
            "--sc-pop": f".4em .4em 1em rgb({deep} / {pop}), -.4em -.4em 1em rgb(255 255 255 / {light})"}


def tokens(d):
    """The palette as custom properties for <html>. brand.css reads these and nothing else about colour; screens.css reads the --sc-* ones."""
    p = PALETTES[d["palette"]]
    t = {"--bg": p["bg"], "--ink": p["ink"], "--mute": p["mute"], "--c1": p["c"][0], "--c2": p["c"][1], "--c3": p["c"][2], "--on-c": p["on_c"],
         "--acc": p["acc"], "--i2": p["i2"], "--deep": p["deep"], "--ink3": rgb(p["ink"]), "--deep3": rgb(p["deep"]), **sc(p)}
    return e(";".join(f"{k}:{v}" for k, v in t.items()))  # escaped: the grain's data URI has quotes in it


def icon(d):
    return f'<span class="icon"><svg aria-hidden="true"><use href="#gl-{d["glyph"]}"/></svg></span>'


def dress(d):
    """The brand for pages drawn outside this kit (deck.py, proto.py): the phone's --sc-* in this palette, the face, the app icon and its sprite."""
    p = PALETTES[d["palette"]]  # the app icon as brand.css draws it: the glyph in white glass on a rounded tile of the palette's colour
    icon = f'<svg viewBox="0 0 100 100" aria-hidden="true"><rect width="100" height="100" rx="28" fill="{p["acc"]}"/><use href="#gl-{d["glyph"]}" x="19" y="19" width="62" height="62" fill="#fff"/></svg>'
    return dict(vars=sc(p), fonts=FONTS, symbol=icon, defs=GLYPHS)


def phone(d):
    """The product's home screen (screens.py), with the app icon in its header."""
    return screens.phone(d, icon(d))


def pic(d):
    """The startup's own photo for the pane layout (DESIGN.md, rule 1). Every photo covers about the same area of the name, a tall one stopping at
    the name's height and a wide one at the pane's width, so a bottle, a pen drive, a thali and an auto all weigh the same. Its pose sets how it sits."""
    o = objects.OBJECTS.get(d["object"])
    if not o:
        return ""
    r = o["w"] / o["h"]
    width = min((.36 * r) ** .5, 1.0, (1.1 if o["pose"] == "stands" else .9) * r)  # in units of the name's size: area .36, at most 1 wide and 1.1 tall (.9 lying)
    return f'<div class="pic {o["pose"]}" style="--pw:{width:.3f}">{objects.img(d["object"])}</div>'


def stage(d, layout):
    """The hero's stage (DESIGN.md, rule 1): the name set huge, and a piece of glass lying over the letters."""
    name = e(d["name"])
    once = f'<span class="nm">{name}</span>'
    if layout == "phone":  # the name runs in rows off both edges: a short name is repeated more times, so its rows are as long
        run = " ".join([name] * max(3, -int(-10 // measure(d["name"])[0])))
        return f'<div class="st" aria-hidden="true"><div class="rows">{f"""<span class="nm">{run}</span>""" * 3}</div><div class="obj">{phone(d)}</div></div>'
    rows = f'<div class="rows">{once * 3}</div>'  # phones show three rows, wide screens one
    if layout == "pane":  # the pane carries the brand and the button, so it is not hidden from screen readers; the giant rows behind it are
        go = '<i><svg aria-hidden="true"><use href="#gl-go"/></svg></i>'
        return (f'<div class="st">{rows.replace("<div", "<div aria-hidden=\"true\"", 1)}<div class="obj">{pic(d)}<div class="pane glass flute">'
                f'<span class="lockup">{icon(d)}{name}</span><a class="btn" href="#join">{e(d["cta"])}{go}</a></div></div></div>')
    return f'<div class="st" aria-hidden="true">{rows}<div class="lens follow"><div class="lens-in">{rows}</div></div></div>'


def slots(d):
    """Every {{slot}} the templates use: the ones every kit shares, then this kit's own markup."""
    s, p = base.common(d), PALETTES[d["palette"]]
    width, lens_at, lens_i = measure(d["name"])
    on = lambda colour: p["on_c"] if colour in p["c"] else p["bg"] if colour == p["ink"] else p["ink"]  # the text colour that reads on each swatch
    s.update(tokens=tokens(d), tone="dark" if p.get("dark") else "", fonts=FONTS, css=screens.CSS + CSS, glyphs=GLYPHS,
             name_w=f"{width:.3f}", name_gaps=str(max(len(d["name"]) - 1, 1)), lens_at=f"{lens_at:.3f}", lens_i=str(lens_i), lens_stage=stage(d, "lens"),
             logo_ls=f"{min(80, 330 / (1.72 + width)):.0f}", logo_ls2=f"{min(56, 260 / (1.72 + width)):.0f}",
             pfs=str(fit(d["problem"], [(48, 48), (90, 40), (150, 32), (0, 26)])), ifs=str(fit(d["idea"], [(50, 48), (90, 40), (0, 32)])),
             ig_fs=str(fit(d["hero"], [(14, 72), (24, 60), (36, 50), (0, 40)])), story_fs=str(fit(d["tagline"], [(16, 48), (28, 40), (0, 32)])),
             faqs="".join(f'<details><summary class="t-2">{e(x["q"])}<i></i></summary><p class="b-2">{e(x["a"])}</p></details>' for x in d["faq"]),
             swatches="".join(f'<div class="chip" style="background:{c};color:{on(c)}"><b>{n}</b><small>{c.upper()}</small></div>' for n, c in zip(p["names"], (*p["c"], p["bg"], p["ink"]))),
             glyph_row="".join(f'<div class="gl{" on" if k == d["glyph"] else ""}"><span class="icon"><svg aria-hidden="true"><use href="#gl-{k}"/></svg></span>{k}</div>' for k in SYMBOLS),
             phone=phone(d))
    s["launch"] = base.fill(LAUNCH, s)  # the launch posts are a template of their own, filled from the slots above
    return s


def render(template, d, **extra):
    return base.fill(template, {**slots(d), **extra})


def site(d, layout="lens"):
    layout = layout if layout in LAYOUTS else "lens"
    pane = layout == "pane"  # the pane layout stands on the dark stage, and its button is in the pane, so the line under the type has none
    credit = objects.credit(d["object"]) if pane else ""  # only the pane layout shows the photo
    return render(SITE, d, hero_layout=layout, stage=stage(d, layout), inertia=INERTIA, page_js=base.PAGE_JS, hero_tone="dark" if pane else "",
                  hero_btn="" if pane else f'<a class="btn h-in" style="--d:500ms" href="#join">{e(d["cta"])}</a>',
                  credit=f'<small class="c-1 mute">{e(credit)}</small>' if credit else "")


def board(d):
    return render(KIT, d)


preview = board  # the top of the board is the cover: the name under the lens, the idea and the symbol

# The three launch posts side by side, for the canvas's "Launch posts" card: drawn 1250 wide and shown at 0.8, to fill its 1000 by 430 frame.
POSTS = ('<!doctype html><html lang="en" class="{{tone}}" style="{{tokens}}"><head><meta charset="utf-8"><title>{{name}} launch posts</title><style>{{css}}\n'
         'body { zoom: .8 } .launch { padding: 28px } .cap { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden }'
         '</style></head><body>{{glyphs}}{{launch}}<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{{fonts}}&display=swap"></body></html>')


def posts(d):
    return render(POSTS, d)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    me = sys.modules[__name__]
    out, sample = base.previews(me, "Glass", "glyph")
    base.check(me, sample, CSS + SITE + KIT + LAUNCH, SITE + KIT + LAUNCH + POSTS, ["hero_layout", "stage", "inertia", "page_js", "hero_tone", "hero_btn", "credit"])
    # The photo: every hero draws with a tall, a wide, a round and a whole-vehicle one, the pane shows it, and a Creative Commons photo is credited there.
    for o in ("bottle", "usb", "thali", "auto", "notebooks"):
        pages = {x: site(prepare({**sample, "object": o}), x) for x in LAYOUTS}
        assert objects.img(o) in pages["pane"] and e(objects.credit(o)) in pages["pane"], o
    assert objects.credit("auto"), "auto is a CC BY photo, so the loop above checked a real credit line"
    # The phone: every kind in every palette, and the first palette is dressed exactly as screens.py's reference.
    assert sc(PALETTES["sunset"]) == screens.THEMES["glass"], "the first palette must reproduce screens.THEMES['glass']"
    for pal in PALETTES:
        for kind, run in screens.samples().items():
            assert f'class="sc sc-{kind}"' in board(prepare({**sample, "palette": pal, "screen": run["screen"]})), (pal, kind)
    # The stage's field is sized by --up, --down, --ox and --oy, set where a stage is used. A token of the same name on :root or .dark
    # reaches every stage and collapses its field (it happened once, with a shadow called --up), so those names are kept for the stage.
    taken = re.findall(r"^(?::root|\.dark)[^{]*\{[^}]*?--(up|down|ox|oy)\s*:", CSS, re.M)
    assert not taken, f"a root token reuses a name the stage's field needs: {taken}"
    # The name fills the width: a 3-letter and a 10-letter name both measure, and the lens lands on one of their letters.
    for word in ("Ola", "Queuelessy"):
        width, at, k = measure(word)
        assert 0 < at < width and 0 < k < len(word), word

    # DESIGN.md: reading text passes 4.5:1, giant type 3:1. Glass is see-through, so each pair is worked out over the worst colour that can lie under it.
    ratio, over = base.ratio, base.over
    WHITE, LIGHT, LIGHT_MUTE = "#ffffff", "#f6f8ff", "#c5cde4"  # brand.css: the dark stage's text
    # how far brand.css sinks the field's colours into the dark stage, and how much smoked glass it lays over them
    sink, smoke = float(re.search(r"var\(--c1\) (\d+)%, var\(--deep\)", CSS).group(1)) / 100, float(re.search(r"--tint: var\(--deep3\); --ta: ([\d.]+)", CSS).group(1))
    for key, p in PALETTES.items():
        sunk = [over(c, sink, p["deep"]) for c in p["c"]]  # the field's colours as the dark stage shows them
        pairs = {"text on the dark stage": [(LIGHT, p["deep"], 4.5), (LIGHT_MUTE, p["deep"], 4.5)],
                 "text on smoked glass": [(t, over(p["deep"], smoke, c), 4.5) for t in (LIGHT, LIGHT_MUTE) for c in sunk],
                 "text on a field colour": [(p["on_c"], c, 4.5) for c in p["c"]],
                 "the symbol on the app icon": [(WHITE, p["acc"], 4.5), (WHITE, over(p["i2"], .5, p["acc"]), 3)],
                 "the brand on the fluted pane": [(LIGHT, over(p["deep"], .26, c), 3) for c in sunk],
                 "the name on the dark stage": [(LIGHT, c, 3) for c in sunk],
                 "text on the phone": [(t[a], t[b], 4.5) for t in [sc(p)] for a, b in (("--sc-ink", "--sc-bg"), ("--sc-ink", "--sc-card"), ("--sc-dim", "--sc-bg"),
                                       ("--sc-dim", "--sc-card"), ("--sc-on-accent", "--sc-accent"), ("--sc-on-btn", "--sc-btn"))]}
        if not p.get("dark"):  # the light palettes also have sheets and clear glass; Midnight is the dark stage throughout
            pairs |= {"text on a sheet": [(p["ink"], p["bg"], 4.5), (p["mute"], p["bg"], 4.5)],
                      "text on glass": [(t, over(WHITE, .5, c), 4.5) for t in (p["ink"], p["mute"]) for c in p["c"]],
                      "the nav over the dark stage": [(p["ink"], over(WHITE, .72, p["deep"]), 4.5)],
                      "the name on the field": [(p["ink"], c, 3) for c in p["c"]]}
        faint = {what: round(ratio(a, b), 2) for what, tries in pairs.items() for a, b, need in tries if ratio(a, b) < need}
        assert not faint, f"too faint to read in palette {key}: {faint}"
    print("wrote", len(list(out.rglob("*.html"))), "files to", out)
