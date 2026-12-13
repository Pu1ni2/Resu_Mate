<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=white" alt="React 18" />
  <img src="https://img.shields.io/badge/FastAPI-0.109+-009688?logo=fastapi&logoColor=white" alt="FastAPI 0.109+" />
  <img src="https://img.shields.io/badge/OpenAI-API-412991?logo=openai&logoColor=white" alt="OpenAI API" />
  <img src="https://img.shields.io/badge/LiveKit-WebRTC-FF6B35?logo=webrtc&logoColor=white" alt="LiveKit WebRTC" />
  <img src="https://img.shields.io/badge/Simli-Avatar-8B5CF6" alt="Simli avatar" />
  <img src="https://img.shields.io/badge/Jarvis-AI--Copilot-F59E0B?logo=openai&logoColor=white" alt="Jarvis AI copilot" />
</p>

# ResuMate AI

**A full-stack, multi-agent AI hiring platform**: résumé screening and evaluation, AI interviews,
career coaching for candidates, and Jarvis, a conversational copilot that runs the hiring pipeline by
voice or text.

**7 specialized AI agents** handle the work, from scanning candidates' profiles to interviewing them by
voice (or with a lip-synced video avatar), and Jarvis drives them all from one conversation.

---

## Demo

> **Live demo:** [resumate-ui.onrender.com](https://resumate-ui.onrender.com)
>
> *Free hosting: the server sleeps when idle and can take up to a minute to start. The app says so
> while it wakes.*

---

## Platform Preview

### Homepage
<p align="center">
  <img src="screenshots/homepage.png" alt="The ResuMate homepage: the headline “See the person. Find the fit.” beside a sample candidate's résumé" width="800" />
</p>

Every page shares the homepage's design: the sign-in pages, the hiring workspace and the candidate file,
Find Candidates, Jarvis, the candidate portal, the interview rooms, How it works, and the legal,
data-deletion and 404 pages.

---

> The recordings below are from April 2026, before the new design, Screening, Find Candidates and
> Jarvis. The flows are the same; the pages look different now.

### Hiring Manager Dashboard

#### Upload & Analytics
<p align="center">
  <img src="screenshots/gifs/hiring-upload-analytics.gif" alt="Resume Upload & Analytics Dashboard" width="800" />
</p>

Upload résumés, view analytics, and rank candidates for a role.

#### AI Chat & Candidate Focus
<p align="center">
  <img src="screenshots/gifs/hiring-focus-chat.gif" alt="AI Chat & Candidate Deep-Dive" width="800" />
</p>

Multi-candidate AI chat, and a deep dive on one candidate with GitHub scanning and résumé intelligence.

#### Candidate Evaluation
<p align="center">
  <img src="screenshots/gifs/hiring-evaluation.gif" alt="Hiring Agent Evaluation Flow" width="800" />
</p>

Evaluation reports with role fit, strengths and growth areas.

#### Interview Setup & Scheduling
<p align="center">
  <img src="screenshots/gifs/hiring-interview-schedule.gif" alt="Interview Creation & Email Scheduling" width="800" />
</p>

Create AI interviews, email the invitation (or share the sign-in link), draft emails, and schedule meetings.

---

### Candidate Portal

#### Login, Dashboard & Analytics
<p align="center">
  <img src="screenshots/gifs/candidate-portal.gif" alt="Candidate Portal — Auth, Dashboard, Analytics" width="800" />
</p>

Candidates sign in with a code emailed to them (the recording shows the earlier sign-in page), then see
their résumé analysis and personal analytics.

#### AI Advisor & Live Interview
<p align="center">
  <img src="screenshots/gifs/candidate-interview.gif" alt="AI Career Advisor & Live Avatar Interview" width="800" />
</p>

An AI career advisor for résumé coaching and interview prep, then the interview itself.

---

## Architecture

### System Overview
<p align="center">
  <img src="screenshots/Architecture.png" alt="ResuMate AI System Architecture" width="800" />
</p>

The diagram predates two of the agents: **Jarvis**, which drives the others from one conversation, and
the **Sourcer Agent**, behind Find Candidates. Around the backend sit PostgreSQL (SQLite locally),
optional S3-compatible file storage, and the outside services: OpenAI,
Tavily, the GitHub API and SendGrid. Avatar interviews run through a separate worker
(`backend/interview_agent.py`) with LiveKit and Simli.

Slow work runs in the background, inside the API's own process: reading uploaded résumés, each
interview's questions and report, evaluations, batch invitations, Find Candidates' searches, every
email, and the clean-up on its schedules. A request queues the job in the database and answers at
once, and the page follows it. A job cut off by a restart goes back in the queue; a search stops
instead, keeping everyone it found ([`backend/DEPLOY.md`](backend/DEPLOY.md#background-jobs)).

### Agent Framework
<p align="center">
  <img src="screenshots/Agent_framework.png" alt="Agent Framework — Plan, Execute, Reflect, Output" width="800" />
</p>

The Data, HR, Technical and Research agents share this loop
([`backend/app/agents/base_agent.py`](backend/app/agents/base_agent.py)): they plan the steps, run
each one with retries, check the result and start again if it falls short, then write the output.
The Sourcer, the Advisor and Jarvis run flows of their own.

---

## Features

### Jarvis — AI Hiring Copilot

**Jarvis** turns the hiring manager's dashboard into one voice or text conversation. It sits on top of
screening, evaluation, enrichment, interviews, reports and export, and runs them for you.

Talk to Jarvis like a colleague:

- *"Screen everyone for a Python Developer role"* → scores every uploaded résumé and names the top candidates
- *"Check his GitHub"* → repos, languages, top projects, and a technical impression
- *"Give me his drawbacks"* → an evaluation with growth areas, fit and strengths
- *"Show me her resume red flags"* → gaps, verification targets and red flags
- *"Set up interviews for the top 3"* → once you confirm, creates the interviews, with an invitation
  draft for each that you can read and edit; the card's Send button emails them
- *"Create an interview for Maya"* → once you confirm, one interview, with the sign-in link to send
- *"How did his interview go?"* → the report: the AI-written summary and, for video, proctoring
- *"Did he exaggerate on the resume?"* → compares the résumé's claims with the interview report
- *"Download the PDF report"* → the assessment report as a PDF
- *"What's the market rate for this role in Bangalore?"* → a web search with sources
- *"Share the Calendly link"* → the scheduling link set for the server (`CALENDLY_TOKEN`)

Jarvis keeps track of the active role, candidate and shortlist, so follow-ups like *"check his GitHub"*
or *"give me his drawbacks"* resolve without restating anything. Results appear as cards, most of which
expand for the detail.

Jarvis asks before it acts: interviews wait for you to confirm them on screen, and no email goes out until
you press Send. It listens only when you ask it to, and hands-free listening is off until you turn it on.

---

### Find Candidates — Talent Mapping for the Entire Pool

Describe who you want in plain words: *"Backend engineer in Boston, strong Python, has shipped a real
product; ex-founder is a plus"*. The **Sourcer Agent** turns that into a few must-have and nice-to-have
criteria, then reads **everyone** it can reach (your uploaded résumés, GitHub, and public profiles found
by web search) and writes a judgement on every person, instead of keyword-filtering first.

- **Live talent map**: screened, judged, shortlisted, rate, time and cost so far, and a cell per person
- **Why filters would have missed them**: each shortlisted person is checked against the title +
  keyword search a recruiter would have run, with the reason it would have missed them
- **Scores you can check**: the model rates each criterion; the score is fixed arithmetic, so the same
  answers always give the same number
- **Human in the loop**: save, dismiss, and draft outreach; nothing is sent automatically
- **In the background**: a search goes on when you leave the page, and ends when you press Stop,
  keeping everyone it found; Past searches reopen one still running
- **Hide names** reaches it too: with the switch on, the AI judges each person, and drafts outreach,
  without their name, contact details or links; the page still shows them, as people you mean to
  contact
- **Public data only**, through official APIs; no LinkedIn scraping. A run reads up to a few hundred
  people, and says so when there were more

---

### Hiring Manager Portal
- **Résumé upload**: PDF, DOCX and TXT up to 5 MB, duplicates refused; each résumé is read in the
  background into a structured profile (skills, experience, roles), and a reading that fails can be
  tried again
- **Screening**: ranks the candidates against a role on fixed, inspectable weights (skills, experience,
  role, education), with the breakdown shown; all of them, or the ones you select, leaving out résumés
  still being read or that couldn't be. Each run is saved to reopen later, and the people you pick can
  be invited in one go, each one's interview and invitation prepared in the background while you watch
- **Résumé intelligence**: gaps, skills to verify, red flags
- **Scanner Agent**: finds the candidate's GitHub from the PDF's links or by web search, and LinkedIn from
  a link in the PDF, when you ask it to (*Look them up online* on the candidate file), and not while names
  are hidden
- **AI chat**: multi-candidate comparison over their profiles, with voice in and out
- **Hiring Agent**: evaluation against a role or job description, written in the background and kept
  with the candidate
- **Credibility analysis**: the résumé's claims against the interview report
- **Email composer**: AI-drafted emails (interest, interview, offer, pass, follow-up), opened in your mail
  app to send
- **Interview creator**: format (voice or avatar), role, number of questions and focus areas; the
  questions are written in the background, and the invitation is emailed once they're ready, or the
  link given for you to send
- **Interview history**: each candidate's interviews and reports, in their file; an interview can be
  reissued, and a report that failed written again
- **Email, within limits**: candidates are emailed only from a confirmed address, at most
  `DAILY_EMAIL_LIMIT` a day (100 by default), and the page that sends says whether each email went, or
  why not
- **PDF report export**
- **Account deletion**: a manager can delete their account and everything in it

### Candidate Portal
- **Sign-in** with a code emailed to them: it lasts 15 minutes, and five wrong tries use it up
- **Résumé upload** with a replace flow
- **AI Advisor**: a general chat, plus three focused modes: Résumé Coach, Interview Prep, Career Advisor
- **The interview**: a voice conversation with an AI interviewer, or a video interview with an avatar
  where the server runs it (see below)
- **Interview report**: the transcript, the AI-written evaluation and the time taken, and proctoring for a
  video interview
- **Delete my data**: everything held about them, from the portal

### Interview System
- **Voice interviews**: OpenAI Realtime, speech to speech, straight from the browser with a short-lived
  key from the server; 8 minutes by default (`REALTIME_MAX_TOTAL_MINUTES`). The transcript is saved as
  it goes, and an AI-written report follows the interview
- **Avatar video interviews** (optional): LiveKit rooms with a lip-synced Simli avatar, run by a separate
  interview worker. They need `AVATAR_INTERVIEWS=true`, the LiveKit settings and `AGENT_SHARED_SECRET`,
  and the worker running; otherwise interviews run voice-only
- **Questions made for the candidate**: every interview, made on its own or in a batch, gets questions
  from the role and a gap analysis of the résumé; the manager can read and edit them until it starts
- **Proctoring** (video): face-in-view tracking, tab and window monitoring, fullscreen; 3 violations end
  the interview
- **Consent first**: before it starts, the candidate is told what happens (what they say is transcribed
  and saved; AI writes a report from the transcript, with a hiring recommendation; on video, the camera
  checks they stay in view) and agrees; the agreement is recorded
- **One go**: a finished interview can't be retaken, but a voice interview cut off midway can be
  carried on
- **Time limits**, kept by the server; an interview left unfinished for 48 hours is finished on what
  was said

### Analytics
- **Candidates**: skills, experience, roles and levels for the selected candidates
- **Interviews**: how many are completed, by role, and the recent ones, each opening its report

Interview answers are not scored: per-answer scoring was removed on 2026-10-10. Where there is no
score, reports and analytics leave it out or show "—"; none is made up.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | React 18, Vite 6, React Router 7, Tailwind 4, Lucide icons; tests with Vitest. The fonts (DM Sans, Instrument Serif, JetBrains Mono) ship with the app |
| **Backend** | FastAPI, Python 3.12, SQLAlchemy (async), Alembic, Uvicorn; background jobs kept in the database, with no separate queue to run |
| **Database** | PostgreSQL in production, SQLite locally and in tests |
| **AI** | OpenAI (chat model set by `OPENAI_MODEL`, default `gpt-4o`), Whisper, TTS, Realtime |
| **File storage** | Optional S3-compatible storage keeps the original résumé files; without it, they are read and then discarded |
| **Interviews** | OpenAI Realtime (voice); LiveKit Cloud + Simli (avatar, optional) |
| **Search** | Tavily (web), GitHub API |
| **Email** | SendGrid |
| **Hosting** | Render (API, frontend, Postgres); the optional avatar worker on Fly.io or a paid Render worker |

---

## 7 Specialized Agents

| Agent | Role | Tools |
|-------|------|-------|
| **Jarvis** | Conversational copilot: screening, evaluation and interviews by voice or text | OpenAI, the agents below, TTS/STT |
| **Data Agent** | Profile scanning and enrichment: GitHub, LinkedIn, links in the PDF | GitHub API, Tavily, PDF reading |
| **HR Agent** | Evaluation, email drafting, hiring recommendations | OpenAI, salary research |
| **Technical Agent** | Interview questions, résumé intelligence, credibility analysis | OpenAI, Tavily |
| ↳ Interview Agent | Conducts the interview: the voice interviewer, or the avatar worker | OpenAI Realtime, LiveKit, Simli lip-sync |
| **Research Agent** | Web search with sources | Tavily |
| **Sourcer Agent** | Finds people beyond your uploads and judges every one | GitHub API, Tavily, OpenAI |
| **Advisor Agent** | Career coaching for candidates (a general chat and 3 focused modes) | OpenAI, résumé context |

The agents use `OPENAI_MODEL` (default `gpt-4o`), and the Sourcer can use its own cheaper model
(`SOURCER_MODEL`). The interviews' own models, such as `REALTIME_MODEL`, are set the same way:
[`backend/.env.example`](backend/.env.example) lists them.

---

## How It Works

The app has its own How it works page, at `/how-it-works`, which walks through hiring with ResuMate in
five steps.

### Hiring Manager Flow

**On the dashboard:**
```
Upload résumés → each becomes a structured profile
     ↓
Screen → candidates ranked for the role
     ↓
Look them up online, and résumé intelligence → GitHub and LinkedIn; gaps, verification targets, red flags
     ↓
Hiring Agent → evaluation against the job description
     ↓
Create interview → questions made from the résumé analysis
     ↓
Invite → the invitation emailed, or the sign-in link to send
     ↓
After the interview → report, credibility analysis, PDF export
```

**With Jarvis (voice or text):**
```
"Screen everyone for a Python Developer"     → ranks them, names the top candidates
"Check his GitHub" / "Give me his drawbacks" → works on the candidate in focus
"Set up interviews for the top 3"            → once confirmed, interviews and invitation drafts made
Send, on the drafts' card                    → the drafts are emailed
```

### Candidate Flow
```
Sign in with an emailed code → access given by the hiring manager
     ↓
Upload a résumé → AI analysis
     ↓
AI Advisor → General | Résumé Coach | Interview Prep | Career Advisor
     ↓
The interview → told what happens, agree, then voice (or avatar video) with the AI interviewer
     ↓
Report → transcript, AI-written evaluation, time (and proctoring, for video)
```

---

## Run It on Your Computer

You need Python 3.12 or newer, Node.js 24 (20 and 22 work too), and an OpenAI API key.

**The backend**, from `backend/`:

```bash
python -m venv venv
source venv/bin/activate              # Windows: venv\Scripts\activate
python -m pip install -r requirements-dev.txt
cp .env.example .env                  # Windows: copy .env.example .env
```

In `.env`, set `OPENAI_API_KEY`, and `DEBUG=true`: without email set up, sign-in codes and links then
come back on the page instead. Then start it:

```bash
uvicorn main:app --reload --port 8006
```

It makes a SQLite database the first time it starts. Background work runs inside it too, so there's
nothing else to start.

**The site**, from `frontend/`:

```bash
npm ci
npm run dev
```

It opens on http://localhost:3006 and passes the `/api` calls to the backend on port 8006.

**The tests**, as CI runs them: `pytest -q` and `ruff check .` in `backend/`; `npm run lint`,
`npm run build` and `npm test` in `frontend/`. CI also checks the migrations and runs `backend/pgtests`
on Postgres 16, audits the dependencies, scans new commits for secrets, and builds the worker's image.

**The avatar interview worker** is optional: with `AVATAR_INTERVIEWS=false`, every interview runs
voice-only. With LiveKit and Simli keys in `.env`, start it with `python interview_agent.py dev`.

`requirements-dev.txt` pins every package to the version CI tests and the server runs, on Windows,
macOS and Linux alike. Install it with `python -m pip`, as above: it updates pip too. To change a
requirement, edit its `.in` file, then run `python scripts/lock_requirements.py`, which needs Docker.

## Put It Online

[`render.yaml`](render.yaml) describes the whole setup on Render: the API, the site and a Postgres
database. Create it as a Blueprint from this repository, then fill in the settings it marks
`sync: false`. These it can't do without:

- `FRONTEND_URL`, the site's address. The API doesn't start without it, and takes calls only from that
  site (and any in `CORS_ORIGINS`).
- `VITE_API_URL`, the API's address, read when the site is built. The build stops without it.
- `OPENAI_API_KEY`, and `SENDGRID_API_KEY` with a `FROM_EMAIL` that SendGrid has verified. The API
  doesn't start in production without email.

Each deploy installs the locked requirements and brings the database up to date before it starts, and
Render deploys a commit only once CI has passed on it. The avatar worker runs elsewhere: on Fly.io
(`backend/fly.toml`), or as a paid Render worker (the block at the end of `render.yaml`).

Keep the API at one instance: it runs the background jobs itself, and keeps a copy of the candidates
in memory that a second instance wouldn't share. On the free plan it sleeps when idle, and queued work
waits for the next visit to wake it. Before real candidates' data goes in, choose how long to keep it
(`RETENTION_DAYS`).

[`backend/DEPLOY.md`](backend/DEPLOY.md) has the details, and the pitfalls already met.

---

## Configuration

The backend's settings are listed, most with a comment, in [`backend/.env.example`](backend/.env.example).
The ones that matter most:

| Variable | What it does |
|----------|--------------|
| `SECRET_KEY` | Signs sign-in tokens. Required in production; the app won't start with a weak one |
| `DEBUG` | `true` only locally: relaxes the key check, and works without email, showing codes and reset links instead |
| `DATABASE_URL` | Postgres in production; SQLite by default |
| `OPENAI_API_KEY`, `OPENAI_MODEL` | The AI agents, and the model they use |
| `FRONTEND_URL` | Where invitation and password-reset links point |
| `CORS_ORIGINS` | The frontend addresses allowed to call the API, comma-separated |
| `SENDGRID_API_KEY`, `FROM_EMAIL` | Email: sign-in codes, invitations, password resets, deletion codes. Production doesn't start without it |
| `DAILY_EMAIL_LIMIT` | The emails a manager can send candidates in a day; 100 by default |
| `TAVILY_API_KEY`, `GITHUB_TOKEN` | Web search, and GitHub lookups and sourcing |
| `CALENDLY_TOKEN` | The scheduling link Jarvis and the dashboard share |
| `AVATAR_INTERVIEWS`, `LIVEKIT_*`, `AGENT_SHARED_SECRET` | Avatar interviews; the secret lets the worker report back. `SIMLI_*` are the worker's own |
| `S3_BUCKET`, `S3_*` | Optional storage for the original résumé files, so managers can download them again |
| `RETENTION_DAYS` | Deletes the candidates nothing has happened to in that many days, with everything of theirs; 0, the default, keeps them |
| `JOBS_RUNNER`, `JOBS_*` | The background jobs the API runs itself; `false` leaves them queued, as the tests do. [`DEPLOY.md`](backend/DEPLOY.md#background-jobs) has the rest |
| `VITE_API_URL` | The frontend's one setting, read when it is built: the API's address in production |
| `RESUMATE_ENV_FILE` | Read the backend's settings from another file than `backend/.env`; the tests use an empty one |

## Data and Privacy

- **Consent**: managers agree to the Terms and Privacy Policy at sign-up; candidates agree before an
  interview starts. Both are recorded.
- **Deletion**: a candidate can delete their data from the portal. Anyone else, such as someone whose
  résumé a manager uploaded, can ask at `/privacy/delete`: an emailed code confirms it, and the page never
  reveals whether anything was held. It finds data by email address, and people a search found are
  usually kept without one; a manager removes them by deleting the search. Managers can delete their
  account and all its data.
- **Separation**: each manager sees only their own candidates and interviews, and the candidate portal
  shows a candidate only their own résumé and report.
- **Hide names**: a switch on the Candidates page, kept on the account, keeps candidates' names and
  contact details from the AI in the chats, Jarvis, evaluations, email drafts and Find Candidates, and
  turns off the online lookup. The pages still show them.
- **How long data is kept**: with `RETENTION_DAYS` set, candidates nothing has happened to in that
  many days are deleted once a day, with everything of theirs; it's off until you choose. Sign-in codes
  are deleted soon after they're used or expire, and an email's words, and any address typed in for it,
  are wiped once it has gone or been given up on.
- **Nothing left in the browser**: the manager's candidate list is held in the page's memory only, and
  Jarvis's conversation for that tab only, cleared at sign-out, so neither stays behind on a shared
  computer.
- **Backups** hold personal data: they are git-ignored, and never CI artifacts (the repository is public).

## Status and Roadmap

- **The new design**: every page is in it.
- **Legal text**: the Terms of Service and Privacy Policy pages hold placeholder text, marked as such,
  until reviewed legal text replaces it.

## Security and Conduct

Report a security problem privately by email, as [SECURITY.md](SECURITY.md) describes, not in a public
issue. Everyone taking part in the project follows the [Code of Conduct](CODE_OF_CONDUCT.md).

---

## License

All Rights Reserved. See [LICENSE](LICENSE) for details.

---

<p align="center">
  Built by <strong>Sai Punith Kolla</strong>
</p>
