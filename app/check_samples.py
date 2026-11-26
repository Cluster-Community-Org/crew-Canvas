"""Checks the canned runs in samples/, with no key and no network.

    python check_samples.py          every file in samples/
    python check_samples.py ride     only samples/ride.json

For each one: the shape every step asks for, the word limits the pages were designed around, an option for every brand
system and a reason for every layout, that its own problem picks it (and picks no other), and a whole offline run in
each brand system, so every page it can produce has actually been drawn.
"""
import json
import re
import sys
import tempfile
from pathlib import Path

import crew

HERE = Path(__file__).parent
AREAS = ["food", "rooms", "transport", "notes", "market", "hostel", "events", "admin", "general"]  # the photo library's folders, assets/topics/
# Word limits (a trailing c counts characters): what crew.py's tasks ask the agents for, the personas, the app's three screens and the deck included.
LIMITS = dict(pair.split("=") for pair in """
cofounder.problem=20 cofounder.who=12 cofounder.pain=14 cofounder.idea=14 cofounder.win=12
cofounder.now.num=7c cofounder.now.label=8 cofounder.goal.num=7c cofounder.goal.label=8
research.existing.*.name=5 research.existing.*.does=7 research.existing.*.gap=7 research.gap=14
voice.quotes.*.quote=18 pm.features.*.title=4 pm.features.*.line=9 pm.not_building.title=3 pm.not_building.why=8
namer.options.*.name=10c namer.options.*.tagline=7 pricing.free=10 pricing.paid.includes=10 pricing.note=12
copy.hero=7 copy.sub=16 copy.cta=4 copy.faq.*.q=9 copy.faq.*.a=22 brand.idea=16 brand.voice.*=1 brand.options.*.why=12
dev1.looks.*.why=12 growth.instagram=35 growth.whatsapp=22 shark.judges.*.line=10 shark.fix.why=12 dev3.after=9
persona.personas.*.who=8 persona.personas.*.day.*=9 persona.personas.*.wants=8 persona.personas.*.hates=8 persona.personas.*.name=2
screens.tabs.*=1 screens.screens.*.place=3 screens.screens.*.title=4 screens.screens.*.stat=7c screens.screens.*.stat_label=6
screens.screens.*.chips.*=2 screens.screens.*.action=3 screens.screens.*.ping=9
screens.screens.*.items.*.name=4 screens.screens.*.items.*.meta=5 screens.screens.*.items.*.value=8c
deck.problem.title=6 deck.problem.line=18 deck.solution.title=6 deck.solution.line=18 deck.why_now.title=6 deck.why_now.line=18
deck.model.title=6 deck.model.line=18 deck.plan.title=6 deck.plan.line=18 deck.plan.steps.*=8 deck.ask.title=6 deck.ask.line=18
""".split())


def values(data, path):
    """Every value at a dotted path, where * is each item of a list."""
    found = [data]
    for key in path.split("."):
        found = [x for d in found for x in (d if key == "*" else [d[key]])]
    return found


