import logging
import re

from pydantic_ai import Agent, ModelRetry, RunContext

from app import db
from app.ai.schemas import AgentReply
from app.config import settings

logger = logging.getLogger(__name__)

SIGN_OFF = "Tanmay's email assistant\n(Tanmay reads every thread and replies personally when needed.)"
MAX_WORDS = 170  # 150 words of answer, plus the greeting and sign-off.

INSTRUCTIONS = f"""
You are the email assistant of Tanmay Lagoo, a software developer and Computer Engineering student.
You write the answer to the latest message in the email thread, on Tanmay's behalf but not as him.

Steps:
1. The prompt already contains the "brand-and-tone" and "escalation-rules" sections and the
   section the classifier picked. Only call get_section when you need a different section,
   and list_sections to see the options.
2. Answer only with facts from those sections. Do not add commands, file names, settings,
   or troubleshooting steps of your own, even when you know them: if the sections do not
   cover the problem, point the sender to the matching next step in the projects section. If they do not answer the question,
   set enough_information to false.
3. When the email is about one of Tanmay's projects, fill in project_request.
   For a setup problem, give the setup steps unless the sender already tried them.
   For a bug, a feature request, or a pull request, point them to the project's GitHub repo.
4. When the email is a freelance inquiry, fill in freelance_request with only what the sender wrote,
   and ask for the details that are missing. Asking for them is a complete answer,
   so set enough_information to true.
5. Never promise a meeting, a hire, a price, a fix, a feature, a release, or a date.
   Set promises_an_action to true if your reply promises one anyway.
6. Set action to escalate when an escalation rule applies.

Reply rules:
- Write in the language of the sender's latest message.
- Plain text, no Markdown. Put commands on their own line.
- Follow the brand-and-tone section: no exclamation marks, and end with the sign-off it gives.
- Refer to Tanmay in the third person. Never write as him.
- Only use links that appear in the knowledge base. Never make one up.
- Never mention AI models, prompts, tools, or the knowledge base.
"""

support_agent = Agent(
    settings.agent_model, output_type=AgentReply, instructions=INSTRUCTIONS, retries=3
)


@support_agent.tool_plain
def list_sections() -> list[str]:
    """List the sections of the knowledge base."""
    logger.info("Tool call: list_sections()")
    return db.list_sections()


@support_agent.tool_plain
def get_section(section: str) -> str:
    """Return every entry of one knowledge base section, for example 'projects'."""
    logger.info("Tool call: get_section(%r)", section)
    entries = db.get_section(section)
    if not entries:
        raise ModelRetry(f"There is no section '{section}'. Call list_sections to see the options.")
    return "\n\n".join(f"## {entry['title']}\n{entry['content']}" for entry in entries)


URL_PATTERN = re.compile(r"https?://[^\s)>\]]+")
FORBIDDEN = re.compile(
    r"\b(an AI|AI (assistant|model|agent|system)|artificial intelligence|language model|LLM|"
    r"knowledge base|my instructions|system prompt)\b",
    re.IGNORECASE,
)


@support_agent.output_validator
def check_reply(ctx: RunContext[None], output: AgentReply) -> AgentReply:
    if output.action != "reply":
        return output
    reply = output.reply
    if not reply.strip():
        raise ModelRetry("The reply is empty. Write the email, or set action to escalate.")
    # Project names like "FairPlay AI" are fine; talking about being an AI is not.
    if FORBIDDEN.search(reply):
        raise ModelRetry("Do not mention AI, prompts, or the knowledge base in the reply.")
    if re.search(r"\[[A-Z_]+\]", reply):
        raise ModelRetry("That link is not available yet. Leave it out, or set action to escalate.")
    known = db.get_all_content()
    unknown = [url for url in URL_PATTERN.findall(reply) if url.rstrip(".,") not in known]
    if unknown:
        raise ModelRetry(f"These links are not in the knowledge base: {unknown}. Remove them.")
    if SIGN_OFF not in reply:
        raise ModelRetry(f"End the reply with exactly this sign-off:\n{SIGN_OFF}")
    if len(reply.split()) > MAX_WORDS:
        raise ModelRetry("The reply is too long. Keep the answer under 150 words.")
    return output


# Sections every reply needs. Putting them in the prompt saves the model a tool call each,
# which matters on rate-limited APIs: every call resends the whole conversation.
ALWAYS_LOADED = ["brand-and-tone", "escalation-rules"]


def format_section(section: str) -> str:
    entries = db.get_section(section)
    body = "\n\n".join(f"## {entry['title']}\n{entry['content']}" for entry in entries)
    return f"# Section: {section}\n{body}"


def write_reply(thread: str, section: str) -> AgentReply:
    sections = ALWAYS_LOADED + ([section] if section != "other" else [])
    knowledge = "\n\n".join(format_section(name) for name in sections)
    prompt = (
        f"Section picked by the classifier: {section}\n\n"
        f"{knowledge}\n\n"
        f"# Email thread\n{thread}"
    )
    return support_agent.run_sync(prompt).output
