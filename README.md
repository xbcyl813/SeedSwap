# SeedSwap（非官方自用修改版）

[English](README.en.md) | 简体中文

> 本仓库是 [Hinoaaaaaf212/SeedSwap](https://github.com/Hinoaaaaaf212/SeedSwap) 的 fork 自用修改版，基于上游 **v2.1.0**，仅修正/补充一部分功能与界面本地化，**非官方发布**。

在 Switch 2 上运行 Switch 1 与 Switch 2 游戏。SeedSwap 可以替代已安装的 Seedsow Lullaby 或其他游戏来运行，也可以把游戏带图标添加到 HOME 菜单。

需要固件 23.0.1 与 kaiHEN 1.0.0 或更新版本；上一个版本 kaiHEN 20261201.1 同样可用。

> [!WARNING]
> **SeedSwap 可能导致主机变砖。** 虽然罕见，但确有可能：它运行在 kaiHEN 下，拥有系统级访问权限，会改动 SD 卡上的存档与文件。请自行承担风险。

> [!CAUTION]
> **任天堂可能封禁主机。** 将游戏添加到 HOME 菜单会安装未经任天堂签名的游戏并修补系统以使其启动，这属于任天堂封禁主机的行为。请保持主机离线，并自行承担风险。

| | |
|---|---|
| ![SeedSwap 的游戏库](images/library.png) | ![在主机上转换转储](images/convert.png) |
| ![为游戏选择 HOME 图标](images/home.png) | ![挑选宿主](images/hosts.png) |
| ![存档与备份](images/saves.png) | ![模组](images/mods.png) |

*截图来自 PC 预览，其中的用户为虚构。*

## 开始使用

只需要 [最新 Release](../../releases/latest) 中的 **`seedswap.nro`**。

1. 按你惯用的方式启动 kaiHEN 1.0.0 或更新版本：rushinz 的 [seedsow-semi-untethered](https://gitlab.com/rushinz/seedsow-semi-untethered)（Seedsow Lullaby）、kurumuz 的 [ns2jb](https://gitlab.com/kurumuz/ns2jb)（SmileBASIC 4）或基于 CivSwitch 的工具。
2. 将 `seedswap.nro` 复制到 `SD:/switch/seedswap.nro`。
3. **按住 R** 启动游戏，从 Homebrew Menu 中打开 SeedSwap。

详见 **[INSTALL.md](INSTALL.md)**。

> **请只使用自己的游戏与密钥。** 本仓库不提供这些内容，请勿下载。

## 功能

- 在主机上转换游戏转储，含更新与 DLC。
- 在游戏间切换，每个游戏保留各自的存档。
- 以 Seedsow 或已安装游戏（宿主）的身份运行游戏。
- 将游戏带图标添加到 HOME 菜单，可放在 SD 卡或系统内存，含 DLC。
- 支持 [`.nsd`](https://github.com/Ben216k/NSD) 转储。
- 通过 USB 从电脑直接向 HOME 安装游戏（`.nup`、`.nsd`、`.nsp`、`.nsz`、`.xci`、`.xcz`）。
- 将模组构建进游戏（romfs、exefs 与补丁目录，格式同 Atmosphère）。
- 按需自行更新。

## 本修改版相对上游的改动（v2.1.0-patched-2）

- **多宿主 `state.ini` 截断修复**：宿主数量较多（如 40 个）时，不再出现「选中宿主无法保存、重进又跳回第一个宿主」或部分游戏从 HOME 启动崩溃的问题；已有的截断记录与半截 ID 会自动修复。
- **含 DLC 的 NUP 串流直写 HOME**：当 NUP 内文件按 HOME 顺序排列时，安装含 DLC 的游戏会把数据直接写入 HOME，不再额外生成一份写库副本，明显减少 SD 卡占用并缩短安装时间；不满足顺序的文件仍按原方式安全安装。也可以在电脑上先重排 NUP 文件顺序，以获得无需回退的串流安装体验。
- **运行时中英双语界面**：按主机系统语言自动切换；所有 `zh-*` 语言显示简体中文，其余语言显示英文；`app_log` 日志严格保持英文。串流安装相关提示与 SD 卡安装盘文案也已完整汉化。
- **MTP 盘符名 UTF-16LE 转换与中文标签**：修正中文盘符/设备描述在 Windows 资源管理器中显示乱码的问题；SD 卡安装盘显示为「添加到 HOME（SD卡）」或「添加到 HOME（SD卡，较慢）」。
- **HOME 列表图标缓存补漏**：为 SD 卡上的 `.nup` 直装补写图标缓存；Library 中同 ID 条目无图标时回退到 HOME 图标缓存，不再被空白图标遮蔽。
- **Windows MTP 误报消除**：短暂保留刚成功接收并已被安装消费的临时文件属性，避免 Windows 复制完成后的 `GetObjectInfo` 返回 `ResultPathNotFound` 而误弹「传输失败」。
- **USB 页收文件提示清理**：队列项交付给界面、以及 USB 启停时清空「已收到。其他文件传输完成后将添加到 HOME。」状态，避免游戏安装完毕后切页再回来仍残留提示。

上游已合入的 PR #95（ProfanityFilter 状态自洽）、#96（NUP 图标缓存）、#105（ZBIC 代码容量）、#106（kaiHEN 1.0.0 兼容）均已在 v2.1.0 中，本修改版不再单独携带。

## 致谢

`state.ini` 多宿主截断问题由 tekqart 的网友 **c67856** 发现并提出初步解决思路，感谢其反馈与排查。

## 自行编译

GitHub Actions 会在每次 push 时构建 `seedswap.nro`，并用 `SHA256SUMS.txt` 校验。自行编译见 `seedswap/README.md`。

## 仓库结构

| 路径 | 说明 |
|---|---|
| `seedswap/` | SeedSwap 源码、`plugin/`（HOME 游戏签名补丁插件）、`standin/`（宿主不允许的服务应答模块） |
| `assets/` | 双语字典与 CJK 字库生成脚本（自用修改版） |
| `images/` | 上述截图 |

## 许可

- 除下述部分外，均为 **GPL-2.0（`LICENSE`）**。
- **MIT 或公有领域**：`seedswap/source/vendor/stb_image.h`、`seedswap/source/vendor/stb_image_write.h`。
- **MIT**：`seedswap/source/vendor/nsd/`，[NSD](https://github.com/Ben216k/NSD) 的库（见其 `LICENSE`）。
- **GPL-2.0**：`seedswap/source/vendor/zstd-zbic/`（含 Atmosphère 改动的 Zstandard，见其 `NOTICE`）、`seedswap/source/vendor/libhaze/`（源自 Atmosphère haze 的 MTP responder 库）。
- **Ubuntu 字体许可**：`seedswap/source/font_data.c` 与 `seedswap/assets/fonts/`（`licenses/UBUNTU-FONT-LICENCE.txt`）；中文界面字形由微软雅黑生成。
- **工具链内置**：json-c（MIT，`licenses/JSON-C-LICENCE.txt`）与 zlib（`licenses/ZLIB-LICENCE.txt`）。

## 致谢

| 贡献者 | 项目 |
|---|---|
| ouncebrew | kaiHEN、libounce、ounce-devkit |
| Atmosphère-NX | 含 ZBIC 的 Zstandard、haze/libhaze |
| Olmectron | nx2-flow 的服务 stand-in（`seedswap/standin/`） |
