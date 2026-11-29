"""Puts the hosted copy on Vercel.

    python deploy.py          build ../deploy, then send it to Vercel as the production site
    python deploy.py --dry    build ../deploy and stop, to look at exactly what would go up
    python deploy.py --backup the same, sent to the fallback copy (crew-canvas-backup), whose QR codes point at itself

Only what the hosted copy needs is copied into ../deploy and sent: the crew, the brand kits, the pages and the one
endpoint. The runs in out/, your API keys and everything else on this laptop stay here. No key of yours is deployed:
visitors bring their own, or use the sample run.

The first time, link the folder to a Vercel project once (you must be signed in: `vercel login`):

    cd ../deploy
    vercel link --yes --project crew-canvas
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import server

HERE = Path(__file__).parent
DEST = HERE.parent / "deploy"  # kept between deploys, because Vercel's link to the project lives in deploy/.vercel


def build():
    """Rebuild ../deploy from scratch (all but the Vercel link) and return the list of files in it."""
    DEST.mkdir(exist_ok=True)
    for old in DEST.iterdir():
        if old.name != ".vercel":
            shutil.rmtree(old) if old.is_dir() else old.unlink()
    for name in ("crew.py", "objects.py", "screens.py", "proto.py", "deck.py", "sample.json", "sample_kit.json", *(p.name for p in HERE.glob("kit_*.py"))):  # kit_*.py takes kit_base.py too
        shutil.copy2(HERE / name, DEST / name)
    shutil.copytree(HERE / "templates", DEST / "templates")
    shutil.copytree(HERE / "samples", DEST / "samples")  # the canned runs per kind of problem, for the hosted sample run
    # the photo cut-outs a kit inlines into its pages; without them a kit quietly draws its heroes with no object
    shutil.copytree(HERE / "assets", DEST / "assets", ignore=shutil.ignore_patterns("preview.html", "index.html"))
    shutil.copytree(HERE / "static", DEST / "public" / "static")  # only public/ is served as files; the Python is not
    (DEST / "api").mkdir()
    shutil.copy2(HERE / "vercel" / "run.py", DEST / "api" / "run.py")
    shutil.copy2(HERE / "vercel" / "proto.py", DEST / "api" / "proto.py")  # GET /proto: the prototype a QR code opens
    shutil.copy2(HERE / "vercel" / "stats.py", DEST / "api" / "stats.py")  # GET /api/stats: the totals on the stats page
    for name in ("vercel.json", "requirements.txt"):
        shutil.copy2(HERE / "vercel" / name, DEST / name)
    server.HOSTED, server.FAKE = True, False  # what a laptop's server answers at /config, the hosted copy serves as a file
    (DEST / "public" / "static" / "config.json").write_text(json.dumps(server.config()), encoding="utf-8")
    return sorted(p.relative_to(DEST).as_posix() for p in DEST.rglob("*") if p.is_file() and ".vercel" not in p.parts)


if __name__ == "__main__":
    files = build()
    print(f"Built {DEST} with {len(files)} files:")
    print("  " + "\n  ".join(f for f in files if not f.startswith("templates/")), f"\n  templates/ ({sum(f.startswith('templates/') for f in files)} files)")
    assert not any(f.startswith("out/") or ".env" in f for f in files), "something private got into the deploy folder"
    if "--dry" in sys.argv:
        sys.exit("Dry run: nothing was sent.")
    if not (DEST / ".vercel" / "project.json").is_file():
        sys.exit("Not linked to a Vercel project yet. Run this once, then deploy again:\n  cd ../deploy\n  vercel link --yes --project crew-canvas")
    backup = " --project crew-canvas-backup -e CREW_PUBLIC_URL=https://crew-canvas-backup.vercel.app" if "--backup" in sys.argv else ""
    sys.exit(subprocess.run("vercel deploy --prod --yes" + backup, cwd=DEST, shell=True).returncode)
