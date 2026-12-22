---
name: people-picker
description: Pick synthetic people from the Generated Photos gallery through the Generated Photos MCP, so a layout gets realistic faces or full-body humans that fit each role and stay the same person on every screen. Every image is AI-generated and no real person is behind it. Use when a UI, landing page, deck or mockup needs avatars, portraits, team or About photos, a hero person or a crowd, when avatar placeholders or stock portraits are to be replaced, when the user mentions Generated Photos or AI-generated faces or people, and when a person already chosen must appear again. For faces of demo and test records use `seed-avatars`. For look-alikes of a given photo use `photo-lookalike`.
---

# Generated Photos: people for a layout

The Generated Photos MCP searches a gallery of synthetic people: faces (`type=face`, a square
portrait) and full-body humans (`type=human`). Every image is AI-generated. No real person is
behind it. The tools give you the gallery and no judgement. This skill adds the judgement.

Four facts shape every step.

**1. A request costs the same at any `per_page`.** `search_images`, `find_similar` and
`find_similar_by_image` count one request each, whether the page holds 1 image or 50. One search
can serve a whole group of slots. Ten small searches cost ten requests.

**2. No filter names a job, a garment or a background.** The filters are gender, age, ethnicity,
emotion, eye colour, hair colour, hair length and, for humans, body type and pose. "A nurse"
cannot be searched. Choose by the attributes the brief states, and say that nothing else is promised.

**3. Filter values depend on the type and are case sensitive.** A face says `female` and
`young-adult`. A human says `Female` and `Young adult`. A value the gallery does not know is not
an error: the search returns `total` 0 and still counts as a request. Read `list_filters` for the
type before you search.

