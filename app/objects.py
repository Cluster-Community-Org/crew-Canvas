"""The photo cut-out library: real objects with their backgrounds removed, grouped by the kind of campus problem they suit
(assets/topics/<area>/objects.json). A hero sets the startup's name huge and lays one of these over the letters (DESIGN.md, rule 1).

    python objects.py     checks every entry against its file and writes assets/topics/index.html, one page to look at them all
"""
import base64
import functools
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
TOPICS = HERE / "assets" / "topics"
ENTRIES = [{**o, "path": f.parent / o["file"]} for f in sorted(TOPICS.glob("*/objects.json")) for o in json.loads(f.read_text(encoding="utf-8"))]
OBJECTS = {o["id"]: o for o in ENTRIES}
FALLBACK = "backpack"  # says "student" whatever the app, and reads on dark and light heroes alike, so a problem that matches nothing gets it


def catalog():
    """The library as one line for an agent's prompt, like a kit's symbols: id (what it suits)."""
    return "; ".join(f'{o["id"]} ({o["fits"]})' for o in OBJECTS.values())


def pick(text, area=None):
    """The object whose tags the text uses most (a tag matches at the start of a word). Ties go to `area`, then to library order.
    With no match: the area's first object, else the backpack. No model is asked, so this cannot fail on stage."""
    text = text.lower()
    hits = lambda o: sum(bool(re.search(rf"\b{re.escape(t)}", text)) for t in o["tags"])
    best = min(OBJECTS.values(), key=lambda o: (-hits(o), o["area"] != area), default=None)
    return best["id"] if best and (hits(best) or best["area"] == area) else FALLBACK


def choose(d):
    """The page's photo: the Designer's pick when it is a real one, else the best match for the problem and the idea."""
    return d.get("object") if d.get("object") in OBJECTS else pick(f'{d.get("problem", "")} {d.get("idea", "")}')


@functools.lru_cache
def img(name, cls="cut"):
    """One cut-out as an <img> with the picture inlined, so a page stays a single file. An unknown id gives "", and the hero is drawn without an object."""
    o = OBJECTS.get(name)
    if not o or not o["path"].exists():
        return ""
    return f'<img class="{cls}" alt="" width="{o["w"]}" height="{o["h"]}" src="data:image/webp;base64,{base64.b64encode(o["path"].read_bytes()).decode()}">'


def credit(name):
    """The line a page must carry when the photo's licence asks for credit (the Creative Commons ones); "" for the rest."""
    o = OBJECTS.get(name, {})
    return f'Photo: {o["credit"]}, {o["licence"]}' if o.get("licence", "").startswith("CC BY") else ""


if __name__ == "__main__":
    from PIL import Image

    assert len(OBJECTS) == len(ENTRIES), f"two objects share an id: {sorted(o['id'] for o in ENTRIES if OBJECTS[o['id']] is not o)}"
    for o in ENTRIES:
        where = f'{o["area"]}/{o["id"]}'
        assert o["path"].parent.name == o["area"] and o["pose"] in ("stands", "lies", "top"), f"{where}: wrong area or pose"
        assert Image.open(o["path"]).size == (o["w"], o["h"]), f"{where}: w and h are not the picture's real size"
        assert Image.open(o["path"]).mode == "RGBA", f"{where}: the picture has no transparency"
        assert o["path"].stat().st_size < 300_000, f"{where}: over 300 KB, too heavy to inline into a page"
        assert len(o["tags"]) >= 5 and all(t == t.lower().strip() for t in o["tags"]) and o["fits"] and o["label"], f"{where}: needs 5+ lowercase tags, a label and a fits line"
        assert o["licence"] and o["source"].startswith("https://") and (o["credit"] or not credit(o["id"])), f"{where}: licence, source or a required credit is missing"
    assert FALLBACK in OBJECTS and pick("zzz") == FALLBACK and img("nothing") == "" and img(FALLBACK).startswith("<img"), "the fallback object is broken"
    # each canned run's problem, and the problems Kurian expects to hear, must land on an object from the right area
    said = [(s["_problem"], s["_area"]) for s in (json.loads(f.read_text(encoding="utf-8")) for f in sorted((HERE / "samples").glob("*.json")))]
    said += [("Cafeteria menu, or some way to order early", "food"), ("Help students find a khali class when they are free", "rooms"),
             ("Going to college is difficult, the autos are unreliable and unsafe", "transport"), ("Sharing and handling documents and notes", "notes")]
    areas = {o["area"] for o in ENTRIES}
    for problem, area in said:
        got = OBJECTS[pick(problem)]
        print(f'{"ok  " if got["area"] == area else "MISS"} {area:10} -> {got["area"]}/{got["id"]:14} {problem[:70]}' if area in areas else f"wait {area:10} (no photos yet)")
    tiles = "".join(
        f'<figure style="--bg:{bg};--fg:{fg}"><span class="word">{html.escape(o["area"])}</span><img src="{o["area"]}/{o["file"]}" alt="{html.escape(o["label"])}" class="{o["pose"]}">'
        f'<figcaption><b>{o["id"]}</b> {html.escape(o["label"])} · {o["pose"]} · {html.escape(o["licence"])} · {html.escape(o["credit"])}</figcaption></figure>'
        for o, (bg, fg) in zip(ENTRIES, [("#f3ecdf", "#c2401c"), ("#17191f", "#f2b632"), ("#1f3a35", "#f3e9d2"), ("#e8573a", "#fff3dc"), ("#f2b632", "#1d1a16"), ("#e9eef2", "#1d2b4f")] * len(ENTRIES)))
    (TOPICS / "index.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Photo library</title>
<style>/* A test sheet, not a design: every cut-out over a huge word, to judge how real it reads. Type and colours are stand-ins. */
body {{ margin: 0; background: #101114; color: #e9e4da; font: 15px/1.5 system-ui, "Segoe UI", sans-serif }}
header {{ padding: 28px 28px 18px; max-width: 72ch }} h1 {{ margin: 0 0 6px; font-size: 26px }} header p {{ margin: 0; color: #a9a294 }}
main {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 400px), 1fr)); gap: 14px; padding: 0 14px 40px }}
figure {{ position: relative; margin: 0; display: grid; place-items: center; aspect-ratio: 16 / 11; overflow: hidden; border-radius: 14px; background: var(--bg); color: var(--fg) }}
figure > .word {{ grid-area: 1 / 1 }}
.word {{ font: 900 clamp(64px, 9.5vw, 150px)/.8 "Arial Black", Impact, sans-serif; letter-spacing: -.06em; text-transform: uppercase; white-space: nowrap }}
img {{ position: absolute; inset: 0; margin: auto; max-width: 46%; max-height: 78%; filter: drop-shadow(0 18px 20px rgb(0 0 0 / .35)) }} img.lies, img.top {{ rotate: -6deg }}
figcaption {{ position: absolute; left: 12px; right: 12px; bottom: 8px; font-size: 12px; opacity: .8 }}</style>
<header><h1>Photo library: {len(ENTRIES)} objects in {len(areas)} areas</h1><p>Real photographs with their backgrounds removed, grouped by the kind of campus problem they suit. Each lies over a huge word the way a hero uses it. Credits and licences are in each folder's SOURCES.md.</p></header>
<main>{tiles}</main></html>""", encoding="utf-8")
    print(f"{len(ENTRIES)} objects in {len(areas)} areas checked. Look at them: {TOPICS / 'index.html'}")
