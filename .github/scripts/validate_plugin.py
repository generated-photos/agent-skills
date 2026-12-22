#!/usr/bin/env python3
"""Validate the plugin's tracked files: packaging invariants and documentation integrity.

    python3 .github/scripts/validate_plugin.py              # every push and pull request
    python3 .github/scripts/validate_plugin.py --release    # the release checklist: also no placeholder

Runs on Linux in CI and needs no network, no credentials, and no packages outside the standard
library. Every check here covers a defect that has shipped or nearly shipped in a plugin of this
shape: a version that drifted between manifests, a bump without release notes, a marketplace source
that hides the plugin from a client, a server entry that one client format accepts and another
rejects, two server files that drift to different endpoints, a skill whose frontmatter stops
loading, a reference file renamed out from under the document that tells the agent to read it.

The product is the manifests and the skill documents. The plugin ships Markdown and JSON only, so
there is no script to check, and a check below fails when a skill folder gains a file that is not
Markdown. Sections 6 and 7 are specific to this plugin: they keep the text of the skills inside what
the Generated Photos terms and the honesty of the product allow. They are text checks, and a green
run does not replace a read of the text.

Before the first commit the folder is not a git checkout. Then `repofiles.py` lists the files on
disk, minus what `.gitignore` leaves out, so the drafts can be checked.

`evals/`, `docs/` and `.claude/` are gitignored and stay local release steps — nothing here reads
them.
"""

import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repofiles  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
RELEASE = "--release" in sys.argv[1:]

# Our own output carries an em dash. In CI stdout is a pipe, which Python encodes with the platform
# preferred encoding — the ANSI code page on Windows — and the dash would come back as a replacement
# character in the log. The CI job is Linux, but this script is also run by hand before a release;
# forcing UTF-8 keeps the diagnostics readable wherever it runs.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PLUGIN = "generated-photos"
SKILLS = ("people-picker", "seed-avatars", "photo-lookalike")
# The production endpoint. The stage address is internal and appears in no tracked file.
MCP_URL = "https://mcp.generated.photos/mcp/"
STAGE_HOST = "dev.mcp.generated.photos"
TERMS_URL = "https://generated.photos/terms-and-conditions"
# The tools of the Generated Photos MCP, as `tools/list` names them. A skill that cites any other
# name is citing a tool that does not exist. Update this list with each release of the server.
TOOLS = ("search_images", "get_image", "find_similar", "find_similar_by_image", "list_filters",
         "account_info")

failures = []
skips = []
notes = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}{'' if ok else ' — ' + detail}")
    if not ok:
        failures.append(name)


def skip(name, why):
    # A check that has nothing to look at must say so out loud. A dormant check that prints nothing
    # is indistinguishable from a passing one, and that is how a suite quietly stops covering the
    # thing it was written for.
    print(f"SKIP  {name} — {why}")
    skips.append(name)


if not repofiles.in_checkout(REPO):
    print("NOTE  not a git checkout: listing the files on disk, minus what .gitignore leaves out")

FILES = repofiles.tracked_files(REPO)
MODES = repofiles.modes(REPO)


def tracked(pattern):
    """Tracked paths matching `*.ext`, or one exact name."""
    if pattern.startswith("*"):
        return [p for p in FILES if p.endswith(pattern[1:])]
    return [p for p in FILES if p == pattern]


