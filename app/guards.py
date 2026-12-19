from email.utils import parseaddr

# Gmail labels for mail that never needs a reply from the assistant.
SKIP_LABELS = {
    "SPAM": "spam",
    "CATEGORY_PROMOTIONS": "promotions tab",
    "CATEGORY_SOCIAL": "social tab",
    "CATEGORY_UPDATES": "updates tab",
    "CATEGORY_FORUMS": "forums tab",
}

# The part before the @ of addresses that send automated mail.
AUTOMATED_SENDERS = {
    "noreply", "no-reply", "no_reply", "donotreply", "do-not-reply",
    "notifications", "notification", "notify", "alerts", "alert",
    "mailer-daemon", "postmaster", "bounce", "bounces", "newsletter", "digest",
}

# Developer tools and platforms that only send automated mail (subdomains count too).
SERVICE_DOMAINS = {
    "github.com", "gitlab.com", "vercel.com", "render.com", "netlify.com",
    "supabase.com", "supabase.io", "mongodb.com", "groq.com", "docker.com",
    "linkedin.com", "accounts.google.com", "leetcode.com", "kaggle.com", "unstop.com",
}

# People Tanmay answers himself, with no acknowledgement from the assistant.
PERSONAL_DOMAINS = {"somaiya.edu"}  # college professors, staff, and classmates
PERSONAL_CONTACTS: set[str] = set()  # add family and close friends, e.g. "mom@gmail.com"


def domain_matches(domain: str, domains: set[str]) -> bool:
    """True for a domain in the set, or any subdomain of one (mail.github.com)."""
    return any(domain == d or domain.endswith("." + d) for d in domains)


def has_calendar_invite(part: dict) -> bool:
    if part.get("mimeType") == "text/calendar":
        return True
    return any(has_calendar_invite(child) for child in part.get("parts", []))


def skip_reason(message: dict, headers: dict[str, str], own_address: str) -> str | None:
    """Return why the bot must not answer this message, or None when it may."""
    labels = message.get("labelIds", [])
    if "SENT" in labels:
        return "sent by us"

    sender = parseaddr(headers.get("from", ""))[1].lower()
    if not sender or "@" not in sender:
        return "no sender address"
    if sender == own_address.lower():
        return "from our own address"

    for label, name in SKIP_LABELS.items():
        if label in labels:
            return name

    # Auto-replies and machine-sent mail. Answering these can start a reply loop.
    auto_submitted = headers.get("auto-submitted", "no").strip().lower()
    if auto_submitted != "no":
        return f"auto-submitted: {auto_submitted}"
    if headers.get("precedence", "").strip().lower() in {"bulk", "list", "junk", "auto_reply"}:
        return "bulk or list mail"
    if "x-autoreply" in headers or "x-autorespond" in headers:
        return "auto-reply"
    if "list-id" in headers or "list-unsubscribe" in headers:
        return "mailing list or newsletter"

    local_part, domain = sender.rsplit("@", 1)
    if local_part in AUTOMATED_SENDERS:
        return f"automated sender: {local_part}@"
    if domain_matches(domain, SERVICE_DOMAINS):
        return f"service notification: {domain}"

    if sender in PERSONAL_CONTACTS or domain_matches(domain, PERSONAL_DOMAINS):
        return "personal contact, Tanmay replies himself"

    if has_calendar_invite(message.get("payload", {})):
        return "calendar invite"
    return None
