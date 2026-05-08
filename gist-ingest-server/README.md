# gist-ingest-server

FastAPI ingest service for the Android Gist mobile-to-wiki pipeline.

## Endpoints

- `GET /api/v1/health`
- `POST /api/v1/ingest`
- `GET /api/v1/jobs/{job_id}`

## Environment

Copy `.env.example` to `.env` and update:

- `WIKI_ROOT`: local Research-Wiki root that should receive `RAW/` and `Wiki/projects/`
- `INGEST_TOKEN`: bearer token used by Android
- `INGEST_HOST`: optional, default `0.0.0.0`
- `INGEST_PORT`: optional, default `8765`

## Run

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8765 --reload
```
