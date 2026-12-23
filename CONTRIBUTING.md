# Helping with ViceFinder

Thanks for looking in. This is a hobby project, so keep it easy and friendly.

## Without code

[Open an issue](../../issues/new) and say what is wrong or missing. For a place, give its name or the link you get from the Share button. For a price or a tracker, say where you saw it: in the game, or in which guide.

## With code

1. Fork the repository and make your change. The app is `site/index.html` and `site/style.css`, edited by hand.
2. Look at it on a phone-size screen, about 390 px wide, in light and dark.
3. Run the check: `pip install playwright && playwright install chromium && python3 tools/smoke.py`. It ends with "All good".
4. Open a pull request against `master` and say in a sentence or two what it does.

`CLAUDE.md` explains the files, the data and the design rules.

## A few rules

- **Nothing leaked.** Only pictures and facts from the released game, never from before 19 November 2026.
- **Facts need a source.** If guides disagree, show the range or "not known". No guesses.
- **Do not change the keys** of pins and vehicles (`type:x:y`), or people lose what they ticked.
- Everything on screen is square-cut: no circles, no rounded corners.
- Keep the credits.
- Code you send in is shared under the MIT license, like the rest of the code.
