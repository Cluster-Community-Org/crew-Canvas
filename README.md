# Crew Canvas

**One human, ten AI agents.** Give the crew one problem from your campus. Ten AI agents turn it into a startup on a shared canvas, and you make the four calls that matter: the name, the brand, the landing page layout, and whether it ships.

Built for the talk *One Human, Ten AI Agents* (Cluster, Galgotias University, 29 November 2026).

**Try it:** https://crew-canvas.vercel.app. Bring a free Groq or NVIDIA key, or watch the sample run with no key at all.

[![A whole run on the canvas, from the problem to the launch, at double speed](docs/demo.gif)](app/static/run.mp4)

*A whole run (an offline rehearsal of "The mess queue eats half our lunch break"), at double speed. [Watch the full 70-second video](app/static/run.mp4).*

## What happens in a run

You type or say the problem. The crew works on one board, each agent a cursor with a face, each piece of work a card that the next agent reads:

| Agent | Does |
| --- | --- |
| Co-founder | Turns the problem into a brief with one number to beat, and later writes the pitch deck |
| Researcher | Searches the web for what students already use, and where it falls short |
| User Voice | Writes three simulated student interviews (labelled as simulated), then three personas |
| Product | Cuts the MVP to three features, designs the app's three screens, and prices it in rupees |
| Brand | Proposes three names with taglines and a Devanagari spelling |
| Copywriter | Writes the landing page, with a light Hinglish touch |
| Designer | Offers three brand directions, each from a different brand system, and picks the photo for the hero |
| Developer | Ranks the page layouts, builds the page and a clickable prototype with a QR code, and applies the Shark's fix |
| Growth | Writes an Instagram caption and a WhatsApp forward |
| The Shark | A panel of three investors: a verdict each, and one fix sent back to the Developer |

The run stops four times and waits for you. Nothing is saved, posted or deployed until you approve the launch.

**What you keep:** a brand board (logo, colours, type, the app screens, a poster with a QR code, social posts, stickers, a one-page pitch), the landing page in three layouts, a clickable prototype that opens on any phone, a nine-slide pitch deck, the launch posts, the Shark's verdict, and a log of who did what with the time, tokens and cost.

## What's inside

- **Five brand systems**, hand-built: Signal (transit signage), Tapri (Indian matchbox labels and truck art), Glass (liquid glass over grainy colour), Minimal (one shape, one colour) and Toon (a rubber-hose cartoon mascot). The agents choose inside them; they don't draw them. Each has its own palettes, symbols and three landing page layouts.
- **A photo library** of 41 real objects with their backgrounds removed, in nine campus topic areas (food, rooms, transport, notes, market, hostel, events, admin, general). The Designer picks the one that fits the problem, and it stands over the startup's name in the hero. Every photo is free to use, and the pages print a credit wherever a licence asks for one.
- **Eight app screen layouts** (ordering, finding a free room, a ride, shared notes, a market, a request tracker, an events board, booking a slot), dressed in whichever brand you pick.
- **Three model providers:** Claude (a mix of Opus, Sonnet and Haiku, with web search), Groq (gpt-oss) and NVIDIA (Nemotron). If a call fails, that step tries a second model before the run gives up.
- **An offline rehearsal** that needs no key and no internet: eleven canned runs, one for each kind of campus problem, and the one that matches the problem you type answers it.
- **A hosted copy** on Vercel that keeps nothing on the server. Visitors bring their own key, which stays in their browser, and their projects live in their browser too.

## Run it on your laptop

You need Python 3.10 or newer.

```powershell
pip install -r requirements.txt
cd app
python server.py --fake
```

Open http://127.0.0.1:8000. The home page walks through three steps: watch a run, bring a key, start your own. With `--fake` the crew answers from the canned runs, so you can try every pick with no key and no cost.

For a live run, give the server a key, or paste one in step 2 of the home page:

```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."   # or GROQ_API_KEY / NVIDIA_API_KEY
python server.py
```

On the canvas, `1` to `3` answer a pick, `B` opens the brand board, `O` opens the site, `F` goes full screen, and `Space` hands the camera back to the crew.

## Checks

Each part checks itself and draws previews into `app/out/`:

```powershell
cd app
python check_samples.py      # every canned run: word limits, shapes, and a whole offline run in each brand system
python kit_signal.py         # likewise kit_tapri.py, kit_glass.py, kit_minimal.py, kit_toon.py
python screens.py            # the eight app screen layouts in every brand
python objects.py            # the photo library: sizes, transparency, licences, and that problems find the right photo
python deck.py               # the pitch deck in every brand
python proto.py              # the prototype links and their QR codes
python check_providers.py    # the Groq and NVIDIA paths against a stand-in server
```

## Deploy

`python app/deploy.py` builds `deploy/` from an allow-list (the crew, the kits, the pages, the photos) and sends it to Vercel. Runs, keys and everything else stay on the laptop. The first time on a machine: `vercel login`, then `vercel link --yes --project crew-canvas` inside `deploy/`.

## Repository layout

| Path | Holds |
| --- | --- |
| `app/crew.py` | The ten agents: prompts, word limits, the order of work, the models, the providers, and the offline rehearsal |
| `app/server.py` | The local server: streams the run to the canvas, records it, and serves the projects |
| `app/static/` | The canvas (`index.html`), the home page (`home.html`), the key guide (`keys.html`) and the run video |
| `app/kit_*.py`, `app/templates/` | The five brand systems |
| `app/objects.py`, `app/assets/` | The photo library and its credits |
| `app/screens.py` | The eight app screen layouts |
| `app/proto.py`, `app/deck.py` | The clickable prototype and the pitch deck |
| `app/sample.json`, `app/samples/` | The canned runs for the offline rehearsal |
| `app/vercel/`, `app/deploy.py` | The hosted copy |
| `recordings/record.mjs` | Records a run from the canvas for the home page video |
| `concepts/` | The design mockups the canvas and the home page grew from |
| `docs/` | This README's preview |

## Documentation

- [`app/README.md`](app/README.md): the full guide: running it on stage, the projects page, every command and setting, the models and what they cost, the hosted copy, and how to add a brand system.
- [`app/DESIGN.md`](app/DESIGN.md): the design rules every brand system follows.
- [`app/assets/topics/`](app/assets/topics/): each topic folder's `SOURCES.md` lists every photo's photographer, licence and source.

## Credits

The photos are from Unsplash (Unsplash License), Wikimedia Commons and Flickr via Openverse (CC BY, CC BY-SA and public domain), each credited in its folder's `SOURCES.md`; a page that shows a Creative Commons photo prints its credit line. Fonts are from Google Fonts.
