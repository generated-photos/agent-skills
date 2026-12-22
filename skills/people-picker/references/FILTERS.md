# Filters: plain words to values

Read this after `list_filters`, not instead of it. The values below were read from the gallery on
2026-11-23. The gallery changes. If `list_filters` and this file disagree, `list_filters` is right.

## Three traps

- **The two types do not share values.** A face says `female`, `young-adult`, `grey`. A human says
  `Female`, `Young adult`, `Gray`. The case is part of the value.
- **A wrong value is not an error.** `search_images(type="face", gender="Female")` returns `total` 0
  and counts as a request. Check the value in `list_filters` first.
- **The examples in a tool's parameter description are not the list.** They say `gray` for an eye
  colour and `red` for hair. The face list says `grey` for eyes and has no `red` hair. Use
  `list_filters`.

`list_filters` may also name filters that `search_images` does not take (`face` and `head_pose` for
faces today). Pass `search_images` only the filters its schema lists.

## Faces (`type=face`)

| Filter | Values |
| --- | --- |
| `gender` | `female`, `male` |
| `age` | `infant`, `child`, `young-adult`, `adult`, `elderly` |
| `ethnicity` | `white`, `black`, `latino`, `asian` |
| `emotion` | `joy`, `neutral` |
| `eye_color` | `brown`, `grey`, `blue`, `green` |
| `hair_color` | `brown`, `black`, `blond`, `gray` |
| `hair_length` | `short`, `medium`, `long` |
| `body_type`, `pose_type` | no values for faces |

## Humans (`type=human`)

| Filter | Values |
| --- | --- |
| `gender` | `Female`, `Male`, `Boy`, `Girl`, `Non-binary` |
| `age` | `Infant`, `Child`, `Teenager`, `Young adult`, `Adult`, `Middle-aged`, `Elderly`, and a loose `45 years` |
| `ethnicity` | A long list, over a hundred, mostly nationalities or regions (`African American`, `Japanese`, `Brazilian`). Read it from `list_filters` |
| `hair_color` | `Blonde`, `Black`, `Gray`, `Brown`, `White`, `Ginger` |
| `body_type` | `Athletic`, `Average`, `Overweight`, `Fit`, `Thin`, `Curvy`, `Very thin` |
| `pose_type` | `front view`, `back view`, `profile view` |
| `eye_color`, `hair_length`, `emotion` | no values for humans |

## Words to values

| The brief says | Face | Human |
| --- | --- | --- |
| "a young woman" | `gender=female`, `age=young-adult` | `gender=Female`, `age=Young adult` |
| "a man in his forties or fifties" | `gender=male`, `age=adult` | `gender=Male`, `age=Middle-aged` |
| "an older person" | `age=elderly` | `age=Elderly` |
| "a teenager" | no teenager value: do not guess | `age=Teenager` |
| "a smiling person" | `emotion=joy` | no emotion filter: look at the sheet |
| "a serious look" | `emotion=neutral` | no emotion filter |
| "full body, walking" | not a face | `type=human`; pose is only `front view`, `back view`, `profile view` |
| "a plus-size model" | not a face | `body_type=Overweight` or `Curvy`: show the user the choice |
| "a doctor", "a nurse", "a developer" | no job filter | no job filter: choose by stated attributes |

## What the data may decide

- Use an attribute only when the user or the data states it.
- Gender from a first name only when the user said to do it. Ethnicity from a name never.
- The `ethnicity` filter is a way to show a varied set when the user asks for one. It is not a way
  to guess who a named person "should" look like.
- A child, an infant or a teenager only when the brief names one.
