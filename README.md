# WhatsApp/SMS Learning Analytics Aggregator

Turns WhatsApp/SMS — channels teachers and students already use — into a data
source for learning analytics. Students reply to quizzes and attendance
checks by text; a rule-based (regex, no AI) parser scores them and a teacher
dashboard shows attendance %, score trends, weak topics, and at-risk
students. Works on 2G/basic phones, no app or smartphone required.

## Tech stack

- **Backend:** FastAPI + SQLAlchemy + Alembic
- **Database:** SQLite (local dev) / PostgreSQL (production)
- **Messaging:** Twilio WhatsApp/SMS Sandbox (free tier)
- **Auth:** JWT (python-jose) + bcrypt password hashing
- **Frontend:** Server-rendered Jinja2 templates + Bootstrap 5 + Chart.js (no separate frontend build/deploy needed)
- **Testing:** pytest + FastAPI TestClient
- **Deployment:** Docker on Render (free tier)

## Local Development Guide

```bash
# 1. Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env
# edit .env: set SECRET_KEY, and Twilio credentials once you have a Twilio account

# 4. Initialize the database (creates ./app.db via SQLite by default)
alembic upgrade head

# 5. (optional) Load demo data: a teacher, a class, 3 students, 1 quiz
python scripts/seed.py
# -> demo@teacher.com / demo1234

# 6. Run the server
uvicorn app.main:app --reload

# 7. Run tests
pytest -q
```

Open http://127.0.0.1:8000 to log in (use the seeded demo account, or
`POST /auth/signup` to create your own), then go to `/dashboard`.

### Environment variables (`.env`)

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Signs JWT tokens. Set to a long random string. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Login session length (default 120). |
| `DATABASE_URL` | `sqlite:///./app.db` locally, or a Postgres URL in production. |
| `TWILIO_ACCOUNT_SID` / `TWILIO_AUTH_TOKEN` | From your Twilio console. |
| `TWILIO_WHATSAPP_NUMBER` | Twilio's sandbox WhatsApp number (`whatsapp:+14155238886` by default). |

## How the messaging flow works

1. A student sends `PRESENT` (or `HERE`) to your Twilio WhatsApp/SMS number → marked present.
2. A student sends `QUIZ1 A B C` (comma or space separated) → the parser
   matches the `QUIZ1` keyword against an active quiz for their class, scores
   position-by-position against `correct_answers`, and replies with their %.
3. All of this is stored in `responses` and aggregated live for the dashboard.

Twilio sends these as `application/x-www-form-urlencoded` POSTs to
`/webhook/twilio` — configure that URL as your Twilio Sandbox's "WHEN A
MESSAGE COMES IN" webhook.

## API overview

| Method | Path | Purpose |
|---|---|---|
| POST | `/auth/signup` | Create a teacher account |
| POST | `/auth/token` | Log in, returns a JWT |
| POST | `/classes` | Create a class (auth required) |
| POST | `/students` | Register a student's phone number to a class |
| POST | `/quizzes` | Create a quiz keyword + correct answers |
| POST | `/webhook/twilio` | Twilio inbound message webhook |
| GET | `/api/analytics/{class_id}` | JSON analytics powering the dashboard |
| GET | `/dashboard` | Teacher dashboard UI |

## Deployment (Render, free tier)

**Why Render:** one platform for both the web service and a free managed
Postgres database, native Docker support, and a `render.yaml` blueprint for
one-click setup.

1. **Push to GitHub**
   ```bash
   git init && git add . && git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/<you>/whatsapp-learning-analytics.git
   git push -u origin main
   ```

2. **Create the Render Blueprint**
   - Go to [render.com](https://render.com) → New → Blueprint.
   - Connect your GitHub repo. Render reads `render.yaml` and provisions:
     - A free PostgreSQL database (`whatsapp-learning-analytics-db`)
     - A Docker web service (`whatsapp-learning-analytics`)
   - Render auto-generates `SECRET_KEY` and wires `DATABASE_URL` to the DB.

3. **Set Twilio secrets**
   - In the Render dashboard → your service → Environment: add
     `TWILIO_ACCOUNT_SID` and `TWILIO_AUTH_TOKEN` (from twilio.com/console).

4. **Deploy**
   - Render builds the Dockerfile and runs `alembic upgrade head` then
     `uvicorn` automatically (see `Dockerfile` CMD).
   - You'll get a public URL like `https://whatsapp-learning-analytics.onrender.com`.

5. **Connect Twilio**
   - In Twilio Console → Messaging → Try it out → WhatsApp Sandbox, set
     "WHEN A MESSAGE COMES IN" to
     `https://<your-render-url>/webhook/twilio`.

6. **Create your data**
   - `POST /auth/signup`, log in, then create a class, students, and a quiz
     via the API (or extend the dashboard with forms — see "Future
     improvements" below).

That live URL is what goes on your CV/resume.

## Manual deploy without the blueprint (alternative)

- New → Web Service → Docker → point at your repo.
- Add a Postgres instance separately (New → PostgreSQL, free tier) and copy
  its "Internal Connection String" into the web service's `DATABASE_URL`.
- Set `SECRET_KEY`, `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN` manually.
- Build command: (none, Docker handles it). Start command: (none, uses the
  Dockerfile `CMD`).

## Quality checklist

- [x] Passwords hashed with bcrypt, never stored/logged in plaintext
- [x] JWT auth on all teacher-facing endpoints (classes/students/quizzes/analytics)
- [x] Input validated via Pydantic schemas
- [x] Unknown phone numbers on the webhook handled gracefully (no crash)
- [x] `.env` excluded from version control (add `.env` to `.gitignore`)
- [ ] Rate limiting on `/webhook/twilio` (add `slowapi` before production use)
- [ ] HTTPS enforced (Render provides this by default on its own domain)
- [ ] Structured logging (currently relies on uvicorn's default logs)

## Future improvements

- Dashboard forms to create classes/students/quizzes without calling the API directly
- CSV export of analytics for NGO/donor reporting
- Multi-language quiz keyword support
- SMS fallback number in addition to WhatsApp sandbox (needs a paid Twilio number for production, sandbox is free-tier only)
- Pagination on responses for large classes

## CV summary (copy-paste)

> Built a low-bandwidth learning analytics platform that turns WhatsApp/SMS
> into a data source for schools without reliable internet or smartphones.
> Designed a FastAPI + PostgreSQL backend with a Twilio messaging
> integration and a rule-based (regex) scoring engine — no paid AI APIs
> required. Implemented JWT authentication, a teacher dashboard (Jinja2 +
> Chart.js) showing attendance, score trends, and at-risk students, and a
> full test suite with pytest. Deployed via Docker on Render with a
> production PostgreSQL database and Alembic migrations, delivering a live,
> publicly accessible tool aimed at NGOs and community schools in
> low-connectivity regions.
