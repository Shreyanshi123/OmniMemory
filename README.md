# OmniMemory

**A personal knowledge space for the things you want to remember.**

OmniMemory is an open source second brain. Save notes, PDFs and images, search by meaning, explore related memories and ask questions about your collection.

## What it does

- Create an account and keep a personal memory library
- Save text, upload PDFs and add images
- Search saved memories with natural language
- Create named collections and add or remove memories without duplicating them
- Ask questions against your saved knowledge
- Explore links between memories in a graph view
- Filter your library by text, PDF or image and download a complete JSON backup

## Stack

- Web: Next.js, React, TypeScript and Tailwind CSS
- API: FastAPI, SQLAlchemy and SQLite
- AI: Groq chat completions and embedding based retrieval
- Vector storage: Qdrant

## Run locally

You need Python 3.11 or newer, Node.js 20 or newer, and a Qdrant instance. AI chat also needs a Groq API key.

### Start the API

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
pip install -r requirements.txt
```

Edit `backend/.env`: set a long random `SECRET_KEY`, your `GROQ_API_KEY`, and the `QDRANT_URL` (and API key if required). Start Qdrant locally or use a hosted Qdrant cluster.

```powershell
uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`; interactive API docs are at `http://127.0.0.1:8000/docs`. Liveness and database readiness probes are available at `/health/live` and `/health/ready`. PDF and image uploads are limited by `MAX_UPLOAD_SIZE_MB` (20 MB by default). Text memories are limited to 2 MB.

### Start the web app

In a second terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env.local
npm run dev
```

Open `http://localhost:3000`. `NEXT_PUBLIC_API_URL` should point to the API base URL, including `/api`.

On Linux or macOS, activate the Python environment with `source .venv/bin/activate` and copy the example files with `cp`.

## Deployment

Set `NEXT_PUBLIC_API_URL` to the public API URL ending in `/api`. Set backend `CORS_ORIGINS` to a JSON array of allowed frontend origins, for example `["https://your-app.example.com"]`. Keep `.env` files and secrets out of GitHub.

## Project layout

```text
backend/   FastAPI application, database, AI and retrieval services
frontend/  Next.js app, landing page and signed-in workspace
```

## Contributing

Issues and pull requests are welcome. Describe the change and include steps to reproduce or verify it.

## License

MIT




