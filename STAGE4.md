# Stage 4 notes

- Profile: `PATCH /api/auth/me` changes the username only.
- AI readiness: `backend/app/ai` has schemas, a provider interface, a factory and prompts.
  No route or screen calls it. To use it later, install Ollama and set
  `LLM_PROVIDER=ollama` and `LLM_MODEL=<installed model>` in `backend/.env`.
- AI must never score, unlock levels or see hidden tests.
- Tests: set `TEST_DATABASE_URL` to a separate Neon branch, then `python -m pytest`.
- Ranking: sum of best score per level, then problems solved, accuracy, earliest.
