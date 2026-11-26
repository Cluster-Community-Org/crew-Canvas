# Design rules for every brand kit

These hold for every direction (Signal, Tapri and the ones that follow), on the landing page and, where they apply, on the brand board. They combine Kurian's rules from 24 Nov with the `premium-site` skill (`~/.claude/skills/premium-site/SKILL.md`), adapted to how this app shows pages. Read that skill before designing; this file is what it means here.

## How pages are shown here

This shapes every rule below.

1. **Thumbnails on the canvas.** Sandboxed iframes: no JavaScript runs, nothing scrolls, and the page is drawn 1280 or 1440 wide and scaled down.
2. **Opened in a tab on stage** from the local server (`B` and `O` keys).
3. **Saved in `out/<run>/`** and opened later, possibly offline.

So every page is one self-contained HTML file that is complete and correct with no JavaScript. Motion is added on top. Nothing loads from another host except fonts, which load last, without blocking, with a real fallback stack.

## The rules

### 1. Overlap

Pages are layered, not stacked in boxes. Kurian's references for this are in `startup-demo/styles/overlap/`: a bakery page with a croissant lying across its giant name, and a juice page where the bottle stands inside the word CTRL. Look at both before designing a hero. Take the principles below from them, never their look.

**The hero**

- **The type is the stage.** The name or headline is set huge, the biggest thing on the screen, wide enough to touch or run off the edges.
- **One object sits over the type and covers part of the letters.** In at least one hero layout of every kit it is the startup's own photo (see "The object itself"); in the others it may be the brand's own object (Signal: a ticket, a sign, the fare card; Tapri: the matchbox label). Cut out with no box or card round it, with one soft shadow under it. Two cards overlapping each other is not this.
- **At least three layers:** the colour field, the type, the object. Where it suits the brand, sandwich them, with part of the object in front of the letters and part behind (the beet leaves in the juice reference).
- **The word must still read at a glance.** Cover no more than about a third of any letter, or stand the object in the gap where a letter would be (the bottle in CTRL), or repeat the word in rows so the hidden part shows in another row (the bakery).
- **Everything else in the hero is small and quiet:** one line and one button, under the type.
- **Flat colour fields, few colours.** The overlap is the interest. Don't add gradients or decoration on top of it. The one exception is a kit whose idea needs a gradient field (Glass: glass needs colour behind it to be seen), and that field follows rule 6.
- Every hero layout in a kit uses overlap, each in a different way.

**The object itself**

- **Things with volume are photographs, never drawings.** A glass, a kettle or a cup drawn in code looks cartoonish. Use a real photo with its background removed.
- **Only draw what is flat in real life:** tickets, labels, cards, stickers, posters, receipts. Give them paper grain and one shadow.
- **The hero photo belongs to the startup, not the brand.** A ride startup shows an auto, a notes startup a stack of notebooks, whatever the brand. The library is shared by every kit: `assets/topics/<area>/`, 41 cut-outs in 9 topic areas, each folder with an `objects.json` (pose, size, tags, notes, credit) and a `SOURCES.md`. Open `assets/topics/index.html` to see them all over type.
- The Designer agent picks one per run, and it reaches the page as `d["object"]`, an id. Every kit's `prepare()` fills it with `objects.choose(d)`, so a half-finished run still gets the best match for its problem.
- Draw it with `objects.img(d["object"], cls)`: an `<img>` with the picture inlined as a data URI, so the page stays one self-contained file. Read `objects.OBJECTS[id]` for its `pose` (`stands`, `lies` or `top`) and its `w` and `h`. Any of the 41 can arrive, from a tall bottle (389 by 1200) to a wide pen drive (1129 by 272), so size and place it by its box and pose, never by how one object looks.
- When the photo's licence asks for credit, `objects.credit(id)` returns the line, and the page shows it small in the footer.
- A brand's own props stay where they are the brand: Signal's tickets and signs, Tapri's matchbox label, Toon's mascot. Tapri's chai photos in `assets/tapri/` are its props, not topic photos.
- Sources, in order: Kurian's own photos, free-licence photo sites (Unsplash, Openverse, Wikimedia Commons), generated images. Never Pinterest or image search; those are other people's work and are for reference only. Nothing is fetched or generated during a run.
- No text on the object. A few photos keep a small mark (their `note` says so); let the type or a label cover it.

**The rest of the page**

