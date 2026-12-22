#!/usr/bin/env python3
"""Verify the plugin survives a checkout on the operating system this is running on.

    python3 .github/scripts/verify_portability.py

Runs on Linux, macOS and Windows. Everything it asserts is a fact about the tracked files as this
platform's `git checkout` produced them, so the same script reports different things per runner —
which is the point of the matrix. Windows is where it earns its keep:

  1. Git for Windows sets `core.autocrlf=true` in its system configuration, so without a
     `.gitattributes` every checked-out file arrives with CRLF. A strict frontmatter parser looks
     for "^---\\n" and does not find it.
  2. Claude reads its MCP server from `.mcp.json` and nowhere else, so that file has to arrive as
     parseable JSON on every platform. It used to be a symlink, and a Windows clone without
     Developer Mode wrote it as a text file holding the link target instead.
  3. NTFS and APFS are case-insensitive, so `references/filters.md` opens the real `FILTERS.md` on a
     developer's machine and 404s for a Linux user. Case is checked against the directory listing,
     not with `is_file()`.
  4. Windows rejects a set of file names outright (reserved device names, `< > : " | ? *`, a
     trailing dot or space), and a case-insensitive filesystem silently merges two paths that
     differ only in case. Either one breaks `git clone` on Windows.

Needs no network, no credentials, and no packages outside the standard library.
"""

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repofiles  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
SERVER = "generated-photos"

# Windows encodes a piped stdout with the ANSI code page, which turns the em dash in our own
# diagnostics into a replacement character in the job log. This suite exists to catch that class of
# defect and is not exempt from it.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

WINDOWS_RESERVED = {"CON", "PRN", "AUX", "NUL",
                    *(f"COM{i}" for i in range(1, 10)),
                    *(f"LPT{i}" for i in range(1, 10))}
WINDOWS_ILLEGAL = set('<>:"|?*')

failures = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}{'' if ok else ' — ' + detail}")
    if not ok:
        failures.append(name)


# Before the first commit the folder is no git checkout: repofiles then lists the files on disk, minus
# what .gitignore leaves out. In CI and in a clone it is `git ls-files`, with -z so non-ASCII paths
# stay verbatim, and the index modes, which are what we ship and the same on every runner.
TRACKED = repofiles.tracked_files(REPO)
INDEX = repofiles.modes(REPO)

check("git ls-files returns tracked files (the loops below aren't vacuous)",
      len(TRACKED) > 5, f"found {len(TRACKED)}")

# --- 1. every shipped byte is UTF-8, with no BOM -------------------------------
# Read bytes, never text: text mode would translate CRLF away before check 2 could see it, and
# would decode away the very bytes check 1 is looking for.
TEXT_SUFFIXES = {".md", ".json", ".py", ".yml", ".yaml", ".txt", ".sh", ".gitignore", ".gitattributes"}
contents = {}
for rel in TRACKED:
    path = REPO / rel
    if INDEX.get(rel) == "120000" or not path.is_file():
        continue
    contents[rel] = path.read_bytes()

for rel, raw in contents.items():
    if Path(rel).suffix not in TEXT_SUFFIXES and Path(rel).name not in TEXT_SUFFIXES:
        continue
    try:
        raw.decode("utf-8")
        ok, detail = True, ""
    except UnicodeDecodeError as e:
        ok, detail = False, str(e)
    check(f"{rel} is valid UTF-8", ok, detail)
    check(f"{rel} carries no BOM", not raw.startswith(b"\xef\xbb\xbf"),
          "a BOM ends up in the first heading, the first JSON key, or the frontmatter delimiter")

# --- 2. the checkout kept LF ---------------------------------------------------
attributes = (REPO / ".gitattributes")
# `-text` (no line-ending conversion at all) and not `eol=lf`: the Claude directory validator
# refuses a .gitattributes that sets `text=auto` or `eol`, and accepts `* -text`.
check(".gitattributes exists and sets -text, so Git converts no line endings",
      attributes.is_file() and re.search(r"^\*\s+-text\s*$", attributes.read_text(encoding="utf-8"), re.M) is not None,
      "without it Git for Windows checks out CRLF, because its system config sets "
      "core.autocrlf=true")

