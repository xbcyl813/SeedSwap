#!/usr/bin/env python3
"""Extract translatable UI string literals from ui.c and rewrite them as tr("...").

Usage:
  python assets/extract_strings.py scan     # list candidate literals with context
  python assets/extract_strings.py wrap     # rewrite ui.c wrapping UI literals in tr()
  python assets/extract_strings.py keys     # print sorted unique keys of tr("...") in ui.c
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UI = ROOT / "seedswap" / "source" / "ui.c"
LIT = re.compile(r'"((?:[^"\\]|\\.)*)"')

# Literals that are internal identifiers / button glyphs / paths / pure format specs.
SKIP_EXACT = {
    "", "A", "B", "X", "Y", "L", "R", "ZL", "ZR", "+", "-", "=", "HOME",
    "%016llX", "%016llx", "%016llX%s%s", "%016llX%s%s%s", "%08X", "%08x",
    "%s", "%d", "%u", "%lld", "%llu", "%f", "%.1f", "%02d", "%c", "%%",
    "plays", "partial", "crashes", "broken", "You stopped",
    "\\n", "\\n\\n", " ", "  ", "\t", ":", "/", ".", ",", "-", "—",
    "SD", "TF", "USB", "NUP", "NSP", "NCA", "DLC", "HOME", "kaiHEN",
    "SeedSwap", "Seedsow", "Switch", "Switch 2", "Nintendo",
    "prod.keys", "%s/prod.keys", "title.keys", "console", "host",
    "en-US", "ja", "fr", "de", "es", "it", "nl", "zh-Hans", "zh-Hant",
    "english", "journal", "save", "cache",
}
SKIP_RE = re.compile(
    r"^(?:%[-+ #0]*\d*(?:\.\d+)?(?:ll|h|z|j|t)?[diuoxXfFeEgGcspn%])+$"
)

# Contexts where a string literal is a program-internal key, not displayed text.
INTERNAL_CALL = re.compile(
    r"\b(?:strcmp|strncmp|strcasecmp|strncasecmp|strstr|strchr|strlen|"
    r"snprintf|sprintf|sscanf|fopen|open|stat|mkdir|rename|remove|"
    r"app_log|log_line|vfs_|set_|get_|nup_|home_|convert_|util_)\s*\("
)


def clean_words(s: str) -> str:
    """Strip C format specifiers and escapes, keep only ASCII letters."""
    s = re.sub(r"%[-+ #0]*\d*(?:\.\d+)?(?:ll|h|z|j|t)?[diuoxXfFeEgGcspn%]", "", s)
    s = re.sub(r"\\(?:x[0-9a-fA-F]{2}|n|t|\\|\")", "", s)
    return re.sub(r"[^A-Za-z]", "", s)


def is_translatable(lit: str, line: str, stmt: str = "") -> bool:
    if lit in SKIP_EXACT or SKIP_RE.match(lit):
        return False
    if len(clean_words(lit)) < 3:
        return False
    # Skip literals that are clearly internal identifiers (snake_case / paths / extensions)
    if re.match(r"^[a-z0-9_./%\\-]+$", lit) and "." in lit:
        return False
    # Skip strings passed to logging / comparison / filesystem calls.
    head = stmt if stmt else line
    if re.search(r"\b(?:app_log|log_line|strcmp|strncmp|strcasecmp|strncasecmp|strstr|fopen)\s*\(", head):
        # Only skip if the call token appears after the last statement separator before the literal
        return False
    return True


def stmt_head(lines, idx, col):
    """Return text from the end of the previous statement up to column col on line idx."""
    parts = [lines[idx][:col]]
    total = len(parts[0])
    j = idx - 1
    while j >= 0 and total < 500 and j >= idx - 8:
        prev = lines[j]
        # Cut at the last statement separator, union with current prefix
        cut = max(prev.rfind(";"), prev.rfind("{"), prev.rfind("}"))
        seg = prev[cut + 1:] if cut >= 0 else prev
        parts.insert(0, seg)
        total += len(seg)
        if cut >= 0:
            break
        j -= 1
    return "\n".join(parts)


def scan():
    text = UI.read_text(encoding="utf-8")
    lines = text.split("\n")
    hits = []
    for idx, line in enumerate(lines):
        if line.strip().startswith("#include"):
            continue
        for m in LIT.finditer(line):
            lit = m.group(1)
            if is_translatable(lit, line, stmt_head(lines, idx, m.start())):
                hits.append((idx + 1, lit, line.strip()))
    uniq = {}
    for ln, lit, line in hits:
        uniq.setdefault(lit, []).append((ln, line))
    print(f"translatable occurrences={len(hits)} unique={len(uniq)}")
    for i, (lit, occ) in enumerate(sorted(uniq.items()), 1):
        print(f"{i:4d} [{len(occ):2d}] {lit!r}")
    return uniq


def wrap():
    text = UI.read_text(encoding="utf-8")
    lines = text.split("\n")
    out = []
    changed = 0
    for idx, line in enumerate(lines):
        if line.strip().startswith("#include") or "tr(" in line:
            out.append(line)
            continue
        def repl(m):
            nonlocal changed
            lit = m.group(1)
            if is_translatable(lit, line, stmt_head(lines, idx, m.start())):
                changed += 1
                return 'tr("' + lit + '")'
            return m.group(0)
        out.append(LIT.sub(repl, line))
    UI.write_text("\n".join(out), encoding="utf-8")
    print(f"wrapped {changed} literal occurrences")


def keys():
    text = UI.read_text(encoding="utf-8")
    ks = sorted(set(re.findall(r'\btr\("((?:[^"\\]|\\.)*)"\)', text)))
    print(f"keys={len(ks)}")
    for k in ks:
        print(k)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "scan"
    {"scan": scan, "wrap": wrap, "keys": keys}[cmd]()
