"""The clickable prototype: the app's three screens, in the brand Kurian picked, at an address any phone in the room can open.

    strip(d)            the three phones side by side, plain (no brand yet), as one static page for the Product agent's "Screens" card
    link(d, kit_name)   the public address of the clickable app; the QR code points here, and the address carries the whole app
    card(d, kit, url)   the canvas card: a big QR code, "Scan to try it" and the three phones in the brand, as one static page
    html(d, kit)        the clickable app as one self-contained page, which also works offline as a saved file
    serve(query)        (status, html) for GET /proto?<query>: the page `link` points at

    python proto.py     run the checks and print each canned run's address length and QR size

The address. The hosted copy keeps nothing between requests, so the address is the app. The payload is each screen's text exactly as
screens.read() draws it, one field a line in a fixed order, deflated against a fixed dictionary of the words these screens use, behind a
version byte, then written as one big decimal number: a QR code packs digits at 3.3 bits each and any other character at 8, so digits
make the smallest code for the bytes (SMART Health Cards do the same). Change SCREEN or WORDS and bump VERSION: links already out
then get the friendly 400, never the wrong app.
"""
import html as _html
import os
import re
import sys
import zlib

import screens
from kit_base import qr

PUBLIC = "https://crew-canvas.vercel.app"
VERSION = 1
SCREEN = ("kind", "place", "title", "stat", "stat_label", "stat_pct", "chip", "chip", "chip", "action", "ping") + ("name", "meta", "value", "state") * 4
HEAD = 7  # kit, palette, symbol, name, three tabs
# Deflate's preset dictionary: what these fields say again and again. The most common go last, where they are cheapest to point at.
WORDS = "\n".join([
    "signal tapri glass minimal toon yellow orange red matchbox kadak dhaba gulabi sunset frost tide dusk blue ember pine noir butter grape gum mint",
    "bullet arrow interchange loop queue thali chai kettle lantern lotus sun drop lens spark pair wave prism dot ring half arc bar square sunny daisy cuppa globo bulby twinkle",
    "Reported Assigned Picked up Delivered Confirmed Pending Cancelled Fixed Resolved Lost Found Claimed Returned Approved Signed Submitted",
    "Rooms Rides Pass Notes Upload Chats Mine Going Search Alerts Orders Menu Track Bookings Sell Browse Feed Saved Profile History Report Post",
    "Today Tomorrow Weekend Nearby Quiet Urgent Popular Available Booked Waiting Closed Ready Done Full Taken Sold out Back at left free open",
    "Main canteen Block Floor Room Lab Hall Gate Library Canteen Mess Hostel Boys hostel Girls hostel Admin block Sports complex Metro Shuttle Auto Court",
    "students student seats seat slot slots notes papers paper exam sem CSE ECE IT queue wait minutes mins min hr hrs today this week tonight",
    "Mon Tue Wed Thu Fri Sat Sun am pm per day per hour ₹ Rs Book Join Get Find Share Order Ping Hold Save Claim Report Pay",
    "Your your just now near next from right now at the counter is ready on the way with for and by of in on at to the a\n\n\n\n\non\n\noff\n",
    "order\nfinder\nride\nlibrary\nmarket\ntracker\nbooking\nboard\nHome\nMe\n",
]).encode()
BUDGET = 20  # the largest QR version a canned run may need (97 modules a side, at error correction M). See the notes in check().
ITEM = ".sc-row,.sc-tile,.sc-stop,.sc-step,.sc-slot,.sc-feat,.sc-post"  # what a tap selects, in every layout
e = _html.escape


def kits():
    import crew  # crew imports this module, so its kit table is read when a function runs, never at import
    return crew.KITS


def shots(d):
    """The app's three screens in tab order: d["screens"], else the one d["screen"], padded with empty ones (which draw from the run's features)."""
    s = [x for x in d.get("screens") or [] if isinstance(x, dict)][:3] or [d["screen"] if isinstance(d.get("screen"), dict) else {}]
    return s + [{}] * (3 - len(s))


