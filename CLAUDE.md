# ViceFinder: handoff

Formerly "Leonida Finder", then "GTA 6 Locator" (the repository and the Vercel project still carry that name). An unofficial, fan-made interactive GTA 6 map. Type any name (town, card, car, shop, secret) and the map flies there. This folder is the full project, moved here from a Claude chat. Read this file first, then continue from "What to do next". Do not rebuild from scratch.

- Live: https://www.vicefinder.site. Code: https://github.com/anounman/gta6-locator (public, so write nothing here that is not for everybody)
- Main user device: a phone, used beside the game. Design for about 390 px wide first, then desktop.
- Ship early, then keep adding features. People type names as they heard them, so search has to forgive spelling. It is a hobby project made for fun, not a product.

## Run it

```
python3 -m http.server 8000 -d site        # open http://localhost:8000
python3 -m http.server 8001 -d locator     # open http://localhost:8001/test.html (photo locator test page)
pip install playwright && playwright install chromium && python3 tools/smoke.py    # quick check of the main flows
```

`site/` is plain static files: no build step, no framework, no API keys. It must be served over http because it uses fetch().

## Everything the user asked for, and its status

| # | Request | Status |
|---|---|---|
| 1 | Interactive GTA 6 map with search: enter a name, see where it is | Done |
| 2 | Find all collectible cards (Capri construction site was only an example) | Done: all 18 sets, 480 cards |
| 3 | Add other hidden things from the internet | Done: 41 step-by-step secrets, plus treasure, scans, keypad codes, unique weapons and more |
| 4 | Publish the basic locator first, then keep adding features | Done, three versions so far |
| 5 | **Top priority:** find cars, including those with advanced trackers | Done: 542 vehicles, 8,858 spots, 282 of them one-offs with their in-game set. The data also holds two rental places as vehicles; `real()` leaves them out |
| 6 | Filter vehicles by tracker, speed, bikes and so on, "as many filters as we can" | Done: tracker, 21 types, one-offs, minimum speed, 7 sort orders, 9 presets. More filters are welcome |
| 7 | Take information from Reddit and X | **Partly.** Data came from open datasets and guide sites. Reddit and X threads were not read directly |
| 8 | **Lowest priority:** "Where am I": take or upload a photo of the in-game map and find the position. No API, no LLM, in the browser with WebAssembly. Must cope with players who have not opened the whole map | **In the page**, tested with simulated photos only. Needs real ones. See below |
| 9 | Hints on where to look when that part of the in-game map is still locked | Done: whole-map view as locked, unlocked close-up, highway, coast and landmark hints |
| 10 | Photo of the player's own map, with an interactive route drawn on it | Done: by road, step by step, also on the big map without a photo |
| 11 | Photos everywhere, not text only | About 5,900 of 8,950 pins and 462 of 542 vehicles have one, 206 vehicles as a clean cut-out. The rest still need a source |
| 12 | Tips for cards, secrets and so on, hidden until a button is pressed | Done: about 3,400 tips from open map data, plus break-in and robbery tips from guide sites in `site/tips.json`. Not from Reddit, see below |
| 14 | Show what a robbery, heist or car pays | Done: takes from open map data; car prices (357 of 542, about half checked against a second source, the rest marked as one source only), heists, side jobs, collectibles and secrets from guides, each checked against a second one. "What pays best" page |
| 15 | Things to find before a car can be taken (Thrax: 10 of 15 No Flusher tags), on the map, only when asked for | Done: 4 secrets and 13 more lists (`sources/finds/needs.json`): the Thrax, Cheetah 1010, Ahol Blista, Wyman's and Papa Audacity's vehicles, cheats |
| 13 | Host it on Vercel and keep updating it | Done: https://www.vicefinder.site (the user's own domain), updated by every push to the publishing branch |

## What to do next

1. Test the locator with **real** photos. So far it has only seen simulated ones (details below). Ask the user for two or three.
2. Reddit refuses Claude's web tools, so its tips can only come from threads or screenshots the user shares. Use guide sites otherwise, for vehicle spots, trackers and corrections (request 7), and fill the 18 vehicles whose tracker is unknown.
3. More vehicle filters if data allows: number of seats, trunk slots, drivetrain, Key Cloner needed, chapter available, sell price.

## Files

