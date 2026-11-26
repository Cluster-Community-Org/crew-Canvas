"""What the template kits built after Tapri share: reading templates, filling slots, the defaults a half-finished run needs,
the slots every page uses, measuring the name, the preview folder and the common checks.

Glass and Minimal are built on this. Tapri came first and keeps its own copy of some of it; Signal builds its pages in Python.
"""
import json
import os
import re
from pathlib import Path

import objects
from kit_tapri import INERTIA, SLOT, e, qr  # noqa: F401  Tapri still owns these four; kits import them from here

HERE = Path(__file__).parent
PAGE_JS = (HERE / "templates" / "page.js").read_text(encoding="utf-8")  # reveals, the pinned row and the follower, inlined into each landing page


def read(kit, *names):
    return [(HERE / "templates" / kit / n).read_text(encoding="utf-8") for n in names]


def fit(text, sizes):
    """Pick a type size for the text length: sizes is [(max_chars, size), ...] and the last size is the floor."""
    return next((s for n, s in sizes if len(text) <= n), sizes[-1][1])


def measure(name, wide, track):
    """The name's width in ems as a hero sets it, and where the brand's object sits on it: the middle of a wide letter about two thirds
    of the way along (a round a or o shows the object off; an l does not), as an offset in ems plus a count of letter gaps
    (a short name's gaps are stretched, so the two are kept apart). `wide` is the face's letter widths, `track` its letter-spacing."""
    w = [wide.get(ch, .6) for ch in name] or [.6]
    last = len(w) - 1
    k = max(range(1, len(w)), key=lambda i: w[i] - .6 * abs(i / last - .68)) if last else 0
    at = sum(w[:k]) + track * k + w[k] / 2
    return sum(w) + track * (len(w) - 1) + .08, at + .04, k


def prepare(d, palettes, symbols, key):
    """Fill in what the pieces need but the agents haven't written, so a half-finished run can still be drawn.
    An unknown palette becomes the kit's first, an unknown symbol its last (the one that fits anything)."""
    d = dict(d)
    d["palette"] = d.get("palette") if d.get("palette") in palettes else next(iter(palettes))
    d["palette_label"] = palettes[d["palette"]]["label"]
    d[key] = d.get(key) if d.get(key) in symbols else list(symbols)[-1]
    d["object"] = objects.choose(d)
    head, _, tail = d.get("tagline", "").partition(", ")
    defaults = {
        "name_hi": "", "tagline": "", "idea": "", "problem": "", "hero": d.get("tagline", ""), "sub": "", "cta": "Join the waitlist",
        "reveal": f"{head},\n{tail}" if tail else d.get("tagline", ""), "pain": d.get("idea", ""), "gap": "", "features": [], "quotes": [], "faq": [], "stats": [],
        "free_tier": "", "price": "", "price_period": "", "paid_includes": "", "price_note": "",
        "risk": "Free to start. No card needed. Leave whenever you like.", "join_line": "Be among the first in. Drop your college email.",
        "screen": {}, "voice": [], "we_say": d.get("tagline", ""), "we_dont": "Leverage synergies at scale.",
        "stickers": [], "instagram": "", "whatsapp": "", "judges": [], "fix": {}, "receipt": {},
        "url": os.environ.get("CREW_QR_URL", "https://example.com/waitlist"), "palette_nav": "",
    }
    for k, v in defaults.items():
        if not d.get(k):
            d[k] = v
    return d


def common(d):
    """The slots every kit's templates use, all escaped. A kit adds its own markup on top."""
    s = {k: e(str(v)) for k, v in d.items() if isinstance(v, (str, int))}
    for i, f in enumerate(d["features"][:3], 1):
        s[f"f{i}_title"], s[f"f{i}_line"] = e(f["title"]), e(f["line"])
    for i, q in enumerate(d["quotes"][:3], 1):
        s[f"q{i}"], s[f"q{i}_who"] = e(q["quote"]), e(q["who"])
    for i, word in enumerate(d["voice"][:3], 1):
        s[f"voice{i}"] = e(word)
    for i, line in enumerate((d["stickers"] + [d["tagline"], d["cta"], "Made on campus"])[:3], 1):
        s[f"sticker{i}"] = e(line)
    for i, j in enumerate(d["judges"][:3], 1):
        s[f"j{i}"], s[f"j{i}_class"], s[f"j{i}_line"] = e(j["verdict"]), "in" if j["verdict"] == "IN" else "out", e(j["line"])
    for key, stat in zip(("now", "goal"), d["stats"]):
        s[f"{key}_num"], s[f"{key}_label"] = e(stat["num"]), e(stat["label"])
    r = d["receipt"]
    s.update(stat_time=e(str(r.get("time", "live"))), stat_tokens=e(str(r.get("tokens", ""))), stat_cost=e(str(r.get("cost", ""))), stat_calls=e(str(r.get("calls", ""))),
             fix=e(d["fix"].get("after", "")), slug=re.sub(r"[^a-z0-9]", "", d["name"].lower()) or "startup",
             reveal_words="<br>".join(" ".join(f'<span class="w">{e(w)}</span>' for w in line.split()) for line in d["reveal"].split("\n")),
             receipt_rows="".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in r.get("rows", [])),
             palette_nav=d["palette_nav"], qr=qr(d["url"]))
    return s


def fill(template, s):
    return SLOT.sub(lambda m: s.get(m.group(1), ""), template)  # an unknown slot renders empty rather than stopping a live run


