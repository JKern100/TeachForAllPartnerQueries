# Teach For All — layout catalog

Every layout below maps to a builder in `scripts/layouts.py`. Use the layout name in the `layout` field of each slide spec.

## title
Big red serif "Teach For All" (or `logo` image), grey "A Global Network" subtitle, world map background, 5 circular partner photos, standard footer.
```json
{"layout": "title", "logo": "/path.png", "subtitle": "A Global Network",
 "date": "Optional line", "world_map": "/path.jpg",
 "images": ["a.jpg","b.jpg","c.jpg","d.jpg","e.jpg"]}
```

## table_of_contents
Centered stack — section name in bold black serif, teal page number directly below.
```json
{"layout": "table_of_contents", "title": "Table of contents",
 "entries": [{"label": "Section A", "page": 3}]}
```

## section_divider
Teal background, huge white bold centered title, no footer.
```json
{"layout": "section_divider", "title": "Where we are headed"}
```

## one_column
Orange title + bullets (or body paragraph).
```json
{"layout": "one_column", "title": "...",
 "bullets": ["Item", {"text": "Item with subs", "sub": ["sub-bullet"]}]}
```

## one_column_with_subtitle
Adds centered italic grey subtitle.

## two_column
50/50 split. Each side: `{heading, body, bullets, image}`.

## two_column_asymmetric
Default 0.62/0.38; override with `"ratio": 0.4`.

## three_column / four_column
Orange-headed cards with body or bullets each.

## quote
Optional orange title, huge grey body text fills slide, attribution below.
```json
{"layout": "quote", "quote": "...", "attribution": "..."}
```

## numbers
Big orange numbers with descriptions. Auto-shrinks based on string length.
```json
{"layout": "numbers", "items": [{"number": "60+", "text": "partners"}]}
```

## table
Teal headers, alternating tan/white rows.

## portraits
Headshot grid with name + role; pale photos get a grey outline.

## wide_photo
Image + caption + optional supporting body.

## full_bleed_photo
Image covers the whole slide; optional title in white overlay.

## thank_you
White background, huge grey ALL-CAPS title, red underlined URL.

---

**Auto-applied to every content slide:** standard red-rule footer with "Teach For All | A Global Network" + tagline + page number. Title, section_divider, and full_bleed_photo intentionally skip the footer per the template.