# ---- the address ----
def pack(d, kit_name):
    """The fields, as text: what screens.read() would draw, unescaped, so every limit and fallback is applied before anything is sent."""
    rs = [screens.read({**d, "screen": s}) for s in shots(d)]
    out = [kit_name, d.get("palette"), d.get(kits()[kit_name]["key"]), rs[0]["name"], *rs[0]["tabs"]]
    for r in rs:
        out += [r["kind"], r["place"], r["title"], r["stat"], r["label"], "" if r["pct"] is None else r["pct"], *(r["chips"] + ["", "", ""])[:3], r["action"], r["ping"]]
        for i in (r["items"] + [None] * 4)[:4]:
            out += [i["name"], i["meta"], i["value"], i["state"]] if i else ["", "", "", ""]
    return "\n".join(" ".join(_html.unescape(str(x or "")).split()) for x in out)


def unpack(text):
    """The fields back as (kit name, d), or a ValueError for anything that is not exactly that shape."""
    f = text.split("\n")
    if len(f) != HEAD + 3 * len(SCREEN) or f[0] not in kits():
        raise ValueError("not a prototype")
    kit_name, palette, symbol, name, *tabs = f[:HEAD]
    out = []
    for n in range(3):
        g = f[HEAD + n * len(SCREEN):HEAD + (n + 1) * len(SCREEN)]
        out.append(dict(zip(SCREEN[:6], g), chips=g[6:9], action=g[9], ping=g[10], tabs=tabs, items=[dict(zip(SCREEN[11:15], g[k:k + 4])) for k in range(11, 27, 4)]))
    return kit_name, {"name": name, "palette": palette, kits()[kit_name]["key"]: symbol, "screens": out, "screen": out[0]}


def link(d, kit_name):
    z = zlib.compressobj(9, zlib.DEFLATED, -15, 9, zdict=WORDS)
    raw = bytes([VERSION]) + z.compress(pack(d, kit_name).encode()) + z.flush()
    return f'{os.environ.get("CREW_PUBLIC_URL", PUBLIC).rstrip("/")}/proto?{int.from_bytes(raw, "big")}'


def decode(query):
    """(kit name, d) from the part of the address after "?", or a ValueError. Anything a scanner tacks on after an & is ignored."""
    q = query.partition("&")[0]
    if not re.fullmatch(r"[0-9]{3,4000}", q):  # 4000 digits is about 1.6 kB, far past any QR a phone can read; it also keeps int() fast
        raise ValueError("not digits")
    n = int(q)
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big")
    if raw[:1] != bytes([VERSION]):
        raise ValueError("another version")
    z = zlib.decompressobj(-15, zdict=WORDS)
    try:
        text = z.decompress(raw[1:], 32768)
    except zlib.error as err:
        raise ValueError(err) from None
    if not z.eof or z.unconsumed_tail or z.unused_data:
        raise ValueError("cut short or too long")
    return unpack(text.decode())  # bad UTF-8 is a ValueError too


# ---- the pages ----
def phones(d, symbol="", notes=False):
    """The three phones (screens.phone), sharing one tab bar: each tab wears its own screen's icon and the tab that is on is the screen shown.
    With `notes`, each screen also carries its ping as a notification banner, hidden until the app shows it."""
    rs = [screens.read({**d, "screen": s}) for s in shots(d)]
    out = []
    for n, (s, r) in enumerate(zip(shots(d), rs)):
        tabs = "".join(f'<span role="tab" data-tab="{k}" aria-selected="{"true" if k == n else "false"}"{screens.ON if k == n else ""}>{screens.icon(x["kind"])}<b>{t}</b></span>'
                       for k, (x, t) in enumerate(zip(rs, rs[0]["tabs"])))
        note = (f'<div class="nt" role="status"><span class="nt-i">{symbol or screens.el("b", "sc-ini", r["name"][:1].upper())}</span>'
                f'<b>{r["name"]}</b><small>now</small><p>{r["ping"] or r["action"]}</p></div>') if notes else ""
        out.append(re.sub(r'<div class="sc-tabs">.*?</div>', lambda m: f'<div class="sc-tabs" role="tablist">{tabs}</div>{note}',
                          screens.phone({**d, "screen": s}, symbol), count=1, flags=re.S))
    return out, rs


