# ViceFinder

An unofficial GTA 6 map that finds pretty much everything: secrets, heists, robberies, hidden cash, cards and cars.

**Try it: [vicefinder.site](https://www.vicefinder.site)**. It is free, needs no account, and is made for the phone next to your game.

![Four pages of ViceFinder on a phone: the map, a secret, what pays best, and a car](docs/screens.jpg)

I had Claude build this for fun while I was playing. If you find it helpful, you are welcome to help make it better.

## What it does

- Type anything, even misspelled, and the map flies there
- 41 secrets with steps that stay hidden until you ask
- What heists, robberies, hidden cash and cars pay
- All 480 collectible cards, treasure, safes, keypad codes, stunt jumps and more
- 542 vehicles and where they stand, with speed, tracker and price where known, and the kits that make some of them the fastest in the game
- What finding things unlocks: the Cheetah 1010 behind five murals, the Ahol Blista behind the street art, and more
- Routes by road, step by step
- "Where am I?": take a photo of your map and it looks for your position. The photo never leaves your phone
- A daily photo game: guess where in Leonida a picture was taken

## Help make it better

You do not have to write code. A wrong pin, a missing price or a better photo is just as useful: [open an issue](../../issues/new). To change something yourself, read [CONTRIBUTING.md](CONTRIBUTING.md).

These help most right now:

- Photos of a TV or monitor with the full in-game map open, to test "Where am I?" with real pictures
- Trackers and prices of vehicles that still say "not known"
- Pictures of the 80 vehicles that have none

## Run it

```
python3 -m http.server 8000 -d site     # then open http://localhost:8000
```

No build step, no framework, no keys. How everything works is written down in [CLAUDE.md](CLAUDE.md).

## License

The code is under the [MIT license](LICENSE): `site/*.html`, `*.js` and `*.css`, `site/loc.wasm`, `tools/` and `locator/`.

It does **not** cover the rest, which keeps the terms of its owners:

- Game screenshots and vehicle pictures (`site/p`, `site/th`, `site/car`, `site/og.jpg`, `docs/`): the game belongs to Rockstar Games and Take-Two
- Map tiles, positions, roads and notes (`site/t`, `site/g`, `site/n`, `site/*.json`, `sources/`, `locator/ref.bin`): see the credits below
- Fonts (`site/fonts`): Barlow and Big Shoulders, SIL Open Font License

## Credits

The map, positions and notes come from other fans. Thank you to [GTADB.org](https://map.gtadb.org) (CC BY 4.0), [Open GTA 6 Map](https://github.com/M2AF/Leonida-Map) (CC BY 4.0), [GTAVIMap by jeanropke](https://jeanropke.github.io/GTAVIMap/) and [GTA6Help](https://gta6help.com/map/data/) (CC BY 4.0). Prices, ratings and secrets were compared across the guide sites named in [CLAUDE.md](CLAUDE.md) and in the app under "Fan map, sources".

ViceFinder is a fan project. It is not affiliated with or endorsed by Rockstar Games or Take-Two. The game, its name and everything in the screenshots belong to them.
