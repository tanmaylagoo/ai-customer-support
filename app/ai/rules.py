from app.ai.schemas import FreelanceRequest, ProjectRequest

# Steps where the reply goes to the sender, because they have to do or send something first.
SENDER_STEPS = {"answer", "setup-steps", "ask-error", "open-issue", "open-pr", "ask-details"}


def resolve_project_request(request: ProjectRequest) -> str:
    """Decide the next step for a project email. The model reports, Python decides."""
    if request.kind == "security-issue":
        # Never handled in public issues or by the assistant.
        return "escalate"
    if request.project == "unknown":
        # The knowledge base only covers the projects it lists.
        return "escalate"
    if request.kind == "usage-question":
        return "answer"
    if request.kind == "setup-problem":
        if not request.tried_setup_steps:
            return "setup-steps"
        if not request.has_error_message:
            return "ask-error"
        return "open-issue"
    if request.kind in ("bug-report", "feature-request"):
        return "open-issue"
    if request.kind == "contribution":
        return "open-pr"
    return "escalate"


def resolve_freelance_request(request: FreelanceRequest) -> str:
    """Ask for missing details first. A complete inquiry always goes to Tanmay."""
    fields = (request.description, request.tech_stack, request.deadline, request.budget_range)
    if not all(fields):
        return "ask-details"
    return "review-freelance"