def look(dress):
    return e(";".join(f"{k}:{v}" for k, v in dress["vars"].items()))  # escaped: Glass's grain is a data URI with quotes in it


def fonts(dress):
    return f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{e(dress["fonts"])}&amp;display=swap">' if dress["fonts"] else ""


# Drawn 1000 wide on the Product agent's card, which grows to the page's height: at 613 tall it still ends above the Brand section under it.
STRIP = """body { margin: 0; padding: 24px 0; background: #e9e8e3 } main { display: flex; justify-content: center; gap: 36px } .sc { --sc-fs: 14.5px }"""


def strip(d):
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>App screens</title><style>{screens.CSS}{STRIP}</style></head><body><main>{"".join(phones(d)[0])}</main></body></html>'


CARD = """html { background: #fff }
body { margin: 0; width: 1280px; height: 800px; overflow: hidden; background: var(--sc-hero, #18181b); color: var(--sc-on-hero, #fff); font: 18px/1.35 var(--sc-text, system-ui, sans-serif) }
.cd { box-sizing: border-box; display: grid; grid-template-columns: 720px 1fr; gap: 52px; height: 100%; padding: 40px 44px 40px 40px }
.tk { display: grid; place-items: center; width: 720px; height: 720px; margin: 0; border-radius: var(--sc-card-r, 28px); background: #fff; color: #111; overflow: hidden; box-shadow: 0 18px 50px rgb(0 0 0 / .22) }
.tk svg { display: block; width: 720px; height: 720px; fill: #111 }
.tk p { margin: 0; padding: 40px; text-align: center; font: 600 22px/1.4 system-ui, "Segoe UI", sans-serif }
.side { display: grid; grid-template-rows: auto 1fr; gap: 26px; min-width: 0 }
.go { margin: 6px 0 0; font: var(--sc-display-weight, 700) calc(62px / var(--sc-display-width, 1))/1.02 var(--sc-display, var(--sc-text, system-ui)); letter-spacing: var(--sc-track, -.02em); text-transform: var(--sc-case, none); text-wrap: balance }
.go small { display: block; margin-top: 14px; font: 500 19px/1.4 var(--sc-text, system-ui); letter-spacing: 0; text-transform: none; text-wrap: pretty; opacity: .88 }
.go small + small { margin-top: 2px; font-weight: 700; opacity: 1 }
.fan { position: relative; display: flex; justify-content: center; align-items: start }
.fan .sc { --sc-fs: 12.4px }
.fan .sc + .sc { margin-left: -118px }
.fan .sc:nth-child(2) { z-index: 1 } .fan .sc:nth-child(odd) { margin-top: 38px; --sc-fs: 11.4px }"""


def card(d, kit, url):
    dress = kit.dress(d)
    ps, rs = phones(d, dress["symbol"])
    code = qr(url)
    if "<svg" in code:  # four modules of white round the code: the quiet zone a scanner needs to find it
        code = re.sub(r'viewBox="0 0 (\d+) \d+"', lambda m: f'viewBox="-4 -4 {int(m[1]) + 8} {int(m[1]) + 8}"', code, count=1)
    else:  # no QR library on this machine (the hosted copy has none): say so, and the canvas's link under the card still opens it
        code = "<p>No QR library on this server. Open the prototype with the link under this card.</p>"
    host = e(re.sub(r"^https?://|/proto\?.*$", "", url))
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Prototype</title><style>{screens.CSS}{CARD}</style></head>'
            f'<body style="{look(dress)}">{dress["defs"]}<div class="cd"><figure class="tk">{code}</figure>'
            f'<div class="side"><p class="go">Scan to try it<small>{rs[0]["name"]} on your phone: {", ".join(rs[0]["tabs"])}.</small><small>{host}</small></p>'
            f'<div class="fan">{ps[0]}{ps[1]}{ps[2]}</div></div></div>{fonts(dress)}</body></html>')


