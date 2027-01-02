# SeedSwap (unofficial personal fork)

English | [简体中文](README.md)

> This is a fork of [Hinoaaaaaf212/SeedSwap](https://github.com/Hinoaaaaaf212/SeedSwap) for personal use, based on upstream **v2.1.0**, with a small set of fixes and Chinese/English UI localization. **Not an official release.**

Play Switch 1 and Switch 2 games on a Switch 2. SeedSwap runs them in place of Seedsow Lullaby or
another game you have installed, or puts them on the HOME menu with their own icon.

Needs firmware 23.0.1 and kaiHEN 1.0.0 or newer. kaiHEN 20261201.1, the release before it, still works too.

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
- Takes [`.nsd`](https://github.com/Ben216k/NSD) dumps too.
- Puts a game on HOME straight from a computer over USB (`.nup`, `.nsd`, `.nsp`, `.nsz`, `.xci`, `.xcz`).
- Builds mods into a game (romfs, exefs and patch folders, as for Atmosphère).
- Updates itself when you ask it to.

## Changes in this fork (v2.1.0-patched-2)

- **`state.ini` truncation fix with many hosts**: with many hosts (e.g. 40), selecting a host is now saved instead of jumping back to the first one on reload, and games no longer crash from HOME because of a broken host mapping. Existing truncated entries and half-written IDs are repaired automatically.
- **Direct HOME streaming for bundled-DLC NUPs**: when a NUP's files are in HOME order, installing a game with DLC writes its data straight into HOME without an extra library copy, cutting SD card usage and install time; NUPs that don't meet the order still install safely the usual way. You can also rearrange a NUP's file order on a PC beforehand for streaming installation without falling back.
- **Runtime Chinese/English UI**: switches by console language at startup; all `zh-*` languages show Simplified Chinese, everything else shows English; `app_log` diagnostics stay strictly in English. The new streaming install prompts and SD-card drive labels are translated as well.
- **MTP UTF-16LE descriptions and Chinese drive labels**: fixes garbled Chinese drive/device names shown in Windows Explorer; the SD-card install drive reads "添加到 HOME（SD卡）" or "添加到 HOME（SD卡，较慢）".
- **HOME icon cache fixes**: caches the icon for SD-card `.nup` HOME installs, and falls back to the HOME icon cache when a Library entry of the same ID has no icon.
- **Windows MTP false-error fix**: briefly retains attributes for a just-received file that has already been consumed by installation, so Windows' post-transfer `GetObjectInfo` no longer reports a false "transfer failed".
- **Stale USB status notice fix**: clears the "Received. It goes on HOME once nothing else is being sent." transfer notice once queued items are handed to the UI or USB starts/stops, so it no longer lingers after installation.

Upstream PRs #95, #96, #105 and #106 are already in v2.1.0 and are no longer carried separately here.

## Credits

The `state.ini` truncation issue with many hosts was discovered by **c67856**, a member of tekqart, who also proposed the initial fix direction. Thanks for the report and analysis.

## Build it yourself

GitHub Actions builds `seedswap.nro` on every push and checks it against `SHA256SUMS.txt`. To build it
yourself, see `seedswap/README.md`.

## What's in this repository

| Path | What |
|---|---|
| `seedswap/` | SeedSwap's source, `plugin/`, its kaiHEN plugin for games on the HOME menu, and `standin/`, the module that answers services a game's host doesn't allow |
| `assets/` | Localization dictionary and CJK font atlas generators (fork-only) |
| `images/` | the screenshots above |

## Licences

- **GPL-2.0 (`LICENSE`)** for everything here except the parts below.
- **MIT or public domain:** `seedswap/source/vendor/stb_image.h`, `seedswap/source/vendor/stb_image_write.h`.
- **MIT:** `seedswap/source/vendor/nsd/`, the library of [NSD](https://github.com/Ben216k/NSD) (its `LICENSE`).
- **GPL-2.0:** `seedswap/source/vendor/zstd-zbic/`, Zstandard with Atmosphère's changes (its `NOTICE`), and
  `seedswap/source/vendor/libhaze/`, the MTP responder library derived from Atmosphère's haze.
- **Ubuntu font licence:** `seedswap/source/font_data.c` and `seedswap/assets/fonts/`
  (`licenses/UBUNTU-FONT-LICENCE.txt`); Chinese glyphs are rasterized from Microsoft YaHei.
- **Built into the NRO from the toolchain:** json-c, MIT (`licenses/JSON-C-LICENCE.txt`), and zlib
  (`licenses/ZLIB-LICENCE.txt`).

## Credits

| Who | Project |
|---|---|
| ouncebrew | kaiHEN, libounce, ounce-devkit |
| Atmosphère-NX | Zstandard with ZBIC, haze/libhaze |
| Olmectron | nx2-flow's service stand-in (`seedswap/standin/`) |
