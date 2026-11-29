# Crew Canvas

The live demo for "One Human, Ten AI Agents": the room names a campus problem, ten AI agents turn it into a startup on a shared canvas (brief, research, interviews, personas, an MVP and its three app screens, a name, pricing, copy, a brand, a landing page, a clickable prototype, launch posts, a pitch deck and an investor verdict), and Kurian makes four calls (name, brand, page layout, launch).

## Run it

```powershell
$env:ANTHROPIC_API_KEY = "your key"
python server.py
```

Open http://127.0.0.1:8000 for the home page: three steps, in order. **1 Watch a run** plays a one-minute recording of a whole run, with chapters; **2 Bring a key** picks who does the thinking and keeps the key in that browser; **3 Start your run** takes the problem and opens the canvas with the run already going. A step you have not reached is a dashed ghost, and a done step folds to one line, so someone coming back lands on step 3. Press `F` on the canvas for full screen. The canvas has its own address, http://127.0.0.1:8000/canvas, if you want to open it directly on stage.

The video is `static/run.mp4` (with `static/run.jpg` as its first frame), recorded from an offline rehearsal with `recordings/record.mjs`. After the canvas or a kit changes, record it again: start `python server.py --fake`, run `node record.mjs <frames folder> http://127.0.0.1:8000` from `recordings/`, then turn the frames into a video with ffmpeg (`-f concat -i frames.txt`, H.264 at CRF 32 keeps it near 3 MB). If the moments move, update the chapter times (`CH` in `static/home.html`).

## Projects page

**Your projects** in the top bar lists every run in `out/`, newest first, each with a picture of the site it shipped, the picks you made, how long it took, what it cost, and whether it was a live run or a rehearsal.

- **Site** and **Brand** open that run's landing page and brand board in a new tab.
- **Replay** plays that run back on the canvas. This is how you choose which run to show if the wifi fails; the canvas's own **Replay** button still plays the newest finished one.
- **Delete** asks first, then moves the run's folder to `out/_trash`. Nothing is erased: move the folder back to `out/` to restore it, or empty `_trash` yourself.
- **New run** clears a finished run off the canvas and takes you there. While a run is in progress it reads **Open the canvas** and leaves that run alone.
- On the canvas, the logo in the top left corner brings you back.

| Command | What it does |
| --- | --- |
| `python server.py` | Live run with Claude. Needs the API key. |
| `python server.py --fake` | Offline rehearsal with canned answers. No key, no cost. The canned Designer offers Toon, Minimal and Glass. |
| `python server.py --fake --kits=tapri,signal` | The same rehearsal with the brand systems you name offered first, so every system can be rehearsed offline. Works on `crew.py` too. |
| `python crew.py "a problem"` | The same crew in the terminal, no canvas. Add `--fake` to run it offline, or `--groq` / `--nvidia` to run it on that host with the key in `GROQ_API_KEY` / `NVIDIA_API_KEY`. |
| `python server.py --hosted` | This laptop behaving like the hosted copy: runs go through `/api/run` and projects stay in the browser. For trying the hosted flow before a deploy. |
| `python deploy.py` | Builds `../deploy` and sends it to Vercel. `--dry` builds it and stops. See **The hosted copy**. |
| `python check_providers.py` | Runs the Groq and NVIDIA turns against a stand-in server on this machine: a rate limit, a retired model, a wrong key. No key, no cost. |
| `python crew.py --flaky` | Offline: every step's first try fails, and the run must still finish on the second model. |
| `python crew.py --slices` | Offline: the same run done in slices, one per pick, the way the hosted copy runs it. |
| `python kit_signal.py` | Renders the Signal brand kit for a sample startup into `out/signal-preview/`, to work on the design: every palette and layout, plus the longest and shortest content. It also checks escaping, contrast and the corner rule. |
| `python kit_tapri.py` | The same for the Tapri brand kit, into `out/tapri-preview/`. |
| `python kit_glass.py` | The same for the Glass brand kit, into `out/glass-preview/`. It also checks that every gradient is grainy. |
| `python kit_minimal.py` | The same for the Minimal brand kit, into `out/minimal-preview/`. |
| `python kit_toon.py` | The same for the Toon brand kit, into `out/toon-preview/`. It also checks that every mascot and pose the pages use is drawn. |

## On stage

