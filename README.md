# ClaimTrace

A fact-checking web app to manage articles, claims, evidence and reports.

## Tech stack
React (Vite), FastAPI, SQLite, SQLAlchemy, JWT, bcrypt

## Features
- Register, login, logout, profile and password change
- Roles: user (own data only) and admin (manage users, overall dashboard)
- Articles, Claims, Evidence and Reports: add, view, edit, delete
- Search and filters
- Dashboard with live counts from the database

## How to run
Requirements: Python 3.10+, Node.js (LTS), Git Bash (Windows)

### Backend
```
cd backend
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
python -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))" > .env
python seed.py
uvicorn main:app --reload
```

### Frontend (second terminal)
```
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

## Demo logins
| Role | Email | Password |
|---|---|---|
| Admin | admin@example.com | Admin@123 |
| User | ali@example.com | User@123 |

## Who did what
Umer Ijaz (solo project): database, authentication, roles, all core features,
dashboard, frontend and documentation.

## Planned for Sprint 3
AI claim extraction, evidence search, multithreading and semaphore.# claimtrace