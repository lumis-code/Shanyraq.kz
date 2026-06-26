# Shanyraq.kz

A simple FastAPI-based housing listings marketplace MVP.

## Setup

1. pip install -r requirements.txt
2. alembic upgrade head
3. uvicorn app.main:app --reload

## Features

- User registration and login with JWT
- Protected profile management
- Listing creation, update, and deletion
- Comment creation, update, and deletion
- SQLite persistence with SQLAlchemy and Alembic