def read_json(rel):
    # A caller further down the file (the "*.json parses" loop) reports malformed JSON as its own
    # FAIL; this must not raise first and abort the run before that check reports. An unparsed file
    # becomes an empty dict, so every .get()-based check on it reports its own, accurate FAIL
    # instead of a bare traceback.
    try:
        return json.loads((REPO / rel).read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def first_plugin(rel):
    # Same reasoning as read_json: a marketplace file with malformed JSON, a missing "plugins" key,
    # or an empty "plugins" list must not raise KeyError/IndexError and abort the run — the checks
    # that read this entry already report FAIL on an empty dict via their own .get() calls.
    plugins = read_json(rel).get("plugins")
    return plugins[0] if isinstance(plugins, list) and plugins else {}


def read_text(rel):
    try:
        return (REPO / rel).read_text(encoding="utf-8")
    except OSError:
        return ""


# --- 1. one version, and release notes to go with it ---------------------------
MANIFESTS = ("plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json",
             ".cursor-plugin/plugin.json")
versions = {m: read_json(m).get("version") for m in MANIFESTS}
check("the four manifests declare one version",
      len(set(versions.values())) == 1 and all(versions.values()), f"{versions}")
check("the version is a SemVer number", re.fullmatch(r"\d+\.\d+\.\d+", str(versions["plugin.json"])) is not None,
      f"got {versions['plugin.json']!r}")

# The description is shown by every listing, so it lives in six places: the four manifests and the
# plugin entries of the Claude and Cursor marketplaces. Each client shows its own copy, so a drift
# shows up as two different plugins depending on where the user looks.
descriptions = {m: read_json(m).get("description") for m in MANIFESTS}
for market in (".claude-plugin/marketplace.json", ".cursor-plugin/marketplace.json"):
    descriptions[market] = first_plugin(market).get("description")
check("the manifests and the marketplace entries carry one description",
      len(set(descriptions.values())) == 1 and all(descriptions.values()),
      f"differs in {[k for k, v in descriptions.items() if v != descriptions['plugin.json']]}")

licences = {m: read_json(m).get("license") for m in MANIFESTS if m != ".claude-plugin/plugin.json"}
licences[".claude-plugin/plugin.json"] = read_json(".claude-plugin/plugin.json").get("license")
check("every manifest declares Apache-2.0", set(licences.values()) == {"Apache-2.0"}, f"{licences}")
check("LICENSE is the Apache License 2.0 text",
      "Apache License" in read_text("LICENSE") and "Version 2.0, January 2004" in read_text("LICENSE"),
      "the file is missing or is another licence")

version = versions["plugin.json"]
changelog = read_text("CHANGELOG.md")
check(f"CHANGELOG.md documents {version}", f"## [{version}]" in changelog,
      "the bump and its release notes have to land together")

# The Claude directory reads the whole plugin folder, and this plugin's folder is the repository
# root, so CHANGELOG.md is in it. The directory lint shows an install or run command in its body to
# reviewers and users as a download-and-run risk. The same command in a README code block is not
# flagged, so CHANGELOG.md describes what changed and leaves the commands to the README.
COMMAND = re.compile(r"\b(?:npx|uvx|pipx|uv run|pip install|npm install|mcp-remote|mcp add|"
                     r"plugin install|marketplace add|curl|wget)\b", re.I)
commands = sorted({m.group(0) for m in COMMAND.finditer(changelog)})
check("CHANGELOG.md names no install or run command", not commands,
      f"found {commands}; describe the change in prose and keep the command in README.md")

# --- 2. one server, in the two formats that read it ---------------------------
# Claude reads only `.mcp.json`, and the directory accepts a remote server there only as `http`,
# `sse` or `ws`; claude.ai chat and Cowork load only `http` and `sse`. Agent Plugins v1 fixes the
# name `mcp.json` and the type `streamable-http`. No single file satisfies both, so each format gets
# its own file and the checks below keep them pointing at the same endpoint. A symlink between the
# two is not an option: the directory refuses a symlink anywhere its plugin loader reads.
check(".mcp.json is a regular file in the index (mode 100644)", MODES.get(".mcp.json") == "100644",
      f"the mode is {MODES.get('.mcp.json') or 'missing'!r}; the directory rejects a symlink here")


def only_server(rel):
    servers = read_json(rel).get("mcpServers", {})
    check(f"{rel} declares exactly one server, named {PLUGIN}", list(servers) == [PLUGIN],
          f"declares {list(servers)}")
    return servers.get(PLUGIN, {})


claude_server = only_server(".mcp.json")
portable_server = only_server("mcp.json")
check(".mcp.json declares the server as http", claude_server.get("type") == "http",
      f"type is {claude_server.get('type')!r}; the directory accepts http, sse or ws, and chat and "
      "Cowork load only http and sse")
check("mcp.json declares the server as streamable-http",
      portable_server.get("type") == "streamable-http",
      f"type is {portable_server.get('type')!r}; the Agent Plugins v1 schema accepts no other name")
check(".mcp.json and mcp.json name the same endpoint",
      claude_server.get("url") and claude_server.get("url") == portable_server.get("url"),
      f".mcp.json={claude_server.get('url')!r}, mcp.json={portable_server.get('url')!r}")
check("the endpoint is the production server",
      claude_server.get("url") == MCP_URL,
      f"got {claude_server.get('url')!r}; a user who installs the plugin must reach production. "
      "The stage server is internal and stays out of the repository")

# Claude Code loads `.mcp.json` first and then whatever `mcpServers` names, and a later entry with
# the same name replaces the earlier one. Pointing the Claude manifest at mcp.json would put
# streamable-http back on top of the http entry.
check(".claude-plugin/plugin.json leaves the server to .mcp.json",
      "mcpServers" not in read_json(".claude-plugin/plugin.json"),
      "a manifest mcpServers entry loads after .mcp.json and replaces it")
declared = read_json(".codex-plugin/plugin.json").get("mcpServers")
check(".codex-plugin/plugin.json points at ./mcp.json by path", declared == "./mcp.json",
      f"got {declared!r}; an inline object is a third declaration to keep in sync")
check("the portable manifest adds no second declaration", "mcpServers" not in read_json("plugin.json"),
      "plugin.json must leave the declaration to mcp.json; the v1 plugin schema is closed and "
      "rejects the key outright")
# Cursor reads both `mcp.json` and `.mcp.json` at the plugin root when its manifest names no
# `mcpServers`, and it accepts `streamable-http` and `http` alike. Both files name the same server,
# so Cursor lists one server. A path or an inline object in the manifest would become one more
# declaration to keep in sync.
check(".cursor-plugin/plugin.json leaves the server to mcp.json",
      "mcpServers" not in read_json(".cursor-plugin/plugin.json"),
      "Cursor discovers mcp.json by itself; a manifest entry replaces that discovery")

# --- 2b. what the Claude directory listing reads --------------------------------
# The directory portal flags these at validation; checking them here keeps a release from dropping
# one without anybody opening the portal.
symlinks = sorted(p for p, mode in MODES.items() if mode == "120000")
check("no tracked file is a symlink", not symlinks,
      f"{symlinks}; the directory blocks a symlink where the plugin loader reads and warns elsewhere")

# The listing links. Claude Code strips these keys at load time; the directory reads them, and
# requires the privacy policy for a plugin that connects to a remote server.
claude_manifest = read_json(".claude-plugin/plugin.json")
for key in ("privacyPolicyUrl", "termsOfServiceUrl", "supportUrl", "documentationUrl"):
    url = claude_manifest.get(key, "")
    check(f".claude-plugin/plugin.json sets {key} to an https URL", url.startswith("https://"),
          f"got {url!r}; the directory listing links to it")

icon = REPO / ".claude-plugin" / "icon.svg"
icon_svg = icon.read_text(encoding="utf-8") if icon.is_file() else ""
box = re.search(r'viewBox="\s*0\s+0\s+([\d.]+)\s+([\d.]+)\s*"', icon_svg)
check(".claude-plugin/icon.svg is square and at least 128 units wide",
      box is not None and box.group(1) == box.group(2) and float(box.group(1)) >= 128,
      f"viewBox is {box.groups() if box else 'missing'}; without an icon the listing shows the "
      "publisher's GitHub avatar")
check(".claude-plugin/icon.svg carries no script and no external reference",
      icon_svg and not re.search(r"<script|href=|url\(|on\w+=", icon_svg, re.I),
      "an icon the listing renders must be self-contained")
# The terms forbid putting a gallery image online in a downloadable form, so no raster file ships,
# except the one icon the catalogs ask for as a PNG. It is rendered from icon.svg, never a photo.
ICON_PNG = ".claude-plugin/icon.png"
rasters = [p for p in FILES
           if p.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif")) and p != ICON_PNG]
check("no raster image is tracked besides the plugin icon", not rasters,
      f"{rasters}; a gallery photo in the repository is a downloadable copy. Draw logos as vectors")
icon_png = (REPO / ICON_PNG).read_bytes() if (REPO / ICON_PNG).is_file() else b""
png_size = struct.unpack(">II", icon_png[16:24]) if icon_png.startswith(b"\x89PNG") else None
check(f"{ICON_PNG} is a square PNG of 512 px or more",
      png_size is not None and png_size[0] == png_size[1] >= 512,
      f"got {png_size}; the directory takes a square PNG of 512 to 2048 px")
check("the Claude manifest and the Codex card point at the icon PNG",
      read_json(".claude-plugin/plugin.json").get("icon") == "./" + ICON_PNG
      and read_json(".codex-plugin/plugin.json").get("interface", {}).get("logo") == "./" + ICON_PNG,
      "the listing would fall back to the publisher's avatar")

# The Cursor listing shows the same icon. Cursor resolves a relative logo path against the
# repository, so pointing at the Claude icon keeps one file instead of two copies that can drift.
cursor_logo = read_json(".cursor-plugin/plugin.json").get("logo", "")
check(".cursor-plugin/plugin.json points logo at .claude-plugin/icon.svg",
      cursor_logo == ".claude-plugin/icon.svg" and icon.is_file(),
      f"logo is {cursor_logo!r}; the Cursor listing renders it")

# --- 3. every marketplace resolves to this repository ---------------------------
codex_entry = first_plugin(".agents/plugins/marketplace.json")
check("the Codex marketplace uses a local source",
      codex_entry.get("source") == {"source": "local", "path": "./"},
      f"got {codex_entry.get('source')!r}; git-subdir resolves only for a real subdirectory, "
      "and this plugin sits at the repository root")

claude_entry = first_plugin(".claude-plugin/marketplace.json")
check("the Claude marketplace source is the repository root",
      claude_entry.get("source") == "./", f"got {claude_entry.get('source')!r}")
cursor_entry = first_plugin(".cursor-plugin/marketplace.json")
check("the Cursor marketplace source is the repository root",
      cursor_entry.get("source") == "./", f"got {cursor_entry.get('source')!r}")
entries = {"codex": codex_entry, "claude": claude_entry, "cursor": cursor_entry}
check(f"every marketplace names the {PLUGIN} plugin",
      all(entry.get("name") == PLUGIN for entry in entries.values()),
      f"{ {client: entry.get('name') for client, entry in entries.items()} }")
marketplace_names = {rel: read_json(rel).get("name") for rel in
                     (".claude-plugin/marketplace.json", ".cursor-plugin/marketplace.json",
                      ".agents/plugins/marketplace.json")}
check(f"every marketplace is itself named {PLUGIN}", set(marketplace_names.values()) == {PLUGIN},
      f"{marketplace_names}; the install line is /plugin install {PLUGIN}@{PLUGIN}")
check(f"every manifest is named {PLUGIN}",
      {read_json(m).get("name") for m in MANIFESTS} == {PLUGIN},
      f"{ {m: read_json(m).get('name') for m in MANIFESTS} }")

# --- 4. every skill is loadable and every tracked JSON file parses -------------
skill_dirs = sorted(p.name for p in (REPO / "skills").iterdir() if p.is_dir()) if (REPO / "skills").is_dir() else []
check("the plugin carries exactly its three skills", skill_dirs == sorted(SKILLS),
      f"found {skill_dirs}")
skill_files = [p for p in FILES if p.startswith("skills/")]
not_markdown = [p for p in skill_files if not p.endswith(".md")]
check("skills/ holds Markdown only", not not_markdown,
      f"{not_markdown}; the plugin ships no script and no image, which keeps it accepted without "
      "a verified organisation and keeps every file readable as text")
SKILL_TEXT = {}
for name in skill_dirs:
    text = read_text(f"skills/{name}/SKILL.md")
    SKILL_TEXT[name] = text
    matter = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    check(f"{name}: SKILL.md opens with frontmatter", matter is not None,
          "the loader reads name and description from it")
    if not matter:
        continue
    keys = re.findall(r"^([A-Za-z_-]+):", matter.group(1), re.M)
    check(f"{name}: frontmatter holds name and description and nothing else", keys == ["name", "description"],
          f"found keys {keys}")
    fields = dict(re.findall(r"^(name|description):[ \t]*(.+)$", matter.group(1), re.M))
    check(f"{name}: frontmatter name matches the directory", fields.get("name") == name,
          f"frontmatter says {fields.get('name')!r}")
    check(f"{name}: frontmatter carries a description", bool(fields.get("description", "").strip()),
          "an empty description means the skill never triggers")
    check(f"{name}: the description fits the 1024 characters the Agent Skills format allows",
          len(fields.get("description", "")) <= 1024, f"it has {len(fields.get('description', ''))}")
    # A strict YAML parser (`npx skills` is one) rejects ": " and " #" inside an unquoted value, and
    # the tool skips the whole skill; Claude Code's lenient loader still shows it, so nobody
    # notices. The regex above cannot see this, so check the plain-scalar rule itself.
    for key, value in fields.items():
        plain = not value.startswith(("'", '"', "|", ">"))
        check(f"{name}: frontmatter {key} parses as strict YAML",
              not plain or (": " not in value and " #" not in value),
              "an unquoted value carries ': ' or ' #'; rephrase it or quote the whole value")

tracked_json = tracked("*.json")
# This only guards against the file list coming back empty (wrong cwd, a failure, or a repo with no
# JSON at all), which would make the "*.json parses" loop below silently vacuous. It does not assert
# that every expected manifest is present — a single deleted manifest still leaves plenty of other
# JSON here, and that specific loss is caught by the checks above that read each manifest by name.
check("the file list holds JSON files (the parse loop below isn't vacuous)",
      len(tracked_json) > 0, f"found {tracked_json}")
for rel in tracked_json:
    try:
        json.loads((REPO / rel).read_text(encoding="utf-8"))
        ok, detail = True, ""
    except (OSError, ValueError) as e:
        ok, detail = False, str(e)
    check(f"{rel} parses", ok, detail)

# --- 5. every document the skill sends the agent to read exists ----------------
# A skill instructs the agent to read `references/FILTERS.md` by path. Rename or move one and the
# skill keeps loading, keeps triggering, and then fails at the step that needed it — with nothing in
# the repository to catch it. A skill document's file references are its interface, the way a
# documented command is.
#
# Two token forms are collected: a backticked path (how a skill cites its references) and a Markdown
# link target. Only tokens containing "/" are checked, so a bare `SKILL.md` or `README.md` mentioned
# in prose is not read as a path relative to the skill directory.
REFERENCE = re.compile(r"`([^`\s]*/[^`\s]*\.md)`|\]\(([^)\s]*/[^)\s]*\.md)\)")
references_found = 0

for rel_doc in sorted(p for p in skill_files if p.endswith(".md")):
    doc = REPO / rel_doc
    for lineno, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), start=1):
        for backticked, linked in REFERENCE.findall(line):
            token = backticked or linked
            if token.startswith(("/", "http://", "https://")):
                continue
            references_found += 1
            target = (doc.parent / token).resolve()
            # A skill may be installed alone (`npx skills add --skill`), so a reference must stay
            # inside its own skill folder.
            own = (REPO / "skills" / rel_doc.split("/")[1]).resolve()
            check(f"{rel_doc}:{lineno}: {token} exists inside its skill",
                  target.is_file() and own in target.parents,
                  f"line {lineno}: {line.strip()!r}; the skill tells the agent to read this file")