| Path | What it is |
|---|---|
| `README.md`, `CONTRIBUTING.md`, `LICENSE`, `docs/` | For visitors on GitHub. MIT for the code only; `README.md` lists what it does not cover |
| `site/index.html` | The app: HTML and one script. **Edit this file directly**, it is not generated |
| `site/style.css` | All styles of the app |
| `site/play.js`, `play.css` | "Where in Leonida?", the daily five-photo game, and Dare a friend. Loaded only when opened |
| `site/share.js`, `share.css` | Pictures to share: film poster, car, card and secret pictures, the lights map, the game result. Loaded only when opened |
| `site/cuts.json`, `site/car/` | Cut-out vehicles: `cuts` by name `[file, width, height, hue/2, saturation]`, `best` for Ride of the day, `marks` (landmark photos on the map), `sets` (cover photo per card set) |
| `site/th/` | Small versions of the landmark photos. From `tools/8_small_pictures.py` |
| `tools/cars/` | How the cut-outs in `site/car/` were made, kept for reference: `studio_1` to `studio_3` (studio pictures), `cut_game.py` (from game photos), then `repair.py do` and `finish.py` (hand repairs, index). They expect a work folder with the photos, `./build` and `./up`. Two pictures, Dragonfly Volatus and Sweet Land Caddy, are from an older set because it was better |
| `site/n/` | Night version of `site/g/`, same file names. From `tools/7_night_tiles.py` |
| `site/fonts/` | Barlow and Big Shoulders (Google Fonts, open licence) |
| `site/meta.json` | Pin groups, pin types, area names, towns |
| `site/places.json` | 8,901 pins: `[name, typeIndex, x, y, areaIndex, note, key?]` |
| `site/guide.json` | Secrets guide: `t` title, `w` when, `h` steps, `r` reward, `p` pin keys, `o` 1 if the stops have an order, `n` and `k`: how many of what must be found before the car opens (`needs()` in the page), `c` what you get, `e` the pin where you get it, `d` what to do with each. New secrets go to the end: links hold the number |
| `site/vehicle-models.json` | `[name, class, speed, accel, handling, offroad, tracker, registerCost, oneOff, ratingsAreFromBaseModel]` |
| `site/vehicles.json` | `areas`, and `pts`: `[modelIndex, x, y, areaIndex, flag?, oldPlace?]`. Flag 1 Randy's Wish List, 2 Moses, 3 approximate. `oldPlace` (`x:y`) stays in the key of a spot whose place was corrected, so nobody loses a tick |
| `site/extra.json` | Loaded with the photos, after the first screen: `ones` (one-offs: set, how to get it, what it needs, code, edition, secret), `kit` and `tuned` (faster with parts), `needs` (what finding things gives). From `tools/3_vehicles.py` |
| `sources/finds/` | Found in December 2026, with sources in each file: `standouts.json` (one-offs, exact places, sets), `ratings.json`, `tuned.json`, `pins.json`, `secrets.json`, `needs.json`. Read by tools 2, 3, 4 and 9. Edit these, not the files in `site/` |
| `site/t/` | Base map tiles, 2048 px WebP, `{zoom}_{x}_{y}` |
| `tools/1_places.py`, `2_secrets.py`, `3_vehicles.py` | Regenerate all JSON. **Always run all three, in order**: each builds on the last. Checked: they reproduce the current files exactly |
| `site/photos.json`, `site/p/` | Photos and tips. `pins` by pin key: `[file, tip, near?]`, `models` by name `[file, kind, other?]` (kind 1: borrowed from the regular version or, with `other`, from that other one-off; the page and the read pages say so), `spots`, `marks` (landmark buildings). From `tools/4_photos.py` |
| `site/og.jpg`, `icon-*.png`, `app.webmanifest` | Preview picture for shared links, home screen icon. From `tools/10_preview.py`. The address of `og.jpg` in `index.html` is fixed: change it if the site moves |
| `site/cars/`, `cards/`, `secrets/`, `banks/` and the other folders with an `index.html` | 453 pages to read, for search engines, shared links and people without JavaScript. **Made by `tools/11_pages.py`, never edit them by hand.** Also made by it: `site/m/` (small maps, and in `m/r/` small copies of the photos for the lists), `site/og/` (preview pictures), `move.js` (copy of the script at the top of `index.html`), `sitemap.xml`, `robots.txt`, `404.html`, and the text between `<!--pages:start-->` and `<!--pages:end-->` in `index.html` |
| `site/page.css` | The one style sheet of those pages. Edit it directly |
| `tools/11_pages.py`, `pages.json` | Makes them from the JSON files. Run it **last, after `9_money.py`, and after every change to the data, to `page.css` or to the sources panel in `index.html`**: `python3 tools/11_pages.py` (Playwright and Pillow; a full run takes about two minutes, later runs only do what changed). `--text` skips the preview pictures, a number such as `45` stops drawing them after so many seconds and goes on next time. `pages.json` remembers what the script made: it removes only those files, and a page gets a new date only when its content changed |
| `tools/sharpen.py` | Enlarges the small 320x180 photos four times. Run it before `4_photos.py`, which takes its output folder as third argument. Takes about an hour, can be stopped and started again. Give the same folder to `9_money.py` as second argument |
| `sources/photo-review.json` | What reviewers said about each photo. `4_photos.py` never uses `drop`, `wrong` and `adult`, prefers `star` and avoids `weak`. Photos that are there already are kept, `--all` draws every one again. `game` marks photos fit for a guessing game |
| `site/tips.json` | Hand-written tips: `types` by pin type, `names` by vehicle or pin name, `vehicle` for any locked car. Only facts that guides agree on |
| `site/money.json` | What places pay: `pins` by pin key `[least, most, how, security]`, `cars` (name, least, most, sure, buyer, cost to register), `types`, `heists`, `work`, `secrets`, `fences`, `more` = 48 places with money that `places.json` does not have (hidden cash, two banks, some safes). From `tools/9_money.py` (run last), which also explains the codes; the guide figures and their sources are in `sources/money/`. The page adds `more` to its pins as it loads |
| `site/roads.json`, `site/route-worker.js` | Road network and the route finder. From `tools/5_roads.py`; add `--trace` to redo `sources/openmap/links.json` from `sources/day.npy` (about 70 s) |
| `site/g/` | Second map style, close to the in-game look. From `tools/6_game_tiles.py` |
| `sources/openmap/` | Roads, land and place list from Leonida-Map, landmarks from GTADB |
| `vercel.json`, `.vercelignore` | Hosting: serves `site/` as it is, no build |
| `tools/stitch_base_map.py`, `cut_tiles.py` | Regenerate the tiles. Needs the GTADB repo, see below. Rarely needed |
| `sources/` | Raw input data |
| `site/locate-worker.js`, `loc.wasm`, `ref.json` | The photo locator, copied from `locator/`. **Change them in `locator/`, then copy**. `ref.json` is `ref.bin` as `{"base64":"..."}`. The smoke test fails if they differ |
| `locator/` | The photo locator: source, tests |
| `tools/photo-map.jpg`, `photo-not-map.jpg` | Simulated photos for the smoke test. The second is the first one mirrored |