- Objects break out of what holds them: out of a circle, over the edge of a tile, across the line between two sections.
- At least one element crosses a section boundary, so one section hands over to the next.
- Where a row continues sideways, the next item peeks in from the edge (this pairs with rule 3).
- Text may sit on an object, as on the juice page's tiles, if it keeps its contrast.

**How to build it**

- Stack layers in one grid cell (`display: grid`, every layer `grid-area: 1 / 1`), then nudge with percentages and transforms. Never with pixel positions that depend on how long the name is.
- Size the type from the name's length, so any name from 3 to 10 letters fills the width: pass the letter count in as a custom property and divide the container's width by it.
- For a sandwich, repeat the headline as a second layer above the object, hidden from screen readers with `aria-hidden`, and clip it.
- At most two shadow levels on the page. The hero object gets the deeper one.
- Text over anything keeps 4.5:1 contrast. Compute it; don't judge by eye.
- Phones keep the overlap, recomposed for a tall screen: the type in stacked rows, the object across the middle.
- The finished overlap shows with no JavaScript, because thumbnails can't run it. The load animation then plays it in: type first, the object lands last.

Check: with a 3-letter name and a 10-letter name, the type fills the width, the object covers part of the letters, and the name still reads at a glance. At 390px wide the overlap is still there and nothing scrolls sideways.

### 2. Motion

Motion explains the page; it never decorates it. Elements enter, meet and settle where they belong.

- One easing curve per brand. Default `cubic-bezier(0.22, 1, 0.36, 1)`.
- Animate only `transform`, `opacity` and `clip-path`.
- Every landing page has all four:
  1. a choreographed load in the hero: pieces arrive from different directions, the focal piece lands last, headline lines rise from behind a mask;
  2. scroll reveals where things settle into alignment, not just fade in;
  3. a response from every clickable thing on hover, press and keyboard focus;
  4. one living detail that comes from the brand's own idea (a departure board that flips, steam off the chai).
- Gate it. An inline script in `<head>` adds `js` to `<html>`, and `rm` when the visitor prefers reduced motion or the URL has `?reduce`. Hide a first frame only under `.js:not(.rm)`. Thumbnails never get `js`, so they show the finished frame.
- Under `rm`: show last frames, pause loops, swap moves for fades.
- Anything that loops for more than five seconds pauses off screen and has a pause button.
- A pinned sequence moves in steps, one short eased move per step. Never scrub plus snap; it feels stuck.

Check: open with `?reduce`, and again with JavaScript off. Both show the whole page, finished and still.

### 3. Horizontal scroll

Each landing page has one sideways moment, used for content that really is a row: the three features, the tickets, the steps.

- Desktop: a pinned stage where scrolling down walks the row sideways in steps, with a thin rail showing progress. Keep the pin under about three screens of scrolling. A plain snap rail is fine where pinning doesn't suit the brand.
- Phone and reduced motion: a swipeable row with `scroll-snap-type: x mandatory`, `scroll-snap-stop: always`, and a pager.
- Keyboard: the row can take focus, and the left and right arrow keys move it.
- With no JavaScript it is still a working snap rail.
- The page itself never scrolls sideways: `html, body { overflow-x: clip }`.

Check: at 390 by 844, `document.documentElement.scrollWidth` equals the window width, and the row swipes and snaps.

### 4. Corners

Nested corners are concentric: **inner radius = outer radius minus the padding between them**, never below zero.

```css
.card { border-radius: var(--r-2); padding: var(--pad); }
.card > .media { border-radius: max(0px, calc(var(--r-2) - var(--pad))); }
```

- Radii are tokens on the brand (`--r-1`, `--r-2`, `--r-3`). No literal radius values inside components. Pills (`999px`) and circles are the only exceptions.
- A hard-edged brand uses 0 everywhere, which satisfies the rule. Don't mix sharp and round unless the brand's idea calls for it.
- It applies wherever one rounded thing sits inside another: cards in plates, media in cards, buttons in bars, the screen in the phone, tiles on the brand board.
- A rounded object that lies free, inside nothing (a card, a ticket, a sticker), takes a plain token.

Check: search the kit for `border-radius`. Every value is a token, a `calc` from tokens, `0`, `50%` or `999px`.

### 5. Smooth scroll