APP = """html { min-height: 100%; background: var(--sc-hero, #e8e7e3); color: var(--sc-on-hero, #18181b); -webkit-text-size-adjust: 100% }
body { box-sizing: border-box; min-height: 100vh; min-height: 100dvh; margin: 0; padding: 24px; display: grid; place-content: center; justify-items: center; gap: 18px;
       font: 500 14px/1.4 var(--sc-text, system-ui, sans-serif); -webkit-tap-highlight-color: transparent; touch-action: manipulation; overscroll-behavior: none }
.hint { margin: 0; opacity: .8 }
.sc { --sc-fs: clamp(10px, calc((100vh - 110px) / 39), 18px); --sc-fs: clamp(10px, calc((100dvh - 110px) / 39), 18px); user-select: none; -webkit-user-select: none }
.sc-scr { position: relative }
.sc [tabindex] { cursor: pointer; outline: none }
.sc [tabindex]:focus-visible { outline: .14em solid var(--_sc-accent); outline-offset: .1em }
.sc-tabs [tabindex]:focus-visible { outline-offset: -.2em }
:is(ITEM) { transition: transform .14s, background-color .2s, box-shadow .2s, color .2s }
:is(ITEM):active, .sc-act:active, .sc-chips span:active { transform: scale(.975) }
.sc-act { transition: transform .14s }
.sc-library .sc-row.sc-on, .sc-board .sc-feed .sc-row.sc-on { background: color-mix(in srgb, var(--_sc-accent) 16%, var(--_sc-card)) }
.sc-tracker .sc-on .sc-dot .sc-i { display: none }
.nt { position: absolute; z-index: 2; left: .55em; right: .55em; top: .55em; display: grid; grid-template-columns: 2.2em 1fr auto; align-items: center; gap: .1em .65em;
      padding: .7em .85em; border: var(--_sc-bw) solid var(--_sc-line); border-radius: var(--_sc-r2); background: var(--_sc-card); color: var(--_sc-ink);
      box-shadow: 0 0 0 .07em var(--_sc-line), 0 .8em 2em rgb(0 0 0 / .22); transform: translateY(calc(-100% - 1em)); visibility: hidden; transition: transform .5s cubic-bezier(.22, 1, .36, 1), visibility 0s .5s }
.nt.on { transform: none; visibility: visible; transition: transform .5s cubic-bezier(.22, 1, .36, 1) }
.nt-i { grid-row: span 2; display: grid; place-items: center; width: 2.2em; height: 2.2em }
.nt-i > * { width: 100%; height: 100% }
.nt b { font: 700 .8em/1.2 var(--_sc-text) } .nt small { font: 500 .68em/1 var(--_sc-text); color: var(--_sc-dim) }
.nt p { grid-column: 2 / -1; margin: 0; font: 500 .8em/1.3 var(--_sc-text) }
@media (max-width: 600px) {  /* on a phone the app is the screen: no device, no drawn status bar, the real phone's edges and notch respected */
  html { background: var(--sc-bg, #f4f3ef) }
  body { display: block; padding: 0; height: 100vh; height: 100dvh; overflow: hidden }
  .sc { --sc-fs: min(calc(100vw / 18), calc(100vh / 36.6)); --sc-fs: min(calc(100vw / 18), calc(100dvh / 36.6)); width: 100%; height: 100%; padding: 0; border-radius: 0; background: none; box-shadow: none }
  .sc-scr { border-radius: 0; padding: max(.9em, env(safe-area-inset-top)) max(var(--_sc-gut), env(safe-area-inset-right)) max(var(--_sc-gut), env(safe-area-inset-bottom)) max(var(--_sc-gut), env(safe-area-inset-left)) }
  .sc-bar, .hint { display: none }
  .nt { top: max(.55em, env(safe-area-inset-top)) }
}
@media (prefers-reduced-motion: reduce) { .nt, .nt.on, :is(ITEM) { transition: none } }""".replace("ITEM", ITEM)
# Taps, without a framework: the tabs switch screens, an item is selected (in a menu, added to the basket), a chip toggles, the button
# drops the screen's ping in as a notification. What only the selected item wears (the bus on a stop, the tick on a slot) moves with it.
JS = """const ICON = ICONS, still = matchMedia('(prefers-reduced-motion: reduce)').matches, phones = [...document.querySelectorAll('.sc')];
const make = n => { const t = document.createElement('template'); t.innerHTML = `<svg class="sc-i" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICON[n]}"/></svg>`; return t.content.firstChild; };
const move = (el, frames, ms) => still || el.animate(frames, { duration: ms, easing: 'cubic-bezier(.22, 1, .36, 1)' });
let timer;
document.querySelectorAll('ITEM,.sc-chips span,.sc-seg span,.sc-act,[data-tab]').forEach(el => { el.tabIndex = 0; el.getAttribute('role') || el.setAttribute('role', 'button'); });
document.addEventListener('keydown', ev => { if ((ev.key === 'Enter' || ev.key === ' ') && ev.target.closest('.sc [tabindex]')) { ev.preventDefault(); ev.target.click(); } });
document.addEventListener('click', ev => {
  const at = sel => ev.target.closest(sel), tab = at('[data-tab]'), chip = at('.sc-chips span, .sc-seg span'), it = at('ITEM'), note = at('.nt');
  if (tab) {
    const next = phones[+tab.dataset.tab];
    if (next.hidden) { phones.forEach(p => { p.hidden = p !== next; }); move(next.querySelector('.sc-body'), [{ opacity: 0, transform: 'translateY(.6em)' }, { opacity: 1, transform: 'none' }], 320); next.querySelector('[data-tab].sc-on').focus({ preventScroll: true }); }
  } else if (at('.sc-act')) {
    const n = at('.sc').querySelector('.nt');
    n.classList.remove('on'); void n.offsetWidth; n.classList.add('on'); navigator.vibrate?.(12);
    clearTimeout(timer); timer = setTimeout(() => n.classList.remove('on'), 4200);
  } else if (note) {
    note.classList.remove('on');
  } else if (chip) {
    if (chip.parentNode.classList.contains('sc-seg')) chip.parentNode.querySelectorAll('span').forEach(s => s.classList.toggle('sc-on', s === chip));
    else chip.classList.toggle('sc-on');
  } else if (it && it.classList.contains('sc-off')) {  // gone, full or not reached yet: it shakes its head
    move(it, [{ transform: 'none' }, { transform: 'translateX(-.3em)' }, { transform: 'translateX(.3em)' }, { transform: 'none' }], 280);
  } else if (it) {
    const sc = it.closest('.sc'), kind = sc.className.match(/sc-(\\w+)/)[1], was = sc.querySelector('.sc-body :is(ITEM).sc-on');
    if (kind === 'order') { const on = it.classList.toggle('sc-on'); it.querySelector('.sc-add path')?.setAttribute('d', on ? ICON.check : ICON.plus); return; }
    if (was === it) return;
    was?.classList.remove('sc-on'); it.classList.add('sc-on');
    if (kind === 'ride') it.querySelector('.sc-node')?.append(was?.querySelector('.sc-node svg') || make('ride'));
    if (kind === 'booking') it.append(was?.querySelector(':scope > .sc-i') || make('check'));
    if (kind === 'tracker' && was && !was.querySelector('.sc-dot svg')) was.querySelector('.sc-dot').append(make('check'));
  }
});"""


