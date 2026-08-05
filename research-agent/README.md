# Research Agent

An API-first research agent built with FastAPI, PostgreSQL, LangGraph, the OpenAI Responses API, ChromaDB, and JWT authentication.

## Run locally

1. Copy `.env.example` to `.env` and set a strong `JWT_SECRET` plus `OPENAI_API_KEY`.
2. Start the stack with `docker compose up --build`.
3. Open `http://localhost:8000/docs`.

## Workflow

`POST /api/research` creates an asynchronous research run. The LangGraph workflow plans questions, performs web research through the OpenAI API, writes a citation-aware Markdown report, persists it in PostgreSQL, and indexes the report in ChromaDB.

## Production notes

This first slice uses FastAPI background tasks for clarity. Replace them with a durable queue/worker system before multi-instance production deployment, and add database migrations, rate limiting, request tracing, source-quality scoring, and citation validation.
