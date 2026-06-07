# 🌿 HaritPath — Personal Carbon + Money Tracker

> **Track. Save. Live Green.**  
> India's first chat-based carbon footprint tracker that puts money savings first.

---

## 📸 Screenshots

> _Add screenshots here once the app is running._
>
> Suggested screenshots to add:
> - `docs/images/dashboard.png` — Dashboard with metrics and charts
> - `docs/images/log-today.png` — Chat log entry page
> - `docs/images/log-result.png` — AI breakdown result with tip
> - `docs/images/history.png` — 30-day history view
> - `docs/images/budget.png` — Budget limit setting
> - `docs/images/summary.png` — Monthly summary with pie chart
> - `docs/images/register.png` — 3-step onboarding
>
> To add: create a `docs/images/` folder and drop your screenshots there.

---

## 🧠 What is HaritPath?

Most carbon footprint apps guilt you into caring about the environment. **HaritPath does the opposite.**

It shows you how much money you're wasting on carbon-heavy choices first — and the CO₂ impact is the satisfying bonus.

**The core loop:**
1. User types their day in plain language — _"took Ola 12km, had chicken biryani ₹160, AC on 6 hours"_
2. Claude AI parses it and calculates both **₹ cost** and **kg CO₂** for each activity
3. Shows a full breakdown with one specific, actionable money-saving tip
4. Tracks your monthly budget vs actual spending per category
5. At month-end, generates an AI insight summary with your CO₂ saved vs baseline

**Who it's for:** Working-class individuals and families in Indian cities who spend on transport, food, energy and shopping daily — and would care about saving ₹4,000/month even if they don't care about CO₂.

---

## ✨ Features

### V1 (Built)
- 💬 **Chat-based daily logging** — type naturally, no forms
- 🧮 **Dual-metric output** — every activity shows ₹ cost AND kg CO₂ side by side
- 🏙️ **City-aware calculations** — accurate for Delhi, Mumbai, Bengaluru, Chennai, Hyderabad, Pune, Ahmedabad, Kolkata
- 🤖 **AI-powered parsing** — Claude API extracts structured data from plain text
- 💡 **One daily tip** — specific money-first suggestion based on your biggest emission source
- 📊 **Dashboard** — today's metrics, 7-day CO₂ trend, budget usage bars, streak counter
- 📅 **30-day history** — browse any past day's full breakdown
- ₹ **Budget limits** — set overall + per-category monthly limits, get in-app alerts at 80%
- 📈 **Monthly summary** — AI-generated insight, CO₂ pie chart, spend breakdown, trees equivalent
- 🔐 **JWT auth** — secure login with bcrypt password hashing
- 🧹 **Auto-cleanup** — daily logs deleted after 30 days, summaries kept permanently

### V2 (Planned)
- 📄 Electricity bill scan (image upload → AI extracts kWh)
- 🌳 Micro-offset links (SankalpTaru, Climes integration)
- 👥 Friends leaderboard (anonymous CO₂ comparison)
- 📱 Push notifications
- 🗺️ Commute route optimizer with Google Maps

---

## 🛠️ Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| Frontend | React 18 + Vite | Fast, same as reference project |
| Styling | Plain CSS Modules | Light, no build complexity, full control |
| Charts | Recharts | Already used in reference project |
| Routing | React Router v6 | Standard |
| HTTP | Axios | Clean interceptors for auth token |
| Backend | FastAPI (Python 3.11) | Fast, typed, async-ready |
| ORM | SQLAlchemy 2.0 | Modern mapped columns, clean syntax |
| DB | PostgreSQL 16 | Production-grade, UUID support |
| Migrations | Alembic | Version-controlled schema changes |
| Auth | JWT + bcrypt | Secure, stateless |
| AI | Claude API (claude-sonnet-4) | Parsing + tip generation |
| Scheduler | APScheduler | 30-day log cleanup cron |
| Containerisation | Docker + docker-compose | Optional, for deployment |
| Deploy (Frontend) | Vercel | Free, zero config for Vite |
| Deploy (Backend) | Railway | Free tier, reads Dockerfile |

---

## 🗄️ Database Schema

7 tables. All using UUID primary keys.

```
users
  └── user_profiles       (1-to-1)
  └── budget_limits       (1-to-many, one per month)
  └── daily_logs          (1-to-many, one per day, deleted after 30 days)
        └── log_entries   (1-to-many, cascade delete)
  └── monthly_summaries   (1-to-many, permanent)
  └── notifications       (1-to-many, in-app alerts)
```

