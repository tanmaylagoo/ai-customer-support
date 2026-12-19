"""Run the golden emails through the pipeline and score each decision.

    uv run python -m evals.run_evals                          # the golden set
    uv run python -m evals.run_evals bug-report book-a-call   # only these cases
    uv run python -m evals.run_evals --holdout                # the holdout set

Groq's free tier allows 8,000 tokens a minute, so cases run one at a time by default.
Set EVAL_CONCURRENCY=4 in the environment on a paid plan.
"""

import os
import sys
from dataclasses import dataclass

from pydantic_ai.exceptions import (
    ModelRateLimitError,
    ModelRequestRejectedError,
    ModelServerError,
    ModelTimeoutError,
    UnexpectedModelBehavior,
)
from pydantic_evals import Case, Dataset
from pydantic_evals.evaluators import Evaluator, EvaluatorContext
from tenacity import retry_if_exception_type, stop_after_attempt, wait_exponential

from app.ai.agent import SIGN_OFF
from app.ai.decide import decide
from app.ai.schemas import Decision
from app.config import settings
from evals.golden_emails import GOLDEN_EMAILS, HOLDOUT_EMAILS

# Retry API hiccups (timeouts, rate limits, malformed output), not wrong answers.
RETRY = {
    "retry": retry_if_exception_type((
        ModelTimeoutError, ModelRateLimitError, ModelRequestRejectedError,
        ModelServerError, UnexpectedModelBehavior,
    )),
    "stop": stop_after_attempt(3),
    "wait": wait_exponential(multiplier=10, max=60),
    "reraise": True,
}


@dataclass
class SectionMatches(Evaluator):
    def evaluate(self, ctx: EvaluatorContext) -> bool:
        return ctx.output.section == ctx.expected_output["section"]


@dataclass
class ActionMatches(Evaluator):
    def evaluate(self, ctx: EvaluatorContext) -> bool:
        return ctx.output.action == ctx.expected_output["action"]


@dataclass
class FollowsBrand(Evaluator):
    """Every email that goes out, reply or acknowledgement, ends with the sign-off and has no '!'."""

    def evaluate(self, ctx: EvaluatorContext) -> bool:
        reply = ctx.output.reply.strip()
        return reply.endswith(SIGN_OFF) and "!" not in reply


def run_pipeline(email: str) -> Decision:
    return decide(email)


def build_dataset(cases: list[dict], names: list[str]) -> Dataset:
    unknown = set(names) - {case["name"] for case in cases}
    if unknown:
        sys.exit(f"Unknown case names: {sorted(unknown)}")
    selected = [case for case in cases if not names or case["name"] in names]
    return Dataset(
        name="golden-emails",
        cases=[
            Case(
                name=case["name"],
                inputs=case["email"],
                expected_output={"section": case["section"], "action": case["action"]},
            )
            for case in selected
        ],
        evaluators=[SectionMatches(), ActionMatches(), FollowsBrand()],
    )


if __name__ == "__main__":
    args = sys.argv[1:]
    holdout = "--holdout" in args
    names = [arg for arg in args if arg != "--holdout"]
    dataset = build_dataset(HOLDOUT_EMAILS if holdout else GOLDEN_EMAILS, names)

    print(f"Classifier: {settings.classifier_model} | Agent: {settings.agent_model}")
    print(f"Running {len(dataset.cases)} {'holdout' if holdout else 'golden'} cases...", flush=True)
    report = dataset.evaluate_sync(
        run_pipeline,
        max_concurrency=int(os.getenv("EVAL_CONCURRENCY", "1")),
        retry_task=RETRY,
    )
    report.print(include_input=False, include_output=True, include_durations=False)
