# The short file that describes a showcase

Write only the words and the choices. The person adds the pictures in the editor. Only `name` is needed.

## Example

```json
{
  "name": "The village bell",
  "languages": ["en"],
  "tagline": "A village without its bell, a dark cave and a Bat King.",
  "about": "The bats took the bell. Talk to the villagers, find a sword and get it back.",
  "features": ["Village: people to talk to and a quest", "Cave: blocks to push and a boss"],
  "controls": [["Arrows", "walk"], ["Space", "talk and attack"]],
  "tags": ["game", "web"],
  "people": ["ana"],
  "color": "#a51d8f",
  "cover": { "layout": "split", "font": "shop", "tagline": true },
  "video": { "seconds": 12 }
}
```

## The words

| Field | What it is |
|---|---|
| `name` | the name of the game or website |
| `tagline` | one sentence that says what it is. It can go on the cover, and it closes the video |
| `about` | one or two paragraphs, with an empty line between them |
| `features` | what it has, one thing for each. `Levels: ten` puts Levels in bold |
| `controls` | pairs with the key and what it does. Leave it out for a website |
| `links` | `play`, `download` and `code`, each with a full address. Only addresses the person gave you |
| `tags` | short words |
| `people` | who made it, with their GitHub names |

**Two languages:** use `"languages": ["pt", "en"]`, and any text can then be `{ "pt": "…", "en": "…" }`. Only Portuguese and English exist, and the first one is the main one.

## The choices

| Field | What it is |
|---|---|
| `color` | the project's color. Without it, the editor takes one from the pictures |
| `cover.layout` | `split` (two or three pictures cut at an angle), `single`, `wall` (all of them, tilted), `window` or `phone` |
| `cover.font` | `poster`, `shop`, `pixel`, `round` or `clean` |
| `cover.title`, `cover.tagline` | `false` leaves the name out, and `true` adds the sentence |
| `video.seconds` | from 2 to 60 |
| `video.title` | `false` leaves out the opening and the end |
