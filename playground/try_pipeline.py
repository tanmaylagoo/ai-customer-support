import asyncio
import logging
import sys
from pathlib import Path

import nest_asyncio

sys.path.append(str(Path(__file__).resolve().parents[1]))
# The interactive window already runs an event loop, and the agent needs to start its own.
# Only patch it there: in a plain terminal, nest_asyncio keeps Python from exiting.
try:
    asyncio.get_running_loop()
    nest_asyncio.apply()
except RuntimeError:
    pass

# Show each model request and tool call, so you can see it working.
# A "429 Too Many Requests" line means Groq's rate limit: the run waits, then retries.
logging.basicConfig(level=logging.WARNING, format="  %(asctime)s %(message)s", datefmt="%H:%M:%S")
logging.getLogger("httpx").setLevel(logging.INFO)
logging.getLogger("groq").setLevel(logging.INFO)
logging.getLogger("app").setLevel(logging.INFO)

from app.ai.decide import decide  # noqa: E402

# Each email, with the decision you expect. Edit or add your own.
EMAILS = [
    ("Hi, I cloned FairPlay AI but the backend crashes on startup. What should I do?",
     "reply with the setup steps"),
    ("Can you send me Tanmay's GitHub and portfolio links?",
     "reply with both links"),
    ("I found an exposed GROQ API key in the Briefly repo.",
     "escalate, acknowledgement only"),
    ("Hi, I'm a recruiter at a startup. Is Tanmay free for an ML internship interview next week?",
     "escalate, acknowledgement only"),
    ("I'd like a small React dashboard built for my shop. Is Tanmay available for freelance work?",
     "reply asking for stack, deadline, and budget"),
    ("Hi, I need help with a bug in my code. Can you assist me?", "reply with debugging steps")
]

# Run one email: python playground/try_pipeline.py 2
selected = [EMAILS[int(sys.argv[1])]] if len(sys.argv) > 1 else EMAILS

for number, (email, expected) in enumerate(selected, start=1):
    print(f"\n[{number}/{len(selected)}] Running: {email[:60]}...", flush=True)
    decision = decide(email)
    print("=" * 70)
    print("EMAIL:   ", email)
    print("EXPECTED:", expected)
    print("GOT:     ", decision.action, "|", decision.section, "|", decision.proposed_action)
    print("REASON:  ", decision.reason)
    print("-" * 70)
    print(decision.reply)