Tracker codes: `N` none, `S` standard, `A` advanced, `V` varies or guides disagree, `M` military, `?` unknown.

## How the app works

- **Coordinates:** the game's own metres, x east, y north. The tiles cover x -12288..4096 and y 12288..-9216. Zoom 4 is 1 px per metre.
- **Map:** a small custom canvas engine (pan, pinch, wheel, inertia, tile cache, pins). No Leaflet. Small pins are drawn in batches by colour so thousands stay smooth.
- **Search:** `search()` matches word starts across name, type, group and area, then falls back to edit distance for misspellings, then to partial matches. A town in the query boosts pins in that town.
- **Also found by search:** secrets, lists to tick off and pages such as Fastest cars (`xtra()`). A number such as `9.2` is taken as a speed.
- **Lists to tick off** (`needs()`): the order is made when the list opens and stays while it is open. A route started there comes back to it, and "Done, next one" goes on to the nearest one left.
- **What is drawn:** `vlist` (vehicle view) wins over `hits` (search or guide), which wins over `on` (chosen pin types).
- **First screen:** with nothing chosen (`plain()`), the map shows photos of landmarks instead of thousands of dots.
- **Sheets:** one bottom sheet (left panel on desktop) driven by `show(mode, title, sub, html, small, options)`. It stops at `peek`, `half` or `full` (`snap()`). Pages about one thing (`det()`) show a picture on top (`top()`, `popOf()`) and four buttons at the bottom (`acts()`, `wire()`). `back` and `ret` hold what the close button returns to. The phone's back button closes one page, in the same way as Close (`closeIt()`): every page that opens over another one has its own step in the history (`steps()`, `deep`, `lvl`), and a list comes back where it was left (`left`).
- **Links:** `#car/<name>`, `#pin/<key>`, `#place/<key>`, `#secret/<number>`, `#need/<number>`, `#cash`, `#play`, `#dare/...`, `#film`, `#cars`, `#cars/<preset number, tracker code or all>`, `#secrets`, `#set/<pin types or groups, with commas>` open that page (`byHash()`). Build them with `link()`: it uses the page's own address, except on any `vercel.app` address, where it gives `https://www.vicefinder.site/`: some of those ask visitors to log in.
- **Pages to read:** every secret, and every vehicle with a picture and two of rating, tracker and price, has its own page. The rule is `paged()` in `index.html` and `page` in `tools/11_pages.py`; the smoke test compares them. Share buttons give out that page, everything else a `#` link. All old `#` links keep working. A visitor who comes from such a page gets back to it with one Back (`enter()`, `land`).
- **Rules for those pages:** facts only from the JSON files, unknown stays "not known", steps and story missions stay in `<details>` with `data-nosnippet`, "all" only where our count is the usual one (cards, stunt jumps, doubloons, No Flusher tags), codes and mission names never outside `<details>` (the smoke test checks the ones we know), and we say what we do not know, not what nobody knows, addresses never change once published.
- **Game and share pictures:** `layer(what, argument)` loads the file and hands it `api()`. They never touch the page's own variables.
- **Found list:** on claude.ai it is saved to the viewer's private database through `window.claude.use('db')`. Anywhere else it falls back to localStorage without any change. If you host it elsewhere and want syncing, replace that one block. Keys look like `type:x:y` and `veh:name:x:y`: **do not change them**, or people lose their ticks.

