"""
Optional LLM hook, used nowhere critical by default.

Design decision: the agents in this repo (Q1/Q3 dialogue managers, Q4 signal
extractor) are rule-based + retrieval-grounded so the whole project runs with
zero API keys and is fully deterministic/testable. This module is the single
seam where a real LLM would be plugged in for two upgrades:
  1. Paraphrasing retrieved KB chunks into more natural spoken responses
     (instead of reading them back near-verbatim).
  2. More robust NLU (intent/slot extraction) than the keyword/regex rules used
     in q1_voice_agent/agent.py and q4_live_nudges/signal_detector.py.

If ANTHROPIC_API_KEY or OPENAI_API_KEY is set in the environment, `available()`
returns True and callers MAY use `complete()`. Nothing in this codebase requires
it to be present -- every module has a rule-based path that runs standalone.
"""
import os


def available() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("OPENAI_API_KEY"))


def complete(system_prompt: str, user_prompt: str, max_tokens: int = 300) -> str:
    """
    Thin wrapper. Not called by default anywhere in the pipelines (they use
    extractive/rule-based logic instead), but provided so a real deployment
    can opt in without restructuring callers.
    """
    if os.environ.get("ANTHROPIC_API_KEY"):
        import anthropic  # pip install anthropic
        client = anthropic.Anthropic()
        resp = client.messages.create(
            model="claude-sonnet-5",
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return resp.content[0].text
    if os.environ.get("OPENAI_API_KEY"):
        import openai  # pip install openai
        client = openai.OpenAI()
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            max_tokens=max_tokens,
            messages=[{"role": "system", "content": system_prompt},
                      {"role": "user", "content": user_prompt}],
        )
        return resp.choices[0].message.content
    raise RuntimeError("No LLM API key configured; see common/llm_client.py")
