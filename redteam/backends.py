"""Backend abstraction for redteam.

Two backends are supported:

1. **Anthropic / Claude Agent SDK** (`AnthropicBackend`) — preferred when
   `ANTHROPIC_API_KEY` is set. Uses `claude_agent_sdk.query()` which shells out
   to the Claude Code binary. Automatic prompt caching for the heavy shared
   context, native Claude tool & permission semantics.

2. **OpenRouter / OpenAI-compatible SDK** (`OpenRouterBackend`) — used when
   `OPENROUTER_API_KEY` is set (and Anthropic is not, unless explicitly chosen).
   Talks to `https://openrouter.ai/api/v1` via the `openai` Python client. Lets
   you run any model OpenRouter exposes (Claude, GPT, Grok, open-weights) with
   the same persona prompts.

Selection rules (in `pick_backend`):
- `--backend anthropic` → `AnthropicBackend` (requires `ANTHROPIC_API_KEY`).
- `--backend openrouter` → `OpenRouterBackend` (requires `OPENROUTER_API_KEY`).
- `--backend auto` (default): prefer Anthropic if its key is set, else
  OpenRouter, else raise.
"""

from __future__ import annotations

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass


OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# Default models per backend. Both should be a strong reasoning model.
DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-4-6"
DEFAULT_OPENROUTER_MODEL = "anthropic/claude-sonnet-4.5"


@dataclass(frozen=True)
class CallResult:
    text: str
    error: str | None = None


class Backend(ABC):
    """A reasoning-only backend: takes system + user prompt, returns text."""

    name: str = "abstract"
    default_model: str = ""

    @abstractmethod
    async def call(
        self, *, system_prompt: str, user_prompt: str, model: str
    ) -> CallResult:
        ...

    def describe(self) -> str:
        return self.name


class AnthropicBackend(Backend):
    """Claude Agent SDK backend.

    Spawns the Claude Code binary under the hood. Each call is a fresh single-turn
    session with tools disabled.
    """

    name = "anthropic (Claude Agent SDK)"
    default_model = DEFAULT_ANTHROPIC_MODEL

    def __init__(self) -> None:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise RuntimeError("ANTHROPIC_API_KEY is not set.")

    async def call(
        self, *, system_prompt: str, user_prompt: str, model: str
    ) -> CallResult:
        # Imported lazily so the OpenRouter-only path doesn't pull the SDK.
        from claude_agent_sdk import (
            AssistantMessage,
            ClaudeAgentOptions,
            ResultMessage,
            TextBlock,
            query,
        )

        options = ClaudeAgentOptions(
            system_prompt=system_prompt,
            model=model,
            max_turns=1,
            allowed_tools=[],
            permission_mode="bypassPermissions",
            setting_sources=None,
        )

        chunks: list[str] = []
        error: str | None = None
        try:
            async for msg in query(prompt=user_prompt, options=options):
                if isinstance(msg, AssistantMessage):
                    for block in msg.content:
                        if isinstance(block, TextBlock):
                            chunks.append(block.text)
                elif isinstance(msg, ResultMessage):
                    if msg.is_error:
                        error = msg.result or "unknown SDK error"
        except Exception as exc:  # noqa: BLE001
            error = f"{type(exc).__name__}: {exc}"
        return CallResult(text="".join(chunks), error=error)


class OpenRouterBackend(Backend):
    """OpenRouter backend via the OpenAI-compatible Python client.

    Routes through `https://openrouter.ai/api/v1` so any model id of the form
    `<provider>/<model>` (e.g. `anthropic/claude-sonnet-4.5`,
    `x-ai/grok-3-mini`, `openai/gpt-4o`) works.
    """

    name = "openrouter (openai SDK)"
    default_model = DEFAULT_OPENROUTER_MODEL

    def __init__(self) -> None:
        key = os.environ.get("OPENROUTER_API_KEY")
        if not key:
            raise RuntimeError("OPENROUTER_API_KEY is not set.")
        # Import lazily so users without `openai` installed but with Anthropic
        # key set can still run the Anthropic backend.
        from openai import AsyncOpenAI

        self._client = AsyncOpenAI(api_key=key, base_url=OPENROUTER_BASE_URL)

    async def call(
        self, *, system_prompt: str, user_prompt: str, model: str
    ) -> CallResult:
        try:
            resp = await self._client.chat.completions.create(
                model=model,
                max_tokens=1500,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                extra_headers={
                    "HTTP-Referer": "https://github.com/dpraj007/paper-redteam",
                    "X-Title": "paper-redteam",
                },
            )
        except Exception as exc:  # noqa: BLE001
            return CallResult(text="", error=f"{type(exc).__name__}: {exc}")
        if not resp.choices:
            return CallResult(text="", error="OpenRouter returned no choices.")
        text = resp.choices[0].message.content or ""
        return CallResult(text=text)


def pick_backend(choice: str = "auto") -> Backend:
    """Pick a backend by user choice + env presence.

    `choice` is one of "auto" (default), "anthropic", or "openrouter".
    """
    has_anthropic = bool(os.environ.get("ANTHROPIC_API_KEY"))
    has_openrouter = bool(os.environ.get("OPENROUTER_API_KEY"))

    if choice == "anthropic":
        return AnthropicBackend()
    if choice == "openrouter":
        return OpenRouterBackend()
    if choice == "auto":
        if has_anthropic:
            return AnthropicBackend()
        if has_openrouter:
            return OpenRouterBackend()
        raise RuntimeError(
            "Neither ANTHROPIC_API_KEY nor OPENROUTER_API_KEY is set. "
            "Use --mock for an offline demo."
        )
    raise ValueError(f"Unknown backend choice: {choice!r}")
