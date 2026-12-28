# Database setup (Neon)

1. Sign up at https://neon.com and create a project.
2. Click **Connect**. Copy the string with connection pooling ON into `DATABASE_URL`,
   and with pooling OFF into `DIRECT_DATABASE_URL`, both in `backend/.env`.
3. For tests, create a separate branch in Neon and put its string in `TEST_DATABASE_URL`.
4. Install: `pip install -r requirements.txt`
5. First time only: `alembic init migrations`, then `copy alembic_env.py migrations\env.py`
6. Create tables: `alembic upgrade head`, `alembic revision --autogenerate -m "neon"`,
   `alembic upgrade head`
7. Load questions: `python -m app.seed`
8. Test: `python -m pytest`
9. Run: `python -m uvicorn app.main:app`

## Common errors
- `password authentication failed`: copy the connection string again.
- `Target database is not up to date`: run `alembic upgrade head`.
- `relation does not exist`: run the migration steps.
- First request is slow: an idle Neon database takes a moment to wake.
