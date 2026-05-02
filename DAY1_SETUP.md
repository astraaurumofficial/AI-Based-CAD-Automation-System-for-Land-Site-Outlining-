# CAD Automation System — Day 1 Setup

## Prerequisites
- Python 3.11+
- PostgreSQL 15+ running locally
- An Anthropic API key

---

## 1. Create PostgreSQL database

```sql
CREATE USER cad_user WITH PASSWORD 'your_password';
CREATE DATABASE cad_automation OWNER cad_user;
GRANT ALL PRIVILEGES ON DATABASE cad_automation TO cad_user;
```

---

## 2. Install dependencies

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

---

## 3. Configure environment

```bash
cp .env.example .env
# Edit .env — fill in DATABASE_URL, ANTHROPIC_API_KEY, SECRET_KEY
```

Generate a secret key:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## 4. Run database migrations

```bash
alembic revision --autogenerate -m "initial schema"
alembic upgrade head
```

This creates all 7 tables:
- users
- regulation_categories
- regulations
- pipeline_types
- pipelines
- land_usage_restrictions
- processing_jobs

---

## 5. Create admin user

```bash
python seed_admin.py
```

Enter email, name, and password when prompted.
**Copy the JWT token printed** — you'll need it to log into /admin.

---

## 6. Start the server

```bash
uvicorn app.main:app --reload --port 8000
```

---

## Day 1 Endpoints

| URL | Description |
|-----|-------------|
| http://localhost:8000 | Root — links to docs and admin |
| http://localhost:8000/docs | Swagger UI — test all endpoints |
| http://localhost:8000/admin | SQLAdmin panel — manage govt data |
| http://localhost:8000/health | Health check |

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | /api/v1/auth/register | None | Register new user |
| POST | /api/v1/auth/login | None | Login, get JWT |
| GET | /api/v1/regulations | JWT | List regulations (filterable by district/taluk) |
| POST | /api/v1/regulations | JWT (govt/admin) | Add regulation |
| PATCH | /api/v1/regulations/{id} | JWT (govt/admin) | Update regulation |
| DELETE | /api/v1/regulations/{id} | JWT (govt/admin) | Deactivate regulation |
| GET | /api/v1/pipeline-types | JWT | List pipeline types |
| POST | /api/v1/pipeline-types | JWT (govt/admin) | Add pipeline type |
| GET | /api/v1/sites | JWT | List user's sites |
| POST | /api/v1/sites | JWT | Create site |
| POST | /api/v1/sites/{id}/upload-sketch | JWT | Upload sketch file |

---

## Admin Panel Usage

1. Go to http://localhost:8000/admin
2. Paste your admin JWT token in the login field
3. You can now add/edit/deactivate:
   - Regulation categories (e.g. "Pipeline Restrictions", "Land Usage")
   - Regulations (with constraint_parameters JSON — no hardcoding)
   - Pipeline types (with CAD layer names, colors, buffer zones)
   - Land usage restrictions
   - View all sites and jobs

**All government data is managed here — zero hardcoded values in code.**
