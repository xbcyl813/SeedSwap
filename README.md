简体中文 | [English](README.en.md)

# SeedSwap

> [!IMPORTANT]
> **非官方自用修改版 · `v1.13.0-patched-4`**
> 本 fork 的 `my-patched` 分支基于上游 [Hinoaaaaaf212/SeedSwap](https://github.com/Hinoaaaaaf212/SeedSwap) **v1.13.0**（`de918a3`），整合了 4 项尚未合并到上游的修复与**运行时中英双语界面**，**不是官方发布**。请使用 [本修改版 Release](../../releases/tag/v1.13.0-patched-4) 的 `seedswap.nro`（SHA256 `3ce73be63365e757867d9dfcba0aaef943df80cf02c041935ee017f48efa2c1f`）；官方版本请以 [上游仓库](https://github.com/Hinoaaaaaf212/SeedSwap) 与 [官方 Release](https://github.com/Hinoaaaaaf212/SeedSwap/releases) 为准，相关 PR 合并后建议改用官方版。分支维护约定见 [LOCAL-MAINTENANCE.md](LOCAL-MAINTENANCE.md)。

## 本修改版完善的内容（相对上游 v1.13.0）

| 上游 PR | 修复内容 |
| :-- | :-- |
| [#87](https://github.com/Hinoaaaaaf212/SeedSwap/pull/87) | 修复 Switch 2 原生（ZBIC）游戏串流直装 HOME 的容量预检，避免误判空间不足 |
| [#90](https://github.com/Hinoaaaaaf212/SeedSwap/pull/90) | **OrderedSink 单调直写**：带 DLC 的 NUP 可直接按顺序串流写进 HOME，不再生成 `romfs.bin.part` 与 TF 卡上的完整 RomFS 副本，消除「双倍空间占用」和回退慢速；同时修正回退预检日志误报陈旧的 `0x202` 目录错误，改为明确提示 NUP 物理布局非单调 |
| [#95](https://github.com/Hinoaaaaaf212/SeedSwap/pull/95) | 修复 `nn::ngc::ProfanityFilter` 桩的内部状态不自洽，解决《牧场物语 来吧！风之繁华集市》等游戏玩家起名被误判为「无效输入」或「含有不当文字」 |
| [#96](https://github.com/Hinoaaaaaf212/SeedSwap/pull/96) | 串流直装 HOME 时把 NUP 图标压缩后缓存到 `<SS_ROOT>/home/<app_id>/icon.jpg`，修复 SeedSwap 的 HOME 页只显示首字母色块（大图标如星露谷 200 KB 会先压缩至 ≤128 KB） |

> 若某个游戏的 NUP 物理布局本身非单调，仍会走 `romfs.bin.part` 回退；这类游戏可先用 [NupEditor](https://github.com/xbcyl813/NupEditor) 的「游戏文件重组」输出 `_reordered.nup`（原件不动）再串流安装，即可免回退。

### 本修改版新增：运行时中英双语界面（`local:` 私有改动）

- 启动时通过 libnx `setInitialize()` / `setGetSystemLanguage()` + `setMakeLanguage()` 检测主机语言：所有 `zh-*`（简体中文、繁体中文、ZHCN/ZHTW）显示**简体中文**，其余语言显示英文；无开关，随主机语言自动切换。
- 界面文案经 `tr()` + 二分查找字典（`seedswap/source/i18n_zh.c`，由 `assets/zh_dict.tsv` 生成）翻译；字典按 C 运行时字节序排序，覆盖 USB 安装、HOME 直装、转换、DLC/插件、VFS 与底层错误等路径；日志 `app_log` 保持英文。
- CJK 字形由 `assets/build_fonts.py` 基于微软雅黑按需生成并并入 6 套字号图集（统一基线，标点落右下角）；`gfx.c` 增加 CJK 逐字符断行。
- MTP 存储/设备描述在 `vendor/libhaze` 中先经 `UTF8toUTF16()` 转为 UTF-16LE，避免中文盘符名在 Windows 中显示成乱码。
- 复现方式：`python assets/build_i18n.py && python assets/build_fonts.py`，再按下方命令编译。

### 本修改版新增：kaiHEN 1.0.0 兼容与 HOME/MTP 稳定性（`local:` 私有改动）

- **kaiHEN 1.0.0 兼容**（移植上游未合并 PR #106）：HEN 协议版本升至 15，命令 28 被 `AddGameModules` 复用、不再返回 `HEN_UNKNOWN_COMMAND`；`plat_layeredfs()` 先查询 `HEN_GET_STATUS`，协议 ≥15 时跳过命令 28 探测，正确走 `seedswap-sig.nso` 插件路径，解决升级 kaiHEN 1.0.0 后 USB 添加 HOME 提示版本不支持（上游 issue #103）。
- **HOME 页图标缓存补漏**：NSP/XCI 与 SD 卡 `.nup` 直装 HOME 时写入 `<SS_ROOT>/home/<app_id>/icon.jpg`；读取端在 Library 同 ID 条目无图标时回退到该缓存，修复 Switch 1 游戏（NSP/XCI）装到 HOME 后 SeedSwap HOME 列表只显示首字母色块。
- **Windows MTP 传输误报消除**：对刚成功接收但已被安装消费的临时文件短暂保留属性缓存，避免 Windows 复制完成后的 `GetObjectInfo` 返回 `ResultPathNotFound` 而误弹「传输失败」；`app_log` 严格保持英文。
- **USB 页收文件提示清理**：队列项交付给界面安装、以及 USB 启停时清空「已收到。其他文件传输完成后将添加到 HOME。」的收文件状态，避免游戏装完后切页再回来仍残留该提示（原为上游既有行为）。

**构建与校验**：使用 CI 同款 `ounce-devkit` 工具链（`-Wall -Wextra -Werror`）编译，通过 `sha256sum -c SHA256SUMS.txt` 门禁；`v1.13.0-patched-1` 的真机已验证 Silksong、Stardew Valley、Grand Bazaar、Culdcept BEGINS、DAVE THE DIVER、Super Mario Bros. Wonder、Donkey Kong Bananza、DD2 等安装与运行；`v1.13.0-patched-3` 新增双语界面并补全安装流程提示、修正字典排序与 MTP 中文盘符名编码；`v1.13.0-patched-4` 为实验性 prerelease，新增 kaiHEN 1.0.0 兼容、HOME 页图标缓存补漏、Windows MTP 误报消除与 USB 页收文件提示清理。

**使用方式**：从 [v1.13.0-patched-4 Release](../../releases/tag/v1.13.0-patched-4) 下载 `seedswap.nro`，复制到 `SD:/switch/seedswap.nro`，其余操作与下方上游说明及 [INSTALL.md](INSTALL.md)（英文）完全一致。

**分支说明**：`main` 与上游 `main` 逐字节一致，只做 fast-forward、不掺入本地改动，用于提交干净 PR；4 项修复均以独立 PR 提交上游，合并后 `my-patched` 会 rebase 自动收敛；双语界面属纯私有改动，集中在 `my-patched` 末端并以 `local:` 开头，不提交上游。

在 Switch 2 上玩 Switch 1 和 Switch 2 游戏。SeedSwap 可以让它们替代 Seedsow Lullaby 或你已安装的其他游戏运行，也可以把它们连同各自的图标放到 HOME 菜单上。

需要固件 23.0.1 与 kaiHEN 1.0.0 或更新版本。

> [!WARNING]
> **SeedSwap 可能导致主机变砖。** 虽然罕见，但确实可能发生。它运行在 kaiHEN 下，拥有系统完全访问权限，并会修改 SD 卡上的存档与文件。使用风险自负。

> [!CAUTION]
> **任天堂可能封禁你的主机。** 把游戏装到 HOME 菜单会安装未经任天堂签名的游戏，并修补系统使其启动。这正是任天堂封禁主机的行为。请保持主机离线，使用风险自负！！

| | |
|---|---|
| ![SeedSwap 的游戏库](images/library.png) | ![在主机上转换 dump](images/convert.png) |
| ![为游戏选择 HOME 图标](images/home.png) | ![选择宿主游戏](images/hosts.png) |
| ![存档与备份](images/saves.png) | ![Mod](images/mods.png) |

*截图来自 PC 预览版，其中的用户均为虚构。*

## 快速开始

你只需要 [最新 Release](../../releases/latest) 中的 **`seedswap.nro`**。

1. 按你已有的方式启动 kaiHEN 1.0.0 或更新版本：rushinz 的
   [seedsow-semi-untethered](https://gitlab.com/rushinz/seedsow-semi-untethered)（Seedsow Lullaby）、
   kurumuz 的 [ns2jb](https://gitlab.com/kurumuz/ns2jb)（SmileBASIC 4），或基于 CivSwitch 的工具。
2. 把 `seedswap.nro` 复制到 `SD:/switch/seedswap.nro`。
3. 启动游戏时按住 **R**，在 Homebrew Menu 中打开 SeedSwap。

详细步骤见 **[INSTALL.md](INSTALL.md)**（英文）。

> **请只使用你自己拥有的游戏和密钥。** 本仓库不包含这些内容，也不要去下载。

## 功能

- 在主机上转换你的游戏 dump，包含更新与 DLC。
- 在多款游戏间切换，每款游戏保留独立存档。
- 让游戏替代 Seedsow 或你已安装的任意游戏（宿主）运行。
- 把游戏连同自己的图标装到 HOME 菜单，可放在 SD 卡或系统内存，含 DLC。
- 通过 USB 从电脑直接串流安装到 HOME（`.nup`、`.nsp`、`.nsz`、`.xci`、`.xcz`）。
- 为游戏内置 Mod（romfs、exefs 与 patch 文件夹，与 Atmosphère 相同）。
- 需要时自行更新。

## 自行构建

GitHub Actions 会在每次 push 时构建 `seedswap.nro`，并用 `SHA256SUMS.txt` 校验。自行构建方法见 `seedswap/README.md`。

## 仓库内容

| 路径 | 说明 |
|---|---|
| `seedswap/` | SeedSwap 源码；`plugin/` 是面向 HOME 游戏的 kaiHEN 插件；`standin/` 是回应宿主游戏不允许的服务的模块 |
| `assets/` | 双语字典（`zh_dict.tsv`）、字典/CJK 字形图集生成脚本与基础字体数据 |
| `images/` | 上面的截图 |
| `LOCAL-MAINTENANCE.md` | 本 fork 自用分支维护约定 |

## 许可

- **GPL-2.0（`LICENSE`）**：除下列部分外的所有内容。
- **MIT 或公有领域**：`seedswap/source/vendor/stb_image.h`、`seedswap/source/vendor/stb_image_write.h`。
- **GPL-2.0**：`seedswap/source/vendor/zstd-zbic/`（含 Atmosphère 修改的 Zstandard，见其 `NOTICE`）与 `seedswap/source/vendor/libhaze/`（源自 Atmosphère haze 的 MTP responder 库）。
- **Ubuntu 字体许可**：`seedswap/source/font_data.c` 原有拉丁/符号字形与 `seedswap/assets/fonts/`（`licenses/UBUNTU-FONT-LICENCE.txt`）；本 fork 新增的简体中文 CJK 字形由系统字体 Microsoft YaHei 按需渲染生成，仅供自用修改版，请勿并入官方分发。
- **由工具链编入 NRO**：json-c，MIT（`licenses/JSON-C-LICENCE.txt`）以及 zlib（`licenses/ZLIB-LICENCE.txt`）。

## 致谢

| 贡献者 | 项目 |
|---|---|
| ouncebrew | kaiHEN、libounce、ounce-devkit |
| Atmosphère-NX | Zstandard with ZBIC、haze/libhaze |
| Olmectron | nx2-flow 的服务替代模块（`seedswap/standin/`） |
