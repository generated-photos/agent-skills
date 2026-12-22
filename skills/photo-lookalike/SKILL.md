---
name: photo-lookalike
description: Find synthetic look-alikes of a photo that is already on the web, through the Generated Photos MCP, so a design can use an AI-generated person in place of a real one. Returns gallery faces or full-body humans ranked by likeness. A look-alike is not the person and never proves who anyone is. Use when the user wants to replace a real person's photo in a mockup or deck with a synthetic one, or wants more people who look like a gallery image already chosen. For picking people from a brief use `people-picker`.
---

# Generated Photos: look-alikes of a photo

A mockup often carries a real person's photo that must not ship. This skill finds synthetic people
who look similar, so the design keeps its mood and loses the real face. A look-alike is a different,
synthetic person. It is not the person in the photo, and likeness is not evidence of identity.

`find_similar_by_image` takes the web address of a photo, not a file. **Generated Photos downloads
that photo to compare it.** The address goes from the MCP server to Generated Photos. The skill says
so before it runs.

If the Generated Photos tools are not listed, say that the Generated Photos MCP is not connected and
stop. Never write an image id or a link from memory, and never build one.

## The sequence

**1. Settle whose photo it is.** Ask: is the photo the user's own, or may the user use it for this
design? If the answer is no or unclear, stop. If the photo shows a child, or the user says it does,
stop: this skill does not take photos of minors.

**2. Get an address that already exists.** The tool takes an `http(s)` address of a JPEG, PNG or WEBP
of a person, up to 5 MB. Ask for an address the user already has: their site, their CDN, a public
page. Never upload a private photo to a third-party host to make an address. A file on disk, a
screenshot or a link that needs a sign-in cannot be used. Say so, and offer `people-picker` with
filters from the brief instead.

**3. Tell the user, then call once.** One sentence: "The address of this photo goes to Generated
Photos, which downloads it to compare it." Then one `find_similar_by_image` call: `image_url`,
`type=face` for a portrait or `type=human` for a full-body human, `per_page` up to 50. It
counts as one request of the account, whatever the page size. Do not call it again to "see more"
unless the user asks.

**4. Show the candidates.** Build one contact sheet from the returned links, as in the
`people-picker` skill, and open it. The closest come first. Do not fetch the image bytes
yourself. Give the user `id`, size and `meta` for each. Say that these are synthetic people who look
similar, nothing more.

**5. The user picks.** Keep the chosen `id` and link in `generated-photos.json` under `people`, with a
slot name the user gave and `"from": "lookalike"`. Do not write the address of the source photo into
the lock, the report or the code. The user already has it.

**6. More like the chosen one.** `find_similar(id)` takes a gallery image and returns near neighbours:
one request.

## Hard rules

| Do not | Why |
| --- | --- |
| Say who is in a photo, or search for a person | A look-alike is not an identification |
| Support impersonation: a fake profile of a real person, getting past a verification, "the same person on another site" | The skill replaces a real face in a design. It never imitates one |
| Take a photo of a minor | The terms prohibit harm to minors, and the skill takes no risk with a child's photo |
| Say or imply that the look-alike is the person, or that likeness proves anything | The gallery person is synthetic and a different person |
| Upload a file or make a public address for a private photo | The tool takes an address only, and a private photo must stay private |
| Keep or repeat the source photo's address beyond this task | It belongs to the user |
| Download or copy a candidate | The terms rule out downloading the files. Use the link as returned |
| Claim legal clearance for the pictures | The terms leave the decision on releases to the person who uses the image |

## What to hand back

- The chosen `id`, the link used, `type` and `meta` as read, and that it came from a look-alike search.
- Requests spent, and the `charged` and `balance` the result reported.
- A sentence that the look-alike is synthetic, no real person is behind it, and it is not the person
  in the user's photo.
- The images come under the [Generated Photos terms](https://generated.photos/terms-and-conditions);
  a plan may require attribution. How long an image may stay in a product after the balance is spent
  or a subscription ends is set by the terms, not by a link that still opens.

If the tools are unavailable, say so and stop.
