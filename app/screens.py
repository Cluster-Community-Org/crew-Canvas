"""Screens: the product's phone screen, in eight layouts.

Every kit drew the same home screen for every startup. This draws eight, picked by d["screen"]["kind"], and takes its whole look from
CSS custom properties, so any kit can dress it as its own.

    from screens import CSS, KINDS, THEMES, phone
    phone(d, symbol)     the whole phone as one HTML string; `symbol` is the kit's own inline SVG for the header (trusted markup, not escaped)
    CSS                  templates/screens.css, for a kit to inline next to its own
    KINDS                kind -> what it suits, for the agent that picks one
    THEMES               kit -> that kit's real colours and faces on the --sc-* properties: the reference for wiring each kit

    python screens.py    draw every kind in every theme into out/screens-preview/index.html, and run the checks

Every value comes from an agent or the audience, so every value is escaped, and nothing a run leaves out can stop the phone being drawn.
"""
import base64
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
CSS = (HERE / "templates" / "screens.css").read_text(encoding="utf-8")
e = html.escape

# What each layout suits. The note tells the agent that writes the screen when each one fits; the last fits anything, and is what an unknown kind becomes.
KINDS = {
    "order": "ordering ahead from a menu: food, printing, laundry, anything with a price and a pickup",
    "finder": "finding what is free right now: rooms, seats, machines, parking",
    "ride": "getting somewhere: a shuttle, a carpool, a route with stops in order",
    "library": "sharing files: notes, past papers, anything rated or downloaded",
    "market": "buying and selling second-hand: books, cycles, gadgets",
    "tracker": "one request moving through steps: a repair, a complaint, a delivery",
    "booking": "booking a time slot: courts, labs, a doctor, a mentor",
    "board": "a feed of events or posts: clubs, notices, or anything that fits nothing else",
}
DEFAULT = "board"

# One icon family: 24 by 24, drawn with a 2px round stroke (the stroke is set in screens.css). One per kind, then the few every layout shares.
ICONS = {
    "order": "M5.5 9h13l1 11.5h-15zM9 9V7.5a3 3 0 0 1 6 0V9",
    "finder": "M6.5 20.5v-16h11v16M3.5 20.5h17M14 12.5v.5",
    "ride": "M5.5 17V6.5a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2V17zM5.5 11.5h13M8 17v2.5M16 17v2.5M8.7 14.3v.2M15.3 14.3v.2",
    "library": "M7 3.5h7l4 4v13H7zM14 3.5v4h4M10 12.5h5M10 16.5h5",
    "market": "M4 4h7.5l8.5 8.5-7.5 7.5L4 11.5zM8.3 8.2v.2",
    "tracker": "M8.5 5h-2v15.5h11V5h-2M9 3.5h6V7H9zM9.3 14l2 2 3.6-4",
    "booking": "M4.5 6h15v14h-15zM4.5 10.5h15M8.5 3.5v4M15.5 3.5v4M9 15.2l2 2 4-4",
    "board": "M4 10v4.5h3l8 4V6l-8 4zM18.5 9.5a4 4 0 0 1 0 5.5",
    "list": "M9 7h10.5M9 12h10.5M9 17h10.5M4.8 7v.1M4.8 12v.1M4.8 17v.1",
    "user": "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4.5 20.5a7.5 7.5 0 0 1 15 0",
    "pin": "M12 21s-6.5-5.4-6.5-10.8a6.5 6.5 0 0 1 13 0C18.500 15.600 12 21 12 21zM12 12.500a2.300 2.300 0 1 0 0-4.600 2.300 2.300 0 0 0 0 4.600z",
    "bell": "M6 16.5V11a6 6 0 0 1 12 0v5.5l1.500 2h-15zM10 20.500a2.100 2.100 0 0 0 4 0",
    "clock": "M12 20.500a8.500 8.500 0 1 0 0-17 8.500 8.500 0 0 0 0 17zM12 7.500V12l3 2",
    "star": "M12 3.800l2.500 5.200 5.700.800-4.100 4 1 5.600-5.100-2.700-5.100 2.700 1-5.600-4.100-4 5.700-.800z",
    "down": "M12 4v11M7.500 11l4.500 4.500 4.500-4.500M5 19.500h14",
    "plus": "M12 5v14M5 12h14",
    "check": "M5 12.500l4.500 4.500L19 7.500",
    "go": "M5 12h14M13 6l6 6-6 6",
}

# Each kit's real palette and faces on this module's properties (its first palette; the others map the same way). A kit sets these on .sc,
# or on anything round it, to dress the phone. Unset ones fall back in screens.css, most of them to another property here.
GRAIN = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' "
         "numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 .14  0 0 0 0 .1  0 0 0 0 .2  0 0 0 1.300 -.5'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E\")")
