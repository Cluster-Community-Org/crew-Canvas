"""Tapri: the matchbox-label brand direction.

Turns one run's data into a brand board and a landing page (three hero layouts).
Same interface as kit_signal: prepare(d), then board(d), site(d, layout), preview(d).
Every value comes from an agent or the audience, so every value is escaped.

    python kit_tapri.py        render the sample startup into out/tapri-preview/
"""
import base64
import functools
import html
import json
import os
import re
import sys
from pathlib import Path

import objects
import screens

HERE = Path(__file__).parent
CSS, EMBLEMS, SITE, KIT, LAUNCH = ((HERE / "templates" / "tapri" / n).read_text(encoding="utf-8") for n in ("brand.css", "emblems.svg", "site.html", "kit.html", "launch.html"))
CSS += screens.CSS  # the product's phone; brand.css dresses it in the page's palette
INERTIA = HERE / "templates" / "inertia.js"  # shared by every kit (DESIGN.md, rule 5); a page without it just scrolls natively
INERTIA = INERTIA.read_text(encoding="utf-8") if INERTIA.exists() else ""
SLOT = re.compile(r"\{\{(\w+)\}\}")
e = html.escape
# How wide each Bowlby One capital is, in ems, measured once in Chrome. With these the hero sizes the name to fill the width without a script.
WIDE = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ ", (.8, .77, .76, .8, .64, .62, .82, .81, .41, .68, .8, .62, 1.07, .84, .8, .75, .8, .76, .73, .64, .79, .76, 1.04, .78, .74, .68, .35)))

# The colours themselves live in brand.css; these three are for the canvas to tint its own previews.
PALETTES = {
    "matchbox": dict(label="Matchbox red", bg="#c5231a", fg="#f5e6c4", acc="#f5b81c"),
    "kadak": dict(label="Kadak indigo", bg="#2b2890", fg="#f5e3b8", acc="#f7b52a"),
    "dhaba": dict(label="Dhaba green", bg="#1e5c38", fg="#f4e7c6", acc="#f6c533"),
    "gulabi": dict(label="Gulabi pink", bg="#c32a6a", fg="#fbe9d0", acc="#f9c12f"),
}
# One symbol sits in the middle of the label. The note tells the Designer agent when each one fits.
SYMBOLS = {
    "thali": "food, meals, the mess or canteen",
    "chai": "a break, a chat, something you do every day",
    "kettle": "hostel life, sharing, hosting",
    "lantern": "study, late nights, finding your way",
    "lotus": "calm, health, a fresh start",
    "sun": "mornings, energy, or anything that fits nothing else",
}
# The brand's own photo cut-outs (DESIGN.md, rule 1: things with volume are photographs, only flat print is drawn): the matchbox that wears the label
# in the label layout, and the cup on the page's last seam. The poster and the shutter show the startup's own photo (objects.py) instead.
ASSETS = HERE / "assets" / "tapri"
OBJECTS = {"label": "matchbox", "seam": "kulhad"}
LAYOUTS = {"label": "The label", "poster": "The poster", "shutter": "The shutter"}
# What each layout is, for the Developer agent and as the subtitle under its preview.
LAYOUT_NOTES = {"label": "the name as wide as the page, with a matchbox wearing the brand's label lying over its last letters",
                "poster": "a night poster: the name huge on a dark field, the startup's own photo standing over it in front of a painted rising sun",
                "shutter": "the name painted in rows across a shop shutter, with the startup's own photo standing big in front of it"}


def prepare(d):
    """Fill in what the pieces need but the agents haven't written, so a half-finished run can still be drawn."""
    d = dict(d)
    d["palette"] = d.get("palette") if d.get("palette") in PALETTES else "matchbox"
    d["palette_label"] = PALETTES[d["palette"]]["label"]
    d["emblem"] = d.get("emblem") if d.get("emblem") in SYMBOLS else "sun"
    d["object"] = objects.choose(d)
    stat = (d.get("stats") or [{"num": "", "label": ""}])[0]
    head, _, tail = d.get("tagline", "").partition(", ")
    defaults = {
        "name_hi": "", "tagline": "", "idea": "", "problem": "", "hero": d.get("tagline", ""), "sub": "", "cta": "Join the waitlist",
        "proof": f'{stat["num"]} {stat["label"]}'.strip(), "reveal": f"{head},\n{tail}" if tail else d.get("tagline", ""),
        "pain": d.get("idea", ""), "gap": d.get("idea", ""), "features": [], "quotes": [], "faq": [],
        "free_tier": "", "price": "", "price_period": "", "paid_includes": "", "price_note": "",
        "risk": "Free to start. No card needed. Leave whenever you like.", "join_line": "Be among the first in. Drop your college email.",
        "screen": {}, "voice": [], "we_say": d.get("tagline", ""), "we_dont": "Leverage synergies at scale.",
        "stickers": [], "instagram": "", "whatsapp": "", "judges": [], "fix": {}, "receipt": {},
        "url": os.environ.get("CREW_QR_URL", "https://example.com/waitlist"), "palette_nav": "",
    }
    for k, v in defaults.items():
        if not d.get(k):
            d[k] = v
    d["steps"] = d.get("steps") or d["features"]
    return d