- **Links glide.** `html { scroll-behavior: smooth }`, with `scroll-padding-top` set to the height of any sticky nav. Off under reduced motion. Every in-page link (nav items, buttons) is an anchor to its section.
- **The mouse wheel has inertia** (Kurian asked for this on 24 Nov). Inline `templates/inertia.js` as the last script of every landing page. Don't write another wheel handler and don't add a scroll library.
  - It moves the real scroll position, so sticky stages, snap rails, anchor links and CSS scroll animations keep working.
  - It reads the `rm` class when it starts, so the head script that sets `js` and `rm` must come before it. It does nothing under `rm`, on touch screens, or in thumbnails.
  - It leaves the wheel alone over anything that scrolls up and down by itself, for a sideways wheel, and for ctrl+wheel zoom. A component that must own the wheel either calls `preventDefault()` first or carries `data-native-scroll`.
  - The brand board doesn't need it.
- **Smooth also means frame rate.** Only `transform` and `opacity` change while scrolling. No large blurs or animated shadows tied to scroll.

Check: click each nav item; it glides and stops with the heading clear of the nav. With a mouse wheel the page eases to a stop instead of stepping. With `?reduce` the wheel is native again. The sideways row still swipes, and the arrow keys and space bar still scroll.

### 6. Gradients are grainy

Kurian's rule from 24 Nov, for every kit: if a page has a gradient, it is a grainy gradient. A smooth one never ships.

A flat kit has no gradients and so passes (Signal and Tapri both do). The rule is not a reason to add one.

- **What counts.** Any blend from one colour to another that the eye reads as a gradient: a colour field, a glow, a sheen on a surface.
- **What doesn't.** Hard-stop patterns (stripes, rays, halftone dots, a barcode), masks, and solid shadows.
- **How.** The grain is a small SVG noise tile (`feTurbulence`), inlined as a data URI in the kit's `--grain` token. Lay it as the top layer of the same `background` as the gradient, with `background-blend-mode: overlay`. That is one declaration, with no extra element and nothing to load.
- **On a see-through surface** `overlay` turns the clear parts grey, so use a second token there: noise with a low alpha, laid on top with normal blending.
- The grain shows at 1440 wide without zooming in. It stays still; don't animate it.

Check: search the kit for `gradient(`. Every `background` with a soft gradient has `var(--grain)` in the same declaration, and `python kit_<name>.py` asserts it.

### 7. From the premium-site skill

- **The bar.** It must feel art directed for this brand, never a template with the logo changed.
- **Never ship:** a headline on the left with a floating screenshot on the right; the SaaS order (hero, logos, three cards, quotes, pricing, button) unless the content needs it; rows of identical cards; the same layout in two sections; gradient blobs; a gradient with no grain (rule 6); glassy panels anywhere but the Glass kit; mixed icon sets or stroke weights; an animation without a job.
- **Sections differ.** Each has its own composition (a pinned stage, a sideways row, a stack, oversized type, a split with a sticky column). Alternate dense and spare, dark and light.
- **Hand-overs.** Each section leads into the next. The hero should become the next section, not end where it starts.
- **Phones get their own design.** The signature moment has a phone form. Body text is 16px. Touch targets are at least 40px. Long lists become sideways rows.
- **Accessibility.** A skip link, landmarks, one `h1`, visible focus that suits each surface, contrast computed for every palette.
- **Facts.** Agents write the copy, so nothing is presented as a real testimonial or a real number. Interview quotes stay labelled as simulated.
- **One icon family** at one stroke weight.

Where this app departs from the skill, on purpose:

- No GSAP and no CDN scripts. Stage wifi can fail, and thumbnails can't run scripts. Use CSS, scroll-driven animations where the browser has them, and small inline JavaScript.
- One self-contained file per page, not a `site.css` and `site.js` folder, because each run writes its own files and previews are passed as strings.
- The skill's parts about extra pages, search, shipping into a product and git worktrees don't apply.

## What only Glass may do

Glass is the one kit built on blur, so it gets three allowances the others don't. Kurian's references for it are in `startup-demo/styles/glass style/`.

- **Blur, kept small.** A pane of glass blurs what is behind it (`backdrop-filter`), including the fixed nav. Keep each pane small and its blur at 22px or less. Never blur the full width of the screen, and never animate a blur.
- **A gradient field.** Glass needs colour behind it, so its open sections are a soft field of the palette's three colours, always with grain (rule 6). Its sheets stay flat.
- **Soft controls.** On a sheet or on the phone's screen, where glass has nothing behind it, a tile or control is raised out of its surface or pressed into it with a pair of soft shadows, one light and one dark (`--lift`, `--lift-s`, `--press` in `brand.css`). That pair is a material, not a third shadow level. It never goes on a field, where the glass belongs.
- **Fluted glass, in Chrome.** `.flute` points a `backdrop-filter` at an SVG filter in `templates/glass/glyphs.svg`, and only Chrome draws that. Every other browser shows the plain blur declared before it. The stage runs Chrome, so check there.

