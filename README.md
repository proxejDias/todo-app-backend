# Todo App Backend

A REST API for managing tasks and categories, built with FastAPI, SQLAlchemy and PostgreSQL. PostgreSQL runs in a Docker container.

## Frontend

This repository contains the backend only. The API is designed to work with a ready-made frontend written by another developer (not part of this repository), which runs on `http://localhost:3000`. CORS is configured for that origin.

## Features

- CRUD endpoints for tasks (`/tasks`)
- CRUD endpoints for categories (`/categories`)
- PostgreSQL storage through the SQLAlchemy 2.0 ORM
- Request and response validation with Pydantic schemas
- UUID string identifiers for all records
- Tables are created automatically on startup
- CORS configured for `http://localhost:3000`
- Interactive API documentation (Swagger UI) at `/docs`

## Tech stack

- Python 3.10+
- FastAPI and Uvicorn
- SQLAlchemy 2.0 with psycopg 3
- PostgreSQL (Docker)
- Pydantic

## Getting started

### 1. Start PostgreSQL in Docker

```
docker run --name pg-container -e POSTGRES_PASSWORD=admin -p 15432:5432 -v pgdata:/var/lib/postgresql/data -d postgres
```

On later runs, start the existing container instead:

```
docker start pg-container
```

### 2. Install dependencies

```
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate the environment with `venv\Scripts\activate`.

### 3. Run the server

```
uvicorn main:app --reload
```

The API is now available at `http://localhost:8000`, and the documentation at `http://localhost:8000/docs`.

The database connection string is set in `main.py` and points to the local Docker container (`localhost:15432`, user `postgres`). The password there is a throwaway value for local development only.

## API

| Method | Path | Description |
| ------ | ---- | ----------- |
| GET | `/tasks` | List all tasks |
| POST | `/tasks` | Create a task |
| PATCH | `/tasks/{task_id}` | Update a task's title or completed status |
| DELETE | `/tasks/{task_id}` | Delete a task |
| GET | `/categories` | List all categories |
| POST | `/categories` | Create a category |
| PATCH | `/categories/{category_id}` | Rename a category |
| DELETE | `/categories/{category_id}` | Delete a category |

Example request:

```
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Learn Docker"}'
```

Example response:

```
{
  "id": "8ee2f6a3-07fb-41fc-81f0-ee443356a4a9",
  "title": "Learn Docker",
  "completed": false
}
```

## Project structure

```
todo-app-backend/
├── main.py            # app, models, schemas and endpoints
├── requirements.txt
├── .gitignore
└── README.md
```

## Author

[proxejDias](https://github.com/proxejDias)