def dress(d):
    """The brand for pages drawn outside this kit (deck.py, proto.py): brand.css's .sc rule read against this palette's tokens, so the phone
    wears the same colours it does on Tapri's own pages, plus the faces, the emblem and its sprite."""
    blocks = CSS.split("*, *::before")[0].split('[data-palette="')  # the default palette, then each named one
    tok = lambda block: dict(re.findall(r"--([\w-]+): ([^;]+);", block))
    c = {**tok(blocks[0]), **next((tok(b) for b in blocks[1:] if b.startswith(f'{d["palette"]}"')), {})}
    rule = re.findall(r"(--sc-[\w-]+): ([^;]+)", re.search(r"\.sc \{([^}]*)\}", CSS)[1])
    return dict(vars={k: re.sub(r"var\(--([\w-]+)\)", lambda m: c[m[1]], v.strip()) for k, v in rule if k != "--sc-fs"},
                fonts="family=Bowlby+One&family=Teko:wght@500;600;700&family=Mukta:wght@400;500;600;700",
                # the emblem's strokes and fills are brand.css's .e-* rules reading the palette's tokens: both go along, scoped to the emblem
                symbol=f'<svg class="tapri-em" aria-hidden="true"><use href="#em-{d["emblem"]}"/></svg>',
                defs=EMBLEMS + "<style>.tapri-em{" + "".join(f"--{k}:{v};" for k, v in c.items() if not k.startswith("sc-")) + "}"
                     + "".join(re.findall(r"\.e-[\w-]+ \{[^}]*\}", CSS)) + "</style>")


def label(d):
    """The logo: a matchbox label. The name shrinks to fit, so any name works."""
    size = min(17, 105 / max(len(d["name"]), 1))
    corners = "".join(f'<svg class="label-c {c}" viewBox="0 0 100 100" aria-hidden="true"><use href="#or-flower"/></svg>' for c in "abcd")
    top = f'<span class="hi">{e(d["name_hi"])}</span>' if d["name_hi"] else "Est. 2026"
    return (f'<div class="label"><div class="label-in rays">{corners}<span class="ribbon">{top}</span>'
            f'<span class="badge"><svg aria-hidden="true"><use href="#em-{d["emblem"]}"/></svg></span>'
            f'<span class="tl" style="--ls:{size:.1f}cqw" data-t="{e(d["name"])}">{e(d["name"])}</span>'
            f'<span class="plaque">{e(d["tagline"])}</span></div></div>')


@functools.lru_cache
def cutout(use):
    """One photo cut-out as an <img> with the picture inlined, so the page stays a single file. A missing photo leaves the object out rather than stopping a run."""
    photo = ASSETS / f"{OBJECTS[use]}.webp"
    if not photo.exists():
        return ""
    size = next((f' width="{o["w"]}" height="{o["h"]}"' for o in json.loads((ASSETS / "objects.json").read_text(encoding="utf-8")) if o["id"] == OBJECTS[use]), "")
    return f'<img class="cut" alt=""{size} src="data:image/webp;base64,{base64.b64encode(photo.read_bytes()).decode()}">'


def stage(d, layout):
    """The hero's stage (DESIGN.md, rule 1): the name set huge, and an object over the letters: the label layout's matchbox wears the brand's label,
    the poster and the shutter show the startup's own photo. Any of the library's shapes arrives, so the photo gets a box of equal area (a pen drive
    weighs what a bottle does) with its longer side at most 1.3, as --pw by --ph; site.html scales that box and pins it for each layout."""
    name = e(d["name"])
    once = f'<span class="tl" data-t="{name}">{name}</span>'
    run = f'<span class="tl" data-t="{name} {name} {name}">{name} {name} {name}</span>'  # the shutter paints the name in rows that run off both edges
    rows = f'<div class="rows">{(run if layout == "shutter" else once) * 3}</div>'  # phones show more rows than wide screens
    if layout == "label":  # the matchbox is seen square-on from above, so the brand's own label is laid over its printed face
        thing, size = f'<div class="box">{cutout(layout)}<div class="face">{label(d)}</div></div>', ""
    else:
        o = objects.OBJECTS[d["object"]]
        r = (o["w"] / o["h"]) ** .5
        k = min(1, 1.3 / max(r, 1 / r))
        thing, size = objects.img(d["object"], f'cut {o["pose"]}'), f' style="--pw:{r * k:.3f};--ph:{k / r:.3f}"'
    sun = '<div class="sun rays"></div>' if layout == "poster" else ""  # the poster's painted sun, behind the name, so a dark photo still shows on the night field
    front = rows.replace('"rows"', '"rows front"') if layout == "poster" else ""  # the poster's letters come back in front of the photo's lower part
    return f'<div class="st"{size} aria-hidden="true">{sun}{rows}<div class="obj">{thing}</div>{front}</div>'


