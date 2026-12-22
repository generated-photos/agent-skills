# Generated Photos Agent Skills: AI-generated faces and people for mockups and demo data

Generated Photos Agent Skills is a plugin for Claude Code, Codex, Cursor and GitHub Copilot that gives
your coding agent realistic AI-generated faces and full-body humans from the
[Generated Photos](https://generated.photos) gallery. Three [Agent Skills](https://agentskills.io) pick
people for a layout, fill demo and test data with faces that match each record, and find synthetic
look-alikes of a photo you host. Every image is synthetic and no real person is behind it. The plugin
bundles the Generated Photos MCP server: install it and sign in once in the browser, no API key to paste.

- `people-picker` casts people into a layout and keeps each person the same on every screen.
- `seed-avatars` gives demo and test records faces that match the fields the records already hold.
- `photo-lookalike` finds synthetic look-alikes of a photo you already host.

> [!NOTE]
> **Technical Preview**
>
> The skills and the server they connect to are in early release and under active development.
> Expect changes, and check back for updates.

## Why

The MCP server gives an agent a gallery and a handful of tools, and no judgement. Four facts of the
tools decide how it should be used, and the skills are built around them:

1. **A request costs the same at any page size.** A search counts as one request whether the page
   holds 1 image or 50. The skills list the people a layout needs first, group the slots that share
   attributes, and search once per group.
2. **No filter names a job or a garment.** The attributes are gender, age, ethnicity, emotion, eye
   and hair colour, hair length and, for full-body humans, body type and pose. "A nurse" is not
   searchable. The skills match only on what the brief or the data states, and say what is not
   promised.
3. **Filter values differ between faces and people, and case matters.** A wrong value returns no
   images and still counts as a request. The skills read the real values first.
4. **The images are licensed, not free to copy.** Saving a picture into the repository is the usual
   way to put it on a page, and the Generated Photos terms do not allow downloading or caching the
   files. The skills put the link in as the server returned it.

The skills keep the chosen people in `generated-photos.json`, so the same face appears on every
screen and in the next session, and they say plainly what the pictures are: synthetic people for
mockups, placeholders, demo data and clearly fictional characters.

## Examples

Ask in plain words. The skills trigger by intent, so you do not have to name them.

- "Fill the About page of this mockup with a team of six people."
- "Replace the avatar placeholders on this dashboard with realistic faces."
- "Give every user in `seed/users.json` a face that matches their gender and age group."
- "Show a full-body human on a brand-colour background for the hero section."
- "Add a crowd of twenty to this game scene."
- "Find synthetic look-alikes of the portrait at this web address for my pitch deck."

## Install

### Claude Code

```
/plugin marketplace add generated-photos/agent-skills
/plugin install generated-photos@generated-photos
```

That registers both the skills and the Generated Photos MCP server. Approve the server on first use,
sign in when the browser opens, and start asking for people. `/mcp` signs in again later if you need
it.

### OpenAI Codex

```
codex plugin marketplace add generated-photos/agent-skills
```

Then install **generated-photos** from the plugin browser (`/plugins`, or the Plugins section in the
Codex app). The skills trigger by intent — just ask for people.

The plugin bundles the MCP server here too, so installing it registers `generated-photos` — check
with `codex mcp list`, and sign in with `codex mcp login generated-photos`.
`.codex-plugin/plugin.json` points `mcpServers` at the root `./mcp.json`, the file every Agent Plugins
v1 client reads. Claude reads its own `.mcp.json` instead. Both files declare the same server, and CI
fails if their URLs differ.

On an older Codex that does not read `mcpServers` from a plugin manifest, add it yourself:

```
codex mcp add generated-photos --url https://mcp.generated.photos/mcp/
```

or in `~/.codex/config.toml`:

```toml
[mcp_servers.generated-photos]
url = "https://mcp.generated.photos/mcp/"
```

Either way the server has to be there: image ids come from the server and nowhere else, so without it
a skill reports that it is not connected rather than guessing an id.

### Cursor

Cursor installs plugins from marketplaces. `.cursor-plugin/plugin.json` is the Cursor manifest, and
`.cursor-plugin/marketplace.json` lists the plugin from the repository root. A team can import this
repository as a team marketplace and install **generated-photos** from it.

Cursor finds the skills in `skills/`. It reads the server from both `mcp.json` and `.mcp.json`; both
files name it `generated-photos`, so Cursor lists one server. Sign in with **Connect** on the server
when Cursor asks.

### GitHub Copilot CLI

```
copilot plugin marketplace add generated-photos/agent-skills
copilot plugin install generated-photos@generated-photos
```

Copilot CLI reads the marketplace from `.claude-plugin/marketplace.json` and installs the plugin in
the Agent Plugins v1 format: the three skills and the Generated Photos server. `copilot mcp list`
shows `generated-photos` under the plugin servers.

### Any Agent Plugins v1 client

The repository root is a conforming [Agent Plugins v1](https://agent-plugins.org/specification)
package: `plugin.json` is the portable manifest, `mcp.json` declares the server, and `skills/` is the
location the spec fixes for skill discovery. Clients on the
[compatible clients](https://agent-plugins.org/compatible-clients) list pick up both the skills and
the server from those files.

In **VS Code**, no marketplace is needed — run `Chat: Install Plugin From Source` from the Command
Palette and paste the repository URL.

`.claude-plugin/`, `.codex-plugin/` and `.cursor-plugin/` keep their manifests, because Claude Code is
not on the compatible-clients list yet, and Codex and Cursor read their own. Claude reads `.mcp.json`,
which declares the same server as `http`: the Claude directory, chat and Cowork accept `http` and
reject the `streamable-http` name that Agent Plugins v1 requires.

### Any agent via npx

Using the community [`skills`](https://www.npmjs.com/package/skills) installer (installs the bare
skills, not the plugin or marketplace):

```
npx skills add generated-photos/agent-skills
```

That installs all three skills; pick one with `--skill people-picker` and an agent with
`-a claude-code`:

```
npx skills add generated-photos/agent-skills --skill people-picker -a claude-code
# -a codex to target Codex instead, or '*' for every detected agent; add -g for a global install
```

This does not register the MCP server: `npx skills add` installs skills alone. Add the server for your
client as shown above. Until you do, a skill that needs the gallery has nothing to search and says so.

## Cost and account

The MCP server works on a Generated Photos account, with a subscription or a balance.

**Searches count requests.** `search_images`, `find_similar` and `find_similar_by_image` each count one
request of your plan or balance, whatever the page size. `list_filters` and `account_info` are free.
The skills do not quote prices. `account_info` and your account page show them.

**The 512 and 1024 px images can cost more.** Searches return the 256 px preview, which suits
avatars and small cards. `get_image` returns the 512 px and the full 1024 px sizes in one purchase. The agent checks the price first,
tells you the sum when it would be paid from the balance, and asks. A run with nobody to ask never
pays from the balance.

**Signing in.** Browser sign-in, once, with your Generated Photos account.

**A client without OAuth, or a build server** — send an API key instead. The account's API page on
generated.photos has the key. Write the header by hand:

```json
{
  "mcpServers": {
    "generated-photos": {
      "type": "http",
      "url": "https://mcp.generated.photos/mcp/",
      "headers": {
        "Authorization": "Bearer YOUR_API_KEY"
      }
    }
  }
}
```

In Claude Code the same thing is one command:

```bash
claude mcp add --transport http generated-photos https://mcp.generated.photos/mcp/ \
  --header "Authorization: Bearer YOUR_API_KEY"
```

## What's inside

```
plugin.json                   # Agent Plugins v1 manifest — the portable one
mcp.json                      # the server in Agent Plugins v1 format (streamable-http): Codex, v1 clients
.mcp.json                     # the same server in Claude's format (http): Claude Code, chat, Cowork
.claude-plugin/               # Claude Code manifest, marketplace, icon
.codex-plugin/                # Codex manifest
.cursor-plugin/               # Cursor manifest and marketplace
.agents/plugins/              # Codex marketplace entry
skills/
  people-picker/              # cast people into a layout
    references/               # FILTERS, CASTS, LAYOUT, LICENCE
  seed-avatars/               # faces for demo and test records
  photo-lookalike/            # synthetic look-alikes of a photo you host
.github/                      # CI and the packaging checks (not part of what an agent loads)
CHANGELOG.md  LICENSE  NOTICE  README.md
```

The plugin ships Markdown and JSON only. It has no script, no hook and no background process.

## The skills

**`people-picker`** reads the lock, lists every person the layout needs, states the number of
requests it will spend, reads the real filter values, runs one search per group of slots, builds a
contact sheet from the returned links for you to look at, places the links as returned, and writes the
lock. It asks you before a task needs many requests, and before a payment from the balance.

**`seed-avatars`** reads a seed file or fixture, groups the records by the fields they
hold, runs one search per group, gives each record its own face, and writes the link and the image id
into the file. It works on demo, staging and test data. It does not name a face twice.

**`photo-lookalike`** takes the web address of a photo of yours, tells you that
Generated Photos downloads it to compare it, runs one search, and shows the closest synthetic people.
A look-alike is a different, synthetic person. The skill does not identify anyone and does not take a
photo of a minor.

## The lock file

`generated-photos.json` sits next to the project. It records each chosen person, so the next screen
and the next session reuse the same face instead of searching again. Commit it.

```json
{
  "version": 1,
  "people": {
    "team-first": {
      "id": "<id from a search result>",
      "type": "face",
      "size": "small",
      "link": "<the photo link, as returned>",
      "transparent": null,
      "meta": { "gender": ["female"], "age": ["adult"] },
      "note": "About page, first card"
    }
  }
}
```

## What the plugin connects to

The plugin has no hooks and starts no background process. Everything below happens when a skill runs.

| Host | What goes there | What comes back |
|---|---|---|
| `mcp.generated.photos` | MCP tool calls: filter values that describe the people a layout needs (for example "adult, female"), image ids, and, for a look-alike search, the web address of the photo you name. Your sign-in, through OAuth in the browser, or an API key if you set one | Search results, links, the account's plan and prices |
| The Generated Photos sign-in service that the server names | The OAuth sign-in | Tokens for the server |
| The image host named in the links the server returns | The link of an image, loaded by the page you build or by the contact sheet | The image file |

The skills do not send your source code, your files or your conversation to any of these hosts.
Generated Photos operates all of them. The
[Generated Photos privacy policy](https://generated.photos/privacy-policy) covers what the server
keeps.

In your project, the skills write `generated-photos.json` (the lock), the changes you ask for in your
code or data, and a `sheet.html` contact sheet to choose from. The pages you build load images from the
image host in the visitor's browser; the plugin itself sends nothing there. For a look-alike search,
the address of your photo goes to the MCP server, which has Generated Photos download the photo to
compare it.

## The images and their terms

Every image is AI-generated. No real person is behind it. The images come under the
[Generated Photos terms](https://generated.photos/terms-and-conditions), not under this repository's
licence. The terms do not allow compiling datasets, or caching or downloading the images as files.
Images purchased through the API at 1024x1024 px may be used to train, fine-tune and evaluate AI
models; 256 px preview links are for display only. The skills therefore:

- put links in as returned and never download, copy or rebuild an image, and ask you to keep any image
  proxy or optimizer that stores copies away from these links;
- use synthetic faces for mockups, placeholders and clearly fictional characters, and never attach
  them to a claimed real customer, employee or expert;
- match people only on the attributes the brief or the data states, and never guess ethnicity from a
  name;
- say "synthetic, no real person behind it", and do not claim legal clearance;
- stop and name `work.with@generated.photos` when the job is one the terms reserve for written consent,
  such as web templates and UI kits, logos, or paid advertising campaigns.

A plan may require attribution (`Photos by Generated.Photos`): read the terms for your plan. How long
an image may stay in a product after the balance is spent or a subscription ends is set by the terms,
not by a link that still opens.

## Requirements

- A client that supports the Agent Skills standard (Claude Code, Codex, VS Code + Copilot, Cursor, …)
- Network access to `https://mcp.generated.photos/mcp/`
- A Generated Photos account with a plan or a balance, signed in through the browser on first use
- A Generated Photos API key **only** where the client cannot do OAuth, or on CI

## Support

Report a bug or a wrong choice in
[GitHub Issues](https://github.com/generated-photos/agent-skills/issues). Report a security issue
privately through the [Generated Photos contact page](https://generated.photos/contact-us), not in a public
issue. For your account, plan or billing, use the
[Generated Photos Help Center](https://intercom.help/generated-photos/en/).

## License

Apache-2.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE).

The license covers this repository, not the images. The images come under the
[Generated Photos terms](https://generated.photos/terms-and-conditions). If an image ships in a
product, read the terms for your plan first.
