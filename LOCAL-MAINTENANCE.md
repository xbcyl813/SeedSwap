# 自用分支维护约定（my-patched）

本 fork 有两个长期分支，分工固定：

| 分支 | 角色 | 允许的操作 |
| :-- | :-- | :-- |
| `main` | 与上游 `Hinoaaaaaf212/SeedSwap` `main` 完全一致的干净基线 | **只做 fast-forward**；不提交任何本地改动，随时用来开干净 PR |
| `my-patched` | 自用合集版：上游 + 尚未合并的 PR 补丁 + 本地私有改动 | **只做 rebase** 到 `main`；不 merge `main` |

当前 `my-patched` = `de918a3` + PR #87（ZBIC prebuild capacity）+ PR #90（ordered-sink monotonic）+ PR #95（ProfanityFilter 状态自洽）。校验和 `SHA256SUMS.txt` 对应 CI 同款 `ounce-devkit` 构建产物 `8242f3a1fd305f7862bc131b3bab0c5624a6e88441e05ce5be390d360b56c24b`，已在实机验证。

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