def qr(url):
    try:
        import qrcode
    except ImportError:  # no QR library: leave a labelled slot rather than a fake code
        return '<span class="tag">QR</span>'
    code = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
    code.add_data(url)
    code.make()
    grid = code.get_matrix()
    path = "".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(grid) for x, on in enumerate(row) if on)
    return f'<svg class="qr" viewBox="0 0 {len(grid)} {len(grid)}" shape-rendering="crispEdges" role="img" aria-label="QR code"><path d="{path}"/></svg>'


def slots(d):
    """Every {{slot}} the templates use. Plain values are escaped; the rest is markup built above."""
    s = {k: e(str(v)) for k, v in d.items() if isinstance(v, (str, int))}
    for prefix, rows in (("f", d["features"]), ("s", d["steps"])):
        for i, row in enumerate(rows[:3], 1):
            s[f"{prefix}{i}_title"], s[f"{prefix}{i}_line"] = e(row["title"]), e(row["line"])
    for i, q in enumerate(d["quotes"][:3], 1):
        s[f"q{i}"], s[f"q{i}_who"] = e(q["quote"]), e(q["who"])
    for i, word in enumerate(d["voice"][:3], 1):
        s[f"voice{i}"] = e(word)
    for i, line in enumerate((d["stickers"] + [d["name"], d["cta"], "Phir milenge"])[:3], 1):
        s[f"sticker{i}"] = e(line)
    for i, j in enumerate(d["judges"][:3], 1):
        s[f"j{i}"], s[f"j{i}_class"], s[f"j{i}_line"] = e(j["verdict"]), "in" if j["verdict"] == "IN" else "out", e(j["line"])
    r = d["receipt"]
    s.update(stat_time=e(str(r.get("time", "live"))), stat_tokens=e(str(r.get("tokens", ""))), stat_cost=e(str(r.get("cost", ""))), stat_calls=e(str(r.get("calls", ""))),
             # the hero sizes the name from its width in ems and spreads a short name over its letter gaps
             name_w=f'{sum(WIDE.get(ch, .76) for ch in d["name"].upper()) or .76:.2f}', name_gaps=str(max(len(d["name"]) - 1, 1)),
             fix=e(d["fix"].get("after", "")), slug=re.sub(r"[^a-z0-9]", "", d["name"].lower()) or "startup",
             reveal=e(d["reveal"].replace("\n", " ")),
             reveal_words="<br>".join(" ".join(f'<span class="w">{e(w)}</span>' for w in line.split()) for line in d["reveal"].split("\n")),
             faqs="".join(f'<details class="card"><summary class="title-2">{e(x["q"])}</summary><p>{e(x["a"])}</p></details>' for x in d["faq"]),
             receipt_rows="".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in r.get("rows", [])),
             emblem_row="".join(f'<div class="em{" on" if k == d["emblem"] else ""}"><span class="badge"><svg aria-hidden="true"><use href="#em-{k}"/></svg></span><small>{k}</small></div>' for k in SYMBOLS),
             palette_nav=d["palette_nav"], label=label(d), qr=qr(d["url"]), css=CSS, emblems=EMBLEMS, credit=e(objects.credit(d["object"])),
             phone=screens.phone(d, f'<svg aria-hidden="true"><use href="#em-{d["emblem"]}"/></svg>'))
    s["launch"] = SLOT.sub(lambda m: s.get(m.group(1), ""), LAUNCH)  # the launch posts are a template of their own, filled from the slots above
    return s


def render(template, d, **extra):
    s = {**slots(d), **extra}
    return SLOT.sub(lambda m: s.get(m.group(1), ""), template)  # an unknown slot renders empty rather than stopping a live run


