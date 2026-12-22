# Changelog

All notable changes to the **generated-photos** plugin are documented here.
Format: [Keep a Changelog](https://keepachangelog.com); versioning: [SemVer](https://semver.org).
The plugin version lives in four manifests that have to agree: `plugin.json`,
`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` and `.cursor-plugin/plugin.json`.

## [0.1.0] — 2026-12-22

First release: three skills over the Generated Photos MCP server.

### Added

- **`people-picker` casts people into a layout.** It reads the lock, lists the people a layout needs before it searches, states the number of requests it will spend, reads the real filter values per type, runs one search per group of slots, builds a contact sheet from the returned links, places the links as returned and writes each chosen person into `generated-photos.json`, so the same face appears on every screen and in the next session. It asks before a task needs many requests and before a payment from the balance.
- **A search gives the 256 px preview; the 512 and 1024 px images are a priced step.** A search and a look-alike search return only `small` (256 px). `people-picker` writes `"size": "small"` into the lock and uses the 256 px link for avatars and small cards. For a bigger card or a hero, `get_image` gives the 512 and 1024 px images in one purchase. The skill checks the price with `account_info` for the image, tells the user the sum when it would come from the balance, passes the sum the user agreed to and never a larger one, and never pays in a run with nobody to ask.
- **`seed-avatars` gives demo and test records faces.** It groups records by the fields they hold, searches once per group, gives each record one face and writes the link and the image id into the file. It matches only on stated fields and refuses production tables, training sets built from search previews and identity documents.
- **`photo-lookalike` finds synthetic look-alikes of a photo the user already hosts.** It asks whose photo it is, tells the user that Generated Photos downloads the photo to compare it, runs one search and shows the closest synthetic people. It does not identify anyone, does not support impersonation and does not take a photo of a minor.
- **Reference notes** for the first skill: plain words to filter values for faces and for humans, slot lists for common projects, layout details and a short guide to what the Generated Photos terms mean for the work.
- **Packaging** for Claude Code, Codex, Cursor, GitHub Copilot CLI, any Agent Plugins v1 client and the community `skills` installer: four manifests, three marketplace entries and one server declaration in the two formats the clients read.
- **Checks in CI.** One script checks the manifests, the skill documents and the rules of the text: no other product's names, no promise that a link lasts, no claim of legal clearance, only tools the server has. A second script checks that a checkout on Linux, macOS and Windows keeps line endings, file names and the case of cited paths. A third checks the date of the top entry of this file on a release.