# A PNG is binary: its 8-byte signature itself holds the bytes 0D 0A, so a CRLF scan of it always
# fires. `-text` leaves its bytes untouched on every platform, which is what the check below proves.
BINARY_SUFFIXES = {".png"}
crlf = sorted(rel for rel, raw in contents.items()
              if Path(rel).suffix.lower() not in BINARY_SUFFIXES and b"\r\n" in raw)
check(f"no tracked file carries CRLF on {sys.platform} ({len(contents)} file(s) read as bytes)",
      not crlf, f"{crlf}; this platform's checkout rewrote the line endings")

icon_png = contents.get(".claude-plugin/icon.png", b"")
check(f".claude-plugin/icon.png keeps its PNG signature on {sys.platform}",
      icon_png.startswith(b"\x89PNG\r\n\x1a\n"),
      "the signature was rewritten: this platform's checkout converted line endings in a binary file")

# --- 3. the checkout produced a .mcp.json that Claude can read ------------------
check(".mcp.json is a regular file in the index (mode 100644)", INDEX.get(".mcp.json") == "100644",
      f"index reports mode {INDEX.get('.mcp.json')!r}; a symlink is refused by the Claude directory "
      "and arrives as a text file on a Windows checkout without symlink support")

try:
    server = json.loads(contents.get(".mcp.json", b"").decode("utf-8"))["mcpServers"][SERVER]
    ok, detail = server.get("type") == "http", f"type is {server.get('type')!r}"
except (ValueError, KeyError, TypeError) as e:
    ok, detail = False, f"does not parse into mcpServers.{SERVER}: {e}"
check(f".mcp.json on {sys.platform} declares {SERVER} as http", ok, detail)

# --- 4. cited reference paths match the case on disk ---------------------------
# is_file() is case-insensitive on NTFS and APFS, so it would pass a citation that only a Linux
# user's checkout rejects. Compare against the directory listing instead.
REFERENCE = re.compile(r"`([^`\s]*/[^`\s]*\.md)`|\]\(([^)\s]*/[^)\s]*\.md)\)")
citations = 0

for rel in TRACKED:
    if not rel.startswith("skills/") or not rel.endswith(".md"):
        continue
    doc = REPO / rel
    for lineno, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), start=1):
        for backticked, linked in REFERENCE.findall(line):
            token = backticked or linked
            if token.startswith(("/", "http://", "https://")):
                continue
            citations += 1
            target = doc.parent
            exact = True
            for part in Path(token).parts:
                listing = os.listdir(target) if target.is_dir() else []
                if part not in listing:
                    exact = False
                    break
                target = target / part
            check(f"{rel}:{lineno}: {token} matches the case on disk", exact and target.is_file(),
                  f"line {lineno}: {line.strip()!r}; a case-insensitive filesystem resolves this "
                  "and a Linux checkout does not")

check("the skill documents cite at least one reference file (the loop above isn't vacuous)",
      citations > 0, "no relative .md citation found under skills/")

# --- 5. every tracked path can exist on Windows --------------------------------
illegal = {}
for rel in TRACKED:
    for part in Path(rel).parts:
        problems = []
        if part.split(".")[0].upper() in WINDOWS_RESERVED:
            problems.append("a reserved device name")
        if set(part) & WINDOWS_ILLEGAL:
            problems.append(f"the character(s) {sorted(set(part) & WINDOWS_ILLEGAL)}")
        if part.endswith((".", " ")):
            problems.append("a trailing dot or space")
        if problems:
            illegal[f"{rel} → {part}"] = ", ".join(problems)
check(f"every tracked path is legal on Windows ({len(TRACKED)} path(s) checked)", not illegal,
      f"{illegal}; git clone fails or silently renames these")

lowered = {}
for rel in TRACKED:
    lowered.setdefault(rel.lower(), []).append(rel)
collisions = {k: v for k, v in lowered.items() if len(v) > 1}
check("no two tracked paths differ only in case", not collisions,
      f"{collisions}; a case-insensitive filesystem merges them into one file on clone")

print()
print(f"{len(failures)} failure(s)" if failures else "ALL CHECKS PASSED")
sys.exit(1 if failures else 0)
