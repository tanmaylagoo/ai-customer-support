# AI Email Agent

An email assistant that answers my Gmail inbox. It reads each new email, decides
whether it can answer it from a small knowledge base, and either replies or sends a
short acknowledgement and hands the thread to me.

It handles questions about my projects, setup problems, freelance inquiries, student
questions and requests to book a call. Anything that touches money, recruiters,
security reports, personal contacts or angry senders goes to a human.

## How it works

```
Gmail inbox ─► guards ─► classifier ─► reply agent ─► rules ─► send reply
                 │            │              │           │
               skip      needs human?   not enough   escalate: send acknowledgement,
                                         info?        label thread "needs-human"
```

1. **Poll.** A poller fetches inbox messages without the `ai-processed` label every
   `POLL_INTERVAL_SECONDS`. Each message is claimed in the `events` table first, so it
   is handled once even across restarts. A failed message is retried up to 3 times.
2. **Guards** ([app/guards.py](app/guards.py)) skip mail that must never get a reply:
   spam and Gmail's promotions, social, updates and forums tabs, auto-replies, mailing
   lists, `noreply@` senders, service notifications (GitHub, Vercel and so on), calendar
   invites and personal contacts. This also prevents reply loops with other bots.
3. **Classifier** ([app/ai/classifier.py](app/ai/classifier.py)) is a small model that
   picks a knowledge base section, flags emails that always need a human, and writes a
   short acknowledgement in the sender's language.
4. **Reply agent** ([app/ai/agent.py](app/ai/agent.py)) is a larger model that writes
   the answer using only the knowledge base. It can fetch other sections with tools.
   An output validator makes it retry when the reply contains a link that is not in the
   knowledge base, mentions AI, lacks the exact sign-off or runs over 150 words.
5. **Rules** ([app/ai/decide.py](app/ai/decide.py), [app/ai/rules.py](app/ai/rules.py)).
   The models report facts and plain Python makes the final call. It escalates when the
   email has attachments, the knowledge base does not cover the question, the reply
   would promise something (a meeting, a price, a fix, a date), or the next step needs
   me, such as a complete freelance inquiry or a security report.
6. **Send.** The reply goes out in the same thread. Escalated threads get the
   `needs-human` label, and the agent stays out of them until the label is removed.

Every ticket, message and decision is stored in Postgres and shown on a dashboard.

## Stack

- **Backend:** Python 3.13, FastAPI, [Pydantic AI](https://ai.pydantic.dev) with Groq
  models, Gmail API, Postgres (Supabase) through psycopg
- **Dashboard:** React, Vite, Tailwind CSS, shadcn/ui
- **Evals:** pydantic-evals with a golden set and a holdout set of emails
- **Deployment:** Docker Compose (an API container and a poller container)

## Project layout

```
app/
  main.py          FastAPI app: dashboard API and the built dashboard
  poller.py        polling loop
  pipeline.py      one message from Gmail to a reply
  guards.py        which emails to skip
  gmail.py         Gmail API client
  db.py            database queries
  ai/              classifier, reply agent, schemas and decision rules
dashboard/         React dashboard: tickets, events and knowledge base editor
knowledge_base/    the facts the agent may use, one Markdown file per section
evals/             golden emails and the eval runner
scripts/           Gmail token, knowledge base seeding and a Gmail smoke test
supabase/          database migration
```

## Setup

You need [uv](https://docs.astral.sh/uv/), Node.js 22, a Postgres database (a free
Supabase project works), a Google Cloud project and a [Groq](https://console.groq.com)
API key.

### 1. Install

```bash
uv sync
cp .env.example .env
```

### 2. Gmail access

1. In Google Cloud, enable the Gmail API and create an OAuth client of type
   **Desktop app**. Download its JSON as `credentials.json` in the project root.
2. Run the script below, sign in with the inbox the agent should answer, and copy the
   three lines it prints into `.env`:

   ```bash
   uv run python scripts/refresh_token.py
   ```

The agent asks for the `gmail.modify` scope: it reads mail, adds labels and sends
replies. It never deletes anything. `credentials.json` and `.env` are gitignored.

### 3. Database

Set `DATABASE_URL` in `.env` to your Postgres connection string, then create the tables
with the Supabase CLI:

```bash
npm install
npx supabase link --project-ref <your-project-ref>
npx supabase db push
```

Or run [the migration](supabase/migrations/20261215062553_create_tables.sql) in any
Postgres database yourself.

### 4. Knowledge base

The files in [knowledge_base/](knowledge_base/) describe me. Replace them with your
own. Each file is a section and each `## ` heading is one entry. Then load them:

```bash
uv run python scripts/seed_knowledge_base.py
```

Run it again after editing the files, or edit entries on the dashboard. Placeholders
such as `[CALENDAR_LINK]` are never sent: the agent leaves them out or escalates.

If you change the sections or projects, update the section list in
[app/ai/classifier.py](app/ai/classifier.py) and the `Project` list in
[app/ai/schemas.py](app/ai/schemas.py). For your own name and sign-off, see
`SIGN_OFF` and the instructions in [app/ai/agent.py](app/ai/agent.py), and the personal
contacts in [app/guards.py](app/guards.py).

### 5. Settings

| Variable | Purpose |
| --- | --- |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REFRESH_TOKEN` | Gmail access, from step 2 |
| `DATABASE_URL` | Postgres connection string |
| `GROQ_API_KEY` | Groq API key |
| `CLASSIFIER_MODEL`, `AGENT_MODEL` | Any [Pydantic AI model name](https://ai.pydantic.dev/models/) |
| `POLL_INTERVAL_SECONDS` | How often to check the inbox |
| `DASHBOARD_USERNAME`, `DASHBOARD_PASSWORD` | Dashboard login. With no password set, every login is refused. |

## Running

### Docker

```bash
docker compose up -d --build
```

This builds the dashboard into the image and starts two containers: `api` with the
dashboard at http://127.0.0.1:8080, and `poller`, which answers the inbox.

### Locally

```bash
uv run python -m app.poller          # answer the inbox
uv run fastapi dev app/main.py       # API on port 8000
cd dashboard && npm install && npm run dev   # dashboard with hot reload, proxied to the API
```

> The poller replies to real email as soon as it starts. Try it on a test inbox first.
> [scripts/gmail_check.py](scripts/gmail_check.py) also sends a real reply to the newest
> unprocessed email.

## Evals

[evals/golden_emails.py](evals/golden_emails.py) holds sample emails with the expected
section and action. The runner sends each one through the same `decide()` function the
pipeline uses and checks the section, the action, and that every outgoing email follows
the brand rules. Nothing is sent to Gmail.

```bash
uv run python -m evals.run_evals                          # golden set
uv run python -m evals.run_evals bug-report book-a-call   # only these cases
uv run python -m evals.run_evals --holdout                # holdout set
```

Cases run one at a time to stay inside Groq's free tier. Set `EVAL_CONCURRENCY=4` on a
paid plan.
