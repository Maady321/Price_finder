# 🚀 Price Tracker: Production-Hardened Backend

A professional, high-reliability backend for automated price tracking and marketplace intelligence. Built with **FastAPI**, **Playwright**, and **Celery**, this system is designed to handle dynamic websites, anti-bot measures, and large-scale monitoring schedules.

## 🌟 Key Features

- **Hardened Scraper**: Built-in retry logic (Tenacity), User-Agent rotation, and random delays to mimic human behavior.
- **Intelligent Monitoring**: Automatically calculates price change percentages and detects price drops.
- **Observability**:
  - `/health` endpoint for real-time status of PostgreSQL, Redis, and Celery Workers.
  - Detailed **Scrape Logs** table tracking success, failure, and response times for every attempt.
- **Task Orchestration**: Advanced Celery pattern that parallelizes scrapes, ensuring one slow site doesn't block the entire queue.
- **Structured Logging**: Centralized, rotating file logs for production-grade auditing.

---

## 🛠️ Tech Stack

- **Framework**: FastAPI (Asynchronous Python)
- **Database**: PostgreSQL + SQLAlchemy + Alembic (Migrations)
- **Task Queue**: Celery + Redis
- **Automation**: Playwright (Headless Chromium)
- **Reliability**: Tenacity (Retry logic)

---

## 💻 Local Setup (Windows / Local Dev)

### 1. Prerequisites

- **Python 3.13+**
- **PostgreSQL**: (e.g., [pgAdmin](https://www.pgadmin.org/)) Create a database named `price_tracker`.
- **Redis**: Required for background tasks. (Recommend [Memurai](https://www.memurai.com/) or WSL2 Redis).

### 2. Environment Setup

Clone the repository and create a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\activate
```

Install dependencies and browser binaries:

```powershell
pip install -r requirements.txt
playwright install chromium
```

### 3. Configuration

Configure your `.env` file (update your PG password):

```dotenv
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/price_tracker
POSTGRES_PASSWORD=YOUR_PASSWORD
REDIS_HOST=localhost
REDIS_PORT=6379
```

Run database migrations:

```powershell
alembic upgrade head
```

---

## 🏃 Running the System

To run the full suite, open **three separate terminals** in the project root:

### Terminal 1: FastAPI Server

```powershell
uvicorn app.main:app --reload
```

- **Live Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

### Terminal 2: Celery Worker

```powershell
# -P solo is recommended for native Windows execution
celery -A app.worker.celery_app worker --loglevel=info -P solo
```

### Terminal 3: Celery Beat (Scheduler)

```powershell
celery -A app.worker.celery_app beat --loglevel=info
```

---

## 🔗 API Documentation

| Method | Endpoint                | Description                                |
| :----- | :---------------------- | :----------------------------------------- |
| `GET`  | `/health`               | Check Infra Status (DB, Redis, Celery)     |
| `GET`  | `/api/v1/products`      | List all tracked products                  |
| `POST` | `/api/v1/products`      | Track a new URL (Auto-scrapes on creation) |
| `POST` | `/api/v1/alerts`        | Set a price drop threshold and email       |
| `GET`  | `/api/v1/products/{id}` | Detailed history & change percentages      |

---

## 🧪 Testing & Reliability

### Stress Testing

Validate how the system handles load and background orchestration:

```powershell
python scripts/stress_test.py
```

### Logging

All system events are logged to the console and to `logs/price_tracker.log` with a max size of 10MB (rotating).

---

## 📂 Project Structure

```text
├── backend/            # FastAPI + Scraper Engine
│   ├── app/            # API, DB, Schemas, Services
│   ├── alembic_migrations/
│   ├── scripts/        # Stress Test & Utility Scripts
│   ├── tests/
│   └── logs/           # Persistent Application Logs
├── Price_finder/       # Vanilla JS Frontend
└── README.md
```

---

## 💻 Local Setup

### 1. Prerequisites

- **Python 3.13+**
- **PostgreSQL**: Create a database named `price_tracker`.
- **Redis**: Required for background tasks.

### 2. Backend Setup

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
alembic upgrade head
```

---

## 🏃 Running the System

### Backend (separate terminals inside `backend/`)

1. **FastAPI**: `uvicorn app.main:app --reload`
2. **Celery Worker**: `celery -A app.worker.celery_app worker --loglevel=info -P solo`
3. **Celery Beat**: `celery -A app.worker.celery_app beat --loglevel=info`

### Frontend

Simply open `Price_finder/pages/index.html` in your browser.
