# Contributing

Thanks for wanting to help. A translation, a fix, a feature, testing on a device I don't have: all of it is welcome.

## Start from `v3(all-os)`, not `main`

`main` only has what's already released. The work happens on `v3(all-os)`, so start from there and open your pull request
against it. When you open the pull request on GitHub, set **base** to `v3(all-os)`.

```
git clone https://github.com/<you>/AirBridge
cd AirBridge
git checkout 'v3(all-os)'
git checkout -b my-change
```

The quotes are needed because of the brackets in the name.

Already started from `main`? Move your work over before opening the pull request:

```
git remote add upstream https://github.com/ShazanZaidii/AirBridge
git fetch upstream
git rebase --onto 'upstream/v3(all-os)' upstream/main my-change
```

If the only conflicts are in the generated word lists (`Words.json`, `words.json`, `airweb.html`), take either side and run
`python3 tools/i18n/build.py`; it writes them again.

## A good pull request

- One thing per pull request. Two small ones are easier to read than one big one.
- Say how you tested it, and on what: which phone, which OS and version. "It builds" isn't tested.
- Write commit messages as a plain sentence of what changed for the person using AirBridge. If you can, start with the folder
  it touches: `android:`, `macOS:`, `iOS:`, `windows:`, `linux:`, or `repo:` for anything across apps.
- [project-structure.md](project-structure.md) explains the folders, the branches and how releases work.

## Translations

Every text lives in `i18n/<language>.json`. Change or add yours there, then run `python3 tools/i18n/build.py`. It fills in
every app and AirWeb, and tells you what's still missing. Android's own texts are in
`android/app/src/main/res/values-<language>/`.

Adding a whole new language? Do it the way Korean came in: [#48](https://github.com/ShazanZaidii/AirBridge/pull/48).

## Bugs and ideas

Open an [issue](https://github.com/ShazanZaidii/AirBridge/issues). For a security problem, don't: report it privately, as
[SECURITY.md](SECURITY.md) explains.

## What happens next

I read every pull request fully before anything goes in, so give me a few days. When it goes in, your commits stay exactly as
you made them, so GitHub shows it as merged and you're in the Contributors list.