def html(d, kit):
    dress = kit.dress(d)
    ps, rs = phones(d, dress["symbol"], notes=True)
    bg = dress["vars"].get("--sc-bg", "")
    script = JS.replace("ICONS", "{" + ",".join(f'"{k}":"{screens.ICONS[k]}"' for k in ("plus", "check", "ride")) + "}").replace("ITEM", ITEM)
    return (f'<!doctype html><html lang="en" style="{look(dress)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
            f'{f"""<meta name="theme-color" content="{bg}">""" if re.fullmatch(r"#[0-9a-fA-F]{6}", bg) else ""}<title>{rs[0]["name"]}</title>'
            f'<style>{screens.CSS}{APP}</style></head><body>{dress["defs"]}{ps[0]}'
            + "".join(p.replace('<div class="sc ', '<div hidden class="sc ', 1) for p in ps[1:])
            + f'<p class="hint">A prototype. Tap the tabs, the list, the chips and the button.</p><script>{script}</script>{fonts(dress)}</body></html>')


OOPS = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Prototype link</title>
<style>body { margin: 0; min-height: 100vh; display: grid; place-content: center; padding: 24px; box-sizing: border-box; background: #f4f3ef; color: #18181b; font: 17px/1.5 system-ui, "Segoe UI", sans-serif }
main { max-width: 26em } h1 { margin: 0 0 .4em; font-size: 1.5em; line-height: 1.2 } p { margin: 0; color: #55555a }</style></head>
<body><main><h1>This link didn't come through whole.</h1><p>The prototype lives inside the link itself, and part of it went missing on the way. Scan the code on the screen again.</p></main></body></html>"""


def serve(query):
    try:
        kit_name, d = decode(query)
    except ValueError:
        return 400, OOPS
    kit = kits()[kit_name]["kit"]
    return 200, html(kit.prepare(d), kit)


# ---- the checks: python proto.py ----
def runs():
    """Each canned run as the proto step gets it: name, three screens with the tabs, the Designer's first brand. A run written before screens
    came in three has one: it is filled out with the next two runs' screens, so the address is measured on three different screens."""
    import json
    from pathlib import Path
    files = sorted((Path(__file__).parent / "samples").glob("*.json"))
    rs = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    for n, (f, r) in enumerate(zip(files, rs)):
        app = r.get("screens") if isinstance(r.get("screens"), dict) else {"tabs": r["screen"]["tabs"], "screens": [rs[(n + k) % len(rs)]["screen"] for k in range(3)]}
        kit_name, palette = r["brand"]["options"][0]["look"].split("/")
        page = {"name": r["namer"]["options"][0]["name"], "tagline": r["namer"]["options"][0]["tagline"], "palette": palette,
                kits()[kit_name]["key"]: r["brand"]["options"][0]["symbol"], "screens": [{**s, "tabs": app["tabs"][:3]} for s in app["screens"][:3]]}
        yield f.stem, kit_name, {**page, "screen": page["screens"][0]}, "screens" in r


def check():
    ok = lambda line: print("ok  " + line)
    table, hostile, kinds = list(runs()), screens.HOSTILE, screens.samples()

    for stem, kit_name, d, _ in table:
        for name, k in ((n, x["kit"]) for n, x in kits().items()):  # the run's own brand, then every other kit in its first palette
            ready = k.prepare(d if name == kit_name else {**d, "palette": None})
            back_kit, back = decode(link(ready, name).partition("?")[2])
            again = k.prepare(back)
            assert back_kit == name and k.dress(again) == k.dress(ready) and phones(again, "S")[0] == phones(ready, "S")[0], (stem, name)
    ok(f"the address round-trips: {len(table)} canned runs x {len(kits())} kits decode to the same brand and the same three phones")

    poison = {"name": hostile, "tagline": hostile, "screens": [dict.fromkeys(("kind", "place", "title", "stat", "stat_label", "stat_pct", "action", "ping"), hostile)
                                                               | {"tabs": [hostile] * 3, "chips": [hostile] * 3, "items": [dict.fromkeys(("name", "meta", "value", "state"), hostile)] * 4}] * 3}
    for name, k in ((n, x["kit"]) for n, x in kits().items()):
        ready = k.prepare({**poison, "screen": poison["screens"][0], kits()[name]["key"]: hostile, "palette": hostile})
        status, page = serve(link(ready, name).partition("?")[2])
        assert status == 200, name
        for out in (page, strip(ready), card(ready, k, link(ready, name)), html(ready, k)):
            assert "<script>alert" not in out and 'onerror="alert' not in out and "&lt;script&gt;" in out, name
    ok("a <script> in every field, the name, the palette and the symbol comes out escaped, through the address and in all four pages")

    good = link(kits()["glass"]["kit"].prepare(table[0][2]), "glass").partition("?")[2]
    other = lambda text: str(int.from_bytes(bytes([VERSION]) + (lambda z: z.compress(text.encode()) + z.flush())(zlib.compressobj(9, zlib.DEFLATED, -15, 9, zdict=WORDS)), "big"))
    junk = ["", "abc", "12", "123", "1" * 5000, "١٢٣٤", good[:-7], good[:len(good) // 2], good + "0", "1" + good, " " + good, "-" + good,
            str(int.from_bytes(b"\x02" + bytes(40), "big")), other("signal\nyellow"), other("nokit" + "\n" * (HEAD + 3 * len(SCREEN) - 1))]
    for q in junk:
        status, page = serve(q)
        assert status == 400 and "didn't come through" in page, q[:40]
    assert serve(good + "&fbclid=x")[0] == 200
    ok(f"{len(junk)} malformed addresses get the friendly 400 (empty, letters, cut short, padded, another version, no kit, too long); a scanner's &extra is ignored")

    for name, k in ((n, x["kit"]) for n, x in kits().items()):
        for kind in screens.KINDS:
            shot = dict(kinds[kind]["screen"], kind=kind)
            ready = k.prepare({"name": "Tiffin", "screens": [shot, {**shot, "kind": "nope"}, {}], "screen": shot, "features": [{"title": "Live menu", "line": "What is cooking"}]})
            dress = k.dress(ready)
            for out in (strip(ready), card(ready, k, link(ready, name)), html(ready, k)):
                assert f'class="sc sc-{kind}"' in out and out.count('class="sc sc-') == 3 and out.count('role="tablist"') == 3, (name, kind)
            assert dress["symbol"] in html(ready, k) and dress["defs"] in html(ready, k), name
        for d in ({"name": ""}, {"name": "", "screens": None, "screen": None}, {"name": "", "screens": "x", "screen": []}):
            assert 'class="sc sc-board"' in strip(d) and 'class="sc sc-board"' in html(k.prepare(d), k), name
    ok(f"strip, card and html draw for all {len(kits())} kits and all {len(screens.KINDS)} kinds, with a broken screen, an empty one, and no screens at all")

    assert "<svg" in qr("x"), "no qrcode package here, so the QR sizes cannot be measured"
    try:
        import cv2
        import numpy
    except ImportError:
        cv2 = None
    print("\n  run         kit      URL chars  payload bytes  QR version (modules)  three screens in the sample?")
    worst = 0
    for stem, kit_name, d, real in table:
        url = link(kits()[kit_name]["kit"].prepare(d), kit_name)
        code = qr(url)
        n = int(re.search(r'viewBox="0 0 (\d+)', code)[1])
        worst = max(worst, (n - 17) // 4)
        print(f"  {stem:<11} {kit_name:<8} {len(url):>9}  {(int(url.partition('?')[2]).bit_length() + 7) // 8:>13}  {(n - 17) // 4:>10} ({n})  {'yes' if real else 'no: filled from the next two runs'}")
        if cv2:  # draw the code's own modules, 8 pixels each with its quiet zone, and read it back
            img = numpy.full((n + 8, n + 8), 255, numpy.uint8)
            for x, y in re.findall(r"M(\d+) (\d+)h1v1h-1z", code):
                img[int(y) + 4, int(x) + 4] = 0
            img = cv2.resize(img, None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST)  # the classic detector misses some valid codes the ArUco one reads, so either will do
            assert url in (cv2.QRCodeDetector().detectAndDecode(img)[0], cv2.QRCodeDetectorAruco().detectAndDecode(img)[0]), stem
    assert worst <= BUDGET, worst
    print()
    ok(f"every canned run fits the budget, QR version {BUDGET} or less (largest: {worst}), "
       + ("and cv2 (QRCodeDetector or its ArUco variant) reads each code back to its exact address" if cv2 else "but no QR decoder is installed (no cv2), so no code was read back"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    check()