check("the skill documents cite at least one reference file (the loop above isn't vacuous)",
      references_found > 0,
      "no backticked or linked relative .md path found under skills/; either the citations were "
      "reworded and this check now proves nothing, or the reference files are no longer referenced")

# --- 6. the text stays inside what the product can honestly say -----------------
# The checks of this section read the skills, the README, the CHANGELOG and the manifests. The
# foreign-name check reads LICENSE too: its appendix once kept the copyright line of the repository it
# was copied from. NOTICE is exempt from it on purpose: it credits the project whose packaging checks
# this repository adapted. LICENSE is exempt from the promise checks: the Apache text says
# "royalty-free" about its own patent grant.
TEXT_FILES = [p for p in FILES if p.startswith("skills/") and p.endswith(".md")] + \
    [p for p in ("README.md", "CHANGELOG.md") if p in FILES]
JSON_TEXT = " ".join(json.dumps(read_json(m)) for m in MANIFESTS)
ALL_TEXT = {rel: read_text(rel) for rel in TEXT_FILES}
ALL_TEXT["manifests"] = JSON_TEXT

# Text copied from another product's skills must not keep that product's claims: its names, its tool
# names, its numbers. The words below are the names of the Icons8 line this plugin was modelled on.
FOREIGN = re.compile(r"icons8|\bouch\b|get_icon|search_icons|list_platforms|list_categories|"
                     r"get_illustration|\bbrila\b|\blottie\b|\.r2\.cloudflarestorage", re.I)