Key design decisions:
- `emission_factor_used` stored per entry — history stays accurate when factors update
- `baseline_monthly_co2_kg` snapshotted in monthly_summary — survives profile edits
- Daily logs auto-deleted; monthly summaries are permanent record
- `commute_distance_km` stored in profile — no live GPS needed

---

## 📁 Project Structure

```
haritpath/
├── backend/
│   ├── main.py                        # FastAPI app entry point
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   │       └── 001_initial.py
│   └── app/
│       ├── core/
│       │   ├── config.py              # Settings from .env
│       │   └── security.py            # JWT, bcrypt, get_current_user
│       ├── db/
│       │   └── session.py             # SQLAlchemy engine + Base
│       ├── models/
│       │   ├── user.py
│       │   ├── profile.py
│       │   └── tracker.py             # BudgetLimit, DailyLog, LogEntry, MonthlySummary, Notification
│       ├── schemas/
│       │   ├── auth.py                # Pydantic schemas for auth/profile
│       │   └── tracker.py             # Pydantic schemas for tracker
│       ├── routers/
│       │   ├── auth.py                # POST /register, POST /login, GET /me
│       │   ├── profile.py             # GET/PUT /profile
│       │   └── tracker.py             # /log, /dashboard, /logs, /budget, /summary, /notifications
│       ├── services/
│       │   ├── calculator.py          # India emission factors + cost calculations
│       │   ├── ai_service.py          # Claude API: parse chat + generate tip + monthly insight
│       │   └── log_service.py         # Orchestrates parse → calculate → save → alert
│       ├── jobs/
│       │   └── scheduler.py           # APScheduler: daily cleanup cron
│       └── data/
│           ├── emission_factors.json  # CEA + IPCC + FAO factors
│           └── city_costs.json        # 9 Indian cities: fares, fuel, electricity
│
├── frontend/
│   ├── index.html
│   ├── vite.config.js
│   ├── package.json
│   └── src/
│       ├── main.jsx
│       ├── App.jsx                    # Routes + AuthProvider
│       ├── api/
│       │   ├── client.js              # Axios instance with auth interceptor
│       │   └── index.js               # All API call functions
│       ├── hooks/
│       │   └── useAuth.jsx            # AuthContext + loginUser/logoutUser
│       ├── styles/
│       │   └── global.css             # CSS variables, base styles, utility classes
│       ├── components/
│       │   ├── layout/
│       │   │   ├── Navbar.jsx
│       │   │   └── Navbar.module.css
│       │   └── chat/
│       │       ├── ChatBox.jsx        # Chat input with quick-example chips
│       │       ├── ChatBox.module.css
│       │       ├── LogResult.jsx      # AI breakdown result display
│       │       └── LogResult.module.css
│       └── pages/
│           ├── Login.jsx + Auth.module.css
│           ├── Register.jsx           # 3-step onboarding
│           ├── Dashboard.jsx + Dashboard.module.css
│           ├── LogToday.jsx + LogToday.module.css
│           ├── History.jsx + History.module.css
│           ├── Budget.jsx + Budget.module.css
│           └── Summary.jsx + Summary.module.css
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

---

## 🚀 Setup & Running

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 16 (local install or Docker)
- Anthropic API key — get one at [console.anthropic.com](https://console.anthropic.com)

---

### Option A — Run without Docker (recommended for development)

#### 1. Clone and set up backend

```bash
cd haritpath/backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and fill in:
```
DATABASE_URL=postgresql://your_user:your_pass@localhost:5432/haritpath_db
SECRET_KEY=any-random-32-char-string
ANTHROPIC_API_KEY=sk-ant-...
```

#### 3. Create database and run migrations

```bash
# Create the database in PostgreSQL first:
psql -U postgres -c "CREATE DATABASE haritpath_db;"
psql -U postgres -c "CREATE USER haritpath_user WITH PASSWORD 'yourpassword';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE haritpath_db TO haritpath_user;"

# Run migrations
alembic upgrade head
```

#### 4. Start the backend

```bash
uvicorn main:app --reload --port 8000
```

Backend runs at: http://localhost:8000  
API docs at: http://localhost:8000/docs

#### 5. Set up and start frontend

```bash
cd ../frontend
npm install
npm run dev
```

Frontend runs at: http://localhost:5173

---

### Option B — Run with Docker (easier, no local Postgres needed)