1. Type the room's problem in the bar at the bottom and press Enter, or press the mic and say it (press the mic again to stop). Voice typing is the browser's own: it needs Chrome, the internet and the microphone allowed for this page, and it listens for Indian English. Dia, Arc and Brave have the button but no speech service behind it; there, press `Win`+`H` and Windows dictates into the box instead. The box grows as the text does; `Shift`+`Enter` starts a new line. A problem can be up to 2,000 characters. The Co-founder reads all of it, and the pages show the Co-founder's one-sentence version, so a rambling or misheard problem never lands on a page as it was typed. The yellow note on the canvas keeps the room's own words.
2. Click a name, then one of three brands, then one of three page layouts, then **Ship it** (or press `1`–`3`). The three brands each come from a different brand system (three of Signal, Tapri, Glass, Minimal and Toon), so the room sees three very different directions.
3. Press `B` to open the brand board, or `O` to open the site, in a new tab. A board taller than the canvas fades out at the bottom there; `B` shows all of it.
4. The camera follows the crew until you take it. Drag the board, turn the mouse wheel, click the minimap or press an arrow key, and it is yours: nothing moves by itself any more, and a decision waits in the bottom bar instead of pulling you over (the number keys still answer from anywhere, and **Show me** takes you there). `Space` or **Follow crew** in the top bar hands it back. `+` and `-` zoom, `0` shows the whole board, and a double-click on a card zooms to it.

- **Replay** plays back the last run that finished. If nothing has finished yet, it starts the canned run instead. This is Plan B if the wifi or the API fails.
- Refreshing the browser mid-run is safe. The page rebuilds itself from the server.
- **New run** clears the board. Nothing is saved, posted or deployed until you approve the launch, and even then it only writes files on this laptop.

## What a run produces

One folder per run in `out/`:

| File | Holds |
| --- | --- |
| `brand.html` | The brand board: logo, colours, type, the app screens, poster with QR, pass, tickets, Instagram post and story, WhatsApp forward, stickers, pitch one-pager, run receipt |
| `index.html` | The landing page, in the layout you picked |
| `site-<layout>.html` | The landing page in each of the brand system's three layouts |
| `prototype.html` | The clickable app: its three screens in the brand, one per tab. It works offline; the QR code on the canvas opens the same app at `/proto` |
| `deck.html` | The nine-slide pitch deck in the brand, one slide to a printed sheet |
| `posts.md`, `verdict.md` | The launch posts and the Shark's verdict as text |
| `run-log.md`, `stats.json` | Who did what, and the numbers for the stats slide (time, tokens, rupee cost, agents, human decisions), plus one row per model call |
| `events.jsonl` | The recording that **Replay** plays back |

## What's where

| File | Holds |
| --- | --- |
| `crew.py` | The ten agents, their prompts and word limits, the order of work, and the list of brand systems (`KITS`) |
| `kit_signal.py`, `templates/signal.css`, `templates/signal.js` | The Signal brand system (transit signage): three palettes, five symbols, three page layouts (Pass, Poster, Board), and every piece of the kit. The script only adds motion; the pages are complete without it. |
| `templates/inertia.js` | Mouse-wheel easing, shared by every kit's landing page |
| `kit_tapri.py`, `templates/tapri/` | The Tapri brand system (matchbox labels and truck art): four palettes, six symbols, three page layouts, and every piece of the kit |
| `kit_glass.py`, `templates/glass/` | The Glass brand system (liquid glass over a grainy colour field): four palettes, six symbols, three page layouts (Lens, Pane, Phone), and every piece of the kit |
| `kit_minimal.py`, `templates/minimal/` | The Minimal brand system (one plain shape, one colour, set like a brand guideline): four palettes, six shapes, three page layouts (Mark, Statement, Stack), and every piece of the kit |
| `kit_toon.py`, `templates/toon/` | The Toon brand system (a rubber-hose cartoon mascot on cream and pastel, with stickers and chunky stacked type): four palettes, six mascots in three poses, three page layouts (Stroll, Comic, Sticker wall), and every piece of the kit |
| `kit_base.py`, `templates/page.js` | What Glass, Minimal and Toon share: slot filling, the defaults a half-finished run needs, the preview folder, the common checks, and the landing page's script (scroll reveals, the pinned row, the object that follows the pointer) |
| `DESIGN.md` | The design rules every brand system follows |
| `objects.py`, `assets/topics/` | The photo library: 41 real objects with their backgrounds removed, in nine topic areas, each folder with an `objects.json` and a `SOURCES.md` (photographer, licence, link). The Designer picks one per run for the hero; `python objects.py` checks them all and draws `assets/topics/index.html` to look at them |
| `assets/tapri/` | Tapri's own chai props (the matchbox, the kulhad) |
| `screens.py`, `templates/screens.css` | The app's screens in eight layouts (order, finder, ride, library, market, tracker, board, booking), dressed by each kit's `--sc-*` colours |
| `proto.py` | The clickable prototype: the three screens as an app any phone can open. Its address carries the whole app, so the hosted copy needs no storage; `/proto` serves it |
| `deck.py` | The nine-slide pitch deck, dressed in the brand Kurian picked |
| `sample.json`, `samples/` | The canned runs used by `--fake`: the mess-queue run, and one for each other kind of campus problem. The one whose words match the typed problem answers it |
| `check_samples.py` | Checks every canned run (shapes, word limits, that its own problem picks it) and plays each one offline through every brand system |
| `sample_kit.json` | The sample startup used by the kit previews |
| `static/index.html` | The canvas, served at `/canvas` |
| `static/home.html` | The three steps (watch, key, start) and the projects page, served at `/`. It is built from the canvas's own pieces (top bar, crew rail, dotted board, paper cards, the sticky, the bottom bar), so a change to one of those belongs in both files |
| `static/run.mp4`, `static/run.jpg` | The home page's one-minute run video and its first frame |
| `static/app.js` | Shared by the pages: where this copy runs, who does the thinking, and where projects are kept (the server on a laptop, the browser when hosted) |
| `static/view.html` | The hosted copy's viewer for a page kept in the browser, served at `/view` |
| `server.py` | Local server: streams events to the canvas, records each run, lists, replays and trashes runs for the projects page, and serves the prototype at `/proto` |
| `vercel/`, `deploy.py` | The hosted copy's endpoints (`run.py` for the crew, `proto.py` for the prototype) and settings, and the script that builds and deploys it |
| `check_providers.py` | The offline check for the Groq and NVIDIA turns |

