# 自用分支维护约定（my-patched）

本 fork 有两个长期分支，分工固定：

| 分支 | 角色 | 允许的操作 |
| :-- | :-- | :-- |
| `main` | 与上游 `Hinoaaaaaf212/SeedSwap` `main` 完全一致的干净基线 | **只做 fast-forward**；不提交任何本地改动，随时用来开干净 PR |
| `my-patched` | 自用合集版：上游 v2.1.0 + 本地私有改动 | **从 `upstream/main` 干净栈重建**；不 merge `main`，不做长历史 rebase |

> **fork 默认分支为 `my-patched`**（2026-12-28 设定）：便于仓库首页直接显示修改版 README 与 Release；`main` 仍与上游逐字节一致、只做 fast-forward，是提交干净 PR 的基线。

> **不自动发布 Release（用户明确要求，必须遵守）**：只有用户明确要求发布时才打 tag / 建 Release / 替换 Release 资产。提交、编译、更新 `SHA256SUMS.txt`、同步本地副本均不算发布。

## 当前基线（2027-01-02 同步至上游 v2.1.0）

`main` = `upstream/main` = `fda7178`（SeedSwap 2.1.0）。`my-patched` 从 `fda7178` 干净重建，保留以下 7 类私有/合入改动（私有 commit message 以 `local:` 开头）：

1. **运行时中英双语界面**：`i18n.c/h`、`i18n_zh.c`（1511 条字典，与源码 `tr()` 运行时键一一对应）、`font_data.c`、`assets/*`、`Makefile`、`gfx.c` CJK 断行、`main.c` `i18n_init()`，以及 36 个源文件 `#include "i18n.h"` 与 `tr()` 包裹。按上游 `f936f52` 的 `tr()` 键白名单自动重放 + 合并 2.1.0 相邻字面量拼接链 + 补译 2.1.0 新增文案（签名/Hosts/`.nsd`/USB 签名预检等）+ 补译 PR #113 引入的 7 条提示，并用 `assets/build_i18n.py`、`assets/build_fonts.py` 重建字典与字库。
2. **含 DLC NUP 单调直写 HOME（上游 PR #113，commit `8422bcd`，merge `2305596`）**：顺序满足 HOME 排列的含 DLC NUP 直接把 RomFS 写入 HOME，免写 `romfs.bin.part`；不满足顺序时安全回退原 staged 路径。冲突按「PR 语义 + 保留 `tr()` 包裹」消解，相关提示已全部汉化。
3. **MTP UTF-16LE 盘符与中文标签**：`seedswap/source/vendor/libhaze/source/ptp_responder_ptp_operations.cpp`（`GetDeviceInfo` / `GetStorageInfo`）；`assets/zh_dict.tsv` 将两条 SD 安装盘显示名改为「添加到 HOME（SD卡）」/「（SD卡，较慢）」。注意 Windows 资源管理器按 `storage_description` 名称排序，中文「内」排在「S」之后，故 SD 盘列在内置之前；`InstallProxy` 注册顺序保持上游原样，不以此调整显示顺序。
4. **HOME 图标缓存补漏**：`home.c` 导出 `home_icon_cache_set()`、`nup_home.c` 为 `.nup` 直装补写缓存、`ui.c` 在 Library 同 ID 条目无图标时回退缓存。上游 2.1.0 的 `home_install()` 已自带 `icon_keep(app, false, j->dump_icon, ...)`，覆盖了 NSP/XCI 路径。
5. **Windows MTP 误报消除 + `app_log` 英文**：`mtp_install.cpp` 的 `RecentRecv`、`home.c` 的 `home_where_log_name()`。
6. **USB 收文件提示清理**：`mtp_install.cpp` 在 `mtp_install_take()` 交付队列项及 `mtp_install_start()/stop()` 清 `g_recv.clear_last()`。
7. **多宿主 `state.ini` 截断修复**（独立分支 `fix/state-ini-buffer` commit `7b7c7d1`，merge `f8d5e23`）：`model.c` 用动态 `StrBuf` + 逐行完整写入替换固定 1600 B 缓冲与 `k += snprintf(...)`；`host=`/`changed=`/`by=` 前置；未知行透传（限额 256 行）；读写共用 `STATE_INI_MAX = 1<<18`；读侧严格校验 16hex/`host-`/`seedsow` 三种 `active_id` 并交由 `lib_load()` 推断自愈；写后读回校验 `host=` 与失败传播。新增译文 `state.ini could not be written → 无法写入 state.ini`（字典 1510→1511）。该问题由 tekqart 网友 c67856 发现并提出初步解决思路。四项真机测试（正常切换、2337 B 超长文件、半截行自愈、切游戏+HOME 启动）全部通过。

### 已丢弃的旧补丁（上游已合入或已取代）