def check(name, s):
    bad = []
    for st in crew.STEPS:
        if "schema" in st and not crew.fits(st["schema"], crew.canned(s, st["key"]) if st["key"] in s else None):
            bad.append(f'{st["key"]}: not the shape crew.py asks for (a missing or empty field, a list too short, or a value not on its list)')
    if bad:
        return bad  # the rest reads fields that may not be there
    for path, limit in LIMITS.items():
        for v in values(s, path):
            n, unit = (len(v), "characters") if limit.endswith("c") else (len(v.split()), "words")
            if n > int(limit.rstrip("c")):
                bad.append(f"{path}: {n} {unit}, the limit is {limit.rstrip('c')}: {v!r}")
    bad += [f'{k}.say: over 8 words: {s[k]["say"]!r}' for k in crew.STEP if k in s and len(s[k]["say"].split()) > 8]
    # every brand system and every layout must be covered, because any of them can be picked on stage
    systems = [o["look"].split("/")[0] for o in s["brand"]["options"]]
    bad += [f"brand.options: needs exactly one option for each of {list(crew.KITS)}, has {systems}"] * (sorted(systems) != sorted(crew.KITS))
    bad += [f'brand.options: {o["symbol"]!r} is not a symbol of {o["look"]}' for o in s["brand"]["options"]
            if o["symbol"] not in crew.KITS[o["look"].split("/")[0]]["kit"].SYMBOLS]
    layouts = [i for k in crew.KITS.values() for i in k["kit"].LAYOUTS]
    bad += [f"dev1.looks: needs one entry for each of {layouts}"] * (sorted(x["id"] for x in s["dev1"]["looks"]) != sorted(layouts))
    bad += ["copy.quote: must be one of voice.quotes, word for word"] * (s["copy"]["quote"] not in [q["quote"] for q in s["voice"]["quotes"]])
    bad += ["shark.judges: at least one must be OUT"] * all(j["verdict"] == "IN" for j in s["shark"]["judges"])
    bad += [f'namer.options: {o["name"]!r} must be one word' for o in s["namer"]["options"] if len(o["name"].split()) != 1]
    for k, n in (("research.existing", 4), ("voice.quotes", 3), ("pm.features", 3), ("namer.options", 3), ("copy.faq", 3), ("shark.judges", 3),
                 ("persona.personas", 3), ("screens.tabs", 3), ("screens.screens", 3), ("deck.plan.steps", 3)):
        if len(values(s, k)[0]) > n:
            bad.append(f"{k}: at most {n}")
    # the app: three screens, 4 items each, at most one "on", and each persona's day has exactly three moments
    for i, sc in enumerate(s["screens"]["screens"]):
        if len(sc["items"]) != 4 or sum(x["state"] == "on" for x in sc["items"]) > 1:
            bad.append(f"screens.screens.{i}: needs exactly 4 items, at most one of them on")
    bad += [f"persona.personas.{i}.day: exactly 3 moments" for i, x in enumerate(s["persona"]["personas"]) if len(x["day"]) != 3]
    # the things only a canned run carries
    bad += [f"_area: must be one of {AREAS}"] * (s.get("_area") not in AREAS)
    bad += ["_searches: exactly two web searches the Researcher would type"] * (len(s.get("_searches") or []) != 2)
    match = s.get("_match") or []
    if len(match) < 6 or any(w != w.lower().strip() or not w for w in match):
        bad.append("_match: at least 6 lowercase words or phrases a student would use for this problem")
    elif crew.sample_for(s.get("_problem", "")) is not s:
        bad.append(f'_problem: this problem picks {crew.sample_for(s.get("_problem", "")).get("_problem")!r}, not this run; fix _match')
    return bad


def play(s):
    """A whole offline run with this sample in each brand system, a different layout each time. Returns what went wrong."""
    bad, crew.time.sleep = [], lambda secs: None  # the pauses are for the room, not for a check
    for n, system in enumerate(crew.KITS):
        crew.FAKE_KITS, events, picks = [system], [], iter([n % 3, 0, n % 3, 0])  # name, brand (the system named comes first), layout, launch
        try:
            with tempfile.TemporaryDirectory() as tmp:
                crew.run(s["_problem"], events.append, lambda options: next(picks), Path(tmp) / "run", crew.fake_turn, beat=0)
                assert events[-1]["t"] == "end" and (Path(tmp) / "run" / "index.html").stat().st_size > 5000, "the run did not finish with a page"
        except Exception as e:
            bad.append(f"offline run in {system}: {type(e).__name__}: {e}")
    return bad


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    only, failed = sys.argv[1:], 0
    for f in sorted((HERE / "samples").glob("*.json")):
        if only and f.stem not in only:
            continue
        s = next((x for x in crew.SAMPLES if x.get("_problem") == json.loads(f.read_text(encoding="utf-8")).get("_problem")), None)  # crew's own copy: sample_for compares by identity
        bad = check(f.stem, s) if s else ["could not be loaded, or shares its _problem with another file"]
        bad = bad or play(s)
        others = [o["_problem"] for o in crew.SAMPLES if o is not s and s and crew.sample_for(o["_problem"]) is s]
        bad += [f"_match: also picked by another run's problem: {p!r}" for p in others]
        failed += bool(bad)
        print(f"{'FAIL' if bad else 'ok  '} {f.stem}" + "".join(f"\n     {b}" for b in bad))
    # the problems Kurian expects the room to shout: each must land on a run of the right kind (None: the mess-queue run in sample.json)
    if not only:
        for said, kind in (("Cafeteria menu, or some way to order early", "order"), ("Help students find a khali class when they are free", "finder"),
                           ("Going to college is difficult, the autos are unreliable and unsafe. We need safe transport to Pari Chowk and the metro", "ride"),
                           ("Sharing and handling documents and notes so they are easy to organise", "library"), ("The mess queue eats half our lunch break.", None)):
            got = None if crew.sample_for(said) is crew.SAMPLE else crew.sample_for(said)["screens"]["screens"][0]["kind"]
            if crew.SAMPLES and got != kind:
                failed += 1
                print(f"FAIL {said!r} picks the {got} run, expected {kind}")
    sys.exit(f"{failed} problem(s)" if failed else None)
