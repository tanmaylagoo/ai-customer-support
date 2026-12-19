from app.ai.agent import SIGN_OFF, write_reply
from app.ai.classifier import classify
from app.ai.rules import SENDER_STEPS, resolve_freelance_request, resolve_project_request
from app.ai.schemas import Decision


def decide(thread: str, has_attachments: bool = False) -> Decision:
    """Run the AI steps for one email thread. The models propose, this function decides."""
    classification = classify(thread)
    acknowledgement = with_sign_off(classification.acknowledgement)

    def escalate(reason: str, proposed_action: str | None = None) -> Decision:
        return Decision(
            action="escalate",
            section=classification.section,
            reply=acknowledgement,
            reason=reason,
            proposed_action=proposed_action,
        )

    if has_attachments:
        return escalate("The email has attachments")
    if classification.needs_human:
        return escalate(classification.reason)

    answer = write_reply(thread, classification.section)
    if answer.action == "escalate":
        return escalate(answer.reasoning)
    if not answer.enough_information:
        return escalate("The knowledge base does not answer this")

    if answer.project_request:
        step = resolve_project_request(answer.project_request)
        if step not in SENDER_STEPS:
            return escalate(f"Next step: {step}", proposed_action=step)
    if answer.freelance_request:
        step = resolve_freelance_request(answer.freelance_request)
        if step not in SENDER_STEPS:
            return escalate(f"Next step: {step}", proposed_action=step)

    if answer.promises_an_action:
        return escalate("The reply promises an action")

    return Decision(
        action="reply",
        section=classification.section,
        reply=answer.reply,
        reason=answer.reasoning,
    )


def with_sign_off(text: str) -> str:
    """End the acknowledgement with the exact sign-off, whatever the model wrote at the end."""
    first_line = SIGN_OFF.splitlines()[0]
    body = text.split(first_line)[0].rstrip()
    for closing in ("Best,", "Best regards,", "Regards,", "Thanks,", "Cheers,"):
        body = body.removesuffix(closing).rstrip()
    return f"{body}\n\n{SIGN_OFF}"