Glass that holds reading text is a dense tint, and what lies under it can be any part of the field. So `kit_glass.py` works out each text pair over the worst colour that can be behind it, not over one background.

## What Minimal does differently

Minimal is flat on purpose: no gradient, no shadow, no blur. Kurian's references for it are in `startup-demo/styles/minimalist/`.

- **The overlap is a change of colour.** The brand's one shape lies over the type, and the letters under it take the colour of the ground, as if cut out of the shape. Nothing is hidden, so the shape may cover a whole letter.
- **No shadow under the brand's shape.** Rule 1 asks for one soft shadow; a flat shape with a shadow stops being flat. The startup's photo is not flat, so it keeps rule 1's one shadow.
- **Sharp corners.** Tiles, cards and panels are square. Only buttons, the shape itself and the phone are round.
- **One margin all the way down.** Every section opens with a hairline, a number and a name in the left margin, like a brand guideline. What sits beside it is still composed differently in each section.

## What Toon does differently

Toon is led by a character: a rubber-hose mascot, drawn in inline SVG from one rig (`templates/toon/mascots.svg`). Kurian's references for it are in `startup-demo/styles/cartoon-character/`.

- **The object is the mascot, and it stands in a gap.** It is placed between two letters of the name, so it hides a slice of each neighbour and never a third of one letter.
- **A flat oval for its shadow.** Rule 1 asks for one soft shadow under the hero's object; a cartoon stands on a flat black oval, and that is drawn with the mascot.
- **Outlines, and ink straight down.** Every piece has a 3px ink outline. The two depths are blocks of ink straight down (4px and 8px), never diagonal: that is Tapri's. Under the giant type the block is the brand's two other colours, stacked.
- **Stickers on ink.** An outline can't show on ink, so a piece there gets a rim of paper instead, like a kiss-cut sticker. For the mascot that rim is four `drop-shadow` filters with no blur. Keep it to small pieces and never animate the filter itself.
- **Patterns are masks.** The checkerboard floor and the faint grid are hard-stop masks over one flat colour, so rule 6 does not apply and there is no gradient to grain.
- **The curve overshoots.** Its one easing curve lands things with a small bounce.
- **One rule for text.** Every palette colour is light enough for ink, so text is ink on anything light and paper on ink. Quiet text is used on paper only.

## The product screen

Every phone on every page is drawn by `screens.phone(d, symbol)`, from `d["screen"]`: the Product agent picks one of eight layouts (`screens.KINDS`) and writes its content. A kit never draws its own app screen. It inlines `screens.CSS` once per page and dresses the phone by setting the `--sc-*` properties from the palette Kurian picked; `screens.THEMES` shows each kit's first palette mapped, as the reference for mapping the rest. `python screens.py` draws every kind in every theme into `out/screens-preview/`.

## Where the references are

- `startup-demo/styles/<style>/`: Kurian's references for each style. Look at them before designing that kit's look, not after.
- `startup-demo/styles/overlap/`: rule 1.
- `startup-demo/styles/what it should look like in the end/`: the brand board. It should read like a studio's case study: the profile, the posts, the site on a screen and the printed pieces, in bands of the brand's own colour.

## Before calling a kit done

- [ ] Every palette and layout looked at in a real browser at 1440 by 900, 1280 by 800 and 390 by 844. Take screenshots and look at them.
- [ ] `?reduce` and JavaScript off both show the complete page.
- [ ] Stress content: a 10-letter name, a 7-word headline, a 16-word sub-line, 9-word feature lines. Then the shortest content.
- [ ] No console errors, no sideways page scroll, touch targets 40px or more, body text 4.5:1 on every palette.
- [ ] `python kit_<name>.py` passes its checks, and `python server.py --fake` still finishes a run.
- [ ] `server.py` restarted after the kit changed. It loads the kits once, at start, so a running server keeps showing the old pages.
- [ ] Motion and wheel inertia tried in a visible browser window with a real mouse and a trackpad. A hidden or background pane runs at a couple of frames a second, so it can prove the logic and the end states but not the feel.