THEMES = {
    # Signal, yellow line: black signs, white plates, one loud colour, and Express Blue for the small marks and the route.
    "signal": {"--sc-r": "2.3em", "--sc-frame": "#0c0c0c", "--sc-frame-shadow": "0 1.4em 3em rgb(0 0 0 / .26)",
               "--sc-bg": "#f1f0ec", "--sc-ink": "#141414", "--sc-dim": "#696863", "--sc-card": "#ffffff", "--sc-line": "#dad9d3",
               "--sc-accent": "#fccc0a", "--sc-on-accent": "#141414", "--sc-alt": "#0039a6",
               "--sc-hero": "#141414", "--sc-on-hero": "#ffffff", "--sc-num": "#fccc0a", "--sc-tab": "#141414", "--sc-on-tab": "#ffffff",
               "--sc-text": '"Inter Tight", "Helvetica Neue", Helvetica, Arial, sans-serif', "--sc-display-weight": "800", "--sc-track": "-.045em", "--sc-label-track": ".09em"},
    # Tapri, matchbox red: cream paper, fat ink outlines, sindoor red behind haldi-yellow truck lettering, peacock teal for the small marks.
    "tapri": {"--sc-r": "2.4em", "--sc-frame": "#1c1410", "--sc-frame-shadow": ".6em .6em 0 rgb(0 0 0 / .25)",
              "--sc-bg": "#f5e6c4", "--sc-ink": "#1c1410", "--sc-dim": "#594f42", "--sc-card": "#fff8e7", "--sc-line": "#1c1410", "--sc-bw": ".19em",
              "--sc-accent": "#f5b81c", "--sc-on-accent": "#1c1410", "--sc-alt": "#0e7a78",
              "--sc-hero": "#c5231a", "--sc-on-hero": "#f5e6c4", "--sc-num": "#ffdd55", "--sc-num-shadow": ".06em .07em 0 #1c1410",
              "--sc-tab": "#1c1410", "--sc-on-tab": "#f5e6c4", "--sc-pop": ".2em .2em 0 #1c1410", "--sc-pill": ".5em",
              "--sc-display": '"Bowlby One", "Modak", Impact, "Arial Black", sans-serif', "--sc-display-weight": "400", "--sc-display-width": "1.3", "--sc-track": "0em", "--sc-case": "uppercase",
              "--sc-text": '"Mukta", "Hind", "Segoe UI", system-ui, sans-serif', "--sc-label": '"Teko", "Arial Narrow", "Segoe UI", sans-serif', "--sc-label-scale": "1.4"},
    # Glass, sunset: a slab of glass, a pale sheet, soft raised tiles, the grainy field behind the big number, ink for the button.
    "glass": {"--sc-r": "3.2em", "--sc-frame": "rgb(255 255 255 / .4)", "--sc-frame-shadow": "0 2.75em 5em -1.9em rgb(36 26 51 / .58), inset 0 0 0 .07em rgb(255 255 255 / .85)",
              "--sc-bg": "#f3f0f4", "--sc-ink": "#241a33", "--sc-dim": "#5a4d6b", "--sc-card": "#fbfafc", "--sc-line": "rgb(36 26 51 / .14)",
              "--sc-accent": "#c7411a", "--sc-on-accent": "#ffffff", "--sc-btn": "#241a33", "--sc-on-btn": "#f3f0f4",
              "--sc-hero": f"{GRAIN}, radial-gradient(120% 130% at 0% 100%, #a8a6e6, #0000 64%), radial-gradient(110% 120% at 100% 0%, #ff9552, #0000 60%), #ffc7a6",
              "--sc-on-hero": "#241a33", "--sc-tab": "rgb(36 26 51 / .06)",
              "--sc-lift": ".12em .19em .44em rgb(36 26 51 / .2), -.12em -.12em .38em rgb(255 255 255 / .95)",
              "--sc-pop": ".4em .4em 1em rgb(36 26 51 / .16), -.4em -.4em 1em rgb(255 255 255 / .95)",
              "--sc-text": '"Outfit", "Segoe UI", system-ui, sans-serif', "--sc-display-weight": "600", "--sc-label-case": "none", "--sc-label-track": "-.01em", "--sc-label-scale": "1.12"},
    # Minimal, blue: a white sheet, square tiles, hairlines, one blue. Only the phone, the chips and the button are round.
    "minimal": {"--sc-r": "2.8em", "--sc-card-r": "0px", "--sc-frame": "#ffffff", "--sc-frame-shadow": "0 0 0 .125em #1d1d1f",
                "--sc-bg": "#f5f5f7", "--sc-ink": "#1d1d1f", "--sc-dim": "#6e6e73", "--sc-card": "#ffffff", "--sc-line": "#d2d2d7",
                "--sc-accent": "#0071e3", "--sc-on-accent": "#ffffff", "--sc-hero": "#ffffff", "--sc-on-hero": "#1d1d1f", "--sc-tab": "transparent",
                "--sc-text": '"Geist", "Inter", "Segoe UI", system-ui, sans-serif', "--sc-display-weight": "600", "--sc-track": "-.045em", "--sc-label-track": ".1em"},
    # Toon, butter: cream paper, 3px ink outlines, ink straight down under what is lifted, and the palette's three colours: yolk, coral, clover.
    "toon": {"--sc-r": "2.95em", "--sc-frame": "#17141a", "--sc-frame-shadow": "0 .5em 0 #17141a",
             "--sc-bg": "#fff6dc", "--sc-ink": "#17141a", "--sc-dim": "#585350", "--sc-card": "#ffffff", "--sc-line": "#17141a", "--sc-bw": ".19em",
             "--sc-accent": "#f4625f", "--sc-on-accent": "#17141a", "--sc-alt": "#3cc47c", "--sc-hero": "#ffc914", "--sc-on-hero": "#17141a",
             "--sc-tab": "#fff6dc", "--sc-pop": "0 .25em 0 #17141a",
             "--sc-display": '"Titan One", "Segoe UI Black", "Arial Rounded MT Bold", "Arial Black", Impact, sans-serif', "--sc-display-weight": "400", "--sc-display-width": "1.12", "--sc-track": ".01em",
             "--sc-text": '"Rubik", "Segoe UI", system-ui, sans-serif'},
}


def clean(v, limit=60):
    """Any value as one line of safe text: only text and numbers count, whitespace is collapsed, it is cut at `limit`, then escaped."""
    return e(" ".join(str(v).split())[:limit]) if isinstance(v, (str, int, float)) else ""


def fit(text, sizes):
    """Pick a type size for the text length: sizes is [(max_chars, size), ...] and the last size is the floor."""
    return next((s for n, s in sizes if len(text) <= n), sizes[-1][1])


