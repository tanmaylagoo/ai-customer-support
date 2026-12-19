from typing import Literal

from pydantic import BaseModel, Field

Section = Literal["about-me", "projects", "work-and-availability", "scheduling", "other"]

Project = Literal[
    "fairplay-ai", "briefly", "carryjob-ai", "vidwise", "interview-ai", "campus-canteenhub",
    "banking-ledger", "paradise-nursery", "movie-recommender", "churn-prediction",
    "stock-prediction", "unknown",
]


class Classification(BaseModel):
    section: Section
    language: str = Field(description="Language of the latest message, e.g. English")
    needs_human: bool = Field(description="True when an always-escalate rule applies")
    reason: str = Field(description="One sentence explaining the classification")
    acknowledgement: str = Field(
        description="Short note to the sender, in their language, that Tanmay replies personally"
    )


class ProjectRequest(BaseModel):
    """A question or problem about one of Tanmay's projects."""

    project: Project
    kind: Literal[
        "usage-question", "setup-problem", "bug-report", "feature-request",
        "contribution", "security-issue",
    ]
    tried_setup_steps: bool = Field(
        default=False,
        description="True when the sender already pulled main, set .env, and reinstalled dependencies",
    )
    has_error_message: bool = Field(
        default=False, description="True when the sender included the full error message"
    )


class FreelanceRequest(BaseModel):
    """A freelance inquiry. Fill in only what the sender actually wrote."""

    description: str | None = Field(default=None, description="What the project is and its goal")
    tech_stack: str | None = None
    deadline: str | None = None
    budget_range: str | None = None


class AgentReply(BaseModel):
    action: Literal["reply", "escalate"]
    reply: str = Field(description="The email to the sender, plain text")
    reasoning: str = Field(description="Which knowledge base entries you used, and why")
    enough_information: bool = Field(description="True when the knowledge base answers the question")
    promises_an_action: bool = Field(
        description="True when the reply promises a meeting, a hire, a price, a fix, a release, or a date"
    )
    project_request: ProjectRequest | None = Field(
        default=None, description="Fill in when the email is about one of Tanmay's projects"
    )
    freelance_request: FreelanceRequest | None = Field(
        default=None, description="Fill in when the email is a freelance inquiry"
    )


class Decision(BaseModel):
    action: Literal["reply", "escalate"]
    section: str
    reply: str
    reason: str
    proposed_action: str | None = None
