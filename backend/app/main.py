from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import assessments, auth, coach, compare, custom, dashboard, history, languages, leaderboards, practice, questions

app = FastAPI(title="CAT API")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin],
                   allow_credentials=True, allow_methods=["GET", "POST", "PATCH"],
                   allow_headers=["Content-Type"])
for module in (auth, languages, questions, assessments, leaderboards, dashboard, practice, history, custom, coach, compare):
    app.include_router(module.router)
