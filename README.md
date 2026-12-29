# Shift Brief Generator

Turns rough pre-shift notes into a spoken-style briefing for a restaurant team, then checks that no allergy, VIP or 86'd item was dropped.

Built by Symon Gomes Pimenta, a London hospitality supervisor learning AI development. First project of SGPimenta HQ.

## What it does
1. Reads shift notes from a text file (or uses built-in sample notes).
2. Asks Claude Haiku 5.5 for a briefing of at most 150 words: Numbers, VIPs, Allergies, Menu and 86'd items, Staffing, Goal of the night.
3. Runs a second short check call listing every allergy, VIP and 86'd item as PRESENT or MISSING.
4. Saves briefing, check, word count and token cost to briefings/YYYY-MM-DD_shift.txt.

## Run it
    py -m pip install anthropic
    # set ANTHROPIC_API_KEY in your environment (never put the key in code)
    py shift_brief.py notes/2-busy-friday.txt

## Test results (29 Dec 2026)
| Scenario | Words | Tokens in/out | Est. cost | Check |
|---|---|---|---|---|
| Sample notes | 109 | 595/1158 | $0.0006 | Passed |
| Quiet lunch | 92 | 549/682 | $0.0004 | Passed |
| Busy Friday | 107 | 652/1101 | $0.0006 | Passed |
| Several allergies | 101 | 649/1199 | $0.0007 | Passed |
| Big party | 110 | 620/1476 | $0.0008 | Passed |
| Short-staffed | 105 | 613/1126 | $0.0006 | Passed |

Total test spend: about $0.004. Prices used: Haiku 5.5 $0.10 in / $0.50 out per million tokens.

## Lessons
- Weak prompt ("write a briefing") gives generic text. Strong prompt (role + facts + format + tone + word limit) gives a briefing a team can use.
- Thinking shares the max_tokens budget: 400 produced an empty briefing, 2000 works.
- Read text blocks only; the first response block may be thinking.
- A second model call as a checker catches dropped allergy/VIP/86'd items, but the checker can be wrong too, so a human still reads the PRESENT/MISSING lines.
- Keys live in Colab Secrets or environment variables, never in code, screenshots or git history.

## Safety
Allergy information must always be confirmed by a human before service. This tool drafts briefings; it does not replace allergen procedures.