FOREIGN_SCOPE = {**ALL_TEXT, "LICENSE": read_text("LICENSE")}
foreign = {rel: sorted({m.group(0).lower() for m in FOREIGN.finditer(text)})
           for rel, text in FOREIGN_SCOPE.items() if FOREIGN.search(text)}
check("no text names another product or one of its tools", not foreign,
      f"{foreign}; a copied sentence kept a claim that is not true for this server")

# What the terms and the product's honesty do not allow a skill to say. Each pattern is a promise the
# skill cannot keep: the lifetime of an image after the balance or a subscription ends is set by the
# terms, not by the link; and whether a use needs a release is the licensee's decision.
BANNED = {
    "a promise that a link lasts": re.compile(
        r"\b(?:permanent|permanently|eternal|forever|never expires?|does not expire|do not expire|"
        r"no expiry)\b", re.I),
    "a claim that no release is needed": re.compile(
        r"\b(?:no (?:model )?releases?(?: are| is)? (?:needed|required)|"
        r"releases? (?:are |is )?(?:not|n't) (?:needed|required)|without (?:a )?(?:model )?releases?)\b",
        re.I),
    "a claim of legal clearance": re.compile(
        r"\blegally (?:clean|clear|cleared|safe)\b|\blicen[cs]e-free\b|\bcopyright-free\b|"
        r"\broyalty-free\b", re.I),
}
for what, pattern in BANNED.items():
    hits = {rel: sorted({m.group(0).lower() for m in pattern.finditer(text)})
            for rel, text in ALL_TEXT.items() if pattern.search(text)}
    check(f"no text makes {what}", not hits, f"{hits}")