def read(d):
    """The screen's content with every gap filled and every string escaped, so no layout has to check anything.
    No items become the three features, no title the tagline, no stat the first of the page's stats, an unknown kind the default."""
    d = d if isinstance(d, dict) else {}
    s = d["screen"] if isinstance(d.get("screen"), dict) else {}
    dicts = lambda v: [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []
    texts = lambda v, limit: [t for t in (clean(x, limit) for x in v) if t][:3] if isinstance(v, list) else []
    feats, stat = dicts(d.get("features")), (dicts(d.get("stats")) or [{}])[0]
    pct, tabs = re.sub(r"\D", "", clean(s.get("stat_pct")))[:3], texts(s.get("tabs"), 12)
    items = []
    for i in dicts(s.get("items")) or [{"name": f.get("title"), "meta": f.get("line")} for f in feats]:
        name, img = clean(i.get("name"), 40), i.get("img")
        if name or clean(i.get("value")):
            items.append(dict(name=name, meta=clean(i.get("meta"), 48), value=clean(i.get("value"), 10), state=i.get("state") if i.get("state") in ("on", "off") else "",
                              ini=clean(next((ch for ch in str(i.get("name")) if ch.isalnum()), "").upper()) if name else "",
                              img=img if isinstance(img, str) and re.fullmatch(r"data:image/(png|webp|jpeg|gif|avif);base64,[A-Za-z0-9+/=]+", img) else ""))
    return dict(kind=s.get("kind") if isinstance(s.get("kind"), str) and s.get("kind") in KINDS else DEFAULT, name=clean(d.get("name"), 24) or "App",
                place=clean(s.get("place"), 28), title=clean(s.get("title"), 40) or clean(d.get("tagline"), 40),
                stat=clean(s.get("stat"), 12) or clean(stat.get("num"), 12), label=clean(s.get("stat_label"), 64) or clean(stat.get("label"), 64),
                pct=min(100, int(pct)) if pct else None, chips=texts(s.get("chips"), 20), tabs=tabs + ["Home", "Activity", "Me"][len(tabs):],
                action=clean(s.get("action"), 30) or clean(d.get("cta"), 30) or "Join the waitlist", ping=clean(s.get("ping"), 90), items=items[:4])


# ---- pieces more than one layout uses. Everything in `s` is already escaped. ----
ON = ' class="sc-on"'
BIG = [(5, 2.9), (7, 2.5), (9, 2), (12, 1.5)]  # the focal number, sized so the longest still fits its panel in the widest face


def icon(name, cls=""):
    return f'<svg class="sc-i{cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[name]}"/></svg>'


def el(tag, cls, text):
    """An element, or nothing when there is nothing to put in it."""
    return (f'<{tag} class="{cls}">' if cls else f"<{tag}>") + f"{text}</{tag}>" if text else ""


def num(s, sizes=BIG):
    return f'<b class="sc-n" style="--_sc-sz:{fit(s["stat"], sizes)}em">{s["stat"]}</b>' if s["stat"] else ""


def state(cls, i):
    return f'{cls} sc-{i["state"]}' if i["state"] else cls


def price(i):
    """A price that is gone is struck through; a word like "Sold out" already says so, and struck through it would read the other way."""
    return f'<s>{i["value"]}</s>' if i["state"] == "off" and re.search(r"\d", i["value"]) else i["value"]


def tx(i):
    return f'<div class="sc-tx"><b>{i["name"]}</b>{el("span", "", i["meta"])}</div>'


def pic(i):
    """The item's small picture: its photo cut-out when it has one, else its initial on a tile."""
    return f'<img src="{e(i["img"])}" alt="">' if i["img"] else i["ini"]


def chips(s, cls="sc-chips"):
    return f'<div class="{cls}">' + "".join(f'<span{ON if n == 0 else ""}>{c}</span>' for n, c in enumerate(s["chips"])) + "</div>" if s["chips"] else ""


def flow(s, main):
    """The list or grid, then the ping, in the box that lets the ping drop out of sight when the list needs the room."""
    return f'<div class="sc-flow">{main}{el("div", "sc-ping", s["ping"] and icon("bell") + el("span", "", s["ping"]))}</div>'


def rows(cls, body, per=1):
    """Items in a list or grid, which needs to know how many rows it has (`per` items to a row) to keep each a comfortable height."""
    return f'<div class="{cls}" style="--_sc-rows:{-(-len(body) // per)}">{"".join(body)}</div>'


def lead(s):
    """The item a layout makes most of (the one marked on, else the first), and the rest in order."""
    top = next((i for i in s["items"] if i["state"] == "on"), s["items"][0] if s["items"] else None)
    return top, [i for i in s["items"] if i is not top]


# ---- the eight layouts ----
def order(s):
    arc = (f'<svg class="sc-arc" viewBox="0 0 36 36" aria-hidden="true"><circle cx="18" cy="18" r="16"/><circle cx="18" cy="18" r="16" pathLength="100" stroke-dasharray="{s["pct"]} 100"/></svg>'
           if s["pct"] is not None else "")
    menu = [f'<div class="{state("sc-row", i)}"><span class="sc-pic">{pic(i)}</span>{tx(i)}{el("b", "sc-v", price(i))}<i class="sc-add">{icon("check" if i["state"] == "on" else "plus")}</i></div>'
            for i in s["items"]]
    return (f'<div class="sc-hero"><div>{el("span", "sc-k", s["title"])}{num(s, [(5, 2.6), (7, 2.1), (12, 1.4)])}{el("span", "sc-cap", s["label"])}</div><span class="sc-dial">{arc}{icon("order")}</span></div>'
            f'{chips(s)}{flow(s, rows("sc-list", menu))}')


def finder(s):
    cells = "".join('<i class="sc-f"></i>' if n < round(s["pct"] * .12) else "<i></i>" for n in range(12)) if s["pct"] is not None else ""
    places = [f'<div class="{state("sc-row", i)}"><i class="sc-led"></i>{tx(i)}{el("span", "sc-till", i["value"])}</div>' for i in s["items"]]
    return (f'<div class="sc-count">{num(s, [(2, 3.6), (4, 2.9), (7, 2.2), (12, 1.4)])}<div>{el("span", "sc-k", s["title"])}{el("span", "sc-cap", s["label"])}</div>{el("div", "sc-cells", cells)}</div>'
            f'{chips(s)}{flow(s, rows("sc-list sc-group", places))}')


def ride(s):
    track = f'<div class="sc-track" style="--_sc-p:{s["pct"]}"><i></i><b>{icon("ride")}</b></div>' if s["pct"] is not None else ""
    stops = [f'<div class="{state("sc-stop", i)}"><b class="sc-v">{i["value"]}</b><i class="sc-node">{icon("ride") if i["state"] == "on" else ""}</i>{tx(i)}</div>' for i in s["items"]]
    return f'<div class="sc-hero">{el("span", "sc-k", s["title"])}{num(s)}{el("span", "sc-cap", s["label"])}{track}</div>{chips(s)}{flow(s, rows("sc-route", stops))}'


def library(s):
    top, rest = lead(s)
    mark = lambda v: icon("star", " sc-star") if re.fullmatch(r"[0-5](\.\d)?(/5)?", v) else icon("down") if re.fullmatch(r"[\d.,]+[kKmM]?", v) else ""  # a rating, a count, or a word
    rate = lambda i: el("span", "sc-rate", i["value"] and mark(i["value"]) + i["value"])
    feat = (f'<div class="{state("sc-feat", top)}"><div class="sc-doc"><b>{top["ini"]}</b><i></i><i></i><i></i></div><div class="sc-tx">{el("span", "sc-k", top["meta"])}<b>{top["name"]}</b>{rate(top)}</div></div>'
            if top else "")
    shelf = [f'<div class="{state("sc-row", i)}"><span class="sc-file">{icon("library")}</span>{tx(i)}{rate(i)}</div>' for i in rest]
    return (f'<div class="sc-head">{el("b", "sc-t", s["title"])}<div class="sc-stat">{num(s, [(4, 1.8), (7, 1.4), (12, 1)])}{el("span", "sc-cap", s["label"])}</div></div>'
            f'{chips(s)}{feat}{flow(s, rows("sc-list sc-group", shelf))}')


def market(s):
    tiles = [f'<div class="{state("sc-tile", i)}"><div class="sc-shot">{pic(i)}{el("b", "sc-v", price(i))}</div><b>{i["name"]}</b>{el("span", "", i["meta"])}</div>' for i in s["items"]]
    return (f'<div class="sc-head">{el("b", "sc-t", s["title"])}<div class="sc-inline">{el("b", "sc-n", s["stat"])}{el("span", "sc-cap", s["label"])}</div></div>'
            f'{chips(s)}{flow(s, rows("sc-grid", tiles, 2))}')


def tracker(s):
    now = next((n for n, i in enumerate(s["items"]) if i["state"] == "on"), None)
    done = now + 1 if now is not None else sum(i["state"] != "off" for i in s["items"])  # steps reached: up to the current one, else every one not dimmed
    segs = "".join('<i class="sc-f"></i>' if n < done else "<i></i>" for n in range(len(s["items"])))
    steps = [f'<div class="{state("sc-step", i)}"><i class="sc-dot">{"" if i["state"] else icon("check")}</i>{tx(i)}{el("b", "sc-v", i["value"])}</div>' for i in s["items"]]
    clock = num(s, [(4, 2.4), (7, 1.9), (12, 1.3)]) + el("span", "sc-cap", s["label"])
    return f'<div class="sc-hero">{el("b", "sc-t", s["title"])}{el("div", "sc-clock", clock)}{el("div", "sc-segs", segs)}</div>{chips(s)}{flow(s, rows("sc-steps", steps))}'


def board(s):
    top, rest = lead(s)
    post = (f'<div class="{state("sc-post", top)}">{el("span", "sc-k", top["meta"])}<b>{top["name"]}</b>{el("span", "sc-when", top["value"] and icon("clock") + top["value"])}{icon("board")}</div>'
            if top else "")
    feed = []
    for n, i in enumerate(rest, 2):  # the date tile splits "Sat 7 pm" into a small day over a big time; "5 min" or "Over" stays whole; no value numbers the post
        day, _, time = i["value"].partition(" ")
        day, time = (day, time) if time and day.isalpha() else ("", i["value"] or f"{n:02d}")
        feed.append(f'<div class="{state("sc-row", i)}"><div class="sc-date">{el("span", "", day)}<b style="--_sc-sz:{fit(time, [(3, .9), (5, .74), (7, .6), (0, .5)])}em">{time}</b></div>{tx(i)}</div>')
    return (f'<div class="sc-head">{el("div", "sc-big", num(s, [(2, 1.7), (4, 1.2), (7, .95), (12, .7)]))}<div>{el("b", "sc-t", s["title"])}{el("span", "sc-cap", s["label"])}</div></div>'
            f'{chips(s)}{post}{flow(s, rows("sc-list sc-feed", feed))}')


def booking(s):
    slots = [f'<div class="{state("sc-slot", i)}"><b>{i["name"]}</b>{el("span", "", i["meta"])}{el("span", "sc-v", i["value"])}{icon("check") if i["state"] == "on" else ""}</div>' for i in s["items"]]
    return f'<div class="sc-hero">{el("span", "sc-k", s["title"])}{num(s)}{el("span", "sc-cap", s["label"])}{chips(s, "sc-seg")}</div>{flow(s, rows("sc-grid", slots, 2))}'


def empty(s):
    """Nothing to show yet: the kind's mark, and the title if there is one."""
    return f'<div class="sc-empty">{icon(s["kind"])}{el("b", "sc-t", s["title"])}</div>'


LAYOUTS = dict(order=order, finder=finder, ride=ride, library=library, market=market, tracker=tracker, booking=booking, board=board)


def phone(d, symbol=""):
    """The product's home screen as one HTML string: the device, a status bar, the brand in the header, the body for d["screen"]["kind"],
    the one primary action and the tab bar. `symbol` is the kit's own markup for the brand's symbol; without one the name's initial stands in."""
    s = read(d)
    tabs = "".join(f'<span{ON if n == 0 else ""}>{icon(k)}<b>{t}</b></span>' for n, (k, t) in enumerate(zip((s["kind"], "list", "user"), s["tabs"])))
    return (f'<div class="sc sc-{s["kind"]}"><div class="sc-scr"><div class="sc-bar"><span>1:05</span><span>5G</span></div>'
            f'<div class="sc-hd"><span class="sc-sym">{symbol or f"""<b class="sc-ini">{s["name"][:1].upper()}</b>"""}</span>'
            f'<b class="sc-nm" style="--_sc-sz:{fit(s["name"], [(8, 1.2), (11, 1.05), (0, .9)])}em">{s["name"]}</b>{el("span", "sc-pl", s["place"] and icon("pin") + el("span", "", s["place"]))}</div>'
            f'<div class="sc-body">{(LAYOUTS[s["kind"]] if s["items"] or s["stat"] else empty)(s)}</div>'
            f'<div class="sc-act"><b>{s["action"]}</b>{icon("go")}</div><div class="sc-tabs">{tabs}</div></div></div>')


# ---- the preview and the checks: python screens.py ----
def samples():
    """One believable campus startup per kind. A few dishes and one listing carry a photo cut-out from assets/ when it is on disk, to show the picture slot."""
    photo = lambda name: (lambda f: "data:image/webp;base64," + base64.b64encode(f.read_bytes()).decode() if f.exists() else "")(HERE / "assets" / f"{name}.webp")
    item = lambda name, meta, value, state="", img="": dict(name=name, meta=meta, value=value, state=state, img=img)
    return {
        "order": dict(name="Tiffin", screen=dict(
            kind="order", place="Main canteen", title="Order ahead today", stat="8 min", stat_label="pickup wait right now", stat_pct="35",
            chips=["Snacks", "Meals", "Chai"], tabs=["Menu", "Orders", "Me"], action="Place my order", ping="Your samosas are being packed right now.",
            items=[item("Samosa plate", "Two pieces, green chutney", "₹20", "on", photo("tapri/samosas")), item("Cutting chai", "Adrak, less sugar", "₹10", "", photo("tapri/cutting-glass")),
                   item("Veg thali", "Dal, sabzi, rice, two rotis", "₹80"), item("Cold coffee", "Back at 4 pm", "₹40", "off")])),
        "finder": dict(name="Khaali", screen=dict(
            kind="finder", place="Block C", title="Free rooms now", stat="7", stat_label="rooms free this hour", stat_pct="58",
            chips=["All blocks", "Quiet", "Has AC"], tabs=["Rooms", "Saved", "Me"], action="Hold this room", ping="C-204 frees up in ten minutes.",
            items=[item("C-301", "Floor 3, 60 seats", "3:30 pm", "on"), item("Seminar hall 2", "Block A, 120 seats", "5:00 pm"),
                   item("Lab 4", "Block D, 30 seats", "2:15 pm"), item("C-204", "Floor 2, 45 seats", "Taken", "off")])),
        "ride": dict(name="Sawari", screen=dict(
            kind="ride", place="Gate 2", title="Morning shuttle", stat="6 min", stat_label="to the next shuttle", stat_pct="70",
            chips=["To campus", "To metro", "Late"], tabs=["Rides", "Pass", "Me"], action="Save my seat", ping="Your shuttle just left Pari Chowk.",
            items=[item("Pari Chowk", "Metro gate 1", "8:10", "off"), item("Alpha 1", "Near the market", "8:18", "on"),
                   item("Knowledge Park 2", "Opposite the bank", "8:26"), item("Campus Gate 2", "Main entrance", "8:34")])),
        "library": dict(name="Parcha", screen=dict(
            kind="library", place="CSE, sem 3", title="Top notes this week", stat="248", stat_label="files shared this week",
            chips=["DSA", "Maths 3", "OS"], tabs=["Notes", "Upload", "Me"], action="Share your notes", ping="Riya rated your DBMS notes five stars.",
            items=[item("DSA unit 3 notes", "Data structures, by Aman", "4.8", "on"), item("Maths 3 formula sheet", "Maths, by Sneha", "4.6"),
                   item("OS previous year paper", "Operating systems, by Kabir", "1.2k"), item("DBMS lab file", "DBMS, by Riya", "4.9")])),
        "market": dict(name="Dobara", screen=dict(
            kind="market", place="North hostels", title="Fresh this week", stat="34", stat_label="new listings today",
            chips=["Books", "Cycles", "Gadgets"], tabs=["Browse", "Sell", "Chats"], action="Sell something", ping="Kabir offered ₹300 for your drafter.",
            items=[item("HC Verma, both volumes", "Good, Hostel 2", "₹300", "on"), item("Scientific calculator", "Like new, Hostel 4", "₹450", "", photo("topics/market/calculator")),
                   item("Drafter and sheets", "Used once, Hostel 7", "₹250"), item("Lab coat, size M", "Sold, Hostel 1", "₹150", "off")])),
        "tracker": dict(name="Theek", screen=dict(
            kind="tracker", place="Room B-204", title="Fan not working", stat="2h 10m", stat_label="since you reported it", stat_pct="60",
            chips=["Electric", "Plumbing", "Wifi"], tabs=["Track", "New", "Me"], action="Nudge the warden", ping="Ramesh is two blocks away now.",
            items=[item("Reported", "By you, Room B-204", "9:12"), item("Assigned", "Ramesh, hostel electrician", "9:40"),
                   item("On the way", "Reaching B block", "11:20", "on"), item("Fixed", "You confirm it works", "", "off")])),
        "booking": dict(name="Baari", screen=dict(
            kind="booking", place="Sports complex", title="Badminton court 2", stat="5:30", stat_label="is the next free slot", stat_pct="75",
            chips=["Today", "Tomorrow", "Saturday"], tabs=["Book", "Mine", "Me"], action="Book this slot", ping="Aman joined your 5:30 game.",
            items=[item("4:30 pm", "Court 2, doubles", "Full", "off"), item("5:30 pm", "Court 2, doubles", "2 left", "on"),
                   item("6:30 pm", "Court 1, singles", "1 left"), item("7:30 pm", "Court 2, doubles", "4 left")])),
        "board": dict(name="Mela", screen=dict(
            kind="board", place="Main campus", title="On this week", stat="12", stat_label="events this week",
            chips=["Today", "Clubs", "Free food"], tabs=["Feed", "Going", "Me"], action="Post an event", ping="Hack night starts in two hours.",
            items=[item("Hack night", "Coding club, Lab 3", "Fri 6 pm", "on"), item("Open mic", "Drama society, amphitheatre", "Sat 7 pm"),
                   item("Robowars trials", "Robotics club, workshop", "Sun 10 am"), item("Photo walk", "Lens club, Gate 1", "Mon 6 am")])),
    }


# The longest content the agents are allowed to write, and what a run that wrote no screen at all still has.
LONG = dict(place="Girls hostel block", title="Everything open around campus", stat="₹12,480", stat_label="saved by students across campus today", stat_pct="100",
            chips=["Vegetarian only", "Under fifty", "Open late"], tabs=["Marketplace", "Notifications", "Settings"], action="Reserve everything now",
            ping="Raghavendra just confirmed your request for tomorrow morning's slot.",
            items=[dict(name="Extra large paneer paratha", meta="With butter, curd, pickle, salad", value="₹1250.50", state=st) for st in ("on", "", "off", "")])
BARE = dict(name="Thaali", cta="Join the waitlist", stats=[dict(num="18 min", label="average wait in the mess line today")],
            features=[dict(title="Live crowd meter", line="Tap-in count, no cameras"), dict(title="Book a 10-min slot", line="Mess staff see every booking live"),
                      dict(title="Quiet-time pings", line="We tell you when it empties")])
HOSTILE = '<script>alert(1)</script>"\' onerror="alert(1)'
# For the preview only: what each brand stands the phone on, and a stand-in for its symbol (a kit passes its own).
STAGE = {"signal": "#fccc0a", "tapri": "#0e7a78", "minimal": "#ffffff", "toon": "#ece58c",
         "glass": f"{GRAIN}, radial-gradient(90% 80% at 0% 0%, #a8a6e6, #0000 70%), radial-gradient(90% 90% at 100% 100%, #ff9552, #0000 70%), #ffc7a6"}
MARK = {
    "signal": '<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="50" fill="#fccc0a"/><path d="M33 67 65 35M40 33h27v27" fill="none" stroke="#141414" stroke-width="12" stroke-linecap="square"/></svg>',
    "tapri": ('<svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="47" fill="none" stroke="#c5231a" stroke-width="18" stroke-dasharray="9.23 9.23"/><circle cx="60" cy="60" r="33" fill="#f5b81c" stroke="#1c1410" stroke-width="4"/>'
              '<path d="M44 56q6-7 12 0M64 56q6-7 12 0M47 68q13 12 26 0" fill="none" stroke="#1c1410" stroke-width="4" stroke-linecap="round"/></svg>'),
    "glass": '<svg viewBox="0 0 100 100"><rect width="100" height="100" rx="28" fill="#c7411a"/><circle cx="26" cy="20" r="34" fill="#ff9552" opacity=".55"/><path d="M50 24C50 24 33 43 33 54a17 17 0 0 0 34 0C67 43 50 24 50 24Z" fill="#fff"/></svg>',
    "minimal": '<svg viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#0071e3"/><circle cx="50" cy="50" r="23" fill="#fff"/></svg>',
    "toon": ('<svg viewBox="38 26 164 164"><path d="M120 42L134.2 58.9L155 51.4L158.9 73.1L180.6 77L173.1 97.8L190 112L173.1 126.2L180.6 147L158.9 150.9L155 172.6L134.2 165.1L120 182L105.8 165.1L85 172.6L81.1 150.9L59.4 147L66.9 126.2L50 112L66.9 97.8L59.4 77L81.1 73.1L85 51.4L105.8 58.9Z" fill="#ffc914" stroke="#17141a" stroke-width="6" stroke-linejoin="round"/>'
             '<g fill="#fff" stroke="#17141a" stroke-width="4"><ellipse cx="108" cy="98" rx="11.5" ry="17"/><ellipse cx="132" cy="98" rx="11.5" ry="17"/></g><g fill="#17141a"><ellipse cx="111" cy="103" rx="6.5" ry="10"/><ellipse cx="135" cy="103" rx="6.5" ry="10"/><path d="M100 124C106 146 134 146 140 124C128 129 112 129 100 124Z"/></g></svg>'),
}
FONTS = ("family=Inter+Tight:wght@400;500;600;700;800&family=Bowlby+One&family=Teko:wght@500;600;700&family=Mukta:wght@400;500;600;700"
         "&family=Outfit:wght@300..800&family=Geist:wght@300..800&family=Titan+One&family=Rubik:wght@400..700")
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Screens preview</title><style>
%s
body { margin: 0; padding: 40px 32px 80px; background: #e8e7e3; color: #18181b; font: 15px/1.5 system-ui, "Segoe UI", sans-serif }
h1 { margin: 0 0 4px; font-size: 28px } h2 { margin: 56px 0 2px; font-size: 20px } p { margin: 0 0 16px; max-width: 70ch; color: #55555a }
.pv-row { display: flex; flex-wrap: wrap; gap: 16px }
.pv-cell { display: grid; justify-items: center; gap: 14px; margin: 0; padding: 30px 28px 14px; border-radius: 18px }
.pv-cell figcaption { padding: 2px 10px; border-radius: 999px; background: #18181b; color: #fff; font-size: 12px }
</style></head><body><h1>Screens: eight layouts, five brands</h1><p>Written by <code>python screens.py</code>. Each phone is screens.phone(d, symbol), dressed only by the --sc-* properties in screens.THEMES.</p>
%s<link rel="stylesheet" href="https://fonts.googleapis.com/css2?%s&display=swap"></body></html>"""


def runs():
    """The canned runs' screens with each run's first name, as a canned run hands them to the page."""
    for f in sorted((HERE / "samples").glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        yield f.stem, dict(name=r["namer"]["options"][0]["name"], screen={**r["screens"]["screens"][0], "tabs": r["screens"]["tabs"]})


def cell(theme, d, note="", size=""):
    """One phone on its brand's ground. The theme goes on the figure round the phone, which is how a kit can set it too."""
    look = ";".join(f"{k}:{v}" for k, v in THEMES[theme].items()) + (f";--sc-fs:{size}" if size else "")
    return f'<figure class="pv-cell" style="{e(f"background:{STAGE[theme]};{look}")}">{phone(d, MARK[theme])}<figcaption>{e(note or theme)}</figcaption></figure>'


def preview():
    """Every kind in every theme, then the worst cases, as one page."""
    s, themes = samples(), list(THEMES)
    section = lambda ident, title, note, cells: f'<section id="{ident}"><h2>{title}</h2><p>{note}</p><div class="pv-row">{"".join(cells)}</div></section>'
    turn = lambda n: themes[n % len(themes)]
    parts = [section(f"k-{k}", k, KINDS[k], [cell(t, s[k]) for t in themes]) for k in KINDS]
    parts.append(section("long", "Longest allowed content", "Every field at its limit, and a 10-letter name.",
                         [cell(turn(n), dict(name="Queuelessy", screen={**LONG, "kind": k}), f"{k}, {turn(n)}") for n, k in enumerate(KINDS)]))
    broken = [("no screen: the stat and the three features", BARE), ("nothing at all", {}), ("unknown kind", {**s["ride"], "screen": {**s["ride"]["screen"], "kind": "teleport"}}),
              ("two items, no chips, no ping", dict(name="Baari", screen=dict(kind="booking", stat="5:30", items=s["booking"]["screen"]["items"][1:3]))),
              ("one item", dict(name="Tiffin", screen=dict(kind="order", title="Order ahead", items=s["order"]["screen"]["items"][:1]))),
              ("a script in every field", dict(name=HOSTILE, screen={k: [HOSTILE] * 3 if k in ("chips", "tabs") else [dict.fromkeys(("name", "meta", "value", "state", "img"), HOSTILE)] * 4 if k == "items"
                                                                 else "market" if k == "kind" else HOSTILE for k in s["market"]["screen"]}))]
    parts.append(section("broken", "Missing and broken input", "What a half-finished or hostile run still draws.", [cell(turn(n), d, f"{note}, {turn(n)}") for n, (note, d) in enumerate(broken)]))
    parts.append(section("runs", "From the canned runs", "Each screen as an agent wrote it in samples/*.json, with that run's chosen name.",
                         [cell(turn(n), d, f"{stem}, {turn(n)}") for n, (stem, d) in enumerate(runs())]))
    parts.append(section("small", "At 260px wide", "The same phones at the smallest size the pages show them: --sc-fs: 14.44px.",
                         [cell(turn(n + 2), s[k], f"{k}, {turn(n + 2)}", "14.44px") for n, k in enumerate(KINDS)]))
    return PAGE % (CSS, "".join(parts), FONTS)


def ratio(a, b):
    """WCAG contrast of two #rrggbb colours."""
    lum = lambda c: sum(w * (v / 3294.6 if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4) for w, v in zip((.2126, .7152, .0722), bytes.fromhex(c[1:])))
    return (max(lum(a), lum(b)) + .05) / (min(lum(a), lum(b)) + .05)


def check():
    """What must hold for the phone to be safe on stage and for a kit to adopt it. Prints one line per check."""
    s = samples()
    ok = lambda line: print("ok  " + line)

    for theme in THEMES:
        for kind, d in s.items():
            out = cell(theme, d)
            assert f'<div class="sc sc-{kind}">' in out and all(e(i["name"]) in out for i in d["screen"]["items"]) and e(d["screen"]["action"]) in out, (kind, theme)
    assert set(LAYOUTS) == set(KINDS) == set(s) and DEFAULT in KINDS
    ok(f"every kind renders in every theme: {len(KINDS)} kinds, {len(THEMES)} themes, {len(KINDS) * len(THEMES)} phones")

    poison = lambda v: {k: poison(x) for k, x in v.items()} if isinstance(v, dict) else [poison(x) for x in v] if isinstance(v, list) else HOSTILE
    for kind, d in s.items():
        bad = poison(d)
        for d in (bad, {**bad, "screen": {**bad["screen"], "kind": kind}}, {**bad, "screen": {**bad["screen"], "kind": kind, "items": [{**i, "img": 'data:image/png;base64,AAAA" onerror="alert(1)'} for i in bad["screen"]["items"]]}}):
            out = phone(d)
            assert "<script" not in out and 'onerror="' not in out and "<img" not in out, kind
    ok("a <script> in any field comes out escaped, and a picture that is not a plain data: image is dropped")

    junk = [None, {}, [], "x", 7, {"screen": None}, {"screen": []}, {"screen": {"kind": "nope"}}, {"screen": {"kind": ["x"]}}, {"name": None, "features": "x", "stats": [None]},
            {"screen": {"kind": "ride", "items": "x", "chips": 5, "tabs": None, "stat_pct": "lots"}}, {"screen": {"kind": "tracker", "items": []}}, BARE,
            {"screen": {"kind": "market", "items": [None, 3, {}, {"name": None}, {"name": "A" * 5000, "state": [], "img": 5, "value": {}}]}},
            *({"name": "x" * 400, "screen": {**LONG, "kind": k, "stat": "9" * 80, "stat_pct": "999999", "items": LONG["items"] * 5}} for k in KINDS),
            *({"screen": {"kind": k}} for k in KINDS), *({"screen": {"kind": k, "items": LONG["items"][:1]}} for k in KINDS)]
    for d in junk:
        out = phone(d)
        assert out.startswith('<div class="sc sc-') and all(out.count(f"<{t}") == out.count(f"</{t}>") for t in ("div", "span", "svg")), d
    assert 'class="sc sc-board"' in phone({"screen": {"kind": "nope"}}) and all(e(f["title"]) in phone(BARE) for f in BARE["features"]) and "18 min" in phone(BARE)
    ok(f"empty, unknown, mistyped and over-long input still draws: {len(junk)} cases, and no screen falls back to the stat and the features")

    # no colour outside the fallbacks: any declaration that names one must be a --_sc-* alias reading a --sc-* property
    colour = r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch)\(|\b(?:white|black|red|blue|green|gr[ae]y|silver|yellow|orange)\b"
    plain = re.sub(r"/\*.*?\*/", "", CSS, flags=re.S)
    loose = [f"{k}: {v.strip()}" for k, v in re.findall(r"([\w-]+)\s*:\s*([^;{}]+)", plain) if re.search(colour, v) and not (k.startswith("--_sc-") and re.match(r"\s*var\(--sc-[\w-]+,", v))]
    assert not loose, loose
    assert not re.search(r"gradient\(|url\(|@import|animation|transition", plain), "no gradient, image, import or motion in screens.css"
    ok("no colour outside the --sc-* fallbacks, and no gradient, image or motion")

    # DESIGN.md rule 4: every corner is a token, a pill or a circle, and each nested token is its outer radius minus the padding between them
    token = r"(?:0|50%|999px|var\(--_sc-(?:r|r1|r2|r3|pill)\)|max\(0px, calc\(var\(--_sc-pill\) - \.2em\)\))"
    odd = [v for v in re.findall(r"border-radius:\s*([^;}]+)", plain) if not re.fullmatch(token, v.strip())]
    assert not odd, odd
    for rule in ("--_sc-r1: max(0px, calc(var(--_sc-r) - var(--_sc-pad)))", "max(0px, calc(var(--_sc-r1) - var(--_sc-gut)))", "--_sc-r3: max(0px, calc(var(--_sc-r2) - var(--_sc-bw) - var(--_sc-cp)))",
                 "padding: var(--_sc-pad); border-radius: var(--_sc-r)", "var(--_sc-gut) var(--_sc-gut); border-radius: var(--_sc-r1)", "padding: .2em; border-radius: var(--_sc-pill)"):
        assert rule in plain, rule
    held = re.findall(r"^\.sc-(?:row|feat|tile) \{[^}]*", plain, re.M)  # the base rules; a grouped or feed row has no corner, so its own padding is free
    assert len(held) == 3 and all("padding: var(--_sc-cp)" in rule for rule in held), held  # what holds a nested corner is padded by the amount the corner subtracts
    ok(f"the corner rule holds: {len(re.findall('border-radius', plain))} radii, all tokens, and the three nested ones are outer minus padding")

    # one font-size scales everything: nothing is in px but zero, a pill and the base size
    sizes = re.findall(r"([\d.]+)px", plain)
    assert set(sizes) <= {"0", "999", "16"} and sizes.count("16") == 1, sizes
    names = set(re.findall(r"\.([a-zA-Z_][\w-]*)", re.sub(r"\{[^}]*\}", "{}", plain))) | set(re.findall(r'class="([^"]*)"', "".join(phone(d) for d in s.values()))) - {""}
    assert all(c == "sc" or c.startswith("sc-") for n in names for c in n.split()), sorted(names)
    ok("everything is sized in em off one font-size, and every class starts with sc-")

    knobs = set(re.findall(r"var\((--sc-[\w-]+)", plain))
    pairs = [("--sc-ink", "--sc-bg", 4.5), ("--sc-ink", "--sc-card", 4.5), ("--sc-dim", "--sc-bg", 4.5), ("--sc-dim", "--sc-card", 4.5), ("--sc-on-accent", "--sc-accent", 4.5),
             ("--sc-on-hero", "--sc-hero", 4.5), ("--sc-num", "--sc-hero", 3), ("--sc-on-btn", "--sc-btn", 4.5), ("--sc-on-tab", "--sc-tab", 4.5)]
    for name, t in THEMES.items():
        assert set(t) <= knobs, (name, set(t) - knobs)
        t = {"--sc-alt": t["--sc-accent"], "--sc-hero": t["--sc-ink"], "--sc-on-hero": t["--sc-bg"], "--sc-btn": t["--sc-accent"], "--sc-on-btn": t["--sc-on-accent"], "--sc-tab": t["--sc-card"], "--sc-on-tab": t["--sc-ink"], **t}
        t.setdefault("--sc-num", t["--sc-on-hero"])
        low = [(a, b, round(ratio(t[a], t[b]), 2)) for a, b, need in pairs if re.fullmatch(r"#[0-9a-f]{6}", t[a]) and re.fullmatch(r"#[0-9a-f]{6}", t[b]) and ratio(t[a], t[b]) < need]
        assert not low, (name, low)
    ok(f"every theme sets only properties screens.css reads ({len(knobs)} of them), and its text pairs pass 4.5:1")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = HERE / "out" / "screens-preview"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(preview(), encoding="utf-8")
    print(f"wrote {out / 'index.html'}")
    check()