def site(d, layout="label"):
    layout = layout if layout in LAYOUTS else "label"
    credit = "" if layout == "label" else e(objects.credit(d["object"]))  # the startup's photo is not on the label layout, so neither is its credit
    return render(SITE, d, hero_layout=layout, stage=stage(d, layout), seam=cutout("seam"), inertia=INERTIA, credit=credit)


def board(d):
    return render(KIT, d)


preview = board  # the top of the board is the cover: the label, the name and the palette

# The three launch posts side by side, for the canvas's "Launch posts" card: drawn 1250 wide and shown at 0.8, to fill its 1000 by 430 frame.
POSTS = ('<!doctype html><html lang="en" data-palette="{{palette}}"><head><meta charset="utf-8"><title>{{name}} launch posts</title><style>{{css}}\n'
         'body { zoom: .8; background: #17110d; color: var(--paper) } .launch { padding: 28px } .cap { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden }'
         '</style></head><body>{{emblems}}{{launch}}<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bowlby+One&family=Modak&family=Teko:wght@500;600;700&family=Mukta:wght@400;500;600;700&family=DM+Mono:wght@400;500&display=swap"></body></html>')


def posts(d):
    return render(POSTS, d)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sample = json.loads((HERE / "sample_kit.json").read_text(encoding="utf-8"))
    sample.update(name_hi="थाली", emblem="thali", gap="Nobody shows the live mess crowd with bookable slots, for free.",
                  pain="About 18 minutes in line every day. Plenty of us skip lunch twice a week.",
                  steps=[{"title": "Check the meter", "line": "Open Thaali and see the crowd right now."}, {"title": "Book your slot", "line": "Tap a 10 minute window that suits you."},
                         {"title": "Walk in and eat", "line": "Show your slot at the door. No queue."}],
                  screen={"kind": "booking", "place": "Mess 2", "title": "Lunch slots today", "stat": "68%", "stat_pct": "68", "stat_label": "full right now", "chips": ["Today", "Tomorrow", "Sunday"],
                          "action": "Book 1:20", "ping": "Quiet at 1:40. Go now.", "tabs": ["Slots", "Mine", "Me"],
                          "items": [{"name": "1:10 pm", "meta": "Mess 2", "value": "Full", "state": "off"}, {"name": "1:20 pm", "meta": "Mess 2", "value": "12 left", "state": "on"},
                                    {"name": "1:30 pm", "meta": "Mess 2", "value": "30 left"}, {"name": "1:40 pm", "meta": "Mess 2", "value": "38 left"}]},
                  we_say="Pehle slot, phir roti.", we_dont="Optimise your dining workflow.", stickers=["Line mein mat lag", "Pehle slot phir roti", "No queue no tension"])
    sample["receipt"]["rows"] = [["Co-founder", "brief"], ["Researcher", "4 rivals"], ["Designer", "3 brands"], ["Developer", "3 layouts"], ["The Shark", "1 fix"]]
    out = HERE / "out" / "tapri-preview"
    for pal in PALETTES:
        (out / pal).mkdir(parents=True, exist_ok=True)
        nav = '<nav class="pal" aria-label="Palette"><span>Palette</span>' + "".join(f'<a{" class=on" if p == pal else ""} href="../{p}/kit.html">{p}</a>' for p in PALETTES) + "</nav>"
        d = prepare({**sample, "palette": pal, "palette_nav": nav})
        (out / pal / "kit.html").write_text(board(d), encoding="utf-8")
        (out / pal / "posts.html").write_text(posts(d), encoding="utf-8")
        for layout in LAYOUTS:
            (out / pal / f"site-{layout}.html").write_text(site(d, layout), encoding="utf-8")
    # the longest and the shortest content DESIGN.md asks every layout to survive, for looking at in a browser
    long_one = {**sample, "name": "Thaalivala", "name_hi": "थालीवाला", "hero": "Your lunch break is not a line.", "sub": "Dekho mess kitna full hai, ek slot book karo, aur seedha andar jaake garam khana khao aaj.",
                "features": [{"title": f["title"], "line": "Nine words here so the longest feature line fits"} for f in sample["features"]]}
    for folder, d in (("stress", long_one), ("short", {**sample, "name": "Om", "name_hi": "ॐ", "tagline": "Eat.", "hero": "Eat now.", "sub": "Go."})):
        (out / folder).mkdir(exist_ok=True)
        for layout in LAYOUTS:
            (out / folder / f"site-{layout}.html").write_text(site(prepare(d), layout), encoding="utf-8")

    # the checks: every slot the templates name gets filled, hostile text is escaped, and a bare run still draws
    full = slots(prepare(sample)) | {"hero_layout": "", "stage": "", "seam": "", "inertia": "", "credit": ""}
    assert not (set(SLOT.findall(SITE + KIT + LAUNCH + POSTS)) - set(full)), sorted(set(SLOT.findall(SITE + KIT + LAUNCH + POSTS)) - set(full))
    hostile = prepare({**sample, "name": "<b>x", "hero": "<script>alert(1)</script>"})
    assert "<script>alert" not in board(hostile) + site(hostile) + posts(hostile), "audience text must be escaped"
    assert "Thaali" in site(prepare({"name": "Thaali"})) and "Thaali" in board(prepare({"name": "Thaali"}))
    missing = [n for n in OBJECTS.values() if not (ASSETS / f"{n}.webp").exists()]
    assert not missing, f"photo cut-outs missing from {ASSETS}: {missing}"
    # the poster and the shutter draw the startup's own photo, whatever its shape (tall, wide, round from above, a whole auto), and print its credit when it needs one
    for thing in ("bottle", "microphone", "usb", "thali", "auto", "notebooks"):
        d = prepare({**sample, "object": thing})
        for layout in LAYOUTS:
            page = site(d, layout)
            assert (objects.img(thing, f'cut {objects.OBJECTS[thing]["pose"]}') in page) == (layout != "label"), (thing, layout)
            assert (e(objects.credit(thing)) in page) == (layout != "label") or not objects.credit(thing), (thing, layout, "the photo's credit line")
    assert objects.credit("auto") and e(objects.credit("auto")) in board(prepare({**sample, "object": "auto"})), "a CC photo's credit is on the board, whose previews show it"
    # the phone draws for every kind of screen in every palette
    for pal in PALETTES:
        for kind, run in screens.samples().items():
            assert f'<div class="sc sc-{kind}">' in board(prepare({**sample, "palette": pal, "screen": run["screen"]})), (pal, kind)
    # DESIGN.md rule 4: every corner is a token, a calc from tokens, 0, a circle or a pill
    corner = r"(?:0|50%|999px|inherit|var\(--[\w-]+\))"
    literal = [v for v in re.findall(r"border-radius:\s*([^;}]+)", CSS + SITE + KIT + LAUNCH) if not re.fullmatch(rf"{corner}(?: {corner})*|(?:calc|max)\(.*var\(--.+", v.strip())]
    assert not literal, f"corner radii that are not tokens: {literal}"
    # DESIGN.md: reading text passes 4.5:1 on every palette. These are the only pairs the pages set reading text in.
    ratio = screens.ratio  # the same WCAG formula as kit_base.ratio, which this module cannot import
    darker_ray = lambda colour: "#" + bytes(round(v * .87) for v in bytes.fromhex(colour[1:])).hex()  # a sunburst darkens every other ray by 13%
    blocks = CSS.split("*, *::before")[0].split('[data-palette="')  # the default palette, then each named one
    tokens = lambda block: dict(re.findall(r"--([\w-]+): ([^;]+);", block))
    dress = re.findall(r"(--sc-[\w-]+): ([^;]+)", re.search(r"\.sc \{([^}]*)\}", CSS)[1])  # brand.css's --sc-* for the phone, each a token
    for block in blocks:
        c = {**tokens(blocks[0]), **tokens(block)}
        pairs = {"cream on p1": (c["paper"], c["p1"]), "cream on ink": (c["paper"], c["ink"]), "ink on paper": (c["ink"], c["paper"]), "ink on p3": (c["ink"], darker_ray(c["p3"]))}
        faint = {k: round(ratio(*v), 2) for k, v in pairs.items() if ratio(*v) < 4.5}
        assert not faint, f"too faint to read in palette {block[:10]!r}: {faint}"
        # the phone: the first palette dresses it exactly as screens.THEMES["tapri"], and every palette passes the pairs screens.py checks its themes with
        look = {k: re.sub(r"var\(--([\w-]+)\)", lambda m: c[m[1]], v.strip()) for k, v in dress if k != "--sc-fs"}
        assert block is not blocks[0] or look == screens.THEMES["tapri"], {k: v for k, v in look.items() if screens.THEMES["tapri"].get(k) != v}
        dull = [(a, b) for a, b, need in [*((a, b, 4.5) for a, b in (("ink", "bg"), ("ink", "card"), ("dim", "bg"), ("dim", "card"), ("on-accent", "accent"), ("on-hero", "hero"), ("on-tab", "tab"))), ("num", "hero", 3)]
                if ratio(look[f"--sc-{a}"], look[f"--sc-{b}"]) < need]
        assert not dull, f"the phone's text is too faint in palette {block[:10]!r}: {dull}"
    print("wrote", len(list(out.rglob("*.html"))), "files to", out)
