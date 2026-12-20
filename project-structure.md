# How this repo works

AirBridge is one app on five systems, and all of them live here, in one repo. This is how it's laid out, what each branch is
for, how commits go in and how a release gets out. Partly so I don't forget, and partly so you know where to look if you
want to help.

## The folders

| | |
|---|---|
| `android/` | The Android app, Kotlin and Jetpack Compose. From 3.6.2 the same app runs on Android TV too. |
| `macOS/` | The Mac app, Swift and SwiftUI, with its widgets and share extension. |
| `iOS/` | The iPhone and iPad app, Swift, with its widgets, keyboard and share extension. |
| `windows/` | The Windows app, C# and WPF. |
| `linux/` | The Linux app, Rust and Slint. |
| `i18n/` | Every text in every language. One file per language, and `keys.json` lists every text the apps use. |
| `tools/` | `tools/i18n/build.py` puts the translations into every app. `tools/release/` sets the version and signs things. |
| `docs/` | [protocol.md](docs/protocol.md) is how the apps talk to each other; every app speaks the same one. Also [airweb.md](docs/airweb.md), [building.md](docs/building.md), [releasing.md](docs/releasing.md), [what-works-where.md](docs/what-works-where.md) and the test vectors. |
| `.github/` | The release pipeline and the release notes. |

Plus the README, [SECURITY.md](SECURITY.md) for reporting a vulnerability, and the license (AGPL-3.0).

## The branches

**`main`** is what you can download today. It gets one commit per round, when a release goes out: everything from that round,
squashed into one. In between, only small things that are true for the version that's out already go in, like a README fix.
That way main never promises something the apps people download can't do yet.

**`v3(all-os)`** is where the work happens. Every commit, of every app, in detail. If you want to know how something came to
be, or what changed since the last release, look here.

**`android`, `macos`, `ios`, `windows`, `linux`** have the same history, but each one holds only its own folder and only
the commits that touched it. Handy if you only care about one app. They catch up with `v3(all-os)` at the end of each round.

**`updates`** holds two files and nothing else: `updates.json` and its signature. The apps read them to find out about a new
version. Only the release pipeline writes them.

**`release-test`**: pushing to it runs the whole release pipeline as a dry run. Nothing gets published.

The tags (`v3.0` up to `v3.6.1`) mark each release.

## Commits

- Every commit on `v3(all-os)` starts with the folder it touches: `android:`, `macOS:`, `iOS:`, `windows:` or `linux:`.
  `repo:` is for the root and for things that go across apps, like translations, docs and the README.
- One app per commit, so the prefix tells the truth.
- The message says what changed for the person using it, in a plain sentence. Not "refactor X".
- If it fixes an issue, the number goes in the title, and whoever reported it gets the credit:
  `macOS: … no longer freezes the Mac (#49, reported by @VSZ2020)`. No "closes #49"; I close the issue myself once the fix is
  pushed.
- On the app branches the prefix is dropped, since on `android` everything is Android anyway. `main`'s round commit has none
  either.

## Pull requests

How to start, and what makes a good one: [CONTRIBUTING.md](CONTRIBUTING.md).

I read every pull request fully before it goes in, and nothing gets merged on its own. When it goes in, your commits stay
exactly as you made them, so GitHub shows it as merged and you're in Contributors. On top of them comes one merge commit,
`[by @you] your message`, on `main` and on `v3(all-os)`. Russian (@DaniilMorozov) and Korean (@heyroocoke) came in like
that.

For a translation, edit `i18n/<language>.json` and run `python3 tools/i18n/build.py`. It fills in every app, AirWeb and
Android's own texts, and tells you what's still missing.

## A round, start to finish

1. Work goes into `v3(all-os)`, commit by commit.
2. I test it on real devices: my phone, my Mac, a Windows PC and Linux in a VM. Not just "it builds".
3. `tools/release/set_version.sh 3.7.0` puts the version in every app. The number inside every app is the release number,
   always.
4. `v3(all-os)` gets squashed into `main` as one commit, and its files are exactly `v3(all-os)`'s.
5. The app branches catch up.
6. The release goes out (below).

## Releases (CI/CD)

One workflow does it all: [.github/workflows/release.yml](.github/workflows/release.yml). I start it by hand on GitHub,
under Actions › Release › Run workflow, and give it the version, a sentence for the update card, and which systems get that
card. It's a dry run unless I untick it.

It runs every test and builds the seven downloads: the APK, Windows x64 and ARM64, the Mac DMG, Linux x86_64 and aarch64,
and the iPhone IPA. It starts the Windows, Mac and Linux apps on real machines, signs everything, and only then publishes all
of it at once. If anything fails, nothing goes out.

- **The Android APK** I sign myself, at home, with my own key (Android Studio › Generate Signed APK).
  `tools/release/signed_apk.sh` checks it and leaves it in a draft release, where the workflow picks it up. The key never
  leaves my Mac.
- **The update list** (`updates.json` on the `updates` branch) is signed with the release key. The apps only trust a list
  signed by it, so nobody can push a fake update.
- **Updating itself:** the apps check once at start and, on a computer, once a day. They offer only a higher version, and one
  click installs it.

There's no automatic build on every push or pull request yet. Pull requests get built and tested by hand before they go
in. The details are in [releasing.md](docs/releasing.md).

## Outside this repo

- **Homebrew:** [ShazanZaidii/homebrew-tap](https://github.com/ShazanZaidii/homebrew-tap), for the Mac.
- **AltStore:** the source for the iPhone app is on my website, at
  [shazanzaidi.com/airbridge/altstore](https://shazanzaidi.com/airbridge/altstore/).
- **The website** lives in its own repo.

For now I update the Homebrew cask and the AltStore source by hand after each release.