## Photo locator

- `loc.cpp`: SIFT-style features, brute-force matching with SIMD, then a vote for scale, rotation and position, then a homography. No libraries.
- `ref.bin`: 45,000 features from the map, 70 bytes each. Made from GTADB "day" tiles.
- It works on local features, so hidden, unexplored or covered parts are ignored, and it needs only some of the map to be visible.
- **Tested:** 40 of 40 right in the native build and 12 of 12 in a browser, about 1 to 2 seconds each on a desktop CPU. Test photos were simulated: tilt, rotation, glare, screen pattern, blur, JPEG, random pins, HUD panels, day and night map styles, and up to 55% of the map hidden. One random non-map image was correctly refused.
- **Not tested:** real photos, real phones, the look of the game's own unexplored areas, or the round minimap. It is meant for the full pause-menu map.
- `ok` is decided by `trust()` in `locate-worker.js`: at least 10 agreeing features, in at least 8 parts of the photo, **and** a believable shape (not folded, mirrored, squashed or stretched). Counting alone is not enough: without the shape check, about 4 in 10 mirrored maps were accepted as certain.
- `locator/test_trust.py` checks this with map photos and mirrored ones. Run it after any change to the engine or the rule. Last result on samples not used for tuning: 128 of 130 map photos found, 2 refused, 0 wrong; 0 of 190 mirrored maps accepted. 100 unrelated pictures and crops: 0 accepted.
- **In the page:** "Where am I?" opens a sheet with tips, then the photo is matched in the worker (loaded on first use, 4 MB). The result shows the photo; the player taps their arrow, with a magnifier while pressing. Until they tap, the pin says "Middle of your photo", not "You are here". A refused photo gives tips, never a guess. The photo is never uploaded or stored.
- Rebuild the module:

```
pip install ziglang
cd locator && python3 -m ziglang c++ -target wasm32-wasi -mexec-model=reactor -O3 -msimd128 -ffast-math -fno-finite-math-only -fno-exceptions -fno-rtti \
 -Wl,--export=alloc,--export=release,--export=load_ref,--export=features,--export=match_begin,--export=match_step,--export=locate,--export=out -Wl,--strip-all -o loc.wasm loc.cpp
```

- `sim.py` and `test_native.py` make fake photos and rebuild `ref.bin`. They need `sources/day.npy` and `sources/night.npy`, 0.5 px per metre BGR images covering the same area as the tiles. They are left out because of their size. Make them by stitching zoom 4 tiles, columns 8 to 39 and rows 8 to 49, from GTADB (`maps/tiles/6/day`) and from https://github.com/M2AF/Leonida-Map (`public/tiles/night`). Native build: `g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -o loc.so loc.cpp`.

## Sources and credit

Keep the credits in the page ("Fan map, sources").