The agents choose inside the brand systems; they don't draw them. The Designer picks three options (a system, a palette and a symbol each, every option from a different system) and says why, the Developer ranks the picked system's page layouts, and the kit code renders them.

To add a brand system, write a module with the same shape as the kits (start from `kit_minimal.py`, the shortest, which is built on `kit_base.py`) (`PALETTES`, `SYMBOLS`, `LAYOUTS`, `prepare`, `board`, `site`, `preview`, and optionally `posts` and `LAYOUT_NOTES`) and add one line to `KITS` in `crew.py`. Add its page layouts to `dev1` in `sample.json` too, so the offline rehearsal can show them.

## Settings

| Variable | Default | Use |
| --- | --- | --- |
| `CREW_MODEL` | not set | Puts every step on this one model (for example `claude-opus-5-5`) instead of the mix under **Models**. Plan B if one model is having a bad day. |
| `GROQ_API_KEY`, `NVIDIA_API_KEY` | not set | Lets this laptop run on Groq or NVIDIA without pasting a key on the home page |
| `CREW_INR_PER_USD` | `88` | Exchange rate for the cost estimate. Set it on the day. |
| `CREW_PACE` | `1` | How fast the canvas lets the crew read and write: `1` is the stage pace, `2` twice as slow, `0` as fast as the model goes |
| `CREW_FAKE_KITS` | not set | The same as `--kits=`: the brand systems the offline rehearsal offers first, for example `tapri,signal` |
| `CREW_CAMPUS` | `Galgotias University` | The campus named on the poster, posts and page |
| `CREW_QR_URL` | `https://example.com/waitlist` | Where the poster's QR code points. Set it to your repo or Colab link. |

## Who does the thinking

The crew can run on three providers. You choose in step 2 on the home page (the model button in the top bar reopens it), and it is remembered in that browser.

| Provider | Key | Models | Notes |
| --- | --- | --- | --- |
| Claude | `ANTHROPIC_API_KEY` on this laptop, or pasted on the home page | the mix under **Models** | The only one with web search and the only one measured on a live run |
| Groq | free at console.groq.com/keys | `openai/gpt-oss-120b` for the judgement steps, `openai/gpt-oss-20b` for the rest | Free tier allows 8,000 tokens a minute per model. A run is split over both models and waits when told to, so expect it to take a few minutes. The canvas says when an agent is waiting. |
| NVIDIA | free at build.nvidia.com | `nvidia/nemotron-3-ultra-550b-a55b` for the big steps, `nvidia/nemotron-3.5-lightning-30b-a3b` for the rest, both with thinking off | Their limits are not published |
| Sample run | none | canned answers | Lets a visitor click through all four picks without a key |

