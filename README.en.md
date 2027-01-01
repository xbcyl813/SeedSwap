English | [简体中文](README.md)

# SeedSwap

> [!IMPORTANT]
> **Unofficial patched build · `v1.13.0-patched-4`**
> The `my-patched` branch of this fork is based on upstream [Hinoaaaaaf212/SeedSwap](https://github.com/Hinoaaaaaf212/SeedSwap) **v1.13.0** (`de918a3`) plus four fixes not yet merged upstream and a **runtime Chinese/English UI**. **This is not an official release.** Use `seedswap.nro` from [this patched release](../../releases/tag/v1.13.0-patched-4) (SHA256 `3ce73be63365e757867d9dfcba0aaef943df80cf02c041935ee017f48efa2c1f`); for official builds, refer to the [upstream repository](https://github.com/Hinoaaaaaf212/SeedSwap) and [upstream releases](https://github.com/Hinoaaaaaf212/SeedSwap/releases), and switch to the official build once these PRs are merged. Branch conventions are documented in [LOCAL-MAINTENANCE.md](LOCAL-MAINTENANCE.md).

## What this patched build changes (vs. upstream v1.13.0)

| Upstream PR | Fix |
| :-- | :-- |
| [#87](https://github.com/Hinoaaaaaf212/SeedSwap/pull/87) | Fix capacity prebuild check for streaming direct HOME installs of Switch 2 native (ZBIC) games |
| [#90](https://github.com/Hinoaaaaaf212/SeedSwap/pull/90) | **OrderedSink monotonic streaming**: NUPs with bundled DLC stream into HOME in physical order without `romfs.bin.part` or a full RomFS copy on the microSD card, eliminating double space usage and slow fallback installs; also replaces the stale `0x202` directory error in fallback precheck logs with a clear non-monotonic layout message |
| [#95](https://github.com/Hinoaaaaaf212/SeedSwap/pull/95) | Make the `nn::ngc::ProfanityFilter` stub state self-consistent, fixing player name input wrongly rejected as "invalid input" or "contains inappropriate text" in games such as STORY OF SEASONS: Grand Bazaar |
| [#96](https://github.com/Hinoaaaaaf212/SeedSwap/pull/96) | Cache the NUP icon for direct HOME installs to `<SS_ROOT>/home/<app_id>/icon.jpg`, fixing initials tiles in SeedSwap's HOME tab (oversized icons such as Stardew Valley's 200 KB are shrunk to ≤128 KB first) |

> If a game's NUP layout is itself non-monotonic, it will still fall back to `romfs.bin.part`; use [NupEditor](https://github.com/xbcyl813/NupEditor) "Game File Reorder" to output a `_reordered.nup` (leaving the original untouched) and stream-install that file to avoid the fallback.

### New in this build: runtime Chinese/English UI (`local:` private change)

- At startup, libnx `setInitialize()` / `setGetSystemLanguage()` + `setMakeLanguage()` detects the console language: all `zh-*` locales (Simplified/Chinese, ZHCN/ZHTW) show **Simplified Chinese**, all other locales show English. No toggle — it follows the console language automatically.
- UI strings go through `tr()` and a binary-searched dictionary (`seedswap/source/i18n_zh.c`, generated from `assets/zh_dict.tsv`) sorted in C `strcmp` byte order, covering USB install, direct HOME install, conversion, DLC/patches, VFS and low-level errors; `app_log` diagnostics stay in English.
- CJK glyphs are generated on demand from Microsoft YaHei by `assets/build_fonts.py` and merged into all 6 font sizes on a shared baseline (punctuation sits at the lower right); `gfx.c` adds per-character CJK line wrapping.
- MTP storage/device descriptions are converted via `UTF8toUTF16()` in `vendor/libhaze` before being sent as UTF-16LE, so Chinese drive names no longer show as mojibake in Windows.
- To regenerate: `python assets/build_i18n.py && python assets/build_fonts.py`, then build as below.

### New in this build: kaiHEN 1.0.0 compatibility and HOME/MTP stability (`local:` private changes)

- **kaiHEN 1.0.0 compatibility** (backport of unmerged upstream PR #106): HEN protocol version rises to 15 and command 28 is reused by `AddGameModules` instead of returning `HEN_UNKNOWN_COMMAND`. `plat_layeredfs()` now queries `HEN_GET_STATUS` first and skips the command 28 probe for protocol >= 15, taking the `seedswap-sig.nso` plugin path and fixing the "version unsupported" error when adding games to HOME on kaiHEN 1.0.0 (upstream issue #103).
- **HOME tab icon cache fixes**: NSP/XCI and SD-card `.nup` direct HOME installs now write `<SS_ROOT>/home/<app_id>/icon.jpg`, and the reader falls back to this cache when a Library entry with the same ID has no icon — fixing initials tiles for Switch 1 games installed to HOME from NSP/XCI.
- **Windows MTP false-error fix**: briefly retains attributes for a just-received file that has already been consumed by installation, so Windows' post-transfer `GetObjectInfo` no longer returns `ResultPathNotFound` and reports a false "transfer failed"; `app_log` diagnostics stay strictly in English.
- **Stale USB status notice fix**: clears the "Received. It goes on HOME once nothing else is being sent." transfer notice once queued items are handed to the UI for installation, and on USB start/stop, so it no longer lingers after the game is installed and you switch tabs (an upstream behavior).

**Build & verification**: compiled with the CI `ounce-devkit` toolchain (`-Wall -Wextra -Werror`), `sha256sum -c SHA256SUMS.txt` gate passed; `v1.13.0-patched-1` was hardware-verified on Silksong, Stardew Valley, Grand Bazaar, Culdcept BEGINS, DAVE THE DIVER, Super Mario Bros. Wonder, Donkey Kong Bananza, DD2 and others; `v1.13.0-patched-3` added the bilingual UI, completed install-progress strings, fixed dictionary sorting and MTP UTF-16LE drive-name encoding; `v1.13.0-patched-4` is an experimental prerelease adding kaiHEN 1.0.0 compatibility, HOME tab icon cache fixes, the Windows MTP false-error fix and the stale USB status notice fix.

**Usage**: download `seedswap.nro` from [v1.13.0-patched-4](../../releases/tag/v1.13.0-patched-4) and copy it to `SD:/switch/seedswap.nro`; everything else follows the upstream instructions below and [INSTALL.md](INSTALL.md).

**Branches**: `main` is byte-for-byte identical to upstream `main` (fast-forward only, no local commits) and is used to submit clean PRs; all four fixes above were submitted as individual upstream PRs, and `my-patched` will converge automatically via rebase once they are merged. The bilingual UI is a private-only change kept at the tip of `my-patched` with `local:` commits and is not submitted upstream.

Play Switch 1 and Switch 2 games on a Switch 2. SeedSwap runs them in place of Seedsow Lullaby or
another game you have installed, or puts them on the HOME menu with their own icon.

Needs firmware 23.0.1 and kaiHEN 1.0.0 or newer.

> [!WARNING]
> **SeedSwap can brick your console.** It's rare, but it can happen. It runs under kaiHEN, with full
> access to the system, and changes saves and files on the SD card. Use it at your own risk.

> [!CAUTION]
> **Nintendo can ban your console.** Putting games on the HOME menu installs games Nintendo didn't sign
> and patches the system so they start. That is the kind of thing Nintendo bans consoles for. Keep the
> console offline, and use it at your own risk!!

| | |
|---|---|
| ![SeedSwap's Library](images/library.png) | ![Converting a dump on the console](images/convert.png) |
| ![Choosing the HOME icon for a game](images/home.png) | ![Picking a host](images/hosts.png) |
| ![Saves and backups](images/saves.png) | ![Mods](images/mods.png) |

*Screenshots from the PC preview. The users are made up.*

## Get started

All you need is **`seedswap.nro`** from the [latest release](../../releases/latest).

1. Start kaiHEN 1.0.0 or newer the way you already do: with rushinz's
   [seedsow-semi-untethered](https://gitlab.com/rushinz/seedsow-semi-untethered) (Seedsow Lullaby),
   kurumuz's [ns2jb](https://gitlab.com/kurumuz/ns2jb) (SmileBASIC 4) or a CivSwitch-based tool.
2. Copy `seedswap.nro` to `SD:/switch/seedswap.nro`.
3. Hold **R** while you start a game, and open SeedSwap in the Homebrew Menu.

**[INSTALL.md](INSTALL.md)** has the details.

> **Use only your own games and keys.** This repository has neither. Don't download them.

## What it does

- Converts your game dumps on the console, with their updates and DLC.
- Switches between games. Each game keeps its own save.
- Runs your games in place of Seedsow or any game you have installed (the host).
- Puts a game on the HOME menu with its own icon, on the SD card or in system memory, with its DLC.
- Puts a game on HOME straight from a computer over USB (`.nup`, `.nsp`, `.nsz`, `.xci`, `.xcz`).
- Builds mods into a game (romfs, exefs and patch folders, as for Atmosphère).
- Updates itself when you ask it to.

## Build it yourself

GitHub Actions builds `seedswap.nro` on every push and checks it against `SHA256SUMS.txt`. To build it
yourself, see `seedswap/README.md`.

## What's in this repository

| Path | What |
|---|---|
| `seedswap/` | SeedSwap's source, `plugin/`, its kaiHEN plugin for games on the HOME menu, and `standin/`, the module that answers services a game's host doesn't allow |
| `assets/` | bilingual dictionary (`zh_dict.tsv`), dictionary/CJK atlas generators, and base font data |
| `images/` | the screenshots above |
| `LOCAL-MAINTENANCE.md` | branch conventions for this patched fork |

## Licences

- **GPL-2.0 (`LICENSE`)** for everything here except the parts below.
- **MIT or public domain:** `seedswap/source/vendor/stb_image.h`, `seedswap/source/vendor/stb_image_write.h`.
- **GPL-2.0:** `seedswap/source/vendor/zstd-zbic/`, Zstandard with Atmosphère's changes (its `NOTICE`), and
  `seedswap/source/vendor/libhaze/`, the MTP responder library derived from Atmosphère's haze.
- **Ubuntu font licence:** the original Latin/symbol glyphs in `seedswap/source/font_data.c` and
  `seedswap/assets/fonts/` (`licenses/UBUNTU-FONT-LICENCE.txt`). The Simplified Chinese CJK glyphs added
  by this fork are rendered on demand from Microsoft YaHei for private use only; do not include them in an
  official distribution.
- **Built into the NRO from the toolchain:** json-c, MIT (`licenses/JSON-C-LICENCE.txt`), and zlib
  (`licenses/ZLIB-LICENCE.txt`).

## Credits

| Who | Project |
|---|---|
| ouncebrew | kaiHEN, libounce, ounce-devkit |
| Atmosphère-NX | Zstandard with ZBIC, haze/libhaze |
| Olmectron | nx2-flow's service stand-in (`seedswap/standin/`) |
