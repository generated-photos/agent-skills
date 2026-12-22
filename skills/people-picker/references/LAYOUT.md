# Layout: sizes, cutouts, alt text, the sheet

## Sizes and ratios

- Read the sizes from the keys of `urls` in the result. Today a search returns one size, `small`
  (256 px), and `get_image` adds `medium` (512 px) and `large` (1024 px). A new size may appear.
  Never hard-code a key you did not read.
- Each size has `width` and `height`. A face is square. A full-body human is portrait, about
  0.71 wide to 1 tall (182 by 256, and 365 by 512 in the sizes read on 2026-11-23).
- Choose the smallest size whose pixel width is at least twice the width on screen. Avatars of 40 to
  64 px and cards up to 128 px take the 256 px preview of the search. A card of 200 to 250 px needs
  the 512 px image, and a hero the 1024 px one: both come from one purchase (see the 1024 px step in
  `SKILL.md`). Without that purchase, use the 256 px preview and say so.
- Set `width` and `height` on the `<img>`, from the result, so the page does not jump while it loads.
- Crop with CSS (`object-fit: cover`, `border-radius`). Do not save a cropped copy of the file.

## Cutouts

- `transparent` is the same person without the background, or `null`. A transparent PNG goes on a
  brand colour, a gradient or a card.
- When `transparent` is `null`, use `photo` and say so. Do not remove a background yourself: that
  needs a file copy.
- A cutout of a full-body human can overlap a section edge. Check the layout with the sheet
  open next to it.

## Links

- Use `photo` or `transparent` exactly as returned. A link you rebuilt from a pattern may point to
  nothing.
- Keep the link in the page or the data file, and the `id` next to it. The id is how a later session
  finds the same person.
- Use a plain `<img>`. If the framework has an image optimizer that fetches and stores copies, turn
  it off for these links, or use its unoptimized mode.

## Alt text

- State what is visible: age group, hair, expression ("Smiling man with short dark hair").
- Never name the person. The person does not exist, and a name next to a face reads as a real one.
- Where a name sits beside the picture, an empty `alt=""` is right.

## The contact sheet

One `sheet.html`, built from the links in the results, with no MCP call. One cell per candidate: the
image at its returned width and height, the `id`, and the `meta` fields that matter for the slot.
Group the cells by slot. Open it for the user. Do not commit it: the project does not need it.
