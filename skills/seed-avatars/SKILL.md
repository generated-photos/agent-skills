---
name: seed-avatars
description: Give demo and test records realistic AI-generated faces from the Generated Photos MCP, matched to the fields the records already hold, such as gender and age group, with no face used twice. Every image is synthetic and no real person is behind it. Use when a seed file, fixture, JSON mock, CSV or database seed has users, customers, patients, drivers or team members without avatars, or when the user asks for demo data that looks alive. For faces placed in a page layout use `people-picker`.
---

# Generated Photos: faces for demo and test records

A seed file with `avatar: null` makes a demo look empty. A seed file full of one stock face makes it
look fake. This skill gives every record its own synthetic face, chosen from fields the record
already holds, for the price of a few requests.

The Generated Photos MCP counts one request per search, whether the page holds 1 image or 50. Group
the records, search once per group, and hand out the candidates. The images are AI-generated and no
real person is behind any of them. They come under the
[Generated Photos terms](https://generated.photos/terms-and-conditions), which do not allow compiling
datasets, or caching or downloading the images as files. Only images purchased through the API at
1024x1024 px may be used to train AI models; the 256 px previews are for display only.

If the Generated Photos tools are not listed, say that the Generated Photos MCP is not connected and
stop. Never write an image id or a link from memory, and never build one.

## The sequence

**0. Read the lock and the data.** Open `generated-photos.json` if it exists. Every id in its
`people` is a face already used in a layout: do not give it to a record. Open the seed file and read
the fields each record holds. Read any ids already in it: they are taken too.

**1. Check that this is demo or test data.** Seed files for a demo, a fixture, a mock API, a
staging database and a local database are the job. A table that real users will see as real people
is not. If the target is a production database, stop and say so.

**2. Choose the grouping from the fields.** Match only on fields the data names:

- `gender` (or `sex`) and an age or age group give a group such as `female`, `adult`.
- A first name does not give a gender, unless the user said to read gender from the name.
- A name or a country never gives an ethnicity. Use `ethnicity` only if a column states it.
- No filter names a job. A `role` or `occupation` column does not narrow the search.
- Child and teenager records get a child or teenager face only when a column says so.

A record with none of these fields falls into one open group, and its faces vary on purpose.

**3. State the budget.** One line: "N groups, N searches, `list_filters` free". The cost is
the number of searches, not the number of faces. Read `list_filters` once per type (free) to get the
values: a face says `female`, `young-adult`; a human says `Female`, `Young adult`. A wrong value
returns 0 images and still counts as a request. The `people-picker` skill keeps notes on the
values.

Ask the user before a run that needs more than 20 requests or more than 200 records.

**4. One search per group.** `search_images` with the group's filters, `per_page` 50 and
`order_by=random`. For a group larger than 50, take `page` 2 only when page 1 is used up. Use
`type=face` for avatars. Use `type=human` only when the records need a full-body picture.

**5. Give each record one face.** Take the candidates in the order returned. Give one image to one
record, and never the same id twice in the file. If a group has fewer candidates than records, say
so and ask. Do not reuse a face to fill the gap.

**6. Write the link and the id into the file.** Put the link in the record's avatar field as the
search returned it (`urls.<size>.photo`, the smallest size that fits the avatar), and the `id` beside
it, for example `avatar_url` and `avatar_image_id`. Do not rebuild a link. Do not download a file. If
the data has no avatar field, add `avatar_url` and say so. Keep the seed format: JSON stays JSON, CSV
gets two columns.

**7. Report.** See below.

## Hard rules

| Do not | Why |
| --- | --- |
| Download, copy or save a face into the repo or the database | The terms rule out caching and downloading the files. The link is the asset |
| Fill a table with thousands of faces | Stockpiling is ruled out, and a demo does not need it |
| Build data for model training, face-recognition tests or evaluation sets from search previews | The previews are for display only, and the terms rule out compiling datasets |
| Use one face for two records | A repeated face breaks the demo |
| Guess ethnicity from a name, or gender from a name the user did not state | A guess is not data |
| Put these faces on a table that real users see as real people, or on identity documents | The people do not exist. The terms prohibit content meant to deceive |
| Claim legal clearance for the faces | The terms leave the decision on releases to the person who uses the image |

## What to hand back

- The file changed, the number of records, and the number of groups.
- Requests spent, and the `charged` and `balance` the results reported.
- Which fields decided each group, and which records had none.
- A sentence that the faces are synthetic, with no real person behind any of them, and that they
  come under the Generated Photos terms (link above); a plan may require attribution.
- One sentence on lifetime: how long an image may stay in a product after the balance is spent or a
  subscription ends is set by the terms, not by a link that still opens.

If the tools are unavailable, say so and stop.
