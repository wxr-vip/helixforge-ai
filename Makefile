.PHONY: up down test api worker frontend

up:
	docker compose up --build

down:
	docker compose down -v

test:
	cd backend && pytest

api:
	cd backend && uvicorn app.main:app --reload --port 8000

worker:
	cd backend && python -m app.worker

frontend:
	cd frontend && npm run dev