| Data | Source | Terms |
|---|---|---|
| Base map (YANIS v18 community map), buildings | https://map.gtadb.org, repo github.com/rolux/gtadb.org | CC BY 4.0 |
| Collectibles, vehicles, weapons, loot boxes | https://jeanropke.github.io/GTAVIMap/ | Its data may be reused, its source code may not |
| Stores, notes, sorting | https://gta6help.com/map/data/ | CC BY 4.0 |
| Ratings | https://meowdb.com/gta6/best-cars and guide sites | Facts, credited in the page |
| Trackers and fees, one-off sets, tuned speeds | gtacarclub.app, conquestcapped.com, howtovideogame.com, gtaboss.gg, gtabase.com, allthings.how | Facts, credited in the page |
| Money | Robbery takes: Leonida-Map (CC BY 4.0). Prices and payouts: guide sites named in `sources/money/` | Facts, credited in the page |
| Secret steps | sixshore.com, strategyguides.app, rarethief.com, grandtheft.fyi | Rewritten in our own words |

To fetch the base map repo without its 5 GB: `git clone --depth 1 --filter=blob:none --no-checkout https://github.com/rolux/gtadb.org sources/gtadb`, then use sparse checkout for `maps/tiles/6/yanis,18/*`.

**Pictures:** game screenshots belong to Rockstar Games and Take-Two; the page credits them. Never use pictures from before the release on 19 November 2026: GTADB also holds leaked development footage, and `tools/4_photos.py` filters it out by date and size. Keep that filter.

## Known limits

- Routes follow roads traced from the community map, so the game's own GPS may choose others. A few roads are not joined.

- The base map is drawn by the community, so some streets differ from the game. Pin positions are the game's.
- One one-off has an approximate spot (flag 3): KD's SFB 1000. Four come from a job and have no place at all: AudaCity Sanchez, AudaCity Sandking, Cellerica Caddy, Yago's Elegy.
- Many of the newer ratings, trackers and prices come from one vehicle database only. Where it disagreed with what we had, ours stayed.
- Tuned speeds (`tuned.json`) are only the ones somebody tested or saw. Do not calculate others.
- Regular cars are possible spawn points, not guaranteed.
- Guides disagree on some trackers and ratings. The '96 Infernus is listed at both 7.1 and 8.6 speed; the page uses 7.1.
- The secrets came from guides, not from playing.

## Design rules used

Look: film posters. Huge condensed names (Big Shoulders 700 to 900, capitals), Barlow for reading, cut-out cars over sunset colours, a map that glows at night. Deep navy or pale grey-blue panels, raspberry (#d4124f) for actions, signal yellow (#ffd23f) for tips and stamps.

**Everything is square-cut: no circles, no pills, no rounded corners, also on the map and in shared pictures.** The smoke test checks it. A 14 px cut corner is the only ornament. Icons are 24 px, 2.2 px lines, square ends.

Layout: thumb first. Main actions sit at the bottom, a tapped car shows speed, tracker and price at once with the map still visible above. Never lead with a dark or blurry photo when a cut-out exists; without any picture, show the name in big type. Light and dark both work: CSS uses light values and `:root[data-dark]` for dark ones, never `light-dark()`, which older iPhones lack. Touch targets are at least 44 px, text at least 14 px (captions 13). Tips and secret steps stay hidden until pressed. Plain words, no jargon.

## Hosting on Vercel

Project `gta6-locator`, linked to this GitHub repo. Domains: `www.vicefinder.site` is the main one, `vicefinder.site` forwards to it. Ticks are stored per address, so the two old addresses, `gta6-locator.vercel.app` and `gta6guru.vercel.app`, serve the same page: its first script packs their ticks into the link (`#move/...`) and passes them on. Do not turn them into plain redirects in Vercel, or people lose their ticks. Visits: Vercel Web Analytics (Analytics tab of the project); the page drops everything after `#` before it is sent. A push to its production branch (set in the Vercel project, currently `claude/blissful-mccarthy-hj2bfz`, which `master` follows: push to both) goes live by itself. So run `tools/smoke.py` before every push. If you deploy with the command-line tool instead, use `--archive=tgz`: thousands of separate uploads trip Vercel's security check.

## If you republish to claude.ai

Artifact slug `c4db7aff-5639-431c-a94f-4ec2af3af8f9`. It declares `db` and `user`. Files load only from the artifact itself, cdnjs, jsDelivr, unpkg and Google Fonts. Remote images are blocked, which is why the tiles are included. `.wasm` works. `.bin` files do not: the page's fetch gets a 415, so the reference is base64 in `ref.json`.
