"""Optional thin adapters that turn a provider SDK into a (prompt) -> text callable.

The core library never imports these; you only need one if you want a real model.
Each is a dozen lines — the point is that `pin` / `rank` take ANY prompt->text
function, so you can wrap whatever you already use.
"""
from __future__ import annotations

from typing import Callable


def anthropic_llm(model: str = "claude-sonnet-5", max_tokens: int = 1024, client=None) -> Callable[[str], str]:
    import anthropic

    client = client or anthropic.Anthropic()

    def call(prompt: str) -> str:
        msg = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")

    return call


def openai_llm(model: str = "gpt-4.1", client=None) -> Callable[[str], str]:
    from openai import OpenAI

    client = client or OpenAI()

    def call(prompt: str) -> str:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.choices[0].message.content or ""

    return call