# A skill names a tool only if the server has it. Every name that starts like a tool is checked
# against TOOLS, and every tool has to be named somewhere, so a renamed tool shows up here.
TOOL_NAME = re.compile(r"`((?:search|get|find|list)_[a-z_]+|account_info)\b")
cited = {}
for name, text in SKILL_TEXT.items():
    for tool in TOOL_NAME.findall(text):
        cited.setdefault(tool, set()).add(name)
unknown = sorted(t for t in cited if t not in TOOLS)
check("every tool name a skill cites is a tool of the server", not unknown,
      f"{unknown}; update TOOLS in this file when the server changes")
unused = sorted(t for t in TOOLS if t not in cited)
check("every tool of the server is named by at least one skill", not unused,
      f"{unused}; a tool no skill mentions is either new or dropped from the text by accident")

# The stage address is internal. A file that names it would send a user's agent to stage.
stage = [rel for rel in FILES if rel.endswith((".md", ".json")) and STAGE_HOST in read_text(rel)]
check("no file names the stage server", not stage,
      f"{stage}; a skill, a manifest or the README must never point at stage")

for name, text in SKILL_TEXT.items():
    check(f"{name}: stops when the MCP is not connected",
          "Generated Photos MCP is not connected" in text and "stop" in text,
          "a skill that cannot reach the tools must say so and stop, never write an id from memory")
    check(f"{name}: links the Generated Photos terms",
          TERMS_URL in text or "references/LICENCE.md" in text,
          f"the skill says where the images' terms are ({TERMS_URL})")
    check(f"{name}: says that no real person is behind a picture", "no real person" in text,
          "the hand-back says the pictures are synthetic")
    check(f"{name}: carries no credential and no header", "Bearer" not in text,
          "a skill never carries a key or a header")