def sample(kit, key):
    """The sample startup the previews and the checks draw, with the copy a real run's agents would have added."""
    s = json.loads((HERE / "sample_kit.json").read_text(encoding="utf-8"))
    s.update({"name_hi": "थाली", key: next(iter(kit.SYMBOLS)), "gap": "Nobody shows the live mess crowd with bookable slots, for free.",
              "pain": "About 18 minutes in line every day. Plenty of us skip lunch twice a week.", "we_say": "See the crowd. Book the slot. Eat.", "we_dont": "Optimise your dining workflow."})
    s["receipt"]["rows"] = [["Co-founder", "brief"], ["Researcher", "4 rivals"], ["Designer", "3 brands"], ["Developer", "3 layouts"], ["The Shark", "1 fix"]]
    return s


def previews(kit, title, key):
    """Render a kit into out/<title>-preview/ for looking at in a browser: every palette and layout, the longest and the shortest content
    DESIGN.md asks every layout to survive, and one page that links them all. Returns the folder and the sample it drew."""
    s = sample(kit, key)
    out = HERE / "out" / f"{title.lower()}-preview"

    def write(folder, d):
        (out / folder).mkdir(parents=True, exist_ok=True)
        (out / folder / "kit.html").write_text(kit.board(d), encoding="utf-8")
        (out / folder / "posts.html").write_text(kit.posts(d), encoding="utf-8")
        for layout in kit.LAYOUTS:
            (out / folder / f"site-{layout}.html").write_text(kit.site(d, layout), encoding="utf-8")

    for pal, symbol in zip(kit.PALETTES, kit.SYMBOLS):
        nav = '<nav class="pal" aria-label="Palette">' + "".join(f'<a{" class=on" if p == pal else ""} href="../{p}/kit.html">{p}</a>' for p in kit.PALETTES) + "</nav>"
        write(pal, kit.prepare({**s, "palette": pal, key: symbol, "palette_nav": nav}))
    long_one = {**s, "name": "Queuelessy", "hero": "Find your quiet study spot before the rush", "tagline": "Every seat on campus, live, before you walk",
                "sub": "See which rooms are free right now, hold a seat for ten minutes, and get a ping when your usual spot opens.",
                "problem": "The library is always full before exams and nobody knows which rooms are free until they have walked all the way there",
                "features": [{"title": f["title"], "line": "Nine words here so the longest feature line fits"} for f in s["features"]]}
    write("stress", kit.prepare(long_one))
    write("short", kit.prepare({**s, "name": "Ola", "tagline": "Eat.", "hero": "Eat now.", "sub": "Go.", "problem": "long queues", "cta": "Join"}))
    links = "".join(f'<h2>{label}</h2><p><a href="{folder}/kit.html">Brand board</a> · <a href="{folder}/posts.html">Launch posts</a>'
                    + "".join(f' · <a href="{folder}/site-{i}.html">Site, {name.lower()}</a>' for i, name in kit.LAYOUTS.items()) + "</p>"
                    for folder, label in [*((p, kit.PALETTES[p]["label"]) for p in kit.PALETTES), ("stress", "Longest content (a 10-letter name)"), ("short", "Shortest content (a 3-letter name)")])
    (out / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><title>{title} preview</title><body style="font:18px/1.6 system-ui;max-width:680px;margin:48px auto;padding:0 20px">'
                                    f"<h1>{title}: brand kit preview</h1><p>Add <code>?reduce</code> to a site's address to see it still.</p>{links}", encoding="utf-8")
    return out, s


def check(kit, s, styles, templates, extra):
    """The checks every kit passes. `styles` is all its CSS and markup, `templates` everything with {{slots}} in it,
    `extra` the slots site() adds on top of slots()."""
    # every slot the templates name gets filled, hostile text is escaped, and a bare run still draws
    full = kit.slots(kit.prepare(s)) | dict.fromkeys(extra, "")
    assert not (set(SLOT.findall(templates)) - set(full)), sorted(set(SLOT.findall(templates)) - set(full))
    hostile = kit.prepare({**s, "name": "<b>x", "hero": "<script>alert(1)</script>"})
    assert "<script>alert" not in kit.board(hostile) + "".join(kit.site(hostile, x) for x in kit.LAYOUTS) + kit.posts(hostile), "audience text must be escaped"
    assert "Thaali" in kit.site(kit.prepare({"name": "Thaali"})) and "Thaali" in kit.board(kit.prepare({"name": "Thaali"}))
    # DESIGN.md rule 4: every corner is a token, a calc from tokens, 0, a circle or a pill
    corner = r"(?:0|50%|999px|inherit|var\(--[\w-]+\))"
    literal = [v for v in re.findall(r"border-radius:\s*([^;}]+)", styles) if not re.fullmatch(rf"{corner}(?: {corner})*|(?:calc|max)\(.*var\(--.+", v.strip())]
    assert not literal, f"corner radii that are not tokens: {literal}"
    # DESIGN.md rule 6: every gradient is grainy. A background with a gradient in it has the grain in the same declaration.
    smooth = [v[:60] for v in re.findall(r"background(?:-image)?:\s*([^;}]*gradient\([^;}]*)", styles) if "var(--grain)" not in v]
    assert not smooth, f"gradients with no grain: {smooth}"


def lum(colour):
    r, g, b = (v / 3294.6 if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4 for v in bytes.fromhex(colour[1:]))
    return .2126 * r + .7152 * g + .0722 * b


def ratio(a, b):
    """WCAG contrast of two #rrggbb colours. Reading text needs 4.5, giant type and symbols 3."""
    return (max(lum(a), lum(b)) + .05) / (min(lum(a), lum(b)) + .05)


def over(top, alpha, under):
    """A tint laid over a colour, as one colour."""
    return "#" + bytes(round(a * alpha + b * (1 - alpha)) for a, b in zip(bytes.fromhex(top[1:]), bytes.fromhex(under[1:]))).hex()