| 旧提交 | 理由 |
| :-- | :-- |
| `8b49cd5`（#95 ProfanityFilter） | 已合入 |
| `c3400c1`、`7d94181`（#96 NUP 图标缓存） | 已合入，2.1.0 重命名为 `home_kept_icon` / `icon_keep` |
| `e02b836`、`f73c870`、`a19bbbf`（#87 ZBIC 容量） | 上游 #105 取代 |
| `61581a0`（#90 OrderedSink） | 已关闭；后续按 §20 新方案在独立 PR 分支实现 |
| `03c5033`（#106 kaiHEN 1.0.0 backport） | 已合入并被 2.1.0 更完整实现覆盖 |

旧版 `v1.13.0-patched-4` 的历史由 tag `v1.13.0-patched-4` 与远端 `origin/my-patched` 的旧提交 `f936f52` 保留。

## 上游更新后的同步步骤（干净栈重建）

```bash
git fetch upstream --prune
git checkout main
git merge --ff-only upstream/main
git push origin main

# 从上游重建 my-patched，再按上面的 5 类清单重放私有改动
git checkout -B my-patched upstream/main
git branch --set-upstream-to=origin/my-patched my-patched
```

`--ff-only` 是护栏：若 `main` 快进失败，说明基线被污染，先排查再继续。

### 双语重放方法（避免大量 rebase 冲突）

1. `git checkout <old-my-patched> -- assets/* seedswap/source/i18n.c seedswap/source/i18n.h seedswap/source/i18n_zh.c seedswap/source/font_data.c`；
2. `Makefile` 的 `SOURCES` 加入 `i18n i18n_zh`，`gfx.c` 应用 CJK 断行，`main.c` 加 `#include "i18n.h"` 与 `i18n_init();`；
3. 以旧版每个源文件 `tr("...")` 的键为白名单，对 2.1.0 源码自动包裹（跳过 `app_log` / `log_line` / `strcmp` 等内部调用）；
4. 合并 `tr("前缀") "后缀"` 形式的相邻字面量为 `tr("前缀" "后缀")`，直接复用上游已有的整句译文；
5. 对比源码中全部 `tr()` 运行时键与 `assets/zh_dict.tsv`，补译差额并校验占位符多重集一致；
6. 运行 `python assets/build_i18n.py` 与 `python assets/build_fonts.py` 重建 `i18n_zh.c` / `font_data.c`。

## 提交纪律

1. **每个 commit 单一职责**，私有改动以 `local:` 开头，与可上游的修复分明。
2. **可上游的改动走独立 PR 分支**（如 `fix/...`），从 `main` 开分支，绝不从 `my-patched` 开。
3. **每次改动后重编并回填 `SHA256SUMS.txt`**：CI 的 `.github/workflows/build.yml` 有 `sha256sum -c SHA256SUMS.txt` 硬门禁。本地用 CI 同款 `ounce-devkit:latest` 镜像复现（Git Bash 下加 `MSYS_NO_PATHCONV=1`）：
   ```bash
   MSYS_NO_PATHCONV=1 docker run --rm -v "E:/Switch2/SeedSwap/seedswap:/work" -w /work ounce-devkit \
       bash -lc '. /opt/devkitpro/devkita64.sh; make clean && make -j"$(nproc)"'
   sha256sum seedswap/seedswap.nro
   sha256sum -c SHA256SUMS.txt
   ```
   2027-01-02 同步至 v2.1.0 的编译校验通过：`41ec4f6cf8e3d5bdb7def4ab92caa6cb2f1d195ef25391a02128babf4549eeeb`（`sha256sum -c` OK）。按用户选择「只编译同步，暂不发版」，未 push `my-patched`、未打 tag、未发布或替换 Release。
   2027-01-02 补回 27 处旧版已翻译但重放时漏包的 `tr()` 回归（1503 条字典）后重编：`f80c208bfd97d0ca112c1129e6bc17bff2f9b19578d0e8e8a773206dd46ea6dd`（`sha256sum -c` OK）。
   2027-01-02 合并上游 PR #113（`8422bcd`）、补齐 7 条中文译文（1510 条字典）、SD 卡盘符中文化并撤销无效注册顺序交换后重编：`940248eb0b3dfd7a4bf719845e9c2c4c6110887b7ed08e6a20950beab7b5ea6b`（`sha256sum -c` OK），作为 `v2.1.0-patched-1` 发布。
   2027-01-02 合并 `fix/state-ini-buffer`（`7b7c7d1` → merge `f8d5e23`）、补 1 条中文译文（1511 条字典）后重编：`9fdc754331571ec2bd5b032691fe8ed3159fe9bca1f86d66f21ed523eed3bbdf`（`sha256sum -c` OK），作为 `v2.1.0-patched-2` 发布。
4. **含 DLC NUP 单调直写**已作为 PR #113（`8422bcd`）提交上游并合入 `my-patched`（merge `2305596`）；后续优化仍从 `main` 开独立 PR 分支，不混入 `my-patched`。
5. 差异长期变大时不要继续堆补丁：优先把私有功能做成配置开关/旁路，避开 `nup_stream.c`、`home.c`、`home_prebuild.c` 等高冲突核心文件。
