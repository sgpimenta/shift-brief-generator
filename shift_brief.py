"""Shift Brief Generator: notes in, spoken-style briefing out, plus a missing-items check."""
import os
import sys
from datetime import date
from pathlib import Path

import anthropic

MODEL = "claude-haiku-5-5"
MAX_TOKENS = 2000        # thinking shares this budget, so keep it generous
CHECK_MAX_TOKENS = 2000

# Haiku 5.5 prices, USD per million tokens (prompts up to 100K tokens).
PRICE_IN_PER_M = 0.10
PRICE_OUT_PER_M = 0.50

SAMPLE_NOTES = """Fri, 86 covers, 2 VIPs on table 12, severe nut allergy on table 4,
chef special: sea bream, oysters unavailable, one server short, party of 14 at 8pm."""

SYSTEM = """You are an experienced restaurant manager giving a pre-shift briefing.
Write a warm, direct, spoken-style briefing of at most 150 words, using these headings:
Numbers, VIPs, Allergies, Menu and 86'd items, Staffing, Goal of the night.
Use only facts from the notes. Never invent names, dishes or numbers."""

CHECK_PROMPT = """NOTES:
{notes}

BRIEFING:
{briefing}

List every allergy, VIP and unavailable (86'd) item in the NOTES.
Output one line each, in the form: ITEM | PRESENT or MISSING (is it in the BRIEFING?).
Output only those lines."""


def text_of(response):
    """Join text blocks only; skip thinking blocks."""
    return "".join(b.text for b in response.content if getattr(b, "type", "") == "text").strip()


def cost(usage):
    return (usage.input_tokens * PRICE_IN_PER_M + usage.output_tokens * PRICE_OUT_PER_M) / 1_000_000


def main():
    notes = SAMPLE_NOTES
    if len(sys.argv) > 1:
        notes = Path(sys.argv[1]).read_text(encoding="utf-8").strip()

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment

    brief = client.messages.create(
        model=MODEL, max_tokens=MAX_TOKENS, system=SYSTEM,
        messages=[{"role": "user", "content": notes}],
    )
    briefing = text_of(brief)

    check = client.messages.create(
        model=MODEL, max_tokens=CHECK_MAX_TOKENS,
        messages=[{"role": "user", "content": CHECK_PROMPT.format(notes=notes, briefing=briefing)}],
    )
    check_text = text_of(check)
    missing = [ln for ln in check_text.splitlines() if "MISSING" in ln.upper()]
    warning = "WARNING: MISSING ITEMS - CHECK BEFORE SERVICE: " + "; ".join(missing) if missing else ""

    words = len(briefing.split())
    in_tok = brief.usage.input_tokens + check.usage.input_tokens
    out_tok = brief.usage.output_tokens + check.usage.output_tokens
    total = cost(brief.usage) + cost(check.usage)
    summary = f"Words: {words} | Tokens in/out: {in_tok}/{out_tok} | Est. cost: ${total:.4f}"
    status = "CHECK FAILED, missing: " + "; ".join(missing) if missing else "Check passed: nothing missing"

    out_dir = Path(__file__).parent / "briefings"
    out_dir.mkdir(exist_ok=True)
    out_file = out_dir / f"{date.today().isoformat()}_shift.txt"
    with out_file.open("a", encoding="utf-8") as f:   # append, so same-day runs don't overwrite
        f.write((warning + "\n\n" if warning else "") + f"{briefing}\n\n{check_text}\n\n{status}\n{summary}\n{chr(45) * 40}\n")

    if warning: print(warning, "\n")
    print(briefing, "\n")
    print(check_text, "\n")
    print(status)
    print(summary)
    print(f"Saved to {out_file}")


if __name__ == "__main__":
    main()

