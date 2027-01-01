# 自用分支维护约定（my-patched）

本 fork 有两个长期分支，分工固定：

| 分支 | 角色 | 允许的操作 |
| :-- | :-- | :-- |
| `main` | 与上游 `Hinoaaaaaf212/SeedSwap` `main` 完全一致的干净基线 | **只做 fast-forward**；不提交任何本地改动，随时用来开干净 PR |
| `my-patched` | 自用合集版：上游 + 尚未合并的 PR 补丁 + 本地私有改动 | **只做 rebase** 到 `main`；不 merge `main` |

> **fork 默认分支为 `my-patched`**（2026-12-28 设定）：便于仓库首页直接显示修改版 README 与 Release；`main` 仍与上游逐字节一致、只做 fast-forward，是提交干净 PR 的基线，不受默认分支切换影响。

当前 `my-patched` = `de918a3` + PR #87（ZBIC prebuild capacity）+ PR #90（ordered-sink monotonic）+ PR #95（ProfanityFilter 状态自洽）+ PR #96（HOME 页图标缓存）+ 末端 `local:` 私有改动（运行时按主机语言自动切换中英界面、补全安装流程提示、MTP 中文盘符名 UTF-16LE 转换、移植 PR #106 兼容 kaiHEN 1.0.0、HOME 页图标缓存补漏、Windows MTP 误报消除与 USB 页收文件提示清理，不提交上游）。校验和 `SHA256SUMS.txt` 对应 CI 同款 `ounce-devkit` 构建产物 `3ce73be63365e757867d9dfcba0aaef943df80cf02c041935ee017f48efa2c1f`（Release `v1.13.0-patched-4`，非官方自用修改版 / 实验性 prerelease）；上一版 `v1.13.0-patched-3`（`83e4ff72...`）含双语界面与安装流程提示补漏。

> **私有改动的上游同步注意**：双语改造触碰 `ui.c`、`model.c`、`home.c`、`gfx.c`、`font_data.c` 等核心文件，上游改动合并后 rebase 冲突概率高。它是纯自用功能，不建议提交上游；冲突时优先保 `main`（上游）的代码逻辑，再把 `tr()` 与字典条目按新字符串重新对齐，并用 `assets/build_i18n.py` / `assets/build_fonts.py` 重建。

## 上游更新后的同步步骤

```bash
git fetch upstream
git checkout main
git merge --ff-only upstream/main
git push origin main

git checkout my-patched
git rebase main
# 冲突处理：git add <file> && git rebase --continue
# 重编取 hash 并回填 SHA256SUMS.txt 后：
git push --force-with-lease origin my-patched
```

`--ff-only` 是护栏：若 `main` 快进失败，说明基线被污染，先排查再继续。
`--force-with-lease` 比 `--force` 安全：rebase 改写了历史，但不会覆盖远端别人新推的提交。

已开启 `rerere.enabled = true`（本仓库 `.git/config`），重复冲突的解法会自动复用。

## 提交纪律（为长期维护预留的空间）

1. **每个 commit 单一职责、按 PR 顺序排列**，不要揉成"大补丁 commit"。上游合并某个 PR 后，`git rebase` 会按 patch-id 自动跳过对应 commit，无需手工删补丁。
2. **可上游的改动走独立 PR 分支**（如 `fix/...`），PR 未合并前不要 rebase 它，以免改写已提交 PR 的历史；合并后删除该分支，其代码由 `my-patched` 的 rebase 自动吸收。
3. **纯私有、不打算提交上游的改动集中在 `my-patched` 末端**，commit message 以 `local:` 开头，与可上游的 commit 分明；数量变多时用 `git format-patch` 另存补丁集备份。
4. **所有补丁都被上游吸收后 `my-patched` 会归零**，届时直接删除该分支、改用上游 `main`。
5. **每次 rebase 后重编并回填 `SHA256SUMS.txt`**：CI 的 `.github/workflows/build.yml` 有 `sha256sum -c SHA256SUMS.txt` 硬门禁。在 Git Bash 下复现 CI 构建需加 `MSYS_NO_PATHCONV=1`：
   ```bash
   MSYS_NO_PATHCONV=1 docker run --rm -v "$PWD/seedswap:/work" -w /work ounce-devkit make
   sha256sum seedswap/seedswap.nro
   ```
6. 差异长期变大时不要继续堆 rebase：转为跟随上游 release tag 做 merge，并把私有改动尽量做成配置开关/旁路，避开 `nup_stream.c`、`home.c`、`home_prebuild.c` 等高冲突核心文件。

## 提交新 PR 的流程

**铁律：从 `main` 开分支，绝不从 `my-patched` 开。** 否则未合并的 PR #87/#90/#95 补丁会全部混进新 PR 的 diff。

```bash
# 1. 先同步干净基线
git fetch upstream
git checkout main
git merge --ff-only upstream/main
git push origin main

# 2. 从 main 开单一职责的 PR 分支
git checkout -b fix/<short-name> main
# 只做这一个修复，每个 commit 单一职责；不要带 local: 自用 commit

# 3. 回填 CI 校验和（Git Bash 下需 MSYS_NO_PATHCONV=1）
MSYS_NO_PATHCONV=1 docker run --rm -v "$PWD/seedswap:/work" -w /work ounce-devkit make
sha256sum seedswap/seedswap.nro      # 将结果写入 SHA256SUMS.txt 并单独 commit
(cd seedswap && sha256sum -c ../SHA256SUMS.txt)

# 4. 推送并建 PR（base = Hinoaaaaaf212/SeedSwap:main）
git push -u origin fix/<short-name>
```

建 PR 走本机 git 凭据 PAT 调 GitHub REST API（GitHub MCP fork 接口会 403），或网页新建；首次贡献者 fork PR 的 Actions 可能显示 `action_required`，需维护者批准 workflow。

**review 期间改代码**：继续在 `fix/<short-name>` 上追加 commit 后 push；未合并前不要 rebase 到新 `main`，避免改写已提交 PR 的历史。若需要临时装机测试，可把该 commit cherry-pick 到 `my-patched` 末端。

**合并后收尾**：删掉本地与远端的 `fix/<short-name>` 分支，然后 `git checkout my-patched && git rebase main`——新 PR 的 commit 会被按 patch-id 自动跳过；重编回填 `SHA256SUMS.txt`，最后 `git push --force-with-lease origin my-patched`。

**例外（stacked PR）**：若新修复依赖尚未合并的 PR（例如用到 #90 的新函数），才以那条 PR 分支为 base 提 stacked PR，并在描述里写明依赖；前置 PR 合并后转回基于 `main`。