**4. The images come under the
[Generated Photos terms](https://generated.photos/terms-and-conditions).** The terms do not allow
compiling datasets, or caching or downloading the images as files. Only images purchased through
the API at 1024x1024 px may be used to train, fine-tune and evaluate AI models; the 256 px previews
of a search are for display only. The hard rules below follow from that and from being honest about
what a picture is.

If the Generated Photos tools are not listed, say that the Generated Photos MCP is not connected and
stop. Never write an image id or a link from memory, and never build one.

## The loop

**0. Read the lock.** Look for `generated-photos.json` next to the project. A person recorded there
is reused, never searched again, so the same face stays on every screen and in the next session.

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

`people` is keyed by slot. Write `link` exactly as the result gave it, and `transparent` as the
cutout link or `null`. Add `medium` and `large` with the 512 and 1024 px links only when you
fetched them (step 8). Keys you
do not know stay as you found them. The other two skills of this plugin add to `people` too.

**1. Find the slots.** In an existing project, scan for what stands in for a person:
`avatar-placeholder`, `user.png`, `i.pravatar.cc`, `randomuser.me`, stock portraits, initials in a
circle, an empty `<img>` in a testimonial or team block. For a new layout, take the slots from the
brief. Write the list before the first search, one row per slot:

| Slot | Type | Attributes the brief or the data states | How many |
| --- | --- | --- | --- |

Fill the attribute column only from what the user or the data said. A slot with nothing stated has
no filter: leave it open and vary it on purpose across the set. `references/CASTS.md` has starting
lists for common projects.

**2. State the budget.** One line, for example: "6 searches, plus `list_filters` and `account_info`
(free)". Ask the user before a task needs more than 20 requests. Before a run of many requests,
call `account_info` once: it is free and shows the plan, the balance, the prices and any refusal
that would stop you. Never quote a price from memory. The tools state the price.

**3. Read the filters once per type.** `list_filters(type=…)` is free. Narrow it with the filters
you already chose to see how many images are left before you pay for a search. Pass `search_images`
only the filters its own schema lists: `list_filters` can name more (`face` and `head_pose` today).
`references/FILTERS.md` maps plain words to values.

**4. One search per group.** Slots with the same attributes share one search, `per_page` up to 50.
Different attributes, different search. Use `order_by=diversity` (the default) for named roles and
`random` for crowds and filler. Give each group a different filter combination, so the set does not
read as one person in six photos. If `total` is 0, drop one filter. Do not try values at random: each
try costs a request. Ask for `page` 2 only when page 1 cannot fill the group.

**5. Choose from `meta`, then let a person look.** Match each pick to the attributes the slot
states. Do not put two picks with the same `meta` side by side. Do not rank by `confidence`: the
tools do not say what it measures. Build one contact sheet and open it, with no MCP calls:

```html
<!-- sheet.html: per candidate, <img src="LINK AS RETURNED" width=".." height=".."> + id + meta -->
```

`open sheet.html` for the user. Do not fetch image bytes yourself to look at them: a download
counts as a copy. The user looks at the sheet. You read `meta`.

**When nobody is watching.** In a subagent, a batch job or any run with no human at the other end,
build the sheet anyway and say in your report which picks were chosen on `meta` alone and that no
one has looked at them.

**6. Place the links as returned.** Use `urls.<size>.photo` for the size that fits: the smallest
entry whose pixel width is at least twice the width on screen. Read the sizes from the keys of
`urls`, never from memory. Set `width` and `height` from the result, so the layout does not shift.
A full-body human is portrait, a face is square.

- Use the link as is. Never rebuild, shorten or rewrite it.
- No caching image proxy or optimizer between the link and the page: a framework image optimizer
  that fetches and stores a copy (for example `next/image` without `unoptimized`) is the thing to
  avoid. A plain `<img>` is right.
- `transparent` is the same image without the background, or `null`. Use it on a brand colour. When
  it is `null`, use `photo` and say so.
- Alt text says what is visible ("Smiling woman with short grey hair"). It never names a person.
  Where a name sits next to the picture, the alt text is empty.

**7. Write the lock.** One entry per slot, as in step 0. Read `references/LAYOUT.md` for the
details of cutouts, crowds and ratios.

**8. More like this, and a bigger size.** `find_similar(id)` returns images that look like a chosen
one: one request. A search gives one size, the 256 px preview. It is enough for avatars and for
cards up to 128 px wide. When a layout needs a bigger image (a card wider than 128 px, a hero), use
the step below: one purchase gives the 512 and the 1024 px image.

## The 1024 px step

`get_image` returns the 512 and 1024 px links for one id. It is not read-only. It can charge the
account's balance, so it never runs on a guess.

1. Call `account_info` with `image_id` (free). The `image` block says what `get_image` of that image
   costs this account: `owned`, `charge`, `source` (`subscription`, `balance` or `null`) and
   `refusal`. The same answer holds `prices.request`, the price of one search.
2. If `refusal` is set, tell the user what it says. Stop.
3. If `source` is `subscription`, it counts one request. Call `get_image`.
4. If `source` is `balance` and `charge` is not above `prices.request` (a repeat of an image the
   account already got), call `get_image` without `accept_cost_usd`. It costs like a search. Count it
   in the budget.
5. If `source` is `balance` and `charge` is above `prices.request`, tell the user the sum and ask.
   After a yes, call `get_image` with `accept_cost_usd` set to the `amount` of `charge`, as the
   string the tool gave. Never a larger amount, to get past a check.
6. A run with no human to ask never takes step 5. Use the 256 px link and say so.

If the result is `confirmation_required`, it names the sum and charged nothing: ask the user, and
pass that exact sum only if they agree. If it is `price_above_max`, the price rose: call
`account_info` again and ask again. Do not loop. Write the `medium` and `large` links into the
lock.

## When a call is refused

A refusal has `error` and `code`, and sometimes `url`, the account page where the person acts.
Tell the user what `error` says, and give the `url` when there is one. Do not retry in a loop.

| Code | What it means | What you do |
| --- | --- | --- |
| `sign_in_required` | The server has no valid sign-in | Ask the user to connect again or check the key |
| `card_required`, `insufficient_balance`, `payment_required` | The account cannot pay | Tell the user. The account page is the place to act |
| `quota_exceeded` | The subscription period is used up | `account_info` shows `reset_at`. Stop until then |
| `account_suspended` | Generated Photos suspended the account | Tell the user. Support lifts it |
| `confirmation_required`, `price_above_max` | A price check on `get_image` | See the 1024 px step |
| `unavailable` | The service could not answer | Say so. Try once more later, not in a loop |

Any other code: read `error` and tell the user. Never hide a refusal behind a smaller result.

## Hard rules

| Do not | Why |
| --- | --- |
| Download, copy or save an image into the project, or rebuild a link | The terms rule out caching and downloading the files |
| Collect more than the slots need, or "all the women over 60" | The terms rule out compiling datasets and stockpiling |
| Use the 256 px previews for training, face recognition or evaluation sets | The previews are for display only; only images purchased at 1024 px may train AI models |
| Attach a synthetic face to a claimed real customer, employee or expert, or to a quote said to be real | The person does not exist. A review or a team page that says otherwise deceives. See below |
| Guess ethnicity from a name, or gender from a name the user did not state | A guess is not data. Match only on fields the data names |
| Promise a job, a uniform or a setting ("a nurse in scrubs") | No such filter exists. Say what the attributes are and let the user look |
| Claim legal clearance for a picture, or say it needs no release | The terms leave the decision on releases to the person who uses the image |
| Take on a job the terms reserve for written consent | See `references/LICENCE.md`. Name the contact there and stop |

**Synthetic faces for mockups, placeholders and clearly fictional characters are the use.** A team
page in a prototype is fine. If the page will go live and present these people as the company's real
staff, customers or experts, stop and say that they are synthetic. Offer the real photos instead.

**Say what the pictures are.** In the hand-back, write "synthetic, no real person behind it". Choose a
child, an infant or a teenager only when the brief names one.

## What to hand back

Per slot: the `id`, the link used and its size, `type`, `meta` as read, and whether a cutout exists.
Then:

- the number of requests spent, and the `charged` and `balance` figures the results reported;
- which picks were chosen on `meta` alone;
- one licence note: the images are synthetic, they come under the Generated Photos terms (link in
  `references/LICENCE.md`), and a plan may require attribution;
- one sentence on lifetime: how long an image may stay in a product after the balance is spent or a
  subscription ends is set by the terms, not by a link that still opens, so check them before the
  layout ships.

If the tools are unavailable, say so and stop.

## Reference files

- `references/FILTERS.md`: plain words to filter values for faces and for humans, and the traps.
- `references/CASTS.md`: slot lists for a testimonial block, a team page, onboarding, a social or
  dating demo, a fitness or fashion page, game characters and crowds.
- `references/LAYOUT.md`: ratios, size choice, cutouts, alt text, the sheet.
- `references/LICENCE.md`: what the terms say that shapes the work, in short, with the contact.
