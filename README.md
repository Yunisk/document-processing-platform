Deployed to AWS EC2 with Terraform (see `infra/`).

# Document Processing API

A small API that stores documents, tracks each one as a job, and uses AI to summarize them.

Built with FastAPI, SQLite, Google Gemini and Docker.

## Endpoints

| Method | Path |                 | What it does                                  |

| GET  | `/health`                | Checks that the app is running               |
| POST | `/jobs`                  | Saves a document and returns a job ID        |
| GET  | `/jobs/{job_id}`         | Returns a job, its status and its summary    |
| POST | `/jobs/{job_id}/summary` | Summarizes the document and saves the result |

A job's status is `pending`, `complete` or `failed`.

## Run it

You need Docker and a Gemini API key. Create a file called `.env`:

```
GEMINI_API_KEY=your-key-here
```

Then build and run:

```bash
docker build -t document-app .
docker run -d --name document-app -p 127.0.0.1:8000:8000 --env-file .env -v document-data:/data document-app
```

Open http://127.0.0.1:8000/docs to try it.

## Example request

```bash
curl -X POST http://127.0.0.1:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{"filename": "notes.txt", "text": "The team agreed to launch in March."}'
```

## Run the tests

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pytest
```

The tests use a temporary database and a fake AI call, so they don't need a key.