```bash
# From project root
cp backend/.env.example backend/.env
# Edit backend/.env and add your ANTHROPIC_API_KEY

export ANTHROPIC_API_KEY=sk-ant-your-key-here
docker-compose up --build
```

Then run migrations inside the container:
```bash
docker-compose exec backend alembic upgrade head
```

Frontend still runs locally:
```bash
cd frontend
npm install
npm run dev
```

---

## 🌐 Deployment

### Frontend → Vercel
1. Push to GitHub
2. Connect repo to [vercel.com](https://vercel.com)
3. Set root directory to `frontend`
4. Add env variable: `VITE_API_BASE_URL=https://your-backend.railway.app`
5. Deploy

### Backend → Railway
1. Push to GitHub
2. New project on [railway.app](https://railway.app)
3. Add a PostgreSQL service
4. Deploy from GitHub, set root to `backend`
5. Add environment variables (DATABASE_URL auto-set by Railway)
6. Run migrations: `alembic upgrade head` in Railway console

---

## 🇮🇳 India-Specific Data Sources

| Data | Source | Value |
|------|--------|-------|
| Grid emission factor | CEA Annual Report 2023-24 | 0.716 kg CO₂/kWh |
| Petrol car emission | MoEFCC / IPCC AR5 | 0.192 kg CO₂/km |
| Metro emission | MoEFCC estimates | 0.031 kg CO₂/km |
| Auto (CNG) emission | MoEFCC | 0.067 kg CO₂/km |
| Chicken meal | IPCC AR6 / FAO | 1.1 kg CO₂/meal |
| LPG cylinder | MoPNG | 12.8 kg CO₂/14kg cylinder |
| City transport costs | DMRC, BMRCL, IOC (2024) | Per-city config |

---

## 🔑 API Endpoints

```
POST   /api/auth/register        Register + onboarding
POST   /api/auth/login           Login (returns JWT)
GET    /api/auth/me              Current user

GET    /api/profile              Get profile
PUT    /api/profile              Update profile

POST   /api/tracker/log          Submit chat log (main feature)
GET    /api/tracker/dashboard    Dashboard data
GET    /api/tracker/logs         List logs (last 30 days)
GET    /api/tracker/logs/{date}  Get specific day
POST   /api/tracker/budget       Set monthly budget
GET    /api/tracker/budget       Get current month budget
GET    /api/tracker/summary/monthly         All monthly summaries
POST   /api/tracker/summary/generate        Generate this month's summary
GET    /api/tracker/notifications           Unread notifications
PATCH  /api/tracker/notifications/{id}/read Mark read

GET    /health                   Health check
```

Full interactive docs: http://localhost:8000/docs

---

## 🧩 How the AI Works

No model training. No RAG. No vector database. Just two Claude API calls per interaction:

**Call 1 — Parse chat message:**
- System prompt instructs Claude to extract activities from natural text
- Returns structured JSON: category, mode, distance, spend, meal type etc.
- Profile context (city, commute distance, diet) is injected so Claude can fill gaps

**Call 2 — Generate one tip:**
- Receives the calculated breakdown as context
- Returns exactly one specific, money-first tip with rupee saving stated
- Metro alternative is pre-calculated and included in prompt context if applicable

**Monthly insight** (on-demand):
- Called once when user generates monthly summary
- Returns a 3-sentence personalised paragraph stored permanently

---

## 🔒 Security Notes

- Passwords hashed with bcrypt (never stored plain)
- JWT tokens expire in 7 days
- Only area/neighbourhood stored — never exact address or GPS coordinates
- All endpoints require authentication except `/register`, `/login`, `/health`
- CORS restricted to frontend URL

---

## 🛣️ Roadmap

| Feature | Status |
|---------|--------|
| Chat-based logging | ✅ Built |
| Dual ₹ + CO₂ metrics | ✅ Built |
| City-aware calculations | ✅ Built (9 cities) |
| AI daily tip | ✅ Built |
| Budget limits + alerts | ✅ Built |
| Monthly summary + AI insight | ✅ Built |
| 30-day history | ✅ Built |
| Electricity bill scan (image) | 🔜 V2 |
| Micro-offset links | 🔜 V2 |
| Friends leaderboard | 🔜 V2 |
| Mobile app (React Native) | 🔜 V3 |
| Google OAuth login | 🔜 V2 |

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

_Built for India. Money first. Planet second. Both win._
