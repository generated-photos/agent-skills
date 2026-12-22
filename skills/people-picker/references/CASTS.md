# Cast lists for common projects

Start from a list, then change it to fit the brief. A row without attributes means "none stated":
leave the filter open and vary the slot on purpose. Each group of rows with the same attributes is one
search.

Every list is for a mockup, a prototype or a placeholder. Faces that fill a block for real, live
customers are a different job: see `LICENCE.md` in this folder.

## A testimonial block (mockup)

| Slot | Type | Attributes | How many |
| --- | --- | --- | --- |
| Quote author | face | none stated, vary gender and age across the three | 3 |

Label the quotes as sample text in the mockup. Do not attach a company, a job title or a figure that
looks like a real customer's.

## A team or About page (mockup)

| Slot | Type | Attributes | How many |
| --- | --- | --- | --- |
| Team member | face | none stated, vary gender, age and emotion across the set | 4 to 8 |

One search with `per_page` 50 and `order_by=random` gives candidates for the whole row. The same
choice covers every screen that shows the team: the lock keeps it.

## Onboarding or a welcome screen

| Slot | Type | Attributes | How many |
| --- | --- | --- | --- |
| Guide or host | face | the tone the brief states, for example `emotion=joy` | 1 |
| Cutout for a coloured card | face | the same person, `transparent` link | 1 |

## A social, dating or community demo

| Slot | Type | Attributes | How many |
| --- | --- | --- | --- |
| Profile photos | face | the gender and age group of each demo profile | per profile |
| Chat or feed avatars | face | none stated | per row |

Demo profiles stay in a demo or test environment. Records in a table go through
`seed-avatars`.

## A fashion, fitness or lifestyle page

| Slot | Type | Attributes | How many |
| --- | --- | --- | --- |
| Model | human | `body_type` and `pose_type` the brief states | per shot |
| Hero cutout | human | `transparent` link on a brand colour | 1 |

There is no clothing or sport filter. Say that the pictures show the attributes asked for, and not a
uniform, a garment or an activity.

## Game characters and crowds

| Slot | Type | Attributes | How many |
| --- | --- | --- | --- |
| Named character | human or face | what the design states | 1 each |
| Crowd | human | none stated, `order_by=random` | 10 to 30 |

A crowd uses one search per 50. Do not collect more people than the scene shows.

## A deck or a report

| Slot | Type | Attributes | How many |
| --- | --- | --- | --- |
| Persona | face | what the persona sheet states | 1 each |

A persona is a fictional person. Say so on the slide.