- A pasted key stays in that browser. It travels with each request and the server keeps no copy.
- `/keys` (`static/keys.html`) is the guide that shows a visitor how to get a key, one numbered step and one picture at a time; step 2 of the home page links to it and shows Groq's four screenshots inline. Its pictures are in `static/guide/`. Groq's steps have real screenshots; NVIDIA's has the first one only so far.
- Both free hosts retire models every few months. The names live in `PROVIDERS` in `crew.py` (NVIDIA's checked on 26 Nov 2026, when Mistral Large and GLM Flash started thinking before answering and stopped returning answers); step 2 of the home page also has a field for naming a different model without touching code.
- Both had a whole live run on this laptop on 26 Nov 2026: Groq in 139 seconds and NVIDIA in 147 (most of it waiting on the four picks), both at ₹0. On Groq the Designer runs on the big model, because the small one could not keep its answer's shape with the photo list added. Requests name the client (`User-Agent`), because Groq's edge refuses Python's default one with a 403 that looks like a bad key.
- `python check_providers.py` runs both paths against a stand-in server on this machine: a rate limit, a retired model, a wrong key.
- If a model call fails (overloaded, rate limited, a retired model, a refusal), that step is tried once more on a different model before the run gives up. On the canvas the agent says so.

## The hosted copy

https://crew-canvas.vercel.app is the same app on Vercel, for visitors.

- It holds no key of yours. A visitor picks a provider and pastes their own key in step 2 of the home page, or watches the sample run.
- Vercel keeps nothing between requests, so a visitor's projects (the pages, the recording) live in their own browser. They are not on any server, and a link to one only opens in the browser that made it.
- A run is fetched one slice at a time, each slice ending at a pick. If the connection drops, **Try again** carries on from the last finished step, and a refresh picks the run up where it stood.
- `python deploy.py` rebuilds `../deploy` from an allow-list (the crew, the kits, the pages, the photo cut-outs in `assets/`, `vercel/`) and deploys it. `out/`, your keys and everything else stay on the laptop. Run it again after any change you want visitors to see.
- First time on a new machine: `vercel login`, then in `../deploy` run `vercel link --yes --project crew-canvas`.
- https://crew-canvas-backup.vercel.app is a second copy, a fallback in case the first one fails. `python deploy.py --backup` sends the same build there; its QR codes point at itself. Deploy both after a change.
- `/stats` on either copy is the room's scoreboard: startups launched, runs finished, tokens, estimated cost and crew time, added up across both copies and refreshed every 20 seconds. Each finished run leaves one small file in the Vercel Blob store `crew-canvas-stats` (connected to both projects as `BLOB_READ_WRITE_TOKEN`). Sample runs are counted apart, since their tokens are made up. The cost is priced at each model's paid rate (`USD_PER_MTOK` in `crew.py`), so a free Groq or NVIDIA key never shows ₹0. To start the count again, delete the files under `runs/` in the store (Vercel dashboard, Storage, `crew-canvas-stats`). The page's numbers are cached for 20 seconds.
- Vercel plays many visitors' requests at once in one Python process. So `vercel/run.py` is an ASGI app (a `BaseHTTPRequestHandler` held each stream back until its slice ended, and the boards froze), and nothing that belongs to one run may live in a module global. `python vercel/run.py` checks both.

## Models

Each step runs on the cheapest, fastest model that can do its job, at the lowest effort that is safe. The table lives in `BRAINS` in `crew.py`.

| Step | Model | Effort | Why |
| --- | --- | --- | --- |
| Brief | Opus 5.5 | medium | Every later step inherits it, and it reads the room's raw words |
| Names | Opus 5.5 | medium | The first thing the room votes on |
| Copy, Shark verdict, the fix | Opus 5.5 | low | The words on the page and the lines the room hears |
| Brand | Sonnet 5.5 | medium | System, palette and symbol have to agree with each other |
| Research | Sonnet 5.5 | low | Search and summarise. The search results are the run's biggest input bill, at half Opus's price |
| Interviews, MVP, launch posts | Sonnet 5.5 | low | Short writing with a clear brief |
| Pricing, layout ranking | Haiku 5.5 | low, thinking off | Fill-in-the-blanks |

Speed and cost are measured; answer quality has not been scored. The first live run (24 Nov 2026) made 12 calls with no retries: 58 seconds of model time, 91 seconds with the four picks, ₹8.75. Opus and Sonnet said their first word after 2.1 to 2.5 seconds at either effort level. Haiku took 4 to 5 seconds because it was thinking, so its thinking is now switched off; that change has not had a live run yet. The very first call after the server starts is slower (9 seconds in that run). Every run writes one row per model call into `stats.json` (`calls`: model, effort, `wait` = seconds of silence before the first word, `secs`, tokens, searches). Tune from those: if a step's `wait` is long, lower its effort first; change its model only after that.

The rupee figure prices each call at its own model's rate and adds the web search fee ($10 per 1,000 searches).

## Before the talk

- [x] Do a first live run. Done on 24 Nov 2026 (see **Models**). Long problems, the one-sentence problem on the pages and Haiku with thinking off came after it and have only been tested offline.
- [ ] Check web search is switched on for your organisation in the Claude Console. If it is off, the Researcher falls back to answering without search.
- [ ] Set `CREW_QR_URL`, so the poster's QR code goes somewhere real.
- [ ] Do one live rehearsal on the day. The first run of the day is slower than the ones after it.
- [ ] Keep one good live run in `out/`, so **Replay** has a real run to show.
