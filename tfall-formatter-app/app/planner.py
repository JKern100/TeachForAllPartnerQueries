"""The single AI step: parsed sections + rewrite level -> validated doc-spec JSON.

Uses the Anthropic Messages API with forced tool use so the model must return a
spec as structured JSON (no prose, no markdown fences). The large, static system
prompt (brand voice + brand tokens + block catalog) is prompt-cached.

The deck path is intentionally not implemented yet (document-first build).
"""
import json
import os
from pathlib import Path

import anthropic
from jsonschema import validate, ValidationError

REF = Path(__file__).parent / "reference"

# Default to Sonnet for quality/cost; allow override via env for heavy reworks.
# Verify current model IDs/pricing at https://docs.claude.com before shipping.
DEFAULT_MODEL = os.environ.get("TFALL_PLANNER_MODEL", "claude-sonnet-4-6")

REWRITE_GUIDANCE = {
    "keep_verbatim": "Use the source text as-is; only fit it to the layout. Do not rephrase.",
    "light_polish": "Fix typos and tighten phrasing. Keep the author's voice and wording.",
    "rewrite_for_clarity": "Restructure into clear, factual, hopeful TFAll voice. Preserve all meaning and facts.",
    "full_rework": "Treat the source as a brief and produce on-brand TFAll-voice content from it.",
}


def _load_system_prompt() -> str:
    brand = (REF / "docx_brand_tokens.json").read_text(encoding="utf-8")
    catalog = (REF / "docx_block_catalog.md").read_text(encoding="utf-8")
    return f"""You convert source material into a Teach For All learning-resource doc-spec.
Apply the requested rewrite level. Follow the brand voice (Clear, Factual, Hopeful) and the
block catalog exactly. Use sentence-case headings. Bullets <= 2 lines, with an optional bold
lead-in, and exactly ONE level of nesting (flatten sub-bullets into a subheading + flat list).
NEVER invent statistics or quotes that are not present in the source. Strip placeholder text
(e.g. "Lorem ipsum", "Sample text"). Red is reserved for the wordmark and hyperlinks only;
everywhere else uses orange/teal/grey. Return tabular source content as a `table` block.

BRAND TOKENS:
{brand}

BLOCK CATALOG:
{catalog}
"""


# JSON Schema for the tool input — keep in sync with reference/docx_block_catalog.md.
CONTENT_ITEM = {
    "type": "object",
    "properties": {
        "para": {"type": "string"},
        "subheading": {"type": "string"},
        "bullets": {
            "type": "array",
            "items": {
                "anyOf": [
                    {"type": "string"},
                    {
                        "type": "object",
                        "properties": {
                            "lead": {"type": "string"},
                            "text": {"type": "string"},
                        },
                        "required": ["text"],
                    },
                ]
            },
        },
    },
    "additionalProperties": False,
}

DOC_SPEC_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "subtitle": {"type": "string"},
        "blocks": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "type": {
                        "enum": [
                            "section",
                            "callout",
                            "panel",
                            "table",
                            "quote",
                            "color_reference",
                        ]
                    },
                    "heading": {"type": "string"},
                    "style": {"enum": ["light", "bar"]},
                    "content": {"type": "array", "items": CONTENT_ITEM},
                    "headers": {"type": "array", "items": {"type": "string"}},
                    "rows": {
                        "type": "array",
                        "items": {"type": "array", "items": {"type": "string"}},
                    },
                    "text": {"type": "string"},
                    "name": {"type": "string"},
                    "role": {"type": "string"},
                },
                "required": ["type"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["title", "blocks"],
    "additionalProperties": False,
}


def _build_messages(sections, rewrite_level, title, subtitle, notes):
    user = {
        "rewrite_level": rewrite_level,
        "rewrite_guidance": REWRITE_GUIDANCE.get(rewrite_level, ""),
        "title_hint": title,
        "subtitle_hint": subtitle,
        "notes": notes,
        "sections": sections,
    }
    return [
        {
            "role": "user",
            "content": "Build the doc-spec from this input:\n" + json.dumps(user, ensure_ascii=False),
        }
    ]


def plan_doc(sections, rewrite_level="light_polish", title="", subtitle="", notes="", *, client=None):
    """Plan a learning-resource doc-spec. Raises RuntimeError on hard failure.

    Validates the model output against DOC_SPEC_SCHEMA; on validation failure it
    retries once, feeding the validation error back into the conversation.
    """
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. The planner is the only external dependency "
            "and cannot run without it."
        )

    client = client or anthropic.Anthropic()
    system = [
        {
            "type": "text",
            "text": _load_system_prompt(),
            "cache_control": {"type": "ephemeral"},
        }
    ]
    tool = {
        "name": "emit_doc_spec",
        "description": "Return the finished Teach For All learning-resource doc-spec.",
        "input_schema": DOC_SPEC_SCHEMA,
    }
    messages = _build_messages(sections, rewrite_level, title, subtitle, notes)

    last_error = None
    for attempt in range(2):
        msg = client.messages.create(
            model=DEFAULT_MODEL,
            max_tokens=8000,
            temperature=0.3,
            system=system,
            tools=[tool],
            tool_choice={"type": "tool", "name": "emit_doc_spec"},
            messages=messages,
        )
        spec = None
        for block in msg.content:
            if block.type == "tool_use" and block.name == "emit_doc_spec":
                spec = block.input
                break
        if spec is None:
            raise RuntimeError("model did not return a doc-spec")

        try:
            validate(instance=spec, schema=DOC_SPEC_SCHEMA)
            return spec
        except ValidationError as e:
            last_error = e
            # Feed the error back and retry once.
            messages += [
                {"role": "assistant", "content": msg.content},
                {
                    "role": "user",
                    "content": (
                        "The doc-spec failed schema validation: "
                        f"{e.message} (at path: {list(e.absolute_path)}). "
                        "Call emit_doc_spec again with a corrected spec."
                    ),
                },
            ]

    raise RuntimeError(f"doc-spec failed validation after retry: {last_error}")
