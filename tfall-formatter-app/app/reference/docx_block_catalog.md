# Block catalog — learning-resource (.docx) doc-spec

A doc-spec is JSON:

```json
{ "title": "Name of the experience", "subtitle": "Series / subtitle", "blocks": [ { "type": "...", ... } ] }
```

The renderer always adds the running header ("**Teach For All** | A Global Network") and the
footer strapline + page number. You only specify `title`, `subtitle`, and `blocks`.

## `section` — orange H1 + ordered content
Use for Overview, Key Takeaways, Best practices, Stories/Quotes, etc.
`content` is an ordered list; each item is one of:
- `{ "para": "…" }`
- `{ "bullets": [ "plain" | { "lead": "Bold lead-in.", "text": "rest" } ] }`
- `{ "subheading": "…" }`  (black Montserrat-bold H2, on its own)
- `{ "subheading": "…", "para": "…" }` or `{ "subheading": "…", "bullets": [ … ] }`

## `callout` — teal-bordered box (e.g. "Next steps")
`{ "type": "callout", "heading": "Next steps", "content": [ … same item forms … ] }`

## `panel` — shaded box with header bar
`style: "light"` = grey bar / black heading (Resources). `style: "bar"` = charcoal bar / white heading (Featured Text).
`{ "type": "panel", "style": "bar", "heading": "…", "content": [ … ] }`

## `table` — teal header row, alternating rows
`{ "type": "table", "headers": ["A","B"], "rows": [ ["…","…"] ] }`

## `quote` — centered Georgia-italic orange pull quote with teal marks
`{ "type": "quote", "text": "…", "name": "Wendy Kopp", "role": "…" }`

## `color_reference` — brand swatch grid (internal docs only)
`{ "type": "color_reference" }`

## Planner rules
- Sentence case headings. Bullets ≤ ~2 lines; optional bold lead-in.
- Hyperlinks render red + underlined. Never invent stats or quotes.
- Strip placeholder text ("Lorem ipsum", "Sample text", "List item").
- Red is for the wordmark and hyperlinks only.