notice = read_text("NOTICE")
check("NOTICE separates the repository licence from the images",
      "does not cover the images" in notice and TERMS_URL in notice,
      "NOTICE must say that Apache-2.0 covers the skills and not the images, and link the terms")

# --- 7. placeholders to replace before the first release ------------------------
# A draft marks every value it could not know with the word PLACEHOLDER. Day to day they are listed;
# the release checklist runs this script with --release, and any placeholder fails the run.
PLACEHOLDER = re.compile(r"PLACEHOLDER")
TEXT_SUFFIXES = (".md", ".json", ".svg", ".yml", ".yaml", ".py", ".txt")
placeholder_files = {}
for rel in FILES:
    if rel == ".github/scripts/validate_plugin.py" or not (rel.endswith(TEXT_SUFFIXES) or rel in ("NOTICE", "LICENSE")):
        continue
    count = len(PLACEHOLDER.findall(read_text(rel)))
    if count:
        placeholder_files[rel] = count
if RELEASE:
    check("no placeholder is left", not placeholder_files, f"{placeholder_files}")
elif placeholder_files:
    notes.append(f"{sum(placeholder_files.values())} placeholder(s) in {len(placeholder_files)} file(s) "
                 f"to replace before the first release: {placeholder_files}")
else:
    skip("placeholders", "none left; --release would pass this step")

print()
for note in notes:
    print(f"NOTE  {note}")
print(f"{len(skips)} skipped (nothing to check yet)" if skips else "")
print(f"{len(failures)} failure(s)" if failures else "ALL CHECKS PASSED")
sys.exit(1 if failures else 0)
