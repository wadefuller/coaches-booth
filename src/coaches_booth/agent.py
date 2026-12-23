"""The agent loop: question in, answer plus provenance out.

Built on the SDK's Tool Runner (`client.beta.messages.tool_runner`) rather than
a hand-written `while stop_reason == "tool_use"` loop. The runner drives the
request -> execute -> loop cycle; we keep the per-iteration hook only to log
what the model is doing, which is all the control this agent needs.

The tools themselves live in tools.py and take no dependency on Anthropic, so
they can be exercised without an API key.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

import anthropic
from anthropic import beta_tool

from . import prompt, tools, toolset

log = logging.getLogger(__name__)

MODEL = "claude-opus-5"
MAX_TOKENS = 16000
MAX_ITERATIONS = 24

# Server-side refusal fallback. NFL statistics are nowhere near the policy
# surface that triggers Claude Opus 5's classifiers, so this should never fire
# here -- it is cheap insurance that a declined request returns an answer from
# the fallback model instead of stopping.
FALLBACK_BETA = "server-side-fallback-2026-07-01"


@dataclass
class Answer:
    """What the agent produced, and the queries that back it."""

    text: str
    queries: list[tools.QueryRecord] = field(default_factory=list)
    stop_reason: str | None = None
    refused: bool = False
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    iterations: int = 0

    @property
    def grounded(self) -> bool:
        """True when at least one query succeeded.

        An answer with no successful query is one the model produced from its
        own memory of NFL statistics, which is exactly what this system exists
        to prevent. Callers should treat a False here as a red flag, not a
        stylistic quibble.
        """
        return any(q.ok for q in self.queries)


def _build_tools(warehouse: tools.Warehouse) -> list:
    """The shared toolset, bound to this question's connection and query log."""
    return [beta_tool(fn) for fn in toolset.build(lambda call: call(warehouse))]


def ask(
    question: str,
    client: anthropic.Anthropic | None = None,
    warehouse: tools.Warehouse | None = None,
    system: str | None = None,
    on_event=None,
) -> Answer:
    """Answer one question. Opens its own warehouse connection unless given one."""
    client = client or anthropic.Anthropic()
    warehouse = warehouse or tools.open_warehouse()
    if system is None:
        system = prompt.build(warehouse.con)

    runner = client.beta.messages.tool_runner(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        max_iterations=MAX_ITERATIONS,
        # The system prompt is byte-stable across questions, so it caches
        # cleanly; the question goes after it and doesn't disturb the prefix.
        system=[
            {
                "type": "text",
                "text": system,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        thinking={"type": "adaptive"},
        output_config={"effort": "high"},
        betas=[FALLBACK_BETA],
        fallbacks="default",
        tools=_build_tools(warehouse),
        messages=[{"role": "user", "content": question}],
    )

    answer = Answer(text="", queries=warehouse.log.records)
    final = None
    for message in runner:
        final = message
        answer.iterations += 1
        answer.input_tokens += message.usage.input_tokens or 0
        answer.output_tokens += message.usage.output_tokens or 0
        answer.cache_read_tokens += message.usage.cache_read_input_tokens or 0
        if on_event:
            on_event(message)

    if final is None:
        answer.text = "No response from the model."
        return answer

    answer.stop_reason = final.stop_reason
    # Claude Opus 5 can decline via its safety classifiers: a normal HTTP 200
    # with stop_reason "refusal" and possibly empty content. Check before
    # reading content, or indexing blows up on the empty list.
    if final.stop_reason == "refusal":
        answer.refused = True
        answer.text = "The request was declined by the model's safety classifiers."
        return answer

    answer.text = "\n".join(
        block.text for block in final.content if block.type == "text"
    ).strip()
    return answer
